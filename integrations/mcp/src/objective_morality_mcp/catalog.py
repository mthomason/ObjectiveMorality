#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The read-only ``om_catalog`` tool.

The default index is deliberately small: an agent should be able to discover
the case names, engine IDs, and tool set without loading 175 premise
definitions into the conversation. A caller asks for one section at a time and
may scope the engines and premises sections to a selection.
"""

from typing import Any, Optional, Sequence

from morals import BUNDLED_DOCUMENT_CASES, document_case_kind, load_public_document_case

from .common import (
	engine_metadata,
	premise_catalog_entry,
	selected_contracts,
)
from .errors import DomainError

CATALOG_SECTIONS: tuple[str, ...] = ("index", "cases", "engines", "premises")

_TOOL_INDEX: tuple[dict[str, str], ...] = (
	{
		"name": "om_catalog",
		"purpose": "List public cases, engine IDs, or scoped premise definitions.",
	},
	{
		"name": "om_evaluate",
		"purpose": "Evaluate one case under an explicit engine selection.",
	},
	{
		"name": "om_compare",
		"purpose": "Compare two cases, or one case with explicit premise edits.",
	},
	{
		"name": "om_next_question",
		"purpose": "Ask one guided premise question and carry the case across turns.",
	},
)


def _short_description(action: str, limit: int = 160) -> str:
	"""Return a one-line description without changing the underlying case."""
	text = " ".join(action.split())
	if len(text) <= limit:
		return text
	return text[: limit - 3].rstrip() + "..."


def _case_section() -> dict[str, Any]:
	"""Return every public case name with its label and short action."""
	cases: list[dict[str, Any]] = []
	for name in BUNDLED_DOCUMENT_CASES:
		loaded = load_public_document_case(name)
		cases.append(
			{
				"name": name,
				"label": loaded.case.label,
				"kind": document_case_kind(name),
				"description": _short_description(loaded.action),
			}
		)
	return {"section": "cases", "count": len(cases), "cases": cases}


def _engine_section(engine_ids: Optional[Sequence[str]]) -> dict[str, Any]:
	"""Return engine identities, optionally scoped to a selection."""
	contracts = selected_contracts(engine_ids)
	return {
		"section": "engines",
		"count": len(contracts),
		"engines": [engine_metadata(contract) for contract in contracts],
	}


def _premise_section(engine_ids: Optional[Sequence[str]]) -> dict[str, Any]:
	"""Return scoped premise definitions and their admissible answers.

	Without an explicit engine scope, this returns a compact key/title/type
	index. Full definitions and allowed answers are available for a selection;
	that keeps the unscoped catalog small enough for a chat context.
	"""
	contracts = selected_contracts(engine_ids)
	ordered: list[str] = []
	definitions: dict[str, Any] = {}
	required_by: dict[str, list[str]] = {}
	interpretations: dict[str, dict[str, str]] = {}
	for contract in contracts:
		for binding in contract.bindings:
			definition = binding.definition
			key = definition.key
			if key not in definitions:
				ordered.append(key)
				definitions[key] = definition
				required_by[key] = []
				interpretations[key] = {}
			if contract.engine_id not in required_by[key]:
				required_by[key].append(contract.engine_id)
			interpretations[key][contract.engine_id] = binding.interpretation
	full = engine_ids is not None
	if full:
		premises = [
			premise_catalog_entry(
				definitions[key],
				required_by[key],
				interpretations[key],
			)
			for key in ordered
		]
	else:
		premises = [
			{
				"key": key,
				"title": definitions[key].title,
				"type": definitions[key].to_dict()["type"],
				"required_by_count": len(required_by[key]),
			}
			for key in ordered
		]
	return {
		"section": "premises",
		"full": full,
		"count": len(premises),
		"selected_engine_ids": [contract.engine_id for contract in contracts],
		"premises": premises,
	}


def catalog_document(
	section: str = "index",
	engine_ids: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
	"""Return one catalog section as a JSON-ready document."""
	if not isinstance(section, str):
		raise DomainError("invalid_section", "section must be a string.", "section")
	if section not in CATALOG_SECTIONS:
		raise DomainError(
			"invalid_section",
			f"section must be one of {list(CATALOG_SECTIONS)}; got {section!r}.",
			"section",
			{"available": list(CATALOG_SECTIONS)},
		)
	if section == "index":
		if engine_ids is not None:
			raise DomainError(
				"invalid_request",
				"engines applies to the 'engines' and 'premises' sections, not 'index'.",
				"engines",
			)
		return {
			"section": "index",
			"tools": [dict(tool) for tool in _TOOL_INDEX],
			"cases": {
				"count": len(BUNDLED_DOCUMENT_CASES),
				"names": list(BUNDLED_DOCUMENT_CASES),
			},
			"engines": {
				"count": len(selected_contracts(None)),
				"ids": [contract.engine_id for contract in selected_contracts(None)],
			},
			"next": [
				"om_catalog(section='cases') lists every public case with a short description.",
				"om_catalog(section='engines') lists engine IDs and contract metadata.",
				"om_catalog(section='premises', engines=['kantian']) lists one engine's "
				"premise definitions and allowed answers.",
			],
		}
	if section == "cases":
		if engine_ids is not None:
			raise DomainError(
				"invalid_request",
				"engines applies to the 'engines' and 'premises' sections, not 'cases'.",
				"engines",
			)
		return _case_section()
	if section == "engines":
		return _engine_section(engine_ids)
	return _premise_section(engine_ids)


def _allowed_values_summary(domain: dict[str, Any]) -> str:
	"""Return a compact human summary of one answer domain."""
	kind: str = str(domain["type"])
	if kind == "boolean":
		return "true or false"
	if kind == "enum":
		return ", ".join(str(value) for value in domain["values"])
	if kind == "integer":
		minimum = domain.get("minimum")
		maximum = domain.get("maximum")
		if minimum is not None and maximum is not None:
			return f"integer from {minimum} to {maximum}"
		if minimum is not None:
			return f"integer >= {minimum}"
		if maximum is not None:
			return f"integer <= {maximum}"
		return "whole number"
	if kind in ("list", "mapping", "text"):
		return kind
	return str(kind)


def catalog_text(document: dict[str, Any]) -> str:
	"""Return a compact chat summary for one catalog section."""
	section = document["section"]
	if section == "index":
		lines: list[str] = [
			f"Objective Morality catalog: {document['cases']['count']} public cases, "
			f"{document['engines']['count']} canonical engines.",
			"Tools: " + ", ".join(tool["name"] for tool in document["tools"]) + ".",
			"Ask for section='cases', section='engines', or section='premises' "
			"(optionally scoped with engines).",
		]
		return "\n".join(lines)
	if section == "cases":
		lines = [f"Public cases ({document['count']}):"]
		for case in document["cases"]:
			lines.append(f"- {case['name']} [{case['kind']}]: {case['description']}")
		return "\n".join(lines)
	if section == "engines":
		lines = [f"Engines ({document['count']}):"]
		for engine in document["engines"]:
			lines.append(
				f"- {engine['id']} — {engine['display_name']} — "
				f"{engine['premise_count']} premises — {engine['question']}"
			)
		return "\n".join(lines)
	if not document["full"]:
		type_counts: dict[str, int] = {}
		for premise in document["premises"]:
			type_name = str(premise["type"])
			type_counts[type_name] = type_counts.get(type_name, 0) + 1
		summary = ", ".join(
			f"{type_name} {count}" for type_name, count in sorted(type_counts.items())
		)
		return (
			f"Premise index: {document['count']} keys across the canonical engines "
			f"({summary}). The structured result carries every key, title, and type. "
			"Pass engines to get full definitions and allowed answers for one selection."
		)
	lines = [
		f"Premise definitions ({document['count']}) for "
		f"{', '.join(document['selected_engine_ids'])}:"
	]
	for premise in document["premises"]:
		lines.append(
			f"- {premise['key']} ({_allowed_values_summary(premise['answer_domain'])}): "
			f"{premise['title']} — needed by {', '.join(premise['required_by'])}"
		)
	if len(document["premises"]) > 40:
		lines = lines[:40]
		lines.append(f"... {document['count'] - 40} more entries are in the structured result.")
	return "\n".join(lines)


__all__ = [
	"CATALOG_SECTIONS",
	"catalog_document",
	"catalog_text",
]
