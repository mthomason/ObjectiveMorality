# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected institutional Rawlsian engine."""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
)
from morals.philosophy.traditions.rawlsian import (
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	RawlsianInstitutionalVerdict,
	RawlsianJusticeAsFairnessEngine,
)

CONTRACT = RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT
DEFINITIONS = tuple(binding.definition for binding in CONTRACT.bindings)
REGISTRATION = EngineRegistration(
	CONTRACT,
	"morals.philosophy.traditions.rawlsian:RawlsianJusticeAsFairnessEngine",
	RawlsianJusticeAsFairnessEngine,
	canonical=True,
)

DEFAULT_VALUES: dict[str, Any] = {
	"rawlsian.basic_structure": True,
	"rawlsian.equal_basic_liberties": True,
	"rawlsian.fair_equality_of_opportunity": True,
	"rawlsian.least_advantaged_position": 16,
	"rawlsian.best_alternative_least_advantaged_position": 15,
}

PREMISE_KEY_BY_FIELD = {binding.field_name: binding.definition.key for binding in CONTRACT.bindings}


def _case(
	label: str = "assessed institution",
	**overrides: Any,
) -> AssessedCase:
	values = dict(DEFAULT_VALUES)
	for field_name, value in overrides.items():
		values[PREMISE_KEY_BY_FIELD[field_name]] = value
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	return AssessedCase.from_entries(label, entries, DEFINITIONS)


def _decision(case: AssessedCase, action: str = "assessed institution") -> EngineDecision:
	runner = MoralEngineRunner(registrations=[REGISTRATION])
	return runner.run_case(action, case).decision(CONTRACT.engine_id)


def test_just_basic_structure_reaches_the_just_verdict() -> None:
	decision = _decision(_case())
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE


def test_unequal_basic_liberties_are_unjust_even_with_the_best_distribution() -> None:
	decision = _decision(
		_case(
			equal_basic_liberties=False,
			least_advantaged_position=99,
			best_alternative_least_advantaged_position=0,
		)
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE


def test_unfair_opportunity_is_unjust_even_with_the_best_distribution() -> None:
	decision = _decision(
		_case(
			fair_equality_of_opportunity=False,
			least_advantaged_position=99,
			best_alternative_least_advantaged_position=0,
		)
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"least_advantaged_position, best_alternative, expected",
	[
		(12, 15, RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE),
		(15, 15, RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE),
		(16, 15, RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE),
	],
)
def test_the_worst_off_position_controls_the_difference_principle(
	least_advantaged_position: int,
	best_alternative: int,
	expected: RawlsianInstitutionalVerdict,
) -> None:
	decision = _decision(
		_case(
			least_advantaged_position=least_advantaged_position,
			best_alternative_least_advantaged_position=best_alternative,
		)
	)
	assert decision.value is expected


def test_an_object_outside_the_basic_structure_gets_an_explicit_scope_verdict() -> None:
	decision = _decision(_case(basic_structure=False))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.OUTSIDE_BASIC_STRUCTURE


def test_an_individual_act_is_marked_inapplicable_rather_than_judged() -> None:
	case = AssessedCase.from_entries(
		"individual act",
		{
			"rawlsian.basic_structure": Assessment.inapplicable(
				"an individual action is not a basic-structure institution"
			)
		},
		DEFINITIONS,
	)
	decision = _decision(case, action="tell a lie")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "rawlsian.basic_structure" in decision.inapplicable
	assert "rawlsian.least_advantaged_position" in decision.missing


def test_an_absent_institutional_premise_leaves_the_decision_undetermined() -> None:
	values = dict(DEFAULT_VALUES)
	del values["rawlsian.fair_equality_of_opportunity"]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("partial institution", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "rawlsian.fair_equality_of_opportunity" in decision.missing


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"changed_key, changed_value, expected",
	[
		("basic_structure", False, RawlsianInstitutionalVerdict.OUTSIDE_BASIC_STRUCTURE),
		(
			"equal_basic_liberties",
			False,
			RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE,
		),
		(
			"fair_equality_of_opportunity",
			False,
			RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE,
		),
		(
			"least_advantaged_position",
			10,
			RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE,
		),
		(
			"best_alternative_least_advantaged_position",
			20,
			RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE,
		),
	],
)
def test_each_declared_premise_can_change_the_verdict(
	changed_key: str,
	changed_value: Any,
	expected: RawlsianInstitutionalVerdict,
) -> None:
	assert _decision(_case()).value is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE
	decision = _decision(_case(**{changed_key: changed_value}))
	assert decision.value is expected


def test_all_verdict_members_are_reachable() -> None:
	reachable = {
		_decision(_case()).value,
		_decision(_case(equal_basic_liberties=False)).value,
		_decision(_case(basic_structure=False)).value,
	}
	assert reachable == set(RawlsianInstitutionalVerdict)


def test_presentation_does_not_change_the_institutional_verdict() -> None:
	first_entries = {key: Assessment.exact(value) for key, value in DEFAULT_VALUES.items()}
	second_values = dict(reversed(list(DEFAULT_VALUES.items())))
	second_entries = {key: Assessment.exact(value) for key, value in second_values.items()}
	first = _decision(
		AssessedCase.from_entries("first label", first_entries, DEFINITIONS),
		action="policy one",
	)
	second = _decision(
		AssessedCase.from_entries("second label", second_entries, DEFINITIONS),
		action="a different description of the same institution",
	)
	assert first.value is second.value is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE


def test_negative_primary_goods_indices_are_rejected() -> None:
	with pytest.raises(ValueError, match="least_advantaged_position"):
		_case(least_advantaged_position=-1)
