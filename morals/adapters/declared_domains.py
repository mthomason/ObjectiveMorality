#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Explicit finite premise domains and clearly labelled research presets.

The analysis never invents a finite slice for an infinite contract domain.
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

Five research presets are registered for the corrected canonical contracts whose
bindings are honestly finite: Kantian, Aristotelian, Buddhist, Nietzschean, and
Rawlsian. Each is built from the current contract binding order, is labelled
``EXPERIMENTAL_PRESET`` with a version and its declared completion count, and is
never selected automatically. The Rawlsian preset declares both primary-goods
indices as ``{0, 1, 2}`` and says so explicitly; larger integers remain outside
the slice. No preset is registered for a contract with a text, list, or mapping
leaf, because no honest generic slice exists for those leaves.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import FrozenSet, Optional, Protocol, Tuple, Type, runtime_checkable

from ..computation import DomainStrategy
from ..philosophy.contracts import (
	BooleanType,
	EnumType,
	IntegerType,
	PremiseDefinition,
	builtin_engine_contract,
)

RESEARCH_PRESET_VERSION = "0.8-research-2"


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
	"""A labelled, lazy finite slice used by the accepted research experiments.

	The iterator factories and cardinalities are computed without materialising
	the slice. A preset is never selected unless the caller passes it explicitly.
	``version`` identifies the preset definition, not the engine contract; a
	preset is re-derived from the current contract bindings and its version must
	be bumped when its declared coverage changes.
	"""

	engine_id: str
	note: str
	order_sensitive: FrozenSet[str]
	leaves: Tuple[str, ...]
	_factories: Mapping[str, Callable[[], Iterator[object]]]
	_sizes: Mapping[str, int]
	version: str = RESEARCH_PRESET_VERSION

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise InvalidDomainDeclaration("engine_id must be a non-empty string")
		if not isinstance(self.note, str) or not self.note.strip():
			raise InvalidDomainDeclaration("a research preset needs a provenance note")
		if not isinstance(self.version, str) or not self.version.strip():
			raise InvalidDomainDeclaration("a research preset needs a non-empty version")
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

	@property
	def sizes(self) -> Mapping[str, int]:
		"""Return the declared cardinality of every covered leaf."""
		return self._sizes

	def total_size(self) -> int:
		"""Return the number of completions the preset declares."""
		total = 1
		for size in self._sizes.values():
			total *= size
		return total


def _bool_values() -> Iterator[object]:
	yield False
	yield True


def _enum_values(enum_type: Type[Enum]) -> Iterator[object]:
	for member in enum_type:
		yield member


def _literal_values(values: Tuple[object, ...]) -> Iterator[object]:
	for value in values:
		yield value


def _bool_source() -> Tuple[Callable[[], Iterator[object]], int]:
	return _bool_values, 2


def _enum_source(
	enum_type: Type[Enum],
) -> Tuple[Callable[[], Iterator[object]], int]:
	return (lambda: _enum_values(enum_type)), len(tuple(enum_type))


def _literal_source(
	values: Tuple[object, ...],
) -> Tuple[Callable[[], Iterator[object]], int]:
	return (lambda: _literal_values(values)), len(values)


def _source_for_definition(
	definition: PremiseDefinition,
	*,
	integer_values: Optional[Tuple[int, ...]],
) -> Tuple[Callable[[], Iterator[object]], int]:
	"""Return a lazy finite source for one real contract binding.

	A preset covers a binding only when its contract value type is finite:
	Boolean, enum, or an integer slice this preset declares explicitly. Text,
	list, and mapping leaves have no honest generic finite slice, so a preset
	builder refuses them instead of inventing one.
	"""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return _bool_source()
	if isinstance(value_type, EnumType):
		return _enum_source(value_type.enum_type)
	if isinstance(value_type, IntegerType):
		if integer_values is None:
			raise InvalidDomainDeclaration(
				f"{definition.key}: an integer binding needs an explicitly declared slice"
			)
		for value in integer_values:
			errors = definition.validate_value(value, definition.key)
			if errors:
				raise InvalidDomainDeclaration("; ".join(errors))
		return _literal_source(tuple(integer_values))
	raise InvalidDomainDeclaration(
		f"{definition.key}: a research preset is not honest for a "
		f"{type(value_type).__name__} leaf; declare exactly what is covered, or "
		"use an explicit finite declaration"
	)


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
		f"Experimental research preset (version {RESEARCH_PRESET_VERSION}): "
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
		version=RESEARCH_PRESET_VERSION,
	)


def _preset_from_bindings(
	engine_id: str,
	description: str,
	*,
	integer_values: Optional[Tuple[int, ...]] = None,
) -> ResearchDomainPreset:
	"""Build a preset from the engine's current canonical binding order.

	The builder reads each binding's real value type, so a contract change
	cannot leave the preset pointing at a removed field. It states the total
	declared cardinality in its note and exposes the per-leaf sizes.
	"""
	contract = builtin_engine_contract(engine_id)
	sources: dict[str, Tuple[Callable[[], Iterator[object]], int]] = {}
	total = 1
	for binding in contract.bindings:
		definition = binding.definition
		factory, size = _source_for_definition(
			definition,
			integer_values=integer_values,
		)
		sources[definition.key] = (factory, size)
		total *= size
	return _preset(
		engine_id,
		f"{description} Declared completions: {total}.",
		sources,
	)


def _kantian_preset() -> ResearchDomainPreset:
	return _preset_from_bindings(
		"kantian",
		"the corrected contract's five Boolean maxim tests and three-valued motive enum.",
	)


def _aristotelian_preset() -> ResearchDomainPreset:
	return _preset_from_bindings(
		"aristotelian",
		"the corrected contract's Boolean conditions plus the action-mean and "
		"desire-alignment enums.",
	)


def _buddhist_preset() -> ResearchDomainPreset:
	return _preset_from_bindings(
		"buddhist",
		"the corrected contract's ultimate-aim, act-intention, mental-root, "
		"foreseeable-harm, and precept-relation bindings.",
	)


def _nietzschean_preset() -> ResearchDomainPreset:
	return _preset_from_bindings(
		"nietzschean",
		"the corrected contract's indicator enums, four-valued rank order, and "
		"appropriation indicator.",
	)


def _rawlsian_preset() -> ResearchDomainPreset:
	return _preset_from_bindings(
		"rawlsian",
		"the corrected contract's three Boolean principle findings plus both "
		"primary-goods indices declared as {0, 1, 2}. Integer index values "
		"outside this slice remain unsupported.",
		integer_values=(0, 1, 2),
	)


# The five registered presets follow the current canonical contract bindings
# exactly. Each covers only finite Boolean, enum, or explicitly declared integer
# values; no preset is registered for a rule with text, list, or mapping leaves.
# Selection is always explicit through research_preset(engine_id).
_PRESET_BUILDERS: Mapping[str, Callable[[], ResearchDomainPreset]] = MappingProxyType(
	{
		"kantian": _kantian_preset,
		"aristotelian": _aristotelian_preset,
		"buddhist": _buddhist_preset,
		"nietzschean": _nietzschean_preset,
		"rawlsian": _rawlsian_preset,
	}
)


def research_preset(engine_id: str) -> ResearchDomainPreset:
	"""Return the accepted research preset for one engine.

	The result is an ``EXPERIMENTAL_PRESET`` with a provenance note, a preset
	version, per-leaf sizes, and its total declared cardinality. Callers must
	pass it explicitly; no code path selects it by default. An engine with a
	text, list, or mapping binding has no registered preset.
	"""
	try:
		builder = _PRESET_BUILDERS[engine_id]
	except KeyError:
		available = ", ".join(sorted(_PRESET_BUILDERS))
		raise KeyError(
			f"no research preset for engine {engine_id!r}; available: {available}. "
			"Supply an explicit finite declaration for an engine without a preset."
		) from None
	return builder()


__all__ = [
	"RESEARCH_PRESET_VERSION",
	"FiniteDomainDeclaration",
	"FiniteDomainSource",
	"InvalidDomainDeclaration",
	"ResearchDomainPreset",
	"research_preset",
]
