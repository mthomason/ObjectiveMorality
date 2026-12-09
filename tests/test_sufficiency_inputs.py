# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Versioned domain, prior, cost, and budget input documents for ``analyze``."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Optional

import pytest

from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
	ResearchDomainPreset,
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
	CorrelatedPrior,
	DomainStrategy,
	FactorizedPrior,
	PerLeafCostModel,
	ResourceBudget,
	UniformPrior,
	UnitCostModel,
)
from morals.philosophy.contracts import EnumType, builtin_engine_contract

_SELF_COLLAPSE = "universalized_result.self_collapse"
_CONTRADICTION = "universalized_result.contradiction_in_will"
_TRUST = "cooperative_outcome.societal_trust_change"
_BREACH = "trust_impact.breach"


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


def test_explicit_domain_converts_and_slices_to_each_engine() -> None:
	document = _domain_document(
		{
			_SELF_COLLAPSE: [True],
			_CONTRADICTION: [False, True],
			_TRUST: [0, 1],
			_BREACH: [False],
		},
		note="shared declaration",
		order_sensitive=[_BREACH],
	)
	declarations = build_explicit_domain_declarations(
		document, _contracts("kantian", "rawlsian", "contractualist")
	)

	assert set(declarations) == {"kantian", "rawlsian", "contractualist"}
	kantian = declarations["kantian"]
	assert isinstance(kantian, FiniteDomainDeclaration)
	assert kantian.engine_id == "kantian"
	assert kantian.note == "shared declaration"
	assert kantian.leaves == (_SELF_COLLAPSE, _CONTRADICTION)
	assert kantian.values[_SELF_COLLAPSE] == (True,)
	assert kantian.values[_CONTRADICTION] == (False, True)
	assert kantian.order_sensitive == frozenset()

	rawlsian = declarations["rawlsian"]
	assert rawlsian.leaves == (_TRUST,)
	assert rawlsian.values[_TRUST] == (0, 1)
	assert rawlsian.order_sensitive == frozenset()

	contractualist = declarations["contractualist"]
	assert contractualist.leaves == (_BREACH, _TRUST)
	assert contractualist.values[_BREACH] == (False,)
	assert contractualist.order_sensitive == frozenset({_BREACH})


def test_domain_leaf_bound_by_no_selected_engine_is_an_error() -> None:
	document = _domain_document({_SELF_COLLAPSE: [True], _TRUST: [0]})
	with pytest.raises(ValueError, match="bound by no selected engine"):
		build_explicit_domain_declarations(document, _contracts("kantian"))


def test_domain_allows_a_selected_engine_with_no_declared_leaf() -> None:
	document = _domain_document({_SELF_COLLAPSE: [True]})
	declarations = build_explicit_domain_declarations(document, _contracts("kantian", "rawlsian"))
	assert set(declarations) == {"kantian"}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"document,message",
	[
		([], "must be a JSON object"),
		({"format": "wrong", "version": "1", "values": {_SELF_COLLAPSE: [True]}}, "format"),
		({"format": DOMAIN_DOCUMENT_FORMAT, "version": "2", "values": {}}, "version"),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_SELF_COLLAPSE: [True]},
				"extra": 1,
			},
			"unknown field",
		),
		({"format": DOMAIN_DOCUMENT_FORMAT, "version": "1", "values": {}}, "non-empty"),
		(
			{"format": DOMAIN_DOCUMENT_FORMAT, "version": "1", "values": {_SELF_COLLAPSE: True}},
			"JSON array",
		),
		(
			{"format": DOMAIN_DOCUMENT_FORMAT, "version": "1", "values": {_SELF_COLLAPSE: []}},
			"must not be empty",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_SELF_COLLAPSE: [1]},
			},
			"expected a boolean",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_SELF_COLLAPSE: [True]},
				"order_sensitive": "self_collapse",
			},
			"order_sensitive must be a JSON array",
		),
		(
			{
				"format": DOMAIN_DOCUMENT_FORMAT,
				"version": "1",
				"values": {_SELF_COLLAPSE: [True]},
				"order_sensitive": [_TRUST],
			},
			"undeclared leaf",
		),
	],
)
def test_malformed_domain_documents_are_rejected(document: Any, message: str) -> None:
	with pytest.raises((TypeError, ValueError), match=message):
		build_explicit_domain_declarations(document, _contracts("kantian"))


def test_domain_enum_value_uses_the_engine_premise_definition() -> None:
	horizon = "consequences.time_horizon"
	document = _domain_document({horizon: ["NOT_A_HORIZON"]})
	with pytest.raises(ValueError, match="not a member"):
		build_explicit_domain_declarations(document, _contracts("utilitarian"))


def test_research_presets_are_labelled_and_remain_lazy() -> None:
	declarations = build_research_preset_declarations(["kantian", "rawlsian"])
	assert list(declarations) == ["kantian", "rawlsian"]
	kantian = declarations["kantian"]
	assert isinstance(kantian, ResearchDomainPreset)
	assert kantian.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert kantian.engine_id == "kantian"
	assert "Experimental research preset" in kantian.note
	assert kantian.leaves == (_SELF_COLLAPSE, _CONTRADICTION)
	assert kantian.size_for(_SELF_COLLAPSE) == 2
	rawlsian = declarations["rawlsian"]
	assert rawlsian.leaves == (_TRUST,)
	assert rawlsian.size_for(_TRUST) == 7


def test_research_preset_rejects_unknown_and_duplicate_engines() -> None:
	with pytest.raises(ValueError, match="no research preset"):
		build_research_preset_declarations(["not_an_engine"])
	with pytest.raises(ValueError, match="more than once"):
		build_research_preset_declarations(["kantian", "kantian"])


def test_uniform_prior_is_explicit() -> None:
	prior = build_prior(_prior_document("uniform"), builtin_engine_contract("kantian"))
	assert isinstance(prior, UniformPrior)
	assert prior.weight({_SELF_COLLAPSE: True, _CONTRADICTION: False}) == Fraction(1)


def test_factorized_prior_accepts_exact_weights_and_converts_values() -> None:
	document = _prior_document(
		"factorized",
		per_leaf={
			_SELF_COLLAPSE: [{"value": True, "weight": 2}],
			_CONTRADICTION: [
				{"value": False, "weight": {"numerator": 1, "denominator": 2}},
				{"value": True, "weight": 0},
			],
		},
	)
	prior = build_prior(document, builtin_engine_contract("kantian"))
	assert isinstance(prior, FactorizedPrior)
	assert prior.weight({_SELF_COLLAPSE: True, _CONTRADICTION: False}) == Fraction(1)
	assert prior.weight({_SELF_COLLAPSE: True, _CONTRADICTION: True}) == Fraction(0)


def test_correlated_prior_accepts_complete_assignments() -> None:
	document = _prior_document(
		"correlated",
		leaves=[_SELF_COLLAPSE, _CONTRADICTION],
		rows=[
			{
				"assignment": {_SELF_COLLAPSE: True, _CONTRADICTION: False},
				"weight": 1,
			},
			{
				"assignment": {_SELF_COLLAPSE: True, _CONTRADICTION: True},
				"weight": {"numerator": 1, "denominator": 2},
			},
		],
	)
	prior = build_prior(document, builtin_engine_contract("kantian"))
	assert isinstance(prior, CorrelatedPrior)
	assert prior.leaves == (_SELF_COLLAPSE, _CONTRADICTION)
	assert prior.weight({_SELF_COLLAPSE: True, _CONTRADICTION: True}) == Fraction(1, 2)


def test_prior_values_are_converted_through_enum_premise_definitions() -> None:
	contract = builtin_engine_contract("utilitarian")
	json_values: dict[str, Any] = {}
	assignment: dict[str, Any] = {}
	for binding in contract.bindings:
		definition = binding.definition
		if isinstance(definition.value_type, EnumType):
			member = next(iter(definition.value_type.enum_type))
			json_values[binding.definition.key] = member.name
			assignment[binding.definition.key] = member
		else:
			json_values[binding.definition.key] = 1
			assignment[binding.definition.key] = 1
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
					_SELF_COLLAPSE: [{"value": True, "weight": 1}],
					_CONTRADICTION: [{"value": False, "weight": 1}],
					"unknown.leaf": [{"value": 1, "weight": 1}],
				},
			),
			"not bound by the selected engine",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={_SELF_COLLAPSE: [{"value": True, "weight": 1}]},
			),
			"must name every selected-engine leaf",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					_SELF_COLLAPSE: [{"value": True, "weight": 1.5}],
					_CONTRADICTION: [{"value": False, "weight": 1}],
				},
			),
			"got float",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					_SELF_COLLAPSE: [{"value": True, "weight": True}],
					_CONTRADICTION: [{"value": False, "weight": 1}],
				},
			),
			"got bool",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					_SELF_COLLAPSE: [{"value": True, "weight": math.nan}],
					_CONTRADICTION: [{"value": False, "weight": 1}],
				},
			),
			"got float",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					_SELF_COLLAPSE: [{"value": True, "weight": {"numerator": 1, "denominator": 0}}],
					_CONTRADICTION: [{"value": False, "weight": 1}],
				},
			),
			"denominator must be positive",
		),
		(
			_prior_document(
				"factorized",
				per_leaf={
					_SELF_COLLAPSE: [
						{"value": True, "weight": {"numerator": -1, "denominator": 2}}
					],
					_CONTRADICTION: [{"value": False, "weight": 1}],
				},
			),
			"numerator must be non-negative",
		),
		(_prior_document("correlated", assignments=[]), "unknown field"),
		(_prior_document("correlated", rows=[]), "leaves must be a non-empty JSON array"),
		(
			_prior_document(
				"correlated",
				leaves=[_SELF_COLLAPSE],
				rows=[],
			),
			"must name every selected-engine leaf",
		),
		(
			_prior_document(
				"correlated",
				leaves=[_SELF_COLLAPSE, _CONTRADICTION, "unknown.leaf"],
				rows=[],
			),
			"not bound by the selected engine",
		),
		(
			_prior_document(
				"correlated",
				leaves=[_SELF_COLLAPSE, _SELF_COLLAPSE],
				rows=[],
			),
			"duplicate prior leaf",
		),
		(
			_prior_document(
				"correlated",
				leaves=[_SELF_COLLAPSE, _CONTRADICTION],
			),
			"rows must be a non-empty JSON array",
		),
		(
			_prior_document(
				"correlated",
				leaves=[_SELF_COLLAPSE, _CONTRADICTION],
				rows=[
					{"assignment": {_SELF_COLLAPSE: True}, "weight": 1},
				],
			),
			"must name exactly the prior leaves",
		),
		(
			_prior_document(
				"correlated",
				leaves=[_SELF_COLLAPSE, _CONTRADICTION],
				rows=[
					{
						"assignment": {_SELF_COLLAPSE: True, _CONTRADICTION: False},
						"weight": 1,
					},
					{
						"assignment": {_SELF_COLLAPSE: True, _CONTRADICTION: False},
						"weight": 2,
					},
				],
			),
			"duplicate correlated prior assignment",
		),
	],
)
def test_malformed_prior_documents_are_rejected(document: Any, message: str) -> None:
	with pytest.raises((TypeError, ValueError), match=message):
		build_prior(document, builtin_engine_contract("kantian"))


def test_unit_cost_model_is_explicit() -> None:
	model = build_cost_model(_cost_document("unit"), builtin_engine_contract("kantian"))
	assert isinstance(model, UnitCostModel)
	assert model.cost(_SELF_COLLAPSE) == Fraction(1)


def test_per_leaf_cost_model_accepts_numbers_and_fractions() -> None:
	document = _cost_document(
		"per_leaf",
		costs={
			_SELF_COLLAPSE: 2,
			_CONTRADICTION: {"numerator": 1, "denominator": 2},
		},
	)
	model = build_cost_model(document, builtin_engine_contract("kantian"))
	assert isinstance(model, PerLeafCostModel)
	assert model.cost(_SELF_COLLAPSE) == Fraction(2)
	assert model.cost(_CONTRADICTION) == Fraction(1, 2)


def test_per_leaf_cost_model_accepts_finite_floats() -> None:
	document = _cost_document(
		"per_leaf",
		costs={_SELF_COLLAPSE: 1.5, _CONTRADICTION: 2},
	)
	model = build_cost_model(document, builtin_engine_contract("kantian"))
	assert model.cost(_SELF_COLLAPSE) == Fraction(3, 2)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"document,message",
	[
		([], "must be a JSON object"),
		({"format": "wrong", "version": "1", "kind": "unit"}, "format"),
		({"format": COST_DOCUMENT_FORMAT, "version": "2", "kind": "unit"}, "version"),
		(_cost_document("unknown"), "unsupported kind"),
		(_cost_document("unit", costs={}), "takes no costs"),
		(
			_cost_document("per_leaf", costs={_SELF_COLLAPSE: 1}),
			"must name every selected-engine leaf",
		),
		(
			_cost_document(
				"per_leaf",
				costs={_SELF_COLLAPSE: 1, _CONTRADICTION: 1, "unknown.leaf": 1},
			),
			"not bound by the selected engine",
		),
		(
			_cost_document("per_leaf", costs={_SELF_COLLAPSE: -1, _CONTRADICTION: 1}),
			"non-negative",
		),
		(
			_cost_document("per_leaf", costs={_SELF_COLLAPSE: True, _CONTRADICTION: 1}),
			"got bool",
		),
		(
			_cost_document("per_leaf", costs={_SELF_COLLAPSE: math.nan, _CONTRADICTION: 1}),
			"finite",
		),
		(
			_cost_document(
				"per_leaf",
				costs={_SELF_COLLAPSE: math.inf, _CONTRADICTION: 1},
			),
			"finite",
		),
		(
			_cost_document(
				"per_leaf",
				costs={
					_SELF_COLLAPSE: {"numerator": 1, "denominator": 0},
					_CONTRADICTION: 1,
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
