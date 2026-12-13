#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Shared resolution and presentation helpers for the MCP tools.

The server consumes only the public ``morals`` API. Case names resolve through
the public allowlist; an inline document is parsed against the canonical
profile; a selection resolves through the public runner. No helper here reads
a file path, a URL, or a private case selector.
"""

import difflib
import logging
from typing import Any, Mapping, Optional, Sequence

from morals import (
	BUNDLED_DOCUMENT_CASES,
	CANONICAL_DOCUMENT_PROFILE,
	DEFAULT_ENGINE_REGISTRY,
	Assessment,
	AssessmentKind,
	BooleanType,
	CaseDocumentError,
	EngineContract,
	EngineSelectionError,
	EnumType,
	IntegerRange,
	IntegerType,
	ListType,
	LoadedCase,
	MappingType,
	MoralEngineRunner,
	PremiseDefinition,
	TextType,
	load_public_document_case,
	parse_case_document,
)

from .errors import DomainError

# The canonical public engine contracts, in the public profile order.
CANONICAL_CONTRACTS: tuple[EngineContract, ...] = tuple(
	registration.contract for registration in DEFAULT_ENGINE_REGISTRY
)
CONTRACT_BY_ID: dict[str, EngineContract] = {
	contract.engine_id: contract for contract in CANONICAL_CONTRACTS
}

_logger = logging.getLogger("objective-morality-mcp")


def canonical_contract(engine_id: str) -> EngineContract:
	"""Return one canonical contract, or raise an actionable domain error."""
	contract = CONTRACT_BY_ID.get(engine_id)
	if contract is None:
		name, _ = _compact_text(str(engine_id), 120)
		raise DomainError(
			"unknown_engine",
			f"Unknown engine {name!r}.",
			"engines",
			{"available": [contract.engine_id for contract in CANONICAL_CONTRACTS]},
		)
	return contract


def selected_contracts(
	engine_ids: Optional[Sequence[str]],
) -> tuple[EngineContract, ...]:
	"""Return the requested contracts in request order, or the full profile."""
	if engine_ids is None:
		return CANONICAL_CONTRACTS
	if isinstance(engine_ids, str):
		raise DomainError(
			"invalid_engines",
			"engines must be an array of engine IDs, not a single string.",
			"engines",
		)
	ids = tuple(engine_ids)
	if not ids:
		raise DomainError(
			"invalid_engines",
			"engines must contain at least one engine ID.",
			"engines",
		)
	if any(not isinstance(engine_id, str) or not engine_id for engine_id in ids):
		raise DomainError(
			"invalid_engines",
			"Every engine ID must be a non-empty string.",
			"engines",
		)
	if len(set(ids)) != len(ids):
		raise DomainError(
			"invalid_engines",
			"engines must not repeat an engine ID.",
			"engines",
		)
	return tuple(canonical_contract(engine_id) for engine_id in ids)


def runner_for(engine_ids: Optional[Sequence[str]]) -> MoralEngineRunner:
	"""Build a runner for the requested selection, or the canonical profile."""
	contracts = selected_contracts(engine_ids)
	try:
		return MoralEngineRunner(select=[contract.engine_id for contract in contracts])
	except EngineSelectionError as error:  # Defensive; selected_contracts validates.
		raise DomainError("unknown_engine", str(error), "engines") from None


def selected_engine_metadata(runner: MoralEngineRunner) -> list[dict[str, Any]]:
	"""Return a compact identity for each selected engine in registry order.

	The full contract metadata belongs in ``om_catalog``. A result needs the
	effective selection without spending a chat context on every source string.
	"""
	by_id = {registration.contract.engine_id: registration for registration in runner.registrations}
	return [
		{
			"id": engine_id,
			"display_name": by_id[engine_id].contract.display_name,
		}
		for engine_id in runner.selected_engine_ids
	]


def engine_metadata(contract: EngineContract) -> dict[str, Any]:
	"""Return one engine's public contract metadata without its premise list."""
	return {
		"id": contract.engine_id,
		"display_name": contract.display_name,
		"contract_version": contract.version,
		"evaluand": contract.evaluand,
		"question": contract.question,
		"interpretation_id": contract.interpretation_id,
		"maturity": contract.maturity,
		"verdict_type": contract.verdict_type.__name__,
		"premise_count": len(contract.bindings),
		"public_sources": list(contract.public_sources),
	}


def _suggest_case_names(name: str) -> list[str]:
	"""Return close public case names; never the private catalog."""
	return list(difflib.get_close_matches(name, BUNDLED_DOCUMENT_CASES, n=3, cutoff=0.5))


def resolve_case_source(
	source: Any,
	field: str,
) -> tuple[LoadedCase, dict[str, Any]]:
	"""Resolve exactly one public case name or inline keyed document.

	A string, a path, a URL, and an object with both keys are rejected. The
	returned descriptor records which route was used without repeating a large
	inline document in the result metadata.
	"""
	if not isinstance(source, Mapping):
		raise DomainError(
			"invalid_case_source",
			f"{field} must be an object with exactly one of 'name' or 'document'.",
			field,
		)
	keys = set(source)
	if keys == {"name"}:
		name = source["name"]
		if not isinstance(name, str) or not name:
			raise DomainError(
				"invalid_case_name",
				f"{field}.name must be a non-empty public bundled case name.",
				f"{field}.name",
			)
		if name not in BUNDLED_DOCUMENT_CASES:
			display_name, _ = _compact_text(name, 120)
			raise DomainError(
				"unknown_case",
				f"{display_name!r} is not a public bundled case name.",
				f"{field}.name",
				{
					"name": display_name,
					"suggestions": _suggest_case_names(name),
					"available": list(BUNDLED_DOCUMENT_CASES),
				},
			)
		try:
			loaded = load_public_document_case(name)
		except FileNotFoundError:
			_logger.exception("Bundled case %r is missing from the installed package", name)
			raise DomainError(
				"bundled_case_unavailable",
				f"The bundled case {name!r} is missing from the installed package. "
				"Reinstall objective-morality.",
				f"{field}.name",
				{"name": name},
			) from None
		except CaseDocumentError:
			_logger.exception("Bundled case %r is malformed", name)
			raise DomainError(
				"bundled_case_invalid",
				f"The bundled case {name!r} is malformed. Reinstall objective-morality.",
				f"{field}.name",
				{"name": name},
			) from None
		return loaded, {"kind": "name", "name": name}
	if keys == {"document"}:
		document = source["document"]
		if not isinstance(document, Mapping):
			raise DomainError(
				"invalid_document",
				f"{field}.document must be a keyed case-document object.",
				f"{field}.document",
			)
		try:
			loaded = parse_case_document(document, CANONICAL_DOCUMENT_PROFILE)
		except (CaseDocumentError, TypeError, ValueError) as error:
			raise DomainError(
				"invalid_document",
				str(error),
				f"{field}.document",
			) from None
		return loaded, {"kind": "document"}
	names = sorted(str(key) for key in keys)
	shown = names[:10]
	more = len(names) - len(shown)
	description = ", ".join(repr(name) for name in shown)
	if more:
		description += f", and {more} more"
	raise DomainError(
		"ambiguous_case_source",
		f"{field} must contain exactly one of 'name' or 'document'; got {description}.",
		field,
		{"keys": shown, "key_count": len(names), "truncated": more > 0},
	)


def _compact_text(value: str, limit: int) -> tuple[str, bool]:
	"""Return a chat-sized string and whether text was omitted."""
	compact = " ".join(value.split())
	if len(compact) <= limit:
		return compact, False
	return compact[: limit - 3].rstrip() + "...", True


def _compact_action(action: str, limit: int = 400) -> tuple[str, bool]:
	"""Return a chat-sized action and whether text was omitted."""
	return _compact_text(action, limit)


def case_metadata(loaded: LoadedCase) -> dict[str, Any]:
	"""Return the small identity of a loaded case.

	The action is truncated for a compact result. A full evaluation report
	carries the complete action, and an edited comparison can return the exact
	case document.
	"""
	action, truncated = _compact_action(loaded.action)
	label, label_truncated = _compact_text(loaded.case.label, 200)
	return {
		"label": label,
		"label_truncated": label_truncated,
		"action": action,
		"action_truncated": truncated,
		"supplied_premise_count": len(loaded.case.entries),
		"declared_profile": loaded.profile,
	}


def entry_document(definition: PremiseDefinition, assessment: Assessment) -> dict[str, Any]:
	"""Return one assessed entry in the keyed case-document input form."""
	if assessment.kind is AssessmentKind.EXACT:
		return {"value": definition.value_type.to_json_value(assessment.value)}
	if assessment.kind is AssessmentKind.CONSTRAINED:
		constraint = assessment.constraint
		if constraint is None:  # Defensive; Assessment validates this.
			raise DomainError("invalid_assessment", "A constrained entry has no constraint.")
		return {"constraint": constraint.to_document(definition.value_type)}
	if assessment.reason is None:  # Defensive; Assessment validates this.
		raise DomainError("invalid_assessment", "An inapplicable entry has no reason.")
	return {"inapplicable": assessment.reason}


def _value_type_name(value_type: Any) -> str:
	"""Return the public type name used in case documents."""
	if isinstance(value_type, BooleanType):
		return "boolean"
	if isinstance(value_type, EnumType):
		return "enum"
	if isinstance(value_type, IntegerType):
		return "integer"
	if isinstance(value_type, TextType):
		return "text"
	if isinstance(value_type, ListType):
		return "list"
	if isinstance(value_type, MappingType):
		return "mapping"
	return type(value_type).__name__


def premise_answer_domain(definition: PremiseDefinition) -> dict[str, Any]:
	"""Return the admissible answer domain for one premise.

	This is a presentation of the contract, not a second rule. The server still
	validates every submitted value against the engine's definition.
	"""
	value_type = definition.value_type
	domain: dict[str, Any] = {
		"type": _value_type_name(value_type),
		"json_schema": value_type.to_json_schema(),
	}
	if isinstance(value_type, BooleanType):
		domain["values"] = [False, True]
		return domain
	if isinstance(value_type, EnumType):
		domain["values"] = [member.name for member in value_type.enum_type]
		return domain
	if isinstance(value_type, IntegerType):
		if isinstance(definition.domain_constraint, IntegerRange):
			if definition.domain_constraint.minimum is not None:
				domain["minimum"] = definition.domain_constraint.minimum
			if definition.domain_constraint.maximum is not None:
				domain["maximum"] = definition.domain_constraint.maximum
		return domain
	if isinstance(value_type, ListType):
		domain["item_type"] = value_type.item_type.to_json_schema()
		return domain
	if isinstance(value_type, MappingType):
		domain["key_type"] = value_type.key_type.to_json_schema()
		domain["value_type"] = value_type.value_type.to_json_schema()
		return domain
	return domain


def premise_catalog_entry(
	definition: PremiseDefinition,
	required_by: Sequence[str],
	interpretations: Mapping[str, str],
) -> dict[str, Any]:
	"""Return one scoped premise definition for ``om_catalog``."""
	return {
		"key": definition.key,
		"title": definition.title,
		"description": definition.description,
		"semantics": definition.semantics,
		"semantics_id": definition.semantics_id,
		"owner": definition.owner,
		"version": definition.version,
		"domain_note": definition.domain_note,
		"domain_constraint": definition.to_dict()["domain_constraint"],
		"required_by": list(required_by),
		"interpretations": {engine_id: interpretations[engine_id] for engine_id in required_by},
		"answer_domain": premise_answer_domain(definition),
	}


__all__ = [
	"CANONICAL_CONTRACTS",
	"CONTRACT_BY_ID",
	"canonical_contract",
	"case_metadata",
	"engine_metadata",
	"entry_document",
	"premise_answer_domain",
	"premise_catalog_entry",
	"resolve_case_source",
	"runner_for",
	"selected_contracts",
	"selected_engine_metadata",
]
