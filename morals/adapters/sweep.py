# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Sensitivity analysis: vary one premise and describe what changes.

A sweep holds every effective premise constant except one, evaluates the
resulting cases independently, and reports each tradition's verdict, where
verdicts transition, and where they stay steady. This module is independent of
the command-line interface, so an MCP server or a web page can build the same
sweep document.

Two cautions are built into the contract and its wording:

- Stability is observed **only across the tested values**. An untested value may
  produce a different verdict. Nothing here is a probability, a confidence
  interval, or a claim of philosophical certainty.
- A transition is an observed difference between two consecutive tested values
  with every other premise held constant. It is not a causal claim about the
  world beyond the implemented models.

Only scalar premises can be swept: integers, booleans, and enums. Sweeping a
list or a dictionary is a combinatorial experiment and is not part of this
release.
"""

import copy
from typing import Any, Literal, Optional, Sequence, TypedDict

from .._version import __version__
from ..philosophy.assessment import AssessedCase
from ..philosophy.premises import MoralContext
from ..philosophy.runner import MoralEngineRunner
from .results import verdict_summary
from .revision import engine_revision
from .schema import build_case_schema, validate_case
from .selection import (
	decision_verdicts,
	revision_metadata,
	scope_document,
	selected_runner,
	selection_metadata,
)

SWEEP_SCHEMA_VERSION = "1"

# A selected profile has its own version. The unselected eight-engine sweep
# keeps the version-1 shape so saved research documents still load.
SWEEP_SELECTION_SCHEMA_VERSION = "2"

# A hard ceiling enforced inside the adapter, independent of any CLI cap. It
# keeps a caller from building an unbounded number of evaluations by accident.
SWEEP_MAX_EVALUATIONS = 5000

SweepLeafKind = Literal["integer", "boolean", "enum"]


class SweepPoint(TypedDict):
	"""One evaluation at one tested value, identified by its index in points."""

	value: Any
	premises: dict[str, Any]
	verdicts: dict[str, dict[str, str]]
	consistency: list[str]


class SweepTransition(TypedDict):
	"""A change in one engine's verdict between two consecutive tested values."""

	engine: str
	from_index: int
	to_index: int
	from_value: Any
	to_value: Any
	from_verdict: str
	to_verdict: str
	from_core: str
	to_core: str
	core_changed: bool


class SweepStableRun(TypedDict):
	"""A maximal run of consecutive tested values with one unchanged verdict."""

	engine: str
	start_index: int
	end_index: int
	start_value: Any
	end_value: Any
	count: int
	verdict: str
	core: str


class SweepSummary(TypedDict):
	"""Descriptor of how much changed across the tested domain."""

	evaluations: int
	engines: int
	value_transitions: int
	core_transitions: int
	value_only_transitions: int
	stable_engines: int
	stability_scope: str


def _resolve_ref(root: dict[str, Any], node: dict[str, Any]) -> dict[str, Any]:
	"""Follow local ``#/definitions/...`` references until a concrete node."""
	while "$ref" in node:
		reference = node["$ref"]
		if not reference.startswith("#/definitions/"):
			raise ValueError(f"Unsupported schema reference: {reference}")
		node = root["definitions"][reference[len("#/definitions/") :]]
	return node


def _leaf_kind(node: dict[str, Any]) -> Optional[SweepLeafKind]:
	"""Return the sweepable kind of a resolved schema node, or None."""
	if "enum" in node:
		return "enum"
	if node.get("type") == "boolean":
		return "boolean"
	if node.get("type") == "integer":
		return "integer"
	return None


def _collect_leaf_paths(
	root: dict[str, Any], properties: dict[str, Any], prefix: str, paths: list[str]
) -> None:
	for key, node in properties.items():
		resolved = _resolve_ref(root, node)
		path = f"{prefix}.{key}" if prefix else key
		if _leaf_kind(resolved) is not None:
			paths.append(path)
		elif resolved.get("type") == "object" and "properties" in resolved:
			_collect_leaf_paths(root, resolved["properties"], path, paths)


def sweepable_leaf_paths() -> list[str]:
	"""Return the dotted paths of every scalar premise a sweep can vary.

	The list is derived from the case schema, not a hand-maintained table, so it
	cannot drift from the data model. Order follows the schema's property order.
	This is the discovery hook for Python consumers, MCP servers, and web pages.
	"""
	root = build_case_schema()
	paths: list[str] = []
	_collect_leaf_paths(root, root["properties"], "", paths)
	return paths


def _find_leaf_node(path: str) -> Optional[dict[str, Any]]:
	"""Return the resolved schema node at a dotted path, or None if absent."""
	root = build_case_schema()
	current: dict[str, Any] = {"type": "object", "properties": root["properties"]}
	segments = path.split(".")
	for index, segment in enumerate(segments):
		resolved_current = _resolve_ref(root, current)
		properties = resolved_current.get("properties")
		if not properties or segment not in properties:
			return None
		resolved = _resolve_ref(root, properties[segment])
		if index == len(segments) - 1:
			return resolved
		current = resolved
	return None


def sweep_leaf_kind(path: str) -> SweepLeafKind:
	"""Return the kind of a sweepable premise path, or raise ``ValueError``.

	The error distinguishes an unknown path from a known-but-unsupported premise
	(free text, a list, or a dictionary) and lists the sweepable paths.
	"""
	available = ", ".join(sweepable_leaf_paths())
	if not isinstance(path, str) or not path:
		raise ValueError(f"Unknown premise path {path!r}. Sweepable leaves are: {available}")
	node = _find_leaf_node(path)
	if node is None:
		raise ValueError(f"Unknown premise path {path!r}. Sweepable leaves are: {available}")
	kind = _leaf_kind(node)
	if kind is None:
		raise ValueError(
			f"Cannot sweep {path!r}: it is a free-text, list, or dictionary premise. "
			f"Sweepable leaves are: {available}"
		)
	return kind


def integer_sweep_values(start: int, end: int, step: int) -> list[int]:
	"""Return an inclusive integer range from ``start`` to ``end`` by ``step``.

	The count is computed from the bounds before the list is built and is held
	to ``SWEEP_MAX_EVALUATIONS``, so a direct caller cannot request a range that
	would exhaust memory.
	"""
	if step <= 0:
		raise ValueError("The step must be a positive integer.")
	if start > end:
		raise ValueError("The range start must be less than or equal to the end.")
	count = (end - start) // step + 1
	if count > SWEEP_MAX_EVALUATIONS:
		raise ValueError(
			f"An integer sweep is limited to {SWEEP_MAX_EVALUATIONS} evaluations; "
			f"this range would produce {count}."
		)
	return list(range(start, end + 1, step))


def coerce_sweep_scalar(kind: str, token: str) -> Any:
	"""Convert one command-line token to the type a premise leaf expects."""
	if not isinstance(token, str):
		raise ValueError("Sweep values must be given as text.")
	text = token.strip()
	if kind == "integer":
		try:
			return int(text, 10)
		except ValueError:
			raise ValueError(f"{token!r} is not a base-10 integer.") from None
	if kind == "boolean":
		lowered = text.lower()
		if lowered == "true":
			return True
		if lowered == "false":
			return False
		raise ValueError(f"{token!r} is not a boolean; use true or false.")
	# Enum member names are case-sensitive; ``validate_case`` checks membership.
	return text


def _get_leaf(document: dict[str, Any], path: str) -> Any:
	"""Read a nested value from a premise document by dotted path."""
	current: Any = document
	for segment in path.split("."):
		current = current[segment]
	return current


def _set_leaf(document: dict[str, Any], path: str, value: Any) -> None:
	"""Write a nested value into a premise document by dotted path."""
	segments = path.split(".")
	current: Any = document
	for segment in segments[:-1]:
		current = current[segment]
	current[segments[-1]] = value


def _deduplicate(notes: list[str]) -> list[str]:
	"""Return the notes in first-seen order without repeats."""
	seen: set[str] = set()
	unique: list[str] = []
	for note in notes:
		if note not in seen:
			seen.add(note)
			unique.append(note)
	return unique


def _validated_count(values: Sequence[Any]) -> int:
	"""Return the evaluated-item count, enforcing the ceiling before iteration.

	``len`` can raise ``OverflowError`` for a sequence such as a very large
	``range``. That is treated as "too many" rather than as a reason to
	materialize the sequence.
	"""
	try:
		count = len(values)
	except OverflowError:
		raise ValueError(
			f"A sweep is limited to {SWEEP_MAX_EVALUATIONS} evaluations; "
			"the supplied sequence is too large to count."
		) from None
	if count == 0:
		raise ValueError("A sweep needs at least one tested value.")
	if count > SWEEP_MAX_EVALUATIONS:
		raise ValueError(
			f"A sweep is limited to {SWEEP_MAX_EVALUATIONS} evaluations; "
			f"this one would run {count}."
		)
	return count


def build_sweep_document(
	label: str,
	base_context: MoralContext,
	path: str,
	values: Sequence[Any],
	engine_ids: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
	"""Build the versioned, machine-readable sweep document.

	The base case is never mutated. Each variant is a deep copy of the base
	effective premises with exactly one leaf replaced, validated against the case
	schema, and evaluated. The unselected sweep reuses one canonical runner across
	points; each point still builds a fresh complete-context snapshot, so no
	premise values or verdicts are reused. A selected sweep composes the profile
	once and reuses it; each point still builds a fresh assessed case.

	The selected premise is always evaluated, even when no selected engine reads
	it. In that case the sweep truthfully reports that nothing changed.

	The evaluation ceiling is checked from the sequence's length before the
	sequence is materialized, so an enormous lazy range is rejected without
	allocating it.
	"""
	kind = sweep_leaf_kind(path)
	base_premises = base_context.to_dict()
	base_value = _get_leaf(base_premises, path)

	_validated_count(values)
	ordered_values = list(values)

	# Build and validate every variant before evaluating any of them, so a bad
	# candidate fails the whole request instead of leaving a half-run.
	variants: list[MoralContext] = []
	for value in ordered_values:
		document = copy.deepcopy(base_premises)
		_set_leaf(document, path, value)
		errors = validate_case(document)
		if errors:
			raise ValueError(
				f"{path} = {value!r} is not a valid {kind} value: " + "; ".join(errors)
			)
		variants.append(MoralContext.from_dict(document))

	points: list[dict[str, Any]] = []
	selected_scope: Optional[dict[str, Any]] = None
	selected_profile: Optional[dict[str, Any]] = None
	if engine_ids is None:
		runner = MoralEngineRunner()
		for value, context in zip(ordered_values, variants):
			results = runner.run_engines(label, context)
			points.append(
				{
					"value": value,
					"premises": context.to_dict(),
					"verdicts": verdict_summary(results),
					"consistency": list(runner.consistency_log),
				}
			)
	else:
		runner = selected_runner(engine_ids)
		selected_profile = selection_metadata(runner)
		for value, context in zip(ordered_values, variants):
			result = runner.run_case(
				label,
				AssessedCase.from_context(context, label=label),
			)
			if selected_scope is None:
				# The scope depends on the selected profile and premise
				# readiness, not on the tested value. Every point is a complete
				# case, so one scope describes the whole sweep.
				selected_scope = scope_document(result)
			points.append(
				{
					"value": value,
					"premises": context.to_dict(),
					"verdicts": decision_verdicts(result),
					"consistency": [note.message for note in result.consistency_notes],
				}
			)

	engine_names = list(points[0]["verdicts"].keys())

	transitions: list[dict[str, Any]] = []
	for engine_name in engine_names:
		for index in range(1, len(points)):
			previous = points[index - 1]["verdicts"][engine_name]
			current = points[index]["verdicts"][engine_name]
			if previous["value"] == current["value"]:
				continue
			transitions.append(
				{
					"engine": engine_name,
					"from_index": index - 1,
					"to_index": index,
					"from_value": points[index - 1]["value"],
					"to_value": points[index]["value"],
					"from_verdict": previous["value"],
					"to_verdict": current["value"],
					"from_core": previous["core"],
					"to_core": current["core"],
					"core_changed": previous["core"] != current["core"],
				}
			)

	stable_runs: list[dict[str, Any]] = []
	for engine_name in engine_names:
		start = 0
		for index in range(1, len(points) + 1):
			at_end = index == len(points)
			changed = (
				not at_end
				and points[index]["verdicts"][engine_name]["value"]
				!= points[start]["verdicts"][engine_name]["value"]
			)
			if at_end or changed:
				verdict = points[start]["verdicts"][engine_name]
				stable_runs.append(
					{
						"engine": engine_name,
						"start_index": start,
						"end_index": index - 1,
						"start_value": points[start]["value"],
						"end_value": points[index - 1]["value"],
						"count": index - start,
						"verdict": verdict["value"],
						"core": verdict["core"],
					}
				)
				start = index

	core_transitions = sum(1 for transition in transitions if transition["core_changed"])
	transition_engines = {transition["engine"] for transition in transitions}
	stable_engines = sum(1 for engine_name in engine_names if engine_name not in transition_engines)

	notes: list[str] = []
	for point in points:
		notes.extend(point["consistency"])

	sweep_document: dict[str, Any] = {
		"schema_version": SWEEP_SCHEMA_VERSION,
		"case": {"name": label, "premises": base_premises},
		"swept": {"path": path, "kind": kind, "base_value": base_value},
		"points": points,
		"transitions": transitions,
		"stable_runs": stable_runs,
		"summary": {
			"evaluations": len(points),
			"engines": len(engine_names),
			"value_transitions": len(transitions),
			"core_transitions": core_transitions,
			"value_only_transitions": len(transitions) - core_transitions,
			"stable_engines": stable_engines,
			"stability_scope": "tested_values_only",
		},
		"consistency": _deduplicate(notes),
		"engine": {"version": __version__, "revision": engine_revision()},
	}
	if engine_ids is not None:
		sweep_document["schema_version"] = SWEEP_SELECTION_SCHEMA_VERSION
		sweep_document["profile"] = selected_profile
		sweep_document["consistency_scope"] = selected_scope
		sweep_document["engine"] = revision_metadata()
	return sweep_document


__all__ = [
	"SWEEP_MAX_EVALUATIONS",
	"SWEEP_SCHEMA_VERSION",
	"SWEEP_SELECTION_SCHEMA_VERSION",
	"SweepLeafKind",
	"SweepPoint",
	"SweepStableRun",
	"SweepSummary",
	"SweepTransition",
	"build_sweep_document",
	"coerce_sweep_scalar",
	"integer_sweep_values",
	"sweep_leaf_kind",
	"sweepable_leaf_paths",
]
