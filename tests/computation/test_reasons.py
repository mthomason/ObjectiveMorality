# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generic sufficient reasons, established removal, compatible cubes, and foil."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Tuple

import pytest

from morals.computation import (
	BudgetLedger,
	BudgetPool,
	Constraint,
	DeclaredDomain,
	FoilExclusionStatus,
	FoilReachabilityStatus,
	MinimalityStatus,
	ReasonEstablishment,
	ReasonMode,
	ResourceBudget,
	SuccessSemantics,
	SufficiencyKind,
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
	assert report.cache_hits + report.cache_misses == report.scans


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
