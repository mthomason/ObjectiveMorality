#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Convert a complete v1 case into the keyed-premise case document.

This is a one-way migration helper, not a runtime compatibility layer. It
converts the eighteen built-in leaves that a :class:`MoralContext` carries.
The converted document is explicit: every leaf becomes an exact entry, and no
new premise is invented. New traditions therefore see the classic premises as
assessed and their own premises as unknown, which is the truthful result.
"""

import json
from typing import Any, Mapping, Optional, Sequence

from ..data.cases import load_bundled_case
from ..philosophy.assessment import AssessedCase, AssessmentKind
from ..philosophy.premises import MoralContext
from .case_document import CASE_DOCUMENT_FORMAT, CASE_DOCUMENT_VERSION, CaseDocumentError


def _citation_document(
	citations: Optional[Mapping[str, Sequence[str]]],
) -> dict[str, list[str]]:
	"""Return JSON-ready citations, validating their shape."""
	if citations is None:
		return {}
	result: dict[str, list[str]] = {}
	for key, values in citations.items():
		if not isinstance(key, str) or not key:
			raise TypeError("citation keys must be non-empty strings")
		if not isinstance(values, (list, tuple)) or not all(
			isinstance(value, str) and value for value in values
		):
			raise TypeError(f"citations for {key!r} must be a sequence of source IDs")
		result[key] = list(values)
	return result


def case_document_from_context(
	context: MoralContext,
	label: str = "complete_case",
	action: Optional[str] = None,
	profile: Optional[str] = None,
	citations: Optional[Mapping[str, Sequence[str]]] = None,
) -> dict[str, Any]:
	"""Build a keyed-premise document from a complete classic context."""
	if not isinstance(context, MoralContext):
		raise TypeError("context must be a MoralContext")
	if not isinstance(label, str) or not label.strip():
		raise TypeError("label must be a non-empty string")
	action_text = context.action_description if action is None else action
	if not isinstance(action_text, str) or not action_text.strip():
		raise TypeError("action must be a non-empty string")
	assessed = AssessedCase.from_context(context, label=label)
	declared = _canonical_premise_keys()
	premises: dict[str, dict[str, Any]] = {}
	for key in assessed.assessed_keys():
		if key not in declared:
			# A classic context carries leaves no canonical engine reads, such
			# as action_description. Exporting them would produce a document
			# the canonical profile rejects; the action field already carries
			# the action text.
			continue
		assessment = assessed.entries[key]
		if assessment.kind is not AssessmentKind.EXACT:
			raise CaseDocumentError(f"{key}: a complete context must convert to an exact value")
		definition = assessed.definitions[key]
		premises[key] = {"value": definition.value_type.to_json_value(assessment.value)}
	document: dict[str, Any] = {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": label,
		"action": action_text,
		"premises": premises,
	}
	if profile is not None:
		if not isinstance(profile, str) or not profile.strip():
			raise TypeError("profile must be a non-empty string or None")
		document["profile"] = profile
	citation_document = _citation_document(citations)
	if citation_document:
		document["citations"] = citation_document
	return document


def _canonical_premise_keys() -> frozenset[str]:
	"""Return the premise keys the canonical profile can declare.

	A legacy complete context also carries leaves that no canonical engine
	reads (for example ``action_description``). Exporting those keys would make
	the document fail canonical profile validation, so the migration helper
	drops them instead of inventing a reader for them.
	"""
	from ..data.document_cases import CANONICAL_DOCUMENT_PROFILE

	return frozenset(premise.definition.key for premise in CANONICAL_DOCUMENT_PROFILE.premises)


def case_document_from_bundled_case(
	name: str,
	profile: Optional[str] = None,
) -> dict[str, Any]:
	"""Convert one bundled classic case by catalog name.

	Only premises declared by a canonical engine are exported. The complete
	context's other leaves remain part of the historical case and are not
	claims a canonical engine can read.
	"""
	context = load_bundled_case(name)
	return case_document_from_context(context, label=name, profile=profile)


def write_case_document(filepath: str, document: Mapping[str, Any]) -> None:
	"""Write a case document as UTF-8 JSON with a trailing newline."""
	if not isinstance(document, Mapping):
		raise TypeError("document must be a mapping")
	with open(filepath, "w", encoding="utf-8") as file:
		json.dump(document, file, ensure_ascii=False, indent=2)
		file.write("\n")


__all__ = [
	"case_document_from_bundled_case",
	"case_document_from_context",
	"write_case_document",
]
