# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior of the first-pass Natural Law engine."""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.natural_law import (
	NATURAL_LAW_CONTRACT,
	ActObject,
	GoodAtStake,
	HarmRelation,
	IntendedEnd,
	NaturalLawEngine,
	NaturalLawMoralValue,
)

DEFINITIONS = tuple(binding.definition for binding in NATURAL_LAW_CONTRACT.bindings)


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		"natural_law.object": ActObject.BASIC_GOOD_ORIENTED,
		"natural_law.intended_end": IntendedEnd.BASIC_GOOD,
		"natural_law.harm_relation": HarmRelation.NONE,
		"natural_law.good_at_stake": GoodAtStake.LIFE_AND_HEALTH,
		"natural_law.proportionate_reason": True,
		"natural_law.less_harmful_alternative_available": False,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "natural_law_case",
	action: str = "a described action",
) -> EngineDecision:
	"""Run one assessed case through the registered Natural Law engine."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner()
	runner.register_engine("Natural Law", NaturalLawEngine())
	runner.select(["natural_law"])
	return runner.run_case(action, case).decision("natural_law")


def _value(entries: dict[str, Assessment]) -> NaturalLawMoralValue:
	"""Return the determined verdict, failing when the case is undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, NaturalLawMoralValue)
	return decision.value


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, NaturalLawMoralValue.ORDINATE),
		(
			{
				"natural_law.object": ActObject.INDIFFERENT,
				"natural_law.intended_end": IntendedEnd.INDIFFERENT,
				"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
			},
			NaturalLawMoralValue.INDIFFERENT,
		),
		(
			{"natural_law.harm_relation": HarmRelation.SIDE_EFFECT},
			NaturalLawMoralValue.LICIT_SIDE_EFFECT,
		),
		(
			{
				"natural_law.object": ActObject.PRIVATION_OF_BASIC_GOOD,
				"natural_law.harm_relation": HarmRelation.MEANS,
			},
			NaturalLawMoralValue.DISORDERED_OBJECT,
		),
		(
			{"natural_law.intended_end": IntendedEnd.PRIVATION_OF_BASIC_GOOD},
			NaturalLawMoralValue.DISORDERED_INTENTION,
		),
		(
			{"natural_law.harm_relation": HarmRelation.MEANS},
			NaturalLawMoralValue.DISORDERED_MEANS,
		),
		(
			{
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
				"natural_law.proportionate_reason": False,
			},
			NaturalLawMoralValue.DISORDERED_CIRCUMSTANCES,
		),
	],
	ids=[
		"ordinate",
		"indifferent",
		"licit_side_effect",
		"disordered_object",
		"disordered_intention",
		"disordered_means",
		"disproportionate_side_effect",
	],
)
def test_every_verdict_member_is_reachable(
	overrides: dict[str, Any], expected: NaturalLawMoralValue
) -> None:
	assert _value(_entries(**overrides)) is expected


def test_an_indifferent_description_with_a_basic_good_at_stake_is_ordinate() -> None:
	"""Indifference requires no basic good at stake, not only a thin description."""
	value = _value(
		_entries(
			**{
				"natural_law.object": ActObject.INDIFFERENT,
				"natural_law.intended_end": IntendedEnd.INDIFFERENT,
				"natural_law.good_at_stake": GoodAtStake.LIFE_AND_HEALTH,
			}
		)
	)

	assert value is NaturalLawMoralValue.ORDINATE


def test_means_and_side_effect_contrast_for_the_same_basic_good_harm() -> None:
	"""The same harm is forbidden as a means and permitted as a side effect."""
	as_means = _value(_entries(**{"natural_law.harm_relation": HarmRelation.MEANS}))
	as_side_effect = _value(_entries(**{"natural_law.harm_relation": HarmRelation.SIDE_EFFECT}))

	assert as_means is NaturalLawMoralValue.DISORDERED_MEANS
	assert as_side_effect is NaturalLawMoralValue.LICIT_SIDE_EFFECT


def test_object_disorder_overrides_a_good_end_and_proportionate_reason() -> None:
	"""An intrinsically disordered object is not rescued by its consequences."""
	value = _value(
		_entries(
			**{
				"natural_law.object": ActObject.PRIVATION_OF_BASIC_GOOD,
				"natural_law.harm_relation": HarmRelation.MEANS,
				"natural_law.proportionate_reason": True,
			}
		)
	)

	assert value is NaturalLawMoralValue.DISORDERED_OBJECT


def test_a_disordered_end_is_reached_without_a_basic_good_means() -> None:
	"""An evil further end disorders the act even when the harm is a side effect."""
	value = _value(
		_entries(
			**{
				"natural_law.intended_end": IntendedEnd.PRIVATION_OF_BASIC_GOOD,
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
			}
		)
	)

	assert value is NaturalLawMoralValue.DISORDERED_INTENTION


def test_a_basic_good_at_stake_distinguishes_basic_from_instrumental_means() -> None:
	"""Using an instrumental good as a means can be ordered; a basic good cannot."""
	basic_good_means = _value(_entries(**{"natural_law.harm_relation": HarmRelation.MEANS}))
	instrumental_means = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.MEANS,
				"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
			}
		)
	)

	assert basic_good_means is NaturalLawMoralValue.DISORDERED_MEANS
	assert instrumental_means is NaturalLawMoralValue.ORDINATE


def test_an_avoidable_side_effect_is_disordered() -> None:
	"""A proportionate harm is still forbidden when a less harmful option existed."""
	value = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
				"natural_law.proportionate_reason": True,
				"natural_law.less_harmful_alternative_available": True,
			}
		)
	)

	assert value is NaturalLawMoralValue.DISORDERED_CIRCUMSTANCES


def test_a_permitted_side_effect_projects_as_neutral_not_good() -> None:
	"""LICIT_SIDE_EFFECT is permission, not positive moral commendation."""
	value = _value(_entries(**{"natural_law.harm_relation": HarmRelation.SIDE_EFFECT}))

	assert value is NaturalLawMoralValue.LICIT_SIDE_EFFECT
	assert value.to_core() is MoralValue.NEUTRAL
	assert "permitted, not required" in value.moral_quality()
	assert NaturalLawMoralValue.ORDINATE.to_core() is MoralValue.GOOD


def test_the_post_classical_minimization_condition_applies_to_foreseen_harm() -> None:
	"""The minimize-harm premise is not restricted to side effects.

	It is a post-classical condition, so the rule applies it to any foreseen
	harm, including an instrumental loss used as a means.
	"""
	avoidable = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.MEANS,
				"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
				"natural_law.less_harmful_alternative_available": True,
			}
		)
	)
	unavoidable = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.MEANS,
				"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
				"natural_law.less_harmful_alternative_available": False,
			}
		)
	)

	assert avoidable is NaturalLawMoralValue.DISORDERED_CIRCUMSTANCES
	assert unavoidable is NaturalLawMoralValue.ORDINATE


def test_a_missing_required_premise_is_undetermined() -> None:
	"""Absence is unknown, not a default: the rule must not substitute a value."""
	entries = _entries(**{"natural_law.harm_relation": HarmRelation.SIDE_EFFECT})
	del entries["natural_law.proportionate_reason"]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "natural_law.proportionate_reason" in decision.missing


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	"""The label, action text, and entry order are not premises."""
	entries = _entries(**{"natural_law.harm_relation": HarmRelation.SIDE_EFFECT})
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


def test_every_verdict_member_has_a_core_mapping_and_quality() -> None:
	for member in NaturalLawMoralValue:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()
