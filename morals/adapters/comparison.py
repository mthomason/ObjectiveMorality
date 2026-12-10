# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Compare two evaluated cases and describe the observed differences.

This module is independent of the command-line interface, so an MCP server or a
web page can build the same comparison document. It reports facts: which
premises differ, each tradition's verdict on each case, and whether a verdict
changed. It never claims that one changed premise caused a changed verdict,
because a comparison may change several premises at once.

The keyed comparison works with the assessed premises of each case: an absent
key is unknown, not a default, and each engine's status is preserved. Lists are
compared as ordered sequences with multiplicity because the premise format
preserves order, but the corrected Ethics of Care rule is relational and
set-based, so reordering identical relationship entries does not change its
verdict. The legacy complete-context comparison is retained for historical
cases and uses effective premises; it is not the canonical path.
"""

from typing import Any, Literal, Optional, Sequence, TypedDict

from .._version import __version__
from ..philosophy.assessment import AssessedCase, AssessmentKind
from ..philosophy.premises import MoralContext
from ..philosophy.runner import MoralEngineRunner, ProfileResult
from .keyed import (
	KeyedCaseInput,
	KeyedCaseSource,
	assessed_definitions_document,
	case_document_from_input,
	compatible_declared_profile,
	evaluation_document,
	is_determinate_verdict,
	normalize_keyed_case,
	readiness_document,
	status_signature,
	validate_comparable_cases,
)
from .revision import engine_revision
from .selection import (
	decision_verdicts,
	revision_metadata,
	scope_document,
	selected_runner,
	selection_metadata,
)

COMPARISON_SCHEMA_VERSION = "1"

# Selected profiles use a new version. The default eight-engine document keeps
# the version-1 shape so existing consumers and saved comparisons still load.
COMPARISON_SELECTION_SCHEMA_VERSION = "2"

# Keyed cases compare per-engine statuses and authoritative verdicts. The
# version-1 and version-2 shapes are unchanged for their existing callers.
COMPARISON_KEYED_SCHEMA_VERSION = "4"

DiffOperation = Literal["changed", "added", "removed"]


class PremiseDiff(TypedDict, total=False):
	"""One leaf-level difference between two effective premise documents.

	``changed`` entries carry both ``left`` and ``right``. An ``added`` entry
	carries only ``right`` (the value present on the right side). A ``removed``
	entry carries only ``left`` (the value that disappeared).
	"""

	path: str
	op: DiffOperation
	left: Any
	right: Any


def _compare_values(
	path: str,
	left: Any,
	right: Any,
	differences: list[PremiseDiff],
) -> None:
	"""Collect every leaf difference between two JSON-shaped values."""
	if isinstance(left, dict) and isinstance(right, dict):
		for key in sorted(set(left) | set(right)):
			child_path = f"{path}.{key}" if path else key
			if key not in left:
				differences.append({"path": child_path, "op": "added", "right": right[key]})
			elif key not in right:
				differences.append({"path": child_path, "op": "removed", "left": left[key]})
			else:
				_compare_values(child_path, left[key], right[key], differences)
		return

	if isinstance(left, list) and isinstance(right, list):
		# Order and multiplicity are significant, so this is a whole-list diff.
		if left != right:
			differences.append({"path": path, "op": "changed", "left": left, "right": right})
		return

	if left != right or type(left) is not type(right):
		differences.append({"path": path, "op": "changed", "left": left, "right": right})


def compare_premises(left: dict[str, Any], right: dict[str, Any]) -> list[PremiseDiff]:
	"""Return every leaf difference between two effective premise documents.

	Pass ``MoralContext.to_dict()`` for each case. Dictionaries are compared key
	by key, lists are compared as ordered sequences, and everything else is
	compared by value. The result is ordered by path so it is stable to test.
	"""
	differences: list[PremiseDiff] = []
	_compare_values("", left, right, differences)
	return differences


def _evaluate(
	runner: MoralEngineRunner, label: str, context: MoralContext
) -> tuple[dict[str, Any], list[str]]:
	"""Evaluate one case and snapshot its consistency log immediately.

	The runner replaces the contents of one mutable log on every evaluation.
	Returning that list by reference would make both comparison sides observe
	the second evaluation's notes, so each side must copy its own snapshot
	before the next evaluation starts.
	"""
	results = runner.run_engines(label, context)
	return results, list(runner.consistency_log)


def _verdict_entry(
	engine_name: str,
	left_result: dict[str, Any],
	right_result: dict[str, Any],
) -> dict[str, Any]:
	"""Build one side-by-side verdict entry for a single engine."""
	left_value = left_result["value_str"]
	right_value = right_result["value_str"]
	left_core = left_result["core"].name
	right_core = right_result["core"].name
	return {
		"engine": engine_name,
		"left": {
			"value": left_value,
			"core": left_core,
			"quality": left_result["quality"],
		},
		"right": {
			"value": right_value,
			"core": right_core,
			"quality": right_result["quality"],
		},
		"value_changed": left_value != right_value,
		"core_changed": left_core != right_core,
	}


def _summary(verdicts: list[dict[str, Any]]) -> dict[str, int]:
	"""Count the observed changes in a side-by-side verdict list."""
	value_changed = sum(1 for entry in verdicts if entry["value_changed"])
	core_changed = sum(1 for entry in verdicts if entry["core_changed"])
	value_changed_only = sum(
		1 for entry in verdicts if entry["value_changed"] and not entry["core_changed"]
	)
	unchanged = sum(1 for entry in verdicts if not entry["value_changed"])
	return {
		"engines": len(verdicts),
		"value_changed": value_changed,
		"core_changed": core_changed,
		"value_changed_only": value_changed_only,
		"unchanged": unchanged,
	}


def _selected_verdict_entry(
	engine_name: str,
	left_result: dict[str, str],
	right_result: dict[str, str],
) -> dict[str, Any]:
	"""Build one side-by-side entry from selected-profile verdicts."""
	left_value = left_result["value"]
	right_value = right_result["value"]
	left_core = left_result["core"]
	right_core = right_result["core"]
	return {
		"engine": engine_name,
		"left": {
			"value": left_value,
			"core": left_core,
			"quality": left_result["quality"],
		},
		"right": {
			"value": right_value,
			"core": right_core,
			"quality": right_result["quality"],
		},
		"value_changed": left_value != right_value,
		"core_changed": left_core != right_core,
	}


def _evaluate_selected(
	runner: MoralEngineRunner,
	label: str,
	context: MoralContext,
) -> ProfileResult:
	"""Evaluate a complete case under one selected profile."""
	case = AssessedCase.from_context(context, label=label)
	return runner.run_case(label, case)


def build_comparison_document(
	left_label: str,
	left_context: MoralContext,
	right_label: str,
	right_context: MoralContext,
	engine_ids: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
	"""Build the versioned comparison of two legacy complete-context cases.

	The keyed comparison is :func:`build_keyed_comparison_document`. A corrected
	engine whose contract needs keyed premises is undetermined for a complete
	context and raises rather than receiving a default.

	Without ``engine_ids`` the document keeps the version-1 eight-engine shape.
	An explicit selection produces a version-2 document that records the
	selected profile, contract and implementation identities, and scoped
	consistency information. Both sides are evaluated under the same profile.

	The verdict order follows the runner registry, because it iterates the
	results the runner produced. The document records the effective premises of
	both cases and the engine version and source revision, so both evaluations
	can be reproduced.
	"""
	if engine_ids is not None:
		return _build_selected_comparison_document(
			left_label,
			left_context,
			right_label,
			right_context,
			engine_ids,
		)

	runner = MoralEngineRunner()
	left_results, left_log = _evaluate(runner, left_label, left_context)
	right_results, right_log = _evaluate(runner, right_label, right_context)

	verdicts: list[dict[str, Any]] = []
	for engine_name, left_result in left_results.items():
		verdicts.append(_verdict_entry(engine_name, left_result, right_results[engine_name]))

	return {
		"schema_version": COMPARISON_SCHEMA_VERSION,
		"cases": [
			{"name": left_label, "premises": left_context.to_dict()},
			{"name": right_label, "premises": right_context.to_dict()},
		],
		"premise_diff": compare_premises(left_context.to_dict(), right_context.to_dict()),
		"verdicts": verdicts,
		"summary": _summary(verdicts),
		"consistency": {"left": list(left_log), "right": list(right_log)},
		"engine": {"version": __version__, "revision": engine_revision()},
	}


def _build_selected_comparison_document(
	left_label: str,
	left_context: MoralContext,
	right_label: str,
	right_context: MoralContext,
	engine_ids: Sequence[str],
) -> dict[str, Any]:
	"""Build the version-2 comparison for one explicit selected profile."""
	runner = selected_runner(engine_ids)
	left_result = _evaluate_selected(runner, left_label, left_context)
	right_result = _evaluate_selected(runner, right_label, right_context)
	left_verdicts = decision_verdicts(left_result)
	right_verdicts = decision_verdicts(right_result)

	verdicts: list[dict[str, Any]] = []
	for engine_name, left_verdict in left_verdicts.items():
		verdicts.append(
			_selected_verdict_entry(engine_name, left_verdict, right_verdicts[engine_name])
		)

	return {
		"schema_version": COMPARISON_SELECTION_SCHEMA_VERSION,
		"profile": selection_metadata(runner),
		"cases": [
			{"name": left_label, "premises": left_context.to_dict()},
			{"name": right_label, "premises": right_context.to_dict()},
		],
		"premise_diff": compare_premises(left_context.to_dict(), right_context.to_dict()),
		"verdicts": verdicts,
		"summary": _summary(verdicts),
		"consistency": {
			"left": [note.message for note in left_result.consistency_notes],
			"right": [note.message for note in right_result.consistency_notes],
		},
		"consistency_scope": {
			"left": scope_document(left_result),
			"right": scope_document(right_result),
		},
		"engine": revision_metadata(),
	}


class KeyedPremiseDiff(TypedDict, total=False):
	"""One keyed premise difference between two assessed cases.

	``changed`` entries carry both ``left`` and ``right`` assessment documents.
	An ``added`` entry carries only ``right``; a ``removed`` entry carries only
	``left``. Absence means the premise was unknown on that side. Provenance is
	deliberately omitted: a supplied value and a converted value with the same
	content are the same premise for evaluation.
	"""

	key: str
	op: DiffOperation
	left: dict[str, Any]
	right: dict[str, Any]


class KeyedVerdictComparison(TypedDict, total=False):
	"""One engine's side-by-side keyed verdict.

	``value_changed`` and ``core_changed`` are ``None`` when either side has no
	determined verdict: an undetermined engine is not a hidden value, so there
	is nothing to compare. ``status_changed`` records that difference instead.
	"""

	engine: str
	engine_id: str
	left: dict[str, Any]
	right: dict[str, Any]
	status_changed: bool
	comparable: bool
	value_changed: Optional[bool]
	core_changed: Optional[bool]


def _assessment_entry_document(case: AssessedCase, key: str) -> dict[str, Any]:
	"""Return one keyed entry in a comparison-stable form.

	The form is the same one the assessment document uses, without the optional
	provenance field. Two entries with the same exact content compare equal even
	if one was supplied and the other converted.
	"""
	assessment = case.entries[key]
	definition = case.definitions[key]
	if assessment.kind is AssessmentKind.EXACT:
		return {"value": definition.value_type.to_json_value(assessment.value)}
	if assessment.kind is AssessmentKind.CONSTRAINED:
		constraint = assessment.constraint
		if constraint is None:  # Defensive; Assessment validates this.
			raise ValueError(f"Constrained assessment for {key!r} has no constraint")
		return {"constraint": constraint.to_document(definition.value_type)}
	return {"inapplicable": assessment.reason}


def compare_keyed_assessments(
	left: AssessedCase,
	right: AssessedCase,
) -> list[KeyedPremiseDiff]:
	"""Return the keyed-entry differences between two assessed cases.

	Every key assessed on either side appears once. A key absent on one side is
	unknown there, not a default, so its appearance is reported as added or
	removed. Shared keys must have compatible definitions; an incompatible
	definition raises instead of comparing different premises.
	"""
	if not isinstance(left, AssessedCase) or not isinstance(right, AssessedCase):
		raise TypeError("left and right must be AssessedCase values")
	validate_comparable_cases(left, right)
	differences: list[KeyedPremiseDiff] = []
	for key in sorted(set(left.entries) | set(right.entries)):
		left_entry = _assessment_entry_document(left, key) if key in left.entries else None
		right_entry = _assessment_entry_document(right, key) if key in right.entries else None
		if left_entry is not None and right_entry is not None:
			if left_entry != right_entry:
				differences.append(
					{"key": key, "op": "changed", "left": left_entry, "right": right_entry}
				)
			continue
		if left_entry is not None:
			differences.append({"key": key, "op": "removed", "left": left_entry})
			continue
		if right_entry is not None:
			differences.append({"key": key, "op": "added", "right": right_entry})
	return differences


def _keyed_side_document(
	item: KeyedCaseInput,
	result: ProfileResult,
) -> dict[str, Any]:
	"""Return one case's document, readiness, statuses, and consistency notes."""
	evaluation = evaluation_document(result)
	return {
		"case": case_document_from_input(item),
		"definitions": assessed_definitions_document(item.case),
		"readiness": readiness_document(result),
		"status": evaluation["status"],
		"verdicts": evaluation["verdicts"],
		"consistency": evaluation["consistency"],
		"consistency_scope": evaluation["consistency_scope"],
	}


def _keyed_verdict_comparison(
	display_name: str,
	engine_id: str,
	left_verdict: dict[str, Any],
	right_verdict: dict[str, Any],
) -> KeyedVerdictComparison:
	"""Build one side-by-side row without comparing a non-determinate side."""
	both_determined = is_determinate_verdict(left_verdict) and is_determinate_verdict(right_verdict)
	value_changed: Optional[bool] = None
	core_changed: Optional[bool] = None
	if both_determined:
		value_changed = left_verdict["value"] != right_verdict["value"]
		core_changed = left_verdict["core"] != right_verdict["core"]
	return {
		"engine": display_name,
		"engine_id": engine_id,
		"left": left_verdict,
		"right": right_verdict,
		"status_changed": status_signature(left_verdict) != status_signature(right_verdict),
		"comparable": both_determined,
		"value_changed": value_changed,
		"core_changed": core_changed,
	}


def _keyed_summary(verdicts: list[KeyedVerdictComparison]) -> dict[str, Any]:
	"""Count status changes and comparable verdict changes."""
	comparable = [entry for entry in verdicts if entry["comparable"]]
	value_changed = sum(1 for entry in comparable if entry["value_changed"])
	core_changed = sum(1 for entry in comparable if entry["core_changed"])
	value_changed_only = sum(
		1 for entry in comparable if entry["value_changed"] and not entry["core_changed"]
	)
	unchanged = sum(1 for entry in comparable if not entry["value_changed"])
	undetermined_left = sum(1 for entry in verdicts if not is_determinate_verdict(entry["left"]))
	undetermined_right = sum(1 for entry in verdicts if not is_determinate_verdict(entry["right"]))
	non_determinate = sum(
		1
		for entry in verdicts
		if (
			entry["left"]["status"] == "determined"
			and entry["left"].get("judgment_status") != "determinate"
		)
		or (
			entry["right"]["status"] == "determined"
			and entry["right"].get("judgment_status") != "determinate"
		)
	)
	return {
		"engines": len(verdicts),
		"both_determined": len(comparable),
		"either_undetermined": len(verdicts) - len(comparable),
		"non_determinate": non_determinate,
		"left_undetermined": undetermined_left,
		"right_undetermined": undetermined_right,
		"status_changed": sum(1 for entry in verdicts if entry["status_changed"]),
		"value_changed": value_changed,
		"core_changed": core_changed,
		"value_changed_only": value_changed_only,
		"unchanged": unchanged,
		"comparison_scope": "selected_profile_only",
	}


def build_keyed_comparison_document(
	left: KeyedCaseSource,
	right: KeyedCaseSource,
	runner: MoralEngineRunner,
) -> dict[str, Any]:
	"""Build the version-4 comparison of two keyed-premise cases.

	Both sides are evaluated through the selected runner's single
	:meth:`MoralEngineRunner.run_case` core. Each engine row carries its
	determined verdict and core projection, or its undetermined status and
	unresolved premise keys. A verdict comparison is reported only when both
	sides are determined; otherwise the row reports the status difference and
	leaves ``value_changed`` and ``core_changed`` as ``None``.

	The two cases must belong to the same declared case profile (or both omit
	one), and every premise key they both define must be compatible. Comparing
	across incompatible profiles or definitions is rejected rather than silently
	presented as one row.
	"""
	if not isinstance(runner, MoralEngineRunner):
		raise TypeError("runner must be a MoralEngineRunner")
	left_input = normalize_keyed_case(left)
	right_input = normalize_keyed_case(right)
	declared_profile = compatible_declared_profile(left_input, right_input)
	validate_comparable_cases(left_input.case, right_input.case)

	left_result = runner.run_case(left_input.action, left_input.case)
	right_result = runner.run_case(right_input.action, right_input.case)
	left_side = _keyed_side_document(left_input, left_result)
	right_side = _keyed_side_document(right_input, right_result)

	verdicts: list[KeyedVerdictComparison] = []
	for decision in left_result.decisions:
		display_name = decision.display_name
		verdicts.append(
			_keyed_verdict_comparison(
				display_name,
				decision.engine_id,
				left_side["verdicts"][display_name],
				right_side["verdicts"][display_name],
			)
		)

	return {
		"schema_version": COMPARISON_KEYED_SCHEMA_VERSION,
		"document": "keyed-comparison",
		"comparison_group": {
			"declared_profile": declared_profile,
			"selected_engine_ids": list(runner.selected_engine_ids),
			"left_evaluand": left_input.action,
			"right_evaluand": right_input.action,
			"grouping_scope": "one_declared_profile_and_one_selected_runner",
		},
		"profile": selection_metadata(runner),
		"cases": {"left": left_side, "right": right_side},
		"premise_diff": compare_keyed_assessments(left_input.case, right_input.case),
		"verdicts": verdicts,
		"summary": _keyed_summary(verdicts),
		"consistency": {
			"left": [note["message"] for note in left_side["consistency"]],
			"right": [note["message"] for note in right_side["consistency"]],
		},
		"engine": revision_metadata(),
	}


__all__ = [
	"COMPARISON_KEYED_SCHEMA_VERSION",
	"COMPARISON_SCHEMA_VERSION",
	"COMPARISON_SELECTION_SCHEMA_VERSION",
	"KeyedPremiseDiff",
	"KeyedVerdictComparison",
	"PremiseDiff",
	"build_comparison_document",
	"build_keyed_comparison_document",
	"compare_keyed_assessments",
	"compare_premises",
]
