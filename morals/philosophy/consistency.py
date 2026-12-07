#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Scoped consistency checks across selected engine decisions.

A check declares the engines and premises it actually needs. It runs only
when they are available, and a skipped check is recorded with a reason rather
than treated as a passing check. A premise whose definition is not compatible
with the check's expected definition is skipped as ``premise_incompatible``;
a matching key alone is not enough. Findings are observations about the
selected predicates, not proofs that the traditions agree or disagree.
"""

from dataclasses import dataclass
from typing import Callable, Mapping, Optional, Sequence

from .assessment import PremiseCase
from .contracts import (
	PREMISE_AGENT_TYPE,
	PREMISE_NET_UTILITY,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	PremiseDefinition,
)
from .engine import DecisionStatus, EngineDecision
from .premises import AgentType
from .registry import DEFAULT_ENGINE_IDS
from .values import AristotelianMoralValue, CareMoralValue, MoralValue, RossianMoralValue

SKIP_REASONS = (
	"engine_not_selected",
	"engine_undetermined",
	"premise_not_exact",
	"premise_incompatible",
	"default_engines_not_selected",
)


@dataclass(frozen=True)
class SkippedCheck:
	"""Why one consistency check did not run."""

	check_id: str
	reason: str
	detail: str = ""

	def __post_init__(self) -> None:
		if not isinstance(self.check_id, str) or not self.check_id:
			raise TypeError("check_id must be a non-empty string")
		if self.reason not in SKIP_REASONS:
			raise ValueError(f"Unknown skip reason {self.reason!r}")
		if not isinstance(self.detail, str):
			raise TypeError("detail must be a string")


@dataclass(frozen=True)
class ConsistencyScope:
	"""What the consistency pass could and could not check."""

	selected_engines: tuple[str, ...]
	checks_run: tuple[str, ...]
	checks_skipped: tuple[SkippedCheck, ...]

	def __post_init__(self) -> None:
		if not isinstance(self.selected_engines, tuple):
			raise TypeError("selected_engines must be a tuple")
		if not isinstance(self.checks_run, tuple):
			raise TypeError("checks_run must be a tuple")
		if not isinstance(self.checks_skipped, tuple) or not all(
			isinstance(skipped, SkippedCheck) for skipped in self.checks_skipped
		):
			raise TypeError("checks_skipped must be a tuple of SkippedCheck values")


@dataclass(frozen=True)
class ConsistencyNote:
	"""One recorded cross-engine observation."""

	check_id: str
	engine_ids: tuple[str, ...]
	scope: str
	message: str

	def __post_init__(self) -> None:
		if not isinstance(self.check_id, str) or not self.check_id:
			raise TypeError("check_id must be a non-empty string")
		if not isinstance(self.engine_ids, tuple) or not all(
			isinstance(engine_id, str) for engine_id in self.engine_ids
		):
			raise TypeError("engine_ids must be a tuple of strings")
		if self.scope not in ("selected_profile", "default_engines"):
			raise ValueError("scope must be 'selected_profile' or 'default_engines'")
		if not isinstance(self.message, str) or not self.message:
			raise TypeError("message must be a non-empty string")


@dataclass(frozen=True)
class ConsistencyCheck:
	"""One consistency predicate and the inputs it requires."""

	check_id: str
	engine_ids: tuple[str, ...]
	premises: tuple[PremiseDefinition, ...]
	requires_default_engines: bool
	describe: Callable[[Mapping[str, EngineDecision], PremiseCase, str], Optional[str]]

	def __post_init__(self) -> None:
		if not isinstance(self.check_id, str) or not self.check_id:
			raise TypeError("check_id must be a non-empty string")
		if not isinstance(self.engine_ids, tuple) or not self.engine_ids:
			raise TypeError("engine_ids must be a non-empty tuple")
		if not isinstance(self.premises, tuple):
			raise TypeError("premises must be a tuple")
		if not isinstance(self.requires_default_engines, bool):
			raise TypeError("requires_default_engines must be a boolean")
		if not callable(self.describe):
			raise TypeError("describe must be callable")


def _kantian_contractualist(
	decisions: Mapping[str, EngineDecision], case: PremiseCase, action: str
) -> Optional[str]:
	kantian = decisions["kantian"].value
	contractualist = decisions["contractualist"].value
	if kantian is None or contractualist is None:
		return None
	kantian_core = kantian.to_core()
	contractualist_core = contractualist.to_core()
	trust_change = case.exact_value("cooperative_outcome.societal_trust_change")
	if kantian_core != contractualist_core and abs(trust_change) < 5:
		return (
			f"Kantian-Contractualist divergence: {kantian_core.name} vs "
			f"{contractualist_core.name} for action '{action}' with low trust impact"
		)
	return None


def _utilitarian_rawlsian(
	decisions: Mapping[str, EngineDecision], case: PremiseCase, action: str
) -> Optional[str]:
	utilitarian = decisions["utilitarian"].value
	rawlsian = decisions["rawlsian"].value
	if utilitarian is None or rawlsian is None:
		return None
	if utilitarian.to_core() is MoralValue.GOOD and rawlsian.to_core() is MoralValue.BAD:
		net_utility = case.exact_value("consequences.net_utility")
		return (
			"Utilitarian-Rawlsian tension: Utility achieved through unjust "
			f"distribution in action '{action}' (net utility: {net_utility})"
		)
	return None


def _virtue_care(
	decisions: Mapping[str, EngineDecision], case: PremiseCase, action: str
) -> Optional[str]:
	aristotelian = decisions["aristotelian"].value
	care = decisions["ethics_of_care"].value
	if aristotelian is None or care is None:
		return None
	agent_type = case.exact_value("agent.agent_type")
	if (
		aristotelian == AristotelianMoralValue.VIRTUOUS
		and care == CareMoralValue.UNCARING
		and agent_type in [AgentType.FRIEND, AgentType.FAMILY_MEMBER]
	):
		return (
			"Virtue-Care divergence: Virtuous action harms relationships "
			f"for action '{action}' involving close relations"
		)
	return None


def _rossian_uncertainty(
	decisions: Mapping[str, EngineDecision], case: PremiseCase, action: str
) -> Optional[str]:
	rossian = decisions["rossian"].value
	if rossian is None:
		return None
	non_neutral = 0
	for engine_id in DEFAULT_ENGINE_IDS:
		value = decisions[engine_id].value
		if value is not None and value.to_core() is not MoralValue.NEUTRAL:
			non_neutral += 1
	if rossian == RossianMoralValue.CONFLICTING and non_neutral >= 5:
		return (
			"Rossian uncertainty: at least five of the eight default engines return "
			f"a non-neutral verdict while Rossian reports a duty conflict for action "
			f"'{action}' (an observation, not proof of consensus)"
		)
	return None


DEFAULT_CONSISTENCY_CHECKS: tuple[ConsistencyCheck, ...] = (
	ConsistencyCheck(
		"kantian_contractualist_divergence",
		("kantian", "contractualist"),
		(PREMISE_SOCIETAL_TRUST_CHANGE,),
		False,
		_kantian_contractualist,
	),
	ConsistencyCheck(
		"utilitarian_rawlsian_tension",
		("utilitarian", "rawlsian"),
		(PREMISE_NET_UTILITY,),
		False,
		_utilitarian_rawlsian,
	),
	ConsistencyCheck(
		"virtue_care_divergence",
		("aristotelian", "ethics_of_care"),
		(PREMISE_AGENT_TYPE,),
		False,
		_virtue_care,
	),
	ConsistencyCheck(
		"rossian_uncertainty",
		("rossian",),
		(),
		True,
		_rossian_uncertainty,
	),
)


def _skip_reason(
	check: ConsistencyCheck,
	decisions: Mapping[str, EngineDecision],
	case: PremiseCase,
) -> Optional[SkippedCheck]:
	for engine_id in check.engine_ids:
		if engine_id not in decisions:
			return SkippedCheck(check.check_id, "engine_not_selected", engine_id)
		if decisions[engine_id].status is not DecisionStatus.DETERMINED:
			return SkippedCheck(check.check_id, "engine_undetermined", engine_id)
	for premise in check.premises:
		source_definition = case.definitions.get(premise.key)
		if source_definition is not None and not source_definition.is_compatible_with(premise):
			return SkippedCheck(check.check_id, "premise_incompatible", premise.key)
	for premise in check.premises:
		if not case.has_exact(premise.key):
			return SkippedCheck(check.check_id, "premise_not_exact", premise.key)
	if check.requires_default_engines:
		for engine_id in DEFAULT_ENGINE_IDS:
			if engine_id not in decisions:
				return SkippedCheck(check.check_id, "default_engines_not_selected", engine_id)
			if decisions[engine_id].status is not DecisionStatus.DETERMINED:
				return SkippedCheck(check.check_id, "engine_undetermined", engine_id)
	return None


def run_consistency_checks(
	checks: Sequence[ConsistencyCheck],
	decisions: Sequence[EngineDecision],
	case: PremiseCase,
	action: str,
	selected_engine_ids: tuple[str, ...],
) -> tuple[tuple[ConsistencyNote, ...], ConsistencyScope]:
	"""Run every check whose inputs are present and record the rest."""
	by_id = {decision.engine_id: decision for decision in decisions}
	notes: list[ConsistencyNote] = []
	checks_run: list[str] = []
	checks_skipped: list[SkippedCheck] = []
	for check in checks:
		skipped = _skip_reason(check, by_id, case)
		if skipped is not None:
			checks_skipped.append(skipped)
			continue
		checks_run.append(check.check_id)
		message = check.describe(by_id, case, action)
		if message is not None:
			notes.append(
				ConsistencyNote(
					check.check_id,
					check.engine_ids,
					"default_engines" if check.requires_default_engines else "selected_profile",
					message,
				)
			)
	return tuple(notes), ConsistencyScope(
		selected_engine_ids, tuple(checks_run), tuple(checks_skipped)
	)


__all__ = [
	"DEFAULT_CONSISTENCY_CHECKS",
	"ConsistencyCheck",
	"ConsistencyNote",
	"ConsistencyScope",
	"SkippedCheck",
	"run_consistency_checks",
]
