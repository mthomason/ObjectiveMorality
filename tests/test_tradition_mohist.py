#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Mohist engine's verdict table, premise roles, and presentation invariance."""

import ast
import inspect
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
from morals.philosophy.traditions.mohist import (
	MOHIST_AGGRESSIVE_WAR,
	MOHIST_CONTRACT,
	MOHIST_EMPIRICAL_EVIDENCE,
	MOHIST_NET_BENEFIT_TO_ALL,
	MOHIST_SAGE_KING_PRECEDENT,
	MOHIST_SCOPE_OF_CARE,
	MohistCareScope,
	MohistEngine,
	MohistMoralValue,
	MohistStandardFinding,
)

DEFINITIONS = (
	MOHIST_NET_BENEFIT_TO_ALL,
	MOHIST_SCOPE_OF_CARE,
	MOHIST_AGGRESSIVE_WAR,
	MOHIST_SAGE_KING_PRECEDENT,
	MOHIST_EMPIRICAL_EVIDENCE,
)

BASE_VALUES: dict[str, Any] = {
	MOHIST_NET_BENEFIT_TO_ALL.key: 10,
	MOHIST_SCOPE_OF_CARE.key: MohistCareScope.INCLUSIVE,
	MOHIST_AGGRESSIVE_WAR.key: False,
	MOHIST_SAGE_KING_PRECEDENT.key: MohistStandardFinding.SUPPORTS,
	MOHIST_EMPIRICAL_EVIDENCE.key: MohistStandardFinding.SUPPORTS,
}

VERDICT_CASES: tuple[tuple[dict[str, Any], MohistMoralValue], ...] = (
	({}, MohistMoralValue.RIGHT),
	(
		{MOHIST_SCOPE_OF_CARE.key: MohistCareScope.GRADED},
		MohistMoralValue.PARTIAL_CARE,
	),
	(
		{MOHIST_SAGE_KING_PRECEDENT.key: MohistStandardFinding.OPPOSES},
		MohistMoralValue.UNESTABLISHED,
	),
	(
		{MOHIST_EMPIRICAL_EVIDENCE.key: MohistStandardFinding.OPPOSES},
		MohistMoralValue.UNESTABLISHED,
	),
	({MOHIST_NET_BENEFIT_TO_ALL.key: 0}, MohistMoralValue.NO_BENEFIT),
	({MOHIST_NET_BENEFIT_TO_ALL.key: -1}, MohistMoralValue.HARMFUL),
	(
		{MOHIST_SCOPE_OF_CARE.key: MohistCareScope.EXCLUSIONARY},
		MohistMoralValue.EXCLUSIONARY,
	),
	({MOHIST_AGGRESSIVE_WAR.key: True}, MohistMoralValue.AGGRESSIVE_WAR),
)


def _case(label: str, **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the base values plus one changed premise."""
	values = dict(BASE_VALUES)
	values.update(overrides)
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	return AssessedCase.from_entries(label, entries, DEFINITIONS)


def _decision(case: AssessedCase, action: str = "the action") -> EngineDecision:
	"""Register this engine on a fresh runner and decide the case."""
	runner = MoralEngineRunner()
	runner.register_engine("Mohist", MohistEngine())
	runner.select(["mohist"])
	return runner.run_case(action, case).decision("mohist")


@pytest.mark.parametrize("overrides,expected", VERDICT_CASES)  # type: ignore[untyped-decorator]
def test_every_reachable_verdict(overrides: dict[str, Any], expected: MohistMoralValue) -> None:
	"""Each branch of the rule returns the verdict it declares."""
	decision = _decision(_case("verdict_case", **overrides))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is expected


def test_the_verdict_cases_reach_every_declared_member() -> None:
	"""No declared verdict member is unreachable by the tested branches."""
	assert {expected for _overrides, expected in VERDICT_CASES} == set(MohistMoralValue)


def test_inclusive_care_contrasts_with_graded_and_exclusionary_care() -> None:
	"""Changing only the scope of care changes the Mohist verdict."""
	inclusive = _decision(_case("inclusive"))
	graded = _decision(_case("graded", **{MOHIST_SCOPE_OF_CARE.key: MohistCareScope.GRADED}))
	exclusionary = _decision(
		_case("exclusionary", **{MOHIST_SCOPE_OF_CARE.key: MohistCareScope.EXCLUSIONARY})
	)

	assert inclusive.value is MohistMoralValue.RIGHT
	assert graded.value is MohistMoralValue.PARTIAL_CARE
	assert exclusionary.value is MohistMoralValue.EXCLUSIONARY


def test_graded_care_is_partial_under_the_declared_inclusive_care_reading() -> None:
	"""The Canons allow graded treatment; this engine still marks it partial.

	The later Mohist Canons distinguish equal care from equal treatment and
	permit practice to begin from what is close. This first-pass engine
	implements the early essays' inclusive-care ideal and therefore returns
	PARTIAL_CARE for GRADED. The test pins that declared interpretive choice.
	"""
	decision = _decision(
		_case(
			"graded_with_supporting_standards",
			**{MOHIST_SCOPE_OF_CARE.key: MohistCareScope.GRADED},
		)
	)

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is MohistMoralValue.PARTIAL_CARE
	verdict = decision.value
	assert verdict is not None
	assert verdict.to_core() is MoralValue.NEUTRAL
	assert "graded care" in verdict.moral_quality()


def test_a_first_standard_opposition_blocks_a_positive_benefit_claim() -> None:
	"""The first two standards have a veto; silence does not."""
	precedent_opposes = _decision(
		_case(
			"precedent_opposes",
			**{MOHIST_SAGE_KING_PRECEDENT.key: MohistStandardFinding.OPPOSES},
		)
	)
	evidence_opposes = _decision(
		_case(
			"evidence_opposes",
			**{MOHIST_EMPIRICAL_EVIDENCE.key: MohistStandardFinding.OPPOSES},
		)
	)

	assert precedent_opposes.value is MohistMoralValue.UNESTABLISHED
	assert evidence_opposes.value is MohistMoralValue.UNESTABLISHED


def test_aggressive_war_is_wrong_even_with_a_large_expected_benefit() -> None:
	"""The anti-aggression constraint is not traded against the benefit sum."""
	decision = _decision(
		_case(
			"aggression",
			**{
				MOHIST_NET_BENEFIT_TO_ALL.key: 1000,
				MOHIST_AGGRESSIVE_WAR.key: True,
			},
		)
	)
	assert decision.value is MohistMoralValue.AGGRESSIVE_WAR


def test_a_positive_estimate_contradicted_by_evidence_is_unestablished() -> None:
	"""The second standard can defeat a favorable benefit estimate."""
	decision = _decision(
		_case(
			"contradicted",
			**{MOHIST_EMPIRICAL_EVIDENCE.key: MohistStandardFinding.OPPOSES},
		)
	)
	assert decision.value is MohistMoralValue.UNESTABLISHED


def test_silent_standards_do_not_block_a_beneficial_inclusive_action() -> None:
	"""Silence is not opposition; the benefit standard can carry the case."""
	decision = _decision(
		_case(
			"silent",
			**{
				MOHIST_SAGE_KING_PRECEDENT.key: MohistStandardFinding.SILENT,
				MOHIST_EMPIRICAL_EVIDENCE.key: MohistStandardFinding.SILENT,
			},
		)
	)
	assert decision.value is MohistMoralValue.RIGHT


def test_an_absent_premise_leaves_the_engine_undetermined() -> None:
	"""A missing required premise is unknown, not a default value."""
	values = dict(BASE_VALUES)
	del values[MOHIST_EMPIRICAL_EVIDENCE.key]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("missing_evidence", entries, DEFINITIONS)

	decision = _decision(case)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == (MOHIST_EMPIRICAL_EVIDENCE.key,)


def test_presentation_does_not_change_the_verdict() -> None:
	"""The rule reads its premises, not the case label or action prose."""
	first = _decision(
		_case("first_presentation"),
		action="A ruler diverts a river to irrigate the fields of every village.",
	)
	second = _decision(
		_case("second_presentation"),
		action="The same facts, retold in a different narrative voice.",
	)

	assert first.status is DecisionStatus.DETERMINED
	assert second.status is DecisionStatus.DETERMINED
	assert first.value is second.value


def test_the_contract_declares_only_namespaced_mohist_premises() -> None:
	"""The engine's declared vocabulary is the Mohist namespaced one."""
	assert tuple(binding.definition.key for binding in MOHIST_CONTRACT.bindings) == (
		MOHIST_NET_BENEFIT_TO_ALL.key,
		MOHIST_SCOPE_OF_CARE.key,
		MOHIST_AGGRESSIVE_WAR.key,
		MOHIST_SAGE_KING_PRECEDENT.key,
		MOHIST_EMPIRICAL_EVIDENCE.key,
	)
	assert all(key.startswith("mohist.") for key in MOHIST_CONTRACT.to_dict()["may_read"])


def test_the_rule_reads_every_declared_premise() -> None:
	"""Every bound field appears in the rule's source."""
	tree = ast.parse(inspect.getsource(MohistEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in MOHIST_CONTRACT.bindings}
	assert reads == declared
