# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The versioned profile-result document."""

import json
from dataclasses import dataclass

import pytest

from morals import (
	ASSESSMENT_FORMAT,
	PREMISE_CONTRACT_VERSION,
	PROFILE_RESULT_SCHEMA_VERSION,
	AgentType,
	AssessedCase,
	Assessment,
	AssessmentSource,
	DecisionStatus,
	EngineContract,
	EngineDecision,
	IntegerRange,
	IntegerType,
	KantianMoralValue,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	PremiseDefinition,
	build_profile_result_document,
	build_result_document,
	load_bundled_case,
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


def test_profile_result_document_shape_and_determinism() -> None:
	runner = MoralEngineRunner(select=["kantian", "ethics_of_care", "rawlsian"])
	result = runner.run_case("withdraw support", _mixed_case())
	document = build_profile_result_document(result)

	assert document["schema_version"] == PROFILE_RESULT_SCHEMA_VERSION
	assert document["document"] == "profile-result"
	assert document["action"] == "withdraw support"
	assert document["case"]["name"] == "mixed"
	assert document["case"]["assessment"]["format"] == ASSESSMENT_FORMAT
	assert document["case"]["readiness"]["kantian"] == {"ready": True}
	assert document["case"]["readiness"]["rawlsian"] == {"ready": True}
	care_readiness = document["case"]["readiness"]["ethics_of_care"]
	assert care_readiness["ready"] is False
	assert "action_description" in care_readiness["missing"]

	assert document["verdicts"]["Kantian"]["status"] == "determined"
	assert document["verdicts"]["Kantian"]["value"] == "Impermissible"
	assert document["verdicts"]["Kantian"]["core"] == "BAD"
	assert document["verdicts"]["Kantian"]["quality"]
	assert document["verdicts"]["Ethics of Care"]["status"] == "undetermined"
	assert "value" not in document["verdicts"]["Ethics of Care"]
	assert "core" not in document["verdicts"]["Ethics of Care"]
	assert document["verdicts"]["Rawlsian"]["status"] == "determined"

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
	assert (
		build_profile_result_document(runner.run_case("withdraw support", _mixed_case()))
		== document
	)


def test_an_empty_assessment_is_unknown_not_defaulted() -> None:
	runner = MoralEngineRunner(select=["kantian", "rawlsian"])
	result = runner.run_case("empty", AssessedCase.from_entries("empty", {}))
	document = build_profile_result_document(result)
	assert result.decision("kantian").status.name == "UNDETERMINED"
	assert result.decision("rawlsian").status.name == "UNDETERMINED"
	for entry in document["verdicts"].values():
		assert entry["status"] == "undetermined"
		assert "value" not in entry
		assert entry["missing"]
	assert document["case"]["assessment"]["premises"] == {}
	assert document["case"]["definitions"] == []


def test_exact_neutral_is_a_value_and_absence_is_unknown() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	neutral = runner.run_case(
		"neutral",
		AssessedCase.from_entries(
			"neutral",
			{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
		),
	)
	absent = runner.run_case("absent", AssessedCase.from_entries("absent", {}))
	neutral_entry = build_profile_result_document(neutral)["verdicts"]["Rawlsian"]
	absent_entry = build_profile_result_document(absent)["verdicts"]["Rawlsian"]
	assert neutral_entry["status"] == "determined"
	assert neutral_entry["value"] == "Just"
	assert neutral_entry["core"] == "GOOD"
	assert absent_entry["status"] == "undetermined"
	assert absent_entry["missing"] == ["cooperative_outcome.societal_trust_change"]


def test_constraints_and_inapplicability_are_preserved() -> None:
	runner = MoralEngineRunner(select=["rawlsian", "ethics_of_care"])
	case = AssessedCase.from_entries(
		"partial",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				IntegerRange(maximum=-1)
			),
			"action_description": Assessment.inapplicable(
				"No action text.", source=AssessmentSource.CONVERTED
			),
		},
	)
	document = build_profile_result_document(runner.run_case("partial", case))
	assert document["verdicts"]["Rawlsian"]["status"] == "undetermined"
	assert document["verdicts"]["Rawlsian"]["constrained"] == [
		"cooperative_outcome.societal_trust_change"
	]
	assert document["verdicts"]["Ethics of Care"]["inapplicable"] == ["action_description"]
	premises = document["case"]["assessment"]["premises"]
	assert premises["cooperative_outcome.societal_trust_change"]["constraint"] == {
		"kind": "integer_range",
		"maximum": -1,
	}
	assert premises["action_description"] == {
		"inapplicable": "No action text.",
		"source": "converted",
	}


def test_provenance_is_preserved_in_the_embedded_assessment() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	case = AssessedCase.from_entries(
		"provenance",
		{
			"cooperative_outcome.societal_trust_change": Assessment.exact(
				-2, source=AssessmentSource.CONVERTED
			)
		},
	)
	document = build_profile_result_document(runner.run_case("provenance", case))
	entry = document["case"]["assessment"]["premises"]["cooperative_outcome.societal_trust_change"]
	assert entry == {"value": -2, "source": "converted"}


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
	case = AssessedCase.from_context(
		load_bundled_case("report_misaddressed"), label="report_misaddressed"
	)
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
			"cooperative_outcome.societal_trust_change": Assessment.exact(0),
			"agent.agent_type": Assessment.exact(AgentType.FRIEND),
		},
	)
	document = build_profile_result_document(runner.run_case("extra", case))
	assert any(
		definition["key"] == "agent.agent_type" for definition in document["case"]["definitions"]
	)
	virtue_care = next(
		check
		for check in document["consistency_definitions"]
		if check["check_id"] == "virtue_care_divergence"
	)
	assert virtue_care["premises"][0]["key"] == "agent.agent_type"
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
	context = load_bundled_case("trolley_switch")
	runner = MoralEngineRunner()
	results = runner.run_engines("trolley_switch", context)
	document = build_result_document("trolley_switch", context, results, runner.consistency_log)
	assert "document" not in document
	assert document["schema_version"] == "1"

	runner.select(["kantian", "rawlsian"])
	selected = runner.run_engines("trolley_switch", context)
	with pytest.raises(ValueError, match="selected profile"):
		build_result_document("trolley_switch", context, selected, runner.consistency_log)
