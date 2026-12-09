#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Versioned input documents for a sufficiency analysis.

These three small JSON families make the finite domain, the probability model,
and the query costs explicit. Nothing here supplies a default: an analysis with
no domain declaration keeps the contract domains, an analysis with no prior and
cost model computes no expected-cost quantities, and an analysis with no budget
overrides uses the provisional resource caps.

The documents are deliberately versioned because the CLI accepts them from a
file. The format name and version are checked exactly, unknown fields are
rejected, and premise values are converted through each selected engine's real
premise binding. A malformed document therefore fails at the input boundary
with a field-oriented :class:`ValueError` or :class:`TypeError`, not somewhere
inside the computation layer.

Experimental research presets are a separate entry point. They are labelled
``EXPERIMENTAL_PRESET`` by :mod:`morals.adapters.declared_domains` and are never
selected implicitly.
"""

import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from fractions import Fraction
from typing import Any, Optional, Tuple

from ..computation import (
	CorrelatedPrior,
	CostModel,
	FactorizedPrior,
	PerLeafCostModel,
	Prior,
	ResourceBudget,
	UniformPrior,
	UnitCostModel,
)
from ..philosophy.contracts import EngineContract, PremiseDefinition
from .declared_domains import (
	FiniteDomainDeclaration,
	ResearchDomainPreset,
	research_preset,
)

DOMAIN_DOCUMENT_FORMAT = "objective-morality-domain"
PRIOR_DOCUMENT_FORMAT = "objective-morality-prior"
COST_DOCUMENT_FORMAT = "objective-morality-costs"
INPUT_DOCUMENT_VERSION = "1"

_BUDGET_FIELDS: Mapping[str, str] = {
	"completions": "max_completions",
	"evaluations": "max_evaluations",
	"validations": "max_validations",
	"states": "max_states",
	"scans": "max_scans",
	"candidates": "max_candidates",
	"reasons": "max_reasons",
	"forks": "max_forks",
	"profile_evaluations": "max_profile_evaluations",
}

_NON_NEGATIVE_INTEGER_PATTERN = re.compile(r"^[0-9]+$")


def _require_mapping(value: object, description: str) -> Mapping[str, Any]:
	if not isinstance(value, Mapping):
		raise TypeError(f"{description} must be a JSON object; got {type(value).__name__}")
	for key in value:
		if not isinstance(key, str):
			raise TypeError(f"{description} field names must be strings; got {type(key).__name__}")
	return value


def _require_format_and_version(
	document: Mapping[str, Any],
	expected_format: str,
	description: str,
) -> None:
	actual_format = document.get("format")
	if actual_format != expected_format:
		raise ValueError(
			f"{description}: unsupported format {actual_format!r}; expected {expected_format!r}"
		)
	actual_version = document.get("version")
	if actual_version != INPUT_DOCUMENT_VERSION:
		raise ValueError(
			f"{description}: unsupported version {actual_version!r}; "
			f"expected {INPUT_DOCUMENT_VERSION!r}"
		)


def _reject_unknown_fields(
	document: Mapping[str, Any],
	allowed: Sequence[str],
	description: str,
) -> None:
	unknown = sorted(set(document) - set(allowed))
	if unknown:
		names = ", ".join(repr(name) for name in unknown)
		raise ValueError(f"{description}: unknown field(s): {names}")


def _optional_note(document: Mapping[str, Any], description: str) -> str:
	note = document.get("note", "")
	if not isinstance(note, str):
		raise TypeError(f"{description}: note must be a string")
	return note


def _convert_premise_value(
	definition: PremiseDefinition,
	raw_value: object,
	path: str,
) -> object:
	"""Convert one JSON value through the real premise definition and validate it."""
	try:
		value = definition.value_type.from_json_value(raw_value)
	except (TypeError, ValueError) as error:
		raise ValueError(f"{path}: {error}") from error
	errors = definition.validate_value(value, path)
	if errors:
		raise ValueError("; ".join(errors))
	return value


def _declared_values(
	document: Mapping[str, Any],
	contract: EngineContract,
) -> Tuple[dict[str, Tuple[object, ...]], frozenset[str]]:
	"""Return one engine's converted slice of an explicit value declaration."""
	raw_values = document["values"]
	if not isinstance(raw_values, Mapping) or not raw_values:
		raise ValueError("domain document: values must be a non-empty JSON object")
	raw_order_sensitive = document.get("order_sensitive", [])
	if not isinstance(raw_order_sensitive, list):
		raise TypeError("domain document: order_sensitive must be a JSON array")
	order_sensitive_names: list[str] = []
	for index, leaf in enumerate(raw_order_sensitive):
		if not isinstance(leaf, str) or not leaf:
			raise ValueError(
				f"domain document: order_sensitive[{index}] must be a non-empty leaf name"
			)
		if leaf not in raw_values:
			raise ValueError(f"domain document: order_sensitive names undeclared leaf {leaf!r}")
		order_sensitive_names.append(leaf)
	if len(set(order_sensitive_names)) != len(order_sensitive_names):
		raise ValueError("domain document: order_sensitive names must be unique")

	values: dict[str, Tuple[object, ...]] = {}
	for binding in contract.bindings:
		leaf = binding.definition.key
		if leaf not in raw_values:
			continue
		raw_leaf_values = raw_values[leaf]
		path = f"domain values for {leaf!r}"
		if not isinstance(raw_leaf_values, list):
			raise TypeError(f"{path}: expected a JSON array; got {type(raw_leaf_values).__name__}")
		if not raw_leaf_values:
			raise ValueError(f"{path}: a declared leaf domain must not be empty")
		converted: list[object] = []
		for index, raw_value in enumerate(raw_leaf_values):
			converted.append(
				_convert_premise_value(binding.definition, raw_value, f"{path}[{index}]")
			)
		values[leaf] = tuple(converted)
	sensitive = frozenset(leaf for leaf in order_sensitive_names if leaf in values)
	return values, sensitive


def build_explicit_domain_declarations(
	document: object,
	contracts: Mapping[str, EngineContract],
) -> dict[str, FiniteDomainDeclaration]:
	"""Build one explicit declaration per selected engine from a domain document.

	``contracts`` maps each selected engine ID to its contract and preserves the
	caller's selected order. Every declared leaf must be bound by at least one
	selected engine. A declaration is sliced to exactly the leaves that engine
	binds, in contract binding order; leaves bound by no selected engine make the
	document invalid rather than being ignored.
	"""
	if not isinstance(contracts, Mapping) or not contracts:
		raise ValueError("a domain declaration needs at least one selected engine")
	described_contracts: dict[str, EngineContract] = {}
	for engine_id, contract in contracts.items():
		if not isinstance(engine_id, str) or not engine_id:
			raise TypeError("contract keys must be non-empty engine IDs")
		if not isinstance(contract, EngineContract):
			raise TypeError(f"{engine_id}: contract must be an EngineContract")
		described_contracts[engine_id] = contract
	parsed = _require_mapping(document, "domain document")
	_reject_unknown_fields(
		parsed,
		("format", "version", "values", "note", "order_sensitive"),
		"domain document",
	)
	_require_format_and_version(parsed, DOMAIN_DOCUMENT_FORMAT, "domain document")
	note = _optional_note(parsed, "domain document")
	raw_values = parsed.get("values")
	if not isinstance(raw_values, Mapping) or not raw_values:
		raise ValueError("domain document: values must be a non-empty JSON object")

	bound_leaves = {
		binding.definition.key
		for contract in described_contracts.values()
		for binding in contract.bindings
	}
	for leaf in raw_values:
		if not isinstance(leaf, str) or not leaf:
			raise ValueError("domain document: every declared leaf must be a non-empty string")
		if leaf not in bound_leaves:
			raise ValueError(
				f"domain document: declared leaf {leaf!r} is bound by no selected engine"
			)

	declarations: dict[str, FiniteDomainDeclaration] = {}
	for engine_id, contract in described_contracts.items():
		values, order_sensitive = _declared_values(parsed, contract)
		if not values:
			continue
		declarations[engine_id] = FiniteDomainDeclaration(
			values=values,
			note=note,
			order_sensitive=order_sensitive,
			engine_id=engine_id,
		)
	return declarations


def build_research_preset_declarations(
	engine_ids: Sequence[str],
) -> dict[str, ResearchDomainPreset]:
	"""Map every selected engine to its labelled experimental research preset."""
	if isinstance(engine_ids, (str, bytes)) or not isinstance(engine_ids, Sequence):
		raise TypeError("engine_ids must be a sequence of engine IDs")
	if not engine_ids:
		raise ValueError("a research preset needs at least one selected engine")
	declarations: dict[str, ResearchDomainPreset] = {}
	for engine_id in engine_ids:
		if not isinstance(engine_id, str) or not engine_id:
			raise TypeError("engine IDs must be non-empty strings")
		if engine_id in declarations:
			raise ValueError(f"engine {engine_id!r} is selected more than once")
		try:
			declarations[engine_id] = research_preset(engine_id)
		except KeyError as error:
			raise ValueError(str(error)) from error
	return declarations


def _exact_nonnegative(value: object, path: str, quantity: str) -> Fraction:
	"""Parse an exact nonnegative weight or cost without accepting a float or bool."""
	if isinstance(value, bool):
		raise ValueError(f"{path}: {quantity} must be an integer or an exact fraction; got bool")
	if isinstance(value, int):
		if value < 0:
			raise ValueError(f"{path}: {quantity} must be non-negative")
		return Fraction(value)
	if isinstance(value, Mapping):
		keys = set(value)
		if keys != {"numerator", "denominator"}:
			raise ValueError(
				f"{path}: an exact {quantity} must have exactly numerator and denominator"
			)
		numerator = value["numerator"]
		denominator = value["denominator"]
		if isinstance(numerator, bool) or not isinstance(numerator, int):
			raise ValueError(f"{path}: numerator must be an integer")
		if isinstance(denominator, bool) or not isinstance(denominator, int):
			raise ValueError(f"{path}: denominator must be an integer")
		if numerator < 0:
			raise ValueError(f"{path}: numerator must be non-negative")
		if denominator <= 0:
			raise ValueError(f"{path}: denominator must be positive")
		return Fraction(numerator, denominator)
	raise ValueError(
		f"{path}: {quantity} must be an integer or a "
		"{'numerator': integer, 'denominator': positive integer} object; "
		f"got {type(value).__name__}"
	)


def _nonnegative_cost(value: object, path: str) -> Fraction:
	"""Parse a finite nonnegative query cost.

	A cost may be an integer, a finite JSON number, or an exact fraction object.
	Booleans and non-finite numbers are rejected.
	"""
	if isinstance(value, bool):
		raise ValueError(f"{path}: cost must be a non-negative number; got bool")
	if isinstance(value, int):
		if value < 0:
			raise ValueError(f"{path}: cost must be non-negative")
		return Fraction(value)
	if isinstance(value, float):
		if not math.isfinite(value):
			raise ValueError(f"{path}: cost must be finite")
		if value < 0:
			raise ValueError(f"{path}: cost must be non-negative")
		return Fraction(value)
	if isinstance(value, Mapping):
		return _exact_nonnegative(value, path, "cost")
	raise ValueError(
		f"{path}: cost must be a non-negative number or an exact fraction object; "
		f"got {type(value).__name__}"
	)


def _prior_header(document: object) -> Tuple[Mapping[str, Any], str]:
	parsed = _require_mapping(document, "prior document")
	_reject_unknown_fields(
		parsed,
		("format", "version", "kind", "per_leaf", "leaves", "rows", "note"),
		"prior document",
	)
	_require_format_and_version(parsed, PRIOR_DOCUMENT_FORMAT, "prior document")
	kind = parsed.get("kind")
	if not isinstance(kind, str):
		raise TypeError("prior document: kind must be a string")
	if kind not in ("uniform", "factorized", "correlated"):
		raise ValueError(
			f"prior document: unsupported kind {kind!r}; "
			"expected 'uniform', 'factorized', or 'correlated'"
		)
	_optional_note(parsed, "prior document")
	return parsed, kind


def _contract_leaves(contract: EngineContract) -> Tuple[str, ...]:
	return tuple(binding.definition.key for binding in contract.bindings)


def _contract_definitions(contract: EngineContract) -> dict[str, PremiseDefinition]:
	return {binding.definition.key: binding.definition for binding in contract.bindings}


def _correlated_leaf_names(
	document: Mapping[str, Any],
	contract_leaves: Tuple[str, ...],
) -> Tuple[str, ...]:
	"""Validate a correlated prior's declared leaves against the selected engine."""
	raw_leaves = document.get("leaves")
	if not isinstance(raw_leaves, list) or not raw_leaves:
		raise ValueError("prior document: leaves must be a non-empty JSON array")
	declared: list[str] = []
	for index, leaf in enumerate(raw_leaves):
		if not isinstance(leaf, str) or not leaf:
			raise ValueError(f"prior document: leaves[{index}] must be a non-empty leaf name")
		if leaf in declared:
			raise ValueError(f"prior document: duplicate prior leaf {leaf!r}")
		declared.append(leaf)
	unknown = sorted(set(declared) - set(contract_leaves))
	if unknown:
		names = ", ".join(repr(leaf) for leaf in unknown)
		raise ValueError(
			f"prior document: leaves name leaf(s) not bound by the selected engine: {names}"
		)
	missing = [leaf for leaf in contract_leaves if leaf not in set(declared)]
	if missing:
		names = ", ".join(repr(leaf) for leaf in missing)
		raise ValueError(
			f"prior document: a correlated prior must name every selected-engine "
			f"leaf; missing: {names}"
		)
	return tuple(declared)


def build_prior(document: object, contract: EngineContract) -> Prior:
	"""Build the explicit prior described by one version-1 prior document.

	Premise values are JSON values in the selected engine's real premise
	definitions. A factorized prior has a top-level ``per_leaf`` object mapping
	each selected-engine leaf to a list of ``{"value", "weight"}`` entries. A
	correlated prior has a top-level ``leaves`` array and a ``rows`` array of
	``{"assignment": {leaf: value}, "weight": ...}`` entries. Weights are exact:
	a JSON integer or a ``{"numerator", "denominator"}`` object, never a float or
	bool.
	"""
	if not isinstance(contract, EngineContract):
		raise TypeError("contract must be an EngineContract")
	parsed, kind = _prior_header(document)
	if kind == "uniform":
		if "per_leaf" in parsed or "leaves" in parsed or "rows" in parsed:
			raise ValueError("prior document: a uniform prior takes no per_leaf, leaves, or rows")
		return UniformPrior()

	leaves = _contract_leaves(contract)
	definitions = _contract_definitions(contract)
	if kind == "factorized":
		if "leaves" in parsed or "rows" in parsed:
			raise ValueError(
				"prior document: a factorized prior takes per_leaf, not leaves or rows"
			)
		raw_per_leaf = parsed.get("per_leaf")
		if not isinstance(raw_per_leaf, Mapping) or not raw_per_leaf:
			raise ValueError("prior document: per_leaf must be a non-empty JSON object")
		unknown = sorted(set(raw_per_leaf) - set(leaves))
		if unknown:
			names = ", ".join(repr(leaf) for leaf in unknown)
			raise ValueError(
				f"prior document: per_leaf names leaf(s) not bound by the selected engine: {names}"
			)
		missing = [leaf for leaf in leaves if leaf not in raw_per_leaf]
		if missing:
			names = ", ".join(repr(leaf) for leaf in missing)
			raise ValueError(
				f"prior document: a factorized prior must name every selected-engine "
				f"leaf; missing: {names}"
			)
		per_leaf: dict[str, list[Tuple[object, Fraction]]] = {}
		for leaf in leaves:
			leaf_entries = raw_per_leaf[leaf]
			path = f"prior per_leaf for {leaf!r}"
			if not isinstance(leaf_entries, list):
				raise TypeError(f"{path}: expected a JSON array of value/weight objects")
			if not leaf_entries:
				raise ValueError(f"{path}: at least one value weight is required")
			pairs: list[Tuple[object, Fraction]] = []
			for index, entry in enumerate(leaf_entries):
				entry_path = f"{path}[{index}]"
				if not isinstance(entry, Mapping):
					raise TypeError(f"{entry_path}: expected a JSON object")
				extra = set(entry) - {"value", "weight"}
				if extra:
					names = ", ".join(repr(name) for name in sorted(extra))
					raise ValueError(f"{entry_path}: unknown field(s): {names}")
				if "value" not in entry:
					raise ValueError(f"{entry_path}: value is required")
				if "weight" not in entry:
					raise ValueError(f"{entry_path}: weight is required")
				converted = _convert_premise_value(
					definitions[leaf], entry["value"], f"{entry_path}.value"
				)
				weight = _exact_nonnegative(entry["weight"], f"{entry_path}.weight", "weight")
				pairs.append((converted, weight))
			per_leaf[leaf] = pairs
		return FactorizedPrior.from_pairs(per_leaf)

	if "per_leaf" in parsed:
		raise ValueError("prior document: a correlated prior takes leaves and rows, not per_leaf")
	prior_leaves = _correlated_leaf_names(parsed, leaves)
	raw_rows = parsed.get("rows")
	if not isinstance(raw_rows, list) or not raw_rows:
		raise ValueError("prior document: rows must be a non-empty JSON array")
	entries: list[Tuple[dict[str, object], Fraction]] = []
	for index, entry in enumerate(raw_rows):
		path = f"prior rows[{index}]"
		if not isinstance(entry, Mapping):
			raise TypeError(f"{path}: expected a JSON object")
		extra = set(entry) - {"assignment", "weight"}
		if extra:
			names = ", ".join(repr(name) for name in sorted(extra))
			raise ValueError(f"{path}: unknown field(s): {names}")
		raw_assignment = entry.get("assignment")
		if not isinstance(raw_assignment, Mapping):
			raise TypeError(f"{path}.assignment: expected a JSON object")
		if set(raw_assignment) != set(prior_leaves):
			raise ValueError(
				f"{path}.assignment: every assignment must name exactly the prior "
				f"leaves {list(prior_leaves)!r}"
			)
		converted_assignment: dict[str, object] = {}
		for leaf in prior_leaves:
			converted_assignment[leaf] = _convert_premise_value(
				definitions[leaf], raw_assignment[leaf], f"{path}.assignment.{leaf}"
			)
		if "weight" not in entry:
			raise ValueError(f"{path}: weight is required")
		weight = _exact_nonnegative(entry["weight"], f"{path}.weight", "weight")
		entries.append((converted_assignment, weight))
	return CorrelatedPrior.from_assignments(entries, prior_leaves)


def build_cost_model(document: object, contract: EngineContract) -> CostModel:
	"""Build the explicit query-cost model described by a cost document.

	A per-leaf model must name exactly the selected engine's contract leaves.
	Costs are finite nonnegative JSON numbers or exact fraction objects; booleans
	and non-finite numbers are rejected.
	"""
	if not isinstance(contract, EngineContract):
		raise TypeError("contract must be an EngineContract")
	parsed = _require_mapping(document, "cost document")
	_reject_unknown_fields(
		parsed,
		("format", "version", "kind", "costs", "note"),
		"cost document",
	)
	_require_format_and_version(parsed, COST_DOCUMENT_FORMAT, "cost document")
	_optional_note(parsed, "cost document")
	kind = parsed.get("kind")
	if not isinstance(kind, str):
		raise TypeError("cost document: kind must be a string")
	if kind == "unit":
		if "costs" in parsed:
			raise ValueError("cost document: a unit cost model takes no costs")
		return UnitCostModel()
	if kind != "per_leaf":
		raise ValueError(f"cost document: unsupported kind {kind!r}; expected 'unit' or 'per_leaf'")
	raw_costs = parsed.get("costs")
	if not isinstance(raw_costs, Mapping) or not raw_costs:
		raise ValueError("cost document: costs must be a non-empty JSON object")
	leaves = _contract_leaves(contract)
	unknown = sorted(set(raw_costs) - set(leaves))
	if unknown:
		names = ", ".join(repr(leaf) for leaf in unknown)
		raise ValueError(
			f"cost document: costs name leaf(s) not bound by the selected engine: {names}"
		)
	missing = [leaf for leaf in leaves if leaf not in raw_costs]
	if missing:
		names = ", ".join(repr(leaf) for leaf in missing)
		raise ValueError(
			f"cost document: a per-leaf cost model must name every selected-engine "
			f"leaf; missing: {names}"
		)
	costs: dict[str, Fraction] = {}
	for leaf in leaves:
		costs[leaf] = _nonnegative_cost(raw_costs[leaf], f"cost for {leaf!r}")
	return PerLeafCostModel(costs)


def parse_budget_overrides(values: Sequence[str]) -> Optional[ResourceBudget]:
	"""Parse repeatable ``NAME=VALUE`` caps, or return ``None`` when none are given.

	The nine pool names are the stable ``BudgetPool`` values. A limit is a
	non-negative decimal integer; duplicate and unknown names are rejected rather
	than silently overwriting or ignoring a cap.
	"""
	if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
		raise TypeError("budget overrides must be a sequence of NAME=VALUE strings")
	if not values:
		return None
	overrides: dict[str, int] = {}
	for entry in values:
		if not isinstance(entry, str):
			raise TypeError("budget overrides must be strings")
		name, separator, raw_value = entry.partition("=")
		name = name.strip()
		raw_value = raw_value.strip()
		if not separator or not name or not raw_value:
			raise ValueError(
				f"budget override {entry!r}: expected NAME=VALUE, for example states=1000"
			)
		field = _BUDGET_FIELDS.get(name)
		if field is None:
			available = ", ".join(_BUDGET_FIELDS)
			raise ValueError(
				f"budget override {entry!r}: unknown pool {name!r}; expected one of: {available}"
			)
		if field in overrides:
			raise ValueError(f"budget override {entry!r}: duplicate pool {name!r}")
		if not _NON_NEGATIVE_INTEGER_PATTERN.fullmatch(raw_value):
			raise ValueError(
				f"budget override {entry!r}: the value must be a non-negative decimal integer"
			)
		overrides[field] = int(raw_value)
	return replace(ResourceBudget(), **overrides)


__all__ = [
	"COST_DOCUMENT_FORMAT",
	"DOMAIN_DOCUMENT_FORMAT",
	"INPUT_DOCUMENT_VERSION",
	"PRIOR_DOCUMENT_FORMAT",
	"build_cost_model",
	"build_explicit_domain_declarations",
	"build_prior",
	"build_research_preset_declarations",
	"parse_budget_overrides",
]
