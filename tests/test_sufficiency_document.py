# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The versioned sufficiency document: shape, determinism, and pure serialization.

Verdicts in the document are the canonical engine's own members. The core
GOOD/BAD/NEUTRAL comparison projection is deliberately absent: a finite scan is
not the complete philosophical judgment.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from fractions import Fraction

import pytest

from morals import (
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	KantianMotive,
	PremiseDefinition,
	ValueSet,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration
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

_K_MAXIM_CONCEPTION = "kantian.maxim_fails_conception"
_K_MAXIM_WILL = "kantian.maxim_fails_will"
_K_MOTIVE = "kantian.motive"
_R_POSITION = "rawlsian.least_advantaged_position"
_R_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"

_RAWLSIAN_LEAVES = (
	"rawlsian.equal_basic_liberties",
	"rawlsian.fair_value_of_political_liberties",
	"rawlsian.fair_equality_of_opportunity",
	_R_POSITION,
	_R_BEST_ALTERNATIVE,
)
_KANTIAN_LEAVES = tuple(binding.definition.key for binding in CORRECTED_KANTIAN_CONTRACT.bindings)


def _definitions(*contracts: object) -> tuple[PremiseDefinition, ...]:
	definitions: list[PremiseDefinition] = []
	seen: set[str] = set()
	for contract in contracts:
		for binding in contract.bindings:  # type: ignore[attr-defined]
			key = binding.definition.key
			if key in seen:
				continue
			seen.add(key)
			definitions.append(binding.definition)
	return tuple(definitions)


_DEFINITIONS = _definitions(
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
)


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries, _DEFINITIONS)


def _kantian_point_entries() -> dict[str, Assessment]:
	entries = {
		binding.definition.key: Assessment.exact(False)
		for binding in CORRECTED_KANTIAN_CONTRACT.bindings
	}
	entries["kantian.humanity_end_adopted"] = Assessment.exact(True)
	entries[_K_MOTIVE] = Assessment.exact(KantianMotive.DUTY)
	return entries


def _rawlsian_point_entries() -> dict[str, Assessment]:
	return {
		"rawlsian.equal_basic_liberties": Assessment.exact(True),
		"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
		"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
		_R_POSITION: Assessment.exact(1),
		_R_BEST_ALTERNATIVE: Assessment.exact(1),
	}


def _partial_result() -> SufficiencyAnalysis:
	return analyze_sufficiency(
		"test action",
		_case("kantian", {_K_MAXIM_CONCEPTION: Assessment.exact(True)}),
		engine_ids=("kantian",),
		include_reasons=True,
		permissive_leaves=(_K_MAXIM_CONCEPTION,),
	)


def _domain_bound(engine_document: Mapping[str, object]) -> int:
	domain = engine_document["domain"]
	assert isinstance(domain, Mapping)
	values = domain["values"]
	assert isinstance(values, Mapping)
	bound = 1
	for leaf_values in values.values():
		if len(leaf_values) > 1:
			bound *= len(leaf_values) + 1
	return bound


def test_document_kind_and_schema_are_frozen_strings() -> None:
	assert SUFFICIENCY_DOCUMENT_KIND == "sufficiency"
	assert SUFFICIENCY_SCHEMA_VERSION == "2"
	document = build_sufficiency_document(_partial_result())
	assert document["document"] == SUFFICIENCY_DOCUMENT_KIND
	assert document["schema_version"] == SUFFICIENCY_SCHEMA_VERSION


def test_strict_determination_record_matches_the_authoritative_api() -> None:
	analysis = _partial_result()
	document = build_sufficiency_document(analysis)
	strict = document["strict_determination"]
	assert strict["satisfied"] == analysis.strictly_determined_judgments
	assert strict["computational_satisfied"] == analysis.strictly_determined
	assert strict["undetermined_engine_ids"] == list(analysis.undetermined_engine_ids)
	assert strict["computationally_undetermined_engine_ids"] == list(
		analysis.undetermined_engine_ids
	)
	assert strict["determinate_judgment_satisfied"] == analysis.strictly_determined_judgments
	assert strict["non_determinate_judgment_engine_ids"] == list(
		analysis.non_determinate_judgment_engine_ids
	)
	assert strict["scope"] == "per_engine_determinate_moral_judgment"
	assert strict["computational_scope"] == "per_engine_unconditional_determination"
	assert strict["gate"] == "cli_require_determined"
	assert "not a determinate moral judgment" in strict["note"]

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
	assert document["strict_determination"]["scope"] == ("per_engine_determinate_moral_judgment")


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
	witness = engine["scan"]["witnesses"]["IMPERMISSIBLE_PERFECT_DUTY"]
	assert isinstance(witness[_K_MAXIM_CONCEPTION], bool)
	# The document records the engine's own verdict members and never a
	# core-projection substitution.
	assert engine["possible_verdicts"]["witnessed"] == ["IMPERMISSIBLE_PERFECT_DUTY"]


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


def test_verdict_members_are_engine_judgments_not_core_projections() -> None:
	from morals import KantianMoralVerdict, MoralValue

	entries = _kantian_point_entries()
	entries[_K_MOTIVE] = Assessment.exact(KantianMotive.INCLINATION)
	case = _case("kantian", entries)
	result = analyze_sufficiency("action", case, engine_ids=("kantian",))
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	# The engine's own member is authoritative. Its lossy core projection is a
	# comparison device, not a substitute verdict.
	assert engine["possible_verdicts"]["witnessed"] == ["PERMISSIBLE_FROM_INCLINATION"]
	assert KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION.to_core() is MoralValue.NEUTRAL
	assert "NEUTRAL" not in engine["possible_verdicts"]["witnessed"]
	assert engine["claim_strength_scope"] == "finite_scan"
	assert any("exact only over the declared finite domain" in note for note in document["notes"])


def test_enum_premise_values_serialize_as_names() -> None:
	case = _case("kantian", _kantian_point_entries())
	result = analyze_sufficiency("action", case, engine_ids=("kantian",))
	document = build_sufficiency_document(result)
	engine = document["engines"][0]
	witness = next(iter(engine["scan"]["witnesses"].values()))
	assert witness[_K_MOTIVE] == "DUTY"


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


def test_unsupported_finite_analysis_has_no_symbolic_claim_without_a_fragment() -> None:
	case = _case(
		"rawlsian",
		{"rawlsian.equal_basic_liberties": Assessment.exact(True)},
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
	assert engine["symbolic"] is None
	assert engine["symbolic_note"] is not None
	assert "no audited fragment" in engine["symbolic_note"]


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
	domain = document["engines"][0]["domain"]["values"]
	completion_count = 1
	for values in domain.values():
		completion_count *= len(values)
	assert expected["prior_domain_mass_exact"] == {
		"numerator": completion_count,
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
			_K_MAXIM_CONCEPTION: {False: Fraction(1), True: Fraction(3)},
			_K_MAXIM_WILL: {False: Fraction(1), True: Fraction(1)},
			"kantian.omission_fails_conception": {False: Fraction(1), True: Fraction(1)},
			"kantian.humanity_used_merely_as_means": {False: Fraction(1), True: Fraction(1)},
			"kantian.humanity_end_adopted": {False: Fraction(1), True: Fraction(1)},
			_K_MOTIVE: {member: Fraction(1) for member in KantianMotive},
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
	assert expected["prior_domain_mass_exact"] == {
		"numerator": 4 * 2 * 2 * 2 * 2 * 3,
		"denominator": 1,
	}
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
	entries = {**_rawlsian_point_entries(), **_kantian_point_entries()}
	result = analyze_sufficiency(
		"profile action",
		_case("profile", entries),
		engine_ids=("rawlsian", "kantian"),
	)
	document = build_sufficiency_document(result)
	profile = document["profile"]
	assert profile is not None
	assert profile["status"] == "determined"
	assert profile["successful_witnesses"]
	assert profile["derived"]["note"].startswith("Derived from successful_witnesses")
	assert profile["common_domain"]["leaves"] == list(_RAWLSIAN_LEAVES + _KANTIAN_LEAVES)
	assert profile["common_domain"]["values"] is not None
	assert "consensus" in profile["note"].lower()


def test_research_presets_are_labelled_and_documentable() -> None:
	from morals.adapters.declared_domains import research_preset

	for engine_id in ("kantian", "rawlsian"):
		preset = research_preset(engine_id)
		assert preset.strategy.value == "experimental_preset"
		assert "Experimental research preset" in preset.note
	with pytest.raises(KeyError, match="no research preset"):
		research_preset("ethics_of_care")


def test_foil_section_is_serialized() -> None:
	case = _case("kantian", _kantian_point_entries())
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		foil="IMPERMISSIBLE_PERFECT_DUTY",
	)
	document = build_sufficiency_document(result)
	foil = document["engines"][0]["foil_excluding"]
	assert foil is not None
	assert foil["foil"] == "IMPERMISSIBLE_PERFECT_DUTY"
	assert foil["target"] == "PERMISSIBLE_FROM_DUTY"
	assert foil["reasons"]
	assert foil["reasons"][0]["foil_exclusion"].startswith("foil_excluded")


def test_explicit_declaration_values_are_serialized() -> None:
	case = _case(
		"rawlsian",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			_R_BEST_ALTERNATIVE: Assessment.exact(0),
		},
	)
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (0, 1)},
		note="explicit test declaration",
		engine_id="rawlsian",
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
	)
	document = build_sufficiency_document(result)
	serialized = document["domain"]["declarations"]["rawlsian"]
	assert serialized["values"] == {_R_POSITION: [0, 1]}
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
	required = _domain_bound(engine)
	assert preflight == {
		"required_states": required,
		"remaining_states": 5,
		"note": preflight["note"],
	}
	assert "not a proof that acquisition is impossible" in preflight["note"]
	assert engine["expected_cost_preflight"] is not None
	assert engine["expected_cost"] is None


def test_inconsistent_finite_analysis_has_no_claim() -> None:
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (0, 1)},
		note="narrow declaration",
		engine_id="rawlsian",
	)
	case = _case(
		"rawlsian",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			_R_POSITION: Assessment.constrained(ValueSet((2,))),
			_R_BEST_ALTERNATIVE: Assessment.exact(0),
		},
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
