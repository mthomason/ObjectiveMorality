# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The input schema and ``validate_case`` agree with an independent validator.

``jsonschema`` is a development-only dependency. It is used here to check that the
schema we generate is a valid draft-07 document and that our dependency-free
validator accepts and rejects the same inputs, with one documented exception:
draft-07 treats an integral float such as ``4.0`` as an integer, while the
dataclasses require a real ``int``.
"""

import copy
from typing import Any

import jsonschema
from legacy_cases import legacy_case_names, load_legacy_case

from morals import (
	INPUT_SCHEMA_VERSION,
	build_case_schema,
	validate_case,
)


def _accepts(schema: dict[str, Any], data: Any) -> bool:
	try:
		jsonschema.Draft7Validator(schema).validate(data)
	except jsonschema.ValidationError:
		return False
	return True


def test_schema_is_valid_draft7_and_versioned() -> None:
	schema = build_case_schema()
	jsonschema.Draft7Validator.check_schema(schema)
	assert schema["$schema"] == "https://json-schema.org/draft-07/schema#"
	assert schema["$id"].endswith(f"case-input-v{INPUT_SCHEMA_VERSION}.json")
	assert "definitions" in schema
	assert "$defs" not in schema


def test_every_bundled_case_passes_both_validators() -> None:
	schema = build_case_schema()
	for name in legacy_case_names():
		data = load_legacy_case(name).to_dict()
		assert validate_case(data) == [], name
		assert _accepts(schema, data), name


def _base_case() -> dict[str, Any]:
	return copy.deepcopy(load_legacy_case("trolley_switch").to_dict())


def test_agreement_on_invalid_inputs() -> None:
	schema = build_case_schema()

	def boolean_for_integer(data: dict[str, Any]) -> None:
		data["consequences"]["net_utility"] = True

	def non_integral_float(data: dict[str, Any]) -> None:
		data["consequences"]["net_flourishing"] = 4.5

	def not_a_number(data: dict[str, Any]) -> None:
		data["consequences"]["net_flourishing"] = float("nan")

	def infinite(data: dict[str, Any]) -> None:
		data["consequences"]["net_flourishing"] = float("inf")

	def missing_field(data: dict[str, Any]) -> None:
		del data["consequences"]["time_horizon"]

	def unexpected_field(data: dict[str, Any]) -> None:
		data["consequences"]["not_a_field"] = 1

	def bad_enum(data: dict[str, Any]) -> None:
		data["consequences"]["time_horizon"] = "FOREVER"

	def unknown_impact_key(data: dict[str, Any]) -> None:
		data["consequences"]["individual_impact"]["NOBODY"] = 1

	mutations = (
		boolean_for_integer,
		non_integral_float,
		not_a_number,
		infinite,
		missing_field,
		unexpected_field,
		bad_enum,
		unknown_impact_key,
	)
	for mutate in mutations:
		data = _base_case()
		mutate(data)
		assert validate_case(data), mutate.__name__
		assert not _accepts(schema, data), mutate.__name__


def test_integral_float_is_the_documented_difference() -> None:
	"""Draft-07 accepts ``4.0`` as an integer; the dataclasses do not."""
	schema = build_case_schema()
	data = _base_case()
	data["consequences"]["net_utility"] = 4.0
	assert _accepts(schema, data)
	assert validate_case(data)
	assert any("must be an integer" in error for error in validate_case(data))


def test_unexpected_top_level_field_is_rejected() -> None:
	schema = build_case_schema()
	data = _base_case()
	data["extra"] = True
	assert validate_case(data)
	assert not _accepts(schema, data)
