#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Deep freezing and type-identity-preserving value keys.

The computation value contract is explicit and closed. Supported values are the
premise-domain values and their immutable containers:

- ``bool``, ``int``, and ``str`` scalars, accepted only at their exact types (a
  subclass of ``int`` or ``str`` is rejected: subclasses may carry mutable state or
  override equality/hash, which would undermine the identity guarantee);
- ``Enum`` members (including ``IntEnum`` and ``StrEnum``), whose actual class is
  preserved and which are assumed stable singletons for the lifetime of an
  analysis (the computation layer does not copy them);
- ``tuple`` and ``list`` (the latter frozen to a tuple, order and multiplicity
  preserved);
- ``frozenset`` and ``set`` (the latter frozen to a frozenset);
- ``Mapping`` (frozen to a read-only mapping with frozen keys and values).

Everything else is rejected, including ``float``, ``bytes``, ``bytearray``, custom
objects, and dataclasses. Hashability is not immutability: a hashable object may
still be mutable, so there is no "arbitrary hashable" fallback.

Floating-point values are deliberately unsupported. The 0.6 premise domain has no
``float`` type, and floats cannot be handled faithfully here: ``nan`` is not equal
to itself (so it breaks membership and duplicate detection), and ``-0.0`` compares
equal to ``0.0`` despite a distinct representation.

Freezing uses structural sharing: an already-deeply-immutable container is returned
unchanged rather than copied, so repeated freezing of the same value does not
perform redundant deep copies.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Protocol, runtime_checkable


class UnsupportedValue(ValueError):
	"""A value cannot be frozen or keyed without changing its meaning."""


def _deeply_frozen(value: object) -> bool:
	"""Return True when ``value`` is already deeply immutable under the contract."""
	if isinstance(value, Enum):
		return True
	if type(value) is bool or type(value) is int or type(value) is str:
		return True
	if type(value) is tuple:
		return all(_deeply_frozen(item) for item in value)
	if type(value) is frozenset:
		return all(_deeply_frozen(item) for item in value)
	if type(value) is MappingProxyType:
		return all(_deeply_frozen(key) and _deeply_frozen(item) for key, item in value.items())
	return False


def freeze_value(value: object) -> object:
	"""Return a deeply immutable form of ``value``, or raise ``UnsupportedValue``.

	Lists become tuples, sets become frozensets, and mappings become read-only
	mappings with frozen keys and values. The original object is never retained
	mutably, so later changes to a caller's list or dict cannot change a declared
	domain. Unsupported types are rejected rather than passed through. An
	already-deeply-frozen container is returned unchanged (structural sharing).
	"""
	if value is None:
		raise UnsupportedValue("None is not a premise value")
	if isinstance(value, Enum):
		return value
	if type(value) is bool or type(value) is int or type(value) is str:
		return value
	if isinstance(value, float):
		raise UnsupportedValue(
			f"floating-point values are not supported by the computation value "
			f"contract (no float premise type; nan, inf, and -0.0 have no faithful "
			f"semantics here): {value!r}"
		)
	if type(value) is tuple:
		if _deeply_frozen(value):
			return value
		return tuple(freeze_value(item) for item in value)
	if type(value) is list:
		return tuple(freeze_value(item) for item in value)
	if type(value) is frozenset:
		if _deeply_frozen(value):
			return value
		return frozenset(freeze_value(item) for item in value)
	if type(value) is set:
		return frozenset(freeze_value(item) for item in value)
	if isinstance(value, Mapping):
		if _deeply_frozen(value):
			return value
		frozen: dict[Hashable, object] = {}
		for key, item in value.items():
			frozen_key = freeze_value(key)
			if not isinstance(frozen_key, Hashable):
				raise UnsupportedValue(
					f"mapping key of type {type(key).__name__} is not hashable after freezing"
				)
			frozen[frozen_key] = freeze_value(item)
		return MappingProxyType(frozen)
	raise UnsupportedValue(
		f"unsupported value type {type(value).__name__}; the computation value "
		f"contract supports bool, int, str, Enum, tuple, list, set, frozenset, and Mapping"
	)


def nested_node_count(value: object) -> int:
	"""Return the number of freeze operations a deep freeze of ``value`` performs.

	Used by the budget-aware construction paths to charge for nested structural
	work, not only top-level values. Raises ``UnsupportedValue`` for an unsupported
	value before any charge is made.
	"""
	if isinstance(value, Enum):
		return 1
	if type(value) is bool or type(value) is int or type(value) is str:
		return 1
	if isinstance(value, float):
		raise UnsupportedValue(
			f"floating-point values are not supported by the computation value contract: {value!r}"
		)
	if type(value) is tuple or type(value) is list:
		return 1 + sum(nested_node_count(item) for item in value)
	if type(value) is frozenset or type(value) is set:
		return 1 + sum(nested_node_count(item) for item in value)
	if isinstance(value, Mapping):
		return 1 + sum(
			nested_node_count(key) + nested_node_count(item) for key, item in value.items()
		)
	raise UnsupportedValue(
		f"unsupported value type {type(value).__name__}; the computation value "
		f"contract supports bool, int, str, Enum, tuple, list, set, frozenset, and Mapping"
	)


def value_key(value: object) -> Hashable:
	"""Return a hashable key that preserves type identity.

	``True`` and ``1`` produce different keys. Two enum members of different enum
	classes produce different keys, identified by the enum *class object*, not its
	name. A tuple's order and repeated elements are part of its key. A mapping's key
	is order-insensitive.
	"""
	frozen = freeze_value(value)
	if isinstance(frozen, Enum):
		return ("enum", type(frozen), frozen.name)
	if type(frozen) is bool:
		return ("bool", frozen)
	if type(frozen) is int:
		return ("int", frozen)
	if type(frozen) is str:
		return ("str", frozen)
	if type(frozen) is tuple:
		return ("tuple", tuple(value_key(item) for item in frozen))
	if type(frozen) is frozenset:
		return ("frozenset", frozenset(value_key(item) for item in frozen))
	if isinstance(frozen, Mapping):
		return (
			"mapping",
			frozenset((value_key(key), value_key(item)) for key, item in frozen.items()),
		)
	raise UnsupportedValue(f"cannot key a value of type {type(frozen).__name__}")


def freeze_assignment(assignment: Mapping[str, object]) -> Mapping[str, object]:
	"""Return a read-only assignment whose values are deeply frozen.

	Already-frozen values are shared, not copied.
	"""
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
	types in a later milestone. The generic computation layer uses
	``StructuralValidator``.
	"""

	def validate_value(self, leaf: str, value: object) -> None:
		"""Raise if ``value`` is not admissible for ``leaf``."""
		...


@dataclass(frozen=True)
class StructuralValidator:
	"""A generic validator: a value must be deeply freezable and not ``None``.

	Because ``freeze_value`` rejects floats, ``bytes``, primitive subclasses, and
	custom objects, this validator rejects them too.
	"""

	def validate_value(self, leaf: str, value: object) -> None:
		if value is None:
			raise UnsupportedValue(f"{leaf}: None is not a premise value")
		freeze_value(value)


__all__ = [
	"StructuralValidator",
	"UnsupportedValue",
	"ValueValidator",
	"freeze_assignment",
	"freeze_value",
	"nested_node_count",
	"value_key",
]
