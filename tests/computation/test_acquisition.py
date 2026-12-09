# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generic adaptive acquisition: minimax, priors, costs, and truth-table oracles."""

from __future__ import annotations

import itertools
import math
from collections.abc import Mapping
from typing import Optional, Tuple

import pytest

from morals.computation import (
	MAX_CORRELATED_SUPPORT,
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
	assert result.conditional_expected_cost == 1.0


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
	partial_minimax = minimax_acquisition(
		classifier, domain, budget=ResourceBudget(max_evaluations=2)
	)
	assert partial_minimax.status is AcquisitionStatus.UNKNOWN
	assert partial_minimax.exhausted is True
	assert partial_minimax.exhausted_reason == "evaluations"
	assert partial_minimax.states > 0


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
