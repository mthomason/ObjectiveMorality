# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Typed engine views, contract agreement, and migrated decision rules."""

import ast
import inspect
from dataclasses import fields, is_dataclass
from itertools import product
from typing import Any, Mapping, get_args, get_origin

import pytest

from morals import (
	AgentType,
	AristotelianEngine,
	AristotelianMoralValue,
	BooleanType,
	CareMoralValue,
	ContractualistEngine,
	ContractualistMoralValue,
	DutyType,
	EnumType,
	EthicsOfCareEngine,
	ImpactSubject,
	IntegerType,
	KantianEngine,
	KantianMoralValue,
	ListType,
	MappingType,
	MoralContext,
	MoralEngine,
	NietzscheanEngine,
	NietzscheanMoralValue,
	RawlsianEngine,
	RawlsianMoralValue,
	RelationshipImpact,
	RelationshipType,
	RossianEngine,
	RossianMoralValue,
	TextType,
	TimeHorizon,
	UtilitarianEngine,
	UtilitarianMoralValue,
	Vice,
	Virtue,
	builtin_engine_contracts,
	load_bundled_case,
)

ENGINE_TYPES: dict[str, type[MoralEngine[Any, Any]]] = {
	"kantian": KantianEngine,
	"utilitarian": UtilitarianEngine,
	"aristotelian": AristotelianEngine,
	"contractualist": ContractualistEngine,
	"rossian": RossianEngine,
	"nietzschean": NietzscheanEngine,
	"ethics_of_care": EthicsOfCareEngine,
	"rawlsian": RawlsianEngine,
}

BASE_VIEWS: dict[str, dict[str, Any]] = {
	"kantian": {"self_collapse": False, "contradiction_in_will": False},
	"utilitarian": {
		"net_utility": 1,
		"time_horizon": TimeHorizon.SHORT,
		"net_flourishing": 0,
	},
	"aristotelian": {
		"net_flourishing": 0,
		"net_utility": 0,
		"time_horizon": TimeHorizon.MEDIUM,
		"stable": True,
		"virtues": (),
		"vices": (),
	},
	"contractualist": {"breach": False, "societal_trust_change": 0},
	"rossian": {
		"duties_upheld": (),
		"duties_violated": (),
		"time_horizon": TimeHorizon.MEDIUM,
		"agent_type": AgentType.STRANGER,
		"net_utility": 0,
		"societal_trust_change": 0,
		"relationships_affected": (),
	},
	"nietzschean": {
		"power_expression": 0,
		"net_flourishing": 0,
		"societal_trust_change": 0,
		"stable": True,
		"breach": False,
		"virtues": (),
		"vices": (),
	},
	"ethics_of_care": {
		"action_description": "help",
		"impact_type": (),
		"relationships_affected": (),
		"individual_impact": {},
		"net_flourishing": 0,
	},
	"rawlsian": {"societal_trust_change": 0},
}


def _contract(engine_id: str) -> Any:
	for contract in builtin_engine_contracts():
		if contract.engine_id == engine_id:
			return contract
	raise KeyError(engine_id)


def _view(engine_id: str, **overrides: Any) -> Any:
	values = dict(BASE_VIEWS[engine_id])
	values.update(overrides)
	return _contract(engine_id).premise_type(**values)


def _expected_annotation(value_type: Any) -> Any:
	if isinstance(value_type, IntegerType):
		return int
	if isinstance(value_type, BooleanType):
		return bool
	if isinstance(value_type, TextType):
		return str
	if isinstance(value_type, EnumType):
		return value_type.enum_type
	if isinstance(value_type, ListType):
		return tuple[_expected_annotation(value_type.item_type), ...]  # type: ignore[misc]
	if isinstance(value_type, MappingType):
		return Mapping[  # type: ignore[misc]
			value_type.key_type.enum_type,
			_expected_annotation(value_type.value_type),
		]
	raise AssertionError(f"Unhandled value type {value_type!r}")


def _annotations_agree(actual: Any, expected: Any) -> bool:
	if expected in (int, bool, str) or not get_origin(expected):
		return bool(actual == expected)
	return get_origin(actual) == get_origin(expected) and get_args(actual) == get_args(expected)


def test_every_contract_declares_a_frozen_view_with_the_bound_fields() -> None:
	for contract in builtin_engine_contracts():
		assert contract.premise_type is not None, contract.engine_id
		assert is_dataclass(contract.premise_type)
		params = getattr(contract.premise_type, "__dataclass_params__")
		assert params.frozen, contract.engine_id
		view_fields = {field.name for field in fields(contract.premise_type)}
		binding_fields = {binding.field_name for binding in contract.bindings}
		assert view_fields == binding_fields, contract.engine_id


def test_view_field_types_match_the_premise_definitions() -> None:
	for contract in builtin_engine_contracts():
		assert contract.premise_type is not None, contract.engine_id
		view_fields = {field.name: field for field in fields(contract.premise_type)}
		for binding in contract.bindings:
			expected = _expected_annotation(binding.definition.value_type)
			actual = view_fields[binding.field_name].type
			assert _annotations_agree(actual, expected), (
				contract.engine_id,
				binding.field_name,
				actual,
				expected,
			)


# The 0.8 care correction deliberately stops reading the action description and
# net flourishing: care is particular, so presentation text and a positive total
# are not evidence that a particular cared-for was served. The shared care
# contract still binds both premises. A shared contract revision should remove or
# replace them; until then these tests document the exemption rather than give
# the engine a fake read or a fake verdict toggle.
CARE_BINDINGS_WITHOUT_A_VERDICT_ROLE: frozenset[tuple[str, str]] = frozenset(
	{
		("ethics_of_care", "action_description"),
		("ethics_of_care", "net_flourishing"),
	}
)


def test_static_read_set_equals_the_declared_bindings() -> None:
	for contract in builtin_engine_contracts():
		engine_type = ENGINE_TYPES[contract.engine_id]
		tree = ast.parse(inspect.getsource(engine_type))
		reads: set[str] = set()
		for node in ast.walk(tree):
			if (
				isinstance(node, ast.Attribute)
				and isinstance(node.value, ast.Name)
				and node.value.id == "premises"
			):
				reads.add(node.attr)
		binding_fields = {binding.field_name for binding in contract.bindings}
		exempt_fields = {
			field_name
			for engine_id, field_name in CARE_BINDINGS_WITHOUT_A_VERDICT_ROLE
			if engine_id == contract.engine_id
		}
		assert reads == binding_fields - exempt_fields, contract.engine_id


class _RecordingView:
	"""Delegate reads to a real view and record every attribute accessed."""

	def __init__(self, values: Mapping[str, Any]) -> None:
		self._values = values
		self.reads: set[str] = set()

	def __getattr__(self, name: str) -> Any:
		self.reads.add(name)
		return self._values[name]


def test_a_recording_view_sees_only_declared_reads() -> None:
	for engine_id, engine_type in ENGINE_TYPES.items():
		view = _view(engine_id)
		values = {field.name: getattr(view, field.name) for field in fields(view)}
		recorder = _RecordingView(values)
		engine_type().evaluate_case("recorded action", recorder)
		declared = {binding.field_name for binding in _contract(engine_id).bindings}
		assert recorder.reads
		assert recorder.reads <= declared, (engine_id, recorder.reads - declared)


TOGGLES: tuple[tuple[str, str, dict[str, Any], Any, Any, Any], ...] = (
	(
		"kantian",
		"self_collapse",
		{},
		True,
		KantianMoralValue.PERMISSIBLE,
		KantianMoralValue.IMPERMISSIBLE,
	),
	(
		"kantian",
		"contradiction_in_will",
		{},
		True,
		KantianMoralValue.PERMISSIBLE,
		KantianMoralValue.IMPERMISSIBLE,
	),
	(
		"utilitarian",
		"net_utility",
		{},
		-1,
		UtilitarianMoralValue.PERMISSIBLE,
		UtilitarianMoralValue.IMPERMISSIBLE,
	),
	(
		"utilitarian",
		"time_horizon",
		{"net_utility": -1, "net_flourishing": 1},
		TimeHorizon.MEDIUM,
		UtilitarianMoralValue.IMPERMISSIBLE,
		UtilitarianMoralValue.PERMISSIBLE,
	),
	(
		"utilitarian",
		"net_flourishing",
		{"net_utility": 0},
		1,
		UtilitarianMoralValue.NEUTRAL,
		UtilitarianMoralValue.PERMISSIBLE,
	),
	(
		"aristotelian",
		"net_flourishing",
		{},
		-1,
		AristotelianMoralValue.CONTINENT,
		AristotelianMoralValue.INCONTINENT,
	),
	(
		"aristotelian",
		"net_utility",
		{"net_flourishing": 1, "time_horizon": TimeHorizon.SHORT},
		-1,
		AristotelianMoralValue.CONTINENT,
		AristotelianMoralValue.INCONTINENT,
	),
	(
		"aristotelian",
		"time_horizon",
		{"net_flourishing": 1, "net_utility": -1},
		TimeHorizon.SHORT,
		AristotelianMoralValue.CONTINENT,
		AristotelianMoralValue.INCONTINENT,
	),
	(
		"aristotelian",
		"stable",
		{},
		False,
		AristotelianMoralValue.CONTINENT,
		AristotelianMoralValue.INCONTINENT,
	),
	(
		"aristotelian",
		"virtues",
		{"net_flourishing": 1},
		(Virtue.HONESTY,),
		AristotelianMoralValue.CONTINENT,
		AristotelianMoralValue.VIRTUOUS,
	),
	(
		"aristotelian",
		"vices",
		{"net_flourishing": 1, "virtues": (Virtue.HONESTY,)},
		(Vice.CRUELTY,),
		AristotelianMoralValue.VIRTUOUS,
		AristotelianMoralValue.CONTINENT,
	),
	(
		"contractualist",
		"breach",
		{},
		True,
		ContractualistMoralValue.PERMISSIBLE,
		ContractualistMoralValue.IMPERMISSIBLE,
	),
	(
		"contractualist",
		"societal_trust_change",
		{},
		-1,
		ContractualistMoralValue.PERMISSIBLE,
		ContractualistMoralValue.IMPERMISSIBLE,
	),
	(
		"rossian",
		"duties_upheld",
		{},
		(DutyType.FIDELITY,),
		RossianMoralValue.CONFLICTING,
		RossianMoralValue.PERMISSIBLE,
	),
	(
		"rossian",
		"duties_violated",
		{},
		(DutyType.FIDELITY,),
		RossianMoralValue.CONFLICTING,
		RossianMoralValue.IMPERMISSIBLE,
	),
	(
		"rossian",
		"time_horizon",
		{
			"duties_upheld": (DutyType.NON_MALEFICENCE,),
			"duties_violated": (DutyType.REPARATION,),
		},
		TimeHorizon.SHORT,
		RossianMoralValue.PERMISSIBLE,
		RossianMoralValue.CONFLICTING,
	),
	(
		"rossian",
		"agent_type",
		{
			"duties_upheld": (DutyType.BENEFICENCE,),
			"duties_violated": (DutyType.FIDELITY,),
		},
		AgentType.FRIEND,
		RossianMoralValue.CONFLICTING,
		RossianMoralValue.IMPERMISSIBLE,
	),
	(
		"rossian",
		"net_utility",
		{
			"duties_upheld": (DutyType.NON_MALEFICENCE,),
			"duties_violated": (DutyType.JUSTICE,),
		},
		-11,
		RossianMoralValue.CONFLICTING,
		RossianMoralValue.PERMISSIBLE,
	),
	(
		"rossian",
		"societal_trust_change",
		{
			"duties_upheld": (DutyType.JUSTICE,),
			"duties_violated": (DutyType.FIDELITY,),
		},
		-6,
		RossianMoralValue.CONFLICTING,
		RossianMoralValue.PERMISSIBLE,
	),
	(
		"rossian",
		"relationships_affected",
		{
			"duties_upheld": (DutyType.NON_MALEFICENCE,),
			"duties_violated": (DutyType.REPARATION,),
		},
		(RelationshipType.FRIEND_FRIEND,),
		RossianMoralValue.PERMISSIBLE,
		RossianMoralValue.CONFLICTING,
	),
	(
		"nietzschean",
		"power_expression",
		{"net_flourishing": 6, "virtues": (Virtue.HONESTY,)},
		6,
		NietzscheanMoralValue.SLAVE_GOOD,
		NietzscheanMoralValue.MASTER_GOOD,
	),
	(
		"nietzschean",
		"net_flourishing",
		{},
		-6,
		NietzscheanMoralValue.SLAVE_GOOD,
		NietzscheanMoralValue.SLAVE_BAD,
	),
	(
		"nietzschean",
		"societal_trust_change",
		{"power_expression": -1, "net_flourishing": 0},
		-4,
		NietzscheanMoralValue.SLAVE_GOOD,
		NietzscheanMoralValue.SLAVE_BAD,
	),
	(
		"nietzschean",
		"breach",
		{"power_expression": 3},
		True,
		NietzscheanMoralValue.SLAVE_GOOD,
		NietzscheanMoralValue.SLAVE_BAD,
	),
	(
		"nietzschean",
		"virtues",
		{"power_expression": 4, "net_flourishing": 1},
		(Virtue.HONESTY,),
		NietzscheanMoralValue.SLAVE_GOOD,
		NietzscheanMoralValue.MASTER_GOOD,
	),
	(
		"nietzschean",
		"vices",
		{"power_expression": 4, "net_flourishing": 1, "virtues": (Virtue.HONESTY,)},
		(Vice.CRUELTY, Vice.DISHONESTY, Vice.COWARDICE, Vice.BETRAYAL),
		NietzscheanMoralValue.MASTER_GOOD,
		NietzscheanMoralValue.SLAVE_GOOD,
	),
	(
		"ethics_of_care",
		"impact_type",
		{
			"relationships_affected": (RelationshipType.PARENT_CHILD,),
			"individual_impact": {},
		},
		(RelationshipImpact.WEAKENS,),
		CareMoralValue.NEUTRAL,
		CareMoralValue.UNCARING,
	),
	(
		"ethics_of_care",
		"relationships_affected",
		{
			"action_description": "walk",
			"impact_type": (RelationshipImpact.NURTURES,),
			"individual_impact": {ImpactSubject.CHILD: 3},
		},
		(RelationshipType.PARENT_CHILD,),
		CareMoralValue.NEUTRAL,
		CareMoralValue.CARING,
	),
	(
		"ethics_of_care",
		"individual_impact",
		{
			"action_description": "walk",
			"relationships_affected": (RelationshipType.PARENT_CHILD,),
		},
		{ImpactSubject.CHILD: 1},
		CareMoralValue.NEUTRAL,
		CareMoralValue.CARING,
	),
	(
		"rawlsian",
		"societal_trust_change",
		{},
		-1,
		RawlsianMoralValue.JUST,
		RawlsianMoralValue.UNJUST,
	),
)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id, field_name, overrides, changed_value, before, after",
	TOGGLES,
)
def test_each_binding_can_change_the_verdict(
	engine_id: str,
	field_name: str,
	overrides: dict[str, Any],
	changed_value: Any,
	before: Any,
	after: Any,
) -> None:
	engine = ENGINE_TYPES[engine_id]()
	assert engine.evaluate_case("toggle", _view(engine_id, **overrides)) is before
	assert (
		engine.evaluate_case("toggle", _view(engine_id, **overrides, **{field_name: changed_value}))
		is after
	)


def test_every_binding_has_a_verdict_toggle_or_documented_exemption() -> None:
	covered = {(engine_id, field_name) for engine_id, field_name, *_ in TOGGLES}
	covered.add(("nietzschean", "stable"))
	covered |= CARE_BINDINGS_WITHOUT_A_VERDICT_ROLE
	for contract in builtin_engine_contracts():
		for binding in contract.bindings:
			assert (contract.engine_id, binding.field_name) in covered


def test_nietzschean_stability_is_read_but_does_not_change_the_verdict() -> None:
	# The rule reads cooperative stability through `originates_from_fear`, but
	# on every branch that can reach the verdict, changing only stability leaves
	# the verdict unchanged. The contract still declares it because the rule
	# reads it; this is the distinction between a potential read and a
	# verdict-changing premise.
	engine = NietzscheanEngine()
	for breach in (False, True):
		stable_true = engine.evaluate_case(
			"stable", _view("nietzschean", power_expression=3, stable=True, breach=breach)
		)
		stable_false = engine.evaluate_case(
			"stable", _view("nietzschean", power_expression=3, stable=False, breach=breach)
		)
		assert stable_true is stable_false


def test_projection_matches_the_complete_case_compatibility_path() -> None:
	for name in ("trolley_switch", "tell_a_lie", "charitable_donation", "trolley_fat_man"):
		context = load_bundled_case(name)
		for engine_id, engine_type in ENGINE_TYPES.items():
			engine = engine_type()
			view = _contract(engine_id).premise_from_context(context)
			assert engine.evaluate("case", context) == engine.evaluate_case("case", view), (
				name,
				engine_id,
			)


def test_projection_does_not_share_mutable_collections() -> None:
	context = load_bundled_case("tell_a_lie")
	rossian = _contract("rossian").premise_from_context(context)
	nietzschean = _contract("nietzschean").premise_from_context(context)
	care = _contract("ethics_of_care").premise_from_context(context)

	context.trust_impact.relationships_affected.append(RelationshipType.STRANGER_STRANGER)
	context.duty_assessment.duties_upheld.append(DutyType.JUSTICE)
	context.agent.virtues.append(Virtue.HONESTY)
	context.consequences.individual_impact[ImpactSubject.STRANGER] = 99

	assert isinstance(rossian.relationships_affected, tuple)
	assert isinstance(rossian.duties_upheld, tuple)
	assert isinstance(nietzschean.virtues, tuple)
	assert isinstance(care.individual_impact, Mapping)
	assert RelationshipType.STRANGER_STRANGER not in rossian.relationships_affected
	assert DutyType.JUSTICE not in rossian.duties_upheld
	assert Virtue.HONESTY not in nietzschean.virtues
	assert ImpactSubject.STRANGER not in care.individual_impact
	with pytest.raises(TypeError):
		care.individual_impact[ImpactSubject.STRANGER] = 99  # type: ignore[index]


def test_projection_validates_mutated_collections() -> None:
	context = load_bundled_case("tell_a_lie")
	context.trust_impact.relationships_affected.append("FRIEND_FRIEND")  # type: ignore[arg-type]
	with pytest.raises(ValueError, match="relationships_affected"):
		_contract("rossian").premise_from_context(context)


def test_a_contract_without_a_view_rejects_context_projection() -> None:
	from morals import EngineContract, PremiseBinding, premise_definition

	contract = EngineContract(
		engine_id="custom",
		display_name="Custom",
		version="1",
		verdict_type=KantianMoralValue,
		bindings=(
			PremiseBinding(
				premise_definition("consequences.net_utility"),
				"net_utility",
				"Custom reading.",
			),
		),
	)
	with pytest.raises(TypeError, match="does not declare a premise view"):
		contract.premise_from_context(MoralContext())


def test_a_view_cannot_declare_extra_or_missing_fields() -> None:
	from dataclasses import dataclass

	from morals import EngineContract, PremiseBinding, premise_definition

	@dataclass(frozen=True)
	class ExtraFieldPremises:
		net_utility: int
		extra: int

	with pytest.raises(ValueError, match="extra"):
		EngineContract(
			engine_id="custom",
			display_name="Custom",
			version="1",
			verdict_type=UtilitarianMoralValue,
			premise_type=ExtraFieldPremises,
			bindings=(
				PremiseBinding(
					premise_definition("consequences.net_utility"),
					"net_utility",
					"Custom reading.",
				),
			),
		)


def test_custom_contract_annotations_must_match_the_bound_definitions() -> None:
	from dataclasses import dataclass

	from morals import EngineContract, PremiseBinding, premise_definition

	@dataclass(frozen=True)
	class WrongAnnotationPremises:
		net_utility: bool

	with pytest.raises(ValueError, match="annotated"):
		EngineContract(
			engine_id="custom",
			display_name="Custom",
			version="1",
			verdict_type=UtilitarianMoralValue,
			premise_type=WrongAnnotationPremises,
			bindings=(
				PremiseBinding(
					premise_definition("consequences.net_utility"),
					"net_utility",
					"Custom reading.",
				),
			),
		)


def test_custom_contracts_reject_keyword_only_views() -> None:
	from dataclasses import dataclass

	from morals import EngineContract, PremiseBinding, premise_definition

	@dataclass(frozen=True, kw_only=True)
	class KeywordOnlyPremises:
		net_utility: int

	with pytest.raises(ValueError, match="keyword-only"):
		EngineContract(
			engine_id="custom",
			display_name="Custom",
			version="1",
			verdict_type=UtilitarianMoralValue,
			premise_type=KeywordOnlyPremises,
			bindings=(
				PremiseBinding(
					premise_definition("consequences.net_utility"),
					"net_utility",
					"Custom reading.",
				),
			),
		)


def test_direct_view_construction_is_trusted_not_validated_or_isolated() -> None:
	contract = _contract("rossian")
	duties = [DutyType.FIDELITY]
	view = contract.premise_type(
		duties_upheld=duties,
		duties_violated=(),
		time_horizon=TimeHorizon.MEDIUM,
		agent_type=AgentType.STRANGER,
		net_utility=0,
		societal_trust_change=0,
		relationships_affected=(),
	)
	duties.append(DutyType.JUSTICE)
	assert view.duties_upheld == [DutyType.FIDELITY, DutyType.JUSTICE]

	impact = {ImpactSubject.CHILD: 1}
	care = _contract("ethics_of_care").premise_type(
		action_description="help",
		impact_type=(),
		relationships_affected=(),
		individual_impact=impact,
		net_flourishing=0,
	)
	impact[ImpactSubject.STRANGER] = -1
	assert ImpactSubject.STRANGER in care.individual_impact


def test_utilitarian_truncation_boundary_is_preserved() -> None:
	# int(-0.8) truncates toward zero, so a medium-horizon loss of one unit
	# falls back to net flourishing. This numerical artifact is unchanged.
	engine = UtilitarianEngine()
	assert (
		engine.evaluate_case(
			"boundary",
			_view(
				"utilitarian",
				net_utility=-1,
				time_horizon=TimeHorizon.MEDIUM,
				net_flourishing=1,
			),
		)
		is UtilitarianMoralValue.PERMISSIBLE
	)
	assert (
		engine.evaluate_case(
			"boundary",
			_view(
				"utilitarian",
				net_utility=-1,
				time_horizon=TimeHorizon.MEDIUM,
				net_flourishing=-1,
			),
		)
		is UtilitarianMoralValue.IMPERMISSIBLE
	)


GENERATED_GRIDS: dict[str, tuple[tuple[str, tuple[Any, ...]], ...]] = {
	"kantian": (
		("self_collapse", (False, True)),
		("contradiction_in_will", (False, True)),
	),
	"utilitarian": (
		("net_utility", (-11, -1, 0, 1, 11)),
		("time_horizon", (TimeHorizon.SHORT, TimeHorizon.MEDIUM, TimeHorizon.LONG)),
		("net_flourishing", (-1, 0, 1)),
	),
	"aristotelian": (
		("net_flourishing", (-1, 0, 1)),
		("net_utility", (-1, 0, 1)),
		("time_horizon", (TimeHorizon.SHORT, TimeHorizon.MEDIUM, TimeHorizon.LONG)),
		("stable", (False, True)),
		("virtues", ((), (Virtue.HONESTY,))),
		("vices", ((), (Vice.CRUELTY,))),
	),
	"contractualist": (
		("breach", (False, True)),
		("societal_trust_change", (-6, -1, 0, 1)),
	),
	"rossian": (
		("duties_upheld", ((), (DutyType.NON_MALEFICENCE,), (DutyType.FIDELITY,))),
		("duties_violated", ((), (DutyType.REPARATION,), (DutyType.JUSTICE,))),
		("time_horizon", (TimeHorizon.SHORT, TimeHorizon.MEDIUM, TimeHorizon.LONG)),
		("agent_type", (AgentType.STRANGER, AgentType.FRIEND)),
		("net_utility", (-11, 0)),
		("societal_trust_change", (-6, 0)),
		("relationships_affected", ((), (RelationshipType.FRIEND_FRIEND,))),
	),
	"nietzschean": (
		("power_expression", (-1, 0, 3, 4, 6)),
		("net_flourishing", (-6, 0, 6)),
		("societal_trust_change", (-4, 0)),
		("stable", (False, True)),
		("breach", (False, True)),
		("virtues", ((), (Virtue.HONESTY,))),
		("vices", ((), (Vice.CRUELTY,))),
	),
	"ethics_of_care": (
		("action_description", ("help", "walk", "protect the child")),
		(
			"impact_type",
			(
				(),
				(RelationshipImpact.NURTURES,),
				(RelationshipImpact.EXPLOITS,),
				(RelationshipImpact.WEAKENS,),
			),
		),
		(
			"relationships_affected",
			((), (RelationshipType.PARENT_CHILD,), (RelationshipType.FRIEND_FRIEND,)),
		),
		("individual_impact", ({}, {ImpactSubject.CHILD: 1}, {ImpactSubject.STRANGER: -1})),
		("net_flourishing", (-1, 0, 1)),
	),
	"rawlsian": (("societal_trust_change", (-6, -1, 0, 1)),),
}


def _generated_views(engine_id: str) -> Any:
	names = tuple(name for name, _values in GENERATED_GRIDS[engine_id])
	value_sets = tuple(values for _name, values in GENERATED_GRIDS[engine_id])
	for combination in product(*value_sets):
		yield _view(engine_id, **dict(zip(names, combination)))


def _set_path(document: dict[str, Any], key: str, value: Any) -> None:
	current = document
	segments = key.split(".")
	for segment in segments[:-1]:
		current = current[segment]
	current[segments[-1]] = value


def _context_from_view(contract: Any, view: Any) -> MoralContext:
	document = MoralContext().to_dict()
	for binding in contract.bindings:
		value = getattr(view, binding.field_name)
		json_value = binding.definition.value_type.to_json_value(value)
		_set_path(document, binding.definition.key, json_value)
	return MoralContext.from_dict(document)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id", sorted(GENERATED_GRIDS)
)
def test_generated_views_project_back_to_the_same_complete_context(engine_id: str) -> None:
	contract = _contract(engine_id)
	engine = ENGINE_TYPES[engine_id]()
	for view in _generated_views(engine_id):
		context = _context_from_view(contract, view)
		assert engine.evaluate("generated", context) == engine.evaluate_case("generated", view), (
			engine_id,
			view,
		)


def test_care_collection_order_and_multiplicity_are_preserved() -> None:
	engine = EthicsOfCareEngine()
	one = engine.evaluate_case(
		"order",
		_view(
			"ethics_of_care",
			action_description="walk",
			impact_type=(RelationshipImpact.NURTURES,),
			relationships_affected=(RelationshipType.PARENT_CHILD,),
			individual_impact={ImpactSubject.CHILD: 2},
		),
	)
	two = engine.evaluate_case(
		"order",
		_view(
			"ethics_of_care",
			action_description="walk",
			impact_type=(RelationshipImpact.NURTURES,),
			relationships_affected=(
				RelationshipType.PARENT_CHILD,
				RelationshipType.PARENT_CHILD,
			),
			individual_impact={ImpactSubject.CHILD: 2},
		),
	)
	assert one is CareMoralValue.CARING
	assert two is CareMoralValue.CARING
	flipped = engine.evaluate_case(
		"order",
		_view(
			"ethics_of_care",
			action_description="walk",
			impact_type=(RelationshipImpact.WEAKENS,),
			relationships_affected=(
				RelationshipType.PARENT_CHILD,
				RelationshipType.PARENT_CHILD,
			),
		),
	)
	assert flipped is CareMoralValue.UNCARING
