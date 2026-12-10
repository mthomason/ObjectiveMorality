# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected Scanlonian contractualist engine.

The corrected engine defines its own contract, premise view, and verdict enum.
Until the coordinator integrates the registration, these tests register that
contract on an isolated runner and exercise the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.contractualist import (
	CONTRACTUALIST_CONTRACT,
	CONTRACTUALIST_PREMISE_DEFINITIONS,
	ComplaintStanding,
	ContractualistEngine,
	ContractualistMoralValue,
	ContractualistPremises,
)

CONTRACT = CONTRACTUALIST_CONTRACT
DEFINITIONS = CONTRACTUALIST_PREMISE_DEFINITIONS
REGISTRATION = EngineRegistration(
	CONTRACT,
	"morals.philosophy.traditions.contractualist:ContractualistEngine",
	ContractualistEngine,
	canonical=True,
)

PERSONAL = ComplaintStanding.PERSONAL_COMPLAINT
NO_STANDING = ComplaintStanding.NO_STANDING

DEFAULT_VALUES: dict[str, Any] = {
	"contractualist.principle": "keep the promise",
	"contractualist.alternative_principle": "break the promise to avoid a small inconvenience",
	"contractualist.objection_burdens": (5,),
	"contractualist.alternative_burdens": (10,),
	"contractualist.standing": (PERSONAL,),
	"contractualist.informed": True,
	"contractualist.unforced": True,
	"contractualist.general": True,
}

PREMISE_KEY_BY_FIELD = {binding.field_name: binding.definition.key for binding in CONTRACT.bindings}


def _case(label: str = "assessed principle", **overrides: Any) -> AssessedCase:
	values = dict(DEFAULT_VALUES)
	for field_name, value in overrides.items():
		values[PREMISE_KEY_BY_FIELD[field_name]] = value
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	return AssessedCase.from_entries(label, entries, DEFINITIONS)


def _decision(case: AssessedCase, action: str = "the action under assessment") -> EngineDecision:
	runner = MoralEngineRunner(registrations=[REGISTRATION])
	return runner.run_case(action, case).decision(CONTRACT.engine_id)


def _determined(
	case: AssessedCase, action: str = "the action under assessment"
) -> ContractualistMoralValue:
	decision = _decision(case, action)
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, ContractualistMoralValue)
	return value


def test_contract_declares_the_corrected_scanlonian_premises() -> None:
	assert CONTRACT.engine_id == "contractualist"
	assert CONTRACT.display_name == "Contractualist"
	assert CONTRACT.version == "2"
	assert CONTRACT.premise_type is ContractualistPremises
	assert tuple(binding.field_name for binding in CONTRACT.bindings) == (
		"principle",
		"alternative_principle",
		"objection_burdens",
		"alternative_burdens",
		"standing",
		"informed",
		"unforced",
		"general",
	)
	assert tuple(binding.definition.key for binding in CONTRACT.bindings) == (
		"contractualist.principle",
		"contractualist.alternative_principle",
		"contractualist.objection_burdens",
		"contractualist.alternative_burdens",
		"contractualist.standing",
		"contractualist.informed",
		"contractualist.unforced",
		"contractualist.general",
	)
	assert len(CONTRACTUALIST_PREMISE_DEFINITIONS) == 8


def test_standing_enum_parses_a_json_name() -> None:
	assert ComplaintStanding.from_str("PERSONAL_COMPLAINT") is PERSONAL
	assert ComplaintStanding.from_str("NO_STANDING") is NO_STANDING


def test_old_trust_proxy_premises_are_not_bound() -> None:
	keys = {binding.definition.key for binding in CONTRACT.bindings}
	assert "trust_impact.breach" not in keys
	assert "cooperative_outcome.societal_trust_change" not in keys
	definitions = {definition.key for definition in CONTRACTUALIST_PREMISE_DEFINITIONS}
	assert "trust_impact.breach" not in definitions
	assert "cooperative_outcome.societal_trust_change" not in definitions


def test_verdict_vocabulary_is_scanlonian() -> None:
	assert {member.name for member in ContractualistMoralValue} == {
		"JUSTIFIABLE",
		"UNJUSTIFIABLE",
		"UNDETERMINED",
		"NOT_APPLICABLE",
	}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, ContractualistMoralValue.JUSTIFIABLE),
		(
			{
				"objection_burdens": (100,),
				"alternative_burdens": (10,),
			},
			ContractualistMoralValue.UNJUSTIFIABLE,
		),
		(
			{
				"objection_burdens": (5, 5),
				"alternative_burdens": (10,),
				"standing": (PERSONAL, PERSONAL),
			},
			ContractualistMoralValue.UNDETERMINED,
		),
		(
			{"informed": False},
			ContractualistMoralValue.NOT_APPLICABLE,
		),
	],
	ids=["justifiable", "unjustifiable", "undetermined", "not_applicable"],
)
def test_every_verdict_member_is_reachable(
	overrides: dict[str, Any],
	expected: ContractualistMoralValue,
) -> None:
	assert _determined(_case(**overrides)) is expected


def test_one_personal_complaint_is_not_outweighed_by_many_beneficiaries() -> None:
	"""Many people benefit slightly under the principle; one person bears 90 more.

	An aggregative comparison of total burdens would prefer the principle:
	100 units of burden under it versus 1,010 under the alternative. The
	Complaint Model looks at the one standing complaint of 100 against an
	alternative maximum of 10, so the principle is rejectable.
	"""
	decision = _determined(
		_case(
			label="one serious complaint",
			objection_burdens=(100,) + (0,) * 1000,
			alternative_burdens=(10,) + (1,) * 1000,
			standing=(PERSONAL,) + (PERSONAL,) * 1000,
		)
	)
	assert decision is ContractualistMoralValue.UNJUSTIFIABLE


def test_many_small_complaints_do_not_add_up_to_rejection() -> None:
	"""No individual complaint is stronger than the strongest alternative complaint.

	The summed objections (9,000) exceed the summed alternative burdens (1,009),
	but the rule does not sum. Every objection of 9 is weaker than the
	alternative maximum of 10, so no person can reasonably reject.
	"""
	decision = _determined(
		_case(
			label="many small complaints",
			objection_burdens=(9,) * 1000,
			alternative_burdens=(10,) + (1,) * 999,
			standing=(PERSONAL,) * 1000,
		)
	)
	assert decision is ContractualistMoralValue.JUSTIFIABLE


def test_a_justified_breach_and_an_unjustified_breach_are_distinguished() -> None:
	"""The old breach flag is gone; the complaint structure decides."""
	justified = _determined(
		_case(
			label="break a minor promise to save a drowning child",
			objection_burdens=(1,),
			alternative_burdens=(100,),
		),
		action="break a minor promise to save a drowning child",
	)
	unjustified = _determined(
		_case(
			label="break a serious promise to avoid a minor inconvenience",
			objection_burdens=(50,),
			alternative_burdens=(1,),
		),
		action="break a serious promise to avoid a minor inconvenience",
	)
	assert justified is ContractualistMoralValue.JUSTIFIABLE
	assert unjustified is ContractualistMoralValue.UNJUSTIFIABLE


def test_standing_excludes_objections_made_for_others() -> None:
	"""(100, 0) versus (10, 0) would reject if the first person had standing."""
	decision = _determined(
		_case(
			label="one non-personal objection",
			objection_burdens=(100, 0),
			alternative_burdens=(10, 0),
			standing=(NO_STANDING, PERSONAL),
		)
	)
	assert decision is ContractualistMoralValue.JUSTIFIABLE


def test_alternative_benchmark_includes_people_without_standing_against_principle() -> None:
	"""A person burdened by the alternative need not have standing against the principle.

	Alice has a complaint of 10 against the assessed principle. Bob has no
	standing against that principle, but the alternative burdens him by 100.
	Scanlon's test compares Alice's complaint with Bob's complaint against the
	alternative, so Alice cannot reasonably reject: the principle is justifiable.
	Taking the alternative maximum only over people who can object to the
	principle would wrongly return UNJUSTIFIABLE.
	"""
	case = _case(
		objection_burdens=(10, 0),
		alternative_burdens=(0, 100),
		standing=(PERSONAL, NO_STANDING),
	)
	assert _determined(case) is ContractualistMoralValue.JUSTIFIABLE


def test_no_standing_is_undetermined_rather_than_justified() -> None:
	decision = _determined(
		_case(
			label="no standing",
			objection_burdens=(100,),
			alternative_burdens=(10,),
			standing=(NO_STANDING,),
		)
	)
	assert decision is ContractualistMoralValue.UNDETERMINED


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"overrides",
	[
		{"alternative_burdens": (10, 10)},
		{"standing": (PERSONAL, PERSONAL)},
		{"objection_burdens": ()},
		{"alternative_burdens": ()},
		{"objection_burdens": (), "alternative_burdens": (), "standing": ()},
		{"objection_burdens": (-1,)},
		{"alternative_burdens": (-1,)},
		{"principle": ""},
		{"principle": "   "},
		{"alternative_principle": ""},
		{"alternative_principle": "   "},
	],
	ids=[
		"alternative_list_too_long",
		"standing_list_too_long",
		"empty_objections",
		"empty_alternatives",
		"all_lists_empty",
		"negative_objection",
		"negative_alternative",
		"blank_principle",
		"whitespace_principle",
		"blank_alternative",
		"whitespace_alternative",
	],
)
def test_a_comparison_that_cannot_be_made_is_undetermined(overrides: dict[str, Any]) -> None:
	assert _determined(_case(**overrides)) is ContractualistMoralValue.UNDETERMINED


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"overrides",
	[
		{"informed": False},
		{"unforced": False},
		{"general": False},
	],
	ids=["uninformed", "forced", "one_off_principle"],
)
def test_a_failed_precondition_is_not_applicable(overrides: dict[str, Any]) -> None:
	decision = _decision(_case(**overrides))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is ContractualistMoralValue.NOT_APPLICABLE


def test_a_missing_premise_leaves_the_decision_undetermined() -> None:
	values = dict(DEFAULT_VALUES)
	del values["contractualist.standing"]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("missing standing", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert "contractualist.standing" in decision.missing


def test_ties_are_justifiable_because_no_complaint_is_stronger() -> None:
	decision = _determined(
		_case(
			label="tied burdens",
			objection_burdens=(10,),
			alternative_burdens=(10,),
		)
	)
	assert decision is ContractualistMoralValue.JUSTIFIABLE


def test_the_strongest_alternative_complaint_controls_not_list_order() -> None:
	assert (
		_determined(
			_case(
				label="best alternative in the middle",
				objection_burdens=(5, 5, 5),
				alternative_burdens=(1, 10, 2),
				standing=(PERSONAL, PERSONAL, PERSONAL),
			)
		)
		is ContractualistMoralValue.JUSTIFIABLE
	)
	assert (
		_determined(
			_case(
				label="objection stronger than the maximum",
				objection_burdens=(11, 5, 5),
				alternative_burdens=(1, 10, 2),
				standing=(PERSONAL, PERSONAL, PERSONAL),
			)
		)
		is ContractualistMoralValue.UNJUSTIFIABLE
	)


def test_presentation_does_not_change_the_verdict() -> None:
	first_entries = {key: Assessment.exact(value) for key, value in DEFAULT_VALUES.items()}
	reversed_values = dict(reversed(list(DEFAULT_VALUES.items())))
	second_entries = {key: Assessment.exact(value) for key, value in reversed_values.items()}
	first = _decision(
		AssessedCase.from_entries("first label", first_entries, DEFINITIONS),
		action="first description of the act",
	)
	second = _decision(
		AssessedCase.from_entries("second label", second_entries, DEFINITIONS),
		action="a different description of the same act",
	)
	assert first.value is second.value is ContractualistMoralValue.JUSTIFIABLE


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("verdict", "expected"),
	[
		(ContractualistMoralValue.JUSTIFIABLE, MoralValue.GOOD),
		(ContractualistMoralValue.UNJUSTIFIABLE, MoralValue.BAD),
		(ContractualistMoralValue.UNDETERMINED, MoralValue.NEUTRAL),
		(ContractualistMoralValue.NOT_APPLICABLE, MoralValue.NEUTRAL),
	],
)
def test_core_projection_is_a_comparison_device(
	verdict: ContractualistMoralValue, expected: MoralValue
) -> None:
	assert verdict.to_core() is expected
	assert verdict.moral_quality()
