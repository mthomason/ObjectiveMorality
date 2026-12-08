#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Deep freezing, canonical value keys, and the value contract.

The computation value contract is explicit and closed:

- ``bool``, ``int``, and ``str`` scalars, accepted only at their exact types (a
  subclass of ``int`` or ``str`` is rejected: subclasses may carry mutable state or
  override equality/hash);
- ``Enum`` members (including ``IntEnum`` and ``StrEnum``), whose actual class is
  preserved and which are assumed stable singletons for the analysis;
- ``tuple`` and ``list`` (the latter frozen to a tuple, order and multiplicity
  preserved);
- ``frozenset`` and ``set`` (the latter frozen to a frozenset);
- ``Mapping`` (always copied into a computation-owned read-only mapping).

Everything else is rejected, including ``float``, ``bytes``, ``bytearray``, custom
objects, and dataclasses. Hashability is not immutability, so there is no
"arbitrary hashable" fallback. Floats are rejected because the 0.6 premise domain
has no ``float`` type and ``nan``/``inf``/``-0.0`` have no faithful semantics here.

**Ownership.** A ``MappingProxyType`` is a read-only *view*, not an immutable
snapshot: its backing dictionary may still be caller-owned and mutable. Every
mapping, including a mapping proxy, is therefore copied into a private dictionary
and a fresh proxy. The caller keeps no reference to the private dictionary, so
mutating the source cannot change a frozen value, a stored domain, a constraint, a
witness, or a cached signature. Structural sharing is preserved where it is
genuinely safe: scalars, enums, and the already-frozen domain values referenced by
enumeration assignments are shared, not copied.

**Nesting.** Supported values are finite, acyclic nestings of the containers above,
at most ``MAX_NESTING_DEPTH`` deep. A cycle is rejected with ``UnsupportedValue``;
deep acyclic nesting beyond the limit is rejected the same way rather than raising
``RecursionError``.

**Canonical identity.** ``value_key`` is computed over the frozen canonical value.
Equal keys imply equal canonical frozen values: scalars keep their exact type,
enums keep their class, tuples keep order and multiplicity, and mappings and sets
are unordered. Equal keys make classifier inputs interchangeable only for a
classifier that depends on the canonical frozen structure alone — see the package
README for the documented classifier assumptions.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Optional, Protocol, Set, cast, runtime_checkable

from .budget import BudgetLedger, BudgetPool

#: The maximum supported nesting depth of a premise value.
MAX_NESTING_DEPTH = 256


class UnsupportedValue(ValueError):
	"""A value violates the computation value contract."""


def _charge(ledger: Optional[BudgetLedger]) -> None:
	if ledger is not None:
		ledger.charge(BudgetPool.VALIDATIONS)


def _enter_container(
	value: object,
	active: Set[int],
	depth: int,
) -> int:
	"""Record a container on the active path and return its object id.

	The caller must remove the id when it leaves the container. An id already on
	the active path is a cycle; reaching ``MAX_NESTING_DEPTH`` ancestors is
	unsupported.
	"""
	if depth >= MAX_NESTING_DEPTH:
		raise UnsupportedValue(f"value nesting exceeds the supported depth of {MAX_NESTING_DEPTH}")
	identifier = id(value)
	if identifier in active:
		raise UnsupportedValue(f"cyclic value of type {type(value).__name__} is not supported")
	active.add(identifier)
	return identifier


def freeze_value(
	value: object,
	*,
	ledger: Optional[BudgetLedger] = None,
	_active: Optional[Set[int]] = None,
	_depth: int = 0,
) -> object:
	"""Return a computation-owned deeply immutable form of ``value``.

	Every mapping, including a mapping proxy, is copied into a private read-only
	mapping; lists and sets become tuples and frozensets. When a ``ledger`` is
	provided, one ``VALIDATIONS`` unit is charged for each value node *before* that
	node is processed, so a bounded construction stops at the resource boundary
	instead of traversing the whole value first. Cyclic and over-deep values raise
	``UnsupportedValue``.
	"""
	if value is None:
		raise UnsupportedValue("None is not a premise value")
	if isinstance(value, Enum):
		_charge(ledger)
		return value
	if type(value) is bool or type(value) is int or type(value) is str:
		_charge(ledger)
		return value
	if isinstance(value, float):
		raise UnsupportedValue(
			f"floating-point values are not supported by the computation value "
			f"contract (no float premise type; nan, inf, and -0.0 have no faithful "
			f"semantics here): {value!r}"
		)
	is_container = (
		type(value) is tuple
		or type(value) is list
		or type(value) is frozenset
		or type(value) is set
		or isinstance(value, Mapping)
	)
	if not is_container:
		raise UnsupportedValue(
			f"unsupported value type {type(value).__name__}; the computation value "
			f"contract supports bool, int, str, Enum, tuple, list, set, frozenset, "
			f"and Mapping"
		)
	active = _active if _active is not None else set()
	identifier = _enter_container(value, active, _depth)
	try:
		_charge(ledger)
		if type(value) is tuple:
			return tuple(
				freeze_value(item, ledger=ledger, _active=active, _depth=_depth + 1)
				for item in value
			)
		if type(value) is list:
			return tuple(
				freeze_value(item, ledger=ledger, _active=active, _depth=_depth + 1)
				for item in value
			)
		if type(value) is frozenset:
			return frozenset(
				freeze_value(item, ledger=ledger, _active=active, _depth=_depth + 1)
				for item in value
			)
		if type(value) is set:
			return frozenset(
				freeze_value(item, ledger=ledger, _active=active, _depth=_depth + 1)
				for item in value
			)
		frozen: dict[Hashable, object] = {}
		mapping = cast(Mapping[object, object], value)
		for key, item in mapping.items():
			frozen_key = freeze_value(key, ledger=ledger, _active=active, _depth=_depth + 1)
			try:
				hash(frozen_key)
			except TypeError as error:
				raise UnsupportedValue(
					f"mapping key of type {type(key).__name__} is not hashable after freezing"
				) from error
			frozen[frozen_key] = freeze_value(
				item, ledger=ledger, _active=active, _depth=_depth + 1
			)
		return MappingProxyType(frozen)
	finally:
		active.remove(identifier)


def _key_of_frozen(
	value: object,
	*,
	ledger: Optional[BudgetLedger] = None,
	_depth: int = 0,
) -> Hashable:
	"""Return the canonical key of a value already frozen by ``freeze_value``.

	This is the internal key path for stored domains, constraints, and witnesses.
	It never freezes or copies; it only traverses the frozen value, charging one
	``VALIDATIONS`` unit per node when a ledger is provided. A raw mutable value
	reaching this function is a programming error and raises ``UnsupportedValue``.
	"""
	is_container = (
		type(value) is tuple or type(value) is frozenset or type(value) is MappingProxyType
	)
	if is_container and _depth >= MAX_NESTING_DEPTH:
		raise UnsupportedValue(f"value nesting exceeds the supported depth of {MAX_NESTING_DEPTH}")
	if isinstance(value, Enum):
		_charge(ledger)
		return ("enum", type(value), value.name)
	if type(value) is bool:
		_charge(ledger)
		return ("bool", value)
	if type(value) is int:
		_charge(ledger)
		return ("int", value)
	if type(value) is str:
		_charge(ledger)
		return ("str", value)
	if type(value) is tuple:
		_charge(ledger)
		return (
			"tuple",
			tuple(_key_of_frozen(item, ledger=ledger, _depth=_depth + 1) for item in value),
		)
	if type(value) is frozenset:
		_charge(ledger)
		return (
			"frozenset",
			frozenset(_key_of_frozen(item, ledger=ledger, _depth=_depth + 1) for item in value),
		)
	if type(value) is MappingProxyType:
		_charge(ledger)
		return (
			"mapping",
			frozenset(
				(
					_key_of_frozen(key, ledger=ledger, _depth=_depth + 1),
					_key_of_frozen(item, ledger=ledger, _depth=_depth + 1),
				)
				for key, item in value.items()
			),
		)
	raise UnsupportedValue(
		f"cannot key an unfrozen value of type {type(value).__name__}; "
		f"freeze it with freeze_value first"
	)


def value_key(value: object) -> Hashable:
	"""Return a canonical hashable key for ``value``.

	``True`` and ``1`` produce different keys. Two enum members of different enum
	classes produce different keys, identified by the enum *class object*. A
	tuple's order and repeated elements are part of its key. A mapping's key is
	order-insensitive. Lists, sets, and mapping proxies are frozen first, so the
	key is computed over a snapshot that caller mutation cannot change.
	"""
	return _key_of_frozen(freeze_value(value))


def freeze_assignment(assignment: Mapping[str, object]) -> Mapping[str, object]:
	"""Return a read-only assignment whose values are deeply frozen snapshots."""
	frozen: dict[str, object] = {}
	for leaf, value in assignment.items():
		if not isinstance(leaf, str):
			raise UnsupportedValue("an assignment key must be a string")
		frozen[leaf] = freeze_value(value)
	return MappingProxyType(frozen)


@runtime_checkable
class ValueValidator(Protocol):
	"""Validate one value for a named leaf.

	The engine adapter supplies a validator backed by the premise contract's value
	types in a later milestone. ``StructuralValidator`` is the generic top-level
	shape check; the deep value contract is enforced by ``freeze_value`` when a
	domain or constraint is constructed.
	"""

	def validate_value(self, leaf: str, value: object) -> None:
		"""Raise if ``value`` is not admissible for ``leaf``."""
		...


@dataclass(frozen=True)
class StructuralValidator:
	"""A generic top-level shape check for an already-frozen value.

	The deep value contract (supported types, exact primitive types, finite acyclic
	nesting) is enforced by ``freeze_value`` at domain/constraint construction, so
	this validator checks only the top-level kind. A contract-aware adapter
	validator replaces it in a later milestone.
	"""

	def validate_value(self, leaf: str, value: object) -> None:
		if value is None:
			raise UnsupportedValue(f"{leaf}: None is not a premise value")
		if isinstance(value, Enum):
			return
		if type(value) in (bool, int, str, tuple, frozenset):
			return
		if isinstance(value, float):
			raise UnsupportedValue(f"{leaf}: floating-point values are not supported")
		if type(value) in (list, set):
			return
		if isinstance(value, Mapping):
			return
		raise UnsupportedValue(f"{leaf}: unsupported value type {type(value).__name__}")


__all__ = [
	"MAX_NESTING_DEPTH",
	"StructuralValidator",
	"UnsupportedValue",
	"ValueValidator",
	"freeze_assignment",
	"freeze_value",
	"value_key",
]
