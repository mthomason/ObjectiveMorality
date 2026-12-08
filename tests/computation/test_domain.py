# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Declared domains, constraints, and centralized validation."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from types import MappingProxyType
from typing import cast

import pytest

from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	Classifier,
	Constraint,
	DeclaredDomain,
	DomainStrategy,
	FunctionClassifier,
	InconsistentConstraint,
	InconsistentDomain,
	InvalidConstraint,
	InvalidDomain,
	ResourceBudget,
	StructuralValidator,
	UnsupportedValue,
	ValueValidator,
	Verdict,
	function_classifier,
	validate_classifier,
	validate_constraint,
	validate_domain,
)


def _classifier(*leaves: str) -> FunctionClassifier:
	return function_classifier("test", tuple(leaves), lambda _values: "V")


def _ledger(max_validations: int = 1_000_000) -> BudgetLedger:
	return BudgetLedger(ResourceBudget(max_validations=max_validations))


def _validated(
	domain: DeclaredDomain, classifier: Classifier, ledger: BudgetLedger | None = None
) -> None:
	validate_domain(domain, classifier, StructuralValidator(), ledger or _ledger())


def test_declared_domain_freezes_values_deeply() -> None:
	domain = DeclaredDomain({"x": ([1, 2], {"a": 1})}, DomainStrategy.EXPLICIT_FINITE)
	assert domain.strategy is DomainStrategy.EXPLICIT_FINITE
	assert domain.values["x"][0] == (1, 2)
	assert domain.values["x"][1] == {"a": 1}
	with pytest.raises(TypeError):
		cast(dict[str, object], domain.values)["y"] = (1,)


def test_declared_domain_requires_tuple_values() -> None:
	with pytest.raises(TypeError):
		DeclaredDomain({"x": cast(tuple[object, ...], [1, 2])})


def test_point_constraint() -> None:
	constraint = Constraint.point({"a": True, "b": 1})
	assert constraint.allowed["a"] == (True,)
	assert constraint.allowed["b"] == (1,)
	assert constraint.leaves == ("a", "b")


def test_validate_domain_requires_exact_leaves() -> None:
	with pytest.raises(InvalidDomain) as info:
		_validated(DeclaredDomain({"b": (0, 1)}), _classifier("a"))
	assert "missing=['a']" in str(info.value)
	assert "extra=['b']" in str(info.value)


def test_validate_domain_rejects_an_empty_leaf_domain() -> None:
	with pytest.raises(InconsistentDomain):
		_validated(DeclaredDomain({"a": ()}), _classifier("a"))


def test_validate_domain_rejects_duplicate_values() -> None:
	with pytest.raises(InvalidDomain):
		_validated(DeclaredDomain({"a": (True, True)}), _classifier("a"))
	with pytest.raises(InvalidDomain):
		_validated(DeclaredDomain({"a": (1, 1)}), _classifier("a"))


def test_validate_domain_keeps_bool_and_int_distinct() -> None:
	# True and 1 are different values; the generic layer does not conflate them.
	_validated(DeclaredDomain({"a": (True, 1)}), _classifier("a"))


def test_validate_domain_rejects_unknown_order_sensitive_leaves() -> None:
	with pytest.raises(InvalidDomain):
		_validated(
			DeclaredDomain({"a": (0, 1)}, order_sensitive=frozenset({"b"})),
			_classifier("a"),
		)


def test_validate_constraint_rejects_unknown_leaves() -> None:
	domain = DeclaredDomain({"a": (0, 1)})
	classifier = _classifier("a")
	with pytest.raises(InvalidConstraint):
		validate_constraint(
			Constraint({"b": (0,)}), domain, classifier, StructuralValidator(), _ledger()
		)


def test_validate_constraint_rejects_empty_duplicate_and_out_of_domain_values() -> None:
	domain = DeclaredDomain({"a": (0, 1)})
	classifier = _classifier("a")
	with pytest.raises(InconsistentConstraint):
		validate_constraint(
			Constraint({"a": ()}), domain, classifier, StructuralValidator(), _ledger()
		)
	with pytest.raises(InvalidConstraint):
		validate_constraint(
			Constraint({"a": (0, 0)}), domain, classifier, StructuralValidator(), _ledger()
		)
	with pytest.raises(InvalidConstraint):
		validate_constraint(
			Constraint({"a": (2,)}), domain, classifier, StructuralValidator(), _ledger()
		)


def test_validate_constraint_preserves_bool_int_identity() -> None:
	domain = DeclaredDomain({"a": (True,)})
	classifier = _classifier("a")
	with pytest.raises(InvalidConstraint):
		validate_constraint(
			Constraint({"a": (1,)}), domain, classifier, StructuralValidator(), _ledger()
		)


def test_validate_classifier_rejects_duplicate_leaves() -> None:
	class _Duplicate:
		leaves = ("a", "a")

		def evaluate(self, assignment: Mapping[str, object]) -> Verdict:
			return Verdict.verdict("V")

	with pytest.raises(InvalidDomain):
		validate_classifier(cast(Classifier, _Duplicate()))


class _CountingValidator:
	def __init__(self) -> None:
		self.calls = 0

	def validate_value(self, leaf: str, value: object) -> None:
		self.calls += 1


def test_validation_charges_before_work() -> None:
	validator = _CountingValidator()
	ledger = _ledger(max_validations=1)
	domain = DeclaredDomain({"a": (0, 1)})
	with pytest.raises(BudgetExhausted) as info:
		validate_domain(domain, _classifier("a"), cast(ValueValidator, validator), ledger)
	assert info.value.hard is False
	assert validator.calls == 1
	assert ledger.exhausted(BudgetPool.VALIDATIONS)


def test_constraint_index_construction_charges_before_the_validator() -> None:
	validator = _CountingValidator()
	ledger = _ledger(max_validations=1)
	domain = DeclaredDomain({"a": (0, 1)})
	with pytest.raises(BudgetExhausted) as info:
		validate_constraint(
			Constraint({"a": (0, 1)}),
			domain,
			_classifier("a"),
			cast(ValueValidator, validator),
			ledger,
		)
	assert info.value.hard is False
	# The membership index over the two-value domain charges first and exhausts
	# after one entry, before the allowed-value loop reaches the validator.
	assert validator.calls == 0
	assert ledger.exhausted(BudgetPool.VALIDATIONS)


def test_constraint_allowed_value_charge_precedes_the_validator() -> None:
	validator = _CountingValidator()
	# The domain index (one value) costs 1; the single allowed value costs 1.
	# A cap of 1 exhausts at the index, so use a cap that lets the index finish
	# but stops the allowed-value loop before the validator.
	ledger = _ledger(max_validations=1)
	domain = DeclaredDomain({"a": (0,)})
	with pytest.raises(BudgetExhausted):
		validate_constraint(
			Constraint({"a": (0,)}),
			domain,
			_classifier("a"),
			cast(ValueValidator, validator),
			ledger,
		)
	# The index consumed the single unit; the allowed value never reached the validator.
	assert validator.calls == 0
	assert ledger.used(BudgetPool.VALIDATIONS) == 1


def test_declared_domain_build_stops_at_the_validation_boundary() -> None:
	ledger = BudgetLedger(ResourceBudget(max_validations=1))
	with pytest.raises(BudgetExhausted) as info:
		DeclaredDomain.build({"a": (0, 1)}, ledger=ledger)
	assert info.value.hard is False
	# The first node is charged and frozen; the second charge stops the traversal.
	assert ledger.used(BudgetPool.VALIDATIONS) == 1
	assert ledger.terminated
	assert ledger.exhausted(BudgetPool.VALIDATIONS)


def test_declared_domain_build_without_ledger_uses_provisional_caps() -> None:
	# A small domain builds fine and is deep-frozen.
	domain = DeclaredDomain.build({"a": ([1, 2], {"k": 1})})
	assert domain.values["a"][0] == (1, 2)
	assert domain.values["a"][1] == {"k": 1}


def test_constraint_build_stops_at_the_validation_boundary() -> None:
	ledger = BudgetLedger(ResourceBudget(max_validations=1))
	with pytest.raises(BudgetExhausted):
		Constraint.build({"a": (0, 1)}, ledger=ledger)
	assert ledger.used(BudgetPool.VALIDATIONS) == 1
	assert ledger.terminated
	assert ledger.exhausted(BudgetPool.VALIDATIONS)


def test_domain_equality_preserves_type_identity() -> None:
	assert DeclaredDomain({"a": (True,)}) != DeclaredDomain({"a": (1,)})
	assert DeclaredDomain({"a": (1,)}) == DeclaredDomain({"a": (1,)})
	assert hash(DeclaredDomain({"a": (True,)})) != hash(DeclaredDomain({"a": (1,)}))
	# A list and a tuple normalize to the same value and compare equal.
	assert DeclaredDomain({"a": ([1, 2],)}) == DeclaredDomain({"a": ((1, 2),)})


def test_domain_equality_preserves_enum_class_identity() -> None:
	from enum import Enum

	class _FirstEnum(Enum):
		MEMBER = 1

	class _SecondEnum(Enum):
		MEMBER = 1

	assert DeclaredDomain({"a": (_FirstEnum.MEMBER,)}) != DeclaredDomain(
		{"a": (_SecondEnum.MEMBER,)}
	)


def test_constraint_equality_preserves_type_identity() -> None:
	assert Constraint({"a": (True,)}) != Constraint({"a": (1,)})
	assert Constraint({"a": (1,)}) == Constraint({"a": (1,)})
	assert hash(Constraint({"a": (True,)})) != hash(Constraint({"a": (1,)}))


def test_build_charges_nested_work() -> None:
	ledger = BudgetLedger(ResourceBudget(max_validations=10))
	# [[1, 2, 3], 4] has 6 nodes: outer list + inner list + 3 ints + 1 int.
	DeclaredDomain.build({"a": ([[1, 2, 3], 4],)}, ledger=ledger)
	assert ledger.used(BudgetPool.VALIDATIONS) == 6


def test_build_stops_at_the_boundary_of_a_large_nested_value() -> None:
	ledger = BudgetLedger(ResourceBudget(max_validations=5))
	with pytest.raises(BudgetExhausted) as info:
		DeclaredDomain.build({"a": ([[1, 2, 3], 4],)}, ledger=ledger)
	assert info.value.hard is False
	# Five nodes were visited and charged; the sixth charge stopped the traversal.
	assert ledger.used(BudgetPool.VALIDATIONS) == 5
	assert ledger.terminated
	assert ledger.exhausted(BudgetPool.VALIDATIONS)


class _CountingMapping(Mapping[str, object]):
	"""A mapping that records how many keys a traversal actually visits."""

	def __init__(self, data: dict[str, object]) -> None:
		self._data = data
		self.visited = 0

	def __getitem__(self, key: str) -> object:
		return self._data[key]

	def __iter__(self) -> Iterator[str]:
		for key in self._data:
			self.visited += 1
			yield key

	def __len__(self) -> int:
		return len(self._data)


def test_build_visits_only_up_to_the_validation_boundary() -> None:
	# A large mapping must not be traversed in full before the ledger charge.
	counting = _CountingMapping({f"k{index}": index for index in range(1000)})
	ledger = BudgetLedger(ResourceBudget(max_validations=3))
	with pytest.raises(BudgetExhausted):
		DeclaredDomain.build({"a": (counting,)}, ledger=ledger)
	assert ledger.used(BudgetPool.VALIDATIONS) == 3
	assert ledger.terminated
	# The mapping node, its first key, and its first value consumed the cap; the
	# second key was fetched but not keyed, so at most two of 1000 keys were visited.
	assert counting.visited <= 2


def test_domain_and_constraint_snapshot_mapping_proxies() -> None:
	backing: dict[str, object] = {"a": 1}
	domain = DeclaredDomain({"x": (MappingProxyType(backing),)})
	constraint = Constraint({"x": (MappingProxyType(backing),)})
	domain_signature = hash(domain)
	constraint_signature = hash(constraint)
	backing["a"] = 2
	backing["b"] = 3
	assert domain.values["x"][0] == {"a": 1}
	assert constraint.allowed["x"][0] == {"a": 1}
	assert hash(domain) == domain_signature
	assert hash(constraint) == constraint_signature
	assert domain == DeclaredDomain({"x": (MappingProxyType({"a": 1}),)})
	assert constraint == Constraint({"x": (MappingProxyType({"a": 1}),)})


def test_nested_mapping_proxies_are_snapshotted() -> None:
	backing: dict[str, object] = {"a": 1}
	domain = DeclaredDomain({"x": ((MappingProxyType(backing), (1, 2)),)})
	backing["a"] = 2
	assert domain.values["x"][0] == ({"a": 1}, (1, 2))
	assert domain == DeclaredDomain({"x": ((MappingProxyType({"a": 1}), (1, 2)),)})


def test_cyclic_domain_and_constraint_values_are_rejected() -> None:
	cyclic: list[object] = []
	cyclic.append(cyclic)
	with pytest.raises(UnsupportedValue):
		DeclaredDomain({"x": (cyclic,)})
	with pytest.raises(UnsupportedValue):
		Constraint({"x": (cyclic,)})
	with pytest.raises(UnsupportedValue):
		DeclaredDomain.build({"x": (cyclic,)})
	with pytest.raises(UnsupportedValue):
		Constraint.build({"x": (cyclic,)})
