# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior of the first-pass Jewish (Maimonidean) engine.

The engine is not yet exported from the package root; the coordinator adds the
registration. Until then this test imports the module directly and exercises it
through the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	JudgmentStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.jewish_ethics import (
	COMMANDMENT,
	COMMANDMENT_CLASS,
	DETAIL_ONLY,
	INTELLECTUAL_PERFECTION,
	JEWISH_ETHICS_CONTRACT,
	SOCIAL_WELFARE,
	CommandmentClass,
	CommandmentStatus,
	MaimonideanEngine,
	MaimonideanMoralValue,
	MaimonideanPremises,
	PerfectionEffect,
)

DEFINITIONS = tuple(binding.definition for binding in JEWISH_ETHICS_CONTRACT.bindings)


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		SOCIAL_WELFARE.key: PerfectionEffect.PROMOTES,
		INTELLECTUAL_PERFECTION.key: PerfectionEffect.PROMOTES,
		COMMANDMENT.key: CommandmentStatus.PERMITTED,
		DETAIL_ONLY.key: False,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "jewish_ethics_case",
	action: str = "a described action",
) -> EngineDecision:
	"""Run one assessed case through a runner with only this engine selected."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner()
	runner.select(["jewish_ethics"])
	return runner.run_case(action, case).decision("jewish_ethics")


def _value(entries: dict[str, Assessment]) -> MaimonideanMoralValue:
	"""Return the determined verdict, failing when the case is undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, MaimonideanMoralValue)
	return decision.value


def test_contract_declares_the_identity_and_binding_order() -> None:
	assert JEWISH_ETHICS_CONTRACT.engine_id == "jewish_ethics"
	assert JEWISH_ETHICS_CONTRACT.display_name == "Jewish (Maimonidean)"
	assert JEWISH_ETHICS_CONTRACT.version == "3"
	assert JEWISH_ETHICS_CONTRACT.premise_type is MaimonideanPremises
	assert tuple(binding.field_name for binding in JEWISH_ETHICS_CONTRACT.bindings) == (
		"social_welfare",
		"intellectual_perfection",
		"commandment",
		"detail_only",
	)


def test_contract_metadata_is_complete_and_public() -> None:
	assert JEWISH_ETHICS_CONTRACT.evaluand
	assert JEWISH_ETHICS_CONTRACT.question
	assert JEWISH_ETHICS_CONTRACT.interpretation_id == "maimonides.twofold-perfection.v3"
	assert JEWISH_ETHICS_CONTRACT.maturity == "defensible-with-limitations"
	assert len(JEWISH_ETHICS_CONTRACT.public_sources) >= 3
	for source in JEWISH_ETHICS_CONTRACT.public_sources:
		assert source.strip()
		assert "/Users/" not in source
		assert ".md" not in source


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, MaimonideanMoralValue.BODY_AND_SOUL),
		(
			{INTELLECTUAL_PERFECTION.key: PerfectionEffect.NEUTRAL},
			MaimonideanMoralValue.BODY_ONLY,
		),
		(
			{SOCIAL_WELFARE.key: PerfectionEffect.NEUTRAL},
			MaimonideanMoralValue.SOUL_ONLY,
		),
		(
			{INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS},
			MaimonideanMoralValue.BODY_AGAINST_SOUL,
		),
		(
			{SOCIAL_WELFARE.key: PerfectionEffect.HARMS},
			MaimonideanMoralValue.SOUL_AGAINST_BODY,
		),
		(
			{
				SOCIAL_WELFARE.key: PerfectionEffect.NEUTRAL,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.NEUTRAL,
			},
			MaimonideanMoralValue.NEITHER,
		),
		(
			{
				SOCIAL_WELFARE.key: PerfectionEffect.HARMS,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.NEUTRAL,
			},
			MaimonideanMoralValue.HARMFUL,
		),
		(
			{
				COMMANDMENT.key: CommandmentStatus.COMMANDED,
				DETAIL_ONLY.key: True,
			},
			MaimonideanMoralValue.CONVENTIONAL_DETAIL,
		),
		(
			{COMMANDMENT.key: CommandmentStatus.FORBIDDEN},
			MaimonideanMoralValue.VIOLATES_PROHIBITION,
		),
		(
			{
				COMMANDMENT.key: CommandmentStatus.COMMANDED,
				SOCIAL_WELFARE.key: PerfectionEffect.HARMS,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS,
			},
			MaimonideanMoralValue.CONFLICT,
		),
		(
			{SOCIAL_WELFARE.key: PerfectionEffect.UNKNOWN},
			MaimonideanMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"body_and_soul",
		"body_only",
		"soul_only",
		"body_against_soul",
		"soul_against_body",
		"neither",
		"harmful",
		"conventional_detail",
		"violates_prohibition",
		"commanded_but_harmful",
		"unknown_premise_undetermined",
	],
)
def test_every_verdict_member_is_reachable(
	overrides: dict[str, Any], expected: MaimonideanMoralValue
) -> None:
	assert _value(_entries(**overrides)) is expected


def test_a_known_prohibition_defeats_the_perfection_calculus() -> None:
	"""The law/ethics contrast: a perfection gain does not override a known prohibition."""
	permitted = _value(_entries(**{COMMANDMENT.key: CommandmentStatus.PERMITTED}))
	forbidden = _value(_entries(**{COMMANDMENT.key: CommandmentStatus.FORBIDDEN}))

	assert permitted is MaimonideanMoralValue.BODY_AND_SOUL
	assert forbidden is MaimonideanMoralValue.VIOLATES_PROHIBITION


def test_a_known_prohibition_is_decisive_even_with_unknown_perfections() -> None:
	"""The deontic defeater is checked before the perfection profile is needed."""
	value = _value(
		_entries(
			**{
				SOCIAL_WELFARE.key: PerfectionEffect.UNKNOWN,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.UNKNOWN,
				COMMANDMENT.key: CommandmentStatus.FORBIDDEN,
			}
		)
	)

	assert value is MaimonideanMoralValue.VIOLATES_PROHIBITION


def test_harm_without_promotion_is_not_reported_as_neutral() -> None:
	"""NEITHER is for an unchanged act; a harm to either end is HARMFUL."""
	harmful = _value(
		_entries(
			**{
				SOCIAL_WELFARE.key: PerfectionEffect.HARMS,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.NEUTRAL,
			}
		)
	)
	neither = _value(
		_entries(
			**{
				SOCIAL_WELFARE.key: PerfectionEffect.NEUTRAL,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.NEUTRAL,
			}
		)
	)

	assert harmful is MaimonideanMoralValue.HARMFUL
	assert neither is MaimonideanMoralValue.NEITHER
	assert harmful.to_core() is MoralValue.BAD
	assert neither.to_core() is MoralValue.NEUTRAL


def test_the_twofold_perfection_profile_turns_on_one_premise() -> None:
	"""Body and soul are reported separately; the engine does not collapse them."""
	body_with_neutral_soul = _value(
		_entries(**{INTELLECTUAL_PERFECTION.key: PerfectionEffect.NEUTRAL})
	)
	body_against_soul = _value(_entries(**{INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS}))

	assert body_with_neutral_soul is MaimonideanMoralValue.BODY_ONLY
	assert body_against_soul is MaimonideanMoralValue.BODY_AGAINST_SOUL
	assert body_with_neutral_soul.to_core() is MoralValue.GOOD
	assert body_against_soul.to_core() is MoralValue.BAD


def test_the_soul_rank_is_encoded_in_the_projection() -> None:
	"""Guide III.27 ranks the soul superior; the two conflicts are not symmetric."""
	body_against_soul = _value(_entries(**{INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS}))
	soul_against_body = _value(_entries(**{SOCIAL_WELFARE.key: PerfectionEffect.HARMS}))
	assert body_against_soul is MaimonideanMoralValue.BODY_AGAINST_SOUL
	assert soul_against_body is MaimonideanMoralValue.SOUL_AGAINST_BODY
	assert body_against_soul.to_core() is MoralValue.BAD
	assert soul_against_body.to_core() is MoralValue.GOOD


def test_the_rank_is_reported_in_the_quality_descriptions() -> None:
	body_against_soul = MaimonideanMoralValue.BODY_AGAINST_SOUL.moral_quality().lower()
	soul_against_body = MaimonideanMoralValue.SOUL_AGAINST_BODY.moral_quality().lower()
	assert "superior" in body_against_soul
	assert "inferior" in body_against_soul
	assert "superior" in soul_against_body
	assert "inferior" in soul_against_body
	assert "guide iii.27" in body_against_soul


def test_a_commanded_act_that_harms_a_perfection_is_a_conflict() -> None:
	"""The critic's case: COMMANDED plus both perfections HARMS is not HARMFUL/BAD."""
	decision = _run(
		_entries(
			**{
				COMMANDMENT.key: CommandmentStatus.COMMANDED,
				SOCIAL_WELFARE.key: PerfectionEffect.HARMS,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS,
			}
		)
	)
	assert decision.value is MaimonideanMoralValue.CONFLICT
	assert decision.branch_id == "commanded_act_harms_a_perfection"
	assert "contradict" in (decision.explanation or "")
	assert decision.value.to_core() is MoralValue.NEUTRAL


def test_class_level_detail_does_not_ignore_reported_harm() -> None:
	"""detail_only explains the detail; it cannot erase a reported harm."""
	decision = _run(
		_entries(
			**{
				COMMANDMENT.key: CommandmentStatus.COMMANDED,
				DETAIL_ONLY.key: True,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS,
			}
		)
	)
	assert decision.value is MaimonideanMoralValue.CONFLICT
	assert "cannot ignore" in (decision.explanation or "")


def test_a_known_prohibition_is_an_explicit_resolution_not_a_conflict() -> None:
	decision = _run(
		_entries(
			**{
				COMMANDMENT.key: CommandmentStatus.FORBIDDEN,
				SOCIAL_WELFARE.key: PerfectionEffect.PROMOTES,
				INTELLECTUAL_PERFECTION.key: PerfectionEffect.PROMOTES,
			}
		)
	)
	assert decision.value is MaimonideanMoralValue.VIOLATES_PROHIBITION
	assert decision.branch_id == "known_prohibition"


def test_the_class_detail_distinction_changes_the_verdict() -> None:
	"""Maimonides' class/detail distinction is not a permission or an optional act."""
	class_level_detail = _value(
		_entries(
			**{
				COMMANDMENT.key: CommandmentStatus.COMMANDED,
				DETAIL_ONLY.key: True,
			}
		)
	)
	detail_with_own_reason = _value(
		_entries(
			**{
				COMMANDMENT.key: CommandmentStatus.COMMANDED,
				DETAIL_ONLY.key: False,
			}
		)
	)

	assert class_level_detail is MaimonideanMoralValue.CONVENTIONAL_DETAIL
	assert detail_with_own_reason is MaimonideanMoralValue.BODY_AND_SOUL


def test_the_verdict_inert_commandment_class_is_not_bound() -> None:
	"""The mishpat/chok class is taxonomy; the contract no longer declares a dead input."""
	assert COMMANDMENT_CLASS.key == "maimonides.commandment_class"
	assert COMMANDMENT_CLASS.version == "2"
	assert CommandmentClass.CHOK.name == "CHOK"
	assert COMMANDMENT_CLASS.key not in {
		binding.definition.key for binding in JEWISH_ETHICS_CONTRACT.bindings
	}


def test_an_unknown_assessment_is_undetermined_not_neither() -> None:
	"""A missing assessment is not a neutral assessment."""
	decision = _run(_entries(**{INTELLECTUAL_PERFECTION.key: PerfectionEffect.UNKNOWN}))

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is not MaimonideanMoralValue.NEITHER
	assert decision.value is MaimonideanMoralValue.UNDETERMINED


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	"""Absence is unknown, not a default: the runner reports the missing premise."""
	entries = _entries()
	del entries[COMMANDMENT.key]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert COMMANDMENT.key in decision.missing


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	"""The label, action text, and entry order are not premises."""
	entries = _entries(**{INTELLECTUAL_PERFECTION.key: PerfectionEffect.HARMS})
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
	for member in MaimonideanMoralValue:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()


def test_the_conflict_verdict_reports_its_judgment_status() -> None:
	assert MaimonideanMoralValue.CONFLICT.judgment_status() is JudgmentStatus.CONFLICT
	assert MaimonideanMoralValue.CONFLICT.to_core() is MoralValue.NEUTRAL


def test_the_assessment_explains_the_commanded_harm_conflict() -> None:
	engine = MaimonideanEngine()
	assessment = engine.assess_case(
		"a commanded act that damages both ends",
		MaimonideanPremises(
			social_welfare=PerfectionEffect.HARMS,
			intellectual_perfection=PerfectionEffect.HARMS,
			commandment=CommandmentStatus.COMMANDED,
			detail_only=False,
		),
	)
	assert assessment.verdict is MaimonideanMoralValue.CONFLICT
	assert assessment.branch_id == "commanded_act_harms_a_perfection"
	assert "COMMANDED" in assessment.explanation
	assert "HARMS" in assessment.explanation
	assert "contradict" in assessment.explanation
	assert assessment.decisive_premises == (
		COMMANDMENT.key,
		SOCIAL_WELFARE.key,
		INTELLECTUAL_PERFECTION.key,
	)
	assert DETAIL_ONLY.key in assessment.considered_premises
	assert "III.27" in assessment.sources[0]
	assert assessment.limitations


def test_assessment_explanations_are_case_specific() -> None:
	engine = MaimonideanEngine()
	body_and_soul = engine.assess_case(
		"act",
		MaimonideanPremises(
			social_welfare=PerfectionEffect.PROMOTES,
			intellectual_perfection=PerfectionEffect.PROMOTES,
			commandment=CommandmentStatus.PERMITTED,
			detail_only=False,
		),
	)
	soul_only = engine.assess_case(
		"act",
		MaimonideanPremises(
			social_welfare=PerfectionEffect.NEUTRAL,
			intellectual_perfection=PerfectionEffect.PROMOTES,
			commandment=CommandmentStatus.PERMITTED,
			detail_only=False,
		),
	)
	assert body_and_soul.branch_id == "body_and_soul_promoted"
	assert "both" in body_and_soul.explanation.lower()
	assert soul_only.branch_id == "soul_only_promoted"
	assert "superior" in soul_only.explanation.lower()
	assert body_and_soul.explanation != soul_only.explanation


def test_a_known_prohibition_subset_returns_a_partial_basis_decision() -> None:
	entries = {COMMANDMENT.key: Assessment.exact(CommandmentStatus.FORBIDDEN)}
	case = AssessedCase.from_entries("partial_prohibition", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["jewish_ethics"])
	decision = runner.run_case("act", case).decision("jewish_ethics")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is MaimonideanMoralValue.VIOLATES_PROHIBITION
	assert decision.partial_basis is True
	assert decision.branch_id == "known_prohibition_sufficient_subset"
	assert SOCIAL_WELFARE.key in decision.missing
	assert COMMANDMENT.key not in decision.missing


def test_a_commanded_harm_subset_returns_a_partial_conflict() -> None:
	entries = {
		COMMANDMENT.key: Assessment.exact(CommandmentStatus.COMMANDED),
		SOCIAL_WELFARE.key: Assessment.exact(PerfectionEffect.HARMS),
		INTELLECTUAL_PERFECTION.key: Assessment.exact(PerfectionEffect.NEUTRAL),
	}
	case = AssessedCase.from_entries("partial_conflict", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["jewish_ethics"])
	decision = runner.run_case("act", case).decision("jewish_ethics")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is MaimonideanMoralValue.CONFLICT
	assert decision.partial_basis is True
	assert decision.branch_id == "commanded_act_harms_a_perfection_sufficient_subset"


def test_a_commanded_harm_subset_with_an_unknown_perfection_is_undetermined() -> None:
	"""The missing effect could be UNKNOWN, which preempts the conflict branch."""
	entries = {
		COMMANDMENT.key: Assessment.exact(CommandmentStatus.COMMANDED),
		SOCIAL_WELFARE.key: Assessment.exact(PerfectionEffect.HARMS),
	}
	case = AssessedCase.from_entries("partial_conflict_missing", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["jewish_ethics"])
	decision = runner.run_case("act", case).decision("jewish_ethics")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert INTELLECTUAL_PERFECTION.key in decision.missing
