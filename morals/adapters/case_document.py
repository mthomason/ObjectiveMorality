#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Load a keyed-premise case document into an assessed case.

The 0.8 case document carries only what the caller assessed: an exact value,
a constraint, or an inapplicable reason. A key that is absent is unknown; the
loader never substitutes a default. Definitions come from the selected
profile. An embedded definition is not accepted, because a case must not
silently replace the meaning of a premise another engine relies on.
"""

import json
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping, Optional, Sequence

from ..philosophy.assessment import AssessedCase, Assessment
from ..philosophy.contracts import (
	IntegerRange,
	PremiseConstraint,
	PremiseDefinition,
	ProfileContract,
	ValueSet,
)

CASE_DOCUMENT_FORMAT = "objective-morality-case"
CASE_DOCUMENT_VERSION = "1"

_TOP_LEVEL_KEYS = frozenset(
	{"format", "version", "label", "action", "premises", "profile", "citations"}
)
_ENTRY_KEYS = frozenset({"value", "constraint", "inapplicable"})


class CaseDocumentError(ValueError):
	"""A case document is malformed or names a premise the profile lacks."""


@dataclass(frozen=True)
class LoadedCase:
	"""A validated case document, ready for the runner.

	The action is kept separate from the case label, as the 0.6 design
	recommended. Citations map premise keys to source identifiers; they are
	recorded metadata and do not affect evaluation.
	"""

	action: str
	case: AssessedCase
	profile: Optional[str] = None
	citations: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

	def __post_init__(self) -> None:
		if not isinstance(self.action, str) or not self.action.strip():
			raise TypeError("action must be a non-empty string")
		if not isinstance(self.case, AssessedCase):
			raise TypeError("case must be an AssessedCase")
		if self.profile is not None and (
			not isinstance(self.profile, str) or not self.profile.strip()
		):
			raise TypeError("profile must be a non-empty string or None")
		if not isinstance(self.citations, Mapping):
			raise TypeError("citations must be a mapping")
		frozen: dict[str, tuple[str, ...]] = {}
		for key, values in self.citations.items():
			if not isinstance(key, str) or not key:
				raise TypeError("citation keys must be non-empty strings")
			if not isinstance(values, (list, tuple)) or not all(
				isinstance(value, str) and value for value in values
			):
				raise TypeError(f"citations for {key!r} must be a sequence of source IDs")
			frozen[key] = tuple(values)
		object.__setattr__(self, "citations", MappingProxyType(frozen))


def _definition_map(
	definitions: Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition] | ProfileContract,
) -> dict[str, PremiseDefinition]:
	"""Return premise definitions keyed by premise key."""
	if isinstance(definitions, ProfileContract):
		return {premise.definition.key: premise.definition for premise in definitions.premises}
	if isinstance(definitions, Mapping):
		result: dict[str, PremiseDefinition] = {}
		for key, definition in definitions.items():
			if not isinstance(key, str) or not isinstance(definition, PremiseDefinition):
				raise TypeError("definitions must map premise keys to PremiseDefinition values")
			result[key] = definition
		return result
	result = {}
	for definition in definitions:
		if not isinstance(definition, PremiseDefinition):
			raise TypeError("definitions must contain PremiseDefinition values")
		if definition.key in result:
			raise ValueError(f"Duplicate premise definition {definition.key!r}")
		result[definition.key] = definition
	return result


def parse_premise_constraint(
	key: str,
	raw: Any,
	definition: PremiseDefinition,
) -> PremiseConstraint:
	"""Parse one integer-range or value-set constraint document.

	The accepted forms are the ones the keyed case document carries:
	``{"kind": "integer_range", "minimum": ..., "maximum": ...}`` and
	``{"kind": "value_set", "values": [...]}``. The value-set members are
	converted with ``definition.value_type.from_json_value`` so a caller can
	apply the same typed constraint the case loader would accept.
	"""
	if not isinstance(raw, Mapping):
		raise CaseDocumentError(f"{key}: constraint must be an object")
	kind = raw.get("kind")
	if kind == "integer_range":
		extra = set(raw) - {"kind", "minimum", "maximum"}
		if extra:
			raise CaseDocumentError(f"{key}: unknown integer_range fields {sorted(extra)}")
		try:
			return IntegerRange(raw.get("minimum"), raw.get("maximum"))
		except (TypeError, ValueError) as error:
			raise CaseDocumentError(f"{key}: {error}") from None
	if kind == "value_set":
		extra = set(raw) - {"kind", "values"}
		if extra:
			raise CaseDocumentError(f"{key}: unknown value_set fields {sorted(extra)}")
		values = raw.get("values")
		if not isinstance(values, list) or not values:
			raise CaseDocumentError(f"{key}: value_set needs a non-empty values array")
		try:
			converted = tuple(definition.value_type.from_json_value(value) for value in values)
		except (TypeError, ValueError) as error:
			raise CaseDocumentError(f"{key}: {error}") from None
		try:
			return ValueSet(converted)
		except (TypeError, ValueError) as error:
			raise CaseDocumentError(f"{key}: {error}") from None
	raise CaseDocumentError(
		f"{key}: constraint kind must be 'integer_range' or 'value_set'; got {kind!r}"
	)


def _parse_entry(key: str, raw: Any, definition: PremiseDefinition) -> Assessment:
	"""Parse one exact, constrained, or inapplicable entry."""
	if not isinstance(raw, Mapping):
		raise CaseDocumentError(f"{key}: entry must be an object")
	unknown = set(raw) - _ENTRY_KEYS
	if unknown:
		raise CaseDocumentError(f"{key}: unknown entry fields {sorted(unknown)}")
	present = [name for name in _ENTRY_KEYS if name in raw]
	if len(present) != 1:
		raise CaseDocumentError(
			f"{key}: entry must contain exactly one of value, constraint, or inapplicable"
		)
	name = present[0]
	if name == "value":
		try:
			converted = definition.value_type.from_json_value(raw["value"])
		except (TypeError, ValueError) as error:
			raise CaseDocumentError(f"{key}: {error}") from None
		return Assessment.exact(converted)
	if name == "constraint":
		return Assessment.constrained(parse_premise_constraint(key, raw["constraint"], definition))
	reason = raw["inapplicable"]
	if not isinstance(reason, str) or not reason.strip():
		raise CaseDocumentError(f"{key}: inapplicable needs a non-empty reason")
	return Assessment.inapplicable(reason)


def parse_case_document(
	document: Mapping[str, Any],
	definitions: Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition] | ProfileContract,
) -> LoadedCase:
	"""Validate one case document against the supplied definitions."""
	if not isinstance(document, Mapping):
		raise TypeError("document must be a mapping")
	unknown = set(document) - _TOP_LEVEL_KEYS
	if unknown:
		raise CaseDocumentError(f"Unknown top-level fields {sorted(unknown)}")
	if document.get("format") != CASE_DOCUMENT_FORMAT:
		raise CaseDocumentError(f"format must be {CASE_DOCUMENT_FORMAT!r}")
	if document.get("version") != CASE_DOCUMENT_VERSION:
		raise CaseDocumentError(f"version must be {CASE_DOCUMENT_VERSION!r}")
	label = document.get("label")
	action = document.get("action")
	if not isinstance(label, str) or not label.strip():
		raise CaseDocumentError("label must be a non-empty string")
	if not isinstance(action, str) or not action.strip():
		raise CaseDocumentError("action must be a non-empty string")
	raw_premises = document.get("premises")
	if not isinstance(raw_premises, Mapping):
		raise CaseDocumentError("premises must be an object")
	definition_map = _definition_map(definitions)
	entries: dict[str, Assessment] = {}
	used_definitions: dict[str, PremiseDefinition] = {}
	for key, raw in raw_premises.items():
		if not isinstance(key, str) or not key:
			raise CaseDocumentError("premise keys must be non-empty strings")
		definition = definition_map.get(key)
		if definition is None:
			raise CaseDocumentError(
				f"Premise {key!r} is not declared by the selected profile; "
				"the case cannot supply an undeclared definition"
			)
		entries[key] = _parse_entry(key, raw, definition)
		used_definitions[key] = definition
	profile = document.get("profile")
	if profile is not None and (not isinstance(profile, str) or not profile.strip()):
		raise CaseDocumentError("profile must be a non-empty string or omitted")
	raw_citations = document.get("citations", {})
	if not isinstance(raw_citations, Mapping):
		raise CaseDocumentError("citations must be an object")
	citations: dict[str, tuple[str, ...]] = {}
	for key, values in raw_citations.items():
		if key not in entries:
			raise CaseDocumentError(f"Citation for {key!r} has no assessed premise")
		if not isinstance(values, (list, tuple)):
			raise CaseDocumentError(f"citations for {key!r} must be an array")
		citations[key] = tuple(values)
	try:
		case = AssessedCase.from_entries(label, entries, used_definitions)
	except (TypeError, ValueError) as error:
		raise CaseDocumentError(str(error)) from None
	return LoadedCase(action=action, case=case, profile=profile, citations=citations)


def load_case_document(
	filepath: str,
	definitions: Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition] | ProfileContract,
) -> LoadedCase:
	"""Read a JSON case document and validate it against the definitions."""
	with open(filepath, encoding="utf-8") as file:
		try:
			document = json.load(file)
		except json.JSONDecodeError as error:
			raise CaseDocumentError(f"{filepath}: invalid JSON: {error}") from None
	return parse_case_document(document, definitions)


def definitions_from_profile(profile: ProfileContract) -> dict[str, PremiseDefinition]:
	"""Return the profile's premise definitions keyed by premise key."""
	if not isinstance(profile, ProfileContract):
		raise TypeError("profile must be a ProfileContract")
	return {premise.definition.key: premise.definition for premise in profile.premises}


def _entry_schema(definition: PremiseDefinition) -> dict[str, Any]:
	"""Return the JSON Schema for one exact, constrained, or inapplicable entry."""
	value_schema = definition.value_type.to_json_schema()
	constraint_schema = {
		"oneOf": [
			{
				"type": "object",
				"required": ["kind"],
				"properties": {
					"kind": {"const": "integer_range"},
					"minimum": {"type": "integer"},
					"maximum": {"type": "integer"},
				},
				"additionalProperties": False,
			},
			{
				"type": "object",
				"required": ["kind", "values"],
				"properties": {
					"kind": {"const": "value_set"},
					"values": {"type": "array", "minItems": 1},
				},
				"additionalProperties": False,
			},
		]
	}
	return {
		"oneOf": [
			{
				"type": "object",
				"required": ["value"],
				"properties": {"value": value_schema},
				"additionalProperties": False,
			},
			{
				"type": "object",
				"required": ["constraint"],
				"properties": {"constraint": constraint_schema},
				"additionalProperties": False,
			},
			{
				"type": "object",
				"required": ["inapplicable"],
				"properties": {"inapplicable": {"type": "string", "minLength": 1}},
				"additionalProperties": False,
			},
		]
	}


def build_case_document_schema(profile: ProfileContract) -> dict[str, Any]:
	"""Return the draft-07 schema for a keyed case document under one profile."""
	if not isinstance(profile, ProfileContract):
		raise TypeError("profile must be a ProfileContract")
	premise_properties = {
		premise.definition.key: _entry_schema(premise.definition) for premise in profile.premises
	}
	return {
		"$schema": "http://json-schema.org/draft-07/schema#",
		"$id": "https://om.everydayapps.com/schema/case-document-v1.json",
		"title": "Objective Morality case document",
		"description": (
			"A keyed-premise case. Absent premises are unknown; exact values, constraints, "
			"and inapplicable entries are the only supplied assessments."
		),
		"type": "object",
		"required": ["format", "version", "label", "action", "premises"],
		"properties": {
			"format": {"const": CASE_DOCUMENT_FORMAT},
			"version": {"const": CASE_DOCUMENT_VERSION},
			"label": {"type": "string", "minLength": 1},
			"action": {"type": "string", "minLength": 1},
			"profile": {"type": "string", "minLength": 1},
			"premises": {
				"type": "object",
				"properties": premise_properties,
				"additionalProperties": False,
			},
			"citations": {
				"type": "object",
				"additionalProperties": {
					"type": "array",
					"items": {"type": "string", "minLength": 1},
				},
			},
		},
		"additionalProperties": False,
	}


def build_case_document_template() -> dict[str, Any]:
	"""Return a blank keyed case document; no premise value is fabricated."""
	return {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": "case_label",
		"action": "Describe the action being evaluated.",
		"premises": {},
	}


__all__ = [
	"CASE_DOCUMENT_FORMAT",
	"CASE_DOCUMENT_VERSION",
	"CaseDocumentError",
	"LoadedCase",
	"build_case_document_schema",
	"build_case_document_template",
	"definitions_from_profile",
	"load_case_document",
	"parse_case_document",
	"parse_premise_constraint",
]
