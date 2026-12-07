#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Engine identities, the immutable default registry, and selection rules.

A registration is a descriptor, not a live engine. The default registry holds
the eight canonical traditions in registry order. A runner creates its own
instances from the factories, so state cannot leak between runners. Custom
engines are registered on one runner and never mutate the default registry.
"""

import re
from dataclasses import dataclass
from typing import Any, Callable, Sequence

from .contracts import (
	ARISTOTELIAN_CONTRACT,
	CONTRACTUALIST_CONTRACT,
	ETHICS_OF_CARE_CONTRACT,
	KANTIAN_CONTRACT,
	NIETZSCHEAN_CONTRACT,
	PREMISE_DEFINITIONS,
	RAWLSIAN_CONTRACT,
	ROSSIAN_CONTRACT,
	UTILITARIAN_CONTRACT,
	EngineContract,
	PremiseBinding,
)
from .engine import MoralEngine
from .traditions import (
	AristotelianEngine,
	ContractualistEngine,
	EthicsOfCareEngine,
	KantianEngine,
	NietzscheanEngine,
	RawlsianEngine,
	RossianEngine,
	UtilitarianEngine,
)
from .values import PhilosophicalMoralValue

EngineFactory = Callable[[], MoralEngine[Any, Any]]


class EngineRegistrationError(ValueError):
	"""A custom engine cannot be registered with the requested identity."""


class EngineSelectionError(ValueError):
	"""A selected profile cannot be resolved."""


class UnknownEngineError(EngineSelectionError):
	"""A selection token names no registered engine."""


class AmbiguousEngineError(EngineSelectionError):
	"""A selection token matches more than one registered engine."""


@dataclass(frozen=True)
class EngineRegistration:
	"""One engine identity and the factory that produces its instance."""

	contract: EngineContract
	implementation_id: str
	engine_factory: EngineFactory
	canonical: bool = True

	def __post_init__(self) -> None:
		if not isinstance(self.contract, EngineContract):
			raise TypeError("contract must be an EngineContract")
		if not isinstance(self.implementation_id, str) or not self.implementation_id.strip():
			raise TypeError("implementation_id must be a non-empty string")
		if not callable(self.engine_factory):
			raise TypeError("engine_factory must be callable")
		if not isinstance(self.canonical, bool):
			raise TypeError("canonical must be a boolean")
		if self.canonical:
			engine_type = self.engine_factory
			if not isinstance(engine_type, type) or not issubclass(engine_type, MoralEngine):
				raise TypeError("a canonical registration needs an engine class factory")
			if engine_type.contract is not self.contract:
				raise ValueError("a canonical engine class must declare its registration contract")


DEFAULT_ENGINE_REGISTRY: tuple[EngineRegistration, ...] = (
	EngineRegistration(
		KANTIAN_CONTRACT,
		"morals.philosophy.traditions.kantian:KantianEngine",
		KantianEngine,
	),
	EngineRegistration(
		UTILITARIAN_CONTRACT,
		"morals.philosophy.traditions.utilitarian:UtilitarianEngine",
		UtilitarianEngine,
	),
	EngineRegistration(
		ARISTOTELIAN_CONTRACT,
		"morals.philosophy.traditions.aristotelian:AristotelianEngine",
		AristotelianEngine,
	),
	EngineRegistration(
		CONTRACTUALIST_CONTRACT,
		"morals.philosophy.traditions.contractualist:ContractualistEngine",
		ContractualistEngine,
	),
	EngineRegistration(
		ROSSIAN_CONTRACT,
		"morals.philosophy.traditions.rossian:RossianEngine",
		RossianEngine,
	),
	EngineRegistration(
		NIETZSCHEAN_CONTRACT,
		"morals.philosophy.traditions.nietzschean:NietzscheanEngine",
		NietzscheanEngine,
	),
	EngineRegistration(
		ETHICS_OF_CARE_CONTRACT,
		"morals.philosophy.traditions.ethics_of_care:EthicsOfCareEngine",
		EthicsOfCareEngine,
	),
	EngineRegistration(
		RAWLSIAN_CONTRACT,
		"morals.philosophy.traditions.rawlsian:RawlsianEngine",
		RawlsianEngine,
	),
)

DEFAULT_ENGINE_IDS: tuple[str, ...] = tuple(
	registration.contract.engine_id for registration in DEFAULT_ENGINE_REGISTRY
)
DEFAULT_DISPLAY_NAMES: tuple[str, ...] = tuple(
	registration.contract.display_name for registration in DEFAULT_ENGINE_REGISTRY
)

# Reserved regardless of which canonical engines a particular runner registers.
RESERVED_ENGINE_IDENTITIES = frozenset(DEFAULT_ENGINE_IDS) | frozenset(DEFAULT_DISPLAY_NAMES)


def default_engine_registrations() -> tuple[EngineRegistration, ...]:
	"""Return the eight canonical registration descriptors in registry order."""
	return DEFAULT_ENGINE_REGISTRY


def _slugify(name: str) -> str:
	"""Turn a display name into a stable lowercase engine ID."""
	slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
	if not slug:
		raise EngineRegistrationError(f"Cannot derive an engine ID from display name {name!r}")
	return slug


def _legacy_contract(name: str, engine_id: str) -> EngineContract:
	"""Describe a legacy complete-context engine conservatively."""
	return EngineContract(
		engine_id=engine_id,
		display_name=name,
		version="1",
		# The legacy adapter cannot know the engine's verdict enum in advance.
		verdict_type=PhilosophicalMoralValue,  # type: ignore[type-abstract]
		bindings=tuple(
			PremiseBinding(
				definition,
				definition.key,
				"Legacy complete-context engine; every v1 premise is required.",
			)
			for definition in PREMISE_DEFINITIONS.values()
		),
	)


def custom_registration(
	name: str,
	engine: MoralEngine[Any, Any],
) -> EngineRegistration:
	"""Validate a custom engine and return its registration descriptor."""
	if not isinstance(name, str) or not name.strip():
		raise TypeError("A custom engine needs a non-empty display name")
	if not isinstance(engine, MoralEngine):
		raise TypeError("A custom engine must subclass MoralEngine")
	if name in RESERVED_ENGINE_IDENTITIES:
		raise EngineRegistrationError(
			f"Engine {name!r} is already registered; a custom engine cannot reuse a "
			"canonical identity"
		)
	contract = engine.contract
	if contract is not None:
		if not isinstance(contract, EngineContract):
			raise TypeError("engine.contract must be an EngineContract")
		if contract.display_name != name:
			raise EngineRegistrationError(
				f"Registered name {name!r} does not match the contract display name "
				f"{contract.display_name!r}"
			)
		if (
			contract.engine_id in RESERVED_ENGINE_IDENTITIES
			or contract.display_name in RESERVED_ENGINE_IDENTITIES
		):
			raise EngineRegistrationError(
				f"Engine {name!r} reuses a canonical identity; a custom engine cannot "
				"stand in for a canonical implementation"
			)
		if contract.premise_type is None:
			raise EngineRegistrationError("A custom engine contract must declare a premise view")
		if type(engine).evaluate_case is MoralEngine.evaluate_case:
			raise EngineRegistrationError(
				"A custom engine that declares a contract must implement evaluate_case()"
			)
	else:
		if type(engine).evaluate is MoralEngine.evaluate:
			raise EngineRegistrationError(
				"A custom engine must implement evaluate_case() or evaluate()"
			)
		derived_id = _slugify(name)
		if derived_id in RESERVED_ENGINE_IDENTITIES:
			raise EngineRegistrationError(
				f"Engine {name!r} would acquire the reserved canonical identity {derived_id!r}"
			)
		contract = _legacy_contract(name, derived_id)
	implementation_id = f"{type(engine).__module__}:{type(engine).__qualname__}"
	return EngineRegistration(
		contract,
		implementation_id,
		lambda: engine,
		canonical=False,
	)


def validate_registrations(registrations: Sequence[EngineRegistration]) -> None:
	"""Reject duplicate or cross-ambiguous identities."""
	ids: set[str] = set()
	names: set[str] = set()
	for registration in registrations:
		contract = registration.contract
		if not registration.canonical and (
			contract.engine_id in RESERVED_ENGINE_IDENTITIES
			or contract.display_name in RESERVED_ENGINE_IDENTITIES
		):
			raise EngineRegistrationError(
				f"Custom engine {contract.display_name!r} reuses a reserved canonical identity"
			)
		if contract.engine_id in ids:
			raise EngineRegistrationError(f"Engine ID {contract.engine_id!r} is already registered")
		if contract.display_name in names:
			raise EngineRegistrationError(f"Engine {contract.display_name!r} is already registered")
		ids.add(contract.engine_id)
		names.add(contract.display_name)
	for registration in registrations:
		contract = registration.contract
		if contract.engine_id in names and contract.display_name != contract.engine_id:
			raise EngineRegistrationError(
				f"Engine ID {contract.engine_id!r} is also a display name; identities "
				"would be ambiguous"
			)
		if contract.display_name in ids and contract.display_name != contract.engine_id:
			raise EngineRegistrationError(
				f"Engine display name {contract.display_name!r} is also an engine ID; "
				"identities would be ambiguous"
			)


def resolve_contract_selection(
	tokens: Sequence[str], contracts: Sequence[EngineContract]
) -> tuple[EngineContract, ...]:
	"""Resolve IDs or exact display names to contracts in supplied order."""
	if isinstance(tokens, str):
		raise TypeError("Engine selection tokens must be a sequence of strings")
	if not tokens:
		raise EngineSelectionError("A profile must select at least one engine")
	selected: set[str] = set()
	for token in tokens:
		if not isinstance(token, str) or not token:
			raise TypeError("Engine selection tokens must be non-empty strings")
		matches = [
			contract
			for contract in contracts
			if token == contract.engine_id or token == contract.display_name
		]
		if not matches:
			available = ", ".join(contract.engine_id for contract in contracts)
			raise UnknownEngineError(f"Unknown engine {token!r}; available IDs: {available}")
		if len(matches) > 1:
			matched = ", ".join(contract.engine_id for contract in matches)
			raise AmbiguousEngineError(f"Engine identity {token!r} is ambiguous between: {matched}")
		selected.add(matches[0].engine_id)
	return tuple(contract for contract in contracts if contract.engine_id in selected)


def resolve_selection(
	tokens: Sequence[str], registrations: Sequence[EngineRegistration]
) -> tuple[str, ...]:
	"""Resolve IDs or exact display names to engine IDs in registry order."""
	contracts = tuple(registration.contract for registration in registrations)
	selected_contracts = resolve_contract_selection(tokens, contracts)
	selected_ids = {contract.engine_id for contract in selected_contracts}
	return tuple(
		registration.contract.engine_id
		for registration in registrations
		if registration.contract.engine_id in selected_ids
	)


__all__ = [
	"DEFAULT_DISPLAY_NAMES",
	"DEFAULT_ENGINE_IDS",
	"DEFAULT_ENGINE_REGISTRY",
	"RESERVED_ENGINE_IDENTITIES",
	"AmbiguousEngineError",
	"EngineFactory",
	"EngineRegistration",
	"EngineRegistrationError",
	"EngineSelectionError",
	"UnknownEngineError",
	"custom_registration",
	"default_engine_registrations",
	"resolve_contract_selection",
	"resolve_selection",
	"validate_registrations",
]
