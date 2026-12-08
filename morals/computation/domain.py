#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Declared finite domains and partial constraints.

The plain constructor deep-freezes values and is for trusted, already-small inputs
(tests and examples). ``DeclaredDomain.build`` and ``Constraint.build`` are the
budget-aware construction paths: they charge the cumulative ledger for the full
nested structural work before any freezing happens, so a caller cannot freeze an
arbitrarily large or deeply nested domain before enforcing a resource limit.

Equality and hashing are type-identity-preserving: a domain or constraint whose
values differ only by ``True`` versus ``1``, or by enum class, compares unequal and
hashes differently, so it can be used for semantic comparison and caching without
conflating distinct values.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import FrozenSet, Optional, Tuple

from .budget import BudgetLedger, BudgetPool
from .types import DomainStrategy
from .values import freeze_value, nested_node_count, value_key


@dataclass(frozen=True, eq=False)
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
	_signature: Tuple[object, ...] = field(init=False, repr=False, compare=False)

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
		object.__setattr__(
			self,
			"_signature",
			(
				self.strategy,
				self.note,
				sensitive,
				tuple(
					(leaf, tuple(value_key(value) for value in frozen[leaf]))
					for leaf in sorted(frozen)
				),
			),
		)

	def __eq__(self, other: object) -> bool:
		if not isinstance(other, DeclaredDomain):
			return NotImplemented
		return self._signature == other._signature

	def __hash__(self) -> int:
		return hash(self._signature)

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(self.values)

	def size(self) -> int:
		"""Return the number of completions, or zero if a leaf domain is empty."""
		total = 1
		for values in self.values.values():
			total *= len(values)
		return total

	@classmethod
	def build(
		cls,
		values: Mapping[str, Tuple[object, ...]],
		*,
		strategy: DomainStrategy = DomainStrategy.EXPLICIT_FINITE,
		note: str = "",
		order_sensitive: FrozenSet[str] = frozenset(),
		ledger: Optional[BudgetLedger] = None,
	) -> "DeclaredDomain":
		"""Build a domain, charging the ledger for nested work before any freeze.

		One validation unit is charged per nested node (``nested_node_count``), not
		per top-level value, and the charge precedes the constructor's deep freeze.
		Without a ledger, a fresh provisional ledger is used. This is the path
		adapters must use for untrusted or potentially large inputs.
		"""
		if not isinstance(values, Mapping):
			raise TypeError("values must be a mapping from leaf to a tuple of values")
		actual_ledger = ledger if ledger is not None else BudgetLedger()
		total = 0
		for leaf, leaf_values in values.items():
			if not isinstance(leaf_values, tuple):
				raise TypeError(f"{leaf}: domain values must be a tuple")
			total += sum(nested_node_count(value) for value in leaf_values)
		actual_ledger.charge(BudgetPool.VALIDATIONS, total)
		return cls(
			values,
			strategy=strategy,
			note=note,
			order_sensitive=order_sensitive,
		)


@dataclass(frozen=True, eq=False)
class Constraint:
	"""A partial assignment: each named leaf admits a tuple of allowed values.

	A leaf absent from ``allowed`` ranges over its whole declared domain. A point
	constraint has a singleton tuple for every named leaf.
	"""

	allowed: Mapping[str, Tuple[object, ...]]
	_signature: Tuple[object, ...] = field(init=False, repr=False, compare=False)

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
		object.__setattr__(
			self,
			"_signature",
			tuple(
				(leaf, tuple(value_key(value) for value in frozen[leaf])) for leaf in sorted(frozen)
			),
		)

	def __eq__(self, other: object) -> bool:
		if not isinstance(other, Constraint):
			return NotImplemented
		return self._signature == other._signature

	def __hash__(self) -> int:
		return hash(self._signature)

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(self.allowed)

	@classmethod
	def point(cls, assignment: Mapping[str, object]) -> "Constraint":
		"""Return a constraint fixing each named leaf to one value."""
		return cls({leaf: (value,) for leaf, value in assignment.items()})

	@classmethod
	def build(
		cls,
		allowed: Mapping[str, Tuple[object, ...]],
		*,
		ledger: Optional[BudgetLedger] = None,
	) -> "Constraint":
		"""Build a constraint, charging the ledger for nested work before any freeze."""
		if not isinstance(allowed, Mapping):
			raise TypeError("allowed must be a mapping from leaf to a tuple of values")
		actual_ledger = ledger if ledger is not None else BudgetLedger()
		total = 0
		for leaf, values in allowed.items():
			if not isinstance(values, tuple):
				raise TypeError(f"{leaf}: allowed values must be a tuple")
			total += sum(nested_node_count(value) for value in values)
		actual_ledger.charge(BudgetPool.VALIDATIONS, total)
		return cls(allowed)


__all__ = ["Constraint", "DeclaredDomain"]
