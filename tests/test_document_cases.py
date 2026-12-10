#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The bundled 0.8 keyed-premise documents parse and evaluate as documented.

The tests pin the public behavior of each document: the determined verdict,
the inapplicability report, the missing-premise report, and the distinction
between a genuine Rossian conflict and incomplete duty information.
"""

import pytest

from morals import (
	CaseDocumentError,
	DecisionStatus,
	LoadedCase,
	MoralEngineRunner,
	MoralValue,
	ProfileResult,
)
from morals.data.document_cases import (
	BUNDLED_DOCUMENT_CASES,
	CANONICAL_DOCUMENT_PROFILE,
	load_bundled_document_case,
)

RAWLSIAN_PREMISE_KEYS = frozenset(
	{
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	}
)

# The multi-tradition trolley case deliberately disagrees across traditions.
EXPECTED_TROLLEY_VERDICTS: dict[str, str] = {
	"kantian": "PERMISSIBLE_FROM_INCLINATION",
	"utilitarian": "OPTIMAL",
	"aristotelian": "NOT_ASSESSED",
	"contractualist": "JUSTIFIABLE",
	"rossian": "PRIMA_FACIE_OVERRIDDEN",
	"ethics_of_care": "UNCARING",
	"buddhist": "MIXED",
	"confucian": "UNREFINED",
	"mohist": "GROUP_HARM",
	"natural_law": "LICIT_SIDE_EFFECT",
	"stoic": "APPROPRIATE_ACTION",
	"ubuntu": "RELATIONALLY_IDLE",
}

# The footbridge variant changes the means: the one person's death is intended
# as the tool that stops the trolley, not a foreseeable side effect.
EXPECTED_BRIDGE_VERDICTS: dict[str, str] = {
	"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
	"utilitarian": "OPTIMAL",
	"aristotelian": "NOT_ASSESSED",
	"contractualist": "UNJUSTIFIABLE",
	"rossian": "PRIMA_FACIE_OVERRIDDEN",
	"ethics_of_care": "UNCARING",
	"buddhist": "UNSKILLFUL",
	"confucian": "UNFORMED",
	"mohist": "GROUP_HARM",
	"natural_law": "DISORDERED_OBJECT",
	"stoic": "WRONG_ACTION",
	"ubuntu": "VIOLATES_RECOGNITION",
}

EXPECTED_INCOMPLETE_MISSING: dict[str, tuple[str, ...]] = {
	"kantian": (
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	),
	"utilitarian": (
		"utilitarian.alternative_utilities",
		"utilitarian.comparison_completeness",
		"utilitarian.value_theory",
		"utilitarian.aggregation_rule",
	),
	"rossian": ("rossian.violated_degrees",),
	"rawlsian": (
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	),
}


def _run(name: str) -> tuple[LoadedCase, ProfileResult]:
	"""Load one document and evaluate it through the canonical runner."""
	loaded = load_bundled_document_case(name)
	runner = MoralEngineRunner()
	return loaded, runner.run_case(loaded.action, loaded.case)


def test_catalogued_documents_parse_against_the_canonical_profile() -> None:
	"""Every catalogued name opens and validates without directory globbing."""
	assert len(BUNDLED_DOCUMENT_CASES) == len(set(BUNDLED_DOCUMENT_CASES))
	assert "suicide" not in BUNDLED_DOCUMENT_CASES
	runner = MoralEngineRunner()
	assert CANONICAL_DOCUMENT_PROFILE.engine_ids == runner.profile.engine_ids
	for name in BUNDLED_DOCUMENT_CASES:
		loaded = load_bundled_document_case(name, CANONICAL_DOCUMENT_PROFILE)
		assert loaded.action.strip()
		assert loaded.case.label == name


def test_trolley_multitradition_reaches_a_mix_of_determined_verdicts() -> None:
	"""The trolley case is decided by twelve engines and scoped out by Rawlsian."""
	loaded, profile_result = _run("trolley_multitradition")
	assert loaded.case.label == "trolley_multitradition"
	assert profile_result.label == "trolley_multitradition"
	for engine_id, expected_name in EXPECTED_TROLLEY_VERDICTS.items():
		decision = profile_result.decision(engine_id)
		assert decision.status is DecisionStatus.DETERMINED, engine_id
		assert decision.value is not None
		assert decision.value.name == expected_name

	rawlsian = profile_result.decision("rawlsian")
	assert rawlsian.status is DecisionStatus.UNDETERMINED
	assert rawlsian.value is None
	assert rawlsian.missing == ()
	assert rawlsian.constrained == ()
	assert set(rawlsian.inapplicable) == RAWLSIAN_PREMISE_KEYS

	cores = {
		decision.value.to_core()
		for decision in profile_result.decisions
		if decision.value is not None
	}
	assert MoralValue.GOOD in cores
	assert MoralValue.BAD in cores
	assert MoralValue.NEUTRAL in cores


def test_trolley_rawlsian_scope_is_not_projected_onto_neutral() -> None:
	"""The scope finding is an inapplicability report, not a neutral verdict."""
	loaded, profile_result = _run("trolley_multitradition")
	decision = profile_result.decision("rawlsian")
	assert decision.value is None
	for key in RAWLSIAN_PREMISE_KEYS:
		assessment = loaded.case.entry(key)
		assert assessment is not None
		assert assessment.reason is not None
		assert assessment.reason.strip()
	with pytest.raises(ValueError, match="undetermined"):
		decision.to_result()


def test_trolley_documents_share_the_same_profile_and_engines() -> None:
	"""The bridge variant supplies the same assessed premise set and engines."""
	switch_loaded, switch_result = _run("trolley_multitradition")
	bridge_loaded, bridge_result = _run("trolley_bridge_multitradition")
	assert set(bridge_loaded.case.definitions) == set(switch_loaded.case.definitions)
	assert bridge_loaded.profile is None
	assert switch_loaded.profile is None
	switch_determined = {
		decision.engine_id
		for decision in switch_result.decisions
		if decision.status is DecisionStatus.DETERMINED
	}
	bridge_determined = {
		decision.engine_id
		for decision in bridge_result.decisions
		if decision.status is DecisionStatus.DETERMINED
	}
	assert switch_determined == set(EXPECTED_TROLLEY_VERDICTS)
	assert bridge_determined == set(EXPECTED_BRIDGE_VERDICTS)
	assert bridge_determined == switch_determined


def test_trolley_bridge_reaches_its_expected_patterns() -> None:
	"""The bridge action is impermissible for Kant and wrong for most others."""
	loaded, profile_result = _run("trolley_bridge_multitradition")
	assert loaded.case.label == "trolley_bridge_multitradition"
	for engine_id, expected_name in EXPECTED_BRIDGE_VERDICTS.items():
		decision = profile_result.decision(engine_id)
		assert decision.status is DecisionStatus.DETERMINED, engine_id
		assert decision.value is not None
		assert decision.value.name == expected_name

	rawlsian = profile_result.decision("rawlsian")
	assert rawlsian.status is DecisionStatus.UNDETERMINED
	assert rawlsian.value is None
	assert rawlsian.missing == ()
	assert rawlsian.constrained == ()
	assert set(rawlsian.inapplicable) == RAWLSIAN_PREMISE_KEYS

	cores = {
		decision.value.to_core()
		for decision in profile_result.decisions
		if decision.value is not None
	}
	assert MoralValue.GOOD in cores
	assert MoralValue.BAD in cores
	assert MoralValue.NEUTRAL in cores


def test_incomplete_case_reports_missing_information_without_defaults() -> None:
	"""Absent premises stay absent and are reported in contract binding order."""
	loaded, profile_result = _run("trolley_incomplete")
	for engine_id, expected_missing in EXPECTED_INCOMPLETE_MISSING.items():
		decision = profile_result.decision(engine_id)
		assert decision.status is DecisionStatus.UNDETERMINED, engine_id
		assert decision.value is None
		assert decision.missing == expected_missing
		assert decision.constrained == ()
		assert decision.inapplicable == ()

	# A key absent from the document is unknown, not an exact false or zero.
	assert "kantian.motive" not in loaded.case.assessed_keys()
	assert "utilitarian.aggregation_rule" not in loaded.case.assessed_keys()

	# The fully assessed care premises still determine that engine.
	care = profile_result.decision("ethics_of_care")
	assert care.status is DecisionStatus.DETERMINED
	assert care.value is not None
	assert care.value.name == "UNCARING"


def test_rawlsian_out_of_scope_document_is_inapplicable_not_neutral() -> None:
	"""A private act is outside the basic structure and receives no justice value."""
	loaded, profile_result = _run("rawlsian_out_of_scope")
	decision = profile_result.decision("rawlsian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ()
	assert decision.constrained == ()
	assert set(decision.inapplicable) == RAWLSIAN_PREMISE_KEYS
	for key in RAWLSIAN_PREMISE_KEYS:
		assert loaded.case.entry(key) is not None
	with pytest.raises(ValueError, match="undetermined"):
		decision.to_result()


def test_contractualist_not_applicable_is_a_determined_scope_verdict() -> None:
	"""An unforced preconditions failure is reported, not treated as permission."""
	loaded, profile_result = _run("contractualist_coerced_agreement")
	assert loaded.case.label == "contractualist_coerced_agreement"
	decision = profile_result.decision("contractualist")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is not None
	assert decision.value.name == "NOT_APPLICABLE"
	assert decision.value.to_core() is MoralValue.NEUTRAL
	assert "does not apply" in decision.value.moral_quality()


def test_rossian_judgment_and_missing_information_are_distinct() -> None:
	"""A ranked conflict is not the same result as an incomplete degree mapping."""
	conflict_loaded, conflict_result = _run("rossian_judgment_required")
	conflict = conflict_result.decision("rossian")
	assert conflict_loaded.case.label == "rossian_judgment_required"
	assert conflict.status is DecisionStatus.DETERMINED
	assert conflict.value is not None
	assert conflict.value.name == "JUDGMENT_REQUIRED"
	assert conflict.missing == ()
	assert conflict.constrained == ()
	assert conflict.inapplicable == ()

	missing_loaded, missing_result = _run("rossian_insufficient_information")
	incomplete = missing_result.decision("rossian")
	assert missing_loaded.case.label == "rossian_insufficient_information"
	assert incomplete.status is DecisionStatus.DETERMINED
	assert incomplete.value is not None
	assert incomplete.value.name == "INSUFFICIENT_INFORMATION"
	assert incomplete.missing == ()
	assert incomplete.constrained == ()
	assert incomplete.inapplicable == ()


def test_a_supplied_profile_controls_the_validation() -> None:
	"""A narrow profile rejects a document that names premises it does not declare."""
	narrow_profile = MoralEngineRunner(select=["kantian"]).profile
	with pytest.raises(CaseDocumentError, match="not declared"):
		load_bundled_document_case("trolley_multitradition", narrow_profile)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"name",
	[
		"",
		"unknown_case",
		"../trolley_multitradition",
		"trolley_multitradition.json",
		"Trolley_Multitradition",
		"/tmp/arbitrary.json",
	],
)
def test_loader_rejects_names_outside_the_catalog(name: str) -> None:
	"""The loader accepts catalogued snake-case stems only, never paths."""
	with pytest.raises(ValueError, match="not a bundled document case name"):
		load_bundled_document_case(name)
