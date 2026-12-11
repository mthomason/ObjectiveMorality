# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The versioned profile-result document."""

import json
from dataclasses import dataclass
from typing import cast

import pytest
from legacy_cases import load_legacy_case

from morals import (
	ASSESSMENT_FORMAT,
	DEFAULT_ENGINE_REGISTRY,
	PREMISE_CONTRACT_VERSION,
	PROFILE_RESULT_SCHEMA_VERSION,
	AssessedCase,
	Assessment,
	AssessmentSource,
	DecisionStatus,
	EngineContract,
	EngineDecision,
	EngineResult,
	IntegerRange,
	IntegerType,
	KantianMoralValue,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	PremiseDefinition,
	build_profile_result_document,
	build_result_document,
	load_bundled_document_case,
)

SCORE_DEFINITION = PremiseDefinition(
	key="custom.score",
	title="Score",
	description="A custom score.",
	semantics="A test-only score.",
	semantics_id="custom.score.v1",
	owner="custom",
	value_type=IntegerType(),
	domain_note="Any integer.",
)


@dataclass(frozen=True)
class ScorePremises:
	score: int


SCORE_CONTRACT = EngineContract(
	engine_id="score_engine",
	display_name="Score Engine",
	version="1",
	verdict_type=KantianMoralValue,
	premise_type=ScorePremises,
	bindings=(PremiseBinding(SCORE_DEFINITION, "score", "A test score."),),
)


class ScoreEngine(MoralEngine[ScorePremises, KantianMoralValue]):
	contract = SCORE_CONTRACT

	def evaluate_case(self, action: str, premises: ScorePremises) -> KantianMoralValue:
		if premises.score < 0:
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE


def _mixed_case() -> AssessedCase:
	return AssessedCase.from_entries(
		"mixed",
		{
			"universalized_result.self_collapse": Assessment.exact(False),
			"universalized_result.contradiction_in_will": Assessment.exact(True),
			"cooperative_outcome.societal_trust_change": Assessment.exact(-2),
		},
	)


def _kantian_contractualist_case() -> AssessedCase:
	definitions = (
		next(
			contract
			for contract in (item.contract for item in DEFAULT_ENGINE_REGISTRY)
			if contract.engine_id == "kantian"
		).may_read
		+ next(
			contract
			for contract in (item.contract for item in DEFAULT_ENGINE_REGISTRY)
			if contract.engine_id == "contractualist"
		).may_read
	)
	from morals import ComplaintReasonableness, ComplaintStanding, KantianMotive

	return AssessedCase.from_entries(
		"promise",
		{
			"kantian.maxim_fails_conception": Assessment.exact(True),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.DUTY),
			"contractualist.principle": Assessment.exact("keep the promise"),
			"contractualist.alternative_principle": Assessment.exact("break the promise"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((0,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
			"contractualist.informed": Assessment.exact(True),
			"contractualist.unforced": Assessment.exact(True),
			"contractualist.general": Assessment.exact(True),
		},
		definitions,
	)


def _contract_for(engine_id: str) -> EngineContract:
	return next(
		contract
		for contract in (item.contract for item in DEFAULT_ENGINE_REGISTRY)
		if contract.engine_id == engine_id
	)


def _mixed_canonical_case() -> AssessedCase:
	from morals import KantianMotive, RelationshipImpact, RelationshipType

	definitions = (
		_contract_for("kantian").may_read
		+ _contract_for("ethics_of_care").may_read
		+ _contract_for("rawlsian").may_read
	)
	return AssessedCase.from_entries(
		"mixed",
		{
			"kantian.maxim_fails_conception": Assessment.exact(False),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.INCLINATION),
			"trust_impact.impact_type": Assessment.exact((RelationshipImpact.EXPLOITS,)),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.FRIEND_FRIEND,)
			),
			"consequences.individual_impact": Assessment.exact({}),
		},
		definitions,
	)


def test_profile_result_document_shape_and_determinism() -> None:
	case = _mixed_canonical_case()
	runner = MoralEngineRunner(select=["kantian", "ethics_of_care", "rawlsian"])
	result = runner.run_case("withdraw support", case)
	document = build_profile_result_document(result)

	assert document["schema_version"] == PROFILE_RESULT_SCHEMA_VERSION
	assert document["document"] == "profile-result"
	assert document["action"] == "withdraw support"
	assert document["case"]["name"] == "mixed"
	assert document["case"]["assessment"]["format"] == ASSESSMENT_FORMAT
	assert document["case"]["readiness"]["kantian"] == {"ready": True}
	assert document["case"]["readiness"]["ethics_of_care"] == {"ready": True}
	rawlsian_readiness = document["case"]["readiness"]["rawlsian"]
	assert rawlsian_readiness["ready"] is False
	assert "rawlsian.equal_basic_liberties" in rawlsian_readiness["missing"]

	assert document["verdicts"]["Kantian"]["status"] == "determined"
	assert document["verdicts"]["Kantian"]["value"] == "Permissible_From_Inclination"
	assert document["verdicts"]["Kantian"]["core"] == "NEUTRAL"
	assert document["verdicts"]["Kantian"]["quality"]
	assert document["verdicts"]["Ethics of Care"]["status"] == "determined"
	assert document["verdicts"]["Ethics of Care"]["value"] == "Uncaring"
	assert document["verdicts"]["Rawlsian"]["status"] == "undetermined"
	assert "value" not in document["verdicts"]["Rawlsian"]
	assert "core" not in document["verdicts"]["Rawlsian"]

	assert [engine["id"] for engine in document["profile"]["engines"]] == [
		"kantian",
		"ethics_of_care",
		"rawlsian",
	]
	assert all(engine["canonical"] for engine in document["profile"]["engines"])
	assert all(engine["revision_covered"] for engine in document["profile"]["engines"])
	assert document["engine"]["premise_contract_version"] == PREMISE_CONTRACT_VERSION
	assert document["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert document["engine"]["revision_authentication"] is False
	assert document["profile"]["premises"]
	assert json.dumps(document, sort_keys=True) == json.dumps(document, sort_keys=True)
	assert build_profile_result_document(runner.run_case("withdraw support", case)) == document


def _rawlsian_full(value: int = 0) -> AssessedCase:
	rawlsian = next(
		contract
		for contract in (item.contract for item in DEFAULT_ENGINE_REGISTRY)
		if contract.engine_id == "rawlsian"
	)
	return AssessedCase.from_entries(
		"neutral",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			"rawlsian.least_advantaged_position": Assessment.exact(value),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.exact(0),
		},
		rawlsian.may_read,
	)


def test_exact_neutral_is_a_value_and_absence_is_unknown() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	neutral = runner.run_case("neutral", _rawlsian_full())
	absent = runner.run_case("absent", AssessedCase.from_entries("absent", {}))
	neutral_entry = build_profile_result_document(neutral)["verdicts"]["Rawlsian"]
	absent_entry = build_profile_result_document(absent)["verdicts"]["Rawlsian"]
	assert neutral_entry["status"] == "determined"
	assert neutral_entry["value"] == "Just_Basic_Structure"
	assert neutral_entry["core"] == "GOOD"
	assert absent_entry["status"] == "undetermined"
	assert "rawlsian.equal_basic_liberties" in absent_entry["missing"]


def test_constraints_and_inapplicability_are_preserved() -> None:
	runner = MoralEngineRunner(select=["rawlsian", "ethics_of_care"])
	case = AssessedCase.from_entries(
		"partial",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			"rawlsian.least_advantaged_position": Assessment.constrained(
				IntegerRange(minimum=0, maximum=10)
			),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.exact(0),
			"trust_impact.impact_type": Assessment.inapplicable(
				"No relationship impact.", source=AssessmentSource.CONVERTED
			),
		},
		_contract_for("rawlsian").may_read + _contract_for("ethics_of_care").may_read,
	)
	document = build_profile_result_document(runner.run_case("partial", case))
	assert document["verdicts"]["Rawlsian"]["status"] == "undetermined"
	assert document["verdicts"]["Rawlsian"]["constrained"] == ["rawlsian.least_advantaged_position"]
	assert document["verdicts"]["Ethics of Care"]["inapplicable"] == ["trust_impact.impact_type"]
	premises = document["case"]["assessment"]["premises"]
	assert premises["rawlsian.least_advantaged_position"]["constraint"] == {
		"kind": "integer_range",
		"minimum": 0,
		"maximum": 10,
	}
	assert premises["trust_impact.impact_type"] == {
		"inapplicable": "No relationship impact.",
		"source": "converted",
	}


def test_provenance_is_preserved_in_the_embedded_assessment() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	case = _rawlsian_full(value=2)
	case = AssessedCase.from_entries(
		"provenance",
		{
			key: entry
			for key, entry in case.entries.items()
			if key != "rawlsian.least_advantaged_position"
		}
		| {
			"rawlsian.least_advantaged_position": Assessment.exact(
				2, source=AssessmentSource.CONVERTED
			)
		},
		case.definitions,
	)
	document = build_profile_result_document(runner.run_case("provenance", case))
	entry = document["case"]["assessment"]["premises"]["rawlsian.least_advantaged_position"]
	assert entry == {"value": 2, "source": "converted"}


def test_a_custom_profile_engine_is_represented_honestly() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Score Engine", ScoreEngine())
	runner.select(["score_engine"])
	case = AssessedCase.from_entries(
		"custom", {"custom.score": Assessment.exact(-1)}, [SCORE_DEFINITION]
	)
	document = build_profile_result_document(runner.run_case("custom", case))
	engine = document["profile"]["engines"][0]
	assert engine["id"] == "score_engine"
	assert engine["implementation_id"].endswith("ScoreEngine")
	assert engine["canonical"] is False
	assert engine["revision_covered"] is False
	assert document["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert document["engine"]["revision_authentication"] is False
	assert document["verdicts"]["Score Engine"]["status"] == "determined"
	assert any(premise["key"] == "custom.score" for premise in document["profile"]["premises"])


def test_consistency_scope_and_notes_are_in_the_document() -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	case = _kantian_contractualist_case()
	document = build_profile_result_document(runner.run_case("supplied action", case))
	assert document["consistency_scope"]["checks_run"] == ["kantian_contractualist_divergence"]
	skipped = document["consistency_scope"]["checks_skipped"]
	assert {item["check_id"] for item in skipped} == {
		"utilitarian_rawlsian_tension",
		"virtue_care_divergence",
		"rossian_uncertainty",
	}
	assert all(item["reason"] for item in skipped)
	note = next(
		note
		for note in document["consistency"]
		if note["check_id"] == "kantian_contractualist_divergence"
	)
	assert "supplied action" in note["message"]
	assert document["consistency_scope"]["selected_engines"] == [
		"kantian",
		"contractualist",
	]


def test_additional_assessed_premises_keep_their_definition_identity() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	case = AssessedCase.from_entries(
		"extra",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"kantian.maxim_fails_conception": Assessment.exact(False),
		},
		_contract_for("rawlsian").may_read + _contract_for("kantian").may_read,
	)
	document = build_profile_result_document(runner.run_case("extra", case))
	assert any(
		definition["key"] == "kantian.maxim_fails_conception"
		for definition in document["case"]["definitions"]
	)
	virtue_care = next(
		check
		for check in document["consistency_definitions"]
		if check["check_id"] == "virtue_care_divergence"
	)
	assert virtue_care["premises"] == []
	# Canonical 0.8 premise definitions are built-in engine definitions, so the
	# reproduction block must not ask a caller to supply them as custom ones.
	assert document["reproduction"]["custom_definitions"] == []


def test_profile_result_rejects_mismatched_registration_contracts() -> None:
	from dataclasses import replace

	from morals import ProfileResult

	runner = MoralEngineRunner()
	runner.register_engine("Score Engine", ScoreEngine())
	runner.select(["score_engine"])
	result = runner.run_case(
		"custom",
		AssessedCase.from_entries(
			"custom", {"custom.score": Assessment.exact(1)}, [SCORE_DEFINITION]
		),
	)
	changed = replace(
		result.registrations[0],
		contract=replace(result.registrations[0].contract, version="2"),
	)
	with pytest.raises(ValueError, match="registration contracts"):
		ProfileResult(
			result.label,
			result.action,
			result.profile,
			(changed,),
			result.decisions,
			result.consistency_notes,
			result.consistency_scope,
			result.case,
		)


def test_profile_result_rejects_a_decision_outside_the_contract_verdict_type() -> None:
	from morals import ProfileResult

	runner = MoralEngineRunner(select=["rawlsian"])
	result = runner.run_case("probe", _mixed_case())
	wrong = EngineDecision(
		"rawlsian",
		"Rawlsian",
		DecisionStatus.DETERMINED,
		value=KantianMoralValue.PERMISSIBLE,
	)
	with pytest.raises(ValueError, match="verdict type"):
		ProfileResult(
			result.label,
			result.action,
			result.profile,
			result.registrations,
			(wrong,),
			result.consistency_notes,
			result.consistency_scope,
			result.case,
		)


def test_complete_result_document_is_rejected_for_a_selected_profile() -> None:
	context = load_legacy_case("trolley_switch")
	sample = EngineDecision(
		"kantian",
		"Kantian",
		DecisionStatus.DETERMINED,
		KantianMoralValue.PERMISSIBLE,
	).to_result()
	complete_results: dict[str, EngineResult] = {
		registration.contract.display_name: cast(EngineResult, dict(sample))
		for registration in DEFAULT_ENGINE_REGISTRY
	}
	document = build_result_document("trolley_switch", context, complete_results, [])
	assert "document" not in document
	assert document["schema_version"] == "1"

	selected = {
		"Kantian": complete_results["Kantian"],
		"Rawlsian": complete_results["Rawlsian"],
	}
	with pytest.raises(ValueError, match="legacy complete-context profile"):
		build_result_document("trolley_switch", context, selected, [])


def test_a_non_determinate_judgment_is_recorded_with_its_execution_path() -> None:
	"""A determined engine may publish a finding that is not a moral verdict."""
	runner = MoralEngineRunner(select=["rossian"])
	loaded = load_bundled_document_case("rossian_insufficient_information", runner.profile)
	document = build_profile_result_document(runner.run_case(loaded.action, loaded.case))
	entry = document["verdicts"]["Rossian"]
	assert entry["status"] == "determined"
	assert entry["judgment_status"] == "insufficient_information"
	assert entry["branch_id"]
	assert entry["explanation"]
	assert entry["decisive_premises"]
	assert isinstance(entry["sources"], list)
	assert isinstance(entry["limitations"], list)


def test_a_partial_basis_records_the_unresolved_premises() -> None:
	"""A partial judgment names what was decisive and what stayed unknown."""
	runner = MoralEngineRunner(select=["rawlsian"])
	loaded = load_bundled_document_case("rawlsian_out_of_scope", runner.profile)
	document = build_profile_result_document(runner.run_case(loaded.action, loaded.case))
	entry = document["verdicts"]["Rawlsian"]
	assert entry["status"] == "undetermined"
	assert entry["outcome"] == "inapplicable"
	assert entry["judgment_status"] == "inapplicable"
	assert set(entry["inapplicable"]) == {
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	}
