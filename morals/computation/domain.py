#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Declared finite domains and partial constraints.

Construction freezes values deeply; it does not decide whether a declaration is
well formed. `morals.computation.validation` owns those checks, so a domain can be
built and then validated against a classifier, a validator, and a budget.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import FrozenSet, Mapping, Tuple

from .types import DomainStrategy
from .values import freeze_value


@dataclass(frozen=True)
class DeclaredDomain:
	"""A finite set of admissible values for each classifier leaf.

	``strategy`` records how the domain was obtained. ``EXPLICIT_FINITE`` is a
	caller declaration; ``EXPERIMENTAL_PRESET`` is a clearly labelled research
	slice; ``CONTRACT_DOMAIN`` is resolved by the engine adapter in a later
	milestone. ``order_sensitive`` names leaves whose sequence order is
	significant; values are always preserved in order regardless.
	"""

	values: Mapping[str, Tuple[object, ...]]
	strategy: DomainStrategy = DomainStrategy.EXPLICIT_FINITE
	note: str = ""
	order_sensitive: FrozenSet[str] = frozenset()

	def __post_init__(self) -> None:
		if not isinstance(self.values, Mapping):
			raise TypeError("values must be a mapping from leaf to a tuple of values")
		if not isinstance(self.strategy, DomainStrategy):
			raise TypeError("strategy must be a DomainStrategy")
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")
		frozen: dict[str, Tuple[object, ...]] = {}
		for leaf, values in self.values.items():
			if not isinstance(leaf, str) or not leaf:
				raise ValueError("every domain leaf must be a non-empty string")
			if not isinstance(values, tuple):
				raise TypeError(f"{leaf}: domain values must be a tuple")
			frozen[leaf] = tuple(freeze_value(value) for value in values)
		object.__setattr__(self, "values", MappingProxyType(frozen))
		sensitive = frozenset(self.order_sensitive)
		for leaf in sensitive:
			if not isinstance(leaf, str):
				raise TypeError("order_sensitive must contain leaf names")
		object.__setattr__(self, "order_sensitive", sensitive)

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(self.values)

	def size(self) -> int:
		"""Return the number of completions, or zero if a leaf domain is empty."""
		total = 1
		for values in self.values.values():
			total *= len(values)
		return total


@dataclass(frozen=True)
class Constraint:
	"""A partial assignment: each named leaf admits a tuple of allowed values.

	A leaf absent from ``allowed`` ranges over its whole declared domain. A point
	constraint has a singleton tuple for every named leaf.
	"""

	allowed: Mapping[str, Tuple[object, ...]]

	def __post_init__(self) -> None:
		if not isinstance(self.allowed, Mapping):
			raise TypeError("allowed must be a mapping from leaf to a tuple of values")
		frozen: dict[str, Tuple[object, ...]] = {}
		for leaf, values in self.allowed.items():
			if not isinstance(leaf, str) or not leaf:
				raise ValueError("every constraint leaf must be a non-empty string")
			if not isinstance(values, tuple):
				raise TypeError(f"{leaf}: allowed values must be a tuple")
			frozen[leaf] = tuple(freeze_value(value) for value in values)
		object.__setattr__(self, "allowed", MappingProxyType(frozen))

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(self.allowed)

	@classmethod
	def point(cls, assignment: Mapping[str, object]) -> "Constraint":
		"""Return a constraint fixing each named leaf to one value."""
		return cls({leaf: (value,) for leaf, value in assignment.items()})


__all__ = ["Constraint", "DeclaredDomain"]
