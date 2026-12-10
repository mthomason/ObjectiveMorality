#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Explicit finite premise domains and clearly labelled research presets.

The 0.7 analysis never invents a finite slice for an infinite contract domain.
A caller may supply an :class:`FiniteDomainDeclaration` (``EXPLICIT_FINITE``), or
choose a :class:`ResearchDomainPreset` returned by :func:`research_preset`
(``EXPERIMENTAL_PRESET``). There is no implicit preset and no default bound.

A declaration covers only the leaves it names. Boolean and enum leaves not named
by a declaration still use their full contract domain; integer, text, list, and
mapping leaves require an exact assessment or a declaration. The adapter, not
this module, validates declared values against the real premise definitions.

Streaming. A research preset is a lazy source: ``values_for`` returns a fresh
iterator, and ``size_for`` reports its mathematical cardinality without
materialising it. Explicit declarations hold caller-supplied tuples. The engine
adapter charges the cumulative ledger before processing each value; the preset
does not bypass that accounting.

The research presets are the declared finite slices used by the accepted 0.7
experiments. They are deliberately labelled, are never selected automatically,
and make no claim beyond their declared values.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import FrozenSet, Optional, Protocol, Tuple, Type, runtime_checkable

from ..computation import DomainStrategy
from ..philosophy.contracts import builtin_engine_contract
from ..philosophy.premises import (
	AgentType,
	DutyType,
	ImpactSubject,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	Vice,
	Virtue,
)


class InvalidDomainDeclaration(ValueError):
	"""A finite domain declaration is malformed."""


@runtime_checkable
class FiniteDomainSource(Protocol):
	"""A finite per-leaf value source for one engine analysis.

	``engine_id`` is ``None`` for a generic declaration and an engine ID for a
	preset pinned to one engine. ``values_for`` must return a fresh iterator;
	``size_for`` may return ``None`` when the size is not known without
	enumeration. The adapter is responsible for charging before consuming values.
	"""

	@property
	def engine_id(self) -> Optional[str]:
		"""The engine this source is pinned to, or ``None`` for any engine."""
		...

	@property
	def strategy(self) -> DomainStrategy:
		"""How the finite domain was obtained."""
		...

	@property
	def note(self) -> str:
		"""Human-readable provenance; required to be non-empty for presets."""
		...

	@property
	def order_sensitive(self) -> FrozenSet[str]:
		"""Leaves whose sequence order must not be assumed interchangeable."""
		...

	@property
	def leaves(self) -> Tuple[str, ...]:
		"""The premise keys this source covers."""
		...

	def values_for(self, leaf: str) -> Iterator[object]:
		"""Return a fresh iterator over the declared values for ``leaf``."""
		...

	def size_for(self, leaf: str) -> Optional[int]:
		"""Return the declared cardinality for ``leaf``, or ``None``.

		This is O(1) metadata: it must not enumerate, materialise, or perform
		expensive work. The adapter may consult it before charging the source;
		``values_for`` and every iterator pull are invoked only after a charge.
		"""
		...


@dataclass(frozen=True, eq=False)
class FiniteDomainDeclaration:
	"""A caller-supplied explicit finite domain.

	The outer mapping and every leaf tuple are copied; nested values are not
	deep-frozen here. The engine adapter treats each value as untrusted, freezes
	it with a cumulative ledger, and validates it against the real premise
	definition before it can enter an analysis.
	"""

	values: Mapping[str, Tuple[object, ...]]
	note: str = ""
	strategy: DomainStrategy = DomainStrategy.EXPLICIT_FINITE
	order_sensitive: FrozenSet[str] = frozenset()
	engine_id: Optional[str] = None

	def __post_init__(self) -> None:
		if self.engine_id is not None:
			if not isinstance(self.engine_id, str) or not self.engine_id:
				raise InvalidDomainDeclaration("engine_id must be a non-empty string or None")
		if not isinstance(self.strategy, DomainStrategy):
			raise TypeError("strategy must be a DomainStrategy")
		if self.strategy not in (
			DomainStrategy.EXPLICIT_FINITE,
			DomainStrategy.EXPERIMENTAL_PRESET,
		):
			raise InvalidDomainDeclaration(
				"a declaration is EXPLICIT_FINITE or EXPERIMENTAL_PRESET; "
				"CONTRACT_DOMAIN is resolved by the adapter"
			)
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")
		if self.strategy is DomainStrategy.EXPERIMENTAL_PRESET and not self.note.strip():
			raise InvalidDomainDeclaration("an experimental preset needs a provenance note")
		if not isinstance(self.values, Mapping) or not self.values:
			raise InvalidDomainDeclaration("values must be a non-empty mapping of leaf tuples")
		copied: dict[str, Tuple[object, ...]] = {}
		for leaf, values in self.values.items():
			if not isinstance(leaf, str) or not leaf:
				raise InvalidDomainDeclaration("every declared leaf must be a non-empty string")
			if not isinstance(values, tuple):
				raise InvalidDomainDeclaration(f"{leaf}: declared values must be a tuple")
			if not values:
				raise InvalidDomainDeclaration(f"{leaf}: a declared leaf domain must not be empty")
			copied[leaf] = values
		if not isinstance(self.order_sensitive, frozenset):
			raise TypeError("order_sensitive must be a frozenset")
		for leaf in self.order_sensitive:
			if not isinstance(leaf, str) or not leaf:
				raise InvalidDomainDeclaration("order_sensitive must contain leaf names")
			if leaf not in copied:
				raise InvalidDomainDeclaration(f"order_sensitive names undeclared leaf {leaf!r}")
		object.__setattr__(self, "values", MappingProxyType(copied))
		object.__setattr__(self, "order_sensitive", frozenset(self.order_sensitive))

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(self.values)

	def values_for(self, leaf: str) -> Iterator[object]:
		return iter(self.values[leaf])

	def size_for(self, leaf: str) -> Optional[int]:
		values = self.values.get(leaf)
		if values is None:
			return None
		return len(values)


@dataclass(frozen=True, eq=False)
class ResearchDomainPreset:
	"""A labelled, lazy finite slice used by the accepted 0.7 experiments.

	The iterator factories and cardinalities are computed without materialising
	the slice. A preset is never selected unless the caller passes it explicitly.
	"""

	engine_id: str
	note: str
	order_sensitive: FrozenSet[str]
	leaves: Tuple[str, ...]
	_factories: Mapping[str, Callable[[], Iterator[object]]]
	_sizes: Mapping[str, int]

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise InvalidDomainDeclaration("engine_id must be a non-empty string")
		if not isinstance(self.note, str) or not self.note.strip():
			raise InvalidDomainDeclaration("a research preset needs a provenance note")
		if not isinstance(self.leaves, tuple) or not all(
			isinstance(leaf, str) and leaf for leaf in self.leaves
		):
			raise InvalidDomainDeclaration("leaves must be a tuple of non-empty strings")
		try:
			contract = builtin_engine_contract(self.engine_id)
		except KeyError as error:
			raise InvalidDomainDeclaration(
				f"no built-in engine contract for preset engine {self.engine_id!r}"
			) from error
		expected = tuple(binding.definition.key for binding in contract.bindings)
		if self.leaves != expected:
			raise InvalidDomainDeclaration(
				f"preset leaves for {self.engine_id!r} must follow the contract binding order"
			)
		if not isinstance(self._factories, Mapping) or not isinstance(self._sizes, Mapping):
			raise TypeError("preset factories and sizes must be mappings")
		if set(self._factories) != set(self.leaves) or set(self._sizes) != set(self.leaves):
			raise InvalidDomainDeclaration(
				"preset factories and sizes must cover exactly the leaves"
			)
		for leaf, factory in self._factories.items():
			if not callable(factory):
				raise TypeError(f"{leaf}: preset factory must be callable")
		for leaf, size in self._sizes.items():
			if isinstance(size, bool) or not isinstance(size, int) or size < 0:
				raise InvalidDomainDeclaration(
					f"{leaf}: preset size must be a non-negative integer"
				)
		if not isinstance(self.order_sensitive, frozenset):
			raise TypeError("order_sensitive must be a frozenset")
		for leaf in self.order_sensitive:
			if leaf not in self.leaves:
				raise InvalidDomainDeclaration(f"order_sensitive names undeclared leaf {leaf!r}")
		object.__setattr__(self, "_factories", MappingProxyType(dict(self._factories)))
		object.__setattr__(self, "_sizes", MappingProxyType(dict(self._sizes)))
		object.__setattr__(self, "order_sensitive", frozenset(self.order_sensitive))

	@property
	def strategy(self) -> DomainStrategy:
		return DomainStrategy.EXPERIMENTAL_PRESET

	def values_for(self, leaf: str) -> Iterator[object]:
		return self._factories[leaf]()

	def size_for(self, leaf: str) -> Optional[int]:
		return self._sizes.get(leaf)


def _bool_values() -> Iterator[object]:
	yield False
	yield True


def _enum_values(enum_type: Type[Enum]) -> Iterator[object]:
	for member in enum_type:
		yield member


def _range_values(start: int, stop: int) -> Iterator[object]:
	for value in range(start, stop):
		yield value


def _literal_values(values: Tuple[object, ...]) -> Iterator[object]:
	for value in values:
		yield value


def _multiset_values(alphabet: Tuple[object, ...], max_length: int) -> Iterator[object]:
	yield ()
	for length in range(1, max_length + 1):
		for combination in itertools.combinations_with_replacement(alphabet, length):
			yield combination


def _subset_values(alphabet: Tuple[object, ...]) -> Iterator[object]:
	yield ()
	for length in range(1, len(alphabet) + 1):
		for combination in itertools.combinations(alphabet, length):
			yield combination


def _sequence_values(alphabet: Tuple[object, ...], max_length: int) -> Iterator[object]:
	yield ()
	for length in range(1, max_length + 1):
		for combination in itertools.product(alphabet, repeat=length):
			yield combination


def _impact_values() -> Iterator[object]:
	yield {}
	yield {ImpactSubject.CHILD: 1}


def _bool_source() -> Tuple[Callable[[], Iterator[object]], int]:
	return _bool_values, 2


def _enum_source(
	enum_type: Type[Enum],
) -> Tuple[Callable[[], Iterator[object]], int]:
	return (lambda: _enum_values(enum_type)), len(tuple(enum_type))


def _range_source(start: int, stop: int) -> Tuple[Callable[[], Iterator[object]], int]:
	return (lambda: _range_values(start, stop)), stop - start


def _literal_source(
	values: Tuple[object, ...],
) -> Tuple[Callable[[], Iterator[object]], int]:
	return (lambda: _literal_values(values)), len(values)


def _multiset_source(
	alphabet: Tuple[object, ...], max_length: int
) -> Tuple[Callable[[], Iterator[object]], int]:
	size = sum(math.comb(len(alphabet) + length - 1, length) for length in range(max_length + 1))
	return (lambda: _multiset_values(alphabet, max_length)), size


def _subset_source(
	alphabet: Tuple[object, ...],
) -> Tuple[Callable[[], Iterator[object]], int]:
	size = sum(math.comb(len(alphabet), length) for length in range(len(alphabet) + 1))
	return (lambda: _subset_values(alphabet)), size


def _sequence_source(
	alphabet: Tuple[object, ...], max_length: int
) -> Tuple[Callable[[], Iterator[object]], int]:
	size = sum(len(alphabet) ** length for length in range(max_length + 1))
	return (lambda: _sequence_values(alphabet, max_length)), size


def _impact_source() -> Tuple[Callable[[], Iterator[object]], int]:
	return _impact_values, 2


def _leaf(engine_id: str, field_name: str) -> str:
	"""Return the premise key bound to one engine field."""
	for binding in builtin_engine_contract(engine_id).bindings:
		if binding.field_name == field_name:
			return binding.definition.key
	raise KeyError(f"{engine_id!r} has no binding {field_name!r}")


def _preset(
	engine_id: str,
	note: str,
	sources: Mapping[str, Tuple[Callable[[], Iterator[object]], int]],
	order_sensitive: FrozenSet[str] = frozenset(),
) -> ResearchDomainPreset:
	contract = builtin_engine_contract(engine_id)
	expected = tuple(binding.definition.key for binding in contract.bindings)
	if set(sources) != set(expected):
		raise InvalidDomainDeclaration(
			f"preset for {engine_id!r} must cover exactly the contract leaves"
		)
	factories: dict[str, Callable[[], Iterator[object]]] = {}
	sizes: dict[str, int] = {}
	for leaf in expected:
		factory, size = sources[leaf]
		factories[leaf] = factory
		sizes[leaf] = size
	label = (
		"Experimental research preset: "
		+ note
		+ " Declared finite slice; not a claim over the full contract domain."
	)
	return ResearchDomainPreset(
		engine_id=engine_id,
		note=label,
		order_sensitive=order_sensitive,
		leaves=expected,
		_factories=factories,
		_sizes=sizes,
	)


def _kantian_preset() -> ResearchDomainPreset:
	return _preset(
		"kantian",
		"two booleans; the full declared domain.",
		{
			_leaf("kantian", "self_collapse"): _bool_source(),
			_leaf("kantian", "contradiction_in_will"): _bool_source(),
		},
	)


def _rawlsian_preset() -> ResearchDomainPreset:
	return _preset(
		"rawlsian",
		"trust change in [-3, 3]; the sign boundary 0 is included.",
		{_leaf("rawlsian", "societal_trust_change"): _range_source(-3, 4)},
	)


def _contractualist_preset() -> ResearchDomainPreset:
	return _preset(
		"contractualist",
		"breach bool x trust change in [-3, 3].",
		{
			_leaf("contractualist", "breach"): _bool_source(),
			_leaf("contractualist", "societal_trust_change"): _range_source(-3, 4),
		},
	)


def _utilitarian_preset() -> ResearchDomainPreset:
	return _preset(
		"utilitarian",
		"net_utility in [-6, 6] (truncation band around 0) x 3 horizons x "
		"net_flourishing in [-3, 3].",
		{
			_leaf("utilitarian", "net_utility"): _range_source(-6, 7),
			_leaf("utilitarian", "time_horizon"): _enum_source(TimeHorizon),
			_leaf("utilitarian", "net_flourishing"): _range_source(-3, 4),
		},
	)


def _aristotelian_preset() -> ResearchDomainPreset:
	return _preset(
		"aristotelian",
		"flourishing in [-2, 2] (sign/zero classes) x utility in [-3, 3] x "
		"3 horizons x stable x virtue/vice lists up to length 1.",
		{
			_leaf("aristotelian", "net_flourishing"): _range_source(-2, 3),
			_leaf("aristotelian", "net_utility"): _range_source(-3, 4),
			_leaf("aristotelian", "time_horizon"): _enum_source(TimeHorizon),
			_leaf("aristotelian", "stable"): _bool_source(),
			_leaf("aristotelian", "virtues"): _multiset_source(tuple(Virtue), 1),
			_leaf("aristotelian", "vices"): _multiset_source(tuple(Vice), 1),
		},
	)


def _rossian_preset() -> ResearchDomainPreset:
	return _preset(
		"rossian",
		"duty lists up to length 1, net_utility straddling the -10 cut, trust change "
		"straddling the -5 cut, relationships used only by length.",
		{
			_leaf("rossian", "duties_upheld"): _multiset_source(tuple(DutyType), 1),
			_leaf("rossian", "duties_violated"): _multiset_source(tuple(DutyType), 1),
			_leaf("rossian", "time_horizon"): _enum_source(TimeHorizon),
			_leaf("rossian", "agent_type"): _enum_source(AgentType),
			_leaf("rossian", "net_utility"): _literal_source((-12, -11, -10, 0, 10)),
			_leaf("rossian", "societal_trust_change"): _literal_source((-6, -5, -4, 0, 5)),
			_leaf("rossian", "relationships_affected"): _multiset_source(
				tuple(RelationshipType), 1
			),
		},
	)


def _nietzschean_preset() -> ResearchDomainPreset:
	return _preset(
		"nietzschean",
		"power at the 0/2/3/5 cuts, flourishing at 0/-5, trust at -3, lists by length.",
		{
			_leaf("nietzschean", "power_expression"): _literal_source((-1, 0, 1, 2, 3, 4, 5, 6)),
			_leaf("nietzschean", "net_flourishing"): _literal_source((-6, -5, -1, 0, 1)),
			_leaf("nietzschean", "societal_trust_change"): _literal_source((-4, -3, 0)),
			_leaf("nietzschean", "stable"): _bool_source(),
			_leaf("nietzschean", "breach"): _bool_source(),
			_leaf("nietzschean", "virtues"): _multiset_source(tuple(Virtue), 1),
			_leaf("nietzschean", "vices"): _multiset_source(tuple(Vice), 1),
		},
	)


def _care_preset() -> ResearchDomainPreset:
	return _preset(
		"ethics_of_care",
		"keyword presence (2) x impact-type subsets (64) x ordered relationship "
		"sequences up to length 2 x vulnerable-positive (2) x flourishing sign (2).",
		{
			_leaf("ethics_of_care", "action_description"): _literal_source(
				("an action that shows care", "a routine administrative filing")
			),
			_leaf("ethics_of_care", "impact_type"): _subset_source(tuple(RelationshipImpact)),
			_leaf("ethics_of_care", "relationships_affected"): _sequence_source(
				tuple(RelationshipType), 2
			),
			_leaf("ethics_of_care", "individual_impact"): _impact_source(),
			_leaf("ethics_of_care", "net_flourishing"): _literal_source((0, 1)),
		},
		order_sensitive=frozenset({_leaf("ethics_of_care", "relationships_affected")}),
	)


# No research preset is registered after the 0.8 corrections. Every preset
# below was written against a first-pass rule that the canonical engines no
# longer implement; binding one to a corrected contract would silently analyse
# the wrong premise fields. Callers supply an explicit finite declaration, or
# the analysis reports UNSUPPORTED. The builders remain for inspection and for a
# future audited preset, but none is selected by name.
_PRESET_BUILDERS: Mapping[str, Callable[[], ResearchDomainPreset]] = MappingProxyType({})


def research_preset(engine_id: str) -> ResearchDomainPreset:
	"""Return the accepted research preset for one engine.

	The result is an ``EXPERIMENTAL_PRESET`` with a provenance note. Callers must
	pass it explicitly; no code path selects it by default.
	"""
	try:
		builder = _PRESET_BUILDERS[engine_id]
	except KeyError:
		if _PRESET_BUILDERS:
			available = ", ".join(sorted(_PRESET_BUILDERS))
			suffix = f"; available: {available}"
		else:
			suffix = (
				"; no research preset is registered after the 0.8 corrections. "
				"Supply an explicit finite declaration."
			)
		raise KeyError(f"no research preset for engine {engine_id!r}{suffix}") from None
	return builder()


__all__ = [
	"FiniteDomainDeclaration",
	"FiniteDomainSource",
	"InvalidDomainDeclaration",
	"ResearchDomainPreset",
	"research_preset",
]
