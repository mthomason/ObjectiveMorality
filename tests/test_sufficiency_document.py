# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The versioned sufficiency document: shape, determinism, and pure serialization."""

from __future__ import annotations

import json
from collections.abc import Mapping

from morals import AssessedCase, Assessment, IntegerRange, TimeHorizon, ValueSet
from morals.adapters.declared_domains import FiniteDomainDeclaration, research_preset
from morals.adapters.sufficiency import SufficiencyAnalysis, analyze_sufficiency
from morals.adapters.sufficiency_document import (
	SUFFICIENCY_DOCUMENT_KIND,
	SUFFICIENCY_SCHEMA_VERSION,
	build_sufficiency_document,
)
from morals.computation import (
	FactorizedPrior,
	ResourceBudget,
	UniformPrior,
	UnitCostModel,
)

_SELF_COLLAPSE = "universalized_result.self_collapse"
_CONTRADICTION = "universalized_result.contradiction_in_will"
_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_BREACH = "trust_impact.breach"


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries)


def _partial_result() -> SufficiencyAnalysis:
	return analyze_sufficiency(
		"test action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
		include_reasons=True,
		permissive_leaves=(_SELF_COLLAPSE,),
	)


def test_document_kind_and_schema_are_frozen_strings() -> None:
	assert SUFFICIENCY_DOCUMENT_KIND == "sufficiency"
	assert SUFFICIENCY_SCHEMA_VERSION == "1"
	document = build_sufficiency_document(_partial_result())
	assert document["document"] == SUFFICIENCY_DOCUMENT_KIND
	assert document["schema_version"] == SUFFICIENCY_SCHEMA_VERSION


def test_strict_determination_record_matches_the_authoritative_api() -> None:
	analysis = _partial_result()
	document = build_sufficiency_document(analysis)
	assert document["strict_determination"] == {
		"satisfied": analysis.strictly_determined,
		"undetermined_engine_ids": list(analysis.undetermined_engine_ids),
		"scope": "per_engine_unconditional_determination",
		"note": (
			"Strict determination is per engine and is not selected-profile "
			"determination, a consensus, or an aggregate verdict."
		),
	}

	undetermined = analyze_sufficiency(
		"undetermined action",
		_case("kantian", {}),
		engine_ids=("kantian",),
	)
	undetermined_document = build_sufficiency_document(undetermined)
	assert undetermined_document["strict_determination"]["satisfied"] is False
	assert undetermined_document["strict_determination"]["undetermined_engine_ids"] == ["kantian"]


def test_document_is_deterministic_and_has_no_non_finite_numbers() -> None:
	analysis = _partial_result()
	first = build_sufficiency_document(analysis)
	second = build_sufficiency_document(analysis)
	assert first == second
	text = json.dumps(first, allow_nan=False, sort_keys=True)
	assert "NaN" not in text
	assert "Infinity" not in text


def test_document_notes_gloss_supported_status_and_strict_scope() -> None:
	document = build_sufficiency_document(_partial_result())
	assert any("status 'supported'" in note for note in document["notes"])
	assert any(
		"not evidence that a moral verdict is supported" in note for note in document["notes"]
	)
	assert document["strict_determination"]["scope"] == ("per_engine_unconditional_determination")


def test_every_engine_record_carries_the_required_keys() -> None:
	document = build_sufficiency_document(_partial_result())
	engine = document["engines"][0]
	for key in (
		"id",
		"name",
		"status",
		"determination",
		"claim_strength",
		"claim_strength_scope",
		"possible_verdicts",
		"failures",
		"scan",
		"relevance",
		"sufficient_reasons",
		"foil_excluding",
		"foil_note",
		"permissive",
		"acquisition",
		"acquisition_status",
		"expected_cost",
		"symbolic",
		"budget_usage",
		"notes",
	):
		assert key in engine
	assert engine["status"] == "supported"
	assert engine["claim_strength_scope"] == "finite_scan"
	assert engine["acquisition_status"] == "analysed"
	assert engine["acquisition"] is not None
	witness = engine["scan"]["witnesses"]["IMPERMISSIBLE"]
	assert isinstance(witness[_SELF_COLLAPSE], bool)


def test_reason_families_keep_their_establishment_and_hypothetical_fields() -> None:
	document = build_sufficiency_document(_partial_result())
	engine = document["engines"][0]
	families = engine["sufficient_reasons"]
	assert isinstance(families, list)
	assert {family["establishment"] for family in families} == {
		"established_constraint",
		"compatible_completion",
	}
	for family in families:
		for reason in family["reasons"]:
			if reason["establishment"] == "compatible_completion":
				assert reason["hypothetical_leaves"]
				assert reason["scope"] == "assessment"


def test_enum_premise_values_serialize_as_names() -> None:
	case = _case(
		"utilitarian",
		{
			"consequences.net_utility": Assessment.exact(1),
			"consequences.time_horizon": Assessment.exact(TimeHorizon.SHORT),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	result = analyze_sufficiency("action", case, engine_ids=("utilitarian",))
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	witness = next(iter(engine["scan"]["witnesses"].values()))
	assert witness["consequences.time_horizon"] == "SHORT"


def test_exhausted_scan_has_no_upper_bound() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		budget=ResourceBudget(max_evaluations=0),
	)
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	assert engine["scan"]["status"] == "exhausted"
	assert engine["scan"]["upper_bound"] is None
	assert engine["possible_verdicts"]["upper_bound"] is None
	assert engine["possible_verdicts"]["witnessed"] == []
	assert engine["claim_strength"] == "empirical"


def test_unsupported_finite_analysis_keeps_a_separate_symbolic_claim() -> None:
	case = _case(
		"rawlsian",
		{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1))},
	)
	result = analyze_sufficiency(
		"symbolic action",
		case,
		engine_ids=("rawlsian",),
		include_reasons=True,
	)
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	assert engine["status"] == "unsupported"
	assert engine["determination"] is None
	assert engine["claim_strength"] is None
	assert engine["claim_strength_scope"] == "none"
	assert engine["possible_verdicts"] is None
	assert engine["scan"] is None
	assert [proof["status"] for proof in engine["symbolic"]] == [
		"counterexample",
		"proven",
	]
	assert engine["symbolic"][-1]["claim_strength"] == "mathematical"
	assert engine["symbolic"][-1]["eligibility"]["fragment_id"]


def test_expected_cost_serializes_exact_fractions_and_model_identity() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
	)
	document = build_sufficiency_document(result)
	expected = document["engines"][0]["expected_cost"]
	assert expected["model"]["prior_implementation"] == "uniform"
	assert expected["model"]["cost_implementation"] == "unit"
	assert expected["prior_domain_mass_exact"] == {
		"numerator": 4,
		"denominator": 1,
	}
	assert expected["rounded_float_fields"]
	assert "failure_probability" in expected["rounded_float_fields"]
	assert isinstance(expected["failure_probability_exact"], dict)
	assert isinstance(expected["success_probability_exact"], dict)
	assert expected["probability_one_under_model"] in (True, False)
	assert expected["unconditional_over_admissible"] in (True, False)


def test_fractional_prior_weights_serialize_as_exact_objects() -> None:
	prior = FactorizedPrior.from_values(
		{
			_SELF_COLLAPSE: {False: 1, True: 3},
			_CONTRADICTION: {False: 1, True: 1},
		}
	)
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=prior,
		cost_model=UnitCostModel(),
	)
	document = build_sufficiency_document(result)
	expected = document["engines"][0]["expected_cost"]
	assert expected["prior_domain_mass_exact"] == {"numerator": 8, "denominator": 1}
	assert existing_fractions(expected)


def existing_fractions(document: Mapping[str, object]) -> bool:
	for key in (
		"conditional_expected_cost_exact",
		"unconditional_expected_cost_exact",
		"failure_probability_exact",
		"success_probability_exact",
	):
		value = document.get(key)
		if value is not None:
			if not isinstance(value, Mapping):
				return False
			if set(value) != {"numerator", "denominator"}:
				return False
	return True


def test_profile_document_uses_canonical_witnesses_and_labels_derived_fields() -> None:
	case = _case("profile", {_BREACH: Assessment.exact(False)})
	result = analyze_sufficiency(
		"profile action",
		case,
		engine_ids=("rawlsian", "contractualist"),
		declarations={
			"rawlsian": research_preset("rawlsian"),
			"contractualist": research_preset("contractualist"),
		},
	)
	document = build_sufficiency_document(result)
	profile = document["profile"]
	assert profile is not None
	assert profile["successful_witnesses"]
	assert profile["derived"]["note"].startswith("Derived from successful_witnesses")
	assert profile["common_domain"]["values"] is None
	assert profile["common_domain"]["sizes"]
	assert profile["status"] == "not_determined"
	assert "consensus" in profile["note"].lower()


def test_preset_engine_domain_does_not_materialize_the_slice() -> None:
	case = _case("profile", {_BREACH: Assessment.exact(False)})
	result = analyze_sufficiency(
		"profile action",
		case,
		engine_ids=("rawlsian",),
		declarations={"rawlsian": research_preset("rawlsian")},
	)
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	assert engine["domain"]["strategy"] == "experimental_preset"
	assert engine["domain"]["values"] is None
	assert engine["domain"]["sizes"] == {_RAWLSIAN_TRUST: 7}
	assert document["domain"]["declarations"]["rawlsian"]["values"] is None


def test_foil_section_is_serialized() -> None:
	case = _case(
		"kantian",
		{
			_SELF_COLLAPSE: Assessment.exact(True),
			_CONTRADICTION: Assessment.exact(False),
		},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		foil="PERMISSIBLE",
	)
	document = build_sufficiency_document(result)
	foil = document["engines"][0]["foil_excluding"]
	assert foil is not None
	assert foil["foil"] == "PERMISSIBLE"
	assert foil["reasons"]
	assert foil["reasons"][0]["foil_exclusion"].startswith("foil_excluded")


def test_explicit_declaration_values_are_serialized() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	declaration = FiniteDomainDeclaration(
		{
			_SELF_COLLAPSE: (False, True),
			_CONTRADICTION: (False, True),
		},
		note="explicit test declaration",
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration},
	)
	document = build_sufficiency_document(result)
	serialized = document["domain"]["declarations"]["kantian"]
	assert serialized["values"] == {
		_SELF_COLLAPSE: [False, True],
		_CONTRADICTION: [False, True],
	}
	assert serialized["sizes"] is None


def test_affordability_preflight_is_serialized() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
		budget=ResourceBudget(max_states=5),
	)
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	preflight = engine["acquisition_preflight"]
	assert preflight == {
		"required_states": 9,
		"remaining_states": 5,
		"note": preflight["note"],
	}
	assert "not a proof that acquisition is impossible" in preflight["note"]
	assert engine["expected_cost_preflight"] is not None
	assert engine["expected_cost"] is None


def test_inconsistent_finite_analysis_has_no_claim() -> None:
	declaration = FiniteDomainDeclaration(
		{_RAWLSIAN_TRUST: (0, 1)},
		note="narrow declaration",
		engine_id="rawlsian",
	)
	case = _case(
		"rawlsian",
		{_RAWLSIAN_TRUST: Assessment.constrained(ValueSet((2,)))},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
	)
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	assert engine["status"] == "inconsistent"
	assert engine["determination"] == "inconsistent"
	assert engine["claim_strength"] is None
	assert engine["claim_strength_scope"] == "none"
	assert engine["possible_verdicts"] is None
	assert engine["scan"] is None


def test_document_does_not_charge_a_ledger_or_change_the_analysis() -> None:
	result = _partial_result()
	before = result.budget_usage
	document = build_sufficiency_document(result)
	assert result.budget_usage == before
	assert document["budget"]["usage"]["completions"] == before.completions
	assert document["budget"]["usage"]["evaluations"] == before.evaluations


def test_hard_termination_document_records_the_partial_budget() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		budget=ResourceBudget(max_completions=1),
	)
	document = build_sufficiency_document(result)
	assert document["budget"]["terminated"] is True
	assert document["budget"]["termination_kind"] == "hard"
	assert document["budget"]["termination_reason"] == "completions"
	assert document["engines"] == []
	assert document["not_examined_engine_ids"] == ["kantian"]
	assert document["profile"] is None
