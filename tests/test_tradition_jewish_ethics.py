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
	assert JEWISH_ETHICS_CONTRACT.version == "2"
	assert JEWISH_ETHICS_CONTRACT.premise_type is MaimonideanPremises
	assert tuple(binding.field_name for binding in JEWISH_ETHICS_CONTRACT.bindings) == (
		"social_welfare",
		"intellectual_perfection",
		"commandment",
		"detail_only",
	)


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
	assert body_against_soul.to_core() is MoralValue.NEUTRAL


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
