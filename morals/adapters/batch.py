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

from typing import Any, Mapping, Optional, Sequence, TypedDict, Union

from .._version import __version__
from ..philosophy.assessment import AssessedCase
from ..philosophy.contracts import PremiseContractConflict
from ..philosophy.engine import DecisionStatus, EngineVerdictError
from ..philosophy.premises import MoralContext
from ..philosophy.runner import MoralEngineRunner
from .keyed import (
	KeyedCaseSource,
	assessed_definitions_document,
	case_document_from_input,
	evaluation_document,
	is_determinate_verdict,
	normalize_keyed_case,
)
from .results import build_profile_result_document, build_result_document
from .revision import engine_revision
from .selection import (
	revision_metadata,
	selected_runner,
	selection_metadata,
)

BATCH_SCHEMA_VERSION = "1"

# A selected profile has its own version. A batch without engine_ids keeps the
# version-1 document shape so saved aggregates still load.
BATCH_SELECTION_SCHEMA_VERSION = "2"

# A keyed batch preserves per-engine statuses and never pools across
# evaluands or declared case profiles.
BATCH_KEYED_SCHEMA_VERSION = "4"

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
	"""Build the versioned batch document for legacy complete-context items.

	The keyed batch is :func:`build_keyed_batch_document`. A corrected engine
	whose contract needs keyed premises is undetermined for a complete context
	and raises rather than receiving a default.

	Every item appears in ``cases`` in its original order. Without
	``engine_ids`` the document keeps the version-1 shape and evaluates the
	valid items with one canonical runner; each item still builds a fresh
	complete-context snapshot.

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


class KeyedBatchFailure(TypedDict, total=False):
	"""One batch input that could not be read or parsed.

	A failure is different from an evaluation error: no case document or
	assessed case was built, so the entry carries the source and every error
	that stopped it. It never joins a profile/evaluand group.
	"""

	label: str
	source: str
	errors: list[str]


class KeyedBatchCaseEntry(TypedDict, total=False):
	"""One keyed case in the batch document.

	``status`` is ``determined``, ``partial``, ``undetermined``, or ``error``.
	An evaluation error keeps the case document for investigation. A partial
	case has at least one determined and one undetermined selected engine.
	"""

	index: int
	name: str
	source: str
	group: int
	status: str
	errors: list[str]
	case: dict[str, Any]
	definitions: list[dict[str, Any]]
	verdicts: dict[str, dict[str, Any]]
	consistency: list[dict[str, Any]]
	consistency_scope: dict[str, Any]


class KeyedBatchGroup(TypedDict, total=False):
	"""One aggregation group: the same declared profile and evaluand.

	Verdict and core distributions are computed only inside a group. Two cases
	with different actions or different declared profiles are never pooled.
	"""

	index: int
	profile: Optional[str]
	evaluand: str
	case_indices: list[int]
	evaluated: int
	errors: int
	status_counts: dict[str, int]
	engine_status: dict[str, dict[str, int]]
	verdict_distributions: dict[str, dict[str, int]]
	core_distributions: dict[str, dict[str, int]]
	aggregation_scope: str


class KeyedBatchSummary(TypedDict, total=False):
	"""Descriptive counts across keyed cases, without cross-group pooling."""

	total_cases: int
	evaluated: int
	errors: int
	determined: int
	partial: int
	undetermined: int
	groups: int
	aggregation_scope: str
	verdict_distributions_scope: str


# A batch item is either a valid case source or an input failure record.
KeyedBatchEntrySource = Union[KeyedCaseSource, KeyedBatchFailure]


def _empty_status_counts() -> dict[str, int]:
	"""Return zero counts for every keyed case status, keeping reasons apart."""
	return {
		"determined": 0,
		"partial": 0,
		"undetermined": 0,
		"inapplicable": 0,
		"constrained": 0,
		"error": 0,
	}


def _keyed_group_document(
	index: int,
	profile: Optional[str],
	evaluand: str,
) -> dict[str, Any]:
	"""Return one empty aggregation group."""
	return {
		"index": index,
		"profile": profile,
		"evaluand": evaluand,
		"case_indices": [],
		"evaluated": 0,
		"errors": 0,
		"status_counts": _empty_status_counts(),
		"engine_status": {},
		"verdict_distributions": {},
		"core_distributions": {},
		"aggregation_scope": "same_declared_profile_and_evaluand_only",
	}


def _aggregate_keyed_group(
	group: dict[str, Any],
	cases: Sequence[dict[str, Any]],
	engine_names: Sequence[str],
) -> None:
	"""Fill one group's status and per-engine distributions in place."""
	evaluated_entries = [
		cases[index] for index in group["case_indices"] if cases[index]["status"] != "error"
	]
	status_counts = _empty_status_counts()
	for index in group["case_indices"]:
		status_counts[cases[index]["status"]] += 1

	engine_status: dict[str, dict[str, int]] = {}
	verdict_distributions: dict[str, dict[str, int]] = {}
	core_distributions: dict[str, dict[str, int]] = {}
	for display_name in engine_names:
		determined = 0
		missing = 0
		constrained = 0
		inapplicable = 0
		non_determinate = 0
		value_counts: dict[str, int] = {}
		core_counts: dict[str, int] = {core: 0 for core in CORE_ORDER}
		for entry in evaluated_entries:
			verdict = entry["verdicts"][display_name]
			if verdict["status"] == "undetermined":
				outcome = verdict.get("outcome")
				if outcome == "inapplicable":
					inapplicable += 1
				elif outcome == "constrained":
					constrained += 1
				else:
					missing += 1
				continue
			if not is_determinate_verdict(verdict):
				# A determined engine can publish a conflict or an unresolved
				# judgment. It is reported separately and never counted in the
				# GOOD/BAD/NEUTRAL distributions.
				non_determinate += 1
				continue
			determined += 1
			value_counts[verdict["value"]] = value_counts.get(verdict["value"], 0) + 1
			core_counts[verdict["core"]] += 1
		engine_status[display_name] = {
			"determined": determined,
			"non_determinate": non_determinate,
			"undetermined": missing + constrained + inapplicable,
			"missing": missing,
			"constrained": constrained,
			"inapplicable": inapplicable,
		}
		verdict_distributions[display_name] = value_counts
		core_distributions[display_name] = core_counts

	group["evaluated"] = len(evaluated_entries)
	group["errors"] = status_counts["error"]
	group["status_counts"] = status_counts
	group["engine_status"] = engine_status
	group["verdict_distributions"] = verdict_distributions
	group["core_distributions"] = core_distributions


def build_keyed_batch_document(
	items: Sequence[KeyedBatchEntrySource],
	runner: MoralEngineRunner,
	*,
	sources: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
	"""Build the version-4 batch document for keyed-premise cases.

	Every valid case is evaluated through :meth:`MoralEngineRunner.run_case`,
	and every selected engine keeps its determined verdict or its undetermined
	status. Cases are grouped by their declared case profile and evaluand (the
	action text). Verdict and core distributions are computed only within a
	group, so unrelated actions or profile versions are never pooled.

	A :class:`KeyedBatchFailure` records an input that could not be read or
	parsed. It appears as an error entry but does not join a group, because it
	has no known profile or evaluand. An expected contract conflict or
	arithmetic failure is isolated to its case. An engine verdict-contract
	failure is an implementation error and is not swallowed.
	"""
	if not isinstance(runner, MoralEngineRunner):
		raise TypeError("runner must be a MoralEngineRunner")
	if isinstance(items, (str, bytes)) or not isinstance(items, Sequence):
		raise TypeError("items must be a sequence of AssessedCase, LoadedCase, or failure records")
	if not items:
		raise ValueError("A keyed batch needs at least one case.")
	if sources is not None:
		if isinstance(sources, (str, bytes)) or not isinstance(sources, Sequence):
			raise TypeError("sources must be a sequence of source labels")
		if len(sources) != len(items):
			raise ValueError("sources must contain one label per batch item.")
		if not all(isinstance(source, str) and source for source in sources):
			raise TypeError("source labels must be non-empty strings")

	cases: list[dict[str, Any]] = []
	group_index_by_key: dict[tuple[Optional[str], str], int] = {}
	groups: list[dict[str, Any]] = []
	for index, source in enumerate(items):
		if isinstance(source, Mapping):
			if "errors" not in source:
				raise TypeError("a batch failure record needs an errors list")
			errors = source.get("errors")
			if not isinstance(errors, list) or not all(isinstance(error, str) for error in errors):
				raise TypeError("a batch failure record's errors must be a list of strings")
			label = source.get("label", f"case {index}")
			source_name = source.get("source", label)
			if not isinstance(label, str) or not label:
				raise TypeError("a batch failure label must be a non-empty string")
			if not isinstance(source_name, str) or not source_name:
				raise TypeError("a batch failure source must be a non-empty string")
			cases.append(
				{
					"index": index,
					"name": label,
					"source": source_name,
					"status": "error",
					"errors": list(errors),
				}
			)
			continue
		item = normalize_keyed_case(source)
		source_name = sources[index] if sources is not None else item.case.label
		group_key = (item.profile, item.action)
		group_index = group_index_by_key.get(group_key)
		if group_index is None:
			group_index = len(groups)
			group_index_by_key[group_key] = group_index
			groups.append(_keyed_group_document(group_index, item.profile, item.action))
		groups[group_index]["case_indices"].append(index)

		entry: dict[str, Any] = {
			"index": index,
			"name": item.case.label,
			"source": source_name,
			"group": group_index,
			"case": case_document_from_input(item),
			"definitions": assessed_definitions_document(item.case),
		}
		try:
			result = runner.run_case(item.action, item.case)
		except EngineVerdictError:
			# An engine returning a value outside its declared verdict type is
			# an implementation failure, not an input failure.
			raise
		except (PremiseContractConflict, ArithmeticError) as error:
			entry["status"] = "error"
			entry["errors"] = [f"could not evaluate: {error}"]
			cases.append(entry)
			continue
		evaluation = evaluation_document(result)
		entry["status"] = evaluation["status"]
		entry["errors"] = []
		entry["verdicts"] = evaluation["verdicts"]
		entry["consistency"] = evaluation["consistency"]
		entry["consistency_scope"] = evaluation["consistency_scope"]
		cases.append(entry)

	engine_names = [contract.display_name for contract in runner.profile.engines]
	for group in groups:
		_aggregate_keyed_group(group, cases, engine_names)

	status_totals = _empty_status_counts()
	for entry in cases:
		status_totals[entry["status"]] += 1
	evaluated_judgments = 0
	determinate_judgments = 0
	non_determinate_judgments = 0
	undetermined_judgments = 0
	for entry in cases:
		for verdict in entry.get("verdicts", {}).values():
			evaluated_judgments += 1
			if verdict.get("status") != "determined":
				undetermined_judgments += 1
			elif is_determinate_verdict(verdict):
				determinate_judgments += 1
			else:
				non_determinate_judgments += 1
	notes: list[str] = []
	for entry in cases:
		notes.extend(note["message"] for note in entry.get("consistency", []))
	unique_notes: list[str] = []
	seen: set[str] = set()
	for note in notes:
		if note not in seen:
			seen.add(note)
			unique_notes.append(note)

	summary: dict[str, Any] = {
		"total_cases": len(cases),
		"evaluated": len(cases) - status_totals["error"],
		"errors": status_totals["error"],
		"determined": status_totals["determined"],
		"partial": status_totals["partial"],
		"undetermined": status_totals["undetermined"],
		"inapplicable": status_totals["inapplicable"],
		"constrained": status_totals["constrained"],
		"evaluated_judgments": evaluated_judgments,
		"determinate_judgments": determinate_judgments,
		"non_determinate_judgments": non_determinate_judgments,
		"undetermined_judgments": undetermined_judgments,
		"groups": len(groups),
		"aggregation_scope": "same_declared_profile_and_evaluand_only",
		"verdict_distributions_scope": "grouped_not_pooled",
	}
	return {
		"schema_version": BATCH_KEYED_SCHEMA_VERSION,
		"document": "keyed-batch",
		"profile": selection_metadata(runner),
		"cases": cases,
		"groups": groups,
		"summary": summary,
		"consistency": unique_notes,
		"engine": revision_metadata(),
	}


__all__ = [
	"BATCH_KEYED_SCHEMA_VERSION",
	"BATCH_SCHEMA_VERSION",
	"BATCH_SELECTION_SCHEMA_VERSION",
	"BatchCaseEntry",
	"BatchCoreAgreement",
	"BatchItem",
	"BatchSummary",
	"KeyedBatchCaseEntry",
	"KeyedBatchEntrySource",
	"KeyedBatchFailure",
	"KeyedBatchGroup",
	"KeyedBatchSummary",
	"build_batch_document",
	"build_keyed_batch_document",
]
