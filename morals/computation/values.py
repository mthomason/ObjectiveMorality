#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Deep freezing and type-identity-preserving value keys.

The computation layer accepts ordinary immutable Python values. Lists are frozen
to tuples (order and multiplicity preserved), mappings to read-only mappings, and
sets to frozensets. The ``value_key`` function produces a hashable key that keeps
``True`` and ``1`` distinct, keeps enum classes distinct, and preserves tuple order
and multiplicity. It is used only for membership and caching; it never rewrites a
value that the analysis reports.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Protocol, runtime_checkable


class UnsupportedValue(ValueError):
	"""A value cannot be frozen or keyed without changing its meaning."""


def freeze_value(value: object) -> object:
	"""Return a deeply immutable form of ``value``.

	Lists become tuples, sets become frozensets, and mappings become read-only
	mappings with frozen keys and values. The original object is never retained
	mutably, so later changes to a caller's list or dict cannot change a declared
	domain.
	"""
	if value is None:
		raise UnsupportedValue("None is not a premise value")
	if isinstance(value, bool) or isinstance(value, (int, float, str)):
		return value
	if isinstance(value, Enum):
		return value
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
	if isinstance(value, Hashable):
		return value
	raise UnsupportedValue(f"cannot freeze a value of type {type(value).__name__}")


def value_key(value: object) -> Hashable:
	"""Return a hashable key that preserves type identity.

	``True`` and ``1`` produce different keys. Two enum members of different enum
	classes produce different keys. A tuple's order and repeated elements are part
	of its key. A mapping's key is order-insensitive.
	"""
	frozen = freeze_value(value)
	if isinstance(frozen, bool):
		return ("bool", frozen)
	if isinstance(frozen, int):
		return ("int", frozen)
	if isinstance(frozen, float):
		return ("float", frozen)
	if isinstance(frozen, str):
		return ("str", frozen)
	if isinstance(frozen, Enum):
		frozen_type = type(frozen)
		return ("enum", frozen_type.__module__, frozen_type.__qualname__, frozen.name)
	if isinstance(frozen, tuple):
		return ("tuple", tuple(value_key(item) for item in frozen))
	if isinstance(frozen, frozenset):
		return ("frozenset", frozenset(value_key(item) for item in frozen))
	if isinstance(frozen, Mapping):
		return (
			"mapping",
			frozenset((value_key(key), value_key(item)) for key, item in frozen.items()),
		)
	if isinstance(frozen, Hashable):
		return ("object", type(frozen), frozen)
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
	"""A generic validator: a value must be deeply freezable and not ``None``."""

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
