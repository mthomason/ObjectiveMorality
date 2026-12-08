# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Deep freezing and type-identity-preserving value keys."""

from __future__ import annotations

from collections.abc import Mapping
from enum import Enum
from typing import Any, cast

import pytest

from morals.computation import (
	StructuralValidator,
	UnsupportedValue,
	freeze_assignment,
	freeze_value,
	value_key,
)


class _First(Enum):
	MEMBER = 1


class _Second(Enum):
	MEMBER = 1


def test_bool_and_int_are_distinct() -> None:
	assert value_key(True) != value_key(1)
	assert value_key(False) != value_key(0)
	assert value_key(1) != value_key(1.0)
	assert value_key(1) != value_key("1")


def test_enum_classes_are_distinct() -> None:
	assert value_key(_First.MEMBER) != value_key(_Second.MEMBER)
	assert value_key(_First.MEMBER) == value_key(_First.MEMBER)


def test_tuple_order_and_multiplicity_are_preserved() -> None:
	assert value_key((1, 2, 1)) != value_key((1, 1, 2))
	assert value_key((1, 2, 1)) == value_key((1, 2, 1))
	assert value_key([1, 2]) == value_key((1, 2))


def test_mapping_keys_are_order_insensitive_but_type_aware() -> None:
	assert value_key({"a": 1, "b": 2}) == value_key({"b": 2, "a": 1})
	assert value_key({"a": True}) != value_key({"a": 1})


def test_freeze_value_copies_mutable_containers() -> None:
	source = [1, {"a": 2}]
	frozen = freeze_value(source)
	assert isinstance(frozen, tuple)
	assert frozen[0] == 1
	inner = frozen[1]
	assert isinstance(inner, Mapping)
	assert inner == {"a": 2}

	source.append(3)
	cast(dict[str, object], source[1])["b"] = 4
	assert frozen == (1, {"a": 2})

	with pytest.raises(TypeError):
		cast(dict[str, int], inner)["b"] = 3


def test_freeze_value_handles_sets_and_rejects_unfreezable_values() -> None:
	frozen = freeze_value({1, 2})
	assert isinstance(frozen, frozenset)
	assert frozen == frozenset({1, 2})

	with pytest.raises(UnsupportedValue):
		freeze_value(None)
	with pytest.raises(UnsupportedValue):
		freeze_value(bytearray(b"x"))


def test_freeze_assignment_is_read_only_and_deeply_frozen() -> None:
	source: dict[str, object] = {"a": [1, 2], "b": True}
	frozen = freeze_assignment(source)
	assert frozen["a"] == (1, 2)
	with pytest.raises(TypeError):
		cast(dict[str, object], frozen)["c"] = 3
	first = source["a"]
	if isinstance(first, list):
		first.append(3)
	assert frozen["a"] == (1, 2)


def test_structural_validator() -> None:
	validator = StructuralValidator()
	validator.validate_value("a", 1)
	validator.validate_value("a", True)
	validator.validate_value("a", "x")
	validator.validate_value("a", (1, 2))
	validator.validate_value("a", {"k": 1})
	with pytest.raises(UnsupportedValue):
		validator.validate_value("a", None)
	with pytest.raises(UnsupportedValue):
		validator.validate_value("a", cast(Any, bytearray(b"x")))
