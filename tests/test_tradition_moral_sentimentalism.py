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


def test_every_verdict_member_has_a_core_mapping_and_quality() -> None:
	for member in SentimentalistMoralValue:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()
