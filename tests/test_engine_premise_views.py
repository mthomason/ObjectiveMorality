# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Typed engine views, contract agreement, and complete-context compatibility.

Per-engine verdict transitions are tested by the tradition modules. This module
keeps the structural guarantees that are shared by every canonical engine: each
contract declares a frozen view whose fields match its bindings and annotations,
each engine reads exactly the fields it declares, and only contracts that bind
the version-1 premise definitions can project a complete ``MoralContext``.
"""

import ast
import inspect
from dataclasses import fields, is_dataclass
from itertools import product
from typing import Any, Mapping, cast, get_args, get_origin

import pytest
from legacy_cases import load_legacy_case

from morals import (
	DEFAULT_ENGINE_REGISTRY,
	BooleanType,
	CareMoralValue,
	EnumType,
	EthicsOfCareEngine,
	ImpactSubject,
	IntegerType,
	ListType,
	MappingType,
	MoralContext,
	MoralEngine,
	RelationshipImpact,
	RelationshipType,
	TextType,
	builtin_engine_contracts,
)

ENGINE_TYPES: dict[str, type[MoralEngine[Any, Any]]] = {
	registration.contract.engine_id: cast(type[MoralEngine[Any, Any]], registration.engine_factory)
	for registration in DEFAULT_ENGINE_REGISTRY
}


def _contract(engine_id: str) -> Any:
	for contract in builtin_engine_contracts():
		if contract.engine_id == engine_id:
			return contract
	raise KeyError(engine_id)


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
		assert contract.premise_type is not None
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


# The canonical utilitarian contract declares the value theory and aggregation
# rule because a utility integer is meaningless without them, but the current
# comparison rule never branches on them. The contract/implementation drift is
# recorded here for the engine owner; this test must not hide it by pretending
# the fields are read.
# Every canonical binding is read by its rule. The first-pass exceptions for
# audit-only, context-only, and report-only premises were removed with the
# contracts that declared them.
UNREAD_DECLARED_BINDINGS: frozenset[tuple[str, str]] = frozenset()


def _module_functions(engine_type: type[MoralEngine[Any, Any]]) -> dict[str, ast.FunctionDef]:
	"""Return the engine module's top-level functions by name."""
	module = inspect.getmodule(engine_type)
	assert module is not None
	tree = ast.parse(inspect.getsource(module))
	return {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}


def _static_reads(engine_type: type[MoralEngine[Any, Any]]) -> set[str]:
	"""Return ``premises.<field>`` reads reachable from the engine class.

	Some corrected engines delegate their decision rule to module-level helper
	functions. The helper functions receive the same typed view, so the read set
	must follow the calls the class makes rather than only inspect the class
	body.
	"""
	functions = _module_functions(engine_type)
	pending: list[ast.AST] = [ast.parse(inspect.getsource(engine_type))]
	seen_functions: set[str] = set()
	reads: set[str] = set()
	while pending:
		tree = pending.pop()
		for node in ast.walk(tree):
			if (
				isinstance(node, ast.Attribute)
				and isinstance(node.value, ast.Name)
				and node.value.id == "premises"
			):
				reads.add(node.attr)
			if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
				name = node.func.id
				if name in functions and name not in seen_functions:
					seen_functions.add(name)
					pending.append(functions[name])
	return reads


def test_static_read_set_equals_the_declared_bindings() -> None:
	for contract in builtin_engine_contracts():
		engine_type = ENGINE_TYPES[contract.engine_id]
		reads = _static_reads(engine_type)
		binding_fields = {binding.field_name for binding in contract.bindings}
		exempt = {
			field_name
			for engine_id, field_name in UNREAD_DECLARED_BINDINGS
			if engine_id == contract.engine_id
		}
		assert reads == binding_fields - exempt, contract.engine_id


class _RecordingView:
	"""Delegate reads to a real view and record every attribute accessed."""

	def __init__(self, values: Mapping[str, Any]) -> None:
		self._values = values
		self.reads: set[str] = set()

	def __getattr__(self, name: str) -> Any:
		self.reads.add(name)
		return self._values[name]


def _view_from_case(contract: Any, case: Any) -> Any:
	"""Build a typed view from an assessed case that supplies every binding."""
	from morals.philosophy.assessment import build_premise_view

	return build_premise_view(contract, case)


def test_a_recording_view_sees_only_declared_reads() -> None:
	for contract in builtin_engine_contracts():
		engine = ENGINE_TYPES[contract.engine_id]()
		view = _view_from_case(contract, _complete_case(contract))
		values = {field.name: getattr(view, field.name) for field in fields(view)}
		recorder = _RecordingView(values)
		engine.evaluate_case("recorded action", recorder)
		declared = {binding.field_name for binding in contract.bindings}
		assert recorder.reads
		assert recorder.reads <= declared, (contract.engine_id, recorder.reads - declared)


def _value_for(definition: Any) -> Any:
	"""Return a valid typed value for a premise definition."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return False
	if isinstance(value_type, IntegerType):
		return 0
	if isinstance(value_type, TextType):
		return "a stated fact"
	if isinstance(value_type, EnumType):
		return next(iter(value_type.enum_type))
	if isinstance(value_type, ListType):
		return ()
	if isinstance(value_type, MappingType):
		return {}
	raise AssertionError(f"Unhandled value type {value_type!r} for {definition.key}")


def _complete_case(contract: Any) -> Any:
	from morals import AssessedCase, Assessment

	entries = {
		binding.definition.key: Assessment.exact(_value_for(binding.definition))
		for binding in contract.bindings
	}
	return AssessedCase.from_entries(
		"complete",
		entries,
		tuple(binding.definition for binding in contract.bindings),
	)


def test_only_version_one_contracts_project_a_complete_context() -> None:
	context = load_legacy_case("tell_a_lie")
	for contract in builtin_engine_contracts():
		if contract.uses_builtin_definitions:
			view = contract.premise_from_context(context)
			assert view is not None
		else:
			with pytest.raises(ValueError, match="not a field of MoralContext"):
				contract.premise_from_context(context)


def test_care_evaluate_matches_the_assessed_view() -> None:
	context = load_legacy_case("tell_a_lie")
	contract = _contract("ethics_of_care")
	engine = EthicsOfCareEngine()
	view = contract.premise_from_context(context)
	assert engine.evaluate("case", context) == engine.evaluate_case("case", view)


def test_projection_does_not_share_mutable_collections() -> None:
	context = load_legacy_case("tell_a_lie")
	care = _contract("ethics_of_care").premise_from_context(context)

	context.trust_impact.relationships_affected.append(RelationshipType.STRANGER_STRANGER)
	context.consequences.individual_impact[ImpactSubject.STRANGER] = 99

	assert isinstance(care.relationships_affected, tuple)
	assert isinstance(care.individual_impact, Mapping)
	assert RelationshipType.STRANGER_STRANGER not in care.relationships_affected
	assert ImpactSubject.STRANGER not in care.individual_impact
	with pytest.raises(TypeError):
		care.individual_impact[ImpactSubject.STRANGER] = 99  # type: ignore[index]


def test_projection_validates_mutated_collections() -> None:
	context = load_legacy_case("tell_a_lie")
	context.trust_impact.relationships_affected.append("FRIEND_FRIEND")  # type: ignore[arg-type]
	with pytest.raises(ValueError, match="relationships_affected"):
		_contract("ethics_of_care").premise_from_context(context)


def test_a_contract_without_a_view_rejects_context_projection() -> None:
	from morals import EngineContract, PremiseBinding, premise_definition

	contract = EngineContract(
		engine_id="custom",
		display_name="Custom",
		version="1",
		verdict_type=CareMoralValue,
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
			verdict_type=CareMoralValue,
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
			verdict_type=CareMoralValue,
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
			verdict_type=CareMoralValue,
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
	contract = _contract("ethics_of_care")
	impact = {ImpactSubject.CHILD: 1}
	view = contract.premise_type(
		impact_type=(),
		relationships_affected=(),
		individual_impact=impact,
	)
	impact[ImpactSubject.STRANGER] = -1
	assert ImpactSubject.STRANGER in view.individual_impact


CARE_GRID: tuple[tuple[str, tuple[Any, ...]], ...] = (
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
)


def _care_views() -> Any:
	names = tuple(name for name, _values in CARE_GRID)
	value_sets = tuple(values for _name, values in CARE_GRID)
	for combination in product(*value_sets):
		yield _contract("ethics_of_care").premise_type(**dict(zip(names, combination)))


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


def test_generated_care_views_project_back_to_the_same_complete_context() -> None:
	contract = _contract("ethics_of_care")
	engine = EthicsOfCareEngine()
	for view in _care_views():
		context = _context_from_view(contract, view)
		assert engine.evaluate("generated", context) == engine.evaluate_case("generated", view)


def test_care_collection_order_and_multiplicity_are_preserved() -> None:
	engine = EthicsOfCareEngine()
	contract = _contract("ethics_of_care")
	one = engine.evaluate_case(
		"order",
		contract.premise_type(
			impact_type=(RelationshipImpact.NURTURES,),
			relationships_affected=(RelationshipType.PARENT_CHILD,),
			individual_impact={ImpactSubject.CHILD: 2},
		),
	)
	two = engine.evaluate_case(
		"order",
		contract.premise_type(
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
		contract.premise_type(
			impact_type=(RelationshipImpact.WEAKENS,),
			relationships_affected=(
				RelationshipType.PARENT_CHILD,
				RelationshipType.PARENT_CHILD,
			),
			individual_impact={},
		),
	)
	assert flipped is CareMoralValue.UNCARING
