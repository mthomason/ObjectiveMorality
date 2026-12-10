# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior of the corrected Natural Law engine."""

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
from morals.philosophy.contracts import PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE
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
MINIMIZE_KEY = PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE.key


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		"natural_law.object": ActObject.BASIC_GOOD_ORIENTED,
		"natural_law.intended_end": IntendedEnd.BASIC_GOOD,
		"natural_law.harm_relation": HarmRelation.NONE,
		"natural_law.good_at_stake": GoodAtStake.LIFE_AND_HEALTH,
		"natural_law.proportionate_reason": True,
		MINIMIZE_KEY: False,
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
		(
			{
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
				MINIMIZE_KEY: True,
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
		"avoidable_side_effect",
	],
)
def test_every_verdict_member_is_reachable(
	overrides: dict[str, Any], expected: NaturalLawMoralValue
) -> None:
	assert _value(_entries(**overrides)) is expected


def test_contract_metadata_is_complete() -> None:
	assert NATURAL_LAW_CONTRACT.version == "2"
	assert NATURAL_LAW_CONTRACT.evaluand
	assert NATURAL_LAW_CONTRACT.question
	assert NATURAL_LAW_CONTRACT.interpretation_id == "natural_law.thomistic-practical-reason.v2"
	assert NATURAL_LAW_CONTRACT.maturity == "defensible-with-limitations"
	assert NATURAL_LAW_CONTRACT.public_sources
	assert all(source for source in NATURAL_LAW_CONTRACT.public_sources)


def test_the_minimize_premise_is_the_shared_definition() -> None:
	"""The local key migrated to the shared less-harmful-alternative fact."""
	assert MINIMIZE_KEY == "shared.less_harmful_alternative_available"
	bound = NATURAL_LAW_CONTRACT.bindings[-1].definition
	assert bound is PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE
	assert bound.owner == "shared"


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


def test_double_effect_proportionality_is_not_applied_to_instrumental_goods() -> None:
	"""The correction: property and convenience are not protected by double effect.

	The same disproportion and avoidability that disorder a basic-good side
	effect do not engage the double-effect conditions for a merely instrumental
	loss. The object and end branches have already cleared the act.
	"""
	instrumental_side_effect = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
				"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
				"natural_law.proportionate_reason": False,
				MINIMIZE_KEY: True,
			}
		)
	)
	instrumental_means = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.MEANS,
				"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
				"natural_law.proportionate_reason": False,
				MINIMIZE_KEY: True,
			}
		)
	)
	basic_good_side_effect = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
				"natural_law.good_at_stake": GoodAtStake.LIFE_AND_HEALTH,
				"natural_law.proportionate_reason": False,
			}
		)
	)

	assert instrumental_side_effect is NaturalLawMoralValue.ORDINATE
	assert instrumental_means is NaturalLawMoralValue.ORDINATE
	assert basic_good_side_effect is NaturalLawMoralValue.DISORDERED_CIRCUMSTANCES


def test_an_avoidable_side_effect_is_disordered() -> None:
	"""A proportionate basic-good harm is forbidden when a less harmful option existed."""
	value = _value(
		_entries(
			**{
				"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
				"natural_law.proportionate_reason": True,
				MINIMIZE_KEY: True,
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


def test_expected_branch_ids_and_explanations() -> None:
	"""Every branch publishes a stable identity and a case explanation."""
	cases: dict[str, dict[str, Any]] = {
		"object_privation": {
			"natural_law.object": ActObject.PRIVATION_OF_BASIC_GOOD,
		},
		"intended_end_privation": {
			"natural_law.intended_end": IntendedEnd.PRIVATION_OF_BASIC_GOOD,
		},
		"indifferent_act": {
			"natural_law.object": ActObject.INDIFFERENT,
			"natural_law.intended_end": IntendedEnd.INDIFFERENT,
			"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
		},
		"ordered_act_without_foreseen_harm": {},
		"instrumental_loss_outside_double_effect": {
			"natural_law.harm_relation": HarmRelation.MEANS,
			"natural_law.good_at_stake": GoodAtStake.INSTRUMENTAL_ONLY,
		},
		"basic_good_as_means": {"natural_law.harm_relation": HarmRelation.MEANS},
		"disproportionate_side_effect": {
			"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
			"natural_law.proportionate_reason": False,
		},
		"avoidable_side_effect": {
			"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
			MINIMIZE_KEY: True,
		},
		"proportionate_unavoidable_side_effect": {
			"natural_law.harm_relation": HarmRelation.SIDE_EFFECT,
		},
	}
	for expected_branch, overrides in cases.items():
		decision = _run(_entries(**overrides))
		assert decision.status is DecisionStatus.DETERMINED
		assert decision.branch_id == expected_branch
		assert decision.explanation
		assert decision.explanation != "This engine does not publish an execution explanation."
		assert decision.decisive_premises
		assert decision.considered_premises


def test_a_missing_required_premise_is_undetermined() -> None:
	"""Absence is unknown, not a default: the rule must not substitute a value."""
	entries = _entries(**{"natural_law.harm_relation": HarmRelation.SIDE_EFFECT})
	del entries["natural_law.proportionate_reason"]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "natural_law.proportionate_reason" in decision.missing


def test_a_disordered_object_alone_is_a_partial_judgment() -> None:
	"""The act's species decides the case without the other five premises."""
	case = AssessedCase.from_entries(
		"partial_object",
		{"natural_law.object": Assessment.exact(ActObject.PRIVATION_OF_BASIC_GOOD)},
		DEFINITIONS,
	)
	runner = MoralEngineRunner()
	runner.register_engine("Natural Law", NaturalLawEngine())
	runner.select(["natural_law"])
	decision = runner.run_case("the action", case).decision("natural_law")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is NaturalLawMoralValue.DISORDERED_OBJECT
	assert decision.decisive_premises == ("natural_law.object",)
	assert decision.missing
	assert decision.explanation


def test_a_disordered_end_with_a_known_ordered_object_is_a_partial_judgment() -> None:
	"""With the object cleared, the intended end decides without circumstances."""
	case = AssessedCase.from_entries(
		"partial_end",
		{
			"natural_law.object": Assessment.exact(ActObject.BASIC_GOOD_ORIENTED),
			"natural_law.intended_end": Assessment.exact(IntendedEnd.PRIVATION_OF_BASIC_GOOD),
		},
		DEFINITIONS,
	)
	runner = MoralEngineRunner()
	runner.register_engine("Natural Law", NaturalLawEngine())
	runner.select(["natural_law"])
	decision = runner.run_case("the action", case).decision("natural_law")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is NaturalLawMoralValue.DISORDERED_INTENTION
	assert decision.decisive_premises == (
		"natural_law.object",
		"natural_law.intended_end",
	)


def test_a_disordered_end_without_the_object_is_not_a_partial_judgment() -> None:
	"""The object branch could still come first, so the end alone is not decisive."""
	case = AssessedCase.from_entries(
		"partial_end_without_object",
		{"natural_law.intended_end": Assessment.exact(IntendedEnd.PRIVATION_OF_BASIC_GOOD)},
		DEFINITIONS,
	)
	runner = MoralEngineRunner()
	runner.register_engine("Natural Law", NaturalLawEngine())
	runner.select(["natural_law"])
	decision = runner.run_case("the action", case).decision("natural_law")

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.partial_basis is False
	assert decision.value is None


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
