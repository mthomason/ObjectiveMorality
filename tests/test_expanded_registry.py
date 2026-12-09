# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The expanded 0.8 registry composes the classic eight and the new tradition."""

from morals import (
	BUDDHIST_CONTRACT,
	DEFAULT_ENGINE_IDS,
	DEFAULT_ENGINE_REGISTRY,
	EXPANDED_DISPLAY_NAMES,
	EXPANDED_ENGINE_IDS,
	EXPANDED_ENGINE_REGISTRY,
	AssessedCase,
	Assessment,
	BuddhistBrahmavihara,
	BuddhistIntention,
	BuddhistMentalRoot,
	BuddhistMoralValue,
	BuddhistPreceptRelation,
	expanded_runner,
)


def test_expanded_registry_keeps_the_classic_eight_and_adds_the_new_engine() -> None:
	assert (
		EXPANDED_ENGINE_REGISTRY[: len(DEFAULT_ENGINE_REGISTRY)]
		== DEFAULT_ENGINE_REGISTRY
	)
	assert EXPANDED_ENGINE_IDS[: len(DEFAULT_ENGINE_IDS)] == DEFAULT_ENGINE_IDS
	assert "buddhist" in EXPANDED_ENGINE_IDS
	assert "Buddhist" in EXPANDED_DISPLAY_NAMES


def test_expanded_runner_composes_the_whole_profile() -> None:
	runner = expanded_runner()
	assert runner.selected_engine_ids == EXPANDED_ENGINE_IDS
	assert "buddhist.intention" in {
		premise.definition.key for premise in runner.profile.premises
	}


def test_buddhist_evaluates_through_the_expanded_profile() -> None:
	case = AssessedCase.from_entries(
		"expanded_buddhist",
		{
			"buddhist.intention": Assessment.exact(BuddhistIntention.NON_HARMFUL),
			"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.NONE),
			"buddhist.likely_harm": Assessment.exact(False),
			"buddhist.precept_relation": Assessment.exact(
				BuddhistPreceptRelation.NOT_COVERED
			),
			"buddhist.brahmavihara": Assessment.exact(BuddhistBrahmavihara.COMPASSION),
		},
		BUDDHIST_CONTRACT.may_read,
	)
	runner = expanded_runner(select=["buddhist"])
	result = runner.run_case("returned a lost wallet", case)
	decision = result.decision("buddhist")
	assert decision.value is BuddhistMoralValue.SKILLFUL
