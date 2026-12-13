#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The local, read-only Objective Morality MCP server.

The server exposes four tools over stdio. It starts no listener, reads no
file-path source, writes no file, and sends no telemetry. Stdout is reserved
for protocol traffic; diagnostics go to stderr.
"""

import json
import logging
from collections.abc import Mapping
from typing import Annotated, Any, Callable, Optional

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError, UnexpectedToolError
from mcp.types import CallToolResult, TextContent, ToolAnnotations
from pydantic import Field, ValidationError

import morals

from ._version import __version__
from .authoring import next_question_document
from .catalog import catalog_document, catalog_text
from .comparison import compare_document
from .error_response import bounded_error_text
from .errors import DomainError
from .evaluation import evaluate_document
from .limits import (
	MAX_DEFAULT_RESPONSE_BYTES,
	MAX_FULL_RESPONSE_BYTES,
	MAX_STATE_RESPONSE_BYTES,
	enforce_input_budget,
	enforce_response_budget,
)

SERVER_NAME = "objective-morality-mcp"
SERVER_TITLE = "Objective Morality"
SERVER_VERSION = __version__
PROTOCOL_SCHEMA_VERSION = "1"

_LOGGER = logging.getLogger(SERVER_NAME)


def _server_metadata() -> dict[str, str]:
	"""Return the server and engine versions in every result."""
	return {
		"name": SERVER_NAME,
		"version": SERVER_VERSION,
		"engine_version": morals.__version__,
	}


def _envelope(tool: str, payload: dict[str, Any]) -> dict[str, Any]:
	"""Wrap one tool payload in the versioned response envelope."""
	document: dict[str, Any] = {
		"schema_version": PROTOCOL_SCHEMA_VERSION,
		"server": _server_metadata(),
		"tool": tool,
	}
	document.update(payload)
	return document


def _error_text(tool: str, error: DomainError) -> str:
	"""Return a bounded, machine-readable tool error message.

	The MCP SDK prefixes this text with ``Error executing tool <name>:``. The
	``om_error:`` marker lets a client find the JSON object without relying on
	the prefix. Every error, including an SDK argument-validation failure, an
	unknown-argument error, or an input-budget error, passes through one
	serializer so reflected request text cannot escape the error budget.
	"""
	return bounded_error_text(tool, error, _server_metadata(), PROTOCOL_SCHEMA_VERSION)


_TOOL_ARGUMENTS: dict[str, frozenset[str]] = {
	"om_catalog": frozenset({"section", "engines"}),
	"om_evaluate": frozenset({"case", "engines", "detail"}),
	"om_compare": frozenset({"left", "engines", "right", "edits", "return_edited_case"}),
	"om_next_question": frozenset(
		{
			"action",
			"label",
			"document",
			"engines",
			"skipped_keys",
			"answer",
			"finish",
		}
	),
}


def _reject_unknown_arguments(ctx: Optional[Context], tool: str) -> None:
	"""Refuse misspelled top-level argument names.

	The MCP SDK's argument model ignores keys it does not declare. That is
	dangerous for an explicit engine selection: a typo would silently select
	the full canonical profile. The raw request arguments remain available on
	the request context, so the tool checks them before doing any work.
	"""
	if ctx is None:
		return
	params = ctx.request_context.params or {}
	raw = params.get("arguments")
	if not isinstance(raw, Mapping):
		return
	allowed = _TOOL_ARGUMENTS[tool]
	unknown_all = sorted(str(name) for name in set(raw) - allowed)
	if unknown_all:
		unknown = unknown_all[:10]
		more = len(unknown_all) - len(unknown)
		description = ", ".join(unknown)
		if more:
			description += f", and {more} more"
		raise DomainError(
			"unknown_argument",
			f"{tool} does not accept {description}; allowed arguments are "
			f"{', '.join(sorted(allowed))}.",
			f"arguments.{unknown[0]}",
			{
				"unknown": unknown,
				"unknown_count": len(unknown_all),
				"allowed": sorted(allowed),
				"truncated": more > 0,
			},
		)


def _response_suggestions(tool: str) -> list[str]:
	"""Return tool-specific ways to fit the response budget."""
	if tool == "om_compare":
		return [
			"Compare fewer engines.",
			"Shorten the case actions or labels.",
			"Omit return_edited_case.",
		]
	if tool == "om_next_question":
		return [
			"Use a shorter action or label.",
			"Select fewer engines.",
		]
	if tool == "om_catalog":
		return [
			"Scope the premises section to fewer engines.",
			"Request one catalog section at a time.",
		]
	return [
		"Select fewer engines.",
		"Use detail='summary'.",
		"Shorten the case label or action.",
	]


def _run_tool(
	tool: str,
	call: Callable[[], dict[str, Any]],
	response_limit: int,
	ctx: Optional[Context] = None,
) -> CallToolResult:
	"""Run one tool body, convert errors, and enforce the response budget."""
	try:
		_reject_unknown_arguments(ctx, tool)
		payload = call()
		envelope = _envelope(tool, payload)
		enforce_response_budget(
			envelope,
			tool,
			response_limit,
			_response_suggestions(tool),
		)
	except DomainError as error:
		raise ToolError(_error_text(tool, error)) from None
	except Exception:
		# Unexpected failures must not leak a traceback or case body to the
		# client. The traceback goes to stderr for the operator.
		_LOGGER.exception("Unexpected failure in %s", tool)
		internal = DomainError(
			"internal_error",
			"The server could not complete the request. Check the server's stderr log.",
		)
		raise ToolError(_error_text(tool, internal)) from None
	text = envelope["text"]
	if not isinstance(text, str):
		text = json.dumps(text, ensure_ascii=False)
	return CallToolResult(
		content=[TextContent(type="text", text=text)],
		structured_content=envelope,
	)


def _validation_error_text(tool: str, error: ValidationError) -> str:
	"""Return a bounded domain error for an SDK argument-validation failure.

	The SDK validates the typed tool signature before the tool body runs, so
	these failures never reach ``_run_tool``. They still belong to the same
	error budget. Only field paths and Pydantic's short messages are reflected;
	the rejected input values are not included.
	"""
	entries = error.errors()
	shown: list[dict[str, str]] = []
	for entry in entries[:10]:
		location = ".".join(str(part) for part in entry.get("loc", ()))
		shown.append(
			{
				"field": location or "arguments",
				"message": str(entry.get("msg", "invalid value")),
			}
		)
	first_field = shown[0]["field"] if shown else "arguments"
	document = DomainError(
		"invalid_arguments",
		f"{tool} received arguments that do not match its input schema; "
		"see the field paths and messages in details.",
		f"arguments.{first_field}" if first_field != "arguments" else "arguments",
		{
			"errors": shown,
			"error_count": len(entries),
			"truncated": len(entries) > 10,
			"allowed": sorted(_TOOL_ARGUMENTS.get(tool, ())),
		},
	)
	return _error_text(tool, document)


class _BoundedMCPServer(MCPServer):
	"""An MCP server that also bounds SDK argument-validation failures."""

	async def call_tool(
		self,
		name: str,
		arguments: dict[str, Any],
		context: Optional[Context] = None,
	) -> Any:
		"""Call a tool, converting unbounded SDK errors into domain errors."""
		try:
			return await super().call_tool(name, arguments, context)
		except DomainError as error:
			raise ToolError(_error_text(name, error)) from None
		except ToolError as error:
			cause = error.__cause__
			if isinstance(cause, ValidationError):
				raise ToolError(_validation_error_text(name, cause)) from None
			# Only the server's own envelope has this exact prefix. A
			# caller-supplied value inside a Pydantic message cannot reach it.
			expected_envelope = f"Error executing tool {name}: om_error: "
			if str(error).startswith(expected_envelope):
				raise
			if isinstance(error, UnexpectedToolError):
				_LOGGER.exception("Unexpected failure in %s", name)
				domain = DomainError(
					"internal_error",
					"The server could not complete the request. Check the server's stderr log.",
				)
				raise ToolError(_error_text(name, domain)) from None
			message = str(error)
			if message.startswith("Unknown tool"):
				domain = DomainError("unknown_tool", message, "tool")
			else:
				domain = DomainError(
					"tool_error",
					"The tool request could not be completed.",
				)
			raise ToolError(_error_text(name, domain)) from None


_READ_ONLY_ANNOTATIONS = ToolAnnotations(
	read_only_hint=True,
	destructive_hint=False,
	idempotent_hint=True,
	open_world_hint=False,
)


def create_server() -> MCPServer:
	"""Build one MCP server instance with the four read-only tools."""
	server = _BoundedMCPServer(
		name=SERVER_NAME,
		title=SERVER_TITLE,
		description=(
			"A local, read-only ethics engine. Compare the canonical ethical traditions "
			"on explicit premises; the server never averages their verdicts."
		),
		instructions=(
			"Use om_catalog to discover public cases and engine IDs. Use om_evaluate to "
			"evaluate one case. Use om_compare to compare two cases or one case with "
			"explicit premise edits. Use om_next_question to ask one guided premise "
			"question at a time; only answers the user confirms are recorded. Every "
			"verdict belongs to its own tradition. The GOOD/BAD/NEUTRAL projection is "
			"lossy and is not a decision."
		),
		version=SERVER_VERSION,
	)

	@server.tool(
		name="om_catalog",
		title="Catalog public cases, engines, and premises",
		description=(
			"List public Objective Morality cases, canonical engine IDs, or scoped "
			"premise definitions and allowed answers. Start with the default index; "
			"request one section at a time. Read-only; no file paths, URLs, or network."
		),
		annotations=_READ_ONLY_ANNOTATIONS,
	)
	def om_catalog(
		section: str = "index",
		engines: Optional[list[str]] = None,
		ctx: Optional[Context] = None,
	) -> CallToolResult:
		"""List public cases, engine IDs, or scoped premise definitions."""
		arguments: dict[str, Any] = {"section": section, "engines": engines}
		return _run_tool(
			"om_catalog",
			lambda: _catalog_payload(arguments, section, engines),
			MAX_FULL_RESPONSE_BYTES,
			ctx=ctx,
		)

	@server.tool(
		name="om_evaluate",
		title="Evaluate one case",
		description=(
			"Evaluate one public case name or inline keyed case with the selected "
			"ethical traditions. Returns each engine's independent status and native "
			"verdict, missing premises, and a lossy comparison projection. Use "
			"detail='full' for the canonical evaluation report. Never averages verdicts."
		),
		annotations=_READ_ONLY_ANNOTATIONS,
	)
	def om_evaluate(
		case: dict[str, Any],
		engines: Optional[list[str]] = None,
		detail: str = "summary",
		ctx: Optional[Context] = None,
	) -> CallToolResult:
		"""Evaluate one case and return independent verdicts."""
		arguments: dict[str, Any] = {
			"case": case,
			"engines": engines,
			"detail": detail,
		}
		return _run_tool(
			"om_evaluate",
			lambda: _evaluate_payload(arguments, case, engines, detail),
			MAX_DEFAULT_RESPONSE_BYTES if detail == "summary" else MAX_FULL_RESPONSE_BYTES,
			ctx=ctx,
		)

	@server.tool(
		name="om_compare",
		title="Compare two cases or one case with edits",
		description=(
			"Compare two public cases, or one case with an explicit list of typed "
			"premise edits, under one explicit shared engine selection. Returns every "
			"engine row, including unchanged and inapplicable results, the premise "
			"differences, and the exact edited case on request. Reports observed "
			"differences; it does not claim causation."
		),
		annotations=_READ_ONLY_ANNOTATIONS,
	)
	def om_compare(
		left: dict[str, Any],
		engines: list[str],
		right: Optional[dict[str, Any]] = None,
		edits: Optional[list[dict[str, Any]]] = None,
		return_edited_case: bool = False,
		ctx: Optional[Context] = None,
	) -> CallToolResult:
		"""Compare two cases or one case with typed premise edits."""
		arguments: dict[str, Any] = {
			"left": left,
			"right": right,
			"edits": edits,
			"engines": engines,
			"return_edited_case": return_edited_case,
		}
		return _run_tool(
			"om_compare",
			lambda: _compare_payload(arguments, left, right, edits, engines, return_edited_case),
			MAX_FULL_RESPONSE_BYTES,
			ctx=ctx,
		)

	@server.tool(
		name="om_next_question",
		title="Ask one guided premise question",
		description=(
			"Start a guided case with action and optional engines, or continue from a "
			"returned keyed document. On every continuation pass the previous response's "
			"document, its selection.engine_ids as engines, its skipped array as "
			"skipped_keys, and at most one answer (or finish=true); a continuation with "
			"neither records nothing. The request field is engines, never engine_ids. Apply "
			"at most one explicit answer, skip, revision, or finish per call. A skip defers "
			"only an unanswered question; revising or "
			"removing a confirmed answer requires an explicit revision or removal. Unknown "
			"premises stay unknown; only answers the user confirms are recorded."
		),
		annotations=_READ_ONLY_ANNOTATIONS,
	)
	def om_next_question(
		action: Annotated[
			Optional[str],
			Field(
				description=(
					"Start a new case with the proposed action in plain language. "
					"Do not combine action with document, answer, skipped_keys, or finish."
				)
			),
		] = None,
		label: Annotated[
			Optional[str],
			Field(description="Optional short label for a new case; start only."),
		] = None,
		document: Annotated[
			Optional[dict[str, Any]],
			Field(
				description=(
					"Continue a case: pass the document returned by the previous call unchanged."
				)
			),
		] = None,
		engines: Annotated[
			Optional[list[str]],
			Field(
				description=(
					"Selected engine IDs. On continuation, pass the previous response's "
					"selection.engine_ids here. The argument is named engines; engine_ids "
					"is not accepted."
				)
			),
		] = None,
		skipped_keys: Annotated[
			Optional[list[str]],
			Field(
				description=("Continue a case: pass the previous response's skipped array here.")
			),
		] = None,
		answer: Annotated[
			Optional[dict[str, Any]],
			Field(
				description=(
					"One confirmed answer: {key, value}, {key, constraint} where constraint "
					"has kind integer_range or value_set, {key, inapplicable}, "
					"{key, skip: true}, or {key, remove: true}."
				)
			),
		] = None,
		finish: Annotated[
			bool,
			Field(description="Finish the interview and return the keyed case document."),
		] = False,
		ctx: Optional[Context] = None,
	) -> CallToolResult:
		"""Start or continue one guided premise interview."""
		arguments: dict[str, Any] = {
			"action": action,
			"label": label,
			"document": document,
			"engines": engines,
			"skipped_keys": skipped_keys,
			"answer": answer,
			"finish": finish,
		}
		return _run_tool(
			"om_next_question",
			lambda: _authoring_payload(
				arguments,
				action,
				label,
				document,
				engines,
				skipped_keys,
				answer,
				finish,
			),
			MAX_STATE_RESPONSE_BYTES,
			ctx=ctx,
		)

	return server


def _catalog_payload(
	arguments: dict[str, Any],
	section: str,
	engines: Optional[list[str]],
) -> dict[str, Any]:
	enforce_input_budget(arguments, "om_catalog")
	payload = catalog_document(section, engines)
	payload["text"] = catalog_text(payload)
	return payload


def _evaluate_payload(
	arguments: dict[str, Any],
	case: dict[str, Any],
	engines: Optional[list[str]],
	detail: str,
) -> dict[str, Any]:
	enforce_input_budget(arguments, "om_evaluate")
	return evaluate_document(case, engines, detail)


def _compare_payload(
	arguments: dict[str, Any],
	left: dict[str, Any],
	right: Optional[dict[str, Any]],
	edits: Optional[list[dict[str, Any]]],
	engines: list[str],
	return_edited_case: bool,
) -> dict[str, Any]:
	enforce_input_budget(arguments, "om_compare")
	return compare_document(left, engines, right, edits, return_edited_case)


def _authoring_payload(
	arguments: dict[str, Any],
	action: Optional[str],
	label: Optional[str],
	document: Optional[dict[str, Any]],
	engines: Optional[list[str]],
	skipped_keys: Optional[list[str]],
	answer: Optional[dict[str, Any]],
	finish: bool,
) -> dict[str, Any]:
	enforce_input_budget(arguments, "om_next_question")
	return next_question_document(
		action=action,
		label=label,
		document=document,
		engine_ids=engines,
		skipped_keys=skipped_keys,
		answer=answer,
		finish=finish,
	)


__all__ = [
	"PROTOCOL_SCHEMA_VERSION",
	"SERVER_NAME",
	"SERVER_VERSION",
	"create_server",
]
