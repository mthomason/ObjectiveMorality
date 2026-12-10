#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Shared helpers for the keyed-premise comparison, sweep, and batch adapters.

A keyed case carries an :class:`AssessedCase`, the action text the engines
receive, and an optional declared case profile. These helpers normalize the two
accepted inputs (an assessed case or a loaded case document), serialize the case
document, and describe a profile result without inventing a verdict for an
undetermined engine.

They contain no philosophical rule and no command-line behavior.
"""

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping, Optional, Union

from ..philosophy.assessment import AssessedCase
from ..philosophy.engine import DecisionStatus, EngineDecision
from ..philosophy.runner import ProfileResult
from .case_document import CASE_DOCUMENT_FORMAT, CASE_DOCUMENT_VERSION, LoadedCase
from .selection import scope_document

# A keyed adapter accepts a bare assessed case or a loaded keyed case document.
KeyedCaseSource = Union[AssessedCase, LoadedCase]


@dataclass(frozen=True)
class KeyedCaseInput:
	"""One keyed case with the action and declared profile it belongs to."""

	label: str
	action: str
	case: AssessedCase
	profile: Optional[str] = None
	citations: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

	def __post_init__(self) -> None:
		if not isinstance(self.label, str) or not self.label.strip():
			raise TypeError("label must be a non-empty string")
		if not isinstance(self.action, str) or not self.action.strip():
			raise TypeError("action must be a non-empty string")
		if not isinstance(self.case, AssessedCase):
			raise TypeError("case must be an AssessedCase")
		if self.profile is not None and (
			not isinstance(self.profile, str) or not self.profile.strip()
		):
			raise TypeError("profile must be a non-empty string or None")
		if not isinstance(self.citations, Mapping):
			raise TypeError("citations must be a mapping")
		frozen: dict[str, tuple[str, ...]] = {}
		for key, values in self.citations.items():
			if not isinstance(key, str) or not key:
				raise TypeError("citation keys must be non-empty strings")
			if not isinstance(values, tuple) or not all(
				isinstance(value, str) and value for value in values
			):
				raise TypeError(f"citations for {key!r} must be a tuple of source IDs")
			frozen[key] = values
		object.__setattr__(self, "citations", MappingProxyType(frozen))


def normalize_keyed_case(
	source: KeyedCaseSource,
	action: Optional[str] = None,
) -> KeyedCaseInput:
	"""Normalize a bare assessed case or a loaded case document.

	For an :class:`AssessedCase` the label is also the action unless ``action``
	is supplied, because the selected-profile compatibility path has no separate
	action field. For a :class:`LoadedCase` the recorded action is used by
	default. An explicit ``action`` replaces the engine-facing text; it does not
	rewrite the case document's label.
	"""
	if isinstance(source, LoadedCase):
		actual_action = source.action if action is None else action
		return KeyedCaseInput(
			label=source.case.label,
			action=actual_action,
			case=source.case,
			profile=source.profile,
			citations=source.citations,
		)
	if isinstance(source, AssessedCase):
		actual_action = source.label if action is None else action
		return KeyedCaseInput(
			label=source.label,
			action=actual_action,
			case=source,
		)
	raise TypeError("source must be an AssessedCase or a LoadedCase")


def _case_entry_document(entry: dict[str, Any]) -> dict[str, Any]:
	"""Return one assessment entry in the keyed case document's input form.

	The case document records what the caller assessed, not the provenance
	field of the assessment-document family. That keeps the stored document
	parseable by the case loader and makes an audit replay use the same input
	shape the caller supplied.
	"""
	if "value" in entry:
		return {"value": entry["value"]}
	if "constraint" in entry:
		return {"constraint": entry["constraint"]}
	return {"inapplicable": entry["inapplicable"]}


def case_document_from_input(item: KeyedCaseInput) -> dict[str, Any]:
	"""Return the complete keyed case document for a normalized input.

	The document is the reproduction input: the effective assessments, the exact
	action the engines receive, the declared case profile (when present), and
	the recorded citations (when present). It uses the keyed case-document
	family, not the assessment-document family, so the case loader accepts it.
	"""
	if not isinstance(item, KeyedCaseInput):
		raise TypeError("item must be a KeyedCaseInput")
	assessment = item.case.to_document()
	document: dict[str, Any] = {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": assessment["label"],
		"action": item.action,
		"premises": {
			key: _case_entry_document(entry) for key, entry in assessment["premises"].items()
		},
	}
	if item.profile is not None:
		document["profile"] = item.profile
	if item.citations:
		document["citations"] = {key: list(values) for key, values in item.citations.items()}
	return document


def assessed_definitions_document(case: AssessedCase) -> list[dict[str, Any]]:
	"""Return the machine identity of every assessed premise, sorted by key."""
	if not isinstance(case, AssessedCase):
		raise TypeError("case must be an AssessedCase")
	return [case.definitions[key].machine_dict() for key in sorted(case.assessed_keys())]


def status_verdicts(result: ProfileResult) -> dict[str, dict[str, Any]]:
	"""Describe each selected engine's determined or undetermined outcome.

	A determined entry keeps the established ``value`` / ``core`` / ``quality``
	keys. An undetermined entry has ``status`` and the unresolved premise keys
	but no verdict keys, so it cannot be mistaken for a neutral value.
	"""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	verdicts: dict[str, dict[str, Any]] = {}
	for decision in result.decisions:
		if decision.status is DecisionStatus.UNDETERMINED:
			verdicts[decision.display_name] = {
				"engine_id": decision.engine_id,
				"status": "undetermined",
				"outcome": _unresolved_outcome(decision),
				"judgment_status": (
					decision.judgment_status.value
					if decision.judgment_status is not None
					else "undetermined"
				),
				"missing": list(decision.missing),
				"constrained": list(decision.constrained),
				"inapplicable": list(decision.inapplicable),
			}
			continue
		value = decision.value
		if value is None:  # Defensive; EngineDecision validates this.
			raise ValueError(f"Engine {decision.display_name!r} is determined without a verdict")
		verdicts[decision.display_name] = {
			"engine_id": decision.engine_id,
			"status": "determined",
			"outcome": "determined",
			"judgment_status": decision.judgment_status.value
			if decision.judgment_status is not None
			else value.judgment_status().value,
			"partial_basis": decision.partial_basis,
			"value": str(value),
			"core": value.to_core().name,
			"quality": value.moral_quality(),
			"decisive_premises": list(decision.decisive_premises),
			"considered_premises": list(decision.considered_premises),
			"sources": list(decision.sources),
			"limitations": list(decision.limitations),
		}
		if decision.partial_basis:
			verdicts[decision.display_name]["missing"] = list(decision.missing)
			verdicts[decision.display_name]["constrained"] = list(decision.constrained)
			verdicts[decision.display_name]["inapplicable"] = list(decision.inapplicable)
		if decision.branch_id:
			verdicts[decision.display_name]["branch_id"] = decision.branch_id
		if decision.explanation:
			verdicts[decision.display_name]["explanation"] = decision.explanation
	return verdicts


def _unresolved_outcome(decision: EngineDecision) -> str:
	"""Classify why a decision is undetermined without conflating the reasons."""
	if decision.missing:
		return "missing"
	if decision.constrained:
		return "constrained"
	if decision.inapplicable:
		return "inapplicable"
	# EngineDecision rejects an undetermined decision with no unresolved key.
	raise ValueError(f"Undetermined decision {decision.engine_id!r} has no unresolved premise")


def is_determinate_verdict(verdict: Mapping[str, Any]) -> bool:
	"""Return whether an entry reports a determinate judgment.

	The entry's ``status`` records whether the engine produced a verdict. A
	determined engine can still publish a non-determinate judgment, such as a
	Rossian conflict or a pragmatist incomplete inquiry. Comparisons, sweeps,
	and batch distributions must use the judgment status, not the execution
	status, so those findings are never counted as moral conclusions or
	projected onto the GOOD/BAD/NEUTRAL scale.
	"""
	return verdict["status"] == "determined" and verdict.get("judgment_status") == "determinate"


def status_signature(verdict: Mapping[str, Any]) -> tuple[Any, ...]:
	"""Return the full status and readiness identity of one verdict entry.

	Two ``undetermined`` entries can mean different things: an absent premise, a
	constraint that did not settle the value, or an inapplicable question. A
	comparison or sweep must not call those the same status merely because both
	lack a verdict.
	"""
	return (
		verdict["status"],
		verdict.get("judgment_status"),
		tuple(verdict.get("missing", ())),
		tuple(verdict.get("constrained", ())),
		tuple(verdict.get("inapplicable", ())),
	)


def case_status(verdicts: Mapping[str, Mapping[str, Any]]) -> str:
	"""Return the case-level outcome without collapsing its reason.

	``determined`` means every selected engine produced a verdict. ``partial``
	means at least one did and at least one did not. When no engine produced a
	verdict, the result is ``inapplicable``, ``constrained``, or ``undetermined``
	according to the unresolved kinds; mixed reasons remain ``undetermined``.
	"""
	statuses = [entry["status"] for entry in verdicts.values()]
	if not statuses:
		raise ValueError("an evaluation needs at least one selected engine")
	if all(status == "determined" for status in statuses):
		return "determined"
	if any(status == "determined" for status in statuses):
		return "partial"
	outcomes = {entry.get("outcome") for entry in verdicts.values()}
	if outcomes == {"inapplicable"}:
		return "inapplicable"
	if outcomes == {"constrained"}:
		return "constrained"
	return "undetermined"


def readiness_document(result: ProfileResult) -> dict[str, dict[str, Any]]:
	"""Return each selected engine's readiness for this case."""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	readiness: dict[str, dict[str, Any]] = {}
	for decision in result.decisions:
		if decision.status is DecisionStatus.DETERMINED:
			readiness[decision.engine_id] = {"ready": True}
			continue
		readiness[decision.engine_id] = {
			"ready": False,
			"missing": list(decision.missing),
			"constrained": list(decision.constrained),
			"inapplicable": list(decision.inapplicable),
		}
	return readiness


def consistency_document(result: ProfileResult) -> list[dict[str, Any]]:
	"""Return the structured consistency notes for one evaluation."""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	return [
		{
			"check_id": note.check_id,
			"engine_ids": list(note.engine_ids),
			"scope": note.scope,
			"message": note.message,
		}
		for note in result.consistency_notes
	]


def evaluation_document(result: ProfileResult) -> dict[str, Any]:
	"""Return the common status, verdict, consistency, and scope block."""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	verdicts = status_verdicts(result)
	return {
		"status": case_status(verdicts),
		"verdicts": verdicts,
		"consistency": consistency_document(result),
		"consistency_scope": scope_document(result),
	}


def validate_comparable_cases(left: AssessedCase, right: AssessedCase) -> None:
	"""Raise when the two cases give one premise key incompatible meanings.

	A key assessed on only one side is not a conflict, because the other side
	leaves it unknown. A key the two definitions maps share must name the same
	premise; a comparison must never present two different premises as one row.
	"""
	if not isinstance(left, AssessedCase) or not isinstance(right, AssessedCase):
		raise TypeError("left and right must be AssessedCase values")
	for key in sorted(set(left.definitions) & set(right.definitions)):
		left_definition = left.definitions[key]
		right_definition = right.definitions[key]
		if left_definition is right_definition:
			continue
		if left_definition.is_compatible_with(right_definition):
			continue
		fields = ", ".join(left_definition.compatibility_differences(right_definition))
		raise ValueError(
			f"Premise {key!r} has incompatible definitions on the two sides "
			f"({fields}); the comparison would compare different premises."
		)


def compatible_declared_profile(
	left: KeyedCaseInput,
	right: KeyedCaseInput,
) -> Optional[str]:
	"""Return the common declared case profile, or raise on a mismatch.

	Two cases may both omit a profile (the selected runner defines the profile),
	or both declare the same profile. One declared and one unspecified is
	ambiguous, not evidence of compatibility, so it is rejected rather than
	compared silently.
	"""
	if not isinstance(left, KeyedCaseInput) or not isinstance(right, KeyedCaseInput):
		raise TypeError("left and right must be KeyedCaseInput values")
	if left.profile is None and right.profile is None:
		return None
	if left.profile != right.profile:
		left_name = "no declared profile" if left.profile is None else repr(left.profile)
		right_name = "no declared profile" if right.profile is None else repr(right.profile)
		raise ValueError(
			"Cannot compare cases with different declared profiles: the left case has "
			f"{left_name} and the right case has {right_name}. Compare each profile group "
			"separately."
		)
	return left.profile


__all__ = [
	"KeyedCaseInput",
	"KeyedCaseSource",
	"assessed_definitions_document",
	"case_document_from_input",
	"case_status",
	"compatible_declared_profile",
	"consistency_document",
	"evaluation_document",
	"normalize_keyed_case",
	"readiness_document",
	"status_verdicts",
	"validate_comparable_cases",
]
