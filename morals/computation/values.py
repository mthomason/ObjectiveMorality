#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Deep freezing and type-identity-preserving value keys.

The computation value contract is explicit and closed. Supported values are the
premise-domain values and their immutable containers:

- ``bool``, ``int``, and ``str`` scalars;
- ``Enum`` members (including ``IntEnum`` and ``StrEnum``), whose actual class is
  preserved;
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
equal to ``0.0`` despite a distinct representation. Rather than define fragile
semantics for non-finite values and signed zero, the contract rejects floats
outright.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Protocol, runtime_checkable


class UnsupportedValue(ValueError):
	"""A value cannot be frozen or keyed without changing its meaning."""


_SUPPORTED_KINDS = "bool, int, str, Enum, tuple, list, set, frozenset, and Mapping"


def freeze_value(value: object) -> object:
	"""Return a deeply immutable form of ``value``, or raise ``UnsupportedValue``.

	Lists become tuples, sets become frozensets, and mappings become read-only
	mappings with frozen keys and values. The original object is never retained
	mutably, so later changes to a caller's list or dict cannot change a declared
	domain. Unsupported types are rejected rather than passed through.
	"""
	if value is None:
		raise UnsupportedValue("None is not a premise value")
	if isinstance(value, Enum):
		return value
	if isinstance(value, bool):
		return value
	if isinstance(value, int):
		return value
	if isinstance(value, str):
		return value
	if isinstance(value, float):
		raise UnsupportedValue(
			f"floating-point values are not supported by the computation value "
			f"contract (no float premise type; nan, inf, and -0.0 have no faithful "
			f"semantics here): {value!r}"
		)
	if isinstance(value, tuple):
		return tuple(freeze_value(item) for item in value)
	if isinstance(value, list):
		return tuple(freeze_value(item) for item in value)
	if isinstance(value, frozenset):
		return frozenset(freeze_value(item) for item in value)
	if isinstance(value, set):
		return frozenset(freeze_value(item) for item in value)
	if isinstance(value, Mapping):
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
		f"contract supports {_SUPPORTED_KINDS}"
	)


def value_key(value: object) -> Hashable:
	"""Return a hashable key that preserves type identity.

	``True`` and ``1`` produce different keys. Two enum members of different enum
	classes produce different keys, identified by the enum *class object*, not its
	name. A tuple's order and repeated elements are part of its key. A mapping's key
	is order-insensitive. Subclasses of ``int`` and ``str`` keep their actual type
	in the key, so a primitive subclass is never conflated with its base.
	"""
	frozen = freeze_value(value)
	if isinstance(frozen, Enum):
		return ("enum", type(frozen), frozen.name)
	if isinstance(frozen, bool):
		return ("bool", frozen)
	if isinstance(frozen, int):
		return ("int", type(frozen), frozen)
	if isinstance(frozen, str):
		return ("str", type(frozen), frozen)
	if isinstance(frozen, tuple):
		return ("tuple", tuple(value_key(item) for item in frozen))
	if isinstance(frozen, frozenset):
		return ("frozenset", frozenset(value_key(item) for item in frozen))
	if isinstance(frozen, Mapping):
		return (
			"mapping",
			frozenset((value_key(key), value_key(item)) for key, item in frozen.items()),
		)
	raise UnsupportedValue(f"cannot key a value of type {type(frozen).__name__}")


def freeze_assignment(assignment: Mapping[str, object]) -> Mapping[str, object]:
	"""Return a read-only assignment whose values are deeply frozen."""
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

	Because ``freeze_value`` rejects floats, ``bytes``, and custom objects, this
	validator rejects them too.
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
	"value_key",
]
