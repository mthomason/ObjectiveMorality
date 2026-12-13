# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Smoke-test an installed server wheel through a real stdio client.

This module is not collected by pytest (its name does not start with
``test_``). CI runs it after installing the built wheel, on every supported
operating system, so the console entry point and packaged data are exercised
outside the checkout's editable install.
"""

import asyncio
import shutil

from mcp import Client
from mcp.client.stdio import StdioServerParameters


async def _main() -> None:
	command = shutil.which("objective-morality-mcp")
	assert command is not None, "the installed console script is not on PATH"
	parameters = StdioServerParameters(command=command, args=[])
	async with Client(parameters) as client:
		tools = await client.list_tools()
		assert {tool.name for tool in tools.tools} == {
			"om_catalog",
			"om_evaluate",
			"om_compare",
			"om_next_question",
		}
		result = await client.call_tool(
			"om_evaluate",
			{
				"case": {"name": "trolley_switch"},
				"engines": ["kantian"],
				"detail": "summary",
			},
		)
		assert result.is_error is False
		assert result.structured_content is not None
		assert result.structured_content["server"]["engine_version"]
		assert result.structured_content["engines"][0]["status"] == "determined"
	print("Installed server wheel speaks stdio and evaluates a bundled case.")


def main() -> None:
	"""Run the installed-wheel smoke test."""
	asyncio.run(_main())


if __name__ == "__main__":
	main()
