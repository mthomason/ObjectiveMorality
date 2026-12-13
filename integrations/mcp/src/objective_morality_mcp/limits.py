#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Input and response budgets for the MCP tools.

A chat client pays for every token in a tool result and has a finite context.
The server therefore bounds both sides: a request may not exceed 64 KiB of
JSON, may not nest more than 32 containers deep, and a default result targets
16 KiB. A full canonical evaluation report may use 64 KiB. When a result is
too large, the server returns an actionable error; it never drops an engine
verdict silently.
"""

import json
from typing import Any, Optional, Sequence

from .errors import DomainError

MAX_INPUT_BYTES = 64 * 1024
MAX_DEFAULT_RESPONSE_BYTES = 16 * 1024
MAX_FULL_RESPONSE_BYTES = 64 * 1024
MAX_STATE_RESPONSE_BYTES = 64 * 1024
MAX_INPUT_DEPTH = 32


def json_size(value: Any) -> int:
	"""Return the compact UTF-8 JSON size of one JSON-ready value."""
	encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
	return len(encoded)


def _container_depth(value: Any) -> int:
	"""Return the nesting depth of a JSON-shaped value, safely for cycles."""
	deepest = 0
	stack: list[tuple[Any, int]] = [(value, 1)]
	seen: set[int] = set()
	while stack:
		current, depth = stack.pop()
		if depth > deepest:
			deepest = depth
		if isinstance(current, dict):
			identity = id(current)
			if identity in seen:
				return MAX_INPUT_DEPTH + 1
			seen.add(identity)
			for item in current.values():
				stack.append((item, depth + 1))
		elif isinstance(current, (list, tuple)):
			identity = id(current)
			if identity in seen:
				return MAX_INPUT_DEPTH + 1
			seen.add(identity)
			for item in current:
				stack.append((item, depth + 1))
	return deepest


def enforce_input_budget(arguments: dict[str, Any], tool: str) -> int:
	"""Reject an oversized or overly deep tool request.

	Returns the measured byte size so a caller can record it in a test.
	"""
	size = json_size(arguments)
	if size > MAX_INPUT_BYTES:
		raise DomainError(
			"input_too_large",
			f"The request is {size} bytes; the limit is {MAX_INPUT_BYTES} bytes.",
			details={
				"tool": tool,
				"bytes": size,
				"limit_bytes": MAX_INPUT_BYTES,
				"suggestions": [
					"Use a bundled case name instead of an inline document.",
					"Select fewer engines.",
					"Split a very large case into the premises the selected engines read.",
				],
			},
		)
	depth = _container_depth(arguments)
	if depth > MAX_INPUT_DEPTH:
		raise DomainError(
			"input_too_deep",
			f"The request nests {depth} containers; the limit is {MAX_INPUT_DEPTH}.",
			details={
				"tool": tool,
				"depth": depth,
				"limit": MAX_INPUT_DEPTH,
			},
		)
	return size


def enforce_response_budget(
	value: Any,
	tool: str,
	limit: int,
	suggestions: Optional[Sequence[str]] = None,
) -> int:
	"""Raise when a structured result exceeds its byte budget."""
	if not isinstance(limit, int) or limit <= 0:
		raise TypeError("limit must be a positive integer")
	size = json_size(value)
	if size > limit:
		raise DomainError(
			"response_too_large",
			f"The {tool} result is {size} bytes; the limit is {limit} bytes.",
			details={
				"tool": tool,
				"bytes": size,
				"limit_bytes": limit,
				"suggestions": list(suggestions)
				if suggestions is not None
				else [
					"Select fewer engines.",
					"Use detail='summary' or detail='standard'.",
					"Ask for one section of om_catalog at a time.",
				],
			},
		)
	return size


__all__ = [
	"MAX_DEFAULT_RESPONSE_BYTES",
	"MAX_FULL_RESPONSE_BYTES",
	"MAX_INPUT_BYTES",
	"MAX_INPUT_DEPTH",
	"MAX_STATE_RESPONSE_BYTES",
	"enforce_input_budget",
	"enforce_response_budget",
	"json_size",
]
