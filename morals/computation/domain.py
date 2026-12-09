#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Declared finite domains and partial constraints.

The plain constructor deep-freezes values and is for trusted, already-small inputs
(tests and examples). ``DeclaredDomain.build`` and ``Constraint.build`` are the
budget-aware construction paths: they freeze with the cumulative ledger, charging
one validation unit per nested node *as the traversal proceeds*, so a large or
deeply nested value stops at the resource boundary instead of being counted in full
first.

Equality and hashing are type-identity-preserving: a domain or constraint whose
values differ only by ``True`` versus ``1``, or by enum class, compares unequal and
hashes differently, so it can be used for semantic comparison and caching without
conflating distinct values. Every stored mapping is copied into a private
dictionary, so mutating a caller-owned source or mapping-proxy backing dictionary
after construction cannot change the stored values or the cached signature.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import FrozenSet, Optional, Tuple

from .budget import BudgetLedger
from .types import DomainStrategy
from .values import _key_of_frozen, freeze_value


def _check_leaf(leaf: object, label: str = "domain") -> str:
	if not isinstance(leaf, str) or not leaf:
		raise ValueError(f"every {label} leaf must be a non-empty string")
	return leaf


def _check_leaf_values(leaf: str, values: object, label: str = "domain") -> Tuple[object, ...]:
	if not isinstance(values, tuple):
		raise TypeError(f"{leaf}: {label} values must be a tuple")
	return values


def _check_sensitive(order_sensitive: FrozenSet[str]) -> FrozenSet[str]:
	sensitive = frozenset(order_sensitive)
	for leaf in sensitive:
		if not isinstance(leaf, str):
			raise TypeError("order_sensitive must contain leaf names")
	return sensitive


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
			checked_leaf = _check_leaf(leaf)
			checked_values = _check_leaf_values(checked_leaf, values)
			frozen[checked_leaf] = tuple(freeze_value(value) for value in checked_values)
		self._finalize(
			frozen,
			strategy=self.strategy,
			note=self.note,
			order_sensitive=self.order_sensitive,
		)

	def _finalize(
		self,
		frozen: Mapping[str, Tuple[object, ...]],
		*,
		strategy: DomainStrategy,
		note: str,
		order_sensitive: FrozenSet[str],
	) -> None:
		"""Store already-frozen values and compute the cached signature.

		``frozen`` must come from ``freeze_value``; this method deliberately does
		not freeze again, so the budget-aware ``build`` path traverses the input
		once for freezing rather than counting it first and freezing it second.
		"""
		normalized: dict[str, Tuple[object, ...]] = {}
		for leaf, values in frozen.items():
			checked_leaf = _check_leaf(leaf)
			normalized[checked_leaf] = _check_leaf_values(checked_leaf, values)
		sensitive = _check_sensitive(order_sensitive)
		signature: Tuple[object, ...] = (
			strategy,
			note,
			sensitive,
			tuple(
				(
					leaf,
					tuple(_key_of_frozen(value) for value in normalized[leaf]),
				)
				for leaf in sorted(normalized)
			),
		)
		object.__setattr__(self, "values", MappingProxyType(normalized))
		object.__setattr__(self, "strategy", strategy)
		object.__setattr__(self, "note", note)
		object.__setattr__(self, "order_sensitive", sensitive)
		object.__setattr__(self, "_signature", signature)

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
		"""Build a domain, charging the ledger per nested node during freezing.

		One validation unit is charged immediately before each node is processed.
		If the cap is reached, traversal stops at that node, the operation is
		terminated, and no domain is constructed. Without a ledger, a fresh
		provisional ledger is used. This is the path adapters must use for
		untrusted or potentially large inputs.
		"""
		if not isinstance(values, Mapping):
			raise TypeError("values must be a mapping from leaf to a tuple of values")
		if not isinstance(strategy, DomainStrategy):
			raise TypeError("strategy must be a DomainStrategy")
		if not isinstance(note, str):
			raise TypeError("note must be a string")
		actual_ledger = ledger if ledger is not None else BudgetLedger()
		frozen: dict[str, Tuple[object, ...]] = {}
		for leaf, values_for_leaf in values.items():
			checked_leaf = _check_leaf(leaf)
			checked_values = _check_leaf_values(checked_leaf, values_for_leaf)
			frozen[checked_leaf] = tuple(
				freeze_value(value, ledger=actual_ledger) for value in checked_values
			)
		instance = object.__new__(cls)
		instance._finalize(
			frozen,
			strategy=strategy,
			note=note,
			order_sensitive=order_sensitive,
		)
		return instance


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
			checked_leaf = _check_leaf(leaf, "constraint")
			checked_values = _check_leaf_values(checked_leaf, values, "allowed")
			frozen[checked_leaf] = tuple(freeze_value(value) for value in checked_values)
		self._finalize(frozen)

	def _finalize(self, frozen: Mapping[str, Tuple[object, ...]]) -> None:
		"""Store already-frozen values and compute the cached signature."""
		normalized: dict[str, Tuple[object, ...]] = {}
		for leaf, values in frozen.items():
			checked_leaf = _check_leaf(leaf, "constraint")
			normalized[checked_leaf] = _check_leaf_values(checked_leaf, values, "allowed")
		signature: Tuple[object, ...] = tuple(
			(
				leaf,
				tuple(_key_of_frozen(value) for value in normalized[leaf]),
			)
			for leaf in sorted(normalized)
		)
		object.__setattr__(self, "allowed", MappingProxyType(normalized))
		object.__setattr__(self, "_signature", signature)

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
	def _from_frozen(cls, allowed: Mapping[str, Tuple[object, ...]]) -> "Constraint":
		"""Build from already-validated, deeply frozen values (trusted internal path).

		The explanation engine constructs candidate constraints only from values
		already frozen and validated with the background and supplied constraint.
		This path snapshots the outer mapping and reuses the frozen values; it does
		not deep-freeze or revalidate them. It is private and must never receive
		caller-owned or unfrozen values.
		"""
		if not isinstance(allowed, Mapping):
			raise TypeError("allowed must be a mapping from leaf to a tuple of values")
		instance = object.__new__(cls)
		instance._finalize(allowed)
		for leaf, values in instance.allowed.items():
			if len(values) == 0:
				raise ValueError(f"{leaf}: the allowed value-set must not be empty")
		return instance

	@classmethod
	def build(
		cls,
		allowed: Mapping[str, Tuple[object, ...]],
		*,
		ledger: Optional[BudgetLedger] = None,
	) -> "Constraint":
		"""Build a constraint, charging the ledger per nested node during freezing."""
		if not isinstance(allowed, Mapping):
			raise TypeError("allowed must be a mapping from leaf to a tuple of values")
		actual_ledger = ledger if ledger is not None else BudgetLedger()
		frozen: dict[str, Tuple[object, ...]] = {}
		for leaf, values in allowed.items():
			checked_leaf = _check_leaf(leaf, "constraint")
			checked_values = _check_leaf_values(checked_leaf, values, "allowed")
			frozen[checked_leaf] = tuple(
				freeze_value(value, ledger=actual_ledger) for value in checked_values
			)
		instance = object.__new__(cls)
		instance._finalize(frozen)
		return instance


__all__ = ["Constraint", "DeclaredDomain"]
