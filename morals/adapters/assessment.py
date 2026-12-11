# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The versioned assessment document: schema, validation, and JSON I/O.

The schema is generated from the authoritative premise definitions in
:mod:`morals.philosophy.contracts`. There is no second hand-maintained premise
model here. A restricted definition domain is projected into the exact-value
and value-set schema nodes.

The dependency-free validator is deliberately stricter than JSON Schema
draft-07 in a few places. Draft-07 counts an integral float such as ``4.0`` as
an integer, while the Python value types require a real ``int``; the final
``AssessedCase`` round-trip rejects the float. It also checks constraint/domain
intersections and construction invariants that the schema dialect cannot
express. This is documented so callers are not surprised.
"""

from functools import lru_cache
from typing import Any, Mapping, Optional, Sequence

from ..philosophy.assessment import (
	ASSESSMENT_FORMAT,
	ASSESSMENT_SCHEMA_VERSION,
	AssessedCase,
	Assessment,
	AssessmentSource,
	Readiness,
	_trusted_exact,
)
from ..philosophy.contracts import (
	PREMISE_DEFINITIONS,
	BooleanType,
	EngineContract,
	EnumType,
	IntegerRange,
	IntegerType,
	PremiseConstraint,
	PremiseContractConflict,
	PremiseDefinition,
	ProfileContract,
	TextType,
	ValueSet,
	builtin_engine_contracts,
	compose_engine_contracts,
	definition_mapping,
)
from ..philosophy.registry import EngineSelectionError, resolve_contract_selection
from .schema import _validate_against

ASSESSMENT_SCHEMA_ID = (
	f"https://om.everydayapps.com/schemas/assessment-v{ASSESSMENT_SCHEMA_VERSION}.json"
)

SourceList = ("supplied", "converted")

DefinitionSource = Optional[
	Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition] | ProfileContract
]


def _profile_definitions(profile: ProfileContract) -> Mapping[str, PremiseDefinition]:
	"""Merge a profile's definitions with the built-ins under one policy.

	A profile definition may share a key with a built-in only when the two
	are compatible. An incompatible redefinition is rejected here, just as it
	is rejected when selected engines disagree.
	"""
	merged: dict[str, PremiseDefinition] = dict(PREMISE_DEFINITIONS)
	for premise in profile.premises:
		key = premise.definition.key
		existing = merged.get(key)
		if existing is not None and not existing.is_compatible_with(premise.definition):
			raise PremiseContractConflict(
				key,
				premise.required_by,
				existing.compatibility_differences(premise.definition),
			)
		merged[key] = premise.definition
	return definition_mapping(merged)


def _definitions_from(source: DefinitionSource) -> Mapping[str, PremiseDefinition]:
	"""Resolve a definition sequence, mapping, or selected profile.

	With no source, use every built-in canonical definition rather than only the
	legacy version-1 set. An assessment document is not scoped to one selected
	engine: a caller may ask about one engine while the document still carries
	other canonical premises.
	"""
	if source is None:
		# The default accepts both the canonical definitions and the legacy
		# version-1 definitions, so a historical assessment document still loads.
		by_key: dict[str, PremiseDefinition] = dict(PREMISE_DEFINITIONS)
		for contract in builtin_engine_contracts():
			for binding in contract.bindings:
				by_key.setdefault(binding.definition.key, binding.definition)
		return definition_mapping(tuple(by_key.values()))
	if isinstance(source, ProfileContract):
		return _profile_definitions(source)
	return definition_mapping(source)


def _value_schema(definition: PremiseDefinition) -> dict[str, Any]:
	"""Return the value schema with a restricted definition domain applied."""
	schema = dict(definition.value_type.to_json_schema())
	constraint = definition.domain_constraint
	if constraint is None:
		return schema
	if isinstance(constraint, IntegerRange):
		if constraint.minimum is not None:
			schema["minimum"] = constraint.minimum
		if constraint.maximum is not None:
			schema["maximum"] = constraint.maximum
	elif isinstance(constraint, ValueSet):
		schema["enum"] = [definition.value_type.to_json_value(value) for value in constraint.values]
	return schema


def _exact_entry_schema(definition: PremiseDefinition) -> dict[str, Any]:
	return {
		"type": "object",
		"additionalProperties": False,
		"required": ["value"],
		"properties": {
			"value": _value_schema(definition),
			"source": {"type": "string", "enum": list(SourceList)},
		},
	}


def _integer_range_schema() -> dict[str, Any]:
	return {
		"type": "object",
		"additionalProperties": False,
		"required": ["kind"],
		"properties": {
			"kind": {"const": "integer_range"},
			"minimum": {"type": "integer"},
			"maximum": {"type": "integer"},
		},
	}


def _value_set_schema(definition: PremiseDefinition) -> dict[str, Any]:
	return {
		"type": "object",
		"additionalProperties": False,
		"required": ["kind", "values"],
		"properties": {
			"kind": {"const": "value_set"},
			"values": {
				"type": "array",
				"minItems": 1,
				"items": _value_schema(definition),
			},
		},
	}


def _constraint_schema(definition: PremiseDefinition) -> Optional[dict[str, Any]]:
	value_type = definition.value_type
	forms: list[dict[str, Any]] = []
	if isinstance(value_type, IntegerType):
		forms.append(_integer_range_schema())
		forms.append(_value_set_schema(definition))
	elif isinstance(value_type, (BooleanType, TextType, EnumType)):
		forms.append(_value_set_schema(definition))
	if not forms:
		return None
	return {"oneOf": forms}


def _constrained_entry_schema(definition: PremiseDefinition) -> Optional[dict[str, Any]]:
	constraint_schema = _constraint_schema(definition)
	if constraint_schema is None:
		return None
	return {
		"type": "object",
		"additionalProperties": False,
		"required": ["constraint"],
		"properties": {
			"constraint": constraint_schema,
			"source": {"type": "string", "enum": list(SourceList)},
		},
	}


def _inapplicable_entry_schema() -> dict[str, Any]:
	return {
		"type": "object",
		"additionalProperties": False,
		"required": ["inapplicable"],
		"properties": {
			"inapplicable": {"type": "string", "minLength": 1},
			"source": {"type": "string", "enum": list(SourceList)},
		},
	}


def _entry_schema(definition: PremiseDefinition) -> dict[str, Any]:
	forms: list[dict[str, Any]] = [
		_exact_entry_schema(definition),
		_inapplicable_entry_schema(),
	]
	constrained = _constrained_entry_schema(definition)
	if constrained is not None:
		forms.insert(1, constrained)
	return {
		"title": definition.title,
		"description": definition.description,
		"oneOf": forms,
	}


def _build_assessment_schema(
	definitions: tuple[PremiseDefinition, ...],
) -> dict[str, Any]:
	"""Build a fresh schema for a definition sequence."""
	premises_schema = {
		"type": "object",
		"additionalProperties": False,
		"properties": {definition.key: _entry_schema(definition) for definition in definitions},
	}
	return {
		"$schema": "https://json-schema.org/draft-07/schema#",
		"$id": ASSESSMENT_SCHEMA_ID,
		"title": "Objective Morality assessment",
		"description": (
			"A partial premise assessment. Absence means unknown. Each supplied "
			"premise is exact, constrained, or inapplicable."
		),
		"type": "object",
		"additionalProperties": False,
		"required": ["format", "version", "premises"],
		"properties": {
			"format": {"const": ASSESSMENT_FORMAT},
			"version": {"const": ASSESSMENT_SCHEMA_VERSION},
			"label": {"type": "string"},
			"premises": premises_schema,
		},
	}


@lru_cache(maxsize=32)
def _cached_assessment_schema(
	definitions: tuple[PremiseDefinition, ...],
) -> dict[str, Any]:
	"""Build and cache the schema for an immutable definition sequence."""
	return _build_assessment_schema(definitions)


def _schema_for_definitions(
	definitions: Mapping[str, PremiseDefinition],
) -> dict[str, Any]:
	"""Return the cached internal schema (do not mutate)."""
	return _cached_assessment_schema(tuple(definitions.values()))


def build_assessment_schema(
	definitions: DefinitionSource = None,
) -> dict[str, Any]:
	"""Return the draft-07 JSON Schema for an assessment document.

	The schema is generated from the definitions passed in, or from the
	built-in definitions when none are supplied. The returned document is
	fresh and safe to mutate. A custom definition set does not mutate the
	built-in collection.
	"""
	definition_map = _definitions_from(definitions)
	return _build_assessment_schema(tuple(definition_map.values()))


def _constraint_from_document(
	definition: PremiseDefinition, document: Mapping[str, Any]
) -> PremiseConstraint:
	if not isinstance(document, Mapping):
		raise TypeError("constraint must be a mapping")
	kind = document.get("kind")
	if kind == "integer_range":
		return IntegerRange(document.get("minimum"), document.get("maximum"))
	if kind == "value_set":
		values = document.get("values")
		if not isinstance(values, list):
			raise ValueError("value_set.values must be an array")
		return ValueSet(tuple(definition.value_type.from_json_value(value) for value in values))
	raise ValueError(f"Unknown constraint kind {kind!r}")


def _load_unchecked(
	data: Any,
	definition_map: Mapping[str, PremiseDefinition],
) -> AssessedCase:
	"""Parse and construct a case; no schema validation is performed."""
	if not isinstance(data, Mapping):
		raise TypeError("assessment document must be a mapping")
	premises = data.get("premises")
	if not isinstance(premises, Mapping):
		raise ValueError("assessment document premises must be a mapping")
	label = data.get("label", "")
	if not isinstance(label, str):
		raise TypeError("assessment document label must be a string")

	entries: dict[str, Assessment] = {}
	for key, entry in premises.items():
		if not isinstance(key, str) or key not in definition_map:
			raise ValueError(f"Unknown premise key {key!r}")
		definition = definition_map[key]
		if not isinstance(entry, Mapping):
			raise TypeError(f"Assessment entry for {key!r} must be a mapping")
		forms = [name for name in ("value", "constraint", "inapplicable") if name in entry]
		if len(forms) != 1:
			raise ValueError(
				f"Assessment entry for {key!r} must have exactly one of "
				"value, constraint, or inapplicable"
			)
		form = forms[0]
		if form == "value":
			path = f"$.premises.{key}.value"
			try:
				source = AssessmentSource(entry.get("source", "supplied"))
				value = definition.value_type.from_json_value(entry["value"])
				errors = definition.validate_value(value, path)
				if errors:
					raise ValueError("; ".join(errors))
				frozen = definition.value_type.freeze(value)
				entries[key] = _trusted_exact(frozen, source)
			except (TypeError, ValueError) as error:
				message = str(error)
				if message.startswith(path):
					raise ValueError(message) from error
				raise ValueError(f"{path}: {message}") from error
		elif form == "constraint":
			path = f"$.premises.{key}.constraint"
			try:
				source = AssessmentSource(entry.get("source", "supplied"))
				constraint = _constraint_from_document(definition, entry["constraint"])
				errors = definition.validate_constraint(constraint, path)
				if errors:
					raise ValueError("; ".join(errors))
				entries[key] = Assessment.constrained(constraint, source=source)
			except (TypeError, ValueError) as error:
				message = str(error)
				if message.startswith(path):
					raise ValueError(message) from error
				raise ValueError(f"{path}: {message}") from error
		else:
			reason = entry["inapplicable"]
			if not isinstance(reason, str):
				raise TypeError(f"inapplicable reason for {key!r} must be a string")
			path = f"$.premises.{key}.inapplicable"
			try:
				source = AssessmentSource(entry.get("source", "supplied"))
				entries[key] = Assessment.inapplicable(reason, source=source)
			except (TypeError, ValueError) as error:
				message = str(error)
				if message.startswith(path):
					raise ValueError(message) from error
				raise ValueError(f"{path}: {message}") from error
	return AssessedCase._from_validated(label, entries, definition_map)


def _schema_error_path(message: str) -> str:
	"""Return the instance path at the start of one schema error message."""
	path, separator, _detail = message.partition(": ")
	return path if separator else message


def _path_is_within(candidate: str, container: str) -> bool:
	"""Return whether one schema error path is at or below another path."""
	if candidate == container:
		return True
	return candidate.startswith(container + ".") or candidate.startswith(container + "[")


def _constraint_error_message(path: str, error: Exception) -> str:
	"""Render one constraint construction error with the offending premise."""
	message = str(error)
	if message.startswith(path):
		return message
	return f"{path}: {message}"


def _constraint_diagnostics(
	data: Any,
	definition_map: Mapping[str, PremiseDefinition],
	schema_errors: Sequence[str],
) -> tuple[list[str], tuple[str, ...]]:
	"""Return specific constraint errors and the paths they replace.

	The generated schema rejects a wrong constraint form as an unexpected
	field, which does not explain the actual problem. When the document has a
	well-formed constraint whose kind is invalid for the premise's value type,
	the runtime check names the kind and type instead. A schema-valid
	constraint that cannot be constructed is also reported, unless the schema
	already reported that premise's constraint in detail, so no independent
	defect is hidden and no diagnostic is repeated.
	"""
	if not isinstance(data, Mapping):
		return [], ()
	premises = data.get("premises")
	if not isinstance(premises, Mapping):
		return [], ()
	errors: list[str] = []
	suppressed_paths: list[str] = []
	for key, entry in premises.items():
		if not isinstance(key, str) or key not in definition_map:
			continue
		if not isinstance(entry, Mapping):
			continue
		constraint_document = entry.get("constraint")
		if not isinstance(constraint_document, Mapping):
			continue
		definition = definition_map[key]
		path = f"$.premises.{key}.constraint"
		try:
			constraint = _constraint_from_document(definition, constraint_document)
		except (TypeError, ValueError) as error:
			schema_reports_this_constraint = any(
				_path_is_within(_schema_error_path(item), path) for item in schema_errors
			)
			if not schema_reports_this_constraint:
				errors.append(_constraint_error_message(path, error))
			continue
		specific_errors = definition.validate_constraint(constraint, path)
		if not specific_errors:
			continue
		errors.extend(specific_errors)
		suppressed_paths.append(path)
		if "value" not in entry:
			# The schema's closest-form report adds a missing-value error for
			# the exact-entry form. When the constraint error is the real
			# problem, that companion error is misleading.
			suppressed_paths.append(f"$.premises.{key}.value")
	return errors, tuple(suppressed_paths)


def _merge_validation_errors(
	schema_errors: Sequence[str],
	constraint_errors: Sequence[str],
	suppressed_paths: Sequence[str],
) -> list[str]:
	"""Combine schema and constraint diagnostics without losing a defect."""
	merged = [
		error
		for error in schema_errors
		if not any(_path_is_within(_schema_error_path(error), path) for path in suppressed_paths)
	]
	for error in constraint_errors:
		if error not in merged:
			merged.append(error)
	return merged


def _load_with_validation(
	data: Any,
	definition_map: Mapping[str, PremiseDefinition],
) -> tuple[Optional[AssessedCase], list[str]]:
	"""Return a constructed case or every validation error."""
	schema = _schema_for_definitions(definition_map)
	errors = _validate_against(schema, schema, data, "$")
	if errors:
		constraint_errors, suppressed_paths = _constraint_diagnostics(data, definition_map, errors)
		return None, _merge_validation_errors(errors, constraint_errors, suppressed_paths)
	try:
		return _load_unchecked(data, definition_map), []
	except (KeyError, TypeError, ValueError) as error:
		message = str(error)
		if message.startswith("$"):
			return None, [message]
		return None, [f"$: {message}"]


def load_assessment_document(
	data: Any,
	definitions: DefinitionSource = None,
) -> AssessedCase:
	"""Load a validated assessment document into an :class:`AssessedCase`.

	The schema and runtime checks run first and every error is raised
	together. There is no public unchecked loader.
	"""
	definition_map = _definitions_from(definitions)
	case, errors = _load_with_validation(data, definition_map)
	if errors:
		raise ValueError("; ".join(errors))
	if case is None:  # Defensive; errors would have been non-empty.
		raise ValueError("assessment document could not be loaded")
	return case


def validate_assessment_document(
	data: Any,
	definitions: DefinitionSource = None,
) -> list[str]:
	"""Return every validation error for an assessment document.

	The JSON Schema rules run first from the cached generated schema. When they
	pass, the document is parsed once so construction, domain, and constraint
	intersection errors are also reported. The schema and runtime checks are
	not equivalent by design; the module docstring records the difference.
	"""
	_, errors = _load_with_validation(data, _definitions_from(definitions))
	return errors


def _readiness_report(readiness: Readiness) -> dict[str, Any]:
	report: dict[str, Any] = {"ready": readiness.ready}
	if readiness.missing:
		report["missing"] = list(readiness.missing)
	if readiness.constrained:
		report["constrained"] = list(readiness.constrained)
	if readiness.inapplicable:
		report["inapplicable"] = list(readiness.inapplicable)
	return report


def validate_assessment_for(
	data: Any,
	engine_ids: Sequence[str],
	contracts: Optional[Sequence[EngineContract] | ProfileContract] = None,
) -> dict[str, Any]:
	"""Validate a document and report each selected engine's readiness.

	The result has ``errors`` (document or identity problems) and
	``readiness`` keyed by stable engine ID. Readiness means the current
	engine has every required premise exactly assessed; it is not a claim
	that the supplied premises are logically sufficient for a verdict.
	Custom contracts contribute their premise definitions, so a custom key is
	valid when its contract is supplied.
	"""
	if isinstance(engine_ids, str):
		raise TypeError("engine_ids must be a sequence of engine IDs or names")
	if contracts is None:
		available = builtin_engine_contracts()
	elif isinstance(contracts, ProfileContract):
		available = contracts.engines
	else:
		available = tuple(contracts)
		if not all(isinstance(contract, EngineContract) for contract in available):
			raise TypeError("contracts must contain EngineContract values")
	try:
		selected = resolve_contract_selection(engine_ids, available)
		# Validate against every available definition, not only the selected
		# engines' premises. A multi-tradition assessment remains valid when a
		# caller asks about one engine, and a selected engine still reports its
		# own readiness.
		definition_profile = compose_engine_contracts(tuple(available))
		definitions = _profile_definitions(definition_profile)
	except (EngineSelectionError, PremiseContractConflict) as error:
		return {"errors": [str(error)], "readiness": {}}
	case, document_errors = _load_with_validation(data, definitions)
	if document_errors or case is None:
		return {"errors": document_errors, "readiness": {}}
	return {
		"errors": [],
		"readiness": {
			contract.engine_id: _readiness_report(case.readiness(contract)) for contract in selected
		},
	}


def assessment_document_from_case(case: AssessedCase) -> dict[str, Any]:
	"""Return the versioned assessment document for a case."""
	if not isinstance(case, AssessedCase):
		raise TypeError("case must be an AssessedCase")
	return case.to_document()


__all__ = [
	"ASSESSMENT_FORMAT",
	"ASSESSMENT_SCHEMA_ID",
	"ASSESSMENT_SCHEMA_VERSION",
	"assessment_document_from_case",
	"build_assessment_schema",
	"load_assessment_document",
	"validate_assessment_document",
	"validate_assessment_for",
]
