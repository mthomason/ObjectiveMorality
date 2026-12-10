# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The premise contract: definitions, engine bindings, and composition."""

import json
from dataclasses import FrozenInstanceError, replace
from enum import Enum
from pathlib import Path
from typing import Any

import pytest

from morals import (
	BUILTIN_ENGINE_CONTRACTS,
	BUILTIN_PREMISE_DEFINITIONS,
	KANTIAN_CONTRACT,
	PREMISE_CONTRACT_VERSION,
	PREMISE_DEFINITIONS,
	BooleanType,
	EngineContract,
	EnumType,
	IntegerRange,
	IntegerType,
	KantianMoralValue,
	MoralContext,
	PremiseBinding,
	PremiseContractConflict,
	PremiseDefinition,
	ProfileContract,
	ProfilePremise,
	ValueSet,
	builtin_engine_contract,
	builtin_engine_contracts,
	compose_engine_contracts,
	definition_mapping,
	premise_definition,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "premise_contract.json"

EXPECTED_KEYS = (
	"action_description",
	"universalized_result.self_collapse",
	"universalized_result.contradiction_in_will",
	"consequences.net_flourishing",
	"consequences.net_utility",
	"consequences.power_expression",
	"consequences.time_horizon",
	"consequences.individual_impact",
	"cooperative_outcome.stable",
	"cooperative_outcome.societal_trust_change",
	"trust_impact.breach",
	"trust_impact.relationships_affected",
	"trust_impact.impact_type",
	"agent.agent_type",
	"agent.virtues",
	"agent.vices",
	"duty_assessment.duties_upheld",
	"duty_assessment.duties_violated",
)

EXPECTED_ENGINE_FIELDS = {
	"kantian": {
		"maxim_fails_conception",
		"maxim_fails_will",
		"omission_fails_conception",
		"humanity_used_merely_as_means",
		"humanity_end_adopted",
		"motive",
	},
	"utilitarian": {
		"net_utility",
		"alternative_utilities",
		"comparison_completeness",
		"value_theory",
		"aggregation_rule",
	},
	"aristotelian": {
		"action_mean",
		"coercion",
		"knowledge",
		"for_its_own_sake",
		"stable_disposition",
		"desire_alignment",
	},
	"contractualist": {
		"principle",
		"alternative_principle",
		"objection_burdens",
		"alternative_burdens",
		"standing",
		"objection_reasonableness",
		"informed",
		"unforced",
		"general",
	},
	"rossian": {
		"duties_upheld",
		"duties_violated",
		"upheld_degrees",
		"violated_degrees",
	},
	"nietzschean": {
		"self_reverence",
		"creative_overflow",
		"ressentiment",
		"herd_conformity",
		"life_denial",
		"rank_order",
		"appropriation",
	},
	"ethics_of_care": {
		"impact_type",
		"relationships_affected",
		"individual_impact",
	},
	"rawlsian": {
		"equal_basic_liberties",
		"fair_value_of_political_liberties",
		"fair_equality_of_opportunity",
		"least_advantaged_position",
		"best_alternative_least_advantaged_position",
	},
}


def _lookup(document: dict[str, Any], key: str) -> Any:
	current: Any = document
	for segment in key.split("."):
		current = current[segment]
	return current


def _base_definition() -> PremiseDefinition:
	return PremiseDefinition(
		key="test.value",
		title="Test value",
		description="A value used only by the contract tests.",
		semantics="A test-only integer premise.",
		semantics_id="test.value.v1",
		owner="test",
		value_type=IntegerType(),
		domain_note="Any integer.",
	)


def _contract(engine_id: str, definition: PremiseDefinition) -> EngineContract:
	return EngineContract(
		engine_id=engine_id,
		display_name=engine_id.title(),
		version="1",
		verdict_type=KantianMoralValue,
		bindings=(PremiseBinding(definition, "value", "A test interpretation."),),
	)


def _machine_manifest() -> dict[str, Any]:
	return {
		"contract_version": PREMISE_CONTRACT_VERSION,
		"definitions": [definition.machine_dict() for definition in BUILTIN_PREMISE_DEFINITIONS],
		"engines": [
			{
				"engine_id": contract.engine_id,
				"display_name": contract.display_name,
				"version": contract.version,
				"verdict_type": contract.verdict_type.__name__,
				"bindings": [
					{
						"premise": binding.definition.key,
						"field_name": binding.field_name,
					}
					for binding in contract.bindings
				],
			}
			for contract in BUILTIN_ENGINE_CONTRACTS
		],
	}


def test_all_eighteen_definitions_are_present() -> None:
	assert len(BUILTIN_PREMISE_DEFINITIONS) == 18
	assert tuple(definition.key for definition in BUILTIN_PREMISE_DEFINITIONS) == EXPECTED_KEYS
	assert set(PREMISE_DEFINITIONS) == set(EXPECTED_KEYS)


def test_definition_keys_and_semantic_ids_are_unique() -> None:
	keys = [definition.key for definition in BUILTIN_PREMISE_DEFINITIONS]
	semantic_ids = [definition.semantics_id for definition in BUILTIN_PREMISE_DEFINITIONS]
	assert len(keys) == len(set(keys))
	assert len(semantic_ids) == len(set(semantic_ids))
	for definition in BUILTIN_PREMISE_DEFINITIONS:
		assert PREMISE_DEFINITIONS[definition.key] is definition
		assert premise_definition(definition.key) is definition


def test_definitions_accept_the_current_complete_case_field_types() -> None:
	document = MoralContext().to_dict()
	for definition in BUILTIN_PREMISE_DEFINITIONS:
		raw = _lookup(document, definition.key)
		value = definition.value_type.from_json_value(raw)
		assert definition.validate_value(value, definition.key) == [], definition.key


def test_engine_contracts_match_the_expected_bindings() -> None:
	canonical = builtin_engine_contracts()
	assert len(canonical) == 28
	by_id = {contract.engine_id: contract for contract in canonical}
	for engine_id, expected_fields in EXPECTED_ENGINE_FIELDS.items():
		contract = by_id[engine_id]
		fields = {binding.field_name for binding in contract.bindings}
		assert fields == expected_fields
		assert contract.may_read == contract.required_for_complete
		for binding in contract.bindings:
			assert binding.interpretation
		assert builtin_engine_contract(engine_id) is contract

	# The legacy constants remain the version-1 classic bindings for historical
	# documents; they are not the live canonical contracts.
	assert [contract.engine_id for contract in BUILTIN_ENGINE_CONTRACTS] == [
		"kantian",
		"utilitarian",
		"aristotelian",
		"contractualist",
		"rossian",
		"nietzschean",
		"ethics_of_care",
		"rawlsian",
	]
	for contract in BUILTIN_ENGINE_CONTRACTS:
		for binding in contract.bindings:
			assert binding.definition.key in PREMISE_DEFINITIONS
			assert binding.interpretation


def test_builtin_contract_fixture_is_current() -> None:
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	assert fixture == _machine_manifest()


def test_compose_builtin_profile_publishes_every_canonical_premise() -> None:
	profile = compose_engine_contracts(builtin_engine_contracts())
	assert profile.engine_ids == tuple(EXPECTED_ENGINE_FIELDS) + (
		"buddhist",
		"confucian",
		"mohist",
		"natural_law",
		"stoic",
		"ubuntu",
		"divine_command",
		"existentialist",
		"islamic_ethics",
		"jewish_ethics",
		"bhagavad_gita",
		"jain",
		"daoist",
		"pragmatist",
		"capabilities",
		"rights_based",
		"discourse_ethics",
		"moral_sentimentalism",
		"environmental_ethics",
		"epicurean",
	)
	keys = [premise.definition.key for premise in profile.premises]
	assert len(set(keys)) == len(keys)
	binding_keys = {
		binding.definition.key
		for contract in builtin_engine_contracts()
		for binding in contract.bindings
	}
	assert set(keys) == binding_keys
	assert len(keys) <= sum(len(contract.bindings) for contract in builtin_engine_contracts())
	by_key = {premise.definition.key: premise for premise in profile.premises}
	assert by_key["kantian.maxim_fails_conception"].required_by == ("kantian",)
	assert by_key["rawlsian.equal_basic_liberties"].required_by == ("rawlsian",)
	assert "universalized_result.self_collapse" not in by_key
	manifest = profile.to_dict()
	assert manifest["contract_version"] == PREMISE_CONTRACT_VERSION
	assert len(manifest["engines"]) == 28
	assert len(manifest["premises"]) == len(keys)


def test_composition_is_deterministic() -> None:
	first = compose_engine_contracts(builtin_engine_contracts())
	second = compose_engine_contracts(builtin_engine_contracts())
	assert first == second
	assert first.to_dict() == second.to_dict()


def test_independent_equivalent_definitions_compose() -> None:
	left = _base_definition()
	right = _base_definition()
	assert left is not right
	assert left.compatibility_signature() == right.compatibility_signature()
	profile = compose_engine_contracts([_contract("alpha", left), _contract("beta", right)])
	assert len(profile.premises) == 1
	assert profile.premises[0].required_by == ("alpha", "beta")
	assert set(profile.premises[0].interpretations) == {"alpha", "beta"}


def test_prose_differences_do_not_break_machine_compatibility() -> None:
	left = _base_definition()
	right = replace(_base_definition(), semantics="A different prose explanation.")
	assert left.compatibility_signature() == right.compatibility_signature()
	assert left.semantic_signature() == right.semantic_signature()
	profile = compose_engine_contracts([_contract("alpha", left), _contract("beta", right)])
	assert len(profile.premises) == 1


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"right",
	(
		replace(_base_definition(), semantics_id="test.other.v1"),
		replace(_base_definition(), version="2"),
		replace(_base_definition(), owner="other"),
		replace(_base_definition(), value_type=BooleanType()),
		replace(_base_definition(), domain_constraint=IntegerRange(minimum=0)),
	),
)
def test_conflicting_definitions_raise_a_specific_conflict(
	right: PremiseDefinition,
) -> None:
	with pytest.raises(PremiseContractConflict) as raised:
		compose_engine_contracts([_contract("alpha", _base_definition()), _contract("beta", right)])
	assert raised.value.premise_key == "test.value"
	assert set(raised.value.engine_ids) == {"alpha", "beta"}
	assert raised.value.fields


def test_conflict_reports_every_participating_engine() -> None:
	base = _base_definition()
	conflicting = replace(base, semantics_id="test.other.v1")
	with pytest.raises(PremiseContractConflict) as raised:
		compose_engine_contracts(
			[
				_contract("alpha", base),
				_contract("beta", base),
				_contract("gamma", conflicting),
			]
		)
	assert set(raised.value.engine_ids) == {"alpha", "beta", "gamma"}


def test_domain_constraint_is_published_in_the_manifest() -> None:
	definition = replace(_base_definition(), domain_constraint=IntegerRange(minimum=0))
	assert definition.to_dict()["domain_constraint"] == ["integer_range", 0, None]
	profile = compose_engine_contracts([_contract("alpha", definition)])
	assert profile.to_dict()["premises"][0]["domain_constraint"] == [
		"integer_range",
		0,
		None,
	]


def test_domain_constraint_must_match_the_value_type() -> None:
	with pytest.raises(ValueError, match="integer_range"):
		PremiseDefinition(
			key="test.boolean",
			title="Test boolean",
			description="A boolean with an invalid domain constraint.",
			semantics="Test only.",
			semantics_id="test.boolean.v1",
			owner="test",
			value_type=BooleanType(),
			domain_note="True or false.",
			domain_constraint=IntegerRange(minimum=0),
		)


def test_domain_intersection_is_checked() -> None:
	definition = replace(
		_base_definition(),
		domain_constraint=IntegerRange(minimum=0),
	)
	assert definition.validate_constraint(IntegerRange(minimum=1), "x") == []
	assert definition.validate_constraint(ValueSet((1, 2)), "x") == []
	assert definition.validate_constraint(IntegerRange(maximum=-1), "x")
	assert definition.validate_constraint(ValueSet((-1,)), "x")


def test_bool_is_rejected_where_an_integer_is_required() -> None:
	definition = premise_definition("consequences.net_utility")
	assert definition.validate_value(True, "x")


def test_engine_contract_rejects_duplicate_bindings() -> None:
	definition = _base_definition()
	binding = PremiseBinding(definition, "value", "One.")
	with pytest.raises(ValueError, match="Duplicate binding field"):
		EngineContract(
			engine_id="test",
			display_name="Test",
			version="1",
			verdict_type=KantianMoralValue,
			bindings=(binding, binding),
		)
	with pytest.raises(ValueError, match="Duplicate binding premise"):
		EngineContract(
			engine_id="test",
			display_name="Test",
			version="1",
			verdict_type=KantianMoralValue,
			bindings=(
				binding,
				PremiseBinding(definition, "other_field", "Two."),
			),
		)


def test_compose_rejects_empty_and_duplicate_engines() -> None:
	with pytest.raises(ValueError, match="at least one"):
		compose_engine_contracts([])
	contract = _contract("alpha", _base_definition())
	with pytest.raises(ValueError, match="more than once"):
		compose_engine_contracts([contract, contract])
	other = _contract("beta", _base_definition())
	with pytest.raises(ValueError, match="display name"):
		compose_engine_contracts(
			[
				replace(contract, display_name="Same"),
				replace(other, display_name="Same"),
			]
		)


def test_custom_definition_mapping_does_not_mutate_builtins() -> None:
	custom = _base_definition()
	before = dict(PREMISE_DEFINITIONS)
	mapping = definition_mapping([custom])
	assert mapping[custom.key] is custom
	assert dict(PREMISE_DEFINITIONS) == before
	assert custom.key not in PREMISE_DEFINITIONS


def test_machine_dict_has_no_prose_fields() -> None:
	machine = _base_definition().machine_dict()
	assert set(machine) == {
		"key",
		"version",
		"value_type",
		"domain_constraint",
		"owner",
		"semantics_id",
	}
	assert "description" not in machine
	assert "semantics" not in machine


def test_value_types_are_immutable() -> None:
	value_type = premise_definition("consequences.time_horizon").value_type
	assert isinstance(value_type, EnumType)
	with pytest.raises(FrozenInstanceError):
		value_type.enum_type = value_type.enum_type  # type: ignore[misc]


def test_enum_signatures_distinguish_same_named_enums() -> None:
	first = Enum("SameName", ["A"], module="test.first")  # type: ignore[misc]
	second = Enum("SameName", ["A"], module="test.second")  # type: ignore[misc]
	assert EnumType(first).signature() != EnumType(second).signature()


def test_profile_types_validate_and_freeze_direct_construction() -> None:
	interpretations = {"alpha": "A reading."}
	premise = ProfilePremise(_base_definition(), ("alpha",), interpretations)
	interpretations["alpha"] = "changed"
	assert premise.interpretations["alpha"] == "A reading."
	with pytest.raises(TypeError):
		premise.interpretations["alpha"] = "x"  # type: ignore[index]
	with pytest.raises(TypeError):
		ProfileContract((), (), ())
	engine = _contract("alpha", _base_definition())
	with pytest.raises(ValueError):
		ProfileContract(("alpha", "beta"), (engine,), (premise,))
	outside = ProfilePremise(_base_definition(), ("beta",), {"beta": "Outside."})
	with pytest.raises(ValueError):
		ProfileContract(("alpha",), (engine,), (outside,))


def test_profile_contract_rejects_inconsistent_composition() -> None:
	# Two independent contracts that bind the same definition exercise
	# deduplication and the profile invariants without relying on any one
	# tradition's current premise set.
	shared_definition = _base_definition()
	second_definition = replace(_base_definition(), key="test.other", semantics_id="test.other.v1")
	engines = (
		_contract("alpha", shared_definition),
		_contract("beta", shared_definition),
		_contract("gamma", second_definition),
	)
	profile = compose_engine_contracts(engines)
	assert ProfileContract(profile.engine_ids, profile.engines, profile.premises) == profile
	assert len(profile.premises) == 2
	assert profile.premises[0].required_by == ("alpha", "beta")

	with pytest.raises(ValueError, match="premises"):
		ProfileContract(profile.engine_ids, profile.engines, profile.premises[:-1])

	extraneous = ProfilePremise(
		premise_definition("consequences.net_utility"),
		("alpha",),
		{"alpha": "Not in this profile."},
	)
	with pytest.raises(ValueError, match="premises"):
		ProfileContract(profile.engine_ids, profile.engines, profile.premises + (extraneous,))

	shared = profile.premises[0]
	wrong_required_by = replace(
		shared,
		required_by=(shared.required_by[0],),
		interpretations={shared.required_by[0]: shared.interpretations[shared.required_by[0]]},
	)
	with pytest.raises(ValueError, match="premises"):
		ProfileContract(
			profile.engine_ids,
			profile.engines,
			(wrong_required_by,) + profile.premises[1:],
		)

	interpretations = dict(shared.interpretations)
	interpretations[shared.required_by[0]] = "A different reading."
	wrong_interpretation = replace(shared, interpretations=interpretations)
	with pytest.raises(ValueError, match="premises"):
		ProfileContract(
			profile.engine_ids,
			profile.engines,
			(wrong_interpretation,) + profile.premises[1:],
		)

	incompatible = replace(shared, definition=replace(shared.definition, version="2"))
	with pytest.raises(ValueError, match="premises"):
		ProfileContract(
			profile.engine_ids,
			profile.engines,
			(incompatible,) + profile.premises[1:],
		)


def test_a_contract_records_whether_it_uses_builtin_definitions() -> None:
	# The version-1 compatibility contract binds the shared classic definitions.
	assert KANTIAN_CONTRACT.uses_builtin_definitions
	# The canonical corrected Kantian contract binds its own 0.8 premise
	# definitions, which are not members of PREMISE_DEFINITIONS.
	assert not builtin_engine_contract("kantian").uses_builtin_definitions
	assert not _contract("alpha", _base_definition()).uses_builtin_definitions
	equivalent = replace(_base_definition())
	custom = _contract("beta", equivalent)
	assert not custom.uses_builtin_definitions
	# A custom contract that binds a canonical definition object is cheap to
	# validate against a built-in case.
	canonical = EngineContract(
		engine_id="canonical_binding",
		display_name="Canonical Binding",
		version="1",
		verdict_type=KantianMoralValue,
		bindings=(
			PremiseBinding(
				premise_definition("consequences.net_utility"),
				"net_utility",
				"A custom reading.",
			),
		),
	)
	assert canonical.uses_builtin_definitions


def test_value_set_membership_respects_value_types() -> None:
	assert not ValueSet((1,)).allows(True)
	assert not ValueSet((True,)).allows(1)
	assert not ValueSet((1,)).intersects(ValueSet((True,)))
	assert ValueSet((1,)).allows(1)
	assert ValueSet((True,)).allows(True)


def test_premise_interpretations_are_read_only() -> None:
	profile = compose_engine_contracts(builtin_engine_contracts())
	interpretations = profile.premises[0].interpretations
	with pytest.raises(TypeError):
		interpretations["other"] = "nope"  # type: ignore[index]
