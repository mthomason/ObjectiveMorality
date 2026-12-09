# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generic sufficient reasons, established removal, compatible cubes, and foil."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Tuple

import pytest

from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	Classifier,
	Constraint,
	DeclaredDomain,
	FoilExclusionStatus,
	FoilReachabilityStatus,
	MinimalityStatus,
	PermissiveResult,
	PermissiveValue,
	PermissiveValueStatus,
	ReasonEstablishment,
	ReasonMode,
	ResourceBudget,
	SuccessSemantics,
	SufficiencyKind,
	Verdict,
	compatible_completions,
	constant_classifier,
	established_reasons,
	foil_reasons,
	function_classifier,
	permissive_single_leaf,
	point_reasons,
	relevance,
	scan,
)


def _domain(**values: Tuple[object, ...]) -> DeclaredDomain:
	return DeclaredDomain(dict(values))


def _circuit(values: Mapping[str, object]) -> str:
	return "1" if (values["a"] or (values["b"] and values["c"])) else "0"


def _sign(values: Mapping[str, object]) -> str:
	value = values["t"]
	assert isinstance(value, int)
	return "NEG" if value < 0 else "NONNEG"


def _case(**values: object) -> dict[str, object]:
	return dict(values)


def test_constant_classifier_has_the_empty_reason() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	result = point_reasons(
		classifier,
		_case(a=True, b=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
	)
	assert result.complete is True
	assert len(result.reasons) == 1
	reason = result.reasons[0]
	assert reason.constraint.allowed == {}
	assert reason.minimality is MinimalityStatus.PROVEN_MINIMAL
	assert result.necessary_leaves == ()
	assert result.minimum_cardinality == 0


def test_a_or_b_and_c_has_two_incomparable_minimal_reasons() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	result = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
	)
	reasons = {tuple(sorted(reason.leaves)) for reason in result.reasons}
	assert reasons == {("a",), ("b", "c")}
	assert result.complete is True
	assert result.necessary_leaves == ()
	assert result.minimum_cardinality == 1
	assert all(reason.minimality is MinimalityStatus.PROVEN_MINIMAL for reason in result.reasons)
	# Repeated proper-subset/minimality evidence is served from the cache.
	assert result.cache_hits > 0
	assert result.cache_misses == result.scans


def test_majority3_reasons_match_the_research_ground_truth() -> None:
	def majority(values: Mapping[str, object]) -> str:
		return "1" if sum(1 for value in values.values() if value) >= 2 else "0"

	classifier = function_classifier("majority3", ("a", "b", "c"), majority)
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	result = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
	)
	assert result.complete is True
	assert result.necessary_leaves == ()
	assert result.minimum_cardinality == 2
	assert {tuple(sorted(reason.leaves)) for reason in result.reasons} == {
		("a", "b"),
		("a", "c"),
		("b", "c"),
	}
	assert all(reason.minimality is MinimalityStatus.PROVEN_MINIMAL for reason in result.reasons)


def test_weighted_threshold_reason_matches_the_research_ground_truth() -> None:
	def threshold(values: Mapping[str, object]) -> str:
		x = values["x"]
		y = values["y"]
		z = values["z"]
		assert isinstance(x, int) and isinstance(y, int) and isinstance(z, int)
		return "at_least_5" if x + y + z >= 5 else "below_5"

	classifier = function_classifier("weighted_threshold_5", ("x", "y", "z"), threshold)
	values = tuple(range(-1, 4))
	domain = _domain(x=values, y=values, z=values)
	case = _case(x=2, y=2, z=1)
	greedy = point_reasons(classifier, case, domain, mode=ReasonMode.GREEDY)
	assert len(greedy.reasons) == 1
	assert greedy.reasons[0].constraint.allowed == {"x": (2,), "y": (2,), "z": (1,)}
	assert greedy.reasons[0].sufficiency is SufficiencyKind.UNCONDITIONAL
	assert greedy.reasons[0].minimality is MinimalityStatus.PROVEN_MINIMAL
	exhaustive = point_reasons(classifier, case, domain, mode=ReasonMode.EXHAUSTIVE)
	assert exhaustive.complete is True
	assert exhaustive.minimum_cardinality == 3
	assert [reason.constraint.allowed for reason in exhaustive.reasons] == [
		{"x": (2,), "y": (2,), "z": (1,)}
	]


def test_greedy_reason_is_minimal_but_not_minimum_cardinality() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	result = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.GREEDY,
	)
	assert result.complete is False
	assert result.minimum_cardinality is None
	assert len(result.reasons) == 1
	assert result.reasons[0].minimality is MinimalityStatus.PROVEN_MINIMAL


def test_established_reason_retains_the_supplied_value_set() -> None:
	classifier = function_classifier(
		"sign",
		("t",),
		_sign,
	)
	domain = _domain(t=(-3, -2, -1, 0, 1, 2, 3))
	supplied = Constraint({"t": (-3, -2, -1)})
	result = established_reasons(
		classifier,
		supplied,
		domain,
		"NEG",
		mode=ReasonMode.EXHAUSTIVE,
	)
	assert result.complete is True
	assert len(result.reasons) == 1
	reason = result.reasons[0]
	assert reason.constraint.allowed == {"t": (-3, -2, -1)}
	assert reason.establishment is ReasonEstablishment.ESTABLISHED_CONSTRAINT
	assert reason.minimality is MinimalityStatus.PROVEN_MINIMAL
	assert result.necessary_leaves == ("t",)


def test_non_sufficient_assessment_is_refused() -> None:
	classifier = function_classifier(
		"sign",
		("t",),
		_sign,
	)
	domain = _domain(t=(-3, -2, -1, 0, 1, 2, 3))
	with pytest.raises(Exception):
		established_reasons(classifier, Constraint({"t": (-4, 4)}), domain, "NEG")


def test_compatible_completion_is_hypothetical() -> None:
	classifier = function_classifier(
		"sign",
		("t",),
		_sign,
	)
	domain = _domain(t=(-3, -2, -1, 0, 1, 2, 3))
	supplied = Constraint({"t": (-3, -2, -1)})
	result = compatible_completions(
		classifier,
		supplied,
		domain,
		"NEG",
		mode=ReasonMode.GREEDY,
	)
	assert len(result.reasons) == 1
	reason = result.reasons[0]
	assert reason.establishment is ReasonEstablishment.COMPATIBLE_COMPLETION
	assert reason.hypothetical_leaves == ("t",)
	assert len(reason.constraint.allowed["t"]) == 1


def test_greedy_compatible_family_with_no_supplied_leaf_is_incomplete() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	result = compatible_completions(
		classifier,
		Constraint({}),
		domain,
		"V",
		mode=ReasonMode.GREEDY,
	)
	assert result.mode is ReasonMode.GREEDY
	assert result.complete is False
	assert result.reasons == ()


def test_permissive_conditional_maximum_includes_failure_only_values() -> None:
	classifier = function_classifier(
		"mixed",
		("x",),
		lambda values: (
			"GOOD" if values["x"] in (1, 2) else (_ for _ in ()).throw(OverflowError("boom"))
		),
	)
	domain = _domain(x=(1, 2, 3, 4))
	result = permissive_single_leaf(classifier, "x", domain)
	assert result.complete is True
	assert result.unconditional["GOOD"] == (1, 2)
	assert result.failure_only == (3, 4)
	assert result.maximal_unconditional == {"GOOD": (1, 2)}
	assert result.maximal_conditional == {"GOOD": (1, 2, 3, 4)}


def test_foil_cube_excludes_a_declared_foil() -> None:
	classifier = function_classifier(
		"three",
		("a", "b"),
		lambda values: "GOOD" if values["a"] else "BAD",
	)
	domain = _domain(a=(False, True), b=(False, True))
	report = foil_reasons(classifier, _case(a=True, b=False), "BAD", domain)
	assert report.foil_reachability is FoilReachabilityStatus.REACHABLE
	assert len(report.reasons) == 1
	reason = report.reasons[0]
	assert reason.foil_exclusion is FoilExclusionStatus.FOIL_EXCLUDED_UNCONDITIONALLY
	assert reason.constraint.allowed == {"a": (True,)}
	assert report.complete is True


def test_relevance_and_scan_remain_available_alongside_reasons() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	assert scan(classifier, Constraint({}), domain).determination.value == "not_determined"
	assert relevance(classifier, Constraint({}), domain).complete is True


def test_exhausted_budget_preserves_the_anchor_reason() -> None:
	def majority(values: Mapping[str, object]) -> str:
		return "1" if sum(1 for value in values.values() if value) >= 2 else "0"

	classifier = function_classifier("majority", ("a", "b", "c"), majority)
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	report = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		budget=ResourceBudget(max_evaluations=1),
	)
	assert report.complete is False
	assert report.necessary_leaves is None
	assert len(report.reasons) == 1
	assert report.reasons[0].leaves == ("a", "b", "c")
	assert report.reasons[0].minimality is MinimalityStatus.MINIMALITY_UNKNOWN
	assert report.exhausted is True


def test_product_is_charged_once_and_candidate_visits_are_separate() -> None:
	classifier = constant_classifier(("a", "b", "c"), "V")
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	ledger = BudgetLedger(ResourceBudget(max_completions=8))
	report = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		ledger=ledger,
	)
	assert report.complete is True
	assert ledger.used(BudgetPool.COMPLETIONS) == 8
	assert report.candidate_visits >= 1
	assert report.scans >= 1
	assert report.cache_misses == report.scans


def test_large_constant_classifier_prunes_after_the_empty_reason() -> None:
	leaves = tuple(f"x{index}" for index in range(12))
	classifier = constant_classifier(leaves, "V")
	domain = _domain(**{leaf: (False, True) for leaf in leaves})
	report = point_reasons(
		classifier,
		_case(**{leaf: True for leaf in leaves}),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		budget=ResourceBudget(max_candidates=4),
	)
	assert report.complete is True
	assert report.candidate_visits <= 2  # the full anchor plus the empty cube
	assert len(report.reasons) == 1
	assert report.reasons[0].constraint.allowed == {}


def test_permissive_conditional_maximum_excludes_multiple_verdicts_and_needs_target() -> None:
	classifier = function_classifier(
		"mixed",
		("x",),
		lambda values: (
			"GOOD"
			if values["x"] == 1
			else "BAD"
			if values["x"] == 2
			else (_ for _ in ()).throw(OverflowError("boom"))
		),
	)
	domain = _domain(x=(1, 2, 3))
	result = permissive_single_leaf(classifier, "x", domain)
	assert result.complete is True
	assert result.maximal_unconditional == {"GOOD": (1,), "BAD": (2,)}
	assert result.maximal_conditional == {
		"GOOD": (1, 3),
		"BAD": (2, 3),
	}
	assert result.failure_only == (3,)


def test_compatible_exhaustive_reasons_are_point_cubes() -> None:
	classifier = function_classifier(
		"or", ("a", "b"), lambda values: "1" if (values["a"] or values["b"]) else "0"
	)
	domain = _domain(a=(False, True), b=(False, True))
	supplied = Constraint({"a": (True,), "b": (True, False)})
	result = compatible_completions(
		classifier,
		supplied,
		domain,
		"1",
		mode=ReasonMode.EXHAUSTIVE,
	)
	assert result.complete is True
	assert result.necessary_leaves is None
	assert result.minimum_cardinality is None
	allowed = {tuple(sorted(reason.leaves)) for reason in result.reasons}
	assert allowed == {("b",)}
	for reason in result.reasons:
		assert set(reason.hypothetical_leaves)


def test_restricted_point_leaf_forces_minimality_unknown() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(True,), b=(False, True))
	report = point_reasons(
		classifier,
		_case(a=True, b=False),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		restricted_leaves=frozenset({"a"}),
	)
	assert report.complete is False
	assert report.necessary_leaves is None
	assert report.reasons
	assert report.reasons[0].minimality is MinimalityStatus.MINIMALITY_UNKNOWN
	assert "a" in report.reasons[0].leaves


def test_restricted_background_foil_reachability_is_unknown() -> None:
	classifier = function_classifier(
		"value", ("a", "b"), lambda values: "V" if values["b"] else "W"
	)
	domain = _domain(a=(True,), b=(False, True))
	report = foil_reasons(
		classifier,
		_case(a=True, b=False),
		"FOIL",
		domain,
		restricted_leaves=frozenset({"a"}),
	)
	assert report.foil_reachability is FoilReachabilityStatus.UNKNOWN
	assert report.complete is False
	assert report.reasons == ()


def test_candidate_cap_bounds_enumeration_with_the_anchor_preserved() -> None:
	leaves = tuple(f"x{index}" for index in range(6))
	classifier = constant_classifier(leaves, "V")
	domain = _domain(**{leaf: (False, True) for leaf in leaves})
	report = point_reasons(
		classifier,
		_case(**{leaf: True for leaf in leaves}),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		budget=ResourceBudget(max_candidates=1),
	)
	assert report.complete is False
	assert report.exhausted is True
	assert report.candidate_visits == 1
	assert len(report.reasons) == 1
	assert report.reasons[0].leaves == leaves
	assert report.reasons[0].minimality is MinimalityStatus.MINIMALITY_UNKNOWN


def test_candidate_budget_exact_boundary_and_prior_cumulative_usage() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	exact = point_reasons(
		classifier,
		_case(a=True, b=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		budget=ResourceBudget(max_candidates=2),
	)
	assert exact.exhausted is False
	assert exact.complete is True
	assert exact.candidate_visits == 2  # the full anchor and the empty cube

	ledger = BudgetLedger(ResourceBudget(max_candidates=3))
	ledger.charge(BudgetPool.CANDIDATES)
	prior = point_reasons(
		classifier,
		_case(a=True, b=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		ledger=ledger,
	)
	assert prior.exhausted is False
	assert prior.candidate_visits == 2
	assert ledger.used(BudgetPool.CANDIDATES) == 3
	assert prior.budget_usage.candidates == 3


def test_zero_evaluation_anchors_are_unknown_not_no_verdict() -> None:
	classifier = constant_classifier(("a",), "V")
	domain = _domain(a=(False, True))
	budget = ResourceBudget(max_evaluations=0)
	point = point_reasons(
		classifier,
		_case(a=True),
		domain,
		target="V",
		budget=budget,
	)
	assert point.reasons == ()
	assert point.complete is False
	assert point.exhausted is True
	assert point.exhausted_reason == "evaluations"
	with pytest.raises(BudgetExhausted):
		point_reasons(classifier, _case(a=True), domain, budget=budget)

	foil = foil_reasons(
		classifier,
		_case(a=True),
		"OTHER",
		domain,
		target="V",
		budget=budget,
	)
	assert foil.foil_reachability is FoilReachabilityStatus.UNKNOWN
	assert foil.reasons == ()
	assert foil.vacuous_reasons == ()
	assert foil.complete is False
	assert foil.exhausted is True
	assert foil.exhausted_reason == "evaluations"
	untargeted = foil_reasons(classifier, _case(a=True), "OTHER", domain, budget=budget)
	assert untargeted.foil_reachability is FoilReachabilityStatus.UNKNOWN
	assert untargeted.complete is False
	assert untargeted.exhausted is True


def test_multiple_restricted_leaves_force_unknown_minimality() -> None:
	classifier = function_classifier(
		"pair", ("a", "b"), lambda values: "V" if (values["a"] and values["b"]) else "W"
	)
	domain = _domain(a=(True,), b=(True,))
	report = point_reasons(
		classifier,
		_case(a=True, b=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		restricted_leaves=frozenset({"a", "b"}),
	)
	assert report.complete is False
	assert report.necessary_leaves is None
	assert len(report.reasons) == 1
	assert report.reasons[0].minimality is MinimalityStatus.MINIMALITY_UNKNOWN


def test_reason_evidence_matches_public_scan() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	report = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
	)
	for reason in report.reasons:
		reference = scan(classifier, reason.constraint, domain)
		assert reference.sufficiency(reason.target) is reason.sufficiency
		assert dict(reference.failures) == dict(reason.failures)
		assert reference.witnessed


def test_conditional_standard_reports_a_conditional_reason() -> None:
	classifier = function_classifier(
		"partial",
		("a", "b"),
		lambda values: (
			"V" if values["a"] and not values["b"] else (_ for _ in ()).throw(OverflowError("fail"))
		),
	)
	domain = _domain(a=(False, True), b=(False, True))
	report = point_reasons(
		classifier,
		_case(a=True, b=False),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		success_semantics=SuccessSemantics.CONDITIONAL_ON_SUCCESS,
	)
	assert report.complete is True
	assert report.reasons
	assert any(reason.sufficiency is SufficiencyKind.CONDITIONAL_ONLY for reason in report.reasons)
	assert report.necessary_leaves is not None


def test_permissive_maps_match_a_power_set_oracle() -> None:
	import itertools

	classifier = function_classifier(
		"mixed",
		("x",),
		lambda values: (
			"GOOD"
			if values["x"] in (1, 2)
			else "BAD"
			if values["x"] == 4
			else (_ for _ in ()).throw(OverflowError("boom"))
		),
	)
	domain = _domain(x=(1, 2, 3, 4))
	result = permissive_single_leaf(classifier, "x", domain)
	values = domain.values["x"]
	for verdict in ("GOOD", "BAD"):
		unconditional_sets: list[set[object]] = []
		conditional_sets: list[set[object]] = []
		for size in range(1, len(values) + 1):
			for subset in itertools.combinations(values, size):
				probe = scan(
					classifier,
					Constraint({"x": tuple(subset)}),
					domain,
				)
				if probe.sufficiency(verdict, conditional=False) is SufficiencyKind.UNCONDITIONAL:
					unconditional_sets.append(set(subset))
				if probe.sufficiency(verdict, conditional=True) in (
					SufficiencyKind.UNCONDITIONAL,
					SufficiencyKind.CONDITIONAL_ONLY,
				):
					conditional_sets.append(set(subset))

		def maximal(sets: list[set[object]]) -> set[object]:
			return max(sets, key=len) if sets else set()

		assert result.maximal_unconditional is not None
		assert result.maximal_conditional is not None
		assert set(result.maximal_unconditional[verdict]) == maximal(unconditional_sets)
		assert set(result.maximal_conditional[verdict]) == maximal(conditional_sets)


def test_permissive_five_value_leaf_uses_five_scans_not_the_power_set() -> None:
	def five(values: Mapping[str, object]) -> str:
		value = values["x"]
		assert isinstance(value, int)
		return "GOOD" if value % 2 else "BAD"

	classifier = function_classifier("five", ("x",), five)
	domain = _domain(x=(1, 2, 3, 4, 5))
	result = permissive_single_leaf(classifier, "x", domain)
	assert result.complete is True
	assert result.scans == 5
	assert result.candidate_visits == 5
	assert result.maximal_unconditional == {"GOOD": (1, 3, 5), "BAD": (2, 4)}
	# The research theorem replaces 2**5 - 1 = 31 power-set scans with 5.


def test_incomplete_permissive_examination_claims_no_maximality() -> None:
	classifier = function_classifier(
		"mixed",
		("x",),
		lambda values: "GOOD" if values["x"] in (1, 2) else "BAD",
	)
	domain = _domain(x=(1, 2, 3))
	result = permissive_single_leaf(
		classifier,
		"x",
		domain,
		budget=ResourceBudget(max_evaluations=1),
	)
	assert result.complete is False
	assert result.maximal_unconditional is None
	assert result.maximal_conditional is None


def test_compatible_enumeration_keeps_all_restricted_value_choices() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	supplied = Constraint({"a": (False, True), "b": (False, True)})
	result = compatible_completions(
		classifier,
		supplied,
		domain,
		"V",
		mode=ReasonMode.EXHAUSTIVE,
		restricted_leaves=frozenset({"a", "b"}),
	)
	assert result.reasons
	seen_a = {reason.constraint.allowed["a"][0] for reason in result.reasons}
	seen_b = {reason.constraint.allowed["b"][0] for reason in result.reasons}
	assert seen_a == {False, True}
	assert seen_b == {False, True}
	assert all(
		reason.minimality is MinimalityStatus.MINIMALITY_UNKNOWN for reason in result.reasons
	)


def test_compatible_exhaustive_matches_an_independent_small_domain_oracle() -> None:
	def disjunction(values: Mapping[str, object]) -> str:
		return "1" if (values["a"] or values["b"] or values["c"]) else "0"

	classifier = function_classifier("disjunction", ("a", "b", "c"), disjunction)
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	supplied = Constraint({"a": (False, True), "b": (False, True), "c": (True,)})
	restricted = frozenset({"a", "b"})
	report = compatible_completions(
		classifier,
		supplied,
		domain,
		"1",
		mode=ReasonMode.EXHAUSTIVE,
		restricted_leaves=restricted,
	)

	# Independent oracle: every analysable cube contains both restricted leaves;
	# omit or fix the singleton supplied c leaf. A cube is minimal when no
	# analysable proper sub-cube is sufficient.
	oracle: set[tuple[tuple[str, object], ...]] = set()
	for a_value in (False, True):
		for b_value in (False, True):
			base = {"a": (a_value,), "b": (b_value,)}
			if scan(classifier, Constraint(base), domain).sufficiency("1") is (
				SufficiencyKind.UNCONDITIONAL
			):
				oracle.add((("a", a_value), ("b", b_value)))
				continue
			with_c = {**base, "c": (True,)}
			if scan(classifier, Constraint(with_c), domain).sufficiency("1") is (
				SufficiencyKind.UNCONDITIONAL
			):
				oracle.add((("a", a_value), ("b", b_value), ("c", True)))

	produced = {
		tuple(
			(leaf, reason.constraint.allowed[leaf][0]) for leaf in sorted(reason.constraint.allowed)
		)
		for reason in report.reasons
	}
	assert produced == oracle
	assert report.complete is False
	assert report.necessary_leaves is None
	assert report.minimum_cardinality is None
	assert all(
		reason.minimality is MinimalityStatus.MINIMALITY_UNKNOWN for reason in report.reasons
	)
	assert all(restricted <= set(reason.leaves) for reason in report.reasons)


def test_foil_conditional_exclusion_and_target_sufficiency_are_separate() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"]:
			return "FOIL"
		if values["b"]:
			raise OverflowError("failure")
		return "GOOD"

	classifier = function_classifier("partial", ("a", "b"), partial)
	domain = _domain(a=(False, True), b=(False, True))
	report = foil_reasons(classifier, _case(a=True, b=False), "FOIL", domain, target="GOOD")
	assert report.foil_reachability is FoilReachabilityStatus.REACHABLE
	assert report.vacuous_reasons == ()
	assert report.reasons
	reason = report.reasons[0]
	assert reason.constraint.allowed == {"a": (True,)}
	assert reason.foil_exclusion is FoilExclusionStatus.FOIL_EXCLUDED_CONDITIONALLY
	assert reason.target_sufficiency is SufficiencyKind.CONDITIONAL_ONLY


def test_multivalued_foil_exclusion_does_not_force_the_target() -> None:
	def three(values: Mapping[str, object]) -> str:
		if not values["a"]:
			return "BAD"
		return "GOOD" if values["b"] else "UGLY"

	classifier = function_classifier("three", ("a", "b"), three)
	domain = _domain(a=(False, True), b=(False, True))
	report = foil_reasons(classifier, _case(a=True, b=True), "BAD", domain, target="GOOD")
	assert report.reasons
	reason = report.reasons[0]
	assert reason.constraint.allowed == {"a": (True,)}
	assert reason.foil_exclusion is FoilExclusionStatus.FOIL_EXCLUDED_UNCONDITIONALLY
	assert reason.target_sufficiency is SufficiencyKind.NOT_SUFFICIENT


def test_unreachable_and_interrupted_foil_reachability() -> None:
	classifier = constant_classifier(("a", "b"), "GOOD")
	domain = _domain(a=(False, True), b=(False, True))
	with pytest.raises(ValueError):
		foil_reasons(classifier, _case(a=True, b=False), "FOIL", domain)
	report = foil_reasons(
		classifier,
		_case(a=True, b=False),
		"BAD",
		domain,
		budget=ResourceBudget(max_evaluations=1),
	)
	assert report.foil_reachability is FoilReachabilityStatus.UNKNOWN


def test_conditional_on_success_established_reason() -> None:
	def partial(values: Mapping[str, object]) -> str:
		value = values["t"]
		assert isinstance(value, int)
		if value == 0:
			raise OverflowError("failure")
		return "NEG" if value < 0 else "POS"

	classifier = function_classifier("partial", ("t",), partial)
	domain = _domain(t=(-1, 0, 1))
	report = established_reasons(
		classifier,
		Constraint({"t": (-1, 0)}),
		domain,
		"NEG",
		mode=ReasonMode.EXHAUSTIVE,
		success_semantics=SuccessSemantics.CONDITIONAL_ON_SUCCESS,
	)
	assert report.complete is True
	assert report.necessary_leaves == ("t",)
	assert len(report.reasons) == 1
	assert report.reasons[0].sufficiency is SufficiencyKind.CONDITIONAL_ONLY
	assert report.reasons[0].failures == {"overflow": 1}


def test_established_leaves_match_an_exhaustive_subset_oracle() -> None:
	import itertools

	classifier = function_classifier(
		"or", ("a", "b"), lambda values: "1" if (values["a"] or values["b"]) else "0"
	)
	domain = _domain(a=(False, True), b=(False, True))
	supplied = Constraint({"a": (True,), "b": (False, True)})
	report = established_reasons(
		classifier,
		supplied,
		domain,
		"1",
		mode=ReasonMode.EXHAUSTIVE,
	)
	oracle: list[dict[str, Tuple[object, ...]]] = []
	leaves = supplied.leaves
	for size in range(0, len(leaves) + 1):
		for subset in itertools.combinations(leaves, size):
			candidate = {leaf: supplied.allowed[leaf] for leaf in subset}
			probe = scan(classifier, Constraint(candidate), domain)
			if probe.sufficiency("1") is SufficiencyKind.UNCONDITIONAL:
				if not any(set(existing) < set(candidate) for existing in oracle):
					oracle = [existing for existing in oracle if not set(candidate) < set(existing)]
					oracle.append(candidate)
	assert {tuple(sorted(reason.leaves)) for reason in report.reasons} == {
		tuple(sorted(candidate)) for candidate in oracle
	}


def test_restricted_leaf_must_be_supplied_and_use_the_restriction() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	with pytest.raises(ValueError):
		established_reasons(
			classifier,
			Constraint({"a": (True,)}),
			domain,
			"V",
			restricted_leaves=frozenset({"a"}),
		)


def test_permissive_result_snapshots_mutable_inputs() -> None:
	source: dict[str, tuple[object, ...]] = {"GOOD": (1,)}
	result = PermissiveResult(
		leaf="x",
		values=(
			PermissiveValue(
				value=1,
				status=PermissiveValueStatus.SINGLE_VERDICT,
				verdict="GOOD",
				verdicts=("GOOD",),
			),
		),
		unconditional=source,
		conditional_only={},
		failure_only=(),
		maximal_unconditional=source,
		maximal_conditional=source,
		complete=True,
		candidate_visits=1,
		scans=1,
		budget_usage=BudgetUsage(),
		exhausted=False,
	)
	source["GOOD"] = (9,)
	assert result.unconditional["GOOD"] == (1,)
	assert result.maximal_unconditional is not None
	assert result.maximal_unconditional["GOOD"] == (1,)


def test_greedy_removal_is_one_pass_and_linear_in_candidate_queries() -> None:
	leaves = tuple(f"x{index}" for index in range(12))
	classifier = function_classifier("first", leaves, lambda values: "1" if values["x0"] else "0")
	domain = _domain(**{leaf: (False, True) for leaf in leaves})
	report = point_reasons(
		classifier,
		_case(**{leaf: True for leaf in leaves}),
		domain,
		mode=ReasonMode.GREEDY,
	)
	assert report.reasons
	assert report.reasons[0].leaves == ("x0",)
	# One anchor examination plus at most one query per leaf; the old fixpoint
	# restarted after every successful removal and could do O(n²). Excluding the
	# initial anchor, each pool is linear in the number of leaves.
	assert report.scans - 1 <= len(leaves)
	assert report.candidate_visits - 1 <= len(leaves)


def test_greedy_reason_is_inclusion_minimal_against_an_exhaustive_oracle() -> None:
	classifier = function_classifier("first", ("a", "b", "c"), lambda v: "1" if v["a"] else "0")
	domain = _domain(a=(False, True), b=(False, True), c=(False, True))
	greedy = point_reasons(
		classifier, _case(a=True, b=True, c=True), domain, mode=ReasonMode.GREEDY
	)
	exhaustive = point_reasons(
		classifier,
		_case(a=True, b=True, c=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
	)
	assert {tuple(sorted(r.leaves)) for r in greedy.reasons} <= {
		tuple(sorted(r.leaves)) for r in exhaustive.reasons
	}
	assert exhaustive.complete is True


def test_all_failure_case_and_assessment_do_not_establish_reasons() -> None:
	def fails(values: Mapping[str, object]) -> str:
		raise OverflowError("always")

	classifier = function_classifier("failing", ("a", "b"), fails)
	domain = _domain(a=(False, True), b=(False, True))
	with pytest.raises(ValueError):
		point_reasons(classifier, _case(a=True, b=True), domain, mode=ReasonMode.EXHAUSTIVE)
	with pytest.raises(ValueError):
		established_reasons(
			classifier,
			Constraint({"a": (True,)}),
			domain,
			"V",
			mode=ReasonMode.GREEDY,
		)


def test_disconnected_success_has_conditional_leaf_reasons_but_no_empty_reason() -> None:
	def disconnected(values: Mapping[str, object]) -> str:
		if not values["a"] and not values["b"]:
			return "GOOD"
		if values["a"] and values["b"]:
			return "BAD"
		raise OverflowError("gap")

	classifier = function_classifier("disconnected", ("a", "b"), disconnected)
	domain = _domain(a=(False, True), b=(False, True))
	report = point_reasons(
		classifier,
		_case(a=False, b=False),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		success_semantics=SuccessSemantics.CONDITIONAL_ON_SUCCESS,
	)
	assert report.complete is True
	allowed = {tuple(sorted(reason.leaves)) for reason in report.reasons}
	assert allowed == {("a",), ("b",)}
	assert report.necessary_leaves == ()
	assert all(reason.sufficiency is SufficiencyKind.CONDITIONAL_ONLY for reason in report.reasons)


def test_interrupted_reachability_preserves_a_witnessed_foil() -> None:
	def foil_first(values: Mapping[str, object]) -> str:
		return "FOIL" if values["a"] else "GOOD"

	classifier = function_classifier("foil_first", ("a", "b"), foil_first)
	domain = _domain(a=(False, True), b=(False, True))
	# The case point costs one evaluation; the reachability scan then witnesses
	# FOIL at its third evaluation and stops before the fourth.
	report = foil_reasons(
		classifier,
		_case(a=False, b=False),
		"FOIL",
		domain,
		budget=ResourceBudget(max_evaluations=4),
	)
	assert report.foil_reachability is FoilReachabilityStatus.REACHABLE
	assert report.reasons == ()
	assert report.vacuous_reasons == ()
	assert report.complete is False
	assert report.exhausted is True
	assert report.exhausted_reason == "evaluations"
	assert report.candidate_visits == 2  # case anchor plus reachability scan
	assert report.scans == 2


def test_candidate_exhaustion_preserves_a_smaller_sufficient_witness() -> None:
	def second_only(values: Mapping[str, object]) -> str:
		return "1" if values["b"] else "0"

	classifier = function_classifier("second_only", ("a", "b"), second_only)
	domain = _domain(a=(False, True), b=(False, True))
	# The full {a,b} anchor is examined first; its minimality check finds {b}
	# sufficient. The candidate cap then stops before the ordinary {b} visit.
	report = point_reasons(
		classifier,
		_case(a=True, b=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		budget=ResourceBudget(max_candidates=5),
	)
	assert report.exhausted is True
	assert report.exhausted_reason == "candidates"
	assert report.complete is False
	assert len(report.reasons) == 1
	assert report.reasons[0].constraint.allowed == {"b": (True,)}
	assert report.reasons[0].minimality is MinimalityStatus.MINIMALITY_UNKNOWN


def test_restricted_compatible_fragment_is_not_family_complete() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(True,), b=(False, True))
	supplied = Constraint({"a": (True,), "b": (False, True)})
	report = compatible_completions(
		classifier,
		supplied,
		domain,
		"V",
		mode=ReasonMode.EXHAUSTIVE,
		restricted_leaves=frozenset({"a"}),
	)
	assert report.reasons == ()
	assert report.exhausted is False
	assert report.complete is False
	assert report.necessary_leaves is None
	assert report.minimum_cardinality is None


def _truth_table_oracle(
	classifier: Classifier,
	domain: DeclaredDomain,
	case: Mapping[str, object],
	target: str,
	semantics: SuccessSemantics,
) -> set[frozenset[tuple[str, object]]]:
	"""Independent oracle over direct classifier rows, not ``scan`` results."""
	import itertools

	leaves = classifier.leaves
	rows: list[tuple[Mapping[str, object], Verdict]] = []
	for combination in itertools.product(*(domain.values[leaf] for leaf in leaves)):
		assignment = dict(zip(leaves, combination))
		rows.append((assignment, classifier.evaluate(assignment)))

	def accepted(cube: Mapping[str, tuple[object, ...]]) -> bool:
		matched = [
			result
			for assignment, result in rows
			if all(assignment[leaf] in values for leaf, values in cube.items())
		]
		successes = [result.value for result in matched if result.ok]
		failures = [result for result in matched if not result.ok]
		if not successes:
			return False
		if any(value != target for value in successes):
			return False
		if semantics is SuccessSemantics.UNCONDITIONAL and failures:
			return False
		return True

	minimal: list[dict[str, tuple[object, ...]]] = []
	for size in range(0, len(leaves) + 1):
		for subset in itertools.combinations(leaves, size):
			cube: dict[str, Tuple[object, ...]] = {leaf: (case[leaf],) for leaf in subset}
			if not accepted(cube):
				continue
			keys = set(cube)
			if any(set(existing) < keys for existing in minimal):
				continue
			minimal = [existing for existing in minimal if not keys < set(existing)]
			minimal.append(cube)
	return {frozenset((leaf, values[0]) for leaf, values in cube.items()) for cube in minimal}


def test_greedy_and_exhaustive_match_an_independent_truth_table_oracle() -> None:
	def partial(values: Mapping[str, object]) -> str:
		if not values["a"]:
			return "W"
		if not values["b"]:
			raise OverflowError("fail")
		return "V"

	classifier = function_classifier("partial", ("a", "b"), partial)
	domain = _domain(a=(False, True), b=(False, True))
	case = _case(a=True, b=True)
	for semantics, expected in (
		(SuccessSemantics.UNCONDITIONAL, {frozenset({("a", True), ("b", True)})}),
		(
			SuccessSemantics.CONDITIONAL_ON_SUCCESS,
			{frozenset({("a", True)})},
		),
	):
		oracle = _truth_table_oracle(classifier, domain, case, "V", semantics)
		assert oracle == expected
		exhaustive = point_reasons(
			classifier,
			case,
			domain,
			mode=ReasonMode.EXHAUSTIVE,
			success_semantics=semantics,
		)
		produced = {
			frozenset(
				(leaf, reason.constraint.allowed[leaf][0]) for leaf in reason.constraint.allowed
			)
			for reason in exhaustive.reasons
		}
		assert exhaustive.complete is True
		assert produced == oracle
		greedy = point_reasons(
			classifier,
			case,
			domain,
			mode=ReasonMode.GREEDY,
			success_semantics=semantics,
		)
		assert len(greedy.reasons) == 1
		greedy_cube = frozenset(
			(leaf, greedy.reasons[0].constraint.allowed[leaf][0])
			for leaf in greedy.reasons[0].constraint.allowed
		)
		assert greedy_cube in oracle


def test_zero_reason_budget_yields_no_reportable_reason() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = _domain(a=(False, True), b=(False, True))
	report = point_reasons(
		classifier,
		_case(a=True, b=True),
		domain,
		mode=ReasonMode.EXHAUSTIVE,
		budget=ResourceBudget(max_reasons=0),
	)
	assert report.reasons == ()
	assert report.complete is False
	assert report.exhausted is True
	assert report.exhausted_reason == "reasons"


def test_foil_reason_emission_respects_the_reasons_budget() -> None:
	classifier = function_classifier(
		"a_only", ("a", "b"), lambda values: "V" if values["a"] else "W"
	)
	domain = _domain(a=(False, True), b=(False, True))
	report = foil_reasons(
		classifier,
		_case(a=True, b=False),
		"W",
		domain,
		budget=ResourceBudget(max_reasons=0),
	)
	assert report.reasons == ()
	assert report.vacuous_reasons == ()
	assert report.complete is False
	assert report.exhausted is True
	assert report.exhausted_reason == "reasons"
	# The reachability witness survives the later emission-budget exhaustion.
	assert report.foil_reachability is FoilReachabilityStatus.REACHABLE
