#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Bounded serialization for every MCP tool error.

Every domain and internal error, including an SDK argument-validation failure
wrapped by the server, passes through this one serializer. A malformed or
hostile request can reflect a great deal of caller-supplied text in an error
message, field, detail, or suggestion list. The serializer compacts that text,
drops details only when the complete envelope would still be too large, and
records that truncation explicitly. The stable error code, field, and the
actionable part of the message are preserved whenever they fit.
"""

import json
import math
from typing import Any, Mapping, Sequence

from .errors import DomainError
from .limits import MAX_DEFAULT_RESPONSE_BYTES, json_size

MAX_ERROR_RESPONSE_BYTES = MAX_DEFAULT_RESPONSE_BYTES
MAX_ERROR_MESSAGE_CHARS = 1200
MAX_ERROR_FIELD_CHARS = 200
MAX_ERROR_DETAIL_DEPTH = 3
MAX_ERROR_DETAIL_KEYS = 8
MAX_ERROR_DETAIL_ITEMS = 12
MAX_ERROR_DETAIL_STRING_CHARS = 160
MAX_ERROR_TRUNCATION_FIELDS = 6
TRUNCATION_NOTE = "Reflected input was truncated to fit the error budget."


def _compact_text(value: str, limit: int) -> tuple[str, bool]:
	"""Return a whitespace-normalized string and whether it was cut.

	A lone surrogate can appear in a Python string but cannot be encoded as
	UTF-8 JSON. Replacing it keeps a refused request from failing while the
	error is being serialized.
	"""
	compact = " ".join(value.split())
	compact = compact.encode("utf-8", "replace").decode("utf-8")
	if len(compact) <= limit:
		return compact, False
	return compact[: limit - 3].rstrip() + "...", True


def _bound_detail(
	value: Any,
	depth: int,
	path: set[int],
) -> tuple[Any, bool]:
	"""Return one JSON-safe, bounded detail value."""
	if value is None or isinstance(value, (bool, int)):
		return value, False
	if isinstance(value, float):
		if math.isfinite(value):
			return value, False
		return str(value), True
	if isinstance(value, str):
		return _compact_text(value, MAX_ERROR_DETAIL_STRING_CHARS)
	if isinstance(value, Mapping):
		if depth >= MAX_ERROR_DETAIL_DEPTH:
			return "[depth limit]", True
		identity = id(value)
		if identity in path:
			return "[circular]", True
		path.add(identity)
		result: dict[str, Any] = {}
		was_cut = False
		keys = list(value.keys())
		if len(keys) > MAX_ERROR_DETAIL_KEYS:
			was_cut = True
		for key in keys[:MAX_ERROR_DETAIL_KEYS]:
			key_text, key_cut = _compact_text(str(key), 80)
			item, item_cut = _bound_detail(value[key], depth + 1, path)
			result[key_text] = item
			was_cut = was_cut or key_cut or item_cut
		path.remove(identity)
		return result, was_cut
	if isinstance(value, (list, tuple)):
		if depth >= MAX_ERROR_DETAIL_DEPTH:
			return "[depth limit]", True
		identity = id(value)
		if identity in path:
			return "[circular]", True
		path.add(identity)
		was_cut = len(value) > MAX_ERROR_DETAIL_ITEMS
		items: list[Any] = []
		for item in value[:MAX_ERROR_DETAIL_ITEMS]:
			bounded, item_cut = _bound_detail(item, depth + 1, path)
			items.append(bounded)
			was_cut = was_cut or item_cut
		path.remove(identity)
		return items, was_cut
	text, was_cut = _compact_text(str(value), MAX_ERROR_DETAIL_STRING_CHARS)
	return text, was_cut


def _bounded_error_document(error: DomainError) -> tuple[dict[str, Any], list[str]]:
	"""Return a compact error document and the fields that were truncated."""
	truncated: list[str] = []
	message, message_cut = _compact_text(str(error), MAX_ERROR_MESSAGE_CHARS)
	if message_cut:
		truncated.append("message")
	document: dict[str, Any] = {"code": error.code, "message": message}
	if error.field is not None:
		field, field_cut = _compact_text(error.field, MAX_ERROR_FIELD_CHARS)
		document["field"] = field
		if field_cut:
			truncated.append("field")
	if error.details:
		details_cut = len(error.details) > MAX_ERROR_DETAIL_KEYS
		details: dict[str, Any] = {}
		path: set[int] = set()
		for key in list(error.details)[:MAX_ERROR_DETAIL_KEYS]:
			key_text, key_cut = _compact_text(str(key), 80)
			value, value_cut = _bound_detail(error.details[key], 1, path)
			details[key_text] = value
			details_cut = details_cut or key_cut or value_cut
		document["details"] = details
		if details_cut:
			truncated.append("details")
	return document, truncated


def _mark_truncated(document: dict[str, Any], fields: Sequence[str]) -> None:
	"""Record truncation once, with a bounded list of affected fields."""
	unique: list[str] = []
	for name in fields:
		if name not in unique:
			unique.append(name)
	if not unique:
		return
	document["truncated"] = True
	document["truncation"] = unique[:MAX_ERROR_TRUNCATION_FIELDS]
	document["truncation_note"] = TRUNCATION_NOTE


def _error_text(document: Mapping[str, Any]) -> str:
	"""Return the short text equivalent for one bounded error document."""
	return f"Objective Morality tool error ({document['code']}): {document['message']}"


def _mark_if_needed(document: dict[str, Any], fields: Sequence[str]) -> None:
	"""Add the truncation marker after a fitting step changed the document."""
	if fields:
		_mark_truncated(document, fields)


def _fit_error_envelope(envelope: dict[str, Any], truncated: list[str]) -> None:
	"""Shrink one error envelope until it fits the error budget.

	The full error document is tried first. If it is too large, details are
	dropped, then the message is shortened, then the field is dropped. A final
	minimal document guarantees the budget even for an unexpected input.
	"""
	error = envelope["error"]
	_mark_if_needed(error, truncated)
	envelope["text"] = _error_text(error)
	while json_size(envelope) > MAX_ERROR_RESPONSE_BYTES:
		if "details" in error:
			del error["details"]
			truncated.append("details")
			_mark_if_needed(error, truncated)
			envelope["text"] = _error_text(error)
			continue
		message = error.get("message")
		if isinstance(message, str) and len(message) > 200:
			error["message"] = _compact_text(message, 200)[0]
			truncated.append("message")
			_mark_if_needed(error, truncated)
			envelope["text"] = _error_text(error)
			continue
		if "field" in error:
			del error["field"]
			truncated.append("field")
			_mark_if_needed(error, truncated)
			envelope["text"] = _error_text(error)
			continue
		code = str(error.get("code", "internal_error"))[:64]
		error.clear()
		error.update(
			{
				"code": code,
				"message": "The request was rejected; the diagnostic was too large to return.",
				"truncated": True,
				"truncation": ["all"],
				"truncation_note": TRUNCATION_NOTE,
			}
		)
		envelope["text"] = _error_text(error)
		break


def bounded_error_envelope(
	tool: str,
	error: DomainError,
	server: Mapping[str, str],
	schema_version: str,
) -> dict[str, Any]:
	"""Return the complete bounded error envelope for one tool call."""
	document, truncated = _bounded_error_document(error)
	envelope: dict[str, Any] = {
		"schema_version": schema_version,
		"server": dict(server),
		"tool": tool,
		"error": document,
		"text": _error_text(document),
		"is_error": True,
	}
	_fit_error_envelope(envelope, truncated)
	return envelope


def bounded_error_text(
	tool: str,
	error: DomainError,
	server: Mapping[str, str],
	schema_version: str,
) -> str:
	"""Return the machine-readable, budget-bounded text of one tool error."""
	envelope = bounded_error_envelope(tool, error, server, schema_version)
	return "om_error: " + json.dumps(envelope, ensure_ascii=False, separators=(",", ":"))


__all__ = [
	"MAX_ERROR_RESPONSE_BYTES",
	"TRUNCATION_NOTE",
	"bounded_error_envelope",
	"bounded_error_text",
]
