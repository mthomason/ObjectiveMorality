# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Environmental (Leopold) land-ethic engine.

The coordinator may register the engine canonically or leave it for a later
integration pass. The helper below selects the canonical registration when it
is present and otherwise registers this module's engine on a private runner.
All verdicts are exercised through the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineSelectionError,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.environmental_ethics import (
	BEAUTY_EFFECT,
	BIOTIC_COMMUNITY_AFFECTED,
	ENVIRONMENTAL_CONTRACT,
	ENVIRONMENTAL_PREMISE_DEFINITIONS,
	FUTURE_GENERATIONS_EFFECT,
	INDIVIDUAL_ORGANISM_HARM,
	INTEGRITY_EFFECT,
	REVERSIBILITY,
	STABILITY_EFFECT,
	STANDING_SCOPE,
	CommunityEffect,
	EnvironmentalEngine,
	EnvironmentalMoralValue,
	EnvironmentalPremises,
	FutureEffect,
	IndividualHarm,
	Reversibility,
	StandingScope,
)

DEFINITIONS = ENVIRONMENTAL_PREMISE_DEFINITIONS


def make_runner() -> MoralEngineRunner:
	"""Select the canonical engine, or register it when integration is absent."""
	runner = MoralEngineRunner()
	try:
		runner.select(["environmental_ethics"])
	except EngineSelectionError:
		runner.register_engine("Environmental (Leopold)", EnvironmentalEngine())
		runner.select(["environmental_ethics"])
	return runner


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a community-preserving baseline, then apply overrides."""
	values: dict[str, object] = {
		BIOTIC_COMMUNITY_AFFECTED.key: True,
		INTEGRITY_EFFECT.key: CommunityEffect.PRESERVES,
		STABILITY_EFFECT.key: CommunityEffect.PRESERVES,
		BEAUTY_EFFECT.key: CommunityEffect.PRESERVES,
		INDIVIDUAL_ORGANISM_HARM.key: IndividualHarm.LOW,
		FUTURE_GENERATIONS_EFFECT.key: FutureEffect.NOT_AFFECTED,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "environmental_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(label, exact_entries(**overrides), DEFINITIONS)


def decide(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str,
) -> EnvironmentalMoralValue:
	"""Run one case and return the determined environmental verdict."""
	decision = runner.run_case(action, case).decision("environmental_ethics")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, EnvironmentalMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert ENVIRONMENTAL_CONTRACT.engine_id == "environmental_ethics"
	assert ENVIRONMENTAL_CONTRACT.display_name == "Environmental (Leopold)"
	assert ENVIRONMENTAL_CONTRACT.version == "2"
	assert ENVIRONMENTAL_CONTRACT.premise_type is EnvironmentalPremises
	assert tuple(binding.field_name for binding in ENVIRONMENTAL_CONTRACT.bindings) == (
		"biotic_community_affected",
		"integrity_effect",
		"stability_effect",
		"beauty_effect",
		"individual_harm",
		"future_generations_effect",
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, EnvironmentalMoralValue.PRESERVES_INTEGRITY),
		(
			{
				INTEGRITY_EFFECT.key: CommunityEffect.DEGRADES,
				STABILITY_EFFECT.key: CommunityEffect.DEGRADES,
				BEAUTY_EFFECT.key: CommunityEffect.DEGRADES,
			},
			EnvironmentalMoralValue.HARMS_INTEGRITY,
		),
		(
			{
				STABILITY_EFFECT.key: CommunityEffect.DEGRADES,
				BEAUTY_EFFECT.key: CommunityEffect.NEUTRAL,
			},
			EnvironmentalMoralValue.MIXED,
		),
		(
			{INDIVIDUAL_ORGANISM_HARM.key: IndividualHarm.HIGH},
			EnvironmentalMoralValue.MIXED,
		),
		(
			{FUTURE_GENERATIONS_EFFECT.key: FutureEffect.DEGRADES},
			EnvironmentalMoralValue.MIXED,
		),
		(
			{BIOTIC_COMMUNITY_AFFECTED.key: False},
			EnvironmentalMoralValue.NOT_APPLICABLE,
		),
		(
			{
				INTEGRITY_EFFECT.key: CommunityEffect.NEUTRAL,
				STABILITY_EFFECT.key: CommunityEffect.NEUTRAL,
				BEAUTY_EFFECT.key: CommunityEffect.NEUTRAL,
			},
			EnvironmentalMoralValue.NOT_APPLICABLE,
		),
		(
			{INTEGRITY_EFFECT.key: CommunityEffect.UNCERTAIN},
			EnvironmentalMoralValue.UNDETERMINED,
		),
		(
			{INDIVIDUAL_ORGANISM_HARM.key: IndividualHarm.UNCERTAIN},
			EnvironmentalMoralValue.UNDETERMINED,
		),
		(
			{FUTURE_GENERATIONS_EFFECT.key: FutureEffect.UNCERTAIN},
			EnvironmentalMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"preserves_integrity",
		"harms_integrity",
		"mixed_community_goods",
		"mixed_individual_harm",
		"mixed_future_effect",
		"not_applicable_no_community",
		"not_applicable_no_tendency",
		"undetermined_effect",
		"undetermined_individual_harm",
		"undetermined_future_effect",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: EnvironmentalMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the action under test")
	assert verdict is expected


def test_preserve_and_degrade_contrast_turns_on_the_three_goods() -> None:
	runner = make_runner()
	preserved = decide(runner, make_case(label="restoration"), "restore the wetland")
	degraded = decide(
		runner,
		make_case(
			label="drainage",
			**{
				INTEGRITY_EFFECT.key: CommunityEffect.DEGRADES,
				STABILITY_EFFECT.key: CommunityEffect.DEGRADES,
				BEAUTY_EFFECT.key: CommunityEffect.DEGRADES,
			},
		),
		"drain the wetland",
	)
	assert preserved is EnvironmentalMoralValue.PRESERVES_INTEGRITY
	assert degraded is EnvironmentalMoralValue.HARMS_INTEGRITY
	assert preserved.to_core() is MoralValue.GOOD
	assert degraded.to_core() is MoralValue.BAD


def test_high_individual_harm_qualifies_a_preserving_verdict() -> None:
	"""The environmental-fascism safeguard: a community gain is not all-things-considered."""
	runner = make_runner()
	low_harm = decide(
		runner,
		make_case(label="low_harm", **{INDIVIDUAL_ORGANISM_HARM.key: IndividualHarm.LOW}),
		"restore the wetland",
	)
	high_harm = decide(
		runner,
		make_case(label="high_harm", **{INDIVIDUAL_ORGANISM_HARM.key: IndividualHarm.HIGH}),
		"relocate the village to restore the wetland",
	)
	assert low_harm is EnvironmentalMoralValue.PRESERVES_INTEGRITY
	assert high_harm is EnvironmentalMoralValue.MIXED


def test_future_degradation_qualifies_a_present_preserving_verdict() -> None:
	runner = make_runner()
	present_only = decide(
		runner,
		make_case(
			label="present_only", **{FUTURE_GENERATIONS_EFFECT.key: FutureEffect.NOT_AFFECTED}
		),
		"restore the wetland",
	)
	future_loss = decide(
		runner,
		make_case(label="future_loss", **{FUTURE_GENERATIONS_EFFECT.key: FutureEffect.DEGRADES}),
		"restore the wetland while consuming its seed stock",
	)
	assert present_only is EnvironmentalMoralValue.PRESERVES_INTEGRITY
	assert future_loss is EnvironmentalMoralValue.MIXED


def test_the_verdict_inert_scope_and_reversibility_are_not_bound() -> None:
	"""Neither dimension could change a verdict; both remain public vocabulary only."""
	assert STANDING_SCOPE.key == "environmental.standing_scope"
	assert STANDING_SCOPE.version == "2"
	assert REVERSIBILITY.key == "environmental.reversibility"
	assert REVERSIBILITY.version == "2"
	assert StandingScope.ECOCENTRIC.name == "ECOCENTRIC"
	assert Reversibility.IRREVERSIBLE.name == "IRREVERSIBLE"
	binding_keys = {binding.definition.key for binding in ENVIRONMENTAL_CONTRACT.bindings}
	assert STANDING_SCOPE.key not in binding_keys
	assert REVERSIBILITY.key not in binding_keys


def test_absent_premise_is_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[FUTURE_GENERATIONS_EFFECT.key]
	case = AssessedCase.from_entries("missing_future", entries, DEFINITIONS)
	decision = runner.run_case("the action under test", case).decision("environmental_ethics")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == (FUTURE_GENERATIONS_EFFECT.key,)


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("Restore the wetland.", first).decision("environmental_ethics")
	second_decision = runner.run_case("A different sentence entirely.", second).decision(
		"environmental_ethics"
	)
	assert first_decision == second_decision
	assert first_decision.value is EnvironmentalMoralValue.PRESERVES_INTEGRITY


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(EnvironmentalMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: EnvironmentalMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
