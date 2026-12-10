# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Three-valued streaming relevance and real-engine differential checks."""

from __future__ import annotations

import itertools
from collections.abc import Mapping
from dataclasses import dataclass
from enum import auto
from types import MappingProxyType
from typing import Dict, Tuple, cast

import pytest

from morals import (
	AssessedCase,
	Assessment,
	BooleanType,
	EngineContract,
	EngineRegistration,
	ImpactSubject,
	IntegerType,
	KantianMotive,
	MoralEngine,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
	RelationshipImpact,
	RelationshipType,
	ValueSet,
	default_engine_registrations,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration
from morals.adapters.engine_adapter import (
	EngineAnalysis,
	EngineAnalysisNotSupported,
	EngineAnalysisStatus,
	build_engine_analysis,
)
from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	Classifier,
	Constraint,
	DeclaredDomain,
	Determination,
	DomainStrategy,
	Relevance,
	RelevanceReport,
	RelevanceStatus,
	ResourceBudget,
	ScanStatus,
	constant_classifier,
	function_classifier,
	relevance,
	scan,
	value_key,
)


def _domain(**values: Tuple[object, ...]) -> DeclaredDomain:
	return DeclaredDomain(dict(values))


def _allowed(leaf: str, constraint: Constraint, domain: DeclaredDomain) -> Tuple[object, ...]:
	return constraint.allowed.get(leaf, domain.values[leaf])


def _oracle_statuses(
	classifier: Classifier, constraint: Constraint, domain: DeclaredDomain
) -> Dict[str, str]:
	"""Independent exhaustive relevance statuses for a small finite domain."""
	leaves = classifier.leaves
	allowed = {leaf: _allowed(leaf, constraint, domain) for leaf in leaves}
	variables = tuple(leaf for leaf in leaves if len(allowed[leaf]) > 1)
	fixed = {leaf: allowed[leaf][0] for leaf in leaves if len(allowed[leaf]) == 1}
	statuses: Dict[str, str] = {}
	for target in variables:
		others = tuple(leaf for leaf in variables if leaf != target)
		relevant = False
		for combo in itertools.product(*(allowed[leaf] for leaf in others)):
			base = dict(fixed)
			base.update(dict(zip(others, combo)))
			verdicts: set[str] = set()
			for value in allowed[target]:
				assignment = MappingProxyType({**base, target: value})
				result = classifier.evaluate(assignment)
				if result.ok:
					assert result.value is not None
					verdicts.add(result.value)
			if len(verdicts) > 1:
				relevant = True
				break
		statuses[target] = (
			RelevanceStatus.RELEVANT.value if relevant else RelevanceStatus.IRRELEVANT_PROVEN.value
		)
	return statuses


def _assert_matches_oracle(
	classifier: Classifier, constraint: Constraint, domain: DeclaredDomain
) -> RelevanceReport:
	report = relevance(classifier, constraint, domain)
	assert report.complete is True
	assert report.exhausted is False
	assert report.statuses() == _oracle_statuses(classifier, constraint, domain)
	assert set(report.per_leaf) == set(report.unresolved_leaves)
	assert set(report.unresolved_leaves) | set(report.fixed_leaves) == set(classifier.leaves)
	assert not (set(report.unresolved_leaves) & set(report.fixed_leaves))
	for leaf, record in report.per_leaf.items():
		if record.status is RelevanceStatus.RELEVANT:
			_assert_valid_witness(record, classifier, constraint, domain)
		else:
			assert record.witness is None
			assert record.verdicts is None
	return report


def _assert_valid_witness(
	record: Relevance,
	classifier: Classifier,
	constraint: Constraint,
	domain: DeclaredDomain,
) -> None:
	assert record.status is RelevanceStatus.RELEVANT
	assert record.witness is not None
	first, second = record.witness
	assert set(first) == set(classifier.leaves) == set(second)
	for leaf in classifier.leaves:
		allowed_keys = {value_key(value) for value in _allowed(leaf, constraint, domain)}
		assert value_key(first[leaf]) in allowed_keys
		assert value_key(second[leaf]) in allowed_keys
		if leaf == record.leaf:
			assert value_key(first[leaf]) != value_key(second[leaf])
		else:
			assert value_key(first[leaf]) == value_key(second[leaf])
	first_result = classifier.evaluate(first)
	second_result = classifier.evaluate(second)
	assert first_result.ok is True
	assert second_result.ok is True
	assert first_result.value is not None
	assert second_result.value is not None
	assert first_result.value != second_result.value
	assert record.verdicts == (first_result.value, second_result.value)
	assert record.failure_count >= 0


def test_boolean_circuits_match_exhaustive_oracle() -> None:
	circuits = {
		"or_and": lambda values: "1" if (values["a"] or (values["b"] and values["c"])) else "0",
		"and": lambda values: "1" if (values["a"] and values["b"]) else "0",
		"majority": lambda values: (
			"1" if sum(1 for value in values.values() if value) >= 2 else "0"
		),
		"a_only": lambda values: "1" if values["a"] else "0",
		"constant": lambda values: "1",
	}
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	for name, fn in circuits.items():
		classifier = function_classifier(name, ("a", "b", "c"), fn)
		_assert_matches_oracle(classifier, Constraint({}), domain)


def test_constant_classifier_proves_every_unresolved_leaf_irrelevant() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	report = relevance(classifier, Constraint({}), domain)
	assert report.complete is True
	assert report.exhausted is False
	assert report.statuses() == {
		"a": RelevanceStatus.IRRELEVANT_PROVEN.value,
		"b": RelevanceStatus.IRRELEVANT_PROVEN.value,
	}
	assert report.evaluations == 8  # 2 targets x 4 completions
	assert report.failures == {}
	assert report.failure_scope is None


def test_known_irrelevant_variable_and_witness_pair() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	report = _assert_matches_oracle(classifier, Constraint({}), domain)
	assert report.statuses() == {"a": "relevant", "b": "irrelevant_proven"}
	_assert_valid_witness(report.per_leaf["a"], classifier, Constraint({}), domain)


def test_context_dependent_relevance_under_a_fixed_context() -> None:
	classifier = function_classifier(
		"conditional",
		("a", "b"),
		lambda values: "X" if values["a"] else ("Y" if values["b"] else "Z"),
	)
	domain = _domain(a=(False, True), b=(False, True))
	full = _assert_matches_oracle(classifier, Constraint({}), domain)
	assert full.statuses() == {"a": "relevant", "b": "relevant"}

	fixed_a = _assert_matches_oracle(classifier, Constraint({"a": (True,)}), domain)
	assert fixed_a.unresolved_leaves == ("b",)
	assert fixed_a.fixed_leaves == ("a",)
	assert fixed_a.statuses() == {"b": "irrelevant_proven"}
	assert fixed_a.evaluations == 2


def test_constrained_two_value_leaf_is_unresolved_s6() -> None:
	classifier = function_classifier(
		"same", ("a", "b"), lambda values: "same" if values["a"] == values["b"] else "diff"
	)
	domain = _domain(a=(False, True), b=(False, True))
	constraint = Constraint({"a": (True, False), "b": (True,)})
	report = _assert_matches_oracle(classifier, constraint, domain)
	assert report.unresolved_leaves == ("a",)
	assert report.fixed_leaves == ("b",)
	assert report.statuses() == {"a": "relevant"}
	assert report.evaluations == 2
	_assert_valid_witness(report.per_leaf["a"], classifier, constraint, domain)


def test_singleton_constrained_and_singleton_domain_leaves_are_fixed() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(True,), b=(False, True))
	constraint = Constraint({"a": (True,), "b": (False,)})
	report = relevance(classifier, constraint, domain)
	assert report.complete is True
	assert report.unresolved_leaves == ()
	assert report.fixed_leaves == ("a", "b")
	assert report.per_leaf == {}
	assert report.evaluations == 0
	assert report.exhausted is False
	assert report.failures == {}


def test_multivalued_verdicts_produce_a_witness_pair() -> None:
	classifier = function_classifier(
		"four", ("a", "b"), lambda values: f"{values['a']}{values['b']}"
	)
	domain = _domain(a=(0, 1), b=(0, 1))
	report = _assert_matches_oracle(classifier, Constraint({}), domain)
	assert set(report.statuses().values()) == {"relevant"}
	for record in report.per_leaf.values():
		assert record.verdicts is not None
		assert len(set(record.verdicts)) == 2


def _partial_classifier(values: Mapping[str, object]) -> str:
	if values["a"] is False:
		raise OverflowError("a is false")
	return "X" if values["b"] else "Y"


def test_mixed_success_and_failure_does_not_use_failures_as_witnesses() -> None:
	classifier = function_classifier("partial", ("a", "b"), _partial_classifier)
	domain = _domain(a=(False, True), b=(False, True))
	report = relevance(classifier, Constraint({}), domain)
	assert report.complete is True
	assert report.statuses() == {
		"a": "irrelevant_proven",
		"b": "relevant",
	}
	assert report.per_leaf["a"].failure_count == 2
	assert report.per_leaf["b"].failure_count == 2
	assert report.failures == {"overflow": 4}
	assert report.evaluations == 8
	assert report.failure_scope is not None
	assert "success" in report.failure_scope
	_assert_valid_witness(report.per_leaf["b"], classifier, Constraint({}), domain)


def test_all_failure_domain_is_verdict_irrelevant_with_failure_scope() -> None:
	def always_fails(values: Mapping[str, object]) -> str:
		raise OverflowError("always")

	classifier = function_classifier("failing", ("a", "b"), always_fails)
	domain = _domain(a=(False, True), b=(False, True))
	report = relevance(classifier, Constraint({}), domain)
	assert report.complete is True
	assert report.exhausted is False
	assert report.statuses() == {
		"a": "irrelevant_proven",
		"b": "irrelevant_proven",
	}
	assert report.evaluations == 8
	assert report.failures == {"overflow": 8}
	assert report.per_leaf["a"].failure_count == 4
	assert report.per_leaf["b"].failure_count == 4
	assert report.failure_scope is not None


def test_disconnected_success_domain_defeats_individual_irrelevance() -> None:
	"""Every leaf is verdict-irrelevant, yet the classifier is not determined.

	The successful completions (False, False) -> GOOD and (True, True) -> BAD are
	isolated. Every axis-parallel line contains a failure, so neither leaf has a
	witness pair of distinct successful verdicts, even though two successful
	verdicts exist across the disconnected successful domain.
	"""

	def disconnected(values: Mapping[str, object]) -> str:
		if not values["a"] and not values["b"]:
			return "GOOD"
		if values["a"] and values["b"]:
			return "BAD"
		raise OverflowError("the successful domain is disconnected")

	classifier = function_classifier("disconnected", ("a", "b"), disconnected)
	domain = _domain(a=(False, True), b=(False, True))
	report = relevance(classifier, Constraint({}), domain)
	assert report.complete is True
	assert report.statuses() == {
		"a": "irrelevant_proven",
		"b": "irrelevant_proven",
	}
	assert report.evaluations == 8
	assert report.failures == {"overflow": 4}
	assert report.failure_scope is not None
	assert "disconnected" in report.failure_scope

	scan_result = scan(classifier, Constraint({}), domain)
	assert scan_result.status is ScanStatus.EXHAUSTIVE
	assert scan_result.successful == 2
	assert scan_result.failures == {"overflow": 2}
	assert scan_result.witnessed == frozenset({"GOOD", "BAD"})
	assert scan_result.determination is Determination.NOT_DETERMINED
	assert scan_result.determined_conditional is False


def test_budget_exhaustion_before_any_witness_marks_unknown() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	for cap in (0, 1):
		report = relevance(
			classifier,
			Constraint({}),
			domain,
			budget=ResourceBudget(max_evaluations=cap),
		)
		assert report.complete is False
		assert report.exhausted is True
		assert report.exhausted_reason == "max_evaluations"
		assert report.statuses() == {
			"a": "unknown",
			"b": "unknown",
		}
		assert report.evaluations == cap
		assert report.failure_scope is None


def test_budget_preserves_relevant_result_before_later_unknown() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	report = relevance(
		classifier,
		Constraint({}),
		domain,
		budget=ResourceBudget(max_evaluations=2),
	)
	assert report.statuses() == {"a": "relevant", "b": "unknown"}
	assert report.per_leaf["a"].verdicts is not None
	assert report.complete is False
	assert report.exhausted is True
	assert report.evaluations == 2


def test_budget_preserves_irrelevance_proof_before_later_unknown() -> None:
	classifier = function_classifier(
		"b_only", ("a", "b"), lambda values: "V" if values["b"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	for cap, expected in (
		(4, {"a": "irrelevant_proven", "b": "unknown"}),
		(5, {"a": "irrelevant_proven", "b": "unknown"}),
		(6, {"a": "irrelevant_proven", "b": "relevant"}),
	):
		report = relevance(
			classifier,
			Constraint({}),
			domain,
			budget=ResourceBudget(max_evaluations=cap),
		)
		assert report.statuses() == expected
		assert report.complete is (cap == 6)
		assert report.exhausted is (cap != 6)
		assert report.evaluations == cap


def test_exact_evaluation_boundary_is_complete_without_a_failed_charge() -> None:
	classifier = function_classifier(
		"b_only", ("a", "b"), lambda values: "V" if values["b"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_evaluations=6))
	report = relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert report.complete is True
	assert report.exhausted is False
	assert report.evaluations == 6
	assert ledger.used(BudgetPool.EVALUATIONS) == 6
	assert ledger.usage().evaluations == 6
	assert ledger.exhausted(BudgetPool.EVALUATIONS) is False


def test_cumulative_prior_evaluations_are_respected() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_evaluations=6))
	ledger.charge(BudgetPool.EVALUATIONS, 2)
	report = relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert report.evaluations == 4
	assert report.statuses() == {"a": "relevant", "b": "unknown"}
	assert report.complete is False
	assert report.exhausted is True
	assert ledger.usage().evaluations == 6
	assert report.budget_usage.evaluations == 6


def test_relevance_charges_the_admissible_product_once() -> None:
	classifier = constant_classifier(("a", "b", "c"), "V")
	domain = _domain(a=(False, True), b=(0, 1), c=("x", "y", "z"))
	ledger = BudgetLedger(ResourceBudget(max_completions=12))
	report = relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert report.complete is True
	assert report.evaluations == 36  # 3 targets x the 12-completion product
	assert ledger.used(BudgetPool.COMPLETIONS) == 12
	assert ledger.used(BudgetPool.EVALUATIONS) == 36
	assert report.budget_usage.completions == 12


def test_relevance_product_is_the_constrained_admissible_space() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_completions=2))
	report = relevance(classifier, Constraint({"a": (True,)}), domain, ledger=ledger)
	assert report.unresolved_leaves == ("b",)
	assert report.evaluations == 2
	assert ledger.used(BudgetPool.COMPLETIONS) == 2


def test_relevance_completions_cap_is_hard_and_before_evaluation() -> None:
	calls: list[Mapping[str, object]] = []

	def counting(values: Mapping[str, object]) -> str:
		calls.append(values)
		return "V"

	classifier = function_classifier("counting", ("a", "b"), counting)
	domain = _domain(a=(False, True), b=(False, True))
	with pytest.raises(BudgetExhausted) as info:
		relevance(classifier, Constraint({}), domain, budget=ResourceBudget(max_completions=3))
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert calls == []


def test_relevance_product_guard_is_bounded_before_enumeration() -> None:
	calls: list[Mapping[str, object]] = []

	def counting(values: Mapping[str, object]) -> str:
		calls.append(values)
		return "V"

	classifier = function_classifier("counting", ("a", "b"), counting)
	domain = _domain(a=tuple(range(500)), b=tuple(range(500)))
	with pytest.raises(BudgetExhausted) as info:
		relevance(
			classifier,
			Constraint({}),
			domain,
			budget=ResourceBudget(max_completions=100_000),
		)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert calls == []


def test_relevance_completion_boundary_includes_prior_usage() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_completions=5))
	ledger.charge(BudgetPool.COMPLETIONS, 1)
	report = relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert report.complete is True
	assert ledger.used(BudgetPool.COMPLETIONS) == 5

	exhausted = BudgetLedger(ResourceBudget(max_completions=5))
	exhausted.charge(BudgetPool.COMPLETIONS, 2)
	with pytest.raises(BudgetExhausted) as info:
		relevance(classifier, Constraint({}), domain, ledger=exhausted)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert info.value.hard is True


def test_zero_unresolved_leaves_charges_the_point_product() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(True,), b=(False,))
	ledger = BudgetLedger(ResourceBudget(max_completions=1))
	report = relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert report.unresolved_leaves == ()
	assert report.evaluations == 0
	assert report.complete is True
	assert ledger.used(BudgetPool.COMPLETIONS) == 1

	exhausted = BudgetLedger(ResourceBudget(max_completions=1))
	exhausted.charge(BudgetPool.COMPLETIONS, 1)
	with pytest.raises(BudgetExhausted) as info:
		relevance(classifier, Constraint({}), domain, ledger=exhausted)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert info.value.hard is True


def test_a_witness_stops_evaluations_not_the_completion_guard() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_completions=4))
	report = relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert report.statuses() == {"a": "relevant", "b": "irrelevant_proven"}
	assert report.evaluations == 6
	assert ledger.used(BudgetPool.COMPLETIONS) == 4


def test_terminated_ledger_performs_no_relevance_work() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_evaluations=1))
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.EVALUATIONS, 2)
	with pytest.raises(BudgetExhausted) as info:
		relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert info.value.terminated is True


def test_validation_exhaustion_propagates_before_relevance() -> None:
	classifier = constant_classifier(("a",), "V")
	domain = _domain(a=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_validations=0))
	with pytest.raises(BudgetExhausted):
		relevance(classifier, Constraint({}), domain, ledger=ledger)
	assert not ledger.usage().evaluations


def test_relevance_record_invariants() -> None:
	first = MappingProxyType({"a": True, "b": False})
	second = MappingProxyType({"a": False, "b": False})
	valid = Relevance(
		leaf="a",
		status=RelevanceStatus.RELEVANT,
		witness=(first, second),
		verdicts=("X", "Y"),
	)
	assert valid.witness is not None

	with pytest.raises(ValueError):
		Relevance(leaf="a", status=RelevanceStatus.RELEVANT, verdicts=("X", "Y"))
	with pytest.raises(ValueError):
		Relevance(
			leaf="a",
			status=RelevanceStatus.RELEVANT,
			witness=(first, second),
			verdicts=("X", "X"),
		)
	with pytest.raises(ValueError):
		Relevance(
			leaf="a",
			status=RelevanceStatus.RELEVANT,
			witness=(first, MappingProxyType({"a": True, "b": False})),
			verdicts=("X", "Y"),
		)
	with pytest.raises(ValueError):
		Relevance(
			leaf="a",
			status=RelevanceStatus.RELEVANT,
			witness=(first, MappingProxyType({"a": True, "c": False})),
			verdicts=("X", "Y"),
		)
	with pytest.raises(ValueError):
		Relevance(
			leaf="a",
			status=RelevanceStatus.RELEVANT,
			witness=(first, MappingProxyType({"a": False, "b": True})),
			verdicts=("X", "Y"),
		)
	with pytest.raises(ValueError):
		Relevance(leaf="a", status=RelevanceStatus.IRRELEVANT_PROVEN, witness=(first, second))
	with pytest.raises(ValueError):
		Relevance(leaf="a", status=RelevanceStatus.UNKNOWN)


def test_relevance_witness_is_deeply_frozen() -> None:
	source: Dict[str, object] = {"a": True, "b": [1]}
	other: Dict[str, object] = {"a": False, "b": [1]}
	record = Relevance(
		leaf="a",
		status=RelevanceStatus.RELEVANT,
		witness=(MappingProxyType(source), MappingProxyType(other)),
		verdicts=("X", "Y"),
	)
	source["b"] = [9]
	other["b"] = [8]
	assert record.witness is not None
	assert record.witness[0]["b"] == (1,)
	assert record.witness[1]["b"] == (1,)


def test_relevance_verdicts_are_a_snapshot_tuple() -> None:
	first = MappingProxyType({"a": True})
	second = MappingProxyType({"a": False})
	with pytest.raises(ValueError):
		Relevance(
			leaf="a",
			status=RelevanceStatus.RELEVANT,
			witness=(first, second),
			verdicts=cast(Tuple[str, str], ["X", "Y"]),
		)
	record = Relevance(
		leaf="a",
		status=RelevanceStatus.RELEVANT,
		witness=(first, second),
		verdicts=("X", "Y"),
	)
	assert isinstance(record.verdicts, tuple)
	assert record.verdicts == ("X", "Y")


def test_relevance_report_requires_witness_coverage_of_declared_leaves() -> None:
	covered = Relevance(
		leaf="a",
		status=RelevanceStatus.RELEVANT,
		witness=(
			MappingProxyType({"a": True, "b": False}),
			MappingProxyType({"a": False, "b": False}),
		),
		verdicts=("X", "Y"),
	)
	valid = RelevanceReport(
		per_leaf={"a": covered},
		complete=True,
		evaluations=2,
		exhausted=False,
		budget_usage=BudgetUsage(),
		failures={},
		leaves=("a", "b"),
		unresolved_leaves=("a",),
		fixed_leaves=("b",),
	)
	assert valid.statuses() == {"a": "relevant"}

	missing = Relevance(
		leaf="a",
		status=RelevanceStatus.RELEVANT,
		witness=(MappingProxyType({"a": True}), MappingProxyType({"a": False})),
		verdicts=("X", "Y"),
	)
	with pytest.raises(ValueError):
		RelevanceReport(
			per_leaf={"a": missing},
			complete=True,
			evaluations=2,
			exhausted=False,
			budget_usage=BudgetUsage(),
			failures={},
			leaves=("a", "b"),
			unresolved_leaves=("a",),
			fixed_leaves=("b",),
		)

	extra = Relevance(
		leaf="a",
		status=RelevanceStatus.RELEVANT,
		witness=(
			MappingProxyType({"a": True, "b": False, "c": True}),
			MappingProxyType({"a": False, "b": False, "c": True}),
		),
		verdicts=("X", "Y"),
	)
	with pytest.raises(ValueError):
		RelevanceReport(
			per_leaf={"a": extra},
			complete=True,
			evaluations=2,
			exhausted=False,
			budget_usage=BudgetUsage(),
			failures={},
			leaves=("a", "b"),
			unresolved_leaves=("a",),
			fixed_leaves=("b",),
		)


def test_relevance_report_invariants() -> None:
	empty = RelevanceReport(
		per_leaf={},
		complete=True,
		evaluations=0,
		exhausted=False,
		budget_usage=BudgetUsage(),
		failures={},
		leaves=(),
		unresolved_leaves=(),
		fixed_leaves=(),
	)
	assert empty.statuses() == {}
	unknown = Relevance(leaf="a", status=RelevanceStatus.UNKNOWN, detail="max_evaluations")
	with pytest.raises(ValueError):
		RelevanceReport(
			per_leaf={"a": unknown},
			complete=True,
			evaluations=0,
			exhausted=False,
			budget_usage=BudgetUsage(),
			failures={},
			leaves=("a",),
			unresolved_leaves=("a",),
			fixed_leaves=(),
		)
	valid_unknown = RelevanceReport(
		per_leaf={"a": unknown},
		complete=False,
		evaluations=0,
		exhausted=True,
		budget_usage=BudgetUsage(),
		failures={},
		leaves=("a",),
		unresolved_leaves=("a",),
		fixed_leaves=(),
		exhausted_reason="max_evaluations",
	)
	assert valid_unknown.statuses() == {"a": "unknown"}
	with pytest.raises(ValueError):
		RelevanceReport(
			per_leaf={"a": unknown},
			complete=False,
			evaluations=0,
			exhausted=True,
			budget_usage=BudgetUsage(),
			failures={},
			leaves=("a",),
			unresolved_leaves=("a",),
			fixed_leaves=(),
			exhausted_reason=None,
		)


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _empty_case(registration: EngineRegistration, label: str) -> AssessedCase:
	"""Return a case that supplies no exact values for the contract's premises."""
	return AssessedCase.from_entries(label, {}, registration.contract.may_read)


def _leaf_value_count(analysis: EngineAnalysis) -> int:
	domain = analysis.domain
	assert domain is not None
	return sum(len(values) for values in domain.values.values())


def _assert_relevance_matches_oracle(analysis: EngineAnalysis) -> RelevanceReport:
	"""Run the analysis relevance and compare it with the exhaustive oracle."""
	classifier = analysis.classifier
	constraint = analysis.constraint
	domain = analysis.domain
	assert classifier is not None
	assert constraint is not None
	assert domain is not None
	report = analysis.run_relevance()
	assert report.complete is True
	assert report.exhausted is False
	assert report.statuses() == _oracle_statuses(classifier, constraint, domain)
	return report


def test_kantian_constrained_two_value_leaf_is_unresolved() -> None:
	registration = _registration("kantian")
	case = AssessedCase.from_entries(
		"kantian_s6",
		{
			"kantian.maxim_fails_conception": Assessment.constrained(ValueSet((False, True))),
			"kantian.maxim_fails_will": Assessment.constrained(ValueSet((False,))),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.DUTY),
		},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(registration, "kantian_s6", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	report = _assert_relevance_matches_oracle(analysis)
	assert report.unresolved_leaves == ("kantian.maxim_fails_conception",)
	assert report.fixed_leaves == (
		"kantian.maxim_fails_will",
		"kantian.omission_fails_conception",
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	)
	assert report.statuses() == {"kantian.maxim_fails_conception": "relevant"}
	assert report.evaluations == 2


def test_real_engine_relevance_uses_the_construction_ledger() -> None:
	registration = _registration("kantian")
	ledger = BudgetLedger()
	analysis = build_engine_analysis(
		registration,
		"kantian_ledger",
		_empty_case(registration, "kantian_ledger"),
		ledger=ledger,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	leaf_value_count = _leaf_value_count(analysis)
	# Construction pulls, candidate-freezes, and domain-freezes each scalar.
	assert analysis.budget_usage.validations == 3 * leaf_value_count
	assert analysis.budget_usage.completions == 0
	report = analysis.run_relevance()
	assert report.complete is True
	assert report.evaluations == 21
	assert report.budget_usage.evaluations == 21
	assert report.budget_usage.completions == 96
	# Relevance re-keys every domain value once on the same retained ledger.
	assert report.budget_usage.validations == 4 * leaf_value_count
	assert ledger.usage() == report.budget_usage
	assert analysis.current_budget_usage == report.budget_usage


def test_kantian_contextual_relevance() -> None:
	registration = _registration("kantian")
	empty = build_engine_analysis(registration, "kantian", _empty_case(registration, "kantian"))
	assert empty.status is EngineAnalysisStatus.SUPPORTED, empty.reason
	report = _assert_relevance_matches_oracle(empty)
	assert report.statuses() == {
		"kantian.maxim_fails_conception": "relevant",
		"kantian.maxim_fails_will": "relevant",
		"kantian.omission_fails_conception": "relevant",
		"kantian.humanity_used_merely_as_means": "relevant",
		"kantian.humanity_end_adopted": "relevant",
		"kantian.motive": "relevant",
	}
	assert report.evaluations == 21

	def _with_fixed_conception(value: bool) -> RelevanceReport:
		case = AssessedCase.from_entries(
			"kantian",
			{"kantian.maxim_fails_conception": Assessment.exact(value)},
			registration.contract.may_read,
		)
		analysis = build_engine_analysis(registration, "kantian", case)
		assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
		return _assert_relevance_matches_oracle(analysis)

	true_report = _with_fixed_conception(True)
	assert true_report.unresolved_leaves == (
		"kantian.maxim_fails_will",
		"kantian.omission_fails_conception",
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	)
	assert true_report.fixed_leaves == ("kantian.maxim_fails_conception",)
	assert set(true_report.statuses().values()) == {"irrelevant_proven"}
	assert true_report.evaluations == 240

	false_report = _with_fixed_conception(False)
	assert false_report.fixed_leaves == ("kantian.maxim_fails_conception",)
	assert set(false_report.statuses().values()) == {"relevant"}
	assert false_report.evaluations == 19


def test_nietzschean_rank_tension_is_relevant_and_appropriation_is_not() -> None:
	registration = _registration("nietzschean")
	analysis = build_engine_analysis(
		registration,
		"nietzschean",
		_empty_case(registration, "nietzschean"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	# The full contract domain is finite and needs no preset or declaration.
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	report = _assert_relevance_matches_oracle(analysis)
	# A complete noble or slave pattern plus a contradictory rank order is
	# UNDIAGNOSED, so rank_order can change the verdict. Appropriation is
	# reported but is not read by the corrected diagnosis.
	assert report.per_leaf["nietzschean.rank_order"].status is RelevanceStatus.RELEVANT
	assert report.per_leaf["nietzschean.appropriation"].status is (
		RelevanceStatus.IRRELEVANT_PROVEN
	)
	assert report.statuses() == {
		"nietzschean.self_reverence": "relevant",
		"nietzschean.creative_overflow": "relevant",
		"nietzschean.ressentiment": "relevant",
		"nietzschean.herd_conformity": "relevant",
		"nietzschean.life_denial": "relevant",
		"nietzschean.rank_order": "relevant",
		"nietzschean.appropriation": "irrelevant_proven",
	}
	assert report.failures == {}
	assert report.evaluations == 3089


def test_care_declared_list_orderings_are_verdict_irrelevant() -> None:
	registration = _registration("ethics_of_care")
	small = RelationshipType.CITIZEN_STATE
	big = RelationshipType.NEIGHBOR_NEIGHBOR
	orders = ((big,) + (small,) * 5, (small,) * 5 + (big,))
	declaration = FiniteDomainDeclaration(
		{"trust_impact.relationships_affected": orders},
		note="care ordering relevance fixture",
		engine_id="ethics_of_care",
	)
	case = AssessedCase.from_entries(
		"care_order",
		{
			"trust_impact.impact_type": Assessment.exact((RelationshipImpact.EXPLOITS,)),
			"consequences.individual_impact": Assessment.exact({}),
		},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(registration, "care_order", case, declaration=declaration)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE
	report = _assert_relevance_matches_oracle(analysis)
	assert report.unresolved_leaves == ("trust_impact.relationships_affected",)
	assert report.fixed_leaves == (
		"trust_impact.impact_type",
		"consequences.individual_impact",
	)
	assert report.statuses() == {"trust_impact.relationships_affected": "irrelevant_proven"}
	assert report.evaluations == 2


def test_canonical_relevance_workloads() -> None:
	workloads = (
		(
			"rawlsian",
			FiniteDomainDeclaration(
				{
					"rawlsian.least_advantaged_position": (0, 1, 2),
					"rawlsian.best_alternative_least_advantaged_position": (0, 1, 2),
				},
				note="rawlsian relevance workload fixture",
			),
			{
				"rawlsian.equal_basic_liberties": "relevant",
				"rawlsian.fair_value_of_political_liberties": "relevant",
				"rawlsian.fair_equality_of_opportunity": "relevant",
				"rawlsian.least_advantaged_position": "relevant",
				"rawlsian.best_alternative_least_advantaged_position": "relevant",
			},
		),
		(
			"ethics_of_care",
			FiniteDomainDeclaration(
				{
					"trust_impact.impact_type": (
						(),
						(RelationshipImpact.NURTURES,),
						(RelationshipImpact.EXPLOITS,),
					),
					"trust_impact.relationships_affected": (
						(),
						(RelationshipType.PARENT_CHILD,),
						(RelationshipType.CITIZEN_STATE,),
					),
					"consequences.individual_impact": (
						{},
						{ImpactSubject.CHILD: 0},
						{ImpactSubject.CHILD: 1},
						{ImpactSubject.CITIZENS: 0},
					),
				},
				note="care relevance workload fixture",
				engine_id="ethics_of_care",
			),
			{
				"trust_impact.impact_type": "relevant",
				"trust_impact.relationships_affected": "relevant",
				"consequences.individual_impact": "relevant",
			},
		),
	)
	for engine_id, declaration, expected in workloads:
		registration = _registration(engine_id)
		ledger_budget = ResourceBudget(
			max_completions=1_000_000,
			max_evaluations=1_000_000,
			max_validations=1_000_000,
		)
		ledger = BudgetLedger(ledger_budget)
		analysis = build_engine_analysis(
			registration,
			engine_id,
			_empty_case(registration, engine_id),
			declaration=declaration,
			ledger=ledger,
		)
		assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
		assert analysis.domain is not None
		assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE
		report = _assert_relevance_matches_oracle(analysis)
		assert report.complete is True
		assert report.statuses() == expected
		assert report.budget_usage.evaluations <= 1_000_000
		assert report.failures == {}
		assert ledger.usage() == report.budget_usage


def test_rawlsian_integer_relevance_depends_on_the_fixed_context() -> None:
	registration = _registration("rawlsian")
	best_leaf = "rawlsian.best_alternative_least_advantaged_position"

	def _context(declared_values: tuple[int, ...]) -> RelevanceReport:
		case = AssessedCase.from_entries(
			"rawlsian",
			{
				"rawlsian.equal_basic_liberties": Assessment.exact(True),
				"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
				"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
				"rawlsian.least_advantaged_position": Assessment.exact(0),
			},
			registration.contract.may_read,
		)
		analysis = build_engine_analysis(
			registration,
			"rawlsian",
			case,
			declaration=FiniteDomainDeclaration(
				{best_leaf: declared_values},
				note="conditional integer relevance fixture",
			),
		)
		assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
		return _assert_relevance_matches_oracle(analysis)

	relevant = _context((0, 1, 2))
	assert relevant.unresolved_leaves == (best_leaf,)
	assert relevant.fixed_leaves == (
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
	)
	assert relevant.statuses() == {best_leaf: "relevant"}
	assert relevant.evaluations == 2
	record = relevant.per_leaf[best_leaf]
	assert record.verdicts is not None
	assert set(record.verdicts) == {
		"JUST_BASIC_STRUCTURE",
		"VIOLATES_DIFFERENCE_PRINCIPLE",
	}

	irrelevant = _context((3, 4, 5))
	assert irrelevant.statuses() == {best_leaf: "irrelevant_proven"}
	assert irrelevant.evaluations == 3


class _FailureVerdict(PhilosophicalMoralValue):
	"""A verdict for the synthetic evaluation that completes normally."""

	COMPLETED = auto()

	def to_core(self) -> MoralValue:
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		return "The synthetic evaluation completed without an arithmetic failure."


_FAILURE_EXPONENT = PremiseDefinition(
	key="synthetic_failure.exponent",
	title="Synthetic exponent",
	description="An exponent whose declared values straddle the float overflow boundary.",
	semantics="Two is safe; four hundred overflows the synthetic float power.",
	semantics_id="synthetic_failure.exponent.v1",
	owner="synthetic_failure",
	value_type=IntegerType(),
	domain_note="The declared value set {2, 400}.",
	domain_constraint=ValueSet((2, 400)),
)

_FAILURE_EXPLODE = PremiseDefinition(
	key="synthetic_failure.explode",
	title="Synthetic failure switch",
	description="A boolean that makes the synthetic engine raise a recorded error.",
	semantics="True raises a ValueError inside the synthetic rule; false evaluates it.",
	semantics_id="synthetic_failure.explode.v1",
	owner="synthetic_failure",
	value_type=BooleanType(),
	domain_note="True or false.",
)


@dataclass(frozen=True)
class _FailurePremises:
	"""The typed view the synthetic partial-function engine reads."""

	exponent: int
	explode: bool


_FAILURE_CONTRACT = EngineContract(
	engine_id="synthetic_failure",
	display_name="Synthetic Failure",
	version="1",
	verdict_type=_FailureVerdict,
	premise_type=_FailurePremises,
	bindings=(
		PremiseBinding(_FAILURE_EXPONENT, "exponent", "The synthetic float exponent."),
		PremiseBinding(_FAILURE_EXPLODE, "explode", "The synthetic failure switch."),
	),
)


class _FailureEngine(MoralEngine[_FailurePremises, _FailureVerdict]):
	"""A minimal engine that raises on part of its otherwise finite domain."""

	contract = _FAILURE_CONTRACT

	def evaluate_case(self, action: str, premises: _FailurePremises) -> _FailureVerdict:
		if premises.explode:
			raise ValueError("the synthetic failure switch is set")
		power = 10.0**premises.exponent
		if power <= 0:
			raise ValueError("the synthetic power must be positive")
		return _FailureVerdict.COMPLETED


def _failure_registration() -> EngineRegistration:
	return EngineRegistration(
		_FAILURE_CONTRACT,
		f"{__name__}:_FailureEngine",
		_FailureEngine,
	)


def test_synthetic_engine_failures_are_not_relevance_witnesses() -> None:
	registration = _failure_registration()
	analysis = build_engine_analysis(
		registration,
		"failure_relevance",
		_empty_case(registration, "failure_relevance"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	report = analysis.run_relevance()
	assert report.complete is True
	assert report.statuses() == {
		"synthetic_failure.exponent": "irrelevant_proven",
		"synthetic_failure.explode": "irrelevant_proven",
	}
	assert report.evaluations == 8
	assert report.failures == {"overflow": 2, "error": 4}
	assert report.per_leaf["synthetic_failure.exponent"].failure_count == 3
	assert report.per_leaf["synthetic_failure.explode"].failure_count == 3
	assert report.failure_scope is not None
	assert "successful verdicts only" in report.failure_scope
	for record in report.per_leaf.values():
		assert record.witness is None
		assert record.verdicts is None


def test_relevance_refuses_an_unsupported_analysis() -> None:
	registration = _registration("rawlsian")
	analysis = build_engine_analysis(
		registration,
		"rawlsian_absent",
		_empty_case(registration, "rawlsian_absent"),
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.domain is None
	with pytest.raises(EngineAnalysisNotSupported):
		analysis.run_relevance()


def test_importing_morals_does_not_load_relevance() -> None:
	import subprocess
	import sys

	code = (
		"import sys, morals; "
		"assert 'morals.computation' not in sys.modules; "
		"assert 'morals.computation.relevance' not in sys.modules"
	)
	result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
	assert result.returncode == 0, result.stderr
