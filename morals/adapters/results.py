# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Structured evaluation results shared by the CLI and other consumers.

This module is deliberately independent of the command-line interface. A future
MCP server or web page can build the same result document and read the same
verdict summary keys as the CLI and the audit record.

The verdict summary uses ``value`` / ``core`` / ``quality``. Those are the keys
the audit record already uses, so one structured document and an audit record
describe a verdict the same way.
"""

from typing import Any

from .._version import __version__
from ..philosophy.consistency import DEFAULT_CONSISTENCY_CHECKS
from ..philosophy.contracts import (
	PREMISE_CONTRACT_VERSION,
	builtin_engine_contracts,
)
from ..philosophy.engine import DecisionStatus, EngineDecision, EngineResult
from ..philosophy.premises import MoralContext
from ..philosophy.registry import DEFAULT_ENGINE_REGISTRY
from ..philosophy.runner import ProfileResult
from .assessment import assessment_document_from_case
from .revision import engine_revision

RESULT_SCHEMA_VERSION = "1"
# Version 2 records the judgment status, partial basis, execution path, and
# decisive/considered premises for every selected engine. The added keys are
# additive; a version-1 reader that ignores them still sees status and value.
PROFILE_RESULT_SCHEMA_VERSION = "2"

DEFAULT_ENGINE_NAMES = tuple(
	registration.contract.display_name for registration in DEFAULT_ENGINE_REGISTRY
)


def verdict_summary(results: dict[str, EngineResult]) -> dict[str, dict[str, str]]:
	"""Summarize engine results as JSON-friendly value/core/quality strings.

	Keys are the engine registry names, in the order the runner produced them.
	"""
	summary: dict[str, dict[str, str]] = {}
	for engine_name, result in results.items():
		summary[engine_name] = {
			"value": result["value_str"],
			"core": result["core"].name,
			"quality": result["quality"],
		}
	return summary


def build_result_document(
	label: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	consistency_log: list[str],
) -> dict[str, Any]:
	"""Build the versioned, machine-readable result document for one case.

	The document echoes the effective input premises and records the package
	version and engine source revision, so a reader can reproduce the run.
	This is the legacy complete-context result shape. The canonical 0.8 path
	uses :class:`~morals.application.evaluation_report.EvaluationReport`; a
	selected profile uses :func:`build_profile_result_document`.
	"""
	if tuple(results) != DEFAULT_ENGINE_NAMES:
		raise ValueError(
			"build_result_document is for the legacy complete-context profile; "
			"use build_profile_result_document or the evaluation report"
		)
	return {
		"schema_version": RESULT_SCHEMA_VERSION,
		"case": {
			"name": label,
			"premises": context.to_dict(),
		},
		"engine": {
			"version": __version__,
			"revision": engine_revision(),
		},
		"verdicts": verdict_summary(results),
		"consistency": list(consistency_log),
	}


def _readiness_document(decision: EngineDecision) -> dict[str, Any]:
	"""Return the document's readiness block for one selected engine."""
	if decision.status is DecisionStatus.DETERMINED:
		return {"ready": True}
	return {
		"ready": False,
		"missing": list(decision.missing),
		"constrained": list(decision.constrained),
		"inapplicable": list(decision.inapplicable),
	}


def _unresolved_outcome(decision: EngineDecision) -> str:
	"""Name why a decision has no verdict without conflating the reasons."""
	if decision.missing:
		return "missing"
	if decision.constrained:
		return "constrained"
	if decision.inapplicable:
		return "inapplicable"
	raise ValueError(f"Undetermined decision {decision.engine_id!r} has no unresolved premise")


def _decision_document(decision: EngineDecision) -> dict[str, Any]:
	"""Return one determined or undetermined verdict entry.

	A determined entry records the verdict and the execution path that produced
	it, including the judgment status so a conflict or an insufficient-
	information finding is never read as a determinate moral conclusion.
	"""
	if decision.status is DecisionStatus.UNDETERMINED:
		return {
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
	value = decision.value
	if value is None:  # Defensive; EngineDecision validates this.
		raise ValueError(f"Engine {decision.display_name!r} is determined without a value")
	judgment_status = (
		decision.judgment_status
		if decision.judgment_status is not None
		else value.judgment_status()
	)
	entry: dict[str, Any] = {
		"engine_id": decision.engine_id,
		"status": "determined",
		"outcome": "determined",
		"judgment_status": judgment_status.value,
		"partial_basis": decision.partial_basis,
		"value": str(value),
		"core": value.to_core().name,
		"quality": value.moral_quality(),
		"branch_id": decision.branch_id,
		"explanation": decision.explanation,
		"decisive_premises": list(decision.decisive_premises),
		"considered_premises": list(decision.considered_premises),
		"sources": list(decision.sources),
		"limitations": list(decision.limitations),
	}
	if decision.partial_basis:
		entry["missing"] = list(decision.missing)
		entry["constrained"] = list(decision.constrained)
		entry["inapplicable"] = list(decision.inapplicable)
	return entry


def build_profile_result_document(result: ProfileResult) -> dict[str, Any]:
	"""Build the versioned profile-result document for a selected run.

	The document records the actual action, the effective assessment,
	per-engine readiness, the selected identities, the premise-definition
	identities and interpretations, every determined or undetermined decision,
	and the consistency scope. The global revision covers the built-in
	philosophy source; custom implementation code is identified by its
	implementation ID and is explicitly outside that revision.
	"""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	registry_by_id = {
		registration.contract.engine_id: registration for registration in result.registrations
	}
	profile_engines: list[dict[str, Any]] = []
	for engine_id in result.profile.engine_ids:
		registration = registry_by_id[engine_id]
		contract = registration.contract
		profile_engines.append(
			{
				"id": contract.engine_id,
				"name": contract.display_name,
				"contract_version": contract.version,
				"implementation_id": registration.implementation_id,
				"canonical": registration.canonical,
				"revision_covered": registration.canonical,
			}
		)
	premises = [
		{
			"key": premise["key"],
			"version": premise["version"],
			"semantics_id": premise["semantics_id"],
			"owner": premise["owner"],
			"required_by": list(premise["required_by"]),
			"interpretations": dict(premise["interpretations"]),
		}
		for premise in result.profile.to_dict()["premises"]
	]
	assessed_definitions = sorted(
		(result.case.definitions[key].machine_dict() for key in result.case.assessed_keys()),
		key=lambda definition: definition["key"],
	)
	builtin_definitions = {
		binding.definition.key: binding.definition
		for contract in builtin_engine_contracts()
		for binding in contract.bindings
	}
	custom_definition_ids: set[str] = set()
	for key in result.case.assessed_keys():
		definition = result.case.definitions[key]
		builtin = builtin_definitions.get(key)
		if builtin is None or (
			builtin is not definition and not builtin.is_compatible_with(definition)
		):
			custom_definition_ids.add(definition.semantics_id)
	custom_definitions = sorted(custom_definition_ids)
	custom_implementations = sorted(
		{
			registration.implementation_id
			for registration in result.registrations
			if not registration.canonical
		}
	)
	return {
		"schema_version": PROFILE_RESULT_SCHEMA_VERSION,
		"document": "profile-result",
		"action": result.action,
		"case": {
			"name": result.label,
			"assessment": assessment_document_from_case(result.case),
			"definitions": assessed_definitions,
			"readiness": {
				decision.engine_id: _readiness_document(decision) for decision in result.decisions
			},
		},
		"consistency_definitions": [
			{
				"check_id": check.check_id,
				"premises": [definition.machine_dict() for definition in check.premises],
			}
			for check in DEFAULT_CONSISTENCY_CHECKS
		],
		"reproduction": {
			"custom_definitions": custom_definitions,
			"custom_implementations": custom_implementations,
			"note": (
				"Supply the named implementations and definitions. The engine revision "
				"identifies built-in source only and is not an authentication signature."
			),
		},
		"profile": {
			"engines": profile_engines,
			"premises": premises,
		},
		"verdicts": {
			decision.display_name: _decision_document(decision) for decision in result.decisions
		},
		"consistency": [
			{
				"check_id": note.check_id,
				"engine_ids": list(note.engine_ids),
				"scope": note.scope,
				"message": note.message,
			}
			for note in result.consistency_notes
		],
		"consistency_scope": {
			"selected_engines": list(result.consistency_scope.selected_engines),
			"checks_run": list(result.consistency_scope.checks_run),
			"checks_skipped": [
				{
					"check_id": skipped.check_id,
					"reason": skipped.reason,
					"detail": skipped.detail,
				}
				for skipped in result.consistency_scope.checks_skipped
			],
		},
		"engine": {
			"version": __version__,
			"revision": engine_revision(),
			"revision_scope": "builtin_engine_sources_only",
			"revision_authentication": False,
			"premise_contract_version": PREMISE_CONTRACT_VERSION,
		},
	}


__all__ = [
	"PROFILE_RESULT_SCHEMA_VERSION",
	"RESULT_SCHEMA_VERSION",
	"build_profile_result_document",
	"build_result_document",
	"verdict_summary",
]
