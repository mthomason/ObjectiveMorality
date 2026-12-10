# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Assessment documents, selected profiles, and readiness discovery."""

from dataclasses import dataclass, replace

import pytest

from morals import (
	PREMISE_DEFINITIONS,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	EngineContract,
	IntegerType,
	KantianMoralValue,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	PremiseContractConflict,
	PremiseDefinition,
	ProfileContract,
	RawlsianMoralValue,
	build_assessment_schema,
	build_profile_result_document,
	builtin_engine_contracts,
	compose_engine_contracts,
	load_assessment_document,
	validate_assessment_document,
	validate_assessment_for,
)


@dataclass(frozen=True)
class TrustPremises:
	societal_trust_change: int


TRUST_CONTRACT = EngineContract(
	engine_id="trust_probe",
	display_name="Trust Probe",
	version="1",
	verdict_type=RawlsianMoralValue,
	premise_type=TrustPremises,
	bindings=(
		PremiseBinding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"A trust probe.",
		),
	),
)


def _conflicting_contract() -> EngineContract:
	conflicting = replace(PREMISE_SOCIETAL_TRUST_CHANGE, version="2")
	return EngineContract(
		engine_id="conflicting_probe",
		display_name="Conflicting Probe",
		version="1",
		verdict_type=RawlsianMoralValue,
		premise_type=TrustPremises,
		bindings=(
			PremiseBinding(
				conflicting,
				"societal_trust_change",
				"A conflicting trust probe.",
			),
		),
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


def _document(premises: dict[str, object]) -> dict[str, object]:
	return {
		"format": "objective-morality-assessment",
		"version": "1",
		"label": "probe",
		"premises": premises,
	}


def _rawlsian_document() -> dict[str, object]:
	return _document(
		{
			"rawlsian.equal_basic_liberties": {"value": True},
			"rawlsian.fair_value_of_political_liberties": {"value": True},
			"rawlsian.fair_equality_of_opportunity": {"value": True},
			"rawlsian.least_advantaged_position": {"value": 1},
			"rawlsian.best_alternative_least_advantaged_position": {"value": 1},
		}
	)


def test_readiness_uses_only_the_selected_engines_premises() -> None:
	document = _rawlsian_document()
	rawlsian = validate_assessment_for(document, ["rawlsian"])
	assert rawlsian["errors"] == []
	assert rawlsian["readiness"] == {"rawlsian": {"ready": True}}

	kantian = validate_assessment_for(document, ["kantian"])
	assert kantian["readiness"]["kantian"]["ready"] is False
	assert set(kantian["readiness"]["kantian"]["missing"]) == {
		"kantian.maxim_fails_conception",
		"kantian.maxim_fails_will",
		"kantian.omission_fails_conception",
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	}

	both = validate_assessment_for(document, ["Rawlsian", "kantian"])
	assert both["readiness"]["rawlsian"]["ready"] is True
	assert both["readiness"]["kantian"]["ready"] is False


def test_readiness_reports_constraints_and_inapplicability() -> None:
	document = _document(
		{
			"rawlsian.equal_basic_liberties": {"value": True},
			"rawlsian.fair_value_of_political_liberties": {"value": True},
			"rawlsian.fair_equality_of_opportunity": {"value": True},
			"rawlsian.least_advantaged_position": {
				"constraint": {"kind": "integer_range", "maximum": 2}
			},
			"rawlsian.best_alternative_least_advantaged_position": {"value": 1},
			"trust_impact.impact_type": {"inapplicable": "No relationship is affected."},
		}
	)
	report = validate_assessment_for(document, ["rawlsian", "ethics_of_care"])
	assert report["errors"] == []
	assert report["readiness"]["rawlsian"]["constrained"] == ["rawlsian.least_advantaged_position"]
	assert "trust_impact.impact_type" in report["readiness"]["ethics_of_care"]["inapplicable"]


def test_readiness_accepts_a_profile_contract() -> None:
	profile = compose_engine_contracts([SCORE_CONTRACT])
	report = validate_assessment_for(
		_document({"custom.score": {"value": 1}}),
		["score_engine"],
		contracts=profile,
	)
	assert report["errors"] == []
	assert report["readiness"] == {"score_engine": {"ready": True}}


def test_an_empty_document_reports_every_selected_premise_as_missing() -> None:
	report = validate_assessment_for(_document({}), ["rawlsian"])
	assert report["errors"] == []
	readiness = report["readiness"]["rawlsian"]
	assert readiness["ready"] is False
	assert readiness["missing"] == [
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	]


def test_invalid_documents_and_unknown_engines_are_reported() -> None:
	invalid = _document({"consequences.net_utility": {"value": "not an integer"}})
	report = validate_assessment_for(invalid, ["rawlsian"])
	assert report["errors"]
	assert report["readiness"] == {}

	unknown = validate_assessment_for(_document({}), ["missing"])
	assert unknown["errors"]
	assert "available IDs" in unknown["errors"][0]
	assert unknown["readiness"] == {}

	with pytest.raises(TypeError, match="sequence"):
		validate_assessment_for(_document({}), "rawlsian")


def test_custom_contracts_supply_their_definitions() -> None:
	document = _document({"custom.score": {"value": 3}})
	report = validate_assessment_for(document, ["score_engine"], contracts=[SCORE_CONTRACT])
	assert report["errors"] == []
	assert report["readiness"] == {"score_engine": {"ready": True}}

	without = validate_assessment_for(document, ["rawlsian"])
	assert without["errors"]

	profile = compose_engine_contracts([SCORE_CONTRACT])
	assert isinstance(profile, ProfileContract)
	schema = build_assessment_schema(profile)
	assert "custom.score" in schema["properties"]["premises"]["properties"]
	assert "consequences.net_utility" in schema["properties"]["premises"]["properties"]
	assert validate_assessment_document(document, profile) == []
	case = load_assessment_document(document, profile)
	assert case.entry("custom.score") is not None


def test_custom_definitions_flow_into_profile_result_documents() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Score Engine", ScoreEngine())
	runner.select(["score_engine"])
	document = _document({"custom.score": {"value": -1}})
	profile = compose_engine_contracts([SCORE_CONTRACT])
	case = load_assessment_document(document, profile)
	result = runner.run_case("score action", case)
	output = build_profile_result_document(result)
	assert output["verdicts"]["Score Engine"]["value"] == "Impermissible"
	assert output["profile"]["engines"][0]["canonical"] is False
	assert any(
		premise["key"] == "custom.score" and premise["semantics_id"] == "custom.score.v1"
		for premise in output["profile"]["premises"]
	)


def test_incompatible_definitions_are_reported_not_merged() -> None:
	report = validate_assessment_for(
		_document({}),
		["trust_probe", "conflicting_probe"],
		contracts=[TRUST_CONTRACT, _conflicting_contract()],
	)
	assert report["readiness"] == {}
	assert any("conflicts" in error or "differing fields" in error for error in report["errors"])


def test_an_incompatible_builtin_redefinition_is_rejected_everywhere() -> None:
	profile = compose_engine_contracts([_conflicting_contract()])
	with pytest.raises(PremiseContractConflict):
		build_assessment_schema(profile)
	report = validate_assessment_for(_document({}), ["conflicting_probe"], contracts=profile)
	assert report["readiness"] == {}
	assert report["errors"]


def test_the_default_schema_still_contains_every_builtin_definition() -> None:
	schema = build_assessment_schema()
	properties = schema["properties"]["premises"]["properties"]
	canonical = {
		binding.definition.key
		for contract in builtin_engine_contracts()
		for binding in contract.bindings
	}
	assert set(properties) == set(PREMISE_DEFINITIONS) | canonical
