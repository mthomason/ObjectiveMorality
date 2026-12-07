# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The versioned JSON Schema for a case input, and a small validator.

The schema is generated from the same enums and frozen dataclasses that the
engine uses, so it cannot drift from the Python data model. It is written in
JSON Schema draft-07 using one dialect throughout: ``definitions`` and
``#/definitions/...`` references. It ships as the machine-readable contract an
AI agent can read to build a valid case without knowing Python.

:func:`validate_case` is deliberately independent of the command-line interface.
The CLI and any future MCP server or web page share it. It is stricter than the
Python dataclasses on purpose:

- Unknown object keys are rejected. ``MoralContext.from_dict`` ignores them.
- Every error is reported at once. The dataclasses raise on the first error.

One difference is unavoidable rather than chosen. JSON Schema draft-07 calls an
integral float such as ``4.0`` an integer, but the dataclasses require a real
``int``. :func:`validate_case` runs the dataclass round-trip as a final guard, so
it rejects ``4.0`` even though the raw schema accepts it. This is documented so
callers are not surprised.
"""

from enum import Enum
from functools import lru_cache
from typing import Any, Type

from ..philosophy.premises import (
	AgentType,
	DutyType,
	ImpactSubject,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	Vice,
	Virtue,
)

INPUT_SCHEMA_VERSION = "1"

SCHEMA_ID = "https://om.everydayapps.com/schemas/case-input-v1.json"

# Human-readable descriptions for each enum definition. Keep them plain: they
# are read by students and by agents, not only by programmers.
ENUM_DESCRIPTIONS: dict[str, str] = {
	"agent_type": "What relationship the person acting has to the people affected.",
	"virtue": "A character strength the agent expresses (virtue ethics).",
	"vice": "A character weakness the agent expresses (virtue ethics).",
	"duty_type": "One of W. D. Ross's seven prima facie duties.",
	"relationship_type": "A kind of relationship that an action can affect.",
	"relationship_impact": "How an action changes a relationship.",
	"impact_subject": "A person or group whose welfare the action changes.",
	"time_horizon": "Whether the consequences are felt in the short, medium, or long term.",
}

ENUM_TYPES: tuple[tuple[str, Type[Enum]], ...] = (
	("agent_type", AgentType),
	("virtue", Virtue),
	("vice", Vice),
	("duty_type", DutyType),
	("relationship_type", RelationshipType),
	("relationship_impact", RelationshipImpact),
	("impact_subject", ImpactSubject),
	("time_horizon", TimeHorizon),
)


def _enum_schema(definition_name: str, enum_type: Type[Enum]) -> dict[str, Any]:
	"""Build a draft-07 string enum from a JSON-facing enum class."""
	return {
		"type": "string",
		"enum": [member.name for member in enum_type],
		"description": ENUM_DESCRIPTIONS[definition_name],
	}


def _enum_ref(definition_name: str) -> dict[str, str]:
	return {"$ref": f"#/definitions/{definition_name}"}


def _array_of(definition_name: str) -> dict[str, Any]:
	return {"type": "array", "items": _enum_ref(definition_name)}


def build_case_template() -> dict[str, Any]:
	"""Return a complete, valid, editable case template as a JSON-ready dict.

	The template is built from the :class:`MoralContext` defaults, so it cannot
	drift from the data model and it passes :func:`validate_case` as written. It
	is a starting point for editing, not an evaluation of a real action: the
	defaults do not promise morally neutral verdicts.
	"""
	return MoralContext(action_description="Describe the action being evaluated.").to_dict()


def build_case_schema() -> dict[str, Any]:
	"""Return the JSON Schema (draft-07) describing one case input.

	The result is freshly built on each call and is safe for the caller to mutate.
	"""
	definitions: dict[str, Any] = {}
	for definition_name, enum_type in ENUM_TYPES:
		definitions[definition_name] = _enum_schema(definition_name, enum_type)

	definitions["universalized_result"] = {
		"type": "object",
		"description": "What happens if everyone acted this way (Kant).",
		"additionalProperties": False,
		"required": ["self_collapse", "contradiction_in_will"],
		"properties": {
			"self_collapse": {"type": "boolean"},
			"contradiction_in_will": {"type": "boolean"},
		},
	}
	definitions["consequences"] = {
		"type": "object",
		"description": "The measurable effects of the action.",
		"additionalProperties": False,
		"required": ["net_flourishing", "net_utility", "power_expression", "time_horizon"],
		"properties": {
			"net_flourishing": {"type": "integer"},
			"net_utility": {"type": "integer"},
			"power_expression": {"type": "integer"},
			"time_horizon": _enum_ref("time_horizon"),
			"individual_impact": {
				"type": "object",
				"description": "How much each person or group is helped or harmed.",
				"propertyNames": {"enum": [member.name for member in ImpactSubject]},
				"additionalProperties": {"type": "integer"},
			},
		},
	}
	definitions["cooperative_outcome"] = {
		"type": "object",
		"description": "Whether cooperation was stable (game theory).",
		"additionalProperties": False,
		"required": ["stable", "societal_trust_change"],
		"properties": {
			"stable": {"type": "boolean"},
			"societal_trust_change": {"type": "integer"},
		},
	}
	definitions["trust_impact"] = {
		"type": "object",
		"description": "Whether trust was breached and which relationships changed.",
		"additionalProperties": False,
		"required": ["breach", "relationships_affected", "impact_type"],
		"properties": {
			"breach": {"type": "boolean"},
			"relationships_affected": _array_of("relationship_type"),
			"impact_type": _array_of("relationship_impact"),
		},
	}
	definitions["agent"] = {
		"type": "object",
		"description": "The person performing the action.",
		"additionalProperties": False,
		"required": ["agent_type", "virtues", "vices"],
		"properties": {
			"agent_type": _enum_ref("agent_type"),
			"virtues": _array_of("virtue"),
			"vices": _array_of("vice"),
		},
	}
	definitions["duty_assessment"] = {
		"type": "object",
		"description": "Which duties the action upholds and violates (Ross).",
		"additionalProperties": False,
		"required": ["duties_upheld", "duties_violated"],
		"properties": {
			"duties_upheld": _array_of("duty_type"),
			"duties_violated": _array_of("duty_type"),
		},
	}

	return {
		"$schema": "https://json-schema.org/draft-07/schema#",
		"$id": SCHEMA_ID,
		"title": "Objective Morality case input",
		"description": (
			"The structured premises for one moral case. Evaluate it with `morals run`."
		),
		"type": "object",
		"additionalProperties": False,
		"required": [
			"action_description",
			"universalized_result",
			"consequences",
			"cooperative_outcome",
			"trust_impact",
			"agent",
			"duty_assessment",
		],
		"properties": {
			"action_description": {
				"type": "string",
				"description": "What the person did, in one or two plain sentences.",
			},
			"universalized_result": _enum_ref("universalized_result"),
			"consequences": _enum_ref("consequences"),
			"cooperative_outcome": _enum_ref("cooperative_outcome"),
			"trust_impact": _enum_ref("trust_impact"),
			"agent": _enum_ref("agent"),
			"duty_assessment": _enum_ref("duty_assessment"),
		},
		"definitions": definitions,
	}


def _resolve_ref(root: dict[str, Any], reference: str) -> dict[str, Any]:
	"""Resolve a local ``#/definitions/...`` reference inside the root schema."""
	if not reference.startswith("#/definitions/"):
		raise ValueError(f"Unsupported schema reference: {reference}")
	definition_name = reference[len("#/definitions/") :]
	return root["definitions"][definition_name]  # type: ignore[no-any-return]


def _matches_type(type_name: str, instance: Any) -> bool:
	"""Return whether an instance matches a draft-07 type name we emit."""
	if type_name == "object":
		return isinstance(instance, dict)
	if type_name == "array":
		return isinstance(instance, list)
	if type_name == "string":
		return isinstance(instance, str)
	if type_name == "boolean":
		return isinstance(instance, bool)
	if type_name == "integer":
		# Draft-07 counts an integral float (4.0) as an integer. A bool is not.
		if isinstance(instance, bool):
			return False
		if isinstance(instance, int):
			return True
		return isinstance(instance, float) and instance.is_integer()
	raise ValueError(f"Unsupported schema type: {type_name}")


def _type_description(schema: dict[str, Any]) -> str:
	type_name: str = schema.get("type", "value")
	if type_name == "integer":
		return "an integer"
	if type_name == "boolean":
		return "a boolean"
	if type_name == "string":
		return "a string"
	if type_name == "array":
		return "an array"
	if type_name == "object":
		return "an object"
	return type_name


def _validate_against(
	root: dict[str, Any], schema: dict[str, Any], instance: Any, path: str
) -> list[str]:
	"""Validate one value against a schema node, collecting every error."""
	if "$ref" in schema:
		return _validate_against(root, _resolve_ref(root, schema["$ref"]), instance, path)

	errors: list[str] = []

	type_name = schema.get("type")
	if type_name is not None and not _matches_type(type_name, instance):
		return [f"{path}: expected {_type_description(schema)}"]

	if "enum" in schema and instance not in schema["enum"]:
		allowed = ", ".join(str(value) for value in schema["enum"])
		errors.append(f"{path}: expected one of: {allowed}; got {instance!r}")

	if "const" in schema and instance != schema["const"]:
		errors.append(f"{path}: expected {schema['const']!r}; got {instance!r}")

	if "minLength" in schema and isinstance(instance, str):
		if len(instance) < schema["minLength"]:
			errors.append(f"{path}: must be at least {schema['minLength']} character(s)")

	if "oneOf" in schema:
		form_errors: list[list[str]] = [
			_validate_against(root, subschema, instance, path) for subschema in schema["oneOf"]
		]
		matched = sum(1 for form_error in form_errors if not form_error)
		if matched == 0:
			# Report the closest form's errors so a wrong value type or a
			# missing required key is specific rather than a generic oneOf
			# failure.
			best_form = form_errors[0]
			for candidate in form_errors[1:]:
				if len(candidate) < len(best_form):
					best_form = candidate
			errors.extend(best_form)
		elif matched > 1:
			errors.append(f"{path}: matched {matched} allowed forms; exactly one is required")

	if type_name == "object" and isinstance(instance, dict):
		properties: dict[str, Any] = schema.get("properties", {})
		for required_key in schema.get("required", []):
			if required_key not in instance:
				errors.append(f"{path}.{required_key}: required field is missing")
		additional = schema.get("additionalProperties", True)
		for key, value in instance.items():
			if key in properties:
				errors.extend(_validate_against(root, properties[key], value, f"{path}.{key}"))
			elif additional is False:
				errors.append(f"{path}.{key}: unexpected field")
			elif isinstance(additional, dict):
				errors.extend(_validate_against(root, additional, value, f"{path}.{key}"))
			if "propertyNames" in schema:
				errors.extend(
					_validate_against(root, schema["propertyNames"], key, f"{path}.{key}")
				)

	if type_name == "array" and isinstance(instance, list):
		if "minItems" in schema and len(instance) < schema["minItems"]:
			errors.append(f"{path}: must contain at least {schema['minItems']} item(s)")
		items = schema.get("items")
		if isinstance(items, dict):
			for index, value in enumerate(instance):
				errors.extend(_validate_against(root, items, value, f"{path}[{index}]"))

	return errors


@lru_cache(maxsize=1)
def _validation_schema() -> dict[str, Any]:
	"""Return the read-only schema used by the validator.

	``build_case_schema`` still returns a fresh mutable document for callers.
	The validator never mutates this copy, so building it once removes repeated
	schema construction from sweeps, batches, and validation commands.
	"""
	return build_case_schema()


def validate_case(data: Any) -> list[str]:
	"""Return every validation error for a parsed case, or an empty list.

	The check runs the JSON Schema rules first, then round-trips through
	``MoralContext.from_dict`` so that anything the dataclasses reject (for
	example an integral float where an ``int`` is required) is also reported.
	"""
	schema = _validation_schema()
	errors = _validate_against(schema, schema, data, "$")
	if not errors:
		try:
			MoralContext.from_dict(data)
		except (KeyError, TypeError, ValueError) as error:
			errors.append(f"$: {error}")
	return errors


__all__ = [
	"INPUT_SCHEMA_VERSION",
	"SCHEMA_ID",
	"build_case_schema",
	"build_case_template",
	"validate_case",
]
