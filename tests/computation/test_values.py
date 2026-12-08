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
	nested_node_count,
	value_key,
)


class _First(Enum):
	MEMBER = 1


class _Second(Enum):
	MEMBER = 1


def test_bool_and_int_are_distinct() -> None:
	assert value_key(True) != value_key(1)
	assert value_key(False) != value_key(0)
	assert value_key(1) != value_key("1")


def test_floats_are_rejected() -> None:
	for value in (0.0, -0.0, 1.0, 1.5, float("nan"), float("inf"), float("-inf")):
		with pytest.raises(UnsupportedValue):
			freeze_value(value)
		with pytest.raises(UnsupportedValue):
			value_key(value)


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
	with pytest.raises(UnsupportedValue):
		freeze_value(b"bytes")


def test_bytes_and_custom_objects_are_rejected() -> None:
	with pytest.raises(UnsupportedValue):
		freeze_value(b"bytes")

	class MutableHashable:
		def __init__(self) -> None:
			self.value = 1

		def __hash__(self) -> int:
			return 1

		def __eq__(self, other: object) -> bool:
			return isinstance(other, MutableHashable)

	with pytest.raises(UnsupportedValue):
		freeze_value(MutableHashable())


def test_dataclasses_are_rejected_despite_equality() -> None:
	from dataclasses import dataclass

	@dataclass(frozen=True)
	class Point:
		x: int
		y: int

	# Frozen dataclasses are hashable but are not part of the value contract.
	with pytest.raises(UnsupportedValue):
		freeze_value(Point(1, 2))
	with pytest.raises(UnsupportedValue):
		value_key(Point(1, 2))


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


def test_int_and_str_subclasses_are_rejected() -> None:
	# Subclasses of int/str may carry mutable attributes or override equality and
	# hash, so the value contract accepts only the exact primitive types.
	class WeirdInt(int):
		pass

	class WeirdStr(str):
		pass

	for value in (WeirdInt(1), WeirdStr("a")):
		with pytest.raises(UnsupportedValue):
			freeze_value(value)
		with pytest.raises(UnsupportedValue):
			value_key(value)


def test_int_enum_and_str_enum_keep_enum_identity() -> None:
	from enum import IntEnum, StrEnum

	class FirstInt(IntEnum):
		ONE = 1

	class SecondInt(IntEnum):
		ONE = 1

	class FirstStr(StrEnum):
		ONE = "one"

	class SecondStr(StrEnum):
		ONE = "one"

	# IntEnum members are ints and StrEnum members are strs; the enum class must
	# win, and two distinct enum classes with the same name/value must stay apart.
	assert value_key(FirstInt.ONE) != value_key(1)
	assert value_key(FirstInt.ONE) != value_key(SecondInt.ONE)
	assert value_key(FirstStr.ONE) != value_key("one")
	assert value_key(FirstStr.ONE) != value_key(SecondStr.ONE)
	assert value_key(FirstInt.ONE) == value_key(FirstInt.ONE)
	assert value_key(FirstStr.ONE) == value_key(FirstStr.ONE)


def test_nested_mapping_keys_preserve_type_identity() -> None:
	# A nested mapping key keeps bool vs int distinct inside the key.
	assert value_key({(True,): "a"}) != value_key({(1,): "a"})
	assert value_key({"a": [1, 2]}) == value_key({"a": (1, 2)})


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


def test_freeze_value_shares_already_frozen_values() -> None:
	# Already-deeply-frozen containers are returned unchanged (structural sharing).
	frozen = freeze_value((1, 2))
	assert freeze_value(frozen) is frozen
	nested = ((1, 2), (3, 4))
	assert freeze_value(nested) is nested
	# A mutable element forces a copy of the outer container only.
	mixed: object = (1, [2, 3])
	frozen_mixed = freeze_value(mixed)
	assert frozen_mixed == (1, (2, 3))
	assert frozen_mixed is not mixed


def test_nested_node_count() -> None:
	assert nested_node_count(1) == 1
	assert nested_node_count("a") == 1
	assert nested_node_count(True) == 1
	assert nested_node_count((1, 2)) == 3
	assert nested_node_count([1, (2, 3)]) == 5
	assert nested_node_count({"a": [1, 2]}) == 5
	with pytest.raises(UnsupportedValue):
		nested_node_count(0.5)
