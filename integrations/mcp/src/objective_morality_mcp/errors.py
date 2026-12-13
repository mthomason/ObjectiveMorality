#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Stable domain errors for the MCP tools.

A protocol error and a domain error are different. The MCP SDK owns malformed
JSON-RPC requests; this module describes a request the server understood but
refused: an unknown premise, an invalid value, an oversized document, or an
ambiguous source. Each error carries a stable ``code`` and a field location so
an agent can correct the call instead of guessing.
"""

from typing import Any, Mapping, Optional


class DomainError(Exception):
	"""A well-formed tool request that the engine cannot accept."""

	def __init__(
		self,
		code: str,
		message: str,
		field: Optional[str] = None,
		details: Optional[Mapping[str, Any]] = None,
	) -> None:
		if not isinstance(code, str) or not code:
			raise TypeError("code must be a non-empty string")
		if not isinstance(message, str) or not message:
			raise TypeError("message must be a non-empty string")
		if field is not None and (not isinstance(field, str) or not field):
			raise TypeError("field must be a non-empty string or None")
		self.code = code
		self.field = field
		self.details = dict(details or {})
		super().__init__(message)

	def to_document(self) -> dict[str, Any]:
		"""Return the stable JSON shape of the error."""
		document: dict[str, Any] = {"code": self.code, "message": str(self)}
		if self.field is not None:
			document["field"] = self.field
		if self.details:
			document["details"] = self.details
		return document


def error_document(
	code: str,
	message: str,
	field: Optional[str] = None,
	details: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
	"""Return the stable JSON shape for one error without raising it."""
	return DomainError(code, message, field, details).to_document()


__all__ = ["DomainError", "error_document"]
