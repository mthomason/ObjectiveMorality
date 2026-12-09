# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generic adaptive acquisition: minimax, priors, costs, and truth-table oracles."""

from __future__ import annotations

import itertools
import math
from collections.abc import Iterator, Mapping
from dataclasses import replace
from fractions import Fraction
from typing import Optional, Tuple, cast

import pytest

from morals.computation import (
	MAX_CORRELATED_SUPPORT,
	MAX_CUSTOM_PRIOR_SUPPORT,
	AcquisitionOutcome,
	AcquisitionStatus,
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	Classifier,
	Constraint,
	CorrelatedPrior,
	DeclaredDomain,
	FactorizedPrior,
	InvalidAcquisitionInput,
	PerLeafCostModel,
	ResourceBudget,
	UniformPrior,
	UnitCostModel,
	Verdict,
	assignment_key,
	expected_cost_acquisition,
	function_classifier,
	information_gain,
	minimax_acquisition,
	value_key,
)


def _domain(**values: Tuple[object, ...]) -> DeclaredDomain:
	return DeclaredDomain(dict(values))


def _circuit(values: Mapping[str, object]) -> str:
	return "1" if (values["a"] or (values["b"] and values["c"])) else "0"


def _majority(values: Mapping[str, object]) -> str:
	return "1" if sum(1 for value in values.values() if value) >= 2 else "0"


def _booleans(leaves: Tuple[str, ...]) -> DeclaredDomain:
	return DeclaredDomain({leaf: (False, True) for leaf in leaves})


def test_constant_classifier_is_determined_with_zero_depth() -> None:
	from morals.computation import constant_classifier

	classifier = constant_classifier(("a", "b"), "V")
	domain = _booleans(("a", "b"))
	minimax = minimax_acquisition(classifier, domain)
	assert minimax.status is AcquisitionStatus.DETERMINED
	assert minimax.depth == 0
	assert minimax.conditional_depth == 0
	assert minimax.first_questions == ()
	assert minimax.outcome is not None
	assert minimax.outcome.verdict_counts == {"V": 4}
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert expected.status is AcquisitionStatus.DETERMINED
	assert expected.conditional_expected_cost == 0.0
	assert expected.unconditional_expected_cost == 0.0
	assert expected.probability_one_under_model is True
	assert expected.unconditional_over_admissible is True
	assert expected.failure_probability == 0.0


def test_circuit_minimax_and_expected_cost_match_research() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	minimax = minimax_acquisition(classifier, domain)
	assert minimax.status is AcquisitionStatus.DETERMINED
	assert minimax.depth == 3
	assert minimax.conditional_depth == 3
	assert minimax.first_question == "a"
	assert set(minimax.first_questions) == {"a", "b", "c"}
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert expected.status is AcquisitionStatus.DETERMINED
	assert expected.conditional_expected_cost == pytest.approx(1.75)
	assert expected.unconditional_expected_cost == pytest.approx(1.75)
	assert expected.first_questions == ("a",)
	assert expected.first_question_information_gain is not None
	assert expected.first_question_information_gain > 0.0
	assert expected.failure_probability == 0.0
	assert expected.prior_domain_mass == pytest.approx(8.0)
	assert expected.prior_domain_support_size == 8
	assert expected.unconditional_over_admissible is False


def test_majority_minimax_and_expected_cost_match_research() -> None:
	classifier = function_classifier("majority3", ("a", "b", "c"), _majority)
	domain = _booleans(("a", "b", "c"))
	minimax = minimax_acquisition(classifier, domain)
	assert minimax.status is AcquisitionStatus.DETERMINED
	assert minimax.depth == 3
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert expected.conditional_expected_cost == pytest.approx(2.5)
	assert expected.unconditional_expected_cost == pytest.approx(2.5)


def test_threshold_classifier_is_determined_and_priced() -> None:
	def threshold(values: Mapping[str, object]) -> str:
		x = values["x"]
		y = values["y"]
		z = values["z"]
		assert isinstance(x, int) and isinstance(y, int) and isinstance(z, int)
		return "at_least_5" if x + y + z >= 5 else "below_5"

	classifier = function_classifier("weighted_threshold_5", ("x", "y", "z"), threshold)
	values = tuple(range(-1, 4))
	domain = DeclaredDomain({"x": values, "y": values, "z": values})
	minimax = minimax_acquisition(classifier, domain)
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert minimax.status is AcquisitionStatus.DETERMINED
	assert minimax.depth is not None
	assert expected.status is AcquisitionStatus.DETERMINED
	assert expected.conditional_expected_cost is not None


def test_partial_classifier_separates_unconditional_and_conditional() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"]:
			raise OverflowError("a failed")
		if values["b"]:
			return "V"
		return "W"

	classifier = function_classifier("partial", ("a", "b"), partial)
	domain = _booleans(("a", "b"))
	minimax = minimax_acquisition(classifier, domain)
	assert minimax.status is AcquisitionStatus.DETERMINED_CONDITIONAL
	assert minimax.depth is None
	assert minimax.conditional_depth == 1
	assert minimax.outcome is not None
	assert minimax.outcome.verdict_counts == {"V": 1, "W": 1}
	assert minimax.outcome.failure_counts == {"overflow": 2}
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert expected.status is AcquisitionStatus.DETERMINED_CONDITIONAL
	assert expected.conditional_expected_cost == pytest.approx(1.0)
	assert expected.unconditional_expected_cost is None
	assert expected.failure_probability == pytest.approx(0.5)
	assert expected.unconditional_over_admissible is False


def test_zero_success_branch_invalidates_unconditional_viability() -> None:
	def sparse(values: Mapping[str, object]) -> str:
		if not values["a"]:
			raise OverflowError("failure")
		return "V" if values["b"] else "W"

	classifier = function_classifier("sparse", ("a", "b"), sparse)
	domain = _booleans(("a", "b"))
	result = minimax_acquisition(classifier, domain)
	# Querying a has one all-failure child and one successful mixed child. The
	# all-failure child invalidates unconditional depth even though that child's
	# successful sibling has a finite depth.
	assert result.status is AcquisitionStatus.DETERMINED_CONDITIONAL
	assert result.depth is None
	assert result.conditional_depth == 1
	assert result.outcome is not None
	assert result.outcome.verdict_counts == {"V": 1, "W": 1}
	assert result.outcome.failure_counts == {"overflow": 2}


def test_disconnected_success_domain_is_not_treated_as_unconditional() -> None:
	def disconnected(values: Mapping[str, object]) -> str:
		if not values["a"] and not values["b"]:
			return "GOOD"
		if values["a"] and values["b"]:
			return "BAD"
		raise OverflowError("gap")

	classifier = function_classifier("disconnected", ("a", "b"), disconnected)
	domain = _booleans(("a", "b"))
	result = minimax_acquisition(classifier, domain)
	assert result.status is AcquisitionStatus.DETERMINED_CONDITIONAL
	assert result.depth is None
	assert result.conditional_depth == 1
	assert result.outcome is not None
	assert result.outcome.verdict_counts == {"GOOD": 1, "BAD": 1}
	assert result.outcome.failure_counts == {"overflow": 2}


def test_all_failure_is_not_a_zero_depth_verdict() -> None:
	def fails(values: Mapping[str, object]) -> str:
		raise OverflowError("always")

	classifier = function_classifier("failing", ("a",), fails)
	domain = _domain(a=(0, 1))
	result = minimax_acquisition(classifier, domain)
	assert result.status is AcquisitionStatus.ALL_FAILURE
	assert result.depth is None
	assert result.conditional_depth is None
	assert result.outcome is not None
	assert result.outcome.successful == 0
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert expected.status is AcquisitionStatus.ALL_FAILURE
	assert expected.failure_probability == 1.0
	assert expected.conditional_expected_cost is None


def test_inconsistent_constraint_is_rejected() -> None:
	from morals.computation import InconsistentConstraint

	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	with pytest.raises(InconsistentConstraint):
		minimax_acquisition(classifier, domain, Constraint({"a": ()}))


def test_constrained_unresolved_leaf_is_queried_over_its_values() -> None:
	classifier = function_classifier(
		"same", ("a", "b"), lambda values: "same" if values["a"] == values["b"] else "diff"
	)
	domain = _booleans(("a", "b"))
	constraint = Constraint({"a": (True, False), "b": (True,)})
	result = minimax_acquisition(classifier, domain, constraint)
	assert result.status is AcquisitionStatus.DETERMINED
	assert result.depth == 1
	assert result.state_bound == 3
	assert result.states <= result.state_bound
	assert result.outcome is not None
	assert result.outcome.total_completions == 2


def test_truth_table_25_optimal_and_greedy_costs() -> None:
	bits = (True, False, False, True, True, False, False, False)
	leaves = ("v0", "v1", "v2")

	def table(values: Mapping[str, object]) -> str:
		index = 0
		for position, leaf in enumerate(leaves):
			if values[leaf]:
				index |= 1 << position
		return "1" if bits[index] else "0"

	classifier = function_classifier("truth_25", leaves, table)
	domain = _booleans(leaves)
	optimal = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	greedy = expected_cost_acquisition(
		classifier, domain, UniformPrior(), UnitCostModel(), greedy=True
	)
	assert optimal.conditional_expected_cost == pytest.approx(2.25)
	assert greedy.conditional_expected_cost == pytest.approx(2.75)
	assert optimal.greedy is False
	assert greedy.greedy is True
	assert "heuristic" in greedy.note


def test_explicit_prior_and_cost_models_are_required() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	with pytest.raises(TypeError):
		expected_cost_acquisition(classifier, domain)  # type: ignore[call-arg]
	with pytest.raises(TypeError):
		expected_cost_acquisition(classifier, domain, UniformPrior())  # type: ignore[call-arg]


def test_prior_validation_rejects_invalid_support_and_mass() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	with pytest.raises(InvalidAcquisitionInput):
		FactorizedPrior.from_values({"a": {False: -1.0, True: 1.0}})
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			FactorizedPrior.from_values({"a": {False: 0.0, True: 0.0}}),
			UnitCostModel(),
		)
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			FactorizedPrior.from_values({"unknown": {False: 1.0}}),
			UnitCostModel(),
		)
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			FactorizedPrior.from_values({"a": {2: 1.0}}),
			UnitCostModel(),
		)
	with pytest.raises(InvalidAcquisitionInput):
		FactorizedPrior.from_values({"a": {False: math.inf}})
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			FactorizedPrior.from_values({"a": {False: 1.0, True: 1.0}}),
			UnitCostModel(),
		)


def test_cost_validation_rejects_negative_missing_and_nonfinite() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	with pytest.raises(InvalidAcquisitionInput):
		PerLeafCostModel({"a": -1.0})
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			UniformPrior(),
			PerLeafCostModel({"a": 1.0}),
		)
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			UniformPrior(),
			PerLeafCostModel({"a": 1.0, "b": 1.0, "c": math.inf}),
		)
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(
			classifier,
			domain,
			UniformPrior(),
			PerLeafCostModel({"a": 1.0, "b": 1.0, "c": 1.0, "unknown": 1.0}),
		)


def test_zero_mass_failure_is_not_an_unconditional_claim() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"]:
			raise OverflowError("failure")
		return "V"

	classifier = function_classifier("zero_mass", ("a",), partial)
	domain = _domain(a=(False, True))
	prior = FactorizedPrior.from_values({"a": {False: 0.0, True: 1.0}})
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.status is AcquisitionStatus.DETERMINED_CONDITIONAL
	assert result.failure_probability == 0.0
	assert result.probability_one_under_model is True
	assert result.unconditional_over_admissible is False
	assert result.unconditional_expected_cost is None
	assert result.conditional_expected_cost == 0.0


def test_terminal_conditional_policy_recommends_no_question() -> None:
	single = function_classifier(
		"one_success",
		("a",),
		lambda values: "GOOD" if values["a"] else (_ for _ in ()).throw(OverflowError("fail")),
	)
	domain = _domain(a=(False, True))
	for greedy in (False, True):
		result = expected_cost_acquisition(
			single, domain, UniformPrior(), UnitCostModel(), greedy=greedy
		)
		assert result.conditional_expected_cost_exact == 0
		assert result.conditional_first_question is None
		assert result.conditional_first_questions == ()
		assert result.unconditional_expected_cost_exact is None
		assert result.first_question is None
		assert result.first_questions == ()


def test_zero_probability_contrary_verdict_is_still_admissible() -> None:
	def contrary(values: Mapping[str, object]) -> str:
		return "A" if values["a"] else "B"

	classifier = function_classifier("contrary", ("a",), contrary)
	domain = _domain(a=(False, True))
	prior = FactorizedPrior.from_values({"a": {False: 0.0, True: 1.0}})
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.unconditional_over_admissible is False
	assert result.probability_one_under_model is True
	assert result.outcome is not None
	assert result.outcome.verdict_counts == {"A": 1, "B": 1}
	assert result.unconditional_expected_cost == 1.0
	assert result.conditional_expected_cost == 0.0
	assert result.unconditional_first_question == "a"
	assert result.unconditional_first_questions == ("a",)
	assert result.conditional_first_question is None
	assert result.conditional_first_questions == ()
	assert result.first_question == "a"
	assert result.first_questions == ("a",)


def test_zero_prior_mass_on_constraint_has_no_fictitious_expectation() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	prior = FactorizedPrior.from_values(
		{"a": {False: 0.0, True: 1.0}, "b": {False: 1.0, True: 1.0}, "c": {False: 1.0, True: 1.0}}
	)
	result = expected_cost_acquisition(
		classifier, domain, prior, UnitCostModel(), Constraint({"a": (False,)})
	)
	assert result.status is AcquisitionStatus.NO_MODEL_MASS
	assert result.conditional_expected_cost is None
	assert result.unconditional_expected_cost is None
	assert result.prior_total_mass == 0.0
	assert result.failure_probability is None
	assert result.success_probability is None
	assert result.probability_one_under_model is None


def test_nonuniform_prior_and_zero_cost_leaf() -> None:
	def biased(values: Mapping[str, object]) -> str:
		return "A" if values["a"] else "B"

	classifier = function_classifier("biased", ("a",), biased)
	domain = _domain(a=(False, True))
	prior = FactorizedPrior.from_values({"a": {False: 3.0, True: 1.0}})
	result = expected_cost_acquisition(classifier, domain, prior, PerLeafCostModel({"a": 0.0}))
	assert result.status is AcquisitionStatus.DETERMINED
	assert result.conditional_expected_cost == 0.0
	assert result.unconditional_expected_cost == 0.0


def test_cost_sensitive_and_nonuniform_models_change_the_policy() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	expensive_a = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": 5.0, "b": 1.0, "c": 1.0}),
	)
	assert expensive_a.conditional_expected_cost == pytest.approx(5.25)
	assert set(expensive_a.first_questions) == {"b", "c"}

	zero_cost_a = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": 0.0, "b": 1.0, "c": 1.0}),
	)
	assert zero_cost_a.conditional_expected_cost == pytest.approx(0.75)
	assert zero_cost_a.first_questions == ("a",)

	biased = FactorizedPrior.from_values(
		{"a": {False: 1.0, True: 3.0}, "b": {False: 1.0, True: 1.0}, "c": {False: 1.0, True: 1.0}}
	)
	nonuniform = expected_cost_acquisition(classifier, domain, biased, UnitCostModel())
	assert nonuniform.conditional_expected_cost == pytest.approx(1.375)
	assert nonuniform.prior_total_mass == pytest.approx(16.0)


def test_information_gain_reports_entropy_reduction() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	gain = information_gain(classifier, domain, UniformPrior(), Constraint({}), "a")
	assert gain is not None
	assert gain > 0.0
	assert math.isfinite(gain)


def test_prior_preserves_boolean_integer_identity() -> None:
	from morals.computation import constant_classifier

	classifier = constant_classifier(("a",), "V")
	domain = _domain(a=(True, 1))
	prior = FactorizedPrior.from_pairs({"a": [(True, 1.0), (1, 2.0)]})
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.prior_total_mass == 3.0
	assert result.prior_support_size == 2
	assert len(prior.per_leaf["a"]) == 2


def test_correlated_prior_requires_full_support_and_is_capped() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	leaves = ("a", "b", "c")
	entries = [
		(dict(zip(leaves, values)), 1.0)
		for values in itertools.product(*(domain.values[leaf] for leaf in leaves))
	]
	prior = CorrelatedPrior.from_assignments(entries, leaves)
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.conditional_expected_cost == pytest.approx(1.75)
	sparse = CorrelatedPrior.from_assignments(entries[:-1], leaves)
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(classifier, domain, sparse, UnitCostModel())
	large_leaves = tuple(f"x{index}" for index in range(13))
	large_table = {
		assignment_key(
			dict(zip(large_leaves, values)),
			large_leaves,
		): 1.0
		for values in itertools.product((False, True), repeat=13)
	}
	with pytest.raises(InvalidAcquisitionInput):
		CorrelatedPrior(large_table, large_leaves)
	assert MAX_CORRELATED_SUPPORT == 4096


def test_completion_state_and_evaluation_budgets_are_exact() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	exact = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert exact.budget_usage.completions == 8
	assert exact.budget_usage.evaluations == 8
	assert exact.states == exact.state_bound == 27
	at_boundary = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		UnitCostModel(),
		budget=ResourceBudget(max_completions=8, max_states=27, max_evaluations=8),
	)
	assert at_boundary.complete is True
	assert at_boundary.states == 27
	with pytest.raises(BudgetExhausted):
		expected_cost_acquisition(
			classifier,
			domain,
			UniformPrior(),
			UnitCostModel(),
			budget=ResourceBudget(max_completions=7),
		)
	with pytest.raises(BudgetExhausted):
		expected_cost_acquisition(
			classifier,
			domain,
			UniformPrior(),
			UnitCostModel(),
			budget=ResourceBudget(max_states=26),
		)
	partial = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		UnitCostModel(),
		budget=ResourceBudget(max_evaluations=2),
	)
	assert partial.status is AcquisitionStatus.UNKNOWN
	assert partial.exhausted is True
	assert partial.exhausted_reason == "evaluations"
	assert partial.states > 0
	assert partial.states_attempted == partial.budget_usage.states
	assert partial.states_attempted >= partial.states
	partial_minimax = minimax_acquisition(
		classifier, domain, budget=ResourceBudget(max_evaluations=2)
	)
	assert partial_minimax.status is AcquisitionStatus.UNKNOWN
	assert partial_minimax.exhausted is True
	assert partial_minimax.exhausted_reason == "evaluations"
	assert partial_minimax.states > 0
	assert partial_minimax.states_attempted == partial_minimax.budget_usage.states
	assert partial_minimax.states_attempted >= partial_minimax.states


def test_prior_cumulative_usage_and_ownership() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	ledger = BudgetLedger(ResourceBudget(max_states=27))
	ledger.charge(BudgetPool.STATES)
	with pytest.raises(BudgetExhausted):
		expected_cost_acquisition(
			classifier,
			domain,
			UniformPrior(),
			UnitCostModel(),
			ledger=ledger,
		)

	weights: dict[str, dict[object, float]] = {
		"a": {False: 1.0, True: 1.0},
		"b": {False: 1.0, True: 1.0},
		"c": {False: 1.0, True: 1.0},
	}
	prior = FactorizedPrior.from_values(weights)
	weights["a"][False] = 99.0
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.conditional_expected_cost == pytest.approx(1.75)
	assert prior.per_leaf["a"][value_key(False)] == 1.0


def test_outcome_record_freezes_mappings_and_rejects_bad_counts() -> None:
	source = {"V": 1}
	outcome = AcquisitionOutcome(1, source, {})
	source["V"] = 99
	assert outcome.verdict_counts == {"V": 1}
	with pytest.raises(ValueError):
		AcquisitionOutcome(2, {"V": 1}, {})


def _oracle_rows(
	classifier: Classifier, domain: DeclaredDomain, constraint: Constraint
) -> list[tuple[dict[str, object], Verdict]]:
	leaves = classifier.leaves
	per_leaf = [constraint.allowed.get(leaf, domain.values[leaf]) for leaf in leaves]
	rows: list[tuple[dict[str, object], Verdict]] = []
	for values in itertools.product(*per_leaf):
		assignment = dict(zip(leaves, values))
		rows.append((assignment, classifier.evaluate(assignment)))
	return rows


def _oracle_minimax(
	classifier: Classifier, domain: DeclaredDomain, constraint: Constraint
) -> tuple[Optional[int], Optional[int]]:
	rows = _oracle_rows(classifier, domain, constraint)
	memo: dict[str, tuple[Optional[int], Optional[int]]] = {}

	def solve(cube: Constraint) -> tuple[Optional[int], Optional[int]]:
		key = repr(sorted(cube.allowed.items()))
		if key in memo:
			return memo[key]
		matched = [
			result
			for assignment, result in rows
			if all(assignment[leaf] in values for leaf, values in cube.allowed.items())
		]
		successes = [result.value for result in matched if result.ok]
		failures = [result for result in matched if not result.ok]
		result: tuple[Optional[int], Optional[int]]
		if not successes:
			result = (None, None)
		elif len(set(successes)) == 1:
			result = (None if failures else 0, 0)
		else:
			unconditional: Optional[int] = None
			conditional: Optional[int] = None
			for leaf in classifier.leaves:
				values = cube.allowed.get(leaf, domain.values[leaf])
				if len(values) <= 1:
					continue
				children = []
				for value in values:
					child = Constraint({**cube.allowed, leaf: (value,)})
					children.append((child, solve(child)))
				success_child_values = [
					child_conditional
					for _, (_, child_conditional) in children
					if child_conditional is not None
				]
				if success_child_values and all(
					value is not None for value in success_child_values
				):
					candidate = 1 + max(
						value for value in success_child_values if value is not None
					)
					conditional = candidate if conditional is None else min(conditional, candidate)
				if not failures and all(
					child_unconditional is not None for _, (child_unconditional, _) in children
				):
					candidate = 1 + max(
						child_unconditional
						for _, (child_unconditional, _) in children
						if child_unconditional is not None
					)
					unconditional = (
						candidate if unconditional is None else min(unconditional, candidate)
					)
			result = (unconditional, conditional)
		memo[key] = result
		return result

	return solve(constraint)


def _oracle_expected_uniform(
	classifier: Classifier, domain: DeclaredDomain, constraint: Constraint
) -> tuple[Optional[float], Optional[float]]:
	rows = _oracle_rows(classifier, domain, constraint)
	memo: dict[str, tuple[Optional[float], Optional[float]]] = {}

	def solve(cube: Constraint) -> tuple[Optional[float], Optional[float]]:
		key = repr(sorted(cube.allowed.items()))
		if key in memo:
			return memo[key]
		matched = [
			result
			for assignment, result in rows
			if all(assignment[leaf] in values for leaf, values in cube.allowed.items())
		]
		successes = [result for result in matched if result.ok]
		failures = [result for result in matched if not result.ok]
		result: tuple[Optional[float], Optional[float]]
		if not successes:
			result = (None, None)
		elif len({result.value for result in successes}) == 1:
			result = (None if failures else 0.0, 0.0)
		else:
			conditional: Optional[float] = None
			unconditional: Optional[float] = None
			for leaf in classifier.leaves:
				values = cube.allowed.get(leaf, domain.values[leaf])
				if len(values) <= 1:
					continue
				children = []
				for value in values:
					child = Constraint({**cube.allowed, leaf: (value,)})
					child_rows = [
						child_result
						for child_assignment, child_result in rows
						if all(
							child_assignment[child_leaf] in child_values
							for child_leaf, child_values in child.allowed.items()
						)
					]
					child_success = [child_result for child_result in child_rows if child_result.ok]
					children.append((child, len(child_success), solve(child)))
				success_total = len(successes)
				if success_total > 0:
					candidate = 1.0
					valid = True
					for _, child_success_count, (_, child_conditional) in children:
						if child_success_count == 0:
							continue
						if child_conditional is None:
							valid = False
							break
						candidate += (child_success_count / success_total) * child_conditional
					if valid:
						conditional = (
							candidate if conditional is None else min(conditional, candidate)
						)
				if not failures:
					candidate = 1.0
					valid = True
					for _, child_success_count, (child_unconditional, _) in children:
						if child_success_count == 0:
							valid = False
							break
						if child_unconditional is None:
							valid = False
							break
						candidate += (child_success_count / len(matched)) * child_unconditional
					if valid:
						unconditional = (
							candidate if unconditional is None else min(unconditional, candidate)
						)
			result = (unconditional, conditional)
		memo[key] = result
		return result

	return solve(constraint)


def test_independent_direct_table_oracle_matches_minimax_and_expected() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"]:
			raise OverflowError("failure")
		return "V" if values["b"] else "W"

	classifier = function_classifier("partial", ("a", "b"), partial)
	domain = _booleans(("a", "b"))
	empty = Constraint({})
	oracle_depth, oracle_conditional = _oracle_minimax(classifier, domain, empty)
	result = minimax_acquisition(classifier, domain)
	assert result.depth == oracle_depth is None
	assert result.conditional_depth == oracle_conditional == 1

	oracle_unconditional, oracle_expected_conditional = _oracle_expected_uniform(
		classifier, domain, empty
	)
	priced = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert priced.unconditional_expected_cost is None
	assert oracle_unconditional is None
	assert priced.conditional_expected_cost == pytest.approx(oracle_expected_conditional or 0.0)

	circuit = function_classifier("circuit", ("a", "b", "c"), _circuit)
	circuit_domain = _booleans(("a", "b", "c"))
	depth, conditional = _oracle_minimax(circuit, circuit_domain, empty)
	production = minimax_acquisition(circuit, circuit_domain)
	assert (production.depth, production.conditional_depth) == (depth, conditional)
	unconditional, expected_conditional = _oracle_expected_uniform(circuit, circuit_domain, empty)
	priced_circuit = expected_cost_acquisition(
		circuit, circuit_domain, UniformPrior(), UnitCostModel()
	)
	assert priced_circuit.unconditional_expected_cost == pytest.approx(unconditional or 0.0)
	assert priced_circuit.conditional_expected_cost == pytest.approx(expected_conditional or 0.0)


def _oracle_expected_weighted(
	classifier: Classifier,
	domain: DeclaredDomain,
	constraint: Constraint,
	weight_by_assignment: dict[tuple[tuple[str, object], ...], Fraction],
	costs: dict[str, Fraction],
) -> tuple[Optional[Fraction], Optional[Fraction], tuple[str, ...], tuple[str, ...]]:
	leaves = classifier.leaves
	rows: list[tuple[dict[str, object], Verdict, Fraction]] = []
	for values in itertools.product(
		*(constraint.allowed.get(leaf, domain.values[leaf]) for leaf in leaves)
	):
		assignment = dict(zip(leaves, values))
		key = tuple((leaf, assignment[leaf]) for leaf in leaves)
		rows.append((assignment, classifier.evaluate(assignment), weight_by_assignment[key]))
	memo: dict[
		str, tuple[Optional[Fraction], Optional[Fraction], tuple[str, ...], tuple[str, ...]]
	] = {}

	def solve(
		cube: Constraint,
	) -> tuple[Optional[Fraction], Optional[Fraction], tuple[str, ...], tuple[str, ...]]:
		key = repr(sorted(cube.allowed.items()))
		if key in memo:
			return memo[key]
		matched = [
			(assignment, result, weight)
			for assignment, result, weight in rows
			if all(assignment[leaf] in values for leaf, values in cube.allowed.items())
		]
		all_successes = [(weight, result.value) for _, result, weight in matched if result.ok]
		positive_successes = [
			(weight, result.value) for _, result, weight in matched if result.ok and weight > 0
		]
		success_mass = sum((weight for weight, _ in positive_successes), Fraction(0))
		failures = [result for _, result, _ in matched if not result.ok]
		result_tuple: tuple[
			Optional[Fraction], Optional[Fraction], tuple[str, ...], tuple[str, ...]
		]
		if not all_successes:
			result_tuple = (None, None, (), ())
		else:
			all_verdicts = {value for _, value in all_successes}
			conditional: Optional[Fraction]
			if success_mass <= 0:
				conditional = None
			elif len({value for _, value in positive_successes}) == 1:
				conditional = Fraction(0)
			else:
				conditional = None
			unconditional: Optional[Fraction]
			if failures:
				unconditional = None
			elif len(all_verdicts) == 1:
				unconditional = Fraction(0)
			else:
				unconditional = None
			conditional_questions: list[str] = []
			unconditional_questions: list[str] = []
			if (conditional is None and not failures) or (unconditional is None and not failures):
				pass
			for leaf in leaves:
				values = cube.allowed.get(leaf, domain.values[leaf])
				if len(values) <= 1:
					continue
				children = []
				for value in values:
					child = Constraint({**cube.allowed, leaf: (value,)})
					children.append((child, solve(child)))
				cost = costs[leaf]
				if success_mass > 0:
					candidate = cost
					valid = True
					for child, (_, child_conditional, _, _) in children:
						child_positive = [
							weight
							for assignment, result, weight in rows
							if result.ok
							and weight > 0
							and all(
								assignment[child_leaf] in child_values
								for child_leaf, child_values in child.allowed.items()
							)
						]
						child_mass = sum(child_positive, Fraction(0))
						if child_mass <= 0:
							continue
						if child_conditional is None:
							valid = False
							break
						candidate += (child_mass / success_mass) * child_conditional
					if valid:
						if conditional is None or candidate < conditional:
							conditional = candidate
							conditional_questions = [leaf]
						elif conditional == candidate:
							conditional_questions.append(leaf)
				if not failures:
					candidate = cost
					valid = True
					total_mass = sum((weight for _, _, weight in matched), Fraction(0))
					for child, (child_unconditional, _, _, _) in children:
						if child_unconditional is None:
							valid = False
							break
						if total_mass > 0:
							child_total = sum(
								weight
								for assignment, _, weight in rows
								if all(
									assignment[child_leaf] in child_values
									for child_leaf, child_values in child.allowed.items()
								)
							)
							candidate += (child_total / total_mass) * child_unconditional
					if valid:
						if unconditional is None or candidate < unconditional:
							unconditional = candidate
							unconditional_questions = [leaf]
						elif unconditional == candidate:
							unconditional_questions.append(leaf)
			result_tuple = (
				unconditional,
				conditional,
				tuple(unconditional_questions),
				tuple(conditional_questions),
			)
		memo[key] = result_tuple
		return result_tuple

	return solve(constraint)


def test_independent_weighted_oracle_with_zero_and_extreme_mass() -> None:
	leaves = ("a", "b")
	classifier = function_classifier(
		"xor", leaves, lambda values: "1" if values["a"] != values["b"] else "0"
	)
	domain = _booleans(leaves)
	weights: dict[tuple[tuple[str, object], ...], Fraction] = {}
	for values in itertools.product((False, True), repeat=2):
		assignment = dict(zip(leaves, values))
		key = tuple((leaf, assignment[leaf]) for leaf in leaves)
		if values == (False, False):
			weights[key] = Fraction(0)
		elif values == (True, True):
			weights[key] = Fraction(1, 10**400)
		else:
			weights[key] = Fraction(1)

	class SparsePrior:
		def weight(self, assignment: Mapping[str, object]) -> Fraction:
			key = tuple((leaf, assignment[leaf]) for leaf in leaves)
			return weights[key]

	prior = SparsePrior()
	costs = {"a": Fraction(1), "b": Fraction(2)}
	oracle_unconditional, oracle_conditional, oracle_uq, oracle_cq = _oracle_expected_weighted(
		classifier,
		domain,
		Constraint({}),
		weights,
		costs,
	)
	production = expected_cost_acquisition(
		classifier,
		domain,
		prior,
		PerLeafCostModel({"a": 1.0, "b": 2.0}),
	)
	assert production.unconditional_expected_cost_exact == oracle_unconditional
	assert production.conditional_expected_cost_exact == oracle_conditional
	assert production.first_questions == (
		oracle_uq if oracle_unconditional is not None else oracle_cq
	)
	assert production.prior_domain_support_size == 3
	assert production.failure_probability_exact == 0
	assert production.prior_domain_mass_exact > 0


def test_greedy_keeps_conditional_policy_when_unconditional_is_impossible() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"]:
			return "W"
		if not values["b"]:
			raise OverflowError("failure")
		return "V"

	classifier = function_classifier("partial", ("a", "b"), partial)
	domain = _booleans(("a", "b"))
	oracle_unconditional, oracle_conditional = _oracle_expected_uniform(
		classifier, domain, Constraint({})
	)
	assert oracle_unconditional is None
	assert oracle_conditional == 1
	for greedy in (False, True):
		result = expected_cost_acquisition(
			classifier, domain, UniformPrior(), UnitCostModel(), greedy=greedy
		)
		assert result.status is AcquisitionStatus.DETERMINED_CONDITIONAL
		assert result.conditional_expected_cost_exact == oracle_conditional
		assert result.conditional_expected_cost == 1.0
		assert result.unconditional_expected_cost is None
		assert result.conditional_first_question == "a"
		assert result.conditional_first_questions == ("a",)
		assert result.unconditional_first_question is None
		assert result.unconditional_first_questions == ()
		assert result.first_question == "a"
		assert result.first_questions == ("a",)


def test_greedy_extreme_costs_use_exact_ratios_without_float_division() -> None:
	classifier = function_classifier(
		"and", ("a", "b"), lambda values: "1" if values["a"] and values["b"] else "0"
	)
	domain = _booleans(("a", "b"))
	tiny = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": Fraction(1, 10**400), "b": Fraction(1, 10**400)}),
		greedy=True,
	)
	assert tiny.first_question in ("a", "b")
	assert tiny.conditional_expected_cost_exact is not None
	assert tiny.conditional_expected_cost_exact > 0
	assert tiny.conditional_expected_cost is None

	huge = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": Fraction(10**400), "b": Fraction(10**400)}),
		greedy=True,
	)
	assert huge.first_question in ("a", "b")
	assert huge.conditional_expected_cost_exact is not None
	assert huge.conditional_expected_cost is None

	zero = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": Fraction(0), "b": Fraction(0)}),
		greedy=True,
	)
	assert zero.first_question in ("a", "b")
	assert zero.conditional_expected_cost_exact == 0


def test_exact_rounded_and_mass_consistency_are_validated() -> None:
	classifier = function_classifier(
		"and", ("a", "b"), lambda values: "1" if values["a"] and values["b"] else "0"
	)
	domain = _booleans(("a", "b"))
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	assert expected.conditional_expected_cost is not None
	assert expected.failure_probability_exact == 0
	with pytest.raises(ValueError):
		replace(expected, conditional_expected_cost=0.0)
	with pytest.raises(ValueError):
		replace(expected, prior_total_mass=None)
	with pytest.raises(ValueError):
		replace(
			expected,
			prior_total_mass_exact=cast(Fraction, expected.prior_total_mass_exact) + Fraction(1),
		)
	with pytest.raises(ValueError):
		replace(expected, failure_probability_exact=Fraction(1, 2))
	interrupted = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		UnitCostModel(),
		budget=ResourceBudget(max_evaluations=0),
	)
	with pytest.raises(ValueError):
		replace(interrupted, conditional_expected_cost=0.0)


def test_operation_local_attempts_and_custom_prior_callback_accounting() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	ledger = BudgetLedger(ResourceBudget(max_states=1000))
	ledger.charge(BudgetPool.STATES, 10)
	result = minimax_acquisition(classifier, domain, ledger=ledger)
	assert result.states_attempted <= result.state_bound
	assert result.budget_usage.states >= 10 + result.states_attempted

	class CountingPrior:
		def __init__(self) -> None:
			self.calls = 0

		def weight(self, assignment: Mapping[str, object]) -> float:
			self.calls += 1
			return 1.0

	prior = CountingPrior()
	priced = expected_cost_acquisition(
		classifier,
		domain,
		prior,
		UnitCostModel(),
		Constraint({"a": (False,)}),
	)
	assert prior.calls == 8
	assert priced.prior_callback_queries == 8
	assert priced.model_queries == 4


def test_model_and_classifier_callbacks_receive_read_only_assignments() -> None:
	class MutatingPrior:
		def __init__(self) -> None:
			self.mutations = 0

		def weight(self, assignment: Mapping[str, object]) -> float:
			try:
				assignment["a"] = True  # type: ignore[index]
			except TypeError:
				self.mutations += 1
			return 1.0

	prior = MutatingPrior()
	classifier = function_classifier("constant", ("a",), lambda values: "V")
	domain = _domain(a=(False, True))
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.conditional_expected_cost_exact == 0
	assert prior.mutations == 2

	mutation_attempts = 0

	def mutating_classifier(values: Mapping[str, object]) -> str:
		nonlocal mutation_attempts
		try:
			values["a"] = True  # type: ignore[index]
		except TypeError:
			mutation_attempts += 1
		return "V"

	classifier2 = function_classifier("mutating", ("a",), mutating_classifier)
	minimax_acquisition(classifier2, domain)
	assert mutation_attempts == 2


def test_state_count_is_deterministic_and_mappings_are_read_only() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	first = minimax_acquisition(classifier, domain)
	second = minimax_acquisition(classifier, domain)
	assert first.states == second.states
	assert first.first_questions == second.first_questions
	assert first.outcome is not None
	assert first.outcome.verdict_counts is not None
	with pytest.raises(TypeError):
		first.outcome.verdict_counts["x"] = 1  # type: ignore[index]


def test_cost_scale_invariance_near_ties_and_extreme_finite_costs() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	base = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	scaled = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": 1e-13, "b": 1e-13, "c": 1e-13}),
	)
	assert scaled.first_questions == base.first_questions
	assert base.conditional_expected_cost_exact is not None
	assert scaled.conditional_expected_cost_exact is not None
	assert scaled.conditional_expected_cost_exact == base.conditional_expected_cost_exact * (
		Fraction.from_float(1e-13)
	)
	reordered = function_classifier("circuit_reordered", ("c", "a", "b"), _circuit)
	reordered_result = expected_cost_acquisition(
		reordered,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": 1e-13, "b": 1e-13, "c": 1e-13}),
	)
	assert reordered_result.first_questions == ("a",)
	assert reordered_result.conditional_expected_cost_exact == (
		scaled.conditional_expected_cost_exact
	)

	def conjunction(values: Mapping[str, object]) -> str:
		return "1" if values["a"] and values["b"] else "0"

	pair = function_classifier("and", ("a", "b"), conjunction)
	pair_domain = _booleans(("a", "b"))
	equal = expected_cost_acquisition(pair, pair_domain, UniformPrior(), UnitCostModel())
	assert equal.first_questions == ("a", "b")
	near_tie = expected_cost_acquisition(
		pair,
		pair_domain,
		UniformPrior(),
		PerLeafCostModel({"a": 1.0, "b": 1.0 + 1e-13}),
	)
	assert near_tie.first_questions == ("a",)

	extreme = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		PerLeafCostModel({"a": 1.2e308, "b": 1.2e308, "c": 1.2e308}),
	)
	assert extreme.conditional_expected_cost_exact is not None
	assert extreme.conditional_expected_cost_exact > 0
	assert extreme.conditional_expected_cost is None


def test_positive_support_survives_floating_underflow() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"] and not values["b"]:
			raise OverflowError("underflowed branch")
		return "V" if values["a"] else "W"

	classifier = function_classifier("underflow", ("a", "b"), partial)
	domain = _booleans(("a", "b"))
	prior = FactorizedPrior.from_values(
		{"a": {False: 1e-200, True: 1.0}, "b": {False: 1e-200, True: 1.0}}
	)
	result = expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert result.prior_domain_support_size == 4
	assert result.prior_domain_mass_exact > 0
	assert result.failure_probability_exact is not None
	assert result.failure_probability_exact > 0
	assert result.failure_probability is None
	assert result.probability_one_under_model is False
	assert result.unconditional_over_admissible is False


def test_prior_rescaling_preserves_policy_and_support() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	base = FactorizedPrior.from_values(
		{
			"a": {False: 1.0, True: 2.0},
			"b": {False: 1.0, True: 1.0},
			"c": {False: 1.0, True: 1.0},
		}
	)
	scaled = FactorizedPrior.from_values(
		{
			"a": {False: 1e-100, True: 2e-100},
			"b": {False: 1e-100, True: 1e-100},
			"c": {False: 1e-100, True: 1e-100},
		}
	)
	base_result = expected_cost_acquisition(classifier, domain, base, UnitCostModel())
	scaled_result = expected_cost_acquisition(classifier, domain, scaled, UnitCostModel())
	assert scaled_result.first_questions == base_result.first_questions
	assert scaled_result.conditional_expected_cost_exact == (
		base_result.conditional_expected_cost_exact
	)
	assert scaled_result.unconditional_expected_cost_exact == (
		base_result.unconditional_expected_cost_exact
	)
	assert scaled_result.prior_domain_support_size == base_result.prior_domain_support_size


def test_custom_prior_and_cost_models_are_snapshotted() -> None:
	class ChangingPrior:
		def __init__(self) -> None:
			self.calls = 0

		def weight(self, assignment: Mapping[str, object]) -> float:
			self.calls += 1
			return 1.0 if self.calls <= 8 else 100.0

	class ChangingCost:
		def __init__(self) -> None:
			self.calls = 0

		def cost(self, leaf: str) -> float:
			self.calls += 1
			return 1.0 if self.calls <= 3 else 100.0

	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	prior = ChangingPrior()
	costs = ChangingCost()
	result = expected_cost_acquisition(classifier, domain, prior, costs)
	assert result.conditional_expected_cost == pytest.approx(1.75)
	assert prior.calls == 8
	assert costs.calls == 3
	assert result.model_queries == 8
	assert result.cost_queries == 3


def test_custom_prior_cap_and_correlated_incremental_cap() -> None:
	class CountingPrior:
		def __init__(self) -> None:
			self.calls = 0

		def weight(self, assignment: Mapping[str, object]) -> float:
			self.calls += 1
			return 1.0

	leaves = tuple(f"x{index}" for index in range(13))
	domain = DeclaredDomain({leaf: (False, True) for leaf in leaves})
	classifier = function_classifier("constant", leaves, lambda values: "V")
	prior = CountingPrior()
	with pytest.raises(InvalidAcquisitionInput):
		expected_cost_acquisition(classifier, domain, prior, UnitCostModel())
	assert prior.calls == 0
	assert MAX_CUSTOM_PRIOR_SUPPORT == 4096

	consumed = 0

	def entries() -> Iterator[Tuple[Mapping[str, object], float]]:
		nonlocal consumed
		for values in itertools.product((False, True), repeat=13):
			consumed += 1
			yield dict(zip(leaves, values)), 1.0

	with pytest.raises(InvalidAcquisitionInput):
		CorrelatedPrior.from_assignments(entries(), leaves)
	assert consumed <= MAX_CORRELATED_SUPPORT + 1


def test_information_gain_zero_undefined_and_fixed_leaf() -> None:
	def fails(values: Mapping[str, object]) -> str:
		raise OverflowError("always")

	failing = function_classifier("failing", ("a",), fails)
	domain = _domain(a=(0, 1))
	assert information_gain(failing, domain, UniformPrior(), Constraint({}), "a") is None

	constant = function_classifier("constant", ("a",), lambda values: "V")
	fixed_domain = _domain(a=(True,))
	ledger = BudgetLedger()
	gain = information_gain(
		constant, fixed_domain, UniformPrior(), Constraint({}), "a", ledger=ledger
	)
	assert gain == 0.0
	assert ledger.used(BudgetPool.STATES) == 1
	assert ledger.used(BudgetPool.EVALUATIONS) == 1


def test_interrupted_results_report_attempted_and_undefined_quantities() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	result = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		UnitCostModel(),
		budget=ResourceBudget(max_evaluations=2),
	)
	assert result.status is AcquisitionStatus.UNKNOWN
	assert result.states < result.states_attempted
	assert result.states_attempted == result.budget_usage.states
	assert result.failure_probability is None
	assert result.success_probability is None
	assert result.probability_one_under_model is None
	assert result.unconditional_over_admissible is None
	assert result.prior_total_mass_exact is None
	assert result.prior_domain_mass_exact == 8


def test_result_records_freeze_sequences_and_reject_contradictions() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _booleans(("a", "b", "c"))
	result = minimax_acquisition(classifier, domain)
	replaced = replace(result, first_questions=cast(Tuple[str, ...], list(result.first_questions)))
	assert isinstance(replaced.first_questions, tuple)
	with pytest.raises(ValueError):
		replace(result, status=AcquisitionStatus.ALL_FAILURE, depth=3)
	with pytest.raises(ValueError):
		replace(result, depth=None)
	with pytest.raises(ValueError):
		replace(result, complete=True, exhausted=True, exhausted_reason="states")
	expected = expected_cost_acquisition(classifier, domain, UniformPrior(), UnitCostModel())
	expected_replaced = replace(
		expected,
		first_questions=cast(Tuple[str, ...], list(expected.first_questions)),
	)
	assert isinstance(expected_replaced.first_questions, tuple)
	with pytest.raises(ValueError):
		replace(expected, conditional_expected_cost=math.inf)
	with pytest.raises(ValueError):
		replace(expected, first_question_information_gain=math.inf)
	with pytest.raises(ValueError):
		replace(expected, status=AcquisitionStatus.UNDETERMINED)
