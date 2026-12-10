# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Ubuntu engine's declared relational reading."""

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.ubuntu import (
	FLOURISHING_EFFECT,
	GOODWILL_EFFECT,
	PERSONS_RECOGNIZED,
	SHARED_IDENTITY_EFFECT,
	UBUNTU_CONTRACT,
	FlourishingEffect,
	RelationshipEffect,
	UbuntuEngine,
	UbuntuMoralValue,
)

DEFINITIONS = (
	SHARED_IDENTITY_EFFECT,
	GOODWILL_EFFECT,
	PERSONS_RECOGNIZED,
	FLOURISHING_EFFECT,
)


def _decision(
	label: str,
	*,
	shared_identity_effect: RelationshipEffect,
	goodwill_effect: RelationshipEffect,
	persons_recognized: bool,
	flourishing_effect: FlourishingEffect,
) -> EngineDecision:
	"""Evaluate one fully assessed case through a runner with only Ubuntu selected."""
	case = AssessedCase.from_entries(
		label,
		{
			SHARED_IDENTITY_EFFECT.key: Assessment.exact(shared_identity_effect),
			GOODWILL_EFFECT.key: Assessment.exact(goodwill_effect),
			PERSONS_RECOGNIZED.key: Assessment.exact(persons_recognized),
			FLOURISHING_EFFECT.key: Assessment.exact(flourishing_effect),
		},
		DEFINITIONS,
	)
	runner = MoralEngineRunner()
	runner.register_engine("Ubuntu", UbuntuEngine())
	runner.select(["ubuntu"])
	return runner.run_case(label, case).decision("ubuntu")


def _verdict(
	label: str,
	*,
	shared_identity_effect: RelationshipEffect,
	goodwill_effect: RelationshipEffect,
	persons_recognized: bool,
	flourishing_effect: FlourishingEffect,
) -> UbuntuMoralValue:
	"""Return the determined Ubuntu verdict for one assessed case."""
	decision = _decision(
		label,
		shared_identity_effect=shared_identity_effect,
		goodwill_effect=goodwill_effect,
		persons_recognized=persons_recognized,
		flourishing_effect=flourishing_effect,
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, UbuntuMoralValue)
	return decision.value


def test_contract_metadata_is_complete() -> None:
	assert UBUNTU_CONTRACT.version == "1"
	assert UBUNTU_CONTRACT.evaluand
	assert UBUNTU_CONTRACT.question
	assert UBUNTU_CONTRACT.interpretation_id == "ubuntu.metz-relational-harmony.v1"
	assert UBUNTU_CONTRACT.maturity == "defensible-with-limitations"
	assert UBUNTU_CONTRACT.public_sources
	assert all(source for source in UBUNTU_CONTRACT.public_sources)


def test_every_reachable_verdict_member() -> None:
	assert (
		_verdict(
			"harvest_help",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.SUPPORTS,
		)
		is UbuntuMoralValue.HARMONIOUS
	)
	assert (
		_verdict(
			"anonymous_aid",
			shared_identity_effect=RelationshipEffect.PRESERVES,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.PRESERVES,
		)
		is UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY
	)
	assert (
		_verdict(
			"club_loyalty",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.PRESERVES,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.PRESERVES,
		)
		is UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL
	)
	assert (
		_verdict(
			"costly_ritual",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.HARMS,
		)
		is UbuntuMoralValue.COSTLY_HARMONY
	)
	assert (
		_verdict(
			"harm_without_bond",
			shared_identity_effect=RelationshipEffect.PRESERVES,
			goodwill_effect=RelationshipEffect.PRESERVES,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.HARMS,
		)
		is UbuntuMoralValue.HARMS_FLOURISHING
	)
	assert (
		_verdict(
			"exclusion",
			shared_identity_effect=RelationshipEffect.WEAKENS,
			goodwill_effect=RelationshipEffect.PRESERVES,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.PRESERVES,
		)
		is UbuntuMoralValue.DISCORDANT
	)
	assert (
		_verdict(
			"scapegoating",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=False,
			flourishing_effect=FlourishingEffect.SUPPORTS,
		)
		is UbuntuMoralValue.VIOLATES_RECOGNITION
	)
	assert (
		_verdict(
			"private_meal",
			shared_identity_effect=RelationshipEffect.PRESERVES,
			goodwill_effect=RelationshipEffect.PRESERVES,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.PRESERVES,
		)
		is UbuntuMoralValue.RELATIONALLY_IDLE
	)


def test_harmony_and_discord_contrast_on_one_premise() -> None:
	harmony = _verdict(
		"neighbour_harvest",
		shared_identity_effect=RelationshipEffect.STRENGTHENS,
		goodwill_effect=RelationshipEffect.STRENGTHENS,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.SUPPORTS,
	)
	discord = _verdict(
		"neighbour_harvest",
		shared_identity_effect=RelationshipEffect.STRENGTHENS,
		goodwill_effect=RelationshipEffect.WEAKENS,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.SUPPORTS,
	)
	assert harmony is UbuntuMoralValue.HARMONIOUS
	assert discord is UbuntuMoralValue.DISCORDANT
	assert harmony.to_core() is MoralValue.GOOD
	assert discord.to_core() is MoralValue.BAD


def test_goodwill_outranks_identity_without_it() -> None:
	goodwill_alone = _verdict(
		"anonymous_aid",
		shared_identity_effect=RelationshipEffect.PRESERVES,
		goodwill_effect=RelationshipEffect.STRENGTHENS,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.PRESERVES,
	)
	identity_alone = _verdict(
		"club_loyalty",
		shared_identity_effect=RelationshipEffect.STRENGTHENS,
		goodwill_effect=RelationshipEffect.PRESERVES,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.PRESERVES,
	)
	assert goodwill_alone is UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY
	assert identity_alone is UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL
	assert goodwill_alone.to_core() is MoralValue.GOOD
	assert identity_alone.to_core() is MoralValue.NEUTRAL


def test_recognition_constraint_overrides_a_relational_gain() -> None:
	verdict = _verdict(
		"exclusionary_solidarity",
		shared_identity_effect=RelationshipEffect.STRENGTHENS,
		goodwill_effect=RelationshipEffect.STRENGTHENS,
		persons_recognized=False,
		flourishing_effect=FlourishingEffect.SUPPORTS,
	)
	assert verdict is UbuntuMoralValue.VIOLATES_RECOGNITION
	assert verdict.to_core() is MoralValue.BAD


def test_material_harm_is_reported_without_a_strengthened_bond() -> None:
	"""Harm with no relational change is not relational idleness.

	The previous rule checked flourishing only when a bond strengthened, so
	HARMS with both relationship components PRESERVES fell through to
	RELATIONALLY_IDLE and its quality said the action neither promotes nor
	damages. The symmetric check reports the material harm.
	"""
	harmful = _verdict(
		"harm_without_bond",
		shared_identity_effect=RelationshipEffect.PRESERVES,
		goodwill_effect=RelationshipEffect.PRESERVES,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.HARMS,
	)
	costly = _verdict(
		"harm_with_strengthened_bond",
		shared_identity_effect=RelationshipEffect.STRENGTHENS,
		goodwill_effect=RelationshipEffect.STRENGTHENS,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.HARMS,
	)

	assert harmful is UbuntuMoralValue.HARMS_FLOURISHING
	assert costly is UbuntuMoralValue.COSTLY_HARMONY
	assert harmful.to_core() is MoralValue.BAD
	assert "flourishing" in harmful.moral_quality()
	assert "neither promotes nor damages" not in harmful.moral_quality()


def test_each_declared_premise_changes_the_verdict() -> None:
	assert (
		_verdict(
			"identity_changed",
			shared_identity_effect=RelationshipEffect.PRESERVES,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.SUPPORTS,
		)
		is UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY
	)
	assert (
		_verdict(
			"goodwill_changed",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.PRESERVES,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.SUPPORTS,
		)
		is UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL
	)
	assert (
		_verdict(
			"recognition_changed",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=False,
			flourishing_effect=FlourishingEffect.SUPPORTS,
		)
		is UbuntuMoralValue.VIOLATES_RECOGNITION
	)
	assert (
		_verdict(
			"flourishing_changed",
			shared_identity_effect=RelationshipEffect.STRENGTHENS,
			goodwill_effect=RelationshipEffect.STRENGTHENS,
			persons_recognized=True,
			flourishing_effect=FlourishingEffect.HARMS,
		)
		is UbuntuMoralValue.COSTLY_HARMONY
	)


def test_absent_premise_is_undetermined() -> None:
	case = AssessedCase.from_entries(
		"flourishing_unknown",
		{
			SHARED_IDENTITY_EFFECT.key: Assessment.exact(RelationshipEffect.STRENGTHENS),
			GOODWILL_EFFECT.key: Assessment.exact(RelationshipEffect.STRENGTHENS),
			PERSONS_RECOGNIZED.key: Assessment.exact(True),
		},
		DEFINITIONS,
	)
	runner = MoralEngineRunner()
	runner.register_engine("Ubuntu", UbuntuEngine())
	runner.select(["ubuntu"])
	decision = runner.run_case("flourishing_unknown", case).decision("ubuntu")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ("ubuntu.flourishing_effect",)


def test_expected_branch_ids_and_explanations() -> None:
	"""Every branch publishes a stable identity and a case explanation."""
	cases: tuple[tuple[str, EngineDecision], ...] = (
		(
			"recognition_violated",
			_decision(
				"recognition_violated",
				shared_identity_effect=RelationshipEffect.STRENGTHENS,
				goodwill_effect=RelationshipEffect.STRENGTHENS,
				persons_recognized=False,
				flourishing_effect=FlourishingEffect.SUPPORTS,
			),
		),
		(
			"relationship_component_weakens",
			_decision(
				"relationship_component_weakens",
				shared_identity_effect=RelationshipEffect.WEAKENS,
				goodwill_effect=RelationshipEffect.PRESERVES,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.PRESERVES,
			),
		),
		(
			"strengthened_bond_with_harm",
			_decision(
				"strengthened_bond_with_harm",
				shared_identity_effect=RelationshipEffect.STRENGTHENS,
				goodwill_effect=RelationshipEffect.STRENGTHENS,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.HARMS,
			),
		),
		(
			"material_harm_without_strengthened_bond",
			_decision(
				"material_harm_without_strengthened_bond",
				shared_identity_effect=RelationshipEffect.PRESERVES,
				goodwill_effect=RelationshipEffect.PRESERVES,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.HARMS,
			),
		),
		(
			"identity_and_goodwill_strengthen",
			_decision(
				"identity_and_goodwill_strengthen",
				shared_identity_effect=RelationshipEffect.STRENGTHENS,
				goodwill_effect=RelationshipEffect.STRENGTHENS,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.SUPPORTS,
			),
		),
		(
			"goodwill_strengthens_without_identity",
			_decision(
				"goodwill_strengthens_without_identity",
				shared_identity_effect=RelationshipEffect.PRESERVES,
				goodwill_effect=RelationshipEffect.STRENGTHENS,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.PRESERVES,
			),
		),
		(
			"identity_strengthens_without_goodwill",
			_decision(
				"identity_strengthens_without_goodwill",
				shared_identity_effect=RelationshipEffect.STRENGTHENS,
				goodwill_effect=RelationshipEffect.PRESERVES,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.PRESERVES,
			),
		),
		(
			"no_relational_change",
			_decision(
				"no_relational_change",
				shared_identity_effect=RelationshipEffect.PRESERVES,
				goodwill_effect=RelationshipEffect.PRESERVES,
				persons_recognized=True,
				flourishing_effect=FlourishingEffect.PRESERVES,
			),
		),
	)
	for expected_branch, decision in cases:
		assert decision.status is DecisionStatus.DETERMINED
		assert decision.branch_id == expected_branch
		assert decision.explanation
		assert decision.explanation != "This engine does not publish an execution explanation."
		assert decision.decisive_premises
		assert decision.considered_premises


def test_the_projection_asymmetry_is_explicitly_sourced() -> None:
	"""Both partial-harmony branches cite Metz's comparative ranking.

	The GOOD / NEUTRAL asymmetry is not an unsourced invention: Metz argues
	that good-will without identity is more valuable than the converse. The
	verdicts keep the ranking and the assessments state its limits.
	"""
	goodwill_alone = _decision(
		"anonymous_aid",
		shared_identity_effect=RelationshipEffect.PRESERVES,
		goodwill_effect=RelationshipEffect.STRENGTHENS,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.PRESERVES,
	)
	identity_alone = _decision(
		"club_loyalty",
		shared_identity_effect=RelationshipEffect.STRENGTHENS,
		goodwill_effect=RelationshipEffect.PRESERVES,
		persons_recognized=True,
		flourishing_effect=FlourishingEffect.PRESERVES,
	)

	assert goodwill_alone.value is UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY
	assert identity_alone.value is UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL
	assert any("pp. 114-115" in source for source in goodwill_alone.sources)
	assert any("pp. 114-115" in source for source in identity_alone.sources)
	assert any("comparative" in text for text in goodwill_alone.limitations)
	assert any("ranks good-will above" in text for text in identity_alone.limitations)


def test_denied_recognition_alone_is_a_partial_judgment() -> None:
	"""The side constraint decides the case without the other three premises."""
	case = AssessedCase.from_entries(
		"partial_recognition",
		{PERSONS_RECOGNIZED.key: Assessment.exact(False)},
		DEFINITIONS,
	)
	runner = MoralEngineRunner()
	runner.register_engine("Ubuntu", UbuntuEngine())
	runner.select(["ubuntu"])
	decision = runner.run_case("the action", case).decision("ubuntu")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is UbuntuMoralValue.VIOLATES_RECOGNITION
	assert decision.decisive_premises == (PERSONS_RECOGNIZED.key,)
	assert decision.missing
	assert decision.explanation


def test_presentation_invariance() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Ubuntu", UbuntuEngine())
	runner.select(["ubuntu"])
	first = AssessedCase.from_entries(
		"harvest_help",
		{
			SHARED_IDENTITY_EFFECT.key: Assessment.exact(RelationshipEffect.STRENGTHENS),
			GOODWILL_EFFECT.key: Assessment.exact(RelationshipEffect.STRENGTHENS),
			PERSONS_RECOGNIZED.key: Assessment.exact(True),
			FLOURISHING_EFFECT.key: Assessment.exact(FlourishingEffect.SUPPORTS),
		},
		DEFINITIONS,
	)
	reordered = AssessedCase.from_entries(
		"same_case_different_label",
		{
			FLOURISHING_EFFECT.key: Assessment.exact(FlourishingEffect.SUPPORTS),
			PERSONS_RECOGNIZED.key: Assessment.exact(True),
			GOODWILL_EFFECT.key: Assessment.exact(RelationshipEffect.STRENGTHENS),
			SHARED_IDENTITY_EFFECT.key: Assessment.exact(RelationshipEffect.STRENGTHENS),
		},
		DEFINITIONS,
	)
	first_decision = runner.run_case("We harvested together.", first).decision("ubuntu")
	second_decision = runner.run_case(
		"An entirely different sentence describes the same assessed action.",
		reordered,
	).decision("ubuntu")
	assert first_decision.value is UbuntuMoralValue.HARMONIOUS
	assert second_decision.value is first_decision.value
	assert second_decision.value is not None
	assert second_decision.value.to_core() is first_decision.value.to_core()
