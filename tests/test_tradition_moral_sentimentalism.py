# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Humean sentimentalist engine."""

from typing import Any

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.moral_sentimentalism import (
	MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT,
	MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS,
	MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE,
	MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW,
	MORAL_SENTIMENTALISM_CONTRACT,
	MORAL_SENTIMENTALISM_TRAIT_DESCRIPTION,
	MORAL_SENTIMENTALISM_USEFUL_TO_AGENT,
	MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS,
	FeatureQuality,
	MoralSentimentalismEngine,
	SentimentalistMoralValue,
)

DEFINITIONS = tuple(binding.definition for binding in MORAL_SENTIMENTALISM_CONTRACT.bindings)


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT.key: FeatureQuality.NEUTRAL,
		MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.POSITIVE,
		MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEUTRAL,
		MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.POSITIVE,
		MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: True,
		MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: False,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "sentimentalism_case",
	action: str = "a described action",
) -> EngineDecision:
	"""Run one assessed case through the registered sentimentalist engine."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner()
	runner.select(["moral_sentimentalism"])
	return runner.run_case(action, case).decision("moral_sentimentalism")


def _value(entries: dict[str, Assessment]) -> SentimentalistMoralValue:
	"""Return the determined verdict, failing when the case is undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, SentimentalistMoralValue)
	return decision.value


def _decision(**overrides: Any) -> EngineDecision:
	"""Run the complete baseline assessment with premise overrides."""
	return _run(_entries(**overrides))


def test_contract_identity_matches_the_requested_engine() -> None:
	assert MoralSentimentalismEngine.contract is MORAL_SENTIMENTALISM_CONTRACT
	assert MORAL_SENTIMENTALISM_CONTRACT.engine_id == "moral_sentimentalism"
	assert MORAL_SENTIMENTALISM_CONTRACT.display_name == "Sentimentalism (Humean)"
	assert MORAL_SENTIMENTALISM_CONTRACT.version == "2"
	assert tuple(binding.field_name for binding in MORAL_SENTIMENTALISM_CONTRACT.bindings) == (
		"agreeable_to_agent",
		"agreeable_to_others",
		"useful_to_agent",
		"useful_to_others",
		"common_point_of_view",
		"artificial_virtue",
	)
	assert len(MORAL_SENTIMENTALISM_CONTRACT.bindings) == 6


def test_contract_declares_its_evaluand_interpretation_and_sources() -> None:
	assert "character trait" in MORAL_SENTIMENTALISM_CONTRACT.evaluand
	assert MORAL_SENTIMENTALISM_CONTRACT.question.endswith("?")
	assert "corrected" in MORAL_SENTIMENTALISM_CONTRACT.question
	assert (
		MORAL_SENTIMENTALISM_CONTRACT.interpretation_id == "sentimentalism.humean-four-feature.v2"
	)
	assert MORAL_SENTIMENTALISM_CONTRACT.maturity == "defensible-with-limitations"
	assert len(MORAL_SENTIMENTALISM_CONTRACT.public_sources) >= 3
	assert any("Hume" in source for source in MORAL_SENTIMENTALISM_CONTRACT.public_sources)


def test_evaluate_case_is_derived_from_the_assessment() -> None:
	"""One branch implementation: the base class derives the simple verdict."""
	assert "evaluate_case" not in MoralSentimentalismEngine.__dict__
	assert "assess_case" in MoralSentimentalismEngine.__dict__


def test_every_reachable_verdict_member() -> None:
	assert _value(_entries()) is SentimentalistMoralValue.APPROVED
	assert (
		_value(
			_entries(
				**{
					MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEGATIVE,
					MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: True,
				}
			)
		)
		is SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL
	)
	assert (
		_value(
			_entries(
				**{
					MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT.key: FeatureQuality.NEUTRAL,
					MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
					MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEGATIVE,
					MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.NEGATIVE,
				}
			)
		)
		is SentimentalistMoralValue.DISAPPROVED
	)
	assert (
		_value(
			_entries(
				**{
					MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
				}
			)
		)
		is SentimentalistMoralValue.MIXED
	)
	assert (
		_value(_entries(**{MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: False}))
		is SentimentalistMoralValue.UNDETERMINED
	)
	assert (
		_value(
			_entries(
				**{
					MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEUTRAL,
					MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.NEUTRAL,
				}
			)
		)
		is SentimentalistMoralValue.UNDETERMINED
	)


def test_agreeableness_changes_approval_of_an_other_useful_trait() -> None:
	kind = _value(_entries())
	harsh = _value(
		_entries(**{MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE})
	)

	assert kind is SentimentalistMoralValue.APPROVED
	assert harsh is SentimentalistMoralValue.MIXED
	assert kind.to_core() is MoralValue.GOOD
	assert harsh.to_core() is MoralValue.NEUTRAL


def test_artificial_virtue_is_approved_for_public_utility_despite_self_cost() -> None:
	fidelity = _value(
		_entries(
			**{
				MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEGATIVE,
				MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: True,
			}
		)
	)
	natural = _value(
		_entries(
			**{
				MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEGATIVE,
				MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: False,
			}
		)
	)

	assert fidelity is SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL
	assert natural is SentimentalistMoralValue.MIXED
	assert fidelity.to_core() is MoralValue.GOOD
	assert natural.to_core() is MoralValue.NEUTRAL


def test_the_common_point_of_view_is_a_gate() -> None:
	corrected = _value(_entries())
	partial = _value(_entries(**{MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: False}))

	assert corrected is SentimentalistMoralValue.APPROVED
	assert partial is SentimentalistMoralValue.UNDETERMINED
	assert partial.to_core() is MoralValue.NEUTRAL


def test_a_trait_with_only_disapproving_features_is_disapproved() -> None:
	verdict = _value(
		_entries(
			**{
				MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT.key: FeatureQuality.NEUTRAL,
				MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
				MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEGATIVE,
				MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.NEGATIVE,
			}
		)
	)

	assert verdict is SentimentalistMoralValue.DISAPPROVED
	assert verdict.to_core() is MoralValue.BAD


def test_a_missing_required_premise_is_undetermined() -> None:
	entries = _entries()
	del entries[MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key in decision.missing


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	entries = _entries()
	reordered = {key: entries[key] for key in reversed(list(entries))}

	first = _run(entries, label="first_label", action="First wording of the action.")
	second = _run(
		entries,
		label="second_label",
		action="A different description with the same declared premises.",
	)
	third = _run(reordered, label="third_label", action="First wording of the action.")

	assert first.status is DecisionStatus.DETERMINED
	assert second.status is DecisionStatus.DETERMINED
	assert third.status is DecisionStatus.DETERMINED
	assert first.value is second.value
	assert first.value is third.value


def test_the_verdict_inert_trait_description_is_not_bound() -> None:
	"""The trait is named by the action text; the contract no longer declares a dead input."""
	assert MORAL_SENTIMENTALISM_TRAIT_DESCRIPTION.key == "moral_sentimentalism.trait_description"
	assert MORAL_SENTIMENTALISM_TRAIT_DESCRIPTION.version == "2"
	assert MORAL_SENTIMENTALISM_TRAIT_DESCRIPTION.key not in {
		binding.definition.key for binding in MORAL_SENTIMENTALISM_CONTRACT.bindings
	}


def test_each_branch_publishes_a_case_specific_explanation() -> None:
	considered = tuple(binding.definition.key for binding in MORAL_SENTIMENTALISM_CONTRACT.bindings)
	branches: tuple[tuple[str, dict[str, Any], str, str, str], ...] = (
		(
			"approved",
			{},
			"approving_features_only",
			"sources of approval",
			"useful_to_others",
		),
		(
			"uncorrected",
			{MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: False},
			"uncorrected_common_point_of_view",
			"partial or uncorrected",
			"common_point_of_view",
		),
		(
			"artificial",
			{
				MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: True,
				MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
			},
			"artificial_virtue_public_utility",
			"public utility",
			"artificial virtue",
		),
		(
			"disapproved",
			{
				MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
				MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.NEGATIVE,
			},
			"only_disapproving_features",
			"sources of disapproval",
			"agreeable_to_others",
		),
		(
			"mixed",
			{MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE},
			"conflicting_features",
			"no exchange rate",
			"agreeable_to_others",
		),
		(
			"no_feature",
			{
				MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEUTRAL,
				MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.NEUTRAL,
			},
			"no_feature_established",
			"every feature is NEUTRAL",
			"agreeable_to_agent",
		),
	)
	for label, overrides, expected_branch, expected_text, expected_premise in branches:
		decision = _decision(**overrides)
		assert decision.status is DecisionStatus.DETERMINED
		assert decision.branch_id == expected_branch
		assert decision.explanation is not None
		assert expected_text in decision.explanation
		assert expected_premise in decision.explanation
		assert decision.decisive_premises
		assert decision.considered_premises == considered
		assert decision.sources
		assert decision.limitations


def test_every_bound_premise_carries_a_rule_distinction() -> None:
	"""Each of the six bound premises can change a verdict; none is inert."""
	assert _value(_entries()) is SentimentalistMoralValue.APPROVED
	assert (
		_value(_entries(**{MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: False}))
		is SentimentalistMoralValue.UNDETERMINED
	)
	assert (
		_value(
			_entries(
				**{
					MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: True,
					MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
				}
			)
		)
		is SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL
	)
	assert (
		_value(
			_entries(
				**{
					MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: False,
					MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEGATIVE,
				}
			)
		)
		is SentimentalistMoralValue.MIXED
	)

	neutral_baseline = {
		MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT.key: FeatureQuality.NEUTRAL,
		MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.NEUTRAL,
		MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.NEUTRAL,
		MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.NEUTRAL,
	}
	assert _value(_entries(**neutral_baseline)) is SentimentalistMoralValue.UNDETERMINED
	assert (
		_value(
			_entries(
				**{
					**neutral_baseline,
					MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT.key: FeatureQuality.POSITIVE,
				}
			)
		)
		is SentimentalistMoralValue.APPROVED
	)
	assert (
		_value(
			_entries(
				**{
					**neutral_baseline,
					MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS.key: FeatureQuality.POSITIVE,
				}
			)
		)
		is SentimentalistMoralValue.APPROVED
	)
	assert (
		_value(
			_entries(
				**{
					**neutral_baseline,
					MORAL_SENTIMENTALISM_USEFUL_TO_AGENT.key: FeatureQuality.POSITIVE,
				}
			)
		)
		is SentimentalistMoralValue.APPROVED
	)
	assert (
		_value(
			_entries(
				**{
					**neutral_baseline,
					MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: FeatureQuality.POSITIVE,
				}
			)
		)
		is SentimentalistMoralValue.APPROVED
	)


def test_an_uncorrected_subset_decides_the_verdict_from_the_gate() -> None:
	entries = {
		MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: Assessment.exact(False),
	}
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is SentimentalistMoralValue.UNDETERMINED
	assert decision.partial_basis is True
	assert decision.branch_id == "uncorrected_common_point_of_view_sufficient_subset"
	assert decision.decisive_premises == (MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key,)
	assert decision.missing


def test_the_public_utility_subset_decides_the_artificial_virtue_branch() -> None:
	entries = {
		MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW.key: Assessment.exact(True),
		MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key: Assessment.exact(True),
		MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key: Assessment.exact(FeatureQuality.POSITIVE),
	}
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL
	assert decision.partial_basis is True
	assert decision.branch_id == "artificial_virtue_public_utility_sufficient_subset"
	assert MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE.key in decision.decisive_premises
	assert MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS.key in decision.decisive_premises
	assert decision.missing


def test_every_verdict_member_has_a_core_mapping_and_quality() -> None:
	for member in SentimentalistMoralValue:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()
