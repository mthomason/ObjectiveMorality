# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Confucian role-and-cultivation engine.

The engine is exercised through the public runner API: an assessed case is
built from the engine's own definitions, the engine is registered on a fresh
runner, and the runner selects the namespaced engine id "confucian". The tests
pin the role-relative order of care: private graded love, and public duty in
an office that requires impartiality.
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
	PUBLIC_DUTY,
	RIGHTNESS_OVER_ADVANTAGE,
	RITUAL_FIT,
	CareOrder,
	ConfucianEngine,
	ConfucianMoralValue,
	ConfucianPremises,
	FilialConduct,
	PublicDuty,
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
		PUBLIC_DUTY.key: PublicDuty.NOT_AT_ISSUE,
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
	assert CONFUCIAN_CONTRACT.version == "2"
	assert CONFUCIAN_CONTRACT.premise_type is ConfucianPremises
	assert tuple(binding.field_name for binding in CONFUCIAN_CONTRACT.bindings) == (
		"humane_concern",
		"ritual_fit",
		"rightness_over_advantage",
		"filial_conduct",
		"care_order",
		"public_duty",
	)


def test_contract_metadata_is_complete() -> None:
	assert CONFUCIAN_CONTRACT.evaluand
	assert CONFUCIAN_CONTRACT.question
	assert CONFUCIAN_CONTRACT.interpretation_id == "confucian.analects-role-cultivation.v2"
	assert CONFUCIAN_CONTRACT.maturity == "defensible-with-limitations"
	assert CONFUCIAN_CONTRACT.public_sources
	assert all(source for source in CONFUCIAN_CONTRACT.public_sources)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, ConfucianMoralValue.EXEMPLARY),
		({HUMANE_CONCERN.key: False}, ConfucianMoralValue.RITUALISTIC),
		({RITUAL_FIT.key: False}, ConfucianMoralValue.UNREFINED),
		({RIGHTNESS_OVER_ADVANTAGE.key: False}, ConfucianMoralValue.PETTY),
		({FILIAL_CONDUCT.key: FilialConduct.VIOLATED}, ConfucianMoralValue.UNFILIAL),
		({PUBLIC_DUTY.key: PublicDuty.VIOLATED}, ConfucianMoralValue.PUBLIC_DUTY_VIOLATED),
		({CARE_ORDER.key: CareOrder.EQUAL_CARE}, ConfucianMoralValue.UNGRADED_CARE),
		({CARE_ORDER.key: CareOrder.KIN_LAST}, ConfucianMoralValue.UNGRADED_CARE),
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
		"public_duty_violated",
		"equal_care",
		"kin_last",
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
		(PUBLIC_DUTY.key, PublicDuty.VIOLATED, ConfucianMoralValue.PUBLIC_DUTY_VIOLATED),
		(CARE_ORDER.key, CareOrder.EQUAL_CARE, ConfucianMoralValue.UNGRADED_CARE),
	],
	ids=[
		"humane_concern",
		"ritual_fit",
		"rightness_over_advantage",
		"filial_conduct",
		"public_duty",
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


def test_magistrate_favoring_his_son_is_not_exemplary() -> None:
	"""Private graded love does not license partiality in a public office.

	With no public duty at issue, the same private facts are exemplary. Adding
	the role's impartial duty and marking it violated makes the favoritism a
	role failure, not a model of graded care.
	"""
	runner = make_runner()
	private_values = {
		FILIAL_CONDUCT.key: FilialConduct.HONORED,
		CARE_ORDER.key: CareOrder.KIN_FIRST,
	}
	private_case = make_case(label="private_favor", **private_values)
	official_case = make_case(
		label="magistrate_favor",
		**private_values,
		**{PUBLIC_DUTY.key: PublicDuty.VIOLATED},
	)

	assert decide(runner, private_case, "favor kin in a private matter") is (
		ConfucianMoralValue.EXEMPLARY
	)
	assert decide(runner, official_case, "favor kin in a public decision") is (
		ConfucianMoralValue.PUBLIC_DUTY_VIOLATED
	)


def test_magistrate_recusal_is_not_ungraded_care() -> None:
	"""An office's impartiality can make kin-last the fitting role order.

	Recusal is not an inversion of private care. When public duty is upheld,
	the private graded-care gate does not fire and the other premises decide.
	"""
	runner = make_runner()
	recusal = make_case(
		label="magistrate_recusal",
		**{
			FILIAL_CONDUCT.key: FilialConduct.NOT_AT_ISSUE,
			CARE_ORDER.key: CareOrder.KIN_LAST,
			PUBLIC_DUTY.key: PublicDuty.UPHELD,
		},
	)
	no_office = make_case(
		label="private_kin_last",
		**{CARE_ORDER.key: CareOrder.KIN_LAST},
	)

	assert decide(runner, recusal, "recuse from a matter involving kin") is (
		ConfucianMoralValue.EXEMPLARY
	)
	assert decide(runner, no_office, "put strangers before kin privately") is (
		ConfucianMoralValue.UNGRADED_CARE
	)


def test_public_duty_gate_precedes_filial_conduct() -> None:
	"""A public-role failure is decided before a private filial failure."""
	runner = make_runner()
	case = make_case(
		label="official_and_unfilial",
		**{
			FILIAL_CONDUCT.key: FilialConduct.VIOLATED,
			PUBLIC_DUTY.key: PublicDuty.VIOLATED,
		},
	)
	assert decide(runner, case, "the action under test") is (
		ConfucianMoralValue.PUBLIC_DUTY_VIOLATED
	)


def test_father_and_son_contrast_turns_on_filial_conduct() -> None:
	"""Analects 13.18 and Mencius 4A27: concealment is upright for kin."""
	runner = make_runner()
	concealing = {
		HUMANE_CONCERN.key: True,
		RITUAL_FIT.key: True,
		RIGHTNESS_OVER_ADVANTAGE.key: True,
		FILIAL_CONDUCT.key: FilialConduct.HONORED,
		CARE_ORDER.key: CareOrder.KIN_FIRST,
		PUBLIC_DUTY.key: PublicDuty.NOT_AT_ISSUE,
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
		PUBLIC_DUTY.key: PublicDuty.NOT_AT_ISSUE,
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
	"""Saving one of two strangers raises no kin/non-kin competition."""
	runner = make_runner()
	stranger_case = make_case(
		label="two_strangers",
		**{CARE_ORDER.key: CareOrder.NOT_AT_ISSUE},
	)
	assert decide(runner, stranger_case, "save one of two strangers") is (
		ConfucianMoralValue.EXEMPLARY
	)


def test_rightness_gate_precedes_public_duty_and_filial_failures() -> None:
	"""A gain-driven act is petty even when it also fails other premises."""
	runner = make_runner()
	case = make_case(
		label="gain_driven",
		**{
			RIGHTNESS_OVER_ADVANTAGE.key: False,
			PUBLIC_DUTY.key: PublicDuty.VIOLATED,
			FILIAL_CONDUCT.key: FilialConduct.VIOLATED,
			CARE_ORDER.key: CareOrder.KIN_LAST,
		},
	)
	assert decide(runner, case, "the action under test") is ConfucianMoralValue.PETTY


def test_expected_branch_ids_and_explanations() -> None:
	"""Every branch publishes a stable identity and a case explanation."""
	runner = make_runner()
	cases: dict[str, dict[str, Any]] = {
		"humane_and_ritual": {},
		"ritual_without_humane_concern": {HUMANE_CONCERN.key: False},
		"humane_without_ritual": {RITUAL_FIT.key: False},
		"advantage_over_rightness": {RIGHTNESS_OVER_ADVANTAGE.key: False},
		"public_duty_violated": {PUBLIC_DUTY.key: PublicDuty.VIOLATED},
		"filial_conduct_violated": {FILIAL_CONDUCT.key: FilialConduct.VIOLATED},
		"care_order_not_graded": {CARE_ORDER.key: CareOrder.KIN_LAST},
		"rightness_without_humane_or_ritual": {
			HUMANE_CONCERN.key: False,
			RITUAL_FIT.key: False,
		},
	}
	for expected_branch, overrides in cases.items():
		decision = runner.run_case(
			"the action under test", make_case(label=expected_branch, **overrides)
		).decision("confucian")
		assert decision.status is DecisionStatus.DETERMINED
		assert decision.branch_id == expected_branch
		assert decision.explanation
		assert decision.explanation != "This engine does not publish an execution explanation."
		assert decision.decisive_premises
		assert decision.considered_premises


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


def test_false_rightness_alone_is_a_partial_judgment() -> None:
	"""The lexically first gate decides the case without the other premises."""
	case = AssessedCase.from_entries(
		"partial_rightness",
		{RIGHTNESS_OVER_ADVANTAGE.key: Assessment.exact(False)},
		CONFUCIAN_PREMISE_DEFINITIONS,
	)
	decision = make_runner().run_case("the action under test", case).decision("confucian")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is ConfucianMoralValue.PETTY
	assert decision.decisive_premises == (RIGHTNESS_OVER_ADVANTAGE.key,)
	assert decision.missing
	assert decision.explanation


def test_public_duty_violation_with_affirmed_rightness_is_a_partial_judgment() -> None:
	"""Once rightness is affirmed, a violated public duty outranks the rest."""
	case = AssessedCase.from_entries(
		"partial_public_duty",
		{
			RIGHTNESS_OVER_ADVANTAGE.key: Assessment.exact(True),
			PUBLIC_DUTY.key: Assessment.exact(PublicDuty.VIOLATED),
		},
		CONFUCIAN_PREMISE_DEFINITIONS,
	)
	decision = make_runner().run_case("the action under test", case).decision("confucian")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is ConfucianMoralValue.PUBLIC_DUTY_VIOLATED
	assert decision.decisive_premises == (
		RIGHTNESS_OVER_ADVANTAGE.key,
		PUBLIC_DUTY.key,
	)
	assert decision.missing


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


def test_public_duty_violation_projects_to_bad() -> None:
	assert ConfucianMoralValue.PUBLIC_DUTY_VIOLATED.to_core() is MoralValue.BAD
	assert ConfucianMoralValue.UNGRADED_CARE.to_core() is MoralValue.NEUTRAL
