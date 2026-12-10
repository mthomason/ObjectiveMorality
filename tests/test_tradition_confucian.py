# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Confucian role-and-cultivation engine.

The engine is not yet exported from the package root; the coordinator adds
the registration. Until then this test imports the module directly and
exercises it through the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.confucian import (
	CARE_ORDER,
	CONFUCIAN_CONTRACT,
	CONFUCIAN_PREMISE_DEFINITIONS,
	FILIAL_CONDUCT,
	HUMANE_CONCERN,
	RIGHTNESS_OVER_ADVANTAGE,
	RITUAL_FIT,
	CareOrder,
	ConfucianEngine,
	ConfucianMoralValue,
	ConfucianPremises,
	FilialConduct,
)


def make_runner() -> MoralEngineRunner:
	"""Register the engine on its own runner and select it."""
	runner = MoralEngineRunner()
	runner.register_engine("Confucian", ConfucianEngine())
	runner.select(["confucian"])
	return runner


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete exemplary baseline, then apply overrides."""
	values: dict[str, object] = {
		HUMANE_CONCERN.key: True,
		RITUAL_FIT.key: True,
		RIGHTNESS_OVER_ADVANTAGE.key: True,
		FILIAL_CONDUCT.key: FilialConduct.NOT_AT_ISSUE,
		CARE_ORDER.key: CareOrder.KIN_FIRST,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "confucian_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(
		label,
		exact_entries(**overrides),
		CONFUCIAN_PREMISE_DEFINITIONS,
	)


def decide(runner: MoralEngineRunner, case: AssessedCase, action: str) -> ConfucianMoralValue:
	"""Run one case and return the determined Confucian verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("confucian")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, ConfucianMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert CONFUCIAN_CONTRACT.engine_id == "confucian"
	assert CONFUCIAN_CONTRACT.display_name == "Confucian"
	assert CONFUCIAN_CONTRACT.premise_type is ConfucianPremises
	assert tuple(binding.field_name for binding in CONFUCIAN_CONTRACT.bindings) == (
		"humane_concern",
		"ritual_fit",
		"rightness_over_advantage",
		"filial_conduct",
		"care_order",
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, ConfucianMoralValue.EXEMPLARY),
		({HUMANE_CONCERN.key: False}, ConfucianMoralValue.RITUALISTIC),
		({RITUAL_FIT.key: False}, ConfucianMoralValue.UNREFINED),
		({RIGHTNESS_OVER_ADVANTAGE.key: False}, ConfucianMoralValue.PETTY),
		({FILIAL_CONDUCT.key: FilialConduct.VIOLATED}, ConfucianMoralValue.UNFILIAL),
		({CARE_ORDER.key: CareOrder.EQUAL_CARE}, ConfucianMoralValue.UNGRADED_CARE),
		({CARE_ORDER.key: CareOrder.NOT_AT_ISSUE}, ConfucianMoralValue.EXEMPLARY),
		(
			{HUMANE_CONCERN.key: False, RITUAL_FIT.key: False},
			ConfucianMoralValue.UNFORMED,
		),
	],
	ids=[
		"exemplary",
		"ritualistic",
		"unrefined",
		"petty",
		"unfilial",
		"ungraded_care",
		"no_care_conflict",
		"unformed",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: ConfucianMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the action under test")
	assert verdict is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("premise_key", "changed_value", "expected"),
	[
		(HUMANE_CONCERN.key, False, ConfucianMoralValue.RITUALISTIC),
		(RITUAL_FIT.key, False, ConfucianMoralValue.UNREFINED),
		(RIGHTNESS_OVER_ADVANTAGE.key, False, ConfucianMoralValue.PETTY),
		(FILIAL_CONDUCT.key, FilialConduct.VIOLATED, ConfucianMoralValue.UNFILIAL),
		(CARE_ORDER.key, CareOrder.EQUAL_CARE, ConfucianMoralValue.UNGRADED_CARE),
	],
	ids=[
		"humane_concern",
		"ritual_fit",
		"rightness_over_advantage",
		"filial_conduct",
		"care_order",
	],
)
def test_the_rule_reads_each_declared_premise(
	premise_key: str,
	changed_value: Any,
	expected: ConfucianMoralValue,
) -> None:
	"""Changing one premise from the exemplary baseline changes the verdict."""
	runner = make_runner()
	baseline = decide(runner, make_case(label="baseline"), "the action under test")
	assert baseline is ConfucianMoralValue.EXEMPLARY

	changed = decide(
		runner,
		make_case(label="changed", **{premise_key: changed_value}),
		"the action under test",
	)
	assert changed is expected


def test_father_and_son_contrast_turns_on_filial_conduct() -> None:
	"""Analects 13.18 and Mencius 4A27: concealment is upright for kin."""
	runner = make_runner()
	concealing = {
		HUMANE_CONCERN.key: True,
		RITUAL_FIT.key: True,
		RIGHTNESS_OVER_ADVANTAGE.key: True,
		FILIAL_CONDUCT.key: FilialConduct.HONORED,
		CARE_ORDER.key: CareOrder.KIN_FIRST,
	}
	reporting = dict(concealing)
	reporting[FILIAL_CONDUCT.key] = FilialConduct.VIOLATED
	reporting[CARE_ORDER.key] = CareOrder.KIN_LAST

	assert decide(runner, make_case(label="conceal", **concealing), "conceal") is (
		ConfucianMoralValue.EXEMPLARY
	)
	assert decide(runner, make_case(label="report", **reporting), "report") is (
		ConfucianMoralValue.UNFILIAL
	)


def test_graded_love_contrast_turns_on_the_order_of_care() -> None:
	"""Mencius 3A5, 7A45, and 7B31: care is graded, then extended."""
	runner = make_runner()
	graded = {
		HUMANE_CONCERN.key: True,
		RITUAL_FIT.key: True,
		RIGHTNESS_OVER_ADVANTAGE.key: True,
		FILIAL_CONDUCT.key: FilialConduct.NOT_AT_ISSUE,
		CARE_ORDER.key: CareOrder.KIN_FIRST,
	}
	impartial = dict(graded)
	impartial[CARE_ORDER.key] = CareOrder.EQUAL_CARE

	assert decide(runner, make_case(label="graded", **graded), "care for kin") is (
		ConfucianMoralValue.EXEMPLARY
	)
	assert decide(runner, make_case(label="impartial", **impartial), "equal care") is (
		ConfucianMoralValue.UNGRADED_CARE
	)


def test_no_kin_conflict_is_not_a_care_failure() -> None:
	"""Saving one of two strangers raises no kin/non-kin competition.

	The old enum forced the case author to choose KIN_FIRST or accept
	UNGRADED_CARE. NOT_AT_ISSUE records that the order of care is not at
	issue, so equal concern for two strangers is not penalized.
	"""
	runner = make_runner()
	stranger_case = make_case(
		label="two_strangers",
		**{CARE_ORDER.key: CareOrder.NOT_AT_ISSUE},
	)
	assert decide(runner, stranger_case, "save one of two strangers") is (
		ConfucianMoralValue.EXEMPLARY
	)


def test_kin_first_is_required_only_when_kin_and_non_kin_compete() -> None:
	"""Under genuine competition, equal care and kin-last both fall short."""
	runner = make_runner()
	kin_first = make_case(label="kin_first", **{CARE_ORDER.key: CareOrder.KIN_FIRST})
	equal_care = make_case(label="equal_care", **{CARE_ORDER.key: CareOrder.EQUAL_CARE})
	kin_last = make_case(label="kin_last", **{CARE_ORDER.key: CareOrder.KIN_LAST})

	assert decide(runner, kin_first, "care for kin before strangers") is (
		ConfucianMoralValue.EXEMPLARY
	)
	equal_verdict = decide(runner, equal_care, "care equally for kin and strangers")
	kin_last_verdict = decide(runner, kin_last, "care for strangers before kin")
	assert equal_verdict is ConfucianMoralValue.UNGRADED_CARE
	assert kin_last_verdict is ConfucianMoralValue.UNGRADED_CARE
	assert equal_verdict.to_core() is MoralValue.NEUTRAL


def test_rightness_gate_precedes_filial_and_care_failures() -> None:
	"""A gain-driven act is petty even when it also fails other premises."""
	runner = make_runner()
	case = make_case(
		label="gain_driven",
		**{
			RIGHTNESS_OVER_ADVANTAGE.key: False,
			FILIAL_CONDUCT.key: FilialConduct.VIOLATED,
			CARE_ORDER.key: CareOrder.KIN_LAST,
		},
	)
	assert decide(runner, case, "the action under test") is ConfucianMoralValue.PETTY


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[CARE_ORDER.key]
	case = AssessedCase.from_entries(
		"missing_care_order",
		entries,
		CONFUCIAN_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the action under test", case)
	decision = result.decision("confucian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert CARE_ORDER.key in decision.missing


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("The agent returned the lost wallet.", first).decision(
		"confucian"
	)
	second_decision = runner.run_case("A different sentence entirely.", second).decision(
		"confucian"
	)
	assert first_decision == second_decision
	assert first_decision.value is ConfucianMoralValue.EXEMPLARY


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(ConfucianMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(value: ConfucianMoralValue) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
