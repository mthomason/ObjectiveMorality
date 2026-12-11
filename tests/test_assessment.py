# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Assessed cases: unknown, exact, constrained, inapplicable, and immutable."""

from types import MappingProxyType

import pytest
from legacy_cases import legacy_case_names, load_legacy_case

from morals import (
	ASSESSMENT_FORMAT,
	ASSESSMENT_SCHEMA_VERSION,
	AssessedCase,
	Assessment,
	AssessmentKind,
	AssessmentSource,
	ComparisonCompleteness,
	ImpactSubject,
	IntegerRange,
	IntegerType,
	MoralContext,
	MoralEngineRunner,
	MoralValue,
	PremiseDefinition,
	RawlsianInstitutionalVerdict,
	RelationshipType,
	TimeHorizon,
	UtilitarianAggregationRule,
	UtilitarianMoralValue,
	UtilitarianValueTheory,
	ValueSet,
	assessment_document_from_case,
	build_assessment_schema,
	builtin_engine_contract,
	load_assessment_document,
	validate_assessment_document,
)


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


def test_unknown_is_absence_not_a_default() -> None:
	case = AssessedCase.from_entries("empty", {})
	assert case.entry("consequences.net_utility") is None
	assert case.assessed_keys() == ()
	assert case.to_document()["premises"] == {}
	zero = AssessedCase.from_entries(
		"zero",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
	)
	zero_entry = zero.entry("cooperative_outcome.societal_trust_change")
	assert zero_entry is not None
	assert zero_entry.value == 0
	assert zero.to_document() != case.to_document()


def test_exact_neutral_is_a_value_not_a_neutral_verdict() -> None:
	case = AssessedCase.from_entries(
		"neutral_premise",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
	)
	assessment = case.entry("cooperative_outcome.societal_trust_change")
	assert assessment is not None
	assert assessment.value == 0

	rawlsian = builtin_engine_contract("rawlsian")
	case = AssessedCase.from_entries(
		"neutral_premise",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			"rawlsian.least_advantaged_position": Assessment.exact(0),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.exact(0),
		},
		rawlsian.may_read,
	)
	verdict = (
		MoralEngineRunner(select=["rawlsian"])
		.run_case("neutral_premise", case)
		.decision("rawlsian")
		.value
	)
	assert verdict is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE
	assert verdict.to_core() is MoralValue.GOOD


def test_utilitarian_exact_zero_is_a_value_not_an_absence() -> None:
	utilitarian = builtin_engine_contract("utilitarian")
	case = AssessedCase.from_entries(
		"neutral",
		{
			"consequences.net_utility": Assessment.exact(0),
			"utilitarian.alternative_utilities": Assessment.exact(()),
			"utilitarian.comparison_completeness": Assessment.exact(
				ComparisonCompleteness.COMPLETE
			),
			"utilitarian.value_theory": Assessment.exact(UtilitarianValueTheory.HEDONISTIC),
			"utilitarian.aggregation_rule": Assessment.exact(UtilitarianAggregationRule.TOTAL),
		},
		utilitarian.may_read,
	)
	verdict = (
		MoralEngineRunner(select=["utilitarian"])
		.run_case("neutral", case)
		.decision("utilitarian")
		.value
	)
	assert verdict is UtilitarianMoralValue.TRIVIALLY_OPTIMAL
	assert verdict.to_core() is MoralValue.GOOD


def test_boolean_premises_have_no_neutral_value() -> None:
	with pytest.raises(ValueError, match="expected a boolean"):
		AssessedCase.from_entries(
			"bad",
			{"universalized_result.self_collapse": Assessment.exact(0)},
		)


def test_assessment_construction_invariants() -> None:
	with pytest.raises(ValueError, match="needs a value"):
		Assessment(AssessmentKind.EXACT)
	with pytest.raises(ValueError, match="cannot carry"):
		Assessment(AssessmentKind.EXACT, value=1, reason="why")
	with pytest.raises(ValueError, match="needs a constraint"):
		Assessment(AssessmentKind.CONSTRAINED)
	with pytest.raises(ValueError, match="needs a non-empty reason"):
		Assessment(AssessmentKind.INAPPLICABLE, reason="")
	with pytest.raises(ValueError, match="cannot carry"):
		Assessment(AssessmentKind.INAPPLICABLE, value=1, reason="why")
	with pytest.raises(TypeError, match="AssessmentKind"):
		Assessment("exact", value=1)  # type: ignore[arg-type]
	with pytest.raises(TypeError, match="AssessmentSource"):
		Assessment(AssessmentKind.EXACT, value=1, source="supplied")  # type: ignore[arg-type]


def test_assessed_case_validates_keys_and_values() -> None:
	with pytest.raises(ValueError, match="Unknown premise key"):
		AssessedCase.from_entries("bad", {"not.a.premise": Assessment.exact(1)})
	with pytest.raises(ValueError, match="expected an integer"):
		AssessedCase.from_entries("bad", {"consequences.net_utility": Assessment.exact("1")})
	with pytest.raises(ValueError, match="expected an integer"):
		AssessedCase.from_entries("bad", {"consequences.net_utility": Assessment.exact(True)})
	with pytest.raises(TypeError, match="label"):
		AssessedCase(1, {}, {})  # type: ignore[arg-type]


def test_direct_construction_validates_definitions() -> None:
	with pytest.raises(TypeError, match="PremiseDefinition"):
		AssessedCase("bad", {}, {"bad": object()})  # type: ignore[dict-item]


def test_from_context_rejects_custom_premises() -> None:
	with pytest.raises(ValueError, match="cannot supply custom premise"):
		AssessedCase.from_context(MoralContext(), definitions=[_custom_definition()])


def test_exact_value_outside_the_domain_is_rejected() -> None:
	with pytest.raises(ValueError, match="outside"):
		AssessedCase.from_entries(
			"bad",
			{"test.score": Assessment.exact(-1)},
			[_custom_definition()],
		)


def test_deep_immutability_and_mutation_isolation() -> None:
	relationships = [
		RelationshipType.FRIEND_FRIEND,
		RelationshipType.SPOUSE_SPOUSE,
		RelationshipType.FRIEND_FRIEND,
	]
	impact = {ImpactSubject.FRIEND: 2, ImpactSubject.STRANGER: -1}
	case = AssessedCase.from_entries(
		"immutable",
		{
			"trust_impact.relationships_affected": Assessment.exact(relationships),
			"consequences.individual_impact": Assessment.exact(impact),
		},
	)
	relationships.append(RelationshipType.STRANGER_STRANGER)
	impact[ImpactSubject.FRIEND] = 99

	relationship_value = case.entry("trust_impact.relationships_affected")
	impact_value = case.entry("consequences.individual_impact")
	assert relationship_value is not None
	assert impact_value is not None
	assert relationship_value.value == (
		RelationshipType.FRIEND_FRIEND,
		RelationshipType.SPOUSE_SPOUSE,
		RelationshipType.FRIEND_FRIEND,
	)
	assert isinstance(relationship_value.value, tuple)
	assert isinstance(impact_value.value, MappingProxyType)
	assert impact_value.value[ImpactSubject.FRIEND] == 2
	with pytest.raises(TypeError):
		impact_value.value[ImpactSubject.FRIEND] = 99  # type: ignore[index]
	with pytest.raises(TypeError):
		case.entries["universalized_result.self_collapse"] = Assessment.exact(False)  # type: ignore[index]
	with pytest.raises(TypeError):
		case.definitions["other"] = _custom_definition()  # type: ignore[index]


def test_collection_order_and_multiplicity_are_preserved() -> None:
	values = (
		RelationshipType.FRIEND_FRIEND,
		RelationshipType.SPOUSE_SPOUSE,
		RelationshipType.FRIEND_FRIEND,
	)
	case = AssessedCase.from_entries(
		"order",
		{"trust_impact.relationships_affected": Assessment.exact(values)},
	)
	entry = case.entry("trust_impact.relationships_affected")
	assert entry is not None
	assert entry.value == values
	document = case.to_document()
	assert document["premises"]["trust_impact.relationships_affected"]["value"] == [
		"FRIEND_FRIEND",
		"SPOUSE_SPOUSE",
		"FRIEND_FRIEND",
	]


def test_constrained_and_inapplicable_entries() -> None:
	case = AssessedCase.from_entries(
		"partial",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				IntegerRange(maximum=-1)
			),
			"duty_assessment.duties_upheld": Assessment.inapplicable(
				"The scenario is not framed in Rossian duty terms."
			),
		},
	)
	document = case.to_document()
	assert document["premises"]["cooperative_outcome.societal_trust_change"] == {
		"constraint": {"kind": "integer_range", "maximum": -1}
	}
	assert document["premises"]["duty_assessment.duties_upheld"] == {
		"inapplicable": "The scenario is not framed in Rossian duty terms."
	}
	assert load_assessment_document(document).entries == case.entries


def test_constraints_must_be_valid_and_intersect_the_domain() -> None:
	with pytest.raises(ValueError, match="minimum"):
		IntegerRange(minimum=2, maximum=1)
	with pytest.raises(TypeError, match="integer"):
		IntegerRange(minimum=True)
	with pytest.raises(ValueError, match="at least one"):
		ValueSet(())

	definition = _custom_definition()
	with pytest.raises(ValueError, match="no admissible value"):
		AssessedCase.from_entries(
			"bad",
			{"test.score": Assessment.constrained(IntegerRange(maximum=-1))},
			[definition],
		)
	with pytest.raises(ValueError, match="outside"):
		AssessedCase.from_entries(
			"bad",
			{"test.score": Assessment.constrained(ValueSet((-1,)))},
			[definition],
		)
	case = AssessedCase.from_entries(
		"good",
		{"test.score": Assessment.constrained(IntegerRange(minimum=1))},
		[definition],
	)
	assert case.entry("test.score") is not None


def test_from_context_is_all_exact_and_converted() -> None:
	context = load_legacy_case("trolley_switch")
	case = AssessedCase.from_context(context)
	assert len(case.entries) == 18
	assert all(
		assessment.kind is AssessmentKind.EXACT and assessment.source is AssessmentSource.CONVERTED
		for assessment in case.entries.values()
	)
	time_horizon = case.entry("consequences.time_horizon")
	assert time_horizon is not None
	assert time_horizon.value is context.consequences.time_horizon
	relationships = case.entry("trust_impact.relationships_affected")
	assert relationships is not None
	assert relationships.value == tuple(context.trust_impact.relationships_affected)
	impact = case.entry("consequences.individual_impact")
	assert impact is not None
	assert impact.value is not None
	assert dict(impact.value) == context.consequences.individual_impact


def test_all_bundled_cases_round_trip() -> None:
	for name in legacy_case_names():
		case = AssessedCase.from_context(load_legacy_case(name), label=name)
		document = assessment_document_from_case(case)
		assert validate_assessment_document(document) == [], name
		assert load_assessment_document(document).entries == case.entries, name


def test_provenance_round_trips_for_all_assessment_kinds() -> None:
	case = AssessedCase.from_entries(
		"provenance",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				IntegerRange(maximum=-1), source=AssessmentSource.CONVERTED
			),
			"duty_assessment.duties_upheld": Assessment.inapplicable(
				"No Rossian duty framing.", source=AssessmentSource.CONVERTED
			),
		},
	)
	document = assessment_document_from_case(case)
	assert document["premises"]["cooperative_outcome.societal_trust_change"]["source"] == (
		"converted"
	)
	assert document["premises"]["duty_assessment.duties_upheld"]["source"] == "converted"
	loaded = load_assessment_document(document)
	assert loaded.entries == case.entries


def test_from_context_validates_the_label() -> None:
	with pytest.raises(TypeError, match="label"):
		AssessedCase.from_context(MoralContext(), label=1)  # type: ignore[arg-type]


def test_document_round_trip_preserves_values_and_source() -> None:
	original = AssessedCase.from_context(load_legacy_case("trolley_fat_man"), label="fat")
	document = assessment_document_from_case(original)
	assert document["format"] == ASSESSMENT_FORMAT
	assert document["version"] == ASSESSMENT_SCHEMA_VERSION
	assert document["label"] == "fat"
	assert validate_assessment_document(document) == []
	loaded = load_assessment_document(document)
	assert loaded.label == "fat"
	assert loaded.entries == original.entries


def test_partial_document_round_trip() -> None:
	original = AssessedCase.from_entries(
		"partial",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(ValueSet((-2, -1))),
			"agent.agent_type": Assessment.inapplicable("No agent role in this test."),
			"consequences.time_horizon": Assessment.exact(TimeHorizon.LONG),
		},
	)
	document = assessment_document_from_case(original)
	loaded = load_assessment_document(document)
	assert loaded.entries == original.entries
	assert document["premises"]["cooperative_outcome.societal_trust_change"] == {
		"constraint": {"kind": "value_set", "values": [-2, -1]}
	}


def test_enum_value_set_round_trip() -> None:
	case = AssessedCase.from_entries(
		"enum",
		{
			"consequences.time_horizon": Assessment.constrained(
				ValueSet((TimeHorizon.SHORT, TimeHorizon.MEDIUM))
			)
		},
	)
	document = assessment_document_from_case(case)
	assert document["premises"]["consequences.time_horizon"]["constraint"]["values"] == [
		"SHORT",
		"MEDIUM",
	]
	loaded = load_assessment_document(document)
	entry = loaded.entry("consequences.time_horizon")
	assert entry is not None
	assert entry.constraint == ValueSet((TimeHorizon.SHORT, TimeHorizon.MEDIUM))


def test_custom_definitions_and_schema_do_not_mutate_builtins() -> None:
	definition = _custom_definition()
	case = AssessedCase.from_entries(
		"custom",
		{"test.score": Assessment.exact(3)},
		[definition],
	)
	document = assessment_document_from_case(case)
	assert validate_assessment_document(document, [definition]) == []
	assert load_assessment_document(document, [definition]).entries == case.entries
	schema = build_assessment_schema([definition])
	assert set(schema["properties"]["premises"]["properties"]) == {"test.score"}
	assert "test.score" not in build_assessment_schema()["properties"]["premises"]["properties"]


def test_custom_definition_does_not_leak_into_builtin_mapping() -> None:
	from morals import PREMISE_DEFINITIONS

	before = set(PREMISE_DEFINITIONS)
	AssessedCase.from_entries(
		"custom",
		{"test.score": Assessment.exact(1)},
		[_custom_definition()],
	)
	assert set(PREMISE_DEFINITIONS) == before


def test_assessment_case_is_deterministic() -> None:
	first = AssessedCase.from_entries(
		"det",
		{
			"universalized_result.self_collapse": Assessment.exact(False),
			"consequences.net_utility": Assessment.constrained(IntegerRange(minimum=1)),
		},
	)
	second = AssessedCase.from_entries(
		"det",
		{
			"universalized_result.self_collapse": Assessment.exact(False),
			"consequences.net_utility": Assessment.constrained(IntegerRange(minimum=1)),
		},
	)
	assert first == second
	assert first.to_document() == second.to_document()
