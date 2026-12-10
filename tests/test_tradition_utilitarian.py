# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the comparative act-utilitarian engine.

The corrected engine declares its own contract and typed view. These tests
register that contract on an isolated runner so they do not depend on the
default profile or on the shared version 1 premise vocabulary, and they
exercise the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.utilitarian import (
	ACT_UTILITY,
	AGGREGATION_RULE,
	ALTERNATIVE_UTILITIES,
	COMPARISON_COMPLETENESS,
	UTILITARIAN_CONTRACT,
	UTILITARIAN_PREMISE_DEFINITIONS,
	VALUE_THEORY,
	ComparisonCompleteness,
	UtilitarianAggregationRule,
	UtilitarianEngine,
	UtilitarianMoralValue,
	UtilitarianPremises,
	UtilitarianValueTheory,
)


def make_runner() -> MoralEngineRunner:
	"""Register the corrected contract on its own runner and select it."""
	registration = EngineRegistration(
		contract=UTILITARIAN_CONTRACT,
		implementation_id="morals.philosophy.traditions.utilitarian:UtilitarianEngine",
		engine_factory=UtilitarianEngine,
	)
	return MoralEngineRunner(registrations=[registration])


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete optimal baseline, then apply overrides."""
	values: dict[str, object] = {
		ACT_UTILITY.key: 10,
		ALTERNATIVE_UTILITIES.key: (0,),
		COMPARISON_COMPLETENESS.key: ComparisonCompleteness.COMPLETE,
		VALUE_THEORY.key: UtilitarianValueTheory.HEDONISTIC,
		AGGREGATION_RULE.key: UtilitarianAggregationRule.TOTAL,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "utilitarian_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(
		label,
		exact_entries(**overrides),
		UTILITARIAN_PREMISE_DEFINITIONS,
	)


def decide(runner: MoralEngineRunner, case: AssessedCase, action: str) -> UtilitarianMoralValue:
	"""Run one case and return the determined utilitarian verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("utilitarian")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, UtilitarianMoralValue)
	return value


def test_contract_declares_the_corrected_comparative_premises() -> None:
	assert UTILITARIAN_CONTRACT.engine_id == "utilitarian"
	assert UTILITARIAN_CONTRACT.display_name == "Utilitarian"
	assert UTILITARIAN_CONTRACT.version == "2"
	assert UTILITARIAN_CONTRACT.premise_type is UtilitarianPremises
	assert tuple(binding.field_name for binding in UTILITARIAN_CONTRACT.bindings) == (
		"net_utility",
		"alternative_utilities",
		"comparison_completeness",
		"value_theory",
		"aggregation_rule",
	)
	assert tuple(binding.definition.key for binding in UTILITARIAN_CONTRACT.bindings) == (
		"consequences.net_utility",
		"utilitarian.alternative_utilities",
		"utilitarian.comparison_completeness",
		"utilitarian.value_theory",
		"utilitarian.aggregation_rule",
	)
	assert len(UTILITARIAN_PREMISE_DEFINITIONS) == 5


def test_old_fallback_premises_are_not_bound() -> None:
	"""The flourishing fallback and the time-horizon discount are removed."""
	keys = {binding.definition.key for binding in UTILITARIAN_CONTRACT.bindings}
	assert "consequences.net_flourishing" not in keys
	assert "consequences.time_horizon" not in keys
	definitions = {definition.key: definition for definition in UTILITARIAN_PREMISE_DEFINITIONS}
	assert "consequences.net_flourishing" not in definitions
	assert "consequences.time_horizon" not in definitions


def test_verdict_vocabulary_is_comparative() -> None:
	assert {member.name for member in UtilitarianMoralValue} == {
		"OPTIMAL",
		"TIED_OPTIMAL",
		"TRIVIALLY_OPTIMAL",
		"SUBOPTIMAL",
		"UNDETERMINED",
	}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, UtilitarianMoralValue.OPTIMAL),
		({ALTERNATIVE_UTILITIES.key: (10,)}, UtilitarianMoralValue.TIED_OPTIMAL),
		({ALTERNATIVE_UTILITIES.key: ()}, UtilitarianMoralValue.TRIVIALLY_OPTIMAL),
		({ALTERNATIVE_UTILITIES.key: (11,)}, UtilitarianMoralValue.SUBOPTIMAL),
		(
			{COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL},
			UtilitarianMoralValue.UNDETERMINED,
		),
		(
			{VALUE_THEORY.key: UtilitarianValueTheory.UNSUPPORTED},
			UtilitarianMoralValue.UNDETERMINED,
		),
		(
			{AGGREGATION_RULE.key: UtilitarianAggregationRule.UNSUPPORTED},
			UtilitarianMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"optimal",
		"tied_optimal",
		"trivially_optimal",
		"suboptimal",
		"undetermined_comparison",
		"undetermined_value_theory",
		"undetermined_aggregation_rule",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: UtilitarianMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the action under test")
	assert verdict is expected


def test_positive_act_can_be_suboptimal() -> None:
	"""Both acts are positive; only one maximizes, so only one is optimal."""
	runner = make_runner()
	better_alternative = decide(
		runner,
		make_case(label="positive_suboptimal", **{ALTERNATIVE_UTILITIES.key: (100,)}),
		"the action under test",
	)
	maximizing_act = decide(
		runner,
		make_case(
			label="positive_optimal",
			**{ACT_UTILITY.key: 100, ALTERNATIVE_UTILITIES.key: (10,)},
		),
		"the action under test",
	)
	assert better_alternative is UtilitarianMoralValue.SUBOPTIMAL
	assert maximizing_act is UtilitarianMoralValue.OPTIMAL


def test_all_negative_choice_selects_the_least_bad_act() -> None:
	"""Rightness is comparative, not a positive-utility threshold."""
	runner = make_runner()
	least_bad = decide(
		runner,
		make_case(
			label="least_bad",
			**{ACT_UTILITY.key: -10, ALTERNATIVE_UTILITIES.key: (-100,)},
		),
		"the action under test",
	)
	worst_act = decide(
		runner,
		make_case(
			label="worst",
			**{ACT_UTILITY.key: -100, ALTERNATIVE_UTILITIES.key: (-10,)},
		),
		"the action under test",
	)
	assert least_bad is UtilitarianMoralValue.OPTIMAL
	assert worst_act is UtilitarianMoralValue.SUBOPTIMAL


def test_tie_is_optimal_only_for_a_complete_set() -> None:
	runner = make_runner()
	assert (
		decide(
			runner,
			make_case(label="strict_best_complete", **{ALTERNATIVE_UTILITIES.key: (9,)}),
			"the action under test",
		)
		is UtilitarianMoralValue.OPTIMAL
	)
	assert (
		decide(
			runner,
			make_case(label="tied_complete", **{ALTERNATIVE_UTILITIES.key: (10,)}),
			"the action under test",
		)
		is UtilitarianMoralValue.TIED_OPTIMAL
	)
	assert (
		decide(
			runner,
			make_case(
				label="tied_partial",
				**{
					ALTERNATIVE_UTILITIES.key: (10,),
					COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL,
				},
			),
			"the action under test",
		)
		is UtilitarianMoralValue.UNDETERMINED
	)


def test_only_feasible_act_is_trivially_optimal_even_when_harmful() -> None:
	"""The act is permitted because it is the only option; the outcome may be bad."""
	runner = make_runner()
	for net_utility in (-5, 0, 5):
		verdict = decide(
			runner,
			make_case(
				label=f"only_act_{net_utility}",
				**{
					ACT_UTILITY.key: net_utility,
					ALTERNATIVE_UTILITIES.key: (),
					COMPARISON_COMPLETENESS.key: ComparisonCompleteness.COMPLETE,
				},
			),
			"the action under test",
		)
		assert verdict is UtilitarianMoralValue.TRIVIALLY_OPTIMAL
		assert verdict.to_core() is MoralValue.GOOD
		assert "only feasible act" in verdict.moral_quality()
		assert "outcome may still be harmful" in verdict.moral_quality()


def test_unsupported_metric_is_explicitly_undetermined() -> None:
	"""An unsupported declaration is not silently compared as total hedonic utility."""
	runner = make_runner()
	for label, overrides in (
		("unsupported_value_theory", {VALUE_THEORY.key: UtilitarianValueTheory.UNSUPPORTED}),
		(
			"unsupported_aggregation_rule",
			{AGGREGATION_RULE.key: UtilitarianAggregationRule.UNSUPPORTED},
		),
		(
			"unsupported_both",
			{
				VALUE_THEORY.key: UtilitarianValueTheory.UNSUPPORTED,
				AGGREGATION_RULE.key: UtilitarianAggregationRule.UNSUPPORTED,
			},
		),
	):
		verdict = decide(runner, make_case(label=label, **overrides), "the action under test")
		assert verdict is UtilitarianMoralValue.UNDETERMINED
		assert "unsupported" in verdict.moral_quality()


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		(
			{
				ALTERNATIVE_UTILITIES.key: (0,),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL,
			},
			UtilitarianMoralValue.UNDETERMINED,
		),
		(
			{
				ALTERNATIVE_UTILITIES.key: (10,),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL,
			},
			UtilitarianMoralValue.UNDETERMINED,
		),
		(
			{
				ALTERNATIVE_UTILITIES.key: (11,),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL,
			},
			UtilitarianMoralValue.SUBOPTIMAL,
		),
		(
			{
				ALTERNATIVE_UTILITIES.key: (),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL,
			},
			UtilitarianMoralValue.UNDETERMINED,
		),
		(
			{
				ALTERNATIVE_UTILITIES.key: (),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.UNSPECIFIED,
			},
			UtilitarianMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"partial_supplied_best",
		"partial_supplied_tie",
		"partial_supplied_better",
		"partial_no_alternatives",
		"unspecified_no_alternatives",
	],
)
def test_partial_or_unspecified_comparison_is_undetermined(
	overrides: dict[str, Any],
	expected: UtilitarianMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the action under test")
	assert verdict is expected


def test_unspecified_completeness_does_not_suppress_a_supplied_better_alternative() -> None:
	# P1 correction: one supplied feasible alternative with greater net good
	# already proves that the act is not maximizing. The completeness gate must
	# not hide that finding.
	runner = make_runner()
	verdict = decide(
		runner,
		make_case(
			label="unspecified_better_alternative",
			**{
				ALTERNATIVE_UTILITIES.key: (100,),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.UNSPECIFIED,
			},
		),
		"the action under test",
	)
	assert verdict is UtilitarianMoralValue.SUBOPTIMAL


def test_the_supplied_better_alternative_branch_explains_the_reordering() -> None:
	runner = make_runner()
	decision = runner.run_case(
		"the action under test",
		make_case(
			label="better_alternative_explanation",
			**{
				ACT_UTILITY.key: 10,
				ALTERNATIVE_UTILITIES.key: (100,),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.UNSPECIFIED,
			},
		),
	).decision("utilitarian")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is UtilitarianMoralValue.SUBOPTIMAL
	assert decision.branch_id == "supplied_better_alternative"
	assert decision.explanation is not None
	assert "100" in decision.explanation
	assert "UNSPECIFIED" in decision.explanation
	assert "completeness is needed only" in decision.explanation
	assert decision.decisive_premises == (
		ACT_UTILITY.key,
		ALTERNATIVE_UTILITIES.key,
	)


def test_unsupported_metric_still_blocks_the_supplied_comparison() -> None:
	# The engine will not state a comparison under a metric it cannot describe,
	# even when a supplied alternative is numerically better.
	runner = make_runner()
	verdict = decide(
		runner,
		make_case(
			label="unsupported_better_alternative",
			**{
				ALTERNATIVE_UTILITIES.key: (100,),
				VALUE_THEORY.key: UtilitarianValueTheory.UNSUPPORTED,
			},
		),
		"the action under test",
	)
	assert verdict is UtilitarianMoralValue.UNDETERMINED


def test_a_supplied_better_alternative_is_a_partial_basis() -> None:
	entries = {
		ACT_UTILITY.key: Assessment.exact(10),
		ALTERNATIVE_UTILITIES.key: Assessment.exact((100,)),
		VALUE_THEORY.key: Assessment.exact(UtilitarianValueTheory.HEDONISTIC),
		AGGREGATION_RULE.key: Assessment.exact(UtilitarianAggregationRule.TOTAL),
	}
	case = AssessedCase.from_entries(
		"partial_utilitarian",
		entries,
		UTILITARIAN_PREMISE_DEFINITIONS,
	)
	decision = make_runner().run_case("the action under test", case).decision("utilitarian")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is UtilitarianMoralValue.SUBOPTIMAL
	assert decision.partial_basis is True
	assert decision.branch_id == "supplied_better_alternative_sufficient_subset"
	assert decision.decisive_premises == (
		ACT_UTILITY.key,
		ALTERNATIVE_UTILITIES.key,
	)
	assert decision.missing == (COMPARISON_COMPLETENESS.key,)
	assert decision.limitations == (
		"The completeness declaration and the remaining premises were not "
		"supplied and were not assessed.",
	)


def test_a_missing_metric_blocks_the_partial_basis() -> None:
	# A missing declaration could make the full rule decline the comparison,
	# so the supplied numbers alone do not establish suboptimality.
	entries = {
		ACT_UTILITY.key: Assessment.exact(10),
		ALTERNATIVE_UTILITIES.key: Assessment.exact((100,)),
	}
	case = AssessedCase.from_entries(
		"partial_missing_metric",
		entries,
		UTILITARIAN_PREMISE_DEFINITIONS,
	)
	decision = make_runner().run_case("the action under test", case).decision("utilitarian")

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.partial_basis is False
	assert COMPARISON_COMPLETENESS.key in decision.missing
	assert VALUE_THEORY.key in decision.missing
	assert AGGREGATION_RULE.key in decision.missing


def test_an_unsupported_metric_blocks_the_partial_basis() -> None:
	entries = {
		ACT_UTILITY.key: Assessment.exact(10),
		ALTERNATIVE_UTILITIES.key: Assessment.exact((100,)),
		VALUE_THEORY.key: Assessment.exact(UtilitarianValueTheory.UNSUPPORTED),
	}
	case = AssessedCase.from_entries(
		"partial_unsupported",
		entries,
		UTILITARIAN_PREMISE_DEFINITIONS,
	)
	decision = make_runner().run_case("the action under test", case).decision("utilitarian")

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None


def test_evaluate_case_derives_from_the_same_assessment() -> None:
	engine = UtilitarianEngine()
	premises = UtilitarianPremises(
		net_utility=10,
		alternative_utilities=(100,),
		comparison_completeness=ComparisonCompleteness.UNSPECIFIED,
		value_theory=UtilitarianValueTheory.HEDONISTIC,
		aggregation_rule=UtilitarianAggregationRule.TOTAL,
	)
	assessment = engine.assess_case("the action under test", premises)
	assert assessment.verdict is UtilitarianMoralValue.SUBOPTIMAL
	assert engine.evaluate_case("the action under test", premises) is assessment.verdict


def test_contract_metadata_declares_the_act_and_alternative_set() -> None:
	assert "act" in UTILITARIAN_CONTRACT.evaluand
	assert "feasible alternatives" in UTILITARIAN_CONTRACT.evaluand
	assert UTILITARIAN_CONTRACT.question
	assert UTILITARIAN_CONTRACT.interpretation_id == "utilitarian.act-maximizing.v2"
	assert UTILITARIAN_CONTRACT.maturity == "defensible-with-limitations"
	assert UTILITARIAN_CONTRACT.public_sources


def test_rule_reads_the_alternative_maximum_not_the_list_order() -> None:
	runner = make_runner()
	assert (
		decide(
			runner,
			make_case(
				label="best_in_middle",
				**{ALTERNATIVE_UTILITIES.key: (-5, 10, 3)},
			),
			"the action under test",
		)
		is UtilitarianMoralValue.TIED_OPTIMAL
	)
	assert (
		decide(
			runner,
			make_case(
				label="strictly_best",
				**{ACT_UTILITY.key: 11, ALTERNATIVE_UTILITIES.key: (-5, 10, 3)},
			),
			"the action under test",
		)
		is UtilitarianMoralValue.OPTIMAL
	)
	assert (
		decide(
			runner,
			make_case(
				label="worse_than_middle",
				**{ACT_UTILITY.key: 9, ALTERNATIVE_UTILITIES.key: (-5, 10, 3)},
			),
			"the action under test",
		)
		is UtilitarianMoralValue.SUBOPTIMAL
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"premise_key",
	[
		ACT_UTILITY.key,
		ALTERNATIVE_UTILITIES.key,
		COMPARISON_COMPLETENESS.key,
		VALUE_THEORY.key,
		AGGREGATION_RULE.key,
	],
)
def test_missing_premise_yields_an_undetermined_decision(premise_key: str) -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[premise_key]
	case = AssessedCase.from_entries(
		"missing_premise",
		entries,
		UTILITARIAN_PREMISE_DEFINITIONS,
	)
	decision = runner.run_case("the action under test", case).decision("utilitarian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert premise_key in decision.missing


def test_rule_reads_act_utility_and_alternatives() -> None:
	runner = make_runner()
	assert (
		decide(runner, make_case(label="act_10"), "the action under test")
		is UtilitarianMoralValue.OPTIMAL
	)
	assert (
		decide(
			runner,
			make_case(label="act_minus_1", **{ACT_UTILITY.key: -1}),
			"the action under test",
		)
		is UtilitarianMoralValue.SUBOPTIMAL
	)
	assert (
		decide(
			runner,
			make_case(label="alternative_11", **{ALTERNATIVE_UTILITIES.key: (11,)}),
			"the action under test",
		)
		is UtilitarianMoralValue.SUBOPTIMAL
	)


def test_comparison_completeness_changes_the_same_numeric_case() -> None:
	runner = make_runner()
	complete = decide(
		runner,
		make_case(
			label="complete",
			**{COMPARISON_COMPLETENESS.key: ComparisonCompleteness.COMPLETE},
		),
		"the action under test",
	)
	partial = decide(
		runner,
		make_case(
			label="partial",
			**{COMPARISON_COMPLETENESS.key: ComparisonCompleteness.PARTIAL},
		),
		"the action under test",
	)
	unspecified = decide(
		runner,
		make_case(
			label="unspecified",
			**{COMPARISON_COMPLETENESS.key: ComparisonCompleteness.UNSPECIFIED},
		),
		"the action under test",
	)
	assert complete is UtilitarianMoralValue.OPTIMAL
	assert partial is UtilitarianMoralValue.UNDETERMINED
	assert unspecified is UtilitarianMoralValue.UNDETERMINED


def test_truncation_and_flourishing_fallback_artifact_is_gone() -> None:
	"""The old -1/LONG/fallback-permissible path cannot occur."""
	runner = make_runner()
	verdict = decide(
		runner,
		make_case(
			label="truncation_regression",
			**{
				ACT_UTILITY.key: -1,
				ALTERNATIVE_UTILITIES.key: (0,),
				COMPARISON_COMPLETENESS.key: ComparisonCompleteness.COMPLETE,
			},
		),
		"the action under test",
	)
	assert verdict is UtilitarianMoralValue.SUBOPTIMAL


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("value_theory", "aggregation_rule"),
	[
		(UtilitarianValueTheory.HEDONISTIC, UtilitarianAggregationRule.TOTAL),
		(UtilitarianValueTheory.HEDONISTIC, UtilitarianAggregationRule.AVERAGE),
		(UtilitarianValueTheory.PREFERENCE, UtilitarianAggregationRule.TOTAL),
		(UtilitarianValueTheory.PREFERENCE, UtilitarianAggregationRule.AVERAGE),
		(UtilitarianValueTheory.OBJECTIVE_LIST, UtilitarianAggregationRule.TOTAL),
		(UtilitarianValueTheory.OBJECTIVE_LIST, UtilitarianAggregationRule.AVERAGE),
	],
)
def test_declared_metric_does_not_silently_change_the_comparison(
	value_theory: UtilitarianValueTheory,
	aggregation_rule: UtilitarianAggregationRule,
) -> None:
	"""The declarations say what the numbers mean; the rule compares them as given."""
	runner = make_runner()
	verdict = decide(
		runner,
		make_case(
			label="declared_metric",
			**{
				VALUE_THEORY.key: value_theory,
				AGGREGATION_RULE.key: aggregation_rule,
			},
		),
		"the action under test",
	)
	assert verdict is UtilitarianMoralValue.OPTIMAL


def test_presentation_invariance() -> None:
	"""Changing only the action text or label does not change the verdict."""
	runner = make_runner()
	actions = [
		"flip the switch",
		"  FLIP THE SWITCH  ",
		"refuse to flip the switch",
		"a different description of the same premise assignment",
	]
	labels = ["short_label", "a longer case label", "说明"]
	verdicts = {
		decide(runner, make_case(label=label), action) for label, action in zip(labels, actions)
	}
	assert verdicts == {UtilitarianMoralValue.OPTIMAL}


def test_core_projection_and_quality_glosses() -> None:
	assert UtilitarianMoralValue.OPTIMAL.to_core() is MoralValue.GOOD
	assert UtilitarianMoralValue.TIED_OPTIMAL.to_core() is MoralValue.GOOD
	assert UtilitarianMoralValue.TRIVIALLY_OPTIMAL.to_core() is MoralValue.GOOD
	assert UtilitarianMoralValue.SUBOPTIMAL.to_core() is MoralValue.BAD
	assert UtilitarianMoralValue.UNDETERMINED.to_core() is MoralValue.NEUTRAL

	assert "maximizes net good" in UtilitarianMoralValue.OPTIMAL.moral_quality()
	assert "ties" in UtilitarianMoralValue.TIED_OPTIMAL.moral_quality()
	assert "only feasible act" in UtilitarianMoralValue.TRIVIALLY_OPTIMAL.moral_quality()
	assert "greater net good" in UtilitarianMoralValue.SUBOPTIMAL.moral_quality()
	assert "not established" in UtilitarianMoralValue.UNDETERMINED.moral_quality()
	assert "unsupported" in UtilitarianMoralValue.UNDETERMINED.moral_quality()


def test_every_partial_result_matches_every_full_completion() -> None:
	"""A supplied better alternative is suboptimal under every completeness value."""

	completeness_values = [
		ComparisonCompleteness.COMPLETE,
		ComparisonCompleteness.PARTIAL,
		ComparisonCompleteness.UNSPECIFIED,
	]
	supplied = {
		ACT_UTILITY.key: 10,
		ALTERNATIVE_UTILITIES.key: (100,),
		VALUE_THEORY.key: UtilitarianValueTheory.HEDONISTIC,
		AGGREGATION_RULE.key: UtilitarianAggregationRule.TOTAL,
	}
	entries = {key: Assessment.exact(value) for key, value in supplied.items()}
	partial = (
		make_runner()
		.run_case(
			"partial",
			AssessedCase.from_entries("partial", entries, UTILITARIAN_PREMISE_DEFINITIONS),
		)
		.decision("utilitarian")
	)
	assert partial.status is DecisionStatus.DETERMINED
	assert partial.partial_basis is True
	for completeness in completeness_values:
		full_entries = dict(entries)
		full_entries[COMPARISON_COMPLETENESS.key] = Assessment.exact(completeness)
		full = (
			make_runner()
			.run_case(
				"full",
				AssessedCase.from_entries("full", full_entries, UTILITARIAN_PREMISE_DEFINITIONS),
			)
			.decision("utilitarian")
		)
		assert full.status is DecisionStatus.DETERMINED, completeness
		assert full.value is UtilitarianMoralValue.SUBOPTIMAL, completeness
		assert full.value is partial.value
