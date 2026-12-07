#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run selected engines through one evaluation core.

``run_case`` evaluates an :class:`AssessedCase` and returns a status-aware
:class:`ProfileResult`. ``run_engines`` is the complete-case compatibility
adapter: it evaluates a lightweight, validated context snapshot through the
same core and returns the existing ``dict[str, EngineResult]`` shape.
"""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping, Optional, Sequence

from .assessment import (
	AssessedCase,
	CompleteContextCase,
	PremiseCase,
	PremisesNotReady,
	Readiness,
	build_premise_view,
)
from .consistency import (
	DEFAULT_CONSISTENCY_CHECKS,
	ConsistencyNote,
	ConsistencyScope,
	run_consistency_checks,
)
from .contracts import EngineContract, ProfileContract, compose_engine_contracts
from .engine import (
	DecisionStatus,
	EngineDecision,
	EngineResult,
	EngineVerdictError,
	MoralEngine,
)
from .premises import MoralContext
from .registry import (
	DEFAULT_ENGINE_REGISTRY,
	EngineRegistration,
	EngineSelectionError,
	custom_registration,
	resolve_selection,
	validate_registrations,
)

DEFAULT_ENGINE_ENGINES: Mapping[str, MoralEngine[Any, Any]] = MappingProxyType(
	{
		registration.contract.display_name: registration.engine_factory()
		for registration in DEFAULT_ENGINE_REGISTRY
	}
)


def _canonical_registration_for(
	name: str, engine: MoralEngine[Any, Any]
) -> Optional[EngineRegistration]:
	"""Return the canonical descriptor when this is the canonical class."""
	for registration in DEFAULT_ENGINE_REGISTRY:
		if (
			registration.contract.display_name == name
			and type(engine) is registration.engine_factory
		):
			return registration
	return None


@dataclass(frozen=True)
class ProfileResult:
	"""The status-aware outcome of one selected-profile evaluation."""

	label: str
	action: str
	profile: ProfileContract
	registrations: tuple[EngineRegistration, ...]
	decisions: tuple[EngineDecision, ...]
	consistency_notes: tuple[ConsistencyNote, ...]
	consistency_scope: ConsistencyScope
	case: AssessedCase

	def __post_init__(self) -> None:
		if not isinstance(self.label, str):
			raise TypeError("label must be a string")
		if not isinstance(self.action, str):
			raise TypeError("action must be a string")
		if not isinstance(self.profile, ProfileContract):
			raise TypeError("profile must be a ProfileContract")
		if not isinstance(self.registrations, tuple) or not all(
			isinstance(registration, EngineRegistration) for registration in self.registrations
		):
			raise TypeError("registrations must be a tuple of EngineRegistration values")
		registration_ids = tuple(
			registration.contract.engine_id for registration in self.registrations
		)
		if registration_ids != self.profile.engine_ids:
			raise ValueError("registrations must follow the profile's engine order")
		registration_contracts = tuple(registration.contract for registration in self.registrations)
		if registration_contracts != self.profile.engines:
			raise ValueError("registration contracts must match the profile contracts")
		if not isinstance(self.decisions, tuple) or not all(
			isinstance(decision, EngineDecision) for decision in self.decisions
		):
			raise TypeError("decisions must be a tuple of EngineDecision values")
		if not isinstance(self.consistency_notes, tuple) or not all(
			isinstance(note, ConsistencyNote) for note in self.consistency_notes
		):
			raise TypeError("consistency_notes must be a tuple of ConsistencyNote values")
		if not isinstance(self.consistency_scope, ConsistencyScope):
			raise TypeError("consistency_scope must be a ConsistencyScope")
		if not isinstance(self.case, AssessedCase):
			raise TypeError("case must be an AssessedCase")
		if self.label != self.case.label:
			raise ValueError("label must be the case label")
		decision_ids = tuple(decision.engine_id for decision in self.decisions)
		if decision_ids != self.profile.engine_ids:
			raise ValueError("decisions must follow the profile's engine order")
		if self.consistency_scope.selected_engines != self.profile.engine_ids:
			raise ValueError("consistency scope must name the selected engines")
		registration_by_id = {
			registration.contract.engine_id: registration for registration in self.registrations
		}
		for decision in self.decisions:
			registration = registration_by_id[decision.engine_id]
			contract = registration.contract
			if decision.display_name != contract.display_name:
				raise ValueError("decision display names must match the contract names")
			if decision.status is DecisionStatus.DETERMINED:
				if decision.value is None or not isinstance(decision.value, contract.verdict_type):
					raise ValueError(
						f"determined decision for {decision.engine_id!r} does not match "
						"the contract's verdict type"
					)

	def decision(self, engine_id: str) -> EngineDecision:
		"""Return one engine's decision, or raise ``KeyError``."""
		for decision in self.decisions:
			if decision.engine_id == engine_id:
				return decision
		raise KeyError(engine_id)


@dataclass(frozen=True)
class _RunOutcome:
	"""The internal result of the shared evaluation core."""

	decisions: tuple[EngineDecision, ...]
	notes: tuple[ConsistencyNote, ...]
	scope: ConsistencyScope


def _undetermined_decision(contract: EngineContract, readiness: Readiness) -> EngineDecision:
	return EngineDecision._from_validated(
		contract.engine_id,
		contract.display_name,
		missing=readiness.missing,
		constrained=readiness.constrained,
		inapplicable=readiness.inapplicable,
	)


class MoralEngineRunner:
	"""One runner owns a registry, a selected profile, and its instance state."""

	engines: Mapping[str, MoralEngine[Any, Any]] = DEFAULT_ENGINE_ENGINES
	consistency_log: list[str]

	def __init__(
		self,
		engines: Optional[Mapping[str, MoralEngine[Any, Any]]] = None,
		select: Optional[Sequence[str]] = None,
	) -> None:
		self.consistency_log = []
		instances: dict[str, MoralEngine[Any, Any]] = {}
		if engines is None:
			registrations = list(DEFAULT_ENGINE_REGISTRY)
			for registration in registrations:
				instances[registration.contract.display_name] = registration.engine_factory()
		else:
			registrations = []
			for name, engine in engines.items():
				maybe_canonical = _canonical_registration_for(name, engine)
				if maybe_canonical is None:
					registered = custom_registration(name, engine)
				else:
					registered = maybe_canonical
				registrations.append(registered)
				instances[registered.contract.display_name] = engine
			if not registrations:
				raise ValueError("A runner needs at least one engine")
		validate_registrations(registrations)
		self._registrations: tuple[EngineRegistration, ...] = tuple(registrations)
		self._instances = instances
		self.engines = MappingProxyType(self._instances)
		self._selected_ids: Optional[tuple[str, ...]] = None
		self._profile = self._compose_all()
		if select is not None:
			self.select(select)

	@property
	def profile(self) -> ProfileContract:
		"""Return the composed profile for the current selection."""
		return self._profile

	@property
	def registrations(self) -> tuple[EngineRegistration, ...]:
		"""Return this runner's registration descriptors in registry order."""
		return self._registrations

	@property
	def selected_engine_ids(self) -> tuple[str, ...]:
		"""Return the selected engine IDs in registry order."""
		return self._profile.engine_ids

	def _compose_all(self) -> ProfileContract:
		return compose_engine_contracts(
			tuple(registration.contract for registration in self._registrations)
		)

	def _compose_ids(self, engine_ids: Sequence[str]) -> ProfileContract:
		selected = set(engine_ids)
		return compose_engine_contracts(
			tuple(
				registration.contract
				for registration in self._registrations
				if registration.contract.engine_id in selected
			)
		)

	def select(self, tokens: Sequence[str]) -> None:
		"""Replace the profile, validating every token atomically."""
		if isinstance(tokens, str):
			raise TypeError("select expects a sequence of engine IDs or display names")
		engine_ids = resolve_selection(tokens, self._registrations)
		profile = self._compose_ids(engine_ids)
		self._selected_ids = engine_ids
		self._profile = profile

	def register_engine(self, name: str, engine: MoralEngine[Any, Any]) -> None:
		"""Register one custom engine on this runner only.

		If no explicit selection has been made, the new engine joins the
		profile, preserving the previous behavior where a registered engine
		runs with the default profile. An explicit selection is unchanged.
		"""
		registration = custom_registration(name, engine)
		proposed = self._registrations + (registration,)
		validate_registrations(proposed)
		if self._selected_ids is None:
			proposed_profile = compose_engine_contracts(tuple(item.contract for item in proposed))
		else:
			proposed_profile = self._profile
		self._registrations = proposed
		self._instances[registration.contract.display_name] = engine
		self._profile = proposed_profile

	def _selected_registrations(self) -> tuple[EngineRegistration, ...]:
		by_id = {
			registration.contract.engine_id: registration for registration in self._registrations
		}
		return tuple(by_id[engine_id] for engine_id in self._profile.engine_ids)

	def _decision_for(
		self,
		registration: EngineRegistration,
		source: PremiseCase,
		action: str,
	) -> EngineDecision:
		contract = registration.contract
		engine = self._instances[contract.display_name]
		if contract.premise_type is None:
			readiness = source.readiness(contract)
			if not readiness.ready:
				return _undetermined_decision(contract, readiness)
			value = engine.evaluate(action, source.to_context())
		else:
			try:
				view = build_premise_view(contract, source)
			except PremisesNotReady as not_ready:
				return _undetermined_decision(contract, not_ready.readiness)
			value = engine.evaluate_case(action, view)
		if value is None or not isinstance(value, contract.verdict_type):
			actual = "None" if value is None else type(value).__name__
			raise EngineVerdictError(
				f"Engine {contract.display_name!r} returned {actual}; expected a "
				f"{contract.verdict_type.__name__} verdict"
			)
		return EngineDecision._from_validated(contract.engine_id, contract.display_name, value)

	def _evaluate_source(self, action: str, source: PremiseCase) -> _RunOutcome:
		self.consistency_log.clear()
		registrations = self._selected_registrations()
		for registration in registrations:
			source.validate_contract(registration.contract)
		decisions = tuple(
			self._decision_for(registration, source, action) for registration in registrations
		)
		notes, scope = run_consistency_checks(
			DEFAULT_CONSISTENCY_CHECKS,
			decisions,
			source,
			action,
			self._profile.engine_ids,
		)
		self.consistency_log.extend(note.message for note in notes)
		return _RunOutcome(decisions, notes, scope)

	def run_case(self, action: str, case: AssessedCase) -> ProfileResult:
		"""Evaluate an assessed case through the single evaluation core."""
		if not isinstance(action, str):
			raise TypeError("action must be a string")
		if not isinstance(case, AssessedCase):
			raise TypeError("case must be an AssessedCase")
		outcome = self._evaluate_source(action, case)
		return ProfileResult(
			case.label,
			action,
			self._profile,
			self._selected_registrations(),
			outcome.decisions,
			outcome.notes,
			outcome.scope,
			case,
		)

	def run_engines(self, action: str, context: MoralContext) -> dict[str, EngineResult]:
		"""Evaluate a complete context and return the version-1 result shape."""
		if not isinstance(action, str):
			raise TypeError("action must be a string")
		if not isinstance(context, MoralContext):
			raise TypeError("context must be a MoralContext")
		source = CompleteContextCase(context, action)
		outcome = self._evaluate_source(action, source)
		results: dict[str, EngineResult] = {}
		for decision in outcome.decisions:
			if decision.status is not DecisionStatus.DETERMINED:
				raise EngineSelectionError(
					f"Selected engine {decision.display_name!r} is undetermined for a "
					f"complete case: missing={list(decision.missing)}, "
					f"constrained={list(decision.constrained)}, "
					f"inapplicable={list(decision.inapplicable)}"
				)
			results[decision.display_name] = decision.to_result()
		return results


__all__ = ["MoralEngineRunner", "ProfileResult"]
