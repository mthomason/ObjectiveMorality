# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Regression checks for every bundled case, the canonical profile, and keyed cases.

``tests/fixtures/bundled_verdicts_before.json`` is the historical version-1
eight-engine baseline. It is preserved unchanged: the canonical 0.8 engines no
longer bind the version-1 premise set, so a complete ``MoralContext`` cannot
reproduce those verdicts through the live registry. The canonical profile's
status-aware results are pinned separately in
``tests/fixtures/canonical_bundled_profile.json`` and are the regression gate
for the default evaluation path.
"""

import json
from pathlib import Path

import pytest
from legacy_cases import legacy_case_names, load_legacy_case

from morals import (
	AssessedCase,
	Assessment,
	ComparisonCompleteness,
	ComplaintReasonableness,
	ComplaintStanding,
	DecisionStatus,
	DutyDegree,
	DutyType,
	EngineSelectionError,
	ImpactSubject,
	KantianMoralVerdict,
	KantianMotive,
	MoralEngineRunner,
	MoralValue,
	RelationshipImpact,
	RelationshipType,
	UtilitarianAggregationRule,
	UtilitarianValueTheory,
	builtin_engine_contract,
)
from morals.data.catalog import HISTORICAL_GALLERY_CASES

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "bundled_verdicts_before.json"
CANONICAL_FIXTURE = ROOT / "tests" / "fixtures" / "canonical_bundled_profile.json"


def test_every_bundled_case_is_present_in_the_historical_fixture() -> None:
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	assert set(fixture) == set(legacy_case_names())
	for expected in fixture.values():
		assert len(expected) == 8


def test_the_historical_fixture_is_not_reproducible_from_a_complete_context() -> None:
	# The version-1 context adapter is retained for the engines that still bind
	# version-1 premises. Selecting a corrected engine through it must fail
	# explicitly rather than silently reusing a retired rule.
	runner = MoralEngineRunner(select=["kantian"])
	with pytest.raises(EngineSelectionError, match="undetermined"):
		runner.run_engines("trolley_switch", load_legacy_case("trolley_switch"))


def test_every_bundled_case_matches_the_canonical_profile_fixture() -> None:
	fixture = json.loads(CANONICAL_FIXTURE.read_text(encoding="utf-8"))
	assert set(fixture) == set(legacy_case_names())
	runner = MoralEngineRunner()
	for name, expected in fixture.items():
		case = AssessedCase.from_context(load_legacy_case(name), label=name)
		result = runner.run_case(name, case)
		actual_determined = {}
		actual_undetermined = []
		for decision in result.decisions:
			if decision.status is DecisionStatus.DETERMINED:
				assert decision.value is not None
				actual_determined[decision.engine_id] = decision.value.name
			else:
				actual_undetermined.append(decision.engine_id)
		assert actual_determined == expected["determined"], name
		assert actual_undetermined == expected["undetermined"], name


def test_key_verdicts_are_stable_on_a_fully_assessed_trolley_case() -> None:
	"""The classical trolley facts under the corrected rules."""
	utility = builtin_engine_contract("utilitarian")
	contractualist = builtin_engine_contract("contractualist")
	rossian = builtin_engine_contract("rossian")
	case = AssessedCase.from_entries(
		"trolley_switch",
		{
			"consequences.net_utility": Assessment.exact(4),
			"utilitarian.alternative_utilities": Assessment.exact((0,)),
			"utilitarian.comparison_completeness": Assessment.exact(
				ComparisonCompleteness.COMPLETE
			),
			"utilitarian.value_theory": Assessment.exact(UtilitarianValueTheory.HEDONISTIC),
			"utilitarian.aggregation_rule": Assessment.exact(UtilitarianAggregationRule.TOTAL),
			"contractualist.principle": Assessment.exact("redirect the threat"),
			"contractualist.alternative_principle": Assessment.exact("do not redirect"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((0,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
			"contractualist.informed": Assessment.exact(True),
			"contractualist.unforced": Assessment.exact(True),
			"contractualist.general": Assessment.exact(True),
			"duty_assessment.duties_upheld": Assessment.exact((DutyType.BENEFICENCE,)),
			"duty_assessment.duties_violated": Assessment.exact((DutyType.NON_MALEFICENCE,)),
			"rossian.upheld_degrees": Assessment.exact({DutyType.BENEFICENCE: DutyDegree.MODERATE}),
			"rossian.violated_degrees": Assessment.exact(
				{DutyType.NON_MALEFICENCE: DutyDegree.SERIOUS}
			),
		},
		utility.may_read + contractualist.may_read + rossian.may_read,
	)
	result = MoralEngineRunner().run_case("trolley_switch", case)
	utilitarian_verdict = result.decision("utilitarian").value
	contractualist_verdict = result.decision("contractualist").value
	rossian_verdict = result.decision("rossian").value
	assert utilitarian_verdict is not None and utilitarian_verdict.name == "OPTIMAL"
	assert contractualist_verdict is not None and contractualist_verdict.name == "JUSTIFIABLE"
	assert rossian_verdict is not None and rossian_verdict.name == "PRIMA_FACIE_OVERRIDDEN"


def test_the_kantian_trolley_contrast_survives_the_corrected_rule() -> None:
	contract = builtin_engine_contract("kantian")
	divert = AssessedCase.from_entries(
		"divert",
		{
			"kantian.maxim_fails_conception": Assessment.exact(False),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.INCLINATION),
		},
		contract.may_read,
	)
	push = AssessedCase.from_entries(
		"push",
		{
			"kantian.maxim_fails_conception": Assessment.exact(False),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(True),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.INCLINATION),
		},
		contract.may_read,
	)
	runner = MoralEngineRunner(select=["kantian"])
	assert (
		runner.run_case("divert", divert).decision("kantian").value
		is KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION
	)
	assert (
		runner.run_case("push", push).decision("kantian").value
		is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY
	)


def test_care_finds_responsiveness_to_a_cared_for_person_caring() -> None:
	# The version-1 charity case does not carry a particular cared-for impact,
	# so the corrected care reading returns INSUFFICIENT_INFORMATION rather than
	# inventing one. An explicit assessed case records the favorable judgment.
	care = builtin_engine_contract("ethics_of_care")
	case = AssessedCase.from_entries(
		"charity",
		{
			"trust_impact.impact_type": Assessment.exact((RelationshipImpact.NURTURES,)),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.PARENT_CHILD,)
			),
			"consequences.individual_impact": Assessment.exact({ImpactSubject.CHILD: 2}),
		},
		care.may_read,
	)
	decision = (
		MoralEngineRunner(select=["ethics_of_care"])
		.run_case("charity", case)
		.decision("ethics_of_care")
	)
	assert decision.value is not None
	assert decision.value.name == "CARING"
	assert decision.value.to_core() is MoralValue.GOOD


def test_public_gallery_is_a_frozen_0_7_record() -> None:
	"""The gallery file records the retired eight-engine rules, not 0.8 runs.

	The v1 gallery cases do not carry the corrected engines' premises. Running
	the canonical profile over them would report missing information, so the
	checked-in values are kept as a historical 0.7-era record and the current
	evaluation surface is the keyed document library. Do not regenerate this
	file from the canonical engines.
	"""
	gallery = json.loads((ROOT / "docs" / "_data" / "gallery.json").read_text(encoding="utf-8"))
	assert set(gallery) == set(HISTORICAL_GALLERY_CASES)
	for name, row in gallery.items():
		assert len(row) == 8, name
		assert all(isinstance(value, str) and value for value in row.values()), name
