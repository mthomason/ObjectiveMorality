# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Shared selection metadata for the research adapters and audit records."""

from typing import Any, Optional, Sequence

from .._version import __version__
from ..philosophy.contracts import PREMISE_CONTRACT_VERSION
from ..philosophy.engine import DecisionStatus
from ..philosophy.registry import EngineSelectionError
from ..philosophy.runner import MoralEngineRunner, ProfileResult
from .revision import engine_revision

REVISION_SCOPE = "builtin_engine_sources_only"
REVISION_AUTHENTICATION = False


def selected_runner(engine_ids: Optional[Sequence[str]]) -> MoralEngineRunner:
	"""Build a runner for an explicit selection, or the canonical profile."""
	try:
		if engine_ids is None:
			return MoralEngineRunner()
		return MoralEngineRunner(select=engine_ids)
	except EngineSelectionError as error:
		raise ValueError(str(error)) from error


def selection_metadata(runner: MoralEngineRunner) -> dict[str, Any]:
	"""Return the selected engines' identities in registry order."""
	by_id = {registration.contract.engine_id: registration for registration in runner.registrations}
	engines: list[dict[str, Any]] = []
	for engine_id in runner.selected_engine_ids:
		registration = by_id[engine_id]
		contract = registration.contract
		engines.append(
			{
				"id": contract.engine_id,
				"name": contract.display_name,
				"contract_version": contract.version,
				"implementation_id": registration.implementation_id,
				"canonical": registration.canonical,
				"revision_covered": registration.canonical,
			}
		)
	return {"engine_ids": list(runner.selected_engine_ids), "engines": engines}


def revision_metadata() -> dict[str, Any]:
	"""Return honest source-identification metadata for a selected run."""
	return {
		"version": __version__,
		"revision": engine_revision(),
		"revision_scope": REVISION_SCOPE,
		"revision_authentication": REVISION_AUTHENTICATION,
		"premise_contract_version": PREMISE_CONTRACT_VERSION,
	}


def decision_verdicts(result: ProfileResult) -> dict[str, dict[str, str]]:
	"""Return legacy verdict entries for a determined complete profile result."""
	verdicts: dict[str, dict[str, str]] = {}
	for decision in result.decisions:
		if decision.status is DecisionStatus.UNDETERMINED:
			raise ValueError(
				f"Selected engine {decision.display_name!r} is undetermined for a "
				"complete case; this adapter requires a determined profile."
			)
		value = decision.value
		if value is None:  # Defensive; EngineDecision validates this.
			raise ValueError(f"Engine {decision.display_name!r} has no verdict")
		verdicts[decision.display_name] = {
			"value": str(value),
			"core": value.to_core().name,
			"quality": value.moral_quality(),
		}
	return verdicts


def scope_document(result: ProfileResult) -> dict[str, Any]:
	"""Return the structured consistency scope of a profile result."""
	scope = result.consistency_scope
	return {
		"selected_engines": list(scope.selected_engines),
		"checks_run": list(scope.checks_run),
		"checks_skipped": [
			{
				"check_id": skipped.check_id,
				"reason": skipped.reason,
				"detail": skipped.detail,
			}
			for skipped in scope.checks_skipped
		],
	}


__all__ = [
	"REVISION_AUTHENTICATION",
	"REVISION_SCOPE",
	"decision_verdicts",
	"revision_metadata",
	"scope_document",
	"selected_runner",
	"selection_metadata",
]
