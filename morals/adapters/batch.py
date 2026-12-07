# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Batch evaluation: evaluate many cases and describe the collection.

This module is independent of the command-line interface. A caller resolves each
input into a :class:`BatchItem` (a validated context, or the errors that stopped
it); this module evaluates the valid items, preserves every failure, and builds
a versioned document with descriptive aggregates.

The aggregates are counts of the evaluated cases only. Agreement between the
engines is not correctness, and a distribution is not a probability. The
document says so, and it keeps each case's identifier so a reader can tell
duplicate labels apart.
"""

from typing import Any, Optional, Sequence, TypedDict

from .._version import __version__
from ..philosophy.assessment import AssessedCase
from ..philosophy.engine import DecisionStatus, EngineVerdictError
from ..philosophy.premises import MoralContext
from ..philosophy.runner import MoralEngineRunner
from .results import build_profile_result_document, build_result_document
from .revision import engine_revision
from .selection import (
	revision_metadata,
	selected_runner,
	selection_metadata,
)

BATCH_SCHEMA_VERSION = "1"

# A selected profile has its own version. The unselected eight-engine batch
# keeps the version-1 shape so saved aggregates still load.
BATCH_SELECTION_SCHEMA_VERSION = "2"

# The order used when the document lists core values. It is a display order for
# the three-way GOOD/BAD/NEUTRAL scale, never a tie-break for a plurality.
CORE_ORDER = ("GOOD", "BAD", "NEUTRAL")


class BatchItem(TypedDict, total=False):
	"""One resolved batch input.

	``label`` is the display name (a file stem, a case name, or ``stdin``).
	``source`` is the raw input descriptor (the path, case name, or ``stdin``),
	so two inputs that share a label stay distinguishable. Exactly one of
	``context`` (a validated case) or ``errors`` (why it could not be used) is
	present.
	"""

	label: str
	source: str
	context: MoralContext
	errors: list[str]


class BatchCaseEntry(TypedDict, total=False):
	"""One case in the batch document.

	An input failure (unreadable or invalid) carries ``errors`` but no
	``premises``, because no context was built. An evaluation failure carries
	``errors`` and the ``premises`` that were evaluated, so the numerical failure
	can be investigated independently.
	"""

	index: int
	name: str
	source: str
	status: str
	errors: list[str]
	premises: dict[str, Any]
	result: dict[str, Any]


class BatchCoreAgreement(TypedDict, total=False):
	"""How the selected engines grouped by core value for one evaluated case."""

	index: int
	name: str
	source: str
	unanimous: bool
	groups: dict[str, list[str]]
	plurality_cores: list[str]
	plurality_tied: bool


class BatchSummary(TypedDict, total=False):
	"""Descriptive counts across the evaluated cases."""

	total_cases: int
	evaluated: int
	errors: int
	undetermined: int
	verdict_distributions: dict[str, dict[str, int]]
	core_distributions: dict[str, dict[str, int]]
	core_totals: dict[str, int]
	unanimous_cases: list[dict[str, Any]]
	non_unanimous_cases: list[dict[str, Any]]
	unanimous_count: int
	non_unanimous_count: int
	agreement_scope: str
	single_engine: bool
	cross_tradition_agreement_applicable: bool


def _reference(entry: BatchCaseEntry) -> dict[str, Any]:
	"""Return the unambiguous identifier for a case reference."""
	return {"index": entry["index"], "name": entry["name"], "source": entry["source"]}


def _agreement(entry: BatchCaseEntry, engine_names: list[str]) -> BatchCoreAgreement:
	"""Summarize one evaluated case's core grouping without choosing a winner."""
	verdicts = entry["result"]["verdicts"]
	cores = {engine_name: verdicts[engine_name]["core"] for engine_name in engine_names}
	groups: dict[str, list[str]] = {}
	for engine_name in engine_names:
		groups.setdefault(cores[engine_name], []).append(engine_name)
	counts = {core: len(engines) for core, engines in groups.items()}
	largest = max(counts.values()) if counts else 0
	plurality_cores = [core for core in CORE_ORDER if counts.get(core, 0) == largest]
	return {
		"index": entry["index"],
		"name": entry["name"],
		"source": entry["source"],
		"unanimous": len(groups) == 1,
		"groups": groups,
		"plurality_cores": plurality_cores,
		"plurality_tied": len(plurality_cores) > 1,
	}


def build_batch_document(
	items: Sequence[BatchItem],
	engine_ids: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
	"""Build the versioned, machine-readable batch document.

	Every item appears in ``cases`` in its original order. Without
	``engine_ids`` the document keeps the version-1 eight-engine shape and
	evaluates the valid items with one canonical runner; each item still builds
	a fresh complete-context snapshot.

	An explicit selection produces a version-2 document. The profile is composed
	once and reused for every selected case; each case still builds a fresh
	assessed case. Distributions use only the selected engines. Cross-tradition
	agreement is computed only for a multi-engine profile; a single-engine
	profile sets ``cross_tradition_agreement_applicable`` to false and reports no
	unanimity statistics, because one engine cannot agree with another tradition.
	An undetermined selected engine is recorded as undetermined and excluded
	from the distributions rather than counted as a neutral verdict.

	Input failures (no context) and evaluation failures are distinguishable: an
	evaluation failure also keeps the effective premises that were evaluated.
	Expected conversion, premise-validation, and arithmetic failures are isolated
	to their case. An engine verdict-contract failure is an implementation error
	and is not swallowed.
	"""
	if not items:
		raise ValueError("A batch needs at least one case.")

	selected: Optional[MoralEngineRunner] = None
	selected_metadata: Optional[dict[str, Any]] = None
	if engine_ids is not None:
		selected = selected_runner(engine_ids)
		selected_metadata = selection_metadata(selected)

	cases: list[BatchCaseEntry] = []
	selected_notes: list[str] = []
	default_runner = MoralEngineRunner() if selected is None else None
	for index, item in enumerate(items):
		label = item.get("label", f"case {index}")
		source = item.get("source", label)
		entry: BatchCaseEntry = {"index": index, "name": label, "source": source}
		if "context" not in item:
			entry["status"] = "error"
			entry["errors"] = list(item.get("errors", ["The case could not be read."]))
			cases.append(entry)
			continue
		context = item["context"]
		if selected is None:
			if default_runner is None:
				raise RuntimeError("default runner was not constructed")
			runner = default_runner
			try:
				results = runner.run_engines(label, context)
			except EngineVerdictError:
				# An engine returning a value outside its declared verdict type is
				# an implementation failure, not an input failure.
				raise
			except (ArithmeticError, ValueError) as error:
				entry["status"] = "error"
				entry["errors"] = [f"could not evaluate: {error}"]
				# The premises validated, so keep them: unlike an input failure,
				# this case can be investigated by reproducing the evaluation.
				entry["premises"] = context.to_dict()
				cases.append(entry)
				continue
			entry["status"] = "ok"
			entry["errors"] = []
			entry["result"] = build_result_document(label, context, results, runner.consistency_log)
			cases.append(entry)
			continue

		try:
			case = AssessedCase.from_context(context, label=label)
		except (TypeError, ValueError) as error:
			entry["status"] = "error"
			entry["errors"] = [f"could not prepare the case: {error}"]
			entry["premises"] = context.to_dict()
			cases.append(entry)
			continue
		try:
			profile_result = selected.run_case(label, case)
		except ArithmeticError as error:
			entry["status"] = "error"
			entry["errors"] = [f"could not evaluate: {error}"]
			entry["premises"] = context.to_dict()
			cases.append(entry)
			continue
		undetermined = [
			decision
			for decision in profile_result.decisions
			if decision.status is DecisionStatus.UNDETERMINED
		]
		if undetermined:
			entry["status"] = "undetermined"
			entry["errors"] = [
				f"selected engine {decision.display_name} is undetermined"
				for decision in undetermined
			]
			entry["premises"] = context.to_dict()
			entry["result"] = build_profile_result_document(profile_result)
			cases.append(entry)
			continue
		entry["status"] = "ok"
		entry["errors"] = []
		entry["premises"] = context.to_dict()
		entry["result"] = build_profile_result_document(profile_result)
		selected_notes.extend(note.message for note in profile_result.consistency_notes)
		cases.append(entry)

	evaluated = [entry for entry in cases if entry["status"] == "ok"]
	engine_names: list[str] = []
	if evaluated:
		engine_names = list(evaluated[0]["result"]["verdicts"].keys())

	verdict_distributions: dict[str, dict[str, int]] = {}
	core_distributions: dict[str, dict[str, int]] = {}
	for engine_name in engine_names:
		value_counts: dict[str, int] = {}
		core_counts: dict[str, int] = {core: 0 for core in CORE_ORDER}
		for entry in evaluated:
			verdict = entry["result"]["verdicts"][engine_name]
			value_counts[verdict["value"]] = value_counts.get(verdict["value"], 0) + 1
			core_counts[verdict["core"]] += 1
		verdict_distributions[engine_name] = value_counts
		core_distributions[engine_name] = core_counts

	core_totals: dict[str, int] = {core: 0 for core in CORE_ORDER}
	for core_counts in core_distributions.values():
		for core, count in core_counts.items():
			core_totals[core] += count

	single_engine = selected is not None and len(selected.selected_engine_ids) == 1
	unanimous_cases: list[dict[str, Any]] = []
	non_unanimous_cases: list[dict[str, Any]] = []
	core_agreement: list[dict[str, Any]] = []
	if not single_engine:
		# Cross-tradition agreement is meaningful only when at least two engines
		# are selected. A single-engine profile keeps its verdict and core
		# distributions, but reports no agreement statistics.
		for entry in evaluated:
			agreement = _agreement(entry, engine_names)
			core_agreement.append(dict(agreement))
			if agreement["unanimous"]:
				unanimous_cases.append(_reference(entry))
			else:
				non_unanimous_cases.append(_reference(entry))

	notes: list[str] = []
	if selected is None:
		for entry in evaluated:
			notes.extend(entry["result"]["consistency"])
	else:
		notes = selected_notes
	unique_notes: list[str] = []
	seen: set[str] = set()
	for note in notes:
		if note not in seen:
			seen.add(note)
			unique_notes.append(note)

	summary: dict[str, Any] = {
		"total_cases": len(cases),
		"evaluated": len(evaluated),
		"errors": len(cases) - len(evaluated),
		"verdict_distributions": verdict_distributions,
		"core_distributions": core_distributions,
		"core_totals": core_totals,
		"unanimous_cases": unanimous_cases,
		"non_unanimous_cases": non_unanimous_cases,
		"unanimous_count": len(unanimous_cases),
		"non_unanimous_count": len(non_unanimous_cases),
	}
	document: dict[str, Any] = {
		"schema_version": BATCH_SCHEMA_VERSION,
		"cases": cases,
		"summary": summary,
		"core_agreement": core_agreement,
		"consistency": unique_notes,
		"engine": {"version": __version__, "revision": engine_revision()},
	}
	if selected is None:
		return document

	undetermined_count = sum(1 for entry in cases if entry["status"] == "undetermined")
	error_count = sum(1 for entry in cases if entry["status"] == "error")
	summary["errors"] = error_count
	summary["undetermined"] = undetermined_count
	summary["agreement_scope"] = (
		"not_applicable_single_engine" if single_engine else "selected_profile"
	)
	summary["single_engine"] = single_engine
	summary["cross_tradition_agreement_applicable"] = not single_engine
	document["schema_version"] = BATCH_SELECTION_SCHEMA_VERSION
	document["profile"] = selected_metadata
	document["engine"] = revision_metadata()
	return document


__all__ = [
	"BATCH_SCHEMA_VERSION",
	"BATCH_SELECTION_SCHEMA_VERSION",
	"BatchCaseEntry",
	"BatchCoreAgreement",
	"BatchItem",
	"BatchSummary",
	"build_batch_document",
]
