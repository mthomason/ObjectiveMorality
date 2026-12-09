# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Three-valued streaming relevance and real-engine differential checks."""

from __future__ import annotations

import itertools
from collections.abc import Mapping
from types import MappingProxyType
from typing import Dict, Tuple, cast

import pytest

from morals import (
	NIETZSCHEAN_CONTRACT,
	AssessedCase,
	Assessment,
	EngineRegistration,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	ValueSet,
	default_engine_registrations,
)
from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
	research_preset,
)
from morals.adapters.engine_adapter import (
	EngineAnalysis,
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


def test_kantian_constrained_two_value_leaf_is_unresolved() -> None:
	registration = _registration("kantian")
	case = AssessedCase.from_entries(
		"kantian_s6",
		{
			"universalized_result.self_collapse": Assessment.constrained(ValueSet((False, True))),
			"universalized_result.contradiction_in_will": Assessment.constrained(
				ValueSet((False,))
			),
		},
	)
	analysis = build_engine_analysis(registration, "kantian_s6", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	report = analysis.run_relevance()
	assert report.unresolved_leaves == ("universalized_result.self_collapse",)
	assert report.fixed_leaves == ("universalized_result.contradiction_in_will",)
	assert report.statuses() == {"universalized_result.self_collapse": "relevant"}


def test_real_engine_relevance_uses_the_construction_ledger() -> None:
	registration = _registration("kantian")
	analysis = build_engine_analysis(
		registration, "kantian", AssessedCase.from_entries("kantian", {})
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	construction_validations = analysis.budget_usage.validations
	assert analysis.budget_usage.completions == 0
	report = analysis.run_relevance()
	assert report.evaluations == 4
	assert report.budget_usage.evaluations == 4
	assert report.budget_usage.completions == 4
	assert report.budget_usage.validations > construction_validations
	assert analysis.current_budget_usage == report.budget_usage


def test_kantian_contextual_relevance() -> None:
	registration = _registration("kantian")
	empty = build_engine_analysis(registration, "kantian", AssessedCase.from_entries("kantian", {}))
	assert empty.status is EngineAnalysisStatus.SUPPORTED
	report = empty.run_relevance()
	assert report.complete is True
	assert report.statuses() == {
		"universalized_result.self_collapse": "relevant",
		"universalized_result.contradiction_in_will": "relevant",
	}
	assert report.evaluations == 4

	self_true = build_engine_analysis(
		registration,
		"kantian",
		AssessedCase.from_entries(
			"kantian",
			{"universalized_result.self_collapse": Assessment.exact(True)},
		),
	)
	assert self_true.status is EngineAnalysisStatus.SUPPORTED
	true_report = self_true.run_relevance()
	assert true_report.unresolved_leaves == ("universalized_result.contradiction_in_will",)
	assert true_report.fixed_leaves == ("universalized_result.self_collapse",)
	assert true_report.statuses() == {
		"universalized_result.contradiction_in_will": "irrelevant_proven"
	}

	self_false = build_engine_analysis(
		registration,
		"kantian",
		AssessedCase.from_entries(
			"kantian",
			{"universalized_result.self_collapse": Assessment.exact(False)},
		),
	)
	assert self_false.status is EngineAnalysisStatus.SUPPORTED
	false_report = self_false.run_relevance()
	assert false_report.statuses() == {"universalized_result.contradiction_in_will": "relevant"}


def test_nietzschean_stable_is_irrelevant_without_a_contract_edit() -> None:
	registration = _registration("nietzschean")
	analysis = build_engine_analysis(
		registration,
		"nietzschean",
		AssessedCase.from_entries("nietzschean", {}),
		declaration=research_preset("nietzschean"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert "cooperative_outcome.stable" in analysis.domain.values
	assert "cooperative_outcome.stable" in {
		binding.definition.key for binding in NIETZSCHEAN_CONTRACT.bindings
	}
	report = analysis.run_relevance()
	assert report.complete is True
	assert report.per_leaf["cooperative_outcome.stable"].status is RelevanceStatus.IRRELEVANT_PROVEN
	assert report.statuses() == {
		"consequences.power_expression": "relevant",
		"consequences.net_flourishing": "relevant",
		"cooperative_outcome.societal_trust_change": "relevant",
		"cooperative_outcome.stable": "irrelevant_proven",
		"trust_impact.breach": "relevant",
		"agent.virtues": "relevant",
		"agent.vices": "relevant",
	}
	assert report.failures == {}


def test_care_ordering_counterexample_is_relevant() -> None:
	registration = _registration("ethics_of_care")
	small = RelationshipType.CITIZEN_STATE
	big = RelationshipType.NEIGHBOR_NEIGHBOR
	orders = ((big,) + (small,) * 5, (small,) * 5 + (big,))
	declaration = FiniteDomainDeclaration(
		{"trust_impact.relationships_affected": orders},
		note="care order relevance",
		engine_id="ethics_of_care",
	)
	case = AssessedCase.from_entries(
		"care_order",
		{
			"action_description": Assessment.exact("a routine administrative filing"),
			"trust_impact.impact_type": Assessment.exact((RelationshipImpact.NURTURES,)),
			"consequences.individual_impact": Assessment.exact({}),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	analysis = build_engine_analysis(registration, "care_order", case, declaration=declaration)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	report = analysis.run_relevance()
	assert report.complete is True
	assert report.unresolved_leaves == ("trust_impact.relationships_affected",)
	assert report.fixed_leaves == (
		"action_description",
		"trust_impact.impact_type",
		"consequences.individual_impact",
		"consequences.net_flourishing",
	)
	assert report.statuses() == {"trust_impact.relationships_affected": "irrelevant_proven"}


def test_rossian_and_care_research_workloads() -> None:
	ledger_budget = ResourceBudget(
		max_completions=1_000_000,
		max_evaluations=1_000_000,
		max_validations=1_000_000,
	)
	for engine_id, expected in (
		(
			"rossian",
			{
				"duty_assessment.duties_upheld",
				"duty_assessment.duties_violated",
				"consequences.time_horizon",
				"agent.agent_type",
				"consequences.net_utility",
				"cooperative_outcome.societal_trust_change",
				"trust_impact.relationships_affected",
			},
		),
		(
			"ethics_of_care",
			{
				"action_description",
				"trust_impact.impact_type",
				"trust_impact.relationships_affected",
				"consequences.individual_impact",
				"consequences.net_flourishing",
			},
		),
	):
		registration = _registration(engine_id)
		ledger = BudgetLedger(ledger_budget)
		analysis = build_engine_analysis(
			registration,
			engine_id,
			AssessedCase.from_entries(engine_id, {}),
			declaration=research_preset(engine_id),
			ledger=ledger,
		)
		assert analysis.status is EngineAnalysisStatus.SUPPORTED
		report = analysis.run_relevance()
		assert report.complete is True
		assert set(report.statuses()) == expected
		if engine_id == "ethics_of_care":
			# The corrected relational rule ignores the action prose and the
			# old flourishing substitute; the particular impacts and the
			# relationship set carry the judgment.
			assert report.statuses() == {
				"action_description": "irrelevant_proven",
				"trust_impact.impact_type": "relevant",
				"trust_impact.relationships_affected": "relevant",
				"consequences.individual_impact": "relevant",
				"consequences.net_flourishing": "irrelevant_proven",
			}
		else:
			assert set(report.statuses().values()) == {"relevant"}
		assert report.budget_usage.evaluations <= 1_000_000
		assert report.failures == {}


def test_utilitarian_conditional_relevance_matches_research() -> None:
	registration = _registration("utilitarian")

	def _context(net_utility: int) -> EngineAnalysis:
		case = AssessedCase.from_entries(
			"utilitarian",
			{
				"consequences.net_utility": Assessment.exact(net_utility),
				"consequences.time_horizon": Assessment.exact(TimeHorizon.MEDIUM),
			},
		)
		return build_engine_analysis(
			registration,
			"utilitarian",
			case,
			declaration=FiniteDomainDeclaration(
				{"consequences.net_flourishing": (-3, -1, 0, 1, 3)},
				note="conditional relevance fixture",
				engine_id="utilitarian",
			),
		)

	nonzero = _context(100)
	assert nonzero.status is EngineAnalysisStatus.SUPPORTED
	nonzero_report = nonzero.run_relevance()
	assert nonzero_report.statuses() == {"consequences.net_flourishing": "irrelevant_proven"}

	zero = _context(1)
	assert zero.status is EngineAnalysisStatus.SUPPORTED
	zero_report = zero.run_relevance()
	assert zero_report.statuses() == {"consequences.net_flourishing": "relevant"}


def test_real_engine_failure_is_not_a_relevance_witness() -> None:
	registration = _registration("utilitarian")
	case = AssessedCase.from_entries(
		"utilitarian",
		{
			"consequences.time_horizon": Assessment.exact(TimeHorizon.LONG),
			"consequences.net_flourishing": Assessment.exact(1),
		},
	)
	analysis = build_engine_analysis(
		registration,
		"utilitarian",
		case,
		declaration=FiniteDomainDeclaration(
			{"consequences.net_utility": (0, 10**400)},
			note="overflow relevance",
			engine_id="utilitarian",
		),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	report = analysis.run_relevance()
	assert report.statuses() == {"consequences.net_utility": "irrelevant_proven"}
	assert report.failures == {"overflow": 1}
	assert report.per_leaf["consequences.net_utility"].failure_count == 1
	assert report.failure_scope is not None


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
