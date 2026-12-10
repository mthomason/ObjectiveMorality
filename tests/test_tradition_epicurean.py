# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Epicurean therapeutic prudential-hedonism engine.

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
from morals.philosophy.traditions.epicurean import (
	BODILY_EASE_EFFECT,
	DESIRE_TYPE,
	DETECTION_RISK,
	EPICUREAN_CONTRACT,
	EPICUREAN_PREMISE_DEFINITIONS,
	FEAR_BASIS,
	FRIENDSHIP_EFFECT,
	JUSTICE,
	PRUDENCE,
	TRANQUILITY_EFFECT,
	DesireType,
	DetectionRisk,
	EpicureanEngine,
	EpicureanMoralValue,
	EpicureanPremises,
	FearBasis,
	FriendshipEffect,
	SettledEffect,
)

DEFINITIONS = EPICUREAN_PREMISE_DEFINITIONS


def make_runner() -> MoralEngineRunner:
	"""Select the canonical engine, or register it when integration is absent."""
	runner = MoralEngineRunner()
	try:
		runner.select(["epicurean"])
	except EngineSelectionError:
		runner.register_engine("Epicurean", EpicureanEngine())
		runner.select(["epicurean"])
	return runner


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a choiceworthy baseline, then apply overrides."""
	values: dict[str, object] = {
		TRANQUILITY_EFFECT.key: SettledEffect.INCREASES,
		BODILY_EASE_EFFECT.key: SettledEffect.INCREASES,
		PRUDENCE.key: True,
		FRIENDSHIP_EFFECT.key: FriendshipEffect.STRENGTHENS,
		JUSTICE.key: True,
		DETECTION_RISK.key: DetectionRisk.LOW,
		DESIRE_TYPE.key: DesireType.NATURAL_NECESSARY,
		FEAR_BASIS.key: FearBasis.NONE,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "epicurean_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(label, exact_entries(**overrides), DEFINITIONS)


def decide(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str,
) -> EpicureanMoralValue:
	"""Run one case and return the determined Epicurean verdict."""
	decision = runner.run_case(action, case).decision("epicurean")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, EpicureanMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert EPICUREAN_CONTRACT.engine_id == "epicurean"
	assert EPICUREAN_CONTRACT.display_name == "Epicurean"
	assert EPICUREAN_CONTRACT.premise_type is EpicureanPremises
	assert tuple(binding.field_name for binding in EPICUREAN_CONTRACT.bindings) == (
		"tranquility_effect",
		"bodily_ease_effect",
		"prudence",
		"friendship_effect",
		"justice",
		"detection_risk",
		"desire_type",
		"fear_basis",
	)


def test_contract_declares_public_metadata() -> None:
	assert EPICUREAN_CONTRACT.evaluand
	assert EPICUREAN_CONTRACT.question
	assert EPICUREAN_CONTRACT.interpretation_id
	assert EPICUREAN_CONTRACT.maturity == "defensible-with-limitations"
	assert len(EPICUREAN_CONTRACT.public_sources) >= 3


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, EpicureanMoralValue.CHOICEWORTHY),
		(
			{JUSTICE.key: False, DETECTION_RISK.key: DetectionRisk.HIGH},
			EpicureanMoralValue.UNCHOICEWORTHY,
		),
		({JUSTICE.key: False}, EpicureanMoralValue.UNJUST_BUT_SECURE),
		({DESIRE_TYPE.key: DesireType.EMPTY}, EpicureanMoralValue.UNCHOICEWORTHY),
		({FEAR_BASIS.key: FearBasis.DEATH}, EpicureanMoralValue.UNCHOICEWORTHY),
		({FEAR_BASIS.key: FearBasis.GODS}, EpicureanMoralValue.UNCHOICEWORTHY),
		({PRUDENCE.key: False}, EpicureanMoralValue.UNCHOICEWORTHY),
		(
			{
				TRANQUILITY_EFFECT.key: SettledEffect.DECREASES,
				BODILY_EASE_EFFECT.key: SettledEffect.DECREASES,
			},
			EpicureanMoralValue.UNCHOICEWORTHY,
		),
		(
			{
				TRANQUILITY_EFFECT.key: SettledEffect.NEUTRAL,
				BODILY_EASE_EFFECT.key: SettledEffect.NEUTRAL,
				FRIENDSHIP_EFFECT.key: FriendshipEffect.NEUTRAL,
				DESIRE_TYPE.key: DesireType.NATURAL_UNNECESSARY,
			},
			EpicureanMoralValue.NEUTRAL,
		),
		(
			{
				TRANQUILITY_EFFECT.key: SettledEffect.DECREASES,
				BODILY_EASE_EFFECT.key: SettledEffect.INCREASES,
			},
			EpicureanMoralValue.NEUTRAL,
		),
		(
			{FRIENDSHIP_EFFECT.key: FriendshipEffect.WEAKENS},
			EpicureanMoralValue.NEUTRAL,
		),
		(
			{
				TRANQUILITY_EFFECT.key: SettledEffect.NEUTRAL,
				BODILY_EASE_EFFECT.key: SettledEffect.NEUTRAL,
				FRIENDSHIP_EFFECT.key: FriendshipEffect.WEAKENS,
				DESIRE_TYPE.key: DesireType.NATURAL_UNNECESSARY,
			},
			EpicureanMoralValue.UNCHOICEWORTHY,
		),
		(
			{TRANQUILITY_EFFECT.key: SettledEffect.UNCERTAIN},
			EpicureanMoralValue.UNDETERMINED,
		),
		({DESIRE_TYPE.key: DesireType.MIXED}, EpicureanMoralValue.UNDETERMINED),
		({FEAR_BASIS.key: FearBasis.UNDETERMINED}, EpicureanMoralValue.UNDETERMINED),
		({FEAR_BASIS.key: FearBasis.OTHER}, EpicureanMoralValue.UNDETERMINED),
		(
			{FRIENDSHIP_EFFECT.key: FriendshipEffect.UNCERTAIN},
			EpicureanMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"choiceworthy",
		"unchoiceworthy_injustice_with_detection_risk",
		"unjust_but_secure",
		"unchoiceworthy_empty_desire",
		"unchoiceworthy_fear_of_death",
		"unchoiceworthy_fear_of_gods",
		"unchoiceworthy_imprudence",
		"unchoiceworthy_both_decrease",
		"neutral_permissible_luxury",
		"neutral_tradeoff",
		"neutral_friendship_loss_with_gain",
		"unchoiceworthy_friendship_loss_without_gain",
		"undetermined_effect",
		"undetermined_desire_type",
		"undetermined_fear_basis",
		"undetermined_other_fear",
		"undetermined_friendship",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: EpicureanMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the choice under test")
	assert verdict is expected


def test_overwork_and_modest_job_contrast_turns_on_the_epicurean_reasons() -> None:
	runner = make_runner()
	overwork = decide(
		runner,
		make_case(
			label="overwork",
			**{
				TRANQUILITY_EFFECT.key: SettledEffect.DECREASES,
				BODILY_EASE_EFFECT.key: SettledEffect.DECREASES,
				PRUDENCE.key: False,
				FRIENDSHIP_EFFECT.key: FriendshipEffect.WEAKENS,
				DESIRE_TYPE.key: DesireType.EMPTY,
			},
		),
		"take the 80-hour job for wealth and status",
	)
	modest_job = decide(
		runner,
		make_case(label="modest_job"),
		"take the modest job with time for friends",
	)
	assert overwork is EpicureanMoralValue.UNCHOICEWORTHY
	assert modest_job is EpicureanMoralValue.CHOICEWORTHY
	assert overwork.to_core() is MoralValue.BAD
	assert modest_job.to_core() is MoralValue.GOOD


def test_justice_constraint_outranks_pleasant_effects() -> None:
	runner = make_runner()
	unjust = decide(
		runner,
		make_case(
			label="unjust",
			**{JUSTICE.key: False, DETECTION_RISK.key: DetectionRisk.HIGH},
		),
		"betray a friend for a promotion",
	)
	just = decide(
		runner,
		make_case(label="just", **{JUSTICE.key: True}),
		"decline the promotion that requires betrayal",
	)
	assert unjust is EpicureanMoralValue.UNCHOICEWORTHY
	assert just is EpicureanMoralValue.CHOICEWORTHY


def test_a_secure_injustice_is_not_categorically_unchoiceworthy() -> None:
	"""The sensible-knave case: no detection and no fear means no disturbance."""
	runner = make_runner()
	secure = make_case(
		label="secure_injustice",
		**{
			JUSTICE.key: False,
			DETECTION_RISK.key: DetectionRisk.LOW,
			FEAR_BASIS.key: FearBasis.NONE,
		},
	)
	detected = make_case(
		label="detected_injustice",
		**{
			JUSTICE.key: False,
			DETECTION_RISK.key: DetectionRisk.HIGH,
			FEAR_BASIS.key: FearBasis.NONE,
		},
	)

	secure_decision = runner.run_case("a secret injustice", secure).decision("epicurean")
	detected_decision = runner.run_case("a detected injustice", detected).decision("epicurean")

	assert secure_decision.value is EpicureanMoralValue.UNJUST_BUT_SECURE
	assert secure_decision.branch_id == "secure_injustice_without_detection_or_fear"
	assert secure_decision.explanation is not None
	assert "sensible-knave" in secure_decision.explanation
	assert detected_decision.value is EpicureanMoralValue.UNCHOICEWORTHY
	assert detected_decision.branch_id == "injustice_with_detection_risk"


def test_an_unclassified_other_fear_is_no_longer_inert() -> None:
	runner = make_runner()
	other_fear: dict[str, Any] = {FEAR_BASIS.key: FearBasis.OTHER}
	decision = runner.run_case(
		"a choice driven by an unidentified fear",
		make_case(**other_fear),
	).decision("epicurean")

	assert decision.value is EpicureanMoralValue.UNDETERMINED
	assert decision.branch_id == "other_fear_unclassified"
	assert decision.explanation is not None
	assert "does not assess whether this other fear" in decision.explanation


def test_a_weakened_friendship_without_a_settled_gain_is_unchoiceworthy() -> None:
	runner = make_runner()
	neutral_effects_with_friendship_loss: dict[str, Any] = {
		TRANQUILITY_EFFECT.key: SettledEffect.NEUTRAL,
		BODILY_EASE_EFFECT.key: SettledEffect.NEUTRAL,
		FRIENDSHIP_EFFECT.key: FriendshipEffect.WEAKENS,
		DESIRE_TYPE.key: DesireType.NATURAL_UNNECESSARY,
	}
	decision = runner.run_case(
		"spend the evening on status-seeking alone",
		make_case(**neutral_effects_with_friendship_loss),
	).decision("epicurean")

	assert decision.value is EpicureanMoralValue.UNCHOICEWORTHY
	assert decision.branch_id == "friendship_weakened_without_settled_gain"


def test_assess_case_reports_branch_and_decisive_premises() -> None:
	runner = make_runner()
	decision = runner.run_case("take the modest job", make_case()).decision("epicurean")

	assert decision.branch_id == "settled_gain_without_friendship_loss"
	assert decision.explanation
	assert TRANQUILITY_EFFECT.key in decision.decisive_premises
	assert decision.considered_premises
	assert decision.sources
	assert decision.limitations


def test_fear_of_death_branch_turns_on_the_false_belief() -> None:
	runner = make_runner()
	driven_by_fear = decide(
		runner,
		make_case(label="fear", **{FEAR_BASIS.key: FearBasis.DEATH}),
		"refuse treatment because of the fear of death",
	)
	without_fear = decide(
		runner,
		make_case(label="no_fear", **{FEAR_BASIS.key: FearBasis.NONE}),
		"accept treatment without the fear of death",
	)
	assert driven_by_fear is EpicureanMoralValue.UNCHOICEWORTHY
	assert without_fear is EpicureanMoralValue.CHOICEWORTHY


def test_surgery_and_refusal_contrast_turns_on_settled_effects_and_fear() -> None:
	"""Some pains are better than pleasures when the settled condition improves."""
	runner = make_runner()
	surgery = decide(
		runner,
		make_case(
			label="surgery",
			**{
				TRANQUILITY_EFFECT.key: SettledEffect.INCREASES,
				BODILY_EASE_EFFECT.key: SettledEffect.INCREASES,
				FRIENDSHIP_EFFECT.key: FriendshipEffect.NEUTRAL,
				FEAR_BASIS.key: FearBasis.NONE,
			},
		),
		"endure surgery to restore health",
	)
	refusal = decide(
		runner,
		make_case(
			label="refusal",
			**{
				TRANQUILITY_EFFECT.key: SettledEffect.DECREASES,
				BODILY_EASE_EFFECT.key: SettledEffect.DECREASES,
				PRUDENCE.key: False,
				FRIENDSHIP_EFFECT.key: FriendshipEffect.NEUTRAL,
				FEAR_BASIS.key: FearBasis.DEATH,
			},
		),
		"refuse treatment because of the fear of death",
	)
	assert surgery is EpicureanMoralValue.CHOICEWORTHY
	assert refusal is EpicureanMoralValue.UNCHOICEWORTHY


def test_friendship_qualifies_an_otherwise_pleasant_choice() -> None:
	"""Friendship is the greatest external good, but not an absolute prohibition."""
	runner = make_runner()
	friendship_strengthened = decide(
		runner,
		make_case(label="strengthened", **{FRIENDSHIP_EFFECT.key: FriendshipEffect.STRENGTHENS}),
		"spend the evening with friends",
	)
	friendship_weakened = decide(
		runner,
		make_case(label="weakened", **{FRIENDSHIP_EFFECT.key: FriendshipEffect.WEAKENS}),
		"spend the evening on status-seeking alone",
	)
	assert friendship_strengthened is EpicureanMoralValue.CHOICEWORTHY
	assert friendship_weakened is EpicureanMoralValue.NEUTRAL


def test_absent_premise_is_undetermined() -> None:
	runner = make_runner()
	for missing_key in (JUSTICE.key, DETECTION_RISK.key, FEAR_BASIS.key):
		entries = exact_entries()
		del entries[missing_key]
		case = AssessedCase.from_entries("missing_premise", entries, DEFINITIONS)
		decision = runner.run_case("the choice under test", case).decision("epicurean")
		assert decision.status is DecisionStatus.UNDETERMINED
		assert decision.value is None
		assert missing_key in decision.missing


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("Take the modest job.", first).decision("epicurean")
	second_decision = runner.run_case("A different sentence entirely.", second).decision(
		"epicurean"
	)
	assert first_decision == second_decision
	assert first_decision.value is EpicureanMoralValue.CHOICEWORTHY


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(EpicureanMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: EpicureanMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
