# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Deep freezing, ownership, canonical keys, and the value contract."""

from __future__ import annotations

from collections.abc import Mapping
from enum import Enum
from types import MappingProxyType
from typing import Any, cast

import pytest

from morals.computation import (
	MAX_NESTING_DEPTH,
	Constraint,
	DeclaredDomain,
	Determination,
	StructuralValidator,
	UnsupportedValue,
	freeze_assignment,
	freeze_value,
	function_classifier,
	scan,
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


def test_mapping_proxy_is_snapshotted() -> None:
	# A mapping proxy is a view over its backing dictionary, not an immutable
	# snapshot. Freezing must copy it so later mutation cannot change the value.
	backing: dict[str, object] = {"a": 1}
	proxy = MappingProxyType(backing)
	frozen = freeze_value(proxy)
	assert frozen == {"a": 1}
	assert frozen is not proxy

	backing["a"] = 2
	backing["b"] = 3
	assert frozen == {"a": 1}
	assert value_key(frozen) == value_key({"a": 1})


def test_nested_mapping_proxy_is_snapshotted() -> None:
	backing: dict[str, object] = {"a": 1}
	frozen = freeze_value((MappingProxyType(backing),))
	backing["a"] = 2
	assert frozen == ({"a": 1},)


def test_frozen_mapping_is_private_and_read_only() -> None:
	frozen = freeze_value({"a": 1})
	with pytest.raises(TypeError):
		cast(dict[str, int], frozen)["a"] = 2
	assert frozen == {"a": 1}


def test_cycles_are_rejected() -> None:
	cyclic_list: list[object] = []
	cyclic_list.append(cyclic_list)
	with pytest.raises(UnsupportedValue):
		freeze_value(cyclic_list)
	with pytest.raises(UnsupportedValue):
		value_key(cyclic_list)

	cyclic_mapping: dict[str, object] = {}
	cyclic_mapping["self"] = cyclic_mapping
	with pytest.raises(UnsupportedValue):
		freeze_value(cyclic_mapping)

	container: list[object] = []
	outer = (container,)
	container.append(outer)
	with pytest.raises(UnsupportedValue):
		freeze_value(outer)


def test_nesting_depth_is_bounded() -> None:
	allowed: object = 0
	for _ in range(MAX_NESTING_DEPTH):
		allowed = [allowed]
	assert freeze_value(allowed) is not None
	assert value_key(allowed) is not None

	rejected: object = 0
	for _ in range(MAX_NESTING_DEPTH + 1):
		rejected = [rejected]
	with pytest.raises(UnsupportedValue):
		freeze_value(rejected)
	with pytest.raises(UnsupportedValue):
		value_key(rejected)


def test_canonicalization_is_idempotent() -> None:
	values: list[object] = [
		True,
		1,
		"a",
		(1, 2, 1),
		[1, 2],
		{"a": 1, "b": 2},
		{1, 2},
		frozenset({1, 2}),
		_First.MEMBER,
		{"nested": [{"k": 1}, (2, 3)]},
	]
	for value in values:
		first = freeze_value(value)
		second = freeze_value(first)
		assert value_key(first) == value_key(second)
		assert first == second


def test_equal_keys_imply_equal_frozen_values() -> None:
	pairs = [
		({"a": 1, "b": 2}, {"b": 2, "a": 1}),
		([1, 2], (1, 2)),
		({1, 2}, frozenset({2, 1})),
	]
	for left, right in pairs:
		assert value_key(left) == value_key(right)
		assert freeze_value(left) == freeze_value(right)

	# Exact type identity still separates values that Python equality conflates.
	assert value_key({"a": True}) != value_key({"a": 1})


def test_semantic_key_is_stable_after_source_mutation() -> None:
	source: dict[str, object] = {"a": [1, 2]}
	snapshot = freeze_value(source)
	key = value_key(snapshot)
	source["a"] = [9]
	source["b"] = 3
	assert value_key(snapshot) == key
	assert snapshot == freeze_value({"a": (1, 2)})


def test_equal_keys_do_not_imply_universal_classifier_equivalence() -> None:
	# Documented limitation: value keys make mappings and sets unordered. A
	# classifier that observes insertion order is not interchangeable under equal
	# keys; conforming classifiers must treat mappings and sets as unordered.
	first = freeze_value({"a": 1, "b": 2})
	second = freeze_value({"b": 2, "a": 1})
	assert value_key(first) == value_key(second)

	def first_key(mapping: Mapping[str, object]) -> object:
		return next(iter(mapping))

	assert first_key(cast(Mapping[str, object], first)) == "a"
	assert first_key(cast(Mapping[str, object], second)) == "b"


def test_conforming_mapping_classifier_is_interchangeable() -> None:
	def read_both(values: Mapping[str, object]) -> str:
		mapping = values["x"]
		assert isinstance(mapping, Mapping)
		return f"{mapping['a']}/{mapping['b']}"

	first_domain = DeclaredDomain({"x": ({"a": 1, "b": 2},)})
	second_domain = DeclaredDomain({"x": ({"b": 2, "a": 1},)})
	classifier = function_classifier("read_both", ("x",), read_both)
	first_scan = scan(classifier, Constraint({}), first_domain)
	second_scan = scan(classifier, Constraint({}), second_domain)
	assert first_scan.determination is Determination.UNCONDITIONAL
	assert second_scan.determination is Determination.UNCONDITIONAL
	assert first_scan.witnessed == second_scan.witnessed == frozenset({"1/2"})


def test_enumeration_assignment_shares_frozen_domain_values() -> None:
	seen: list[object] = []

	def capture(values: Mapping[str, object]) -> str:
		seen.append(values["x"])
		return "V"

	domain = DeclaredDomain({"x": ((1, 2),)})
	result = scan(function_classifier("capture", ("x",), capture), Constraint({}), domain)
	assert result.determination is Determination.UNCONDITIONAL
	assert seen[0] is domain.values["x"][0]
