# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected institutional Rawlsian engine."""

from typing import Any

import pytest

from morals import (
	PREMISE_NET_UTILITY,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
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
	"rawlsian.equal_basic_liberties": True,
	"rawlsian.fair_equality_of_opportunity": True,
	"rawlsian.least_advantaged_position": 16,
	"rawlsian.best_alternative_least_advantaged_position": 15,
}

PREMISE_KEY_BY_FIELD = {binding.field_name: binding.definition.key for binding in CONTRACT.bindings}
SCOPE_REASON = "an individual action is not a basic-structure institution"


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


def test_an_out_of_scope_object_is_inapplicable_without_institutional_values() -> None:
	case = AssessedCase.from_entries(
		"individual act",
		{
			"rawlsian.equal_basic_liberties": Assessment.inapplicable(SCOPE_REASON),
			"rawlsian.fair_equality_of_opportunity": Assessment.inapplicable(SCOPE_REASON),
			"rawlsian.least_advantaged_position": Assessment.inapplicable(SCOPE_REASON),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.inapplicable(
				SCOPE_REASON
			),
		},
		DEFINITIONS,
	)
	decision = _decision(case, action="tell a lie")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ()
	assert decision.constrained == ()
	assert set(decision.inapplicable) == set(DEFAULT_VALUES)


def test_a_single_scope_marker_is_reported_as_inapplicable_not_neutral() -> None:
	# The runner has no conditional bindings, so it also lists the other
	# unassessed keys as missing. The decision is nevertheless an inapplicability
	# decision: no value, no core, and the scope key recorded. No institutional or
	# economic value is required.
	case = AssessedCase.from_entries(
		"private club rule",
		{"rawlsian.equal_basic_liberties": Assessment.inapplicable(SCOPE_REASON)},
		DEFINITIONS,
	)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "rawlsian.equal_basic_liberties" in decision.inapplicable


def test_an_inapplicable_dimension_prevents_a_verdict() -> None:
	entries = {key: Assessment.exact(value) for key, value in DEFAULT_VALUES.items()}
	entries["rawlsian.fair_equality_of_opportunity"] = Assessment.inapplicable(
		"no opportunity structure is at issue"
	)
	case = AssessedCase.from_entries("partial institution", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ()
	assert decision.inapplicable == ("rawlsian.fair_equality_of_opportunity",)


def test_unequal_basic_liberties_are_unjust_even_with_the_best_distribution() -> None:
	decision = _decision(
		_case(
			equal_basic_liberties=False,
			fair_equality_of_opportunity=True,
			least_advantaged_position=99,
			best_alternative_least_advantaged_position=0,
		)
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES


def test_the_first_principle_dominates_a_simultaneous_opportunity_violation() -> None:
	decision = _decision(
		_case(
			equal_basic_liberties=False,
			fair_equality_of_opportunity=False,
			least_advantaged_position=99,
			best_alternative_least_advantaged_position=0,
		)
	)
	assert decision.value is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES


def test_unfair_opportunity_is_unjust_even_with_the_best_distribution() -> None:
	decision = _decision(
		_case(
			equal_basic_liberties=True,
			fair_equality_of_opportunity=False,
			least_advantaged_position=99,
			best_alternative_least_advantaged_position=0,
		)
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"least_advantaged_position, best_alternative, expected",
	[
		(12, 15, RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE),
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


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"changed_key, changed_value, expected",
	[
		(
			"equal_basic_liberties",
			False,
			RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES,
		),
		(
			"fair_equality_of_opportunity",
			False,
			RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY,
		),
		(
			"least_advantaged_position",
			10,
			RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE,
		),
		(
			"best_alternative_least_advantaged_position",
			20,
			RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE,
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


def test_a_first_principle_violation_with_missing_later_facts_is_undetermined() -> None:
	# The engine's rule is lexically ordered, but the shared readiness check is
	# all-or-nothing. A supplied first-principle violation cannot be returned
	# while a later distribution premise is missing. This test pins that
	# framework limitation rather than fabricating a scope or readiness detector.
	entries = {
		"rawlsian.equal_basic_liberties": Assessment.exact(False),
		"rawlsian.fair_equality_of_opportunity": Assessment.exact(False),
	}
	case = AssessedCase.from_entries("partial first-principle violation", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "rawlsian.least_advantaged_position" in decision.missing
	assert "rawlsian.best_alternative_least_advantaged_position" in decision.missing


def test_verdict_qualities_credit_the_assessor_findings() -> None:
	# The four premises are principle conclusions the assessor supplies. The
	# engine applies lexical order and maximin; it does not derive them.
	assert RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE.to_core() is MoralValue.GOOD
	for member in (
		RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES,
		RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY,
		RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE,
	):
		assert member.to_core() is MoralValue.BAD
	for member in RawlsianInstitutionalVerdict:
		assert "assessor" in member.moral_quality().lower(), member


def test_an_absent_institutional_premise_leaves_the_decision_undetermined() -> None:
	values = dict(DEFAULT_VALUES)
	del values["rawlsian.fair_equality_of_opportunity"]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("partial institution", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "rawlsian.fair_equality_of_opportunity" in decision.missing


def test_an_absent_best_alternative_leaves_the_decision_undetermined() -> None:
	values = dict(DEFAULT_VALUES)
	del values["rawlsian.best_alternative_least_advantaged_position"]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("partial institution", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "rawlsian.best_alternative_least_advantaged_position" in decision.missing


def test_undeclared_premises_do_not_change_the_verdict() -> None:
	definitions = DEFINITIONS + (PREMISE_NET_UTILITY,)
	values = dict(DEFAULT_VALUES)
	values["consequences.net_utility"] = 999
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	with_unrelated = AssessedCase.from_entries("with unrelated premise", entries, definitions)
	assert _decision(with_unrelated).value is _decision(_case()).value


def test_presentation_does_not_change_the_institutional_verdict() -> None:
	values = dict(DEFAULT_VALUES)
	values["rawlsian.least_advantaged_position"] = 12
	first_entries = {key: Assessment.exact(value) for key, value in values.items()}
	second_entries = {key: Assessment.exact(value) for key, value in reversed(list(values.items()))}
	first = _decision(
		AssessedCase.from_entries("first label", first_entries, DEFINITIONS),
		action="policy one",
	)
	second = _decision(
		AssessedCase.from_entries("second label", second_entries, DEFINITIONS),
		action="a different description of the same institution",
	)
	assert first.value is second.value is RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE


def test_all_verdict_members_are_reachable() -> None:
	reachable = {
		_decision(_case()).value,
		_decision(_case(equal_basic_liberties=False)).value,
		_decision(_case(fair_equality_of_opportunity=False)).value,
		_decision(_case(least_advantaged_position=10)).value,
	}
	assert reachable == set(RawlsianInstitutionalVerdict)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"field_name",
	["least_advantaged_position", "best_alternative_least_advantaged_position"],
)
def test_negative_primary_goods_indices_are_rejected(field_name: str) -> None:
	overrides: dict[str, Any] = {field_name: -1}
	with pytest.raises(ValueError, match=field_name):
		_case(**overrides)
