# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Shared helpers for the MCP server tests."""

import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Coroutine, Sequence, TypeVar, cast

import pytest
from mcp import Client
from mcp.client.stdio import StdioServerParameters
from mcp.types import CallToolResult, TextContent

from objective_morality_mcp import create_server

ROOT = Path(__file__).resolve().parents[3]

T = TypeVar("T")


def run(coroutine: Coroutine[Any, Any, T]) -> T:
	"""Run one coroutine to completion."""
	return asyncio.run(coroutine)


def call_tool(name: str, arguments: dict[str, Any]) -> CallToolResult:
	"""Call one tool through a fresh in-process client."""
	return call_tools([(name, arguments)])[0]


def call_tools(calls: Sequence[tuple[str, dict[str, Any]]]) -> list[CallToolResult]:
	"""Call several tools through one in-process client session."""

	async def _call_all() -> list[CallToolResult]:
		results: list[CallToolResult] = []
		async with Client(create_server()) as client:
			for name, arguments in calls:
				results.append(await client.call_tool(name, arguments))
		return results

	return run(_call_all())


def call_tool_over_stdio(
	name: str,
	arguments: dict[str, Any],
	cwd: Path,
) -> CallToolResult:
	"""Call one tool through a real stdio client in another process."""

	async def _call() -> CallToolResult:
		parameters = StdioServerParameters(
			command=sys.executable,
			args=["-m", "objective_morality_mcp"],
			cwd=str(cwd),
		)
		async with Client(parameters) as client:
			return await client.call_tool(name, arguments)

	return run(_call())


def error_payload(result: CallToolResult) -> dict[str, Any]:
	"""Return the structured error object carried by a tool error."""
	assert result.is_error, "expected a tool error"
	assert result.content, "an error result must carry text content"
	text = result_text(result)
	marker = "om_error: "
	index = text.find(marker)
	assert index >= 0, text
	return cast(dict[str, Any], json.loads(text[index + len(marker) :]))


def result_text(result: CallToolResult) -> str:
	"""Return the text block from a tool result."""
	assert result.content, "a tool result must carry content"
	first = result.content[0]
	assert isinstance(first, TextContent), f"expected text content, got {type(first).__name__}"
	return first.text


def structured(result: CallToolResult) -> dict[str, Any]:
	"""Return a structured tool result with a concrete mapping type."""
	assert result.structured_content is not None
	return cast(dict[str, Any], result.structured_content)


def result_size(result: CallToolResult) -> int:
	"""Return the compact UTF-8 size of the structured result."""
	assert result.structured_content is not None
	return len(
		json.dumps(result.structured_content, ensure_ascii=False, separators=(",", ":")).encode(
			"utf-8"
		)
	)


def engine_row(result: CallToolResult, engine_id: str) -> dict[str, Any]:
	"""Return one engine row from an evaluate or compare result."""
	assert result.structured_content is not None
	for row in result.structured_content["engines"]:
		if row.get("engine_id") == engine_id:
			return cast(dict[str, Any], row)
	raise AssertionError(f"engine {engine_id!r} is missing from the result")


@pytest.fixture  # type: ignore[untyped-decorator]
def spaced_directory(tmp_path: Path) -> Path:
	"""Return a temporary directory whose path contains a space."""
	directory = tmp_path / "a directory with spaces"
	directory.mkdir()
	return directory
