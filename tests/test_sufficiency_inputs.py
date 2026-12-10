# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Versioned domain, prior, cost, and budget input documents for ``analyze``.

The documents are validated against the canonical 0.8 contracts. Every premise
name below is a key the corrected engines actually bind.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Optional

import pytest

from morals import (
	CORRECTED_KANTIAN_CONTRACT,
	BooleanType,
	EnumType,
	IntegerType,
	KantianMotive,
	ListType,
	PremiseDefinition,
)
from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
)
from morals.adapters.sufficiency_inputs import (
	COST_DOCUMENT_FORMAT,
	DOMAIN_DOCUMENT_FORMAT,
	INPUT_DOCUMENT_VERSION,
	PRIOR_DOCUMENT_FORMAT,
	build_cost_model,
	build_explicit_domain_declarations,
	build_prior,
	build_research_preset_declarations,
	parse_budget_overrides,
)
from morals.computation import (
	FactorizedPrior,
	PerLeafCostModel,
	ResourceBudget,
	UniformPrior,
	UnitCostModel,
)
from morals.philosophy.contracts import builtin_engine_contract

_K_MAXIM_CONCEPTION = "kantian.maxim_fails_conception"
_K_MAXIM_WILL = "kantian.maxim_fails_will"
_K_OMISSION_CONCEPTION = "kantian.omission_fails_conception"
_K_HUMANITY_MEANS = "kantian.humanity_used_merely_as_means"
_K_HUMANITY_ENDS = "kantian.humanity_end_adopted"
_K_MOTIVE = "kantian.motive"

_R_POSITION = "rawlsian.least_advantaged_position"
_R_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"

_C_PRINCIPLE = "contractualist.principle"

_KANTIAN_LEAVES = tuple(binding.definition.key for binding in CORRECTED_KANTIAN_CONTRACT.bindings)


def _domain_document(
	values: dict[str, Any],
	note: str = "",
	order_sensitive: Optional[list[str]] = None,
) -> dict[str, Any]:
	return {
		"format": DOMAIN_DOCUMENT_FORMAT,
		"version": INPUT_DOCUMENT_VERSION,
		"values": values,
		"note": note,
		"order_sensitive": [] if order_sensitive is None else order_sensitive,
	}


def _prior_document(kind: str, **fields: Any) -> dict[str, Any]:
	return {
		"format": PRIOR_DOCUMENT_FORMAT,
		"version": INPUT_DOCUMENT_VERSION,
		"kind": kind,
		**fields,
	}


def _cost_document(kind: str, **fields: Any) -> dict[str, Any]:
	return {
		"format": COST_DOCUMENT_FORMAT,
		"version": INPUT_DOCUMENT_VERSION,
		"kind": kind,
		**fields,
	}


def _contracts(*engine_ids: str) -> dict[str, Any]:
	return {engine_id: builtin_engine_contract(engine_id) for engine_id in engine_ids}


def _json_value(definition: PremiseDefinition) -> Any:
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return False
	if isinstance(value_type, EnumType):
		return next(iter(value_type.enum_type)).name
	if isinstance(value_type, IntegerType):
		return 1
	if isinstance(value_type, ListType):
		return []
	return "text"


def _assignment_value(definition: PremiseDefinition) -> Any:
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return False
	if isinstance(value_type, EnumType):
		return next(iter(value_type.enum_type))
	if isinstance(value_type, IntegerType):
		return 1
	if isinstance(value_type, ListType):
		return ()
	return "text"


def _assignment(contract: Any) -> dict[str, Any]:
	return {
		binding.definition.key: _assignment_value(binding.definition)
		for binding in contract.bindings
	}


def _full_per_leaf(contract: Any) -> dict[str, list[dict[str, Any]]]:
	return {
		binding.definition.key: [{"value": _json_value(binding.definition), "weight": 1}]
		for binding in contract.bindings
	}


def _full_costs(contract: Any) -> dict[str, Any]:
	return {binding.definition.key: 1 for binding in contract.bindings}


def test_explicit_domain_converts_and_slices_to_each_engine() -> None:
	document = _domain_document(
		{
			_K_MAXIM_CONCEPTION: [True],
			_K_MOTIVE: ["DUTY"],
			_R_POSITION: [0, 1],
			_R_BEST_ALTERNATIVE: [0],
			_C_PRINCIPLE: ["a principle"],
		},
		note="shared declaration",
		order_sensitive=[_R_POSITION],
	)
	declarations = build_explicit_domain_declarations(
		document, _contracts("kantian", "rawlsian", "contractualist")
	)

	assert set(declarations) == {"kantian", "rawlsian", "contractualist"}
	kantian = declarations["kantian"]
	assert isinstance(kantian, FiniteDomainDeclaration)
	assert kantian.engine_id == "kantian"
	assert kantian.note == "shared declaration"
	assert kantian.leaves == (_K_MAXIM_CONCEPTION, _K_MOTIVE)
	assert kantian.values[_K_MAXIM_CONCEPTION] == (True,)
	assert kantian.order_sensitive == frozenset()

	rawlsian = declarations["rawlsian"]
	assert rawlsian.leaves == (_R_POSITION, _R_BEST_ALTERNATIVE)
	assert rawlsian.values[_R_POSITION] == (0, 1)
	assert rawlsian.order_sensitive == frozenset({_R_POSITION})

	contractualist = declarations["contractualist"]
	assert contractualist.leaves == (_C_PRINCIPLE,)
	assert contractualist.values[_C_PRINCIPLE] == ("a principle",)


def test_domain_leaf_bound_by_no_selected_engine_is_an_error() -> None:
	document = _domain_document({_K_MAXIM_CONCEPTION: [True], _R_POSITION: [0]})
	with pytest.raises(ValueError, match="bound by no selected engine"):
		build_explicit_domain_declarations(document, _contracts("kantian"))


def test_domain_allows_a_selected_engine_with_no_declared_leaf() -> None:
	document = _domain_document({_K_MAXIM_CONCEPTION: [True]})
	declarations = build_explicit_domain_declarations(document, _contracts("kantian", "rawlsian"))
	assert set(declarations) == {"kantian"}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"document,message",
	[
		([], "must be a JSON object"),
		(
			{"format": "wrong", "version": "1", "values": {_K_MAXIM_CONCEPTION: [True]}},
			"format",
		),
		({"format": DOMAIN_DOCUMENT_FORMAT, "version": "2", "values": {}}, "version"),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_K_MAXIM_CONCEPTION: [True]},
				"extra": 1,
			},
			"unknown field",
		),
		({"format": DOMAIN_DOCUMENT_FORMAT, "version": "1", "values": {}}, "non-empty"),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_K_MAXIM_CONCEPTION: True},
			},
			"JSON array",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_K_MAXIM_CONCEPTION: []},
			},
			"must not be empty",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_K_MAXIM_CONCEPTION: [1]},
			},
			"expected a boolean",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_K_MAXIM_CONCEPTION: [True]},
				"order_sensitive": "maxim",
			},
			"order_sensitive must be a JSON array",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_K_MAXIM_CONCEPTION: [True]},
				"order_sensitive": [_R_POSITION],
			},
			"undeclared leaf",
		),
	],
)
def test_malformed_domain_documents_are_rejected(document: Any, message: str) -> None:
	with pytest.raises((TypeError, ValueError), match=message):
		build_explicit_domain_declarations(document, _contracts("kantian"))


def test_domain_enum_value_uses_the_engine_premise_definition() -> None:
	document = _domain_document({_K_MOTIVE: ["NOT_A_MOTIVE"]})
	with pytest.raises(ValueError, match="not a member"):
		build_explicit_domain_declarations(document, _contracts("kantian"))


def test_research_presets_are_selected_explicitly() -> None:
	declarations = build_research_preset_declarations(["kantian", "rawlsian"])
	assert declarations["kantian"].total_size() == 96
	assert declarations["rawlsian"].total_size() == 72
	assert declarations["kantian"].strategy.value == "experimental_preset"
	with pytest.raises(ValueError, match="no research preset"):
		build_research_preset_declarations(["ethics_of_care"])


def test_research_preset_requests_reject_duplicate_engines() -> None:
	with pytest.raises(ValueError, match="more than once"):
		build_research_preset_declarations(["kantian", "kantian"])


def test_uniform_prior_is_explicit() -> None:
	contract = builtin_engine_contract("kantian")
	prior = build_prior(_prior_document("uniform"), contract)
	assert isinstance(prior, UniformPrior)
	assert prior.weight(_assignment(contract)) == Fraction(1)


def test_factorized_prior_accepts_exact_weights_and_converts_values() -> None:
	contract = builtin_engine_contract("kantian")
	per_leaf = _full_per_leaf(contract)
	per_leaf[_K_MAXIM_CONCEPTION] = [{"value": True, "weight": 2}]
	per_leaf[_K_MOTIVE] = [
		{"value": "DUTY", "weight": {"numerator": 1, "denominator": 2}},
		{"value": "INCLINATION", "weight": 0},
	]
	prior = build_prior(_prior_document("factorized", per_leaf=per_leaf), contract)
	assert isinstance(prior, FactorizedPrior)
	assignment = _assignment(contract)
	assignment[_K_MAXIM_CONCEPTION] = True
	assignment[_K_MOTIVE] = KantianMotive.DUTY
	assert prior.weight(assignment) == Fraction(1)
	zero_assignment = dict(assignment)
	zero_assignment[_K_MOTIVE] = KantianMotive.INCLINATION
	assert prior.weight(zero_assignment) == Fraction(0)


def test_correlated_prior_document_is_deferred() -> None:
	contract = builtin_engine_contract("kantian")
	document = _prior_document(
		"correlated",
		leaves=[_K_MAXIM_CONCEPTION, _K_MAXIM_WILL],
		rows=[
			{
				"assignment": {_K_MAXIM_CONCEPTION: True, _K_MAXIM_WILL: False},
				"weight": 1,
			}
		],
	)
	with pytest.raises(ValueError, match="deferred to 0.8"):
		build_prior(document, contract)


def test_prior_values_are_converted_through_enum_premise_definitions() -> None:
	contract = builtin_engine_contract("utilitarian")
	json_values: dict[str, Any] = {}
	assignment: dict[str, Any] = {}
	for binding in contract.bindings:
		definition = binding.definition
		json_values[definition.key] = _json_value(definition)
		assignment[definition.key] = _assignment_value(definition)
	document = _prior_document(
		"factorized",
		per_leaf={
			binding.definition.key: [{"value": json_values[binding.definition.key], "weight": 1}]
			for binding in contract.bindings
		},
	)
	prior = build_prior(document, contract)
	assert isinstance(prior, FactorizedPrior)
	assert prior.weight(assignment) == Fraction(1)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"document,message",
	[
		([], "must be a JSON object"),
		({"format": "wrong", "version": "1", "kind": "uniform"}, "format"),
		({"format": PRIOR_DOCUMENT_FORMAT, "version": "2", "kind": "uniform"}, "version"),
		(_prior_document("unknown"), "unsupported kind"),
		(_prior_document("uniform", per_leaf={}), "takes no per_leaf"),
		(_prior_document("factorized", weights={}), "unknown field"),
		(_prior_document("factorized", per_leaf={}, rows=[]), "takes per_leaf"),
		(
			_prior_document(
				"factorized",
				per_leaf={
					**_full_per_leaf(builtin_engine_contract("kantian")),
					"unknown.leaf": [{"value": 1, "weight": 1}],
				},
			),
			"not bound by the selected engine",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					_K_MAXIM_CONCEPTION: [{"value": True, "weight": 1}],
				},
			),
			"must name every selected-engine leaf",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					**_full_per_leaf(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: [{"value": True, "weight": 1.5}],
				},
			),
			"got float",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					**_full_per_leaf(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: [{"value": True, "weight": True}],
				},
			),
			"got bool",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					**_full_per_leaf(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: [{"value": True, "weight": math.nan}],
				},
			),
			"got float",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					**_full_per_leaf(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: [
						{"value": True, "weight": {"numerator": 1, "denominator": 0}}
					],
				},
			),
			"denominator must be positive",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					**_full_per_leaf(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: [
						{"value": True, "weight": {"numerator": -1, "denominator": 2}}
					],
				},
			),
			"numerator must be non-negative",
		),
	],
)
def test_malformed_prior_documents_are_rejected(document: Any, message: str) -> None:
	with pytest.raises((TypeError, ValueError), match=message):
		build_prior(document, builtin_engine_contract("kantian"))


def test_unit_cost_model_is_explicit() -> None:
	model = build_cost_model(_cost_document("unit"), builtin_engine_contract("kantian"))
	assert isinstance(model, UnitCostModel)
	assert model.cost(_K_MAXIM_CONCEPTION) == Fraction(1)


def test_per_leaf_cost_model_accepts_numbers_and_fractions() -> None:
	costs = _full_costs(CORRECTED_KANTIAN_CONTRACT)
	costs[_K_MAXIM_CONCEPTION] = 2
	costs[_K_MOTIVE] = {"numerator": 1, "denominator": 2}
	model = build_cost_model(
		_cost_document("per_leaf", costs=costs),
		builtin_engine_contract("kantian"),
	)
	assert isinstance(model, PerLeafCostModel)
	assert model.cost(_K_MAXIM_CONCEPTION) == Fraction(2)
	assert model.cost(_K_MOTIVE) == Fraction(1, 2)


def test_per_leaf_cost_model_accepts_finite_floats() -> None:
	costs = _full_costs(CORRECTED_KANTIAN_CONTRACT)
	costs[_K_MAXIM_CONCEPTION] = 1.5
	model = build_cost_model(
		_cost_document("per_leaf", costs=costs),
		builtin_engine_contract("kantian"),
	)
	assert model.cost(_K_MAXIM_CONCEPTION) == Fraction(3, 2)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"document,message",
	[
		([], "must be a JSON object"),
		({"format": "wrong", "version": "1", "kind": "unit"}, "format"),
		({"format": COST_DOCUMENT_FORMAT, "version": "2", "kind": "unit"}, "version"),
		(_cost_document("unknown"), "unsupported kind"),
		(_cost_document("unit", costs={}), "takes no costs"),
		(
			_cost_document("per_leaf", costs={_K_MAXIM_CONCEPTION: 1}),
			"must name every selected-engine leaf",
		),
		(
			_cost_document(
				"per_leaf",
				costs={
					**_full_costs(CORRECTED_KANTIAN_CONTRACT),
					"unknown.leaf": 1,
				},
			),
			"not bound by the selected engine",
		),
		(
			_cost_document(
				"per_leaf",
				costs={**_full_costs(CORRECTED_KANTIAN_CONTRACT), _K_MAXIM_CONCEPTION: -1},
			),
			"non-negative",
		),
		(
			_cost_document(
				"per_leaf",
				costs={
					**_full_costs(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: True,
				},
			),
			"got bool",
		),
		(
			_cost_document(
				"per_leaf",
				costs={
					**_full_costs(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: math.nan,
				},
			),
			"finite",
		),
		(
			_cost_document(
				"per_leaf",
				costs={
					**_full_costs(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: math.inf,
				},
			),
			"finite",
		),
		(
			_cost_document(
				"per_leaf",
				costs={
					**_full_costs(CORRECTED_KANTIAN_CONTRACT),
					_K_MAXIM_CONCEPTION: {"numerator": 1, "denominator": 0},
				},
			),
			"denominator must be positive",
		),
	],
)
def test_malformed_cost_documents_are_rejected(document: Any, message: str) -> None:
	with pytest.raises((TypeError, ValueError), match=message):
		build_cost_model(document, builtin_engine_contract("kantian"))


def test_budget_overrides_map_every_pool_to_its_resource_field() -> None:
	names = (
		"completions",
		"evaluations",
		"validations",
		"states",
		"scans",
		"candidates",
		"reasons",
		"forks",
		"profile_evaluations",
	)
	budget = parse_budget_overrides([f"{name}={index}" for index, name in enumerate(names)])
	assert isinstance(budget, ResourceBudget)
	assert budget.max_completions == 0
	assert budget.max_evaluations == 1
	assert budget.max_validations == 2
	assert budget.max_states == 3
	assert budget.max_scans == 4
	assert budget.max_candidates == 5
	assert budget.max_reasons == 6
	assert budget.max_forks == 7
	assert budget.max_profile_evaluations == 8


def test_budget_overrides_keep_other_defaults_and_accept_zero() -> None:
	assert parse_budget_overrides([]) is None
	budget = parse_budget_overrides([" states = 0 "])
	assert budget is not None
	assert budget.max_states == 0
	assert budget.max_completions == ResourceBudget().max_completions
	assert budget.max_evaluations == ResourceBudget().max_evaluations


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"values,error",
	[
		(["states"], ValueError),
		(["=5"], ValueError),
		(["states="], ValueError),
		(["nope=5"], ValueError),
		(["states=-1"], ValueError),
		(["states=+1"], ValueError),
		(["states=1.0"], ValueError),
		(["states=1", "states=2"], ValueError),
		(["states=1", " states=2"], ValueError),
		([1], TypeError),
		("states=1", TypeError),
	],
)
def test_malformed_budget_overrides_are_rejected(values: Any, error: type[BaseException]) -> None:
	with pytest.raises(error):
		parse_budget_overrides(values)
