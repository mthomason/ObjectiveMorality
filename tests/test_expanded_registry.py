# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The expanded 0.8 registry composes the classic eight and the new tradition."""

from morals import (
	BUDDHIST_CONTRACT,
	DEFAULT_ENGINE_IDS,
	EXPANDED_DISPLAY_NAMES,
	EXPANDED_ENGINE_IDS,
	EXPANDED_ENGINE_REGISTRY,
	AssessedCase,
	Assessment,
	BuddhistActIntention,
	BuddhistIntention,
	BuddhistMentalRoot,
	BuddhistMoralValue,
	BuddhistPreceptRelation,
	CorrectedKantianEngine,
	RawlsianJusticeAsFairnessEngine,
	expanded_runner,
)


def test_expanded_registry_keeps_the_classic_order_and_binds_corrected_rules() -> None:
	assert EXPANDED_ENGINE_IDS[:7] == DEFAULT_ENGINE_IDS[:7]
	assert EXPANDED_ENGINE_IDS[7] == "rawlsian"
	kantian = EXPANDED_ENGINE_REGISTRY[0]
	assert kantian.contract.engine_id == "kantian"
	assert kantian.contract.version == "2"
	assert kantian.engine_factory is CorrectedKantianEngine
	rawlsian = EXPANDED_ENGINE_REGISTRY[7]
	assert rawlsian.engine_factory is RawlsianJusticeAsFairnessEngine
	for engine_id in ("buddhist", "confucian", "mohist", "natural_law", "stoic", "ubuntu"):
		assert engine_id in EXPANDED_ENGINE_IDS
	for display_name in (
		"Buddhist",
		"Confucian",
		"Mohist",
		"Natural Law",
		"Stoic",
		"Ubuntu",
	):
		assert display_name in EXPANDED_DISPLAY_NAMES


def test_expanded_runner_composes_the_whole_profile() -> None:
	runner = expanded_runner()
	assert runner.selected_engine_ids == EXPANDED_ENGINE_IDS
	keys = {premise.definition.key for premise in runner.profile.premises}
	assert "buddhist.intention" in keys
	assert "confucian.humane_concern" in keys
	assert "mohist.net_benefit_to_all" in keys
	assert "stoic.value_judgment" in keys
	assert "ubuntu.shared_identity_effect" in keys
	assert "kantian.maxim_fails_conception" in keys
	assert "natural_law.object" in keys
	assert "rawlsian.equal_basic_liberties" in keys
	assert "rawlsian.least_advantaged_position" in keys
	assert len(EXPANDED_ENGINE_IDS) == 28


def test_buddhist_evaluates_through_the_expanded_profile() -> None:
	case = AssessedCase.from_entries(
		"expanded_buddhist",
		{
			"buddhist.intention": Assessment.exact(BuddhistIntention.NON_HARMFUL),
			"buddhist.act_intention": Assessment.exact(BuddhistActIntention.NO_HARM),
			"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.NONE),
			"buddhist.likely_harm": Assessment.exact(False),
			"buddhist.precept_relation": Assessment.exact(BuddhistPreceptRelation.NOT_COVERED),
		},
		BUDDHIST_CONTRACT.may_read,
	)
	runner = expanded_runner(select=["buddhist"])
	result = runner.run_case("returned a lost wallet", case)
	decision = result.decision("buddhist")
	assert decision.value is BuddhistMoralValue.SKILLFUL
