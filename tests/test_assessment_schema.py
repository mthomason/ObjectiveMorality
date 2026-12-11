# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The assessment document schema, validator, and JSON boundary."""

from typing import Any

import jsonschema
import pytest
from legacy_cases import load_legacy_case

from morals import (
	ASSESSMENT_FORMAT,
	ASSESSMENT_SCHEMA_VERSION,
	AssessedCase,
	ImpactSubject,
	IntegerRange,
	IntegerType,
	MoralEngineRunner,
	PremiseDefinition,
	assessment_document_from_case,
	build_assessment_schema,
	load_assessment_document,
	validate_assessment_document,
)

ROOT = "https://om.everydayapps.com/schemas/assessment-v1.json"


def _document(premises: dict[str, Any]) -> dict[str, Any]:
	return {
		"format": ASSESSMENT_FORMAT,
		"version": ASSESSMENT_SCHEMA_VERSION,
		"premises": premises,
	}


def _accepts(document: Any) -> bool:
	try:
		jsonschema.Draft7Validator(build_assessment_schema()).validate(document)
	except jsonschema.ValidationError:
		return False
	return True


def _custom_definition() -> PremiseDefinition:
	return PremiseDefinition(
		key="test.score",
		title="Score",
		description="A test-only score.",
		semantics="A nonnegative test score.",
		semantics_id="test.score.v1",
		owner="test",
		value_type=IntegerType(),
		domain_note="A nonnegative integer.",
		domain_constraint=IntegerRange(minimum=0),
	)


def test_schema_is_valid_draft7_and_versioned() -> None:
	schema = build_assessment_schema()
	jsonschema.Draft7Validator.check_schema(schema)
	assert schema["$schema"] == "https://json-schema.org/draft-07/schema#"
	assert schema["$id"] == ROOT
	assert schema["properties"]["format"]["const"] == ASSESSMENT_FORMAT
	assert schema["properties"]["version"]["const"] == ASSESSMENT_SCHEMA_VERSION
	properties = schema["properties"]["premises"]["properties"]
	# The default schema accepts both the legacy version-1 definitions and every
	# canonical 0.8 definition.
	assert "action_description" in properties
	assert "kantian.maxim_fails_conception" in properties
	assert "rawlsian.equal_basic_liberties" in properties
	assert len(properties) >= 18


def test_valid_documents_pass_both_validators() -> None:
	context = load_legacy_case("trolley_switch")
	complete = assessment_document_from_case(AssessedCase.from_context(context))
	partial = _document(
		{
			"cooperative_outcome.societal_trust_change": {
				"constraint": {"kind": "integer_range", "maximum": -1}
			},
			"consequences.time_horizon": {
				"constraint": {"kind": "value_set", "values": ["SHORT", "MEDIUM"]}
			},
			"duty_assessment.duties_upheld": {"inapplicable": "No Rossian duty framing."},
			"consequences.individual_impact": {"value": {"FRIEND": 2, "STRANGER": -1}},
			"trust_impact.relationships_affected": {"value": ["FRIEND_FRIEND", "SPOUSE_SPOUSE"]},
		}
	)
	for document in (complete, partial):
		assert validate_assessment_document(document) == []
		assert _accepts(document)


def test_empty_premises_is_valid_because_unknown_is_allowed() -> None:
	document = _document({})
	assert validate_assessment_document(document) == []
	assert _accepts(document)
	loaded = load_assessment_document(document)
	assert loaded.assessed_keys() == ()
	assert loaded.label == ""


def test_public_loader_rejects_a_bad_family_identity() -> None:
	with pytest.raises(ValueError):
		load_assessment_document({"format": "wrong", "version": "1", "premises": {}})


def test_unknown_keys_and_bad_family_identity_are_rejected() -> None:
	assert validate_assessment_document(_document({"not.a.premise": {"value": 1}}))
	assert validate_assessment_document({"format": "wrong", "version": "1", "premises": {}})
	assert validate_assessment_document(
		{"format": ASSESSMENT_FORMAT, "version": "2", "premises": {}}
	)
	assert validate_assessment_document({"format": ASSESSMENT_FORMAT, "premises": {}})
	assert validate_assessment_document([])


def test_wrong_value_types_are_rejected_precisely() -> None:
	assert any(
		"expected an integer" in error
		for error in validate_assessment_document(
			_document({"consequences.net_utility": {"value": "1"}})
		)
	)
	assert any(
		"expected an integer" in error
		for error in validate_assessment_document(
			_document({"consequences.net_utility": {"value": True}})
		)
	)


def test_integral_float_is_the_documented_schema_runtime_difference() -> None:
	document = _document({"consequences.net_utility": {"value": 4.0}})
	assert _accepts(document)
	errors = validate_assessment_document(document)
	assert errors
	assert any("expected an integer" in error for error in errors)


def test_float_diagnostic_does_not_repeat_the_field_path() -> None:
	errors = validate_assessment_document(_document({"consequences.net_utility": {"value": 4.0}}))
	assert errors == ["$.premises.consequences.net_utility.value: expected an integer; got float"]


def test_a_wrong_constraint_kind_names_the_kind_and_type() -> None:
	errors = validate_assessment_document(
		_document(
			{
				"universalized_result.self_collapse": {
					"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 1}
				}
			}
		)
	)
	assert errors == [
		"$.premises.universalized_result.self_collapse.constraint: "
		"an integer_range is not valid for BooleanType"
	]


def test_invalid_constraints_are_rejected() -> None:
	assert validate_assessment_document(
		_document(
			{
				"consequences.net_utility": {
					"constraint": {
						"kind": "integer_range",
						"minimum": 1,
						"maximum": 0,
					}
				}
			}
		)
	)
	assert validate_assessment_document(
		_document({"consequences.net_utility": {"constraint": {"kind": "value_set", "values": []}}})
	)
	assert validate_assessment_document(
		_document(
			{
				"trust_impact.relationships_affected": {
					"constraint": {
						"kind": "value_set",
						"values": ["FRIEND_FRIEND"],
					}
				}
			}
		)
	)


def test_a_schema_valid_but_unconstructible_range_is_rejected_precisely() -> None:
	document = _document(
		{
			"consequences.net_utility": {
				"constraint": {
					"kind": "integer_range",
					"minimum": 1,
					"maximum": 0,
				}
			}
		}
	)
	# Draft-07 accepts the two integer bounds; construction rejects the interval.
	assert _accepts(document)
	errors = validate_assessment_document(document)
	assert errors == [
		"$.premises.consequences.net_utility.constraint: "
		"IntegerRange minimum must not exceed maximum"
	]
	with pytest.raises(ValueError, match="consequences.net_utility"):
		load_assessment_document(document)


def test_independent_constraint_and_schema_errors_are_both_reported() -> None:
	document = _document(
		{
			"universalized_result.self_collapse": {
				"constraint": {"kind": "integer_range", "minimum": 0}
			},
			"not.a.premise": {"value": True},
		}
	)
	errors = validate_assessment_document(document)
	assert any("an integer_range is not valid for BooleanType" in error for error in errors)
	assert any("not.a.premise" in error and "unexpected field" in error for error in errors)
	assert len(errors) == 2


def test_a_malformed_constraint_is_not_concealed_by_a_schema_error() -> None:
	document = _document(
		{
			"consequences.net_utility": {
				"constraint": {
					"kind": "integer_range",
					"minimum": 1,
					"maximum": 0,
				}
			},
			"not.a.premise": {"value": True},
		}
	)
	errors = validate_assessment_document(document)
	assert any("minimum must not exceed maximum" in error for error in errors)
	assert any("not.a.premise" in error for error in errors)
	assert len(errors) == 2


def test_a_valid_incomplete_assessment_remains_acceptable() -> None:
	document = _document(
		{"consequences.net_utility": {"constraint": {"kind": "integer_range", "minimum": 0}}}
	)
	assert validate_assessment_document(document) == []
	loaded = load_assessment_document(document)
	assert loaded.assessed_keys() == ("consequences.net_utility",)


def test_a_valid_incomplete_assessment_can_establish_a_partial_basis() -> None:
	document = _document({"kantian.maxim_fails_conception": {"value": True}})
	assert validate_assessment_document(document) == []
	runner = MoralEngineRunner(select=["kantian"])
	decision = runner.run_case(
		"A maxim cannot be universalized.",
		load_assessment_document(document),
	).decisions[0]
	assert decision.partial_basis is True
	assert str(decision.value) == "Impermissible_Perfect_Duty"


def test_constraint_errors_name_the_premise() -> None:
	errors = validate_assessment_document(
		_document(
			{
				"consequences.net_utility": {
					"constraint": {
						"kind": "integer_range",
						"minimum": 1,
						"maximum": 0,
					}
				}
			}
		)
	)
	assert any("consequences.net_utility" in error for error in errors)
	errors = validate_assessment_document(
		_document({"consequences.net_utility": {"constraint": {"kind": "value_set", "values": []}}})
	)
	assert any("consequences.net_utility" in error and "at least 1" in error for error in errors)


def test_domain_constraint_is_projected_into_the_schema() -> None:
	definition = _custom_definition()
	schema = build_assessment_schema([definition])
	validator = jsonschema.Draft7Validator(schema)
	assert not validator.is_valid(_document({"test.score": {"value": -1}}))
	assert not validator.is_valid(
		_document({"test.score": {"constraint": {"kind": "value_set", "values": [-1]}}})
	)
	assert validator.is_valid(_document({"test.score": {"value": 3}}))
	assert validate_assessment_document(_document({"test.score": {"value": -1}}), [definition])


def test_build_assessment_schema_returns_a_mutable_copy() -> None:
	first = build_assessment_schema()
	second = build_assessment_schema()
	assert first == second
	first["title"] = "changed"
	assert build_assessment_schema()["title"] == "Objective Morality assessment"


def test_conflicting_entry_forms_are_rejected() -> None:
	document = _document(
		{
			"consequences.net_utility": {
				"value": 1,
				"inapplicable": "Also not applicable.",
			}
		}
	)
	assert validate_assessment_document(document)
	with pytest.raises(ValueError):
		load_assessment_document(document)


def test_domain_intersection_is_a_runtime_check() -> None:
	definition = _custom_definition()
	document = _document({"test.score": {"constraint": {"kind": "integer_range", "maximum": -1}}})
	assert validate_assessment_document(document, [definition])
	with pytest.raises(ValueError, match="no admissible value"):
		load_assessment_document(document, [definition])


def test_malformed_entries_are_rejected() -> None:
	assert validate_assessment_document(
		_document({"consequences.net_utility": {"value": 1, "reason": "extra"}})
	)
	assert validate_assessment_document(
		_document({"consequences.net_utility": {"constraint": {"kind": "unknown"}}})
	)
	assert validate_assessment_document(
		_document({"consequences.net_utility": {"inapplicable": ""}})
	)
	assert validate_assessment_document(
		_document({"consequences.net_utility": {"value": 1, "source": "other"}})
	)


def test_complete_case_conversion_round_trips() -> None:
	context = load_legacy_case("tell_a_lie")
	case = AssessedCase.from_context(context)
	document = assessment_document_from_case(case)
	assert validate_assessment_document(document) == []
	loaded = load_assessment_document(document)
	assert loaded.entries == case.entries
	time_horizon = loaded.entry("consequences.time_horizon")
	assert time_horizon is not None
	assert time_horizon.value is context.consequences.time_horizon


def test_mapping_keys_are_converted_at_the_json_boundary() -> None:
	document = _document({"consequences.individual_impact": {"value": {"FRIEND": 2}}})
	loaded = load_assessment_document(document)
	entry = loaded.entry("consequences.individual_impact")
	assert entry is not None
	assert entry.value is not None
	assert dict(entry.value) == {ImpactSubject.FRIEND: 2}
	assert assessment_document_from_case(loaded)["premises"]["consequences.individual_impact"] == {
		"value": {"FRIEND": 2}
	}


def test_collection_order_survives_the_document_boundary() -> None:
	document = _document(
		{
			"trust_impact.relationships_affected": {
				"value": ["FRIEND_FRIEND", "SPOUSE_SPOUSE", "FRIEND_FRIEND"]
			}
		}
	)
	loaded = load_assessment_document(document)
	entry = loaded.entry("trust_impact.relationships_affected")
	assert entry is not None
	assert entry.value is not None
	assert [relationship.name for relationship in entry.value] == [
		"FRIEND_FRIEND",
		"SPOUSE_SPOUSE",
		"FRIEND_FRIEND",
	]


def test_custom_definitions_are_included_without_global_mutation() -> None:
	definition = _custom_definition()
	schema = build_assessment_schema([definition])
	assert set(schema["properties"]["premises"]["properties"]) == {"test.score"}
	document = _document({"test.score": {"value": 3}})
	assert validate_assessment_document(document, [definition]) == []
	loaded = load_assessment_document(document, [definition])
	entry = loaded.entry("test.score")
	assert entry is not None
	assert entry.value == 3
	assert "test.score" not in build_assessment_schema()["properties"]["premises"]["properties"]


def test_inapplicable_reason_must_be_a_string() -> None:
	document = _document({"consequences.net_utility": {"inapplicable": 1}})
	assert validate_assessment_document(document)
	with pytest.raises(ValueError):
		load_assessment_document(document)


def test_source_is_preserved() -> None:
	document = _document({"consequences.net_utility": {"value": 1, "source": "converted"}})
	entry = load_assessment_document(document).entry("consequences.net_utility")
	assert entry is not None
	assert entry.source.value == "converted"
	assert assessment_document_from_case(load_assessment_document(document))["premises"][
		"consequences.net_utility"
	] == {"value": 1, "source": "converted"}
