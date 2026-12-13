#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the Objective Morality MCP server over stdio.

The process speaks only the Model Context Protocol on stdout. Set
``OBJECTIVE_MORALITY_MCP_LOG_LEVEL`` to change the stderr log level; the default
is ``WARNING`` so a normal session is quiet.
"""

import logging
import os
import sys

from .server import create_server

_LOG_LEVELS = {
	"DEBUG": logging.DEBUG,
	"INFO": logging.INFO,
	"WARNING": logging.WARNING,
	"ERROR": logging.ERROR,
	"CRITICAL": logging.CRITICAL,
}


def main() -> None:
	"""Start the server on stdin/stdout and serve until the client disconnects."""
	level_name = os.environ.get("OBJECTIVE_MORALITY_MCP_LOG_LEVEL", "WARNING").upper()
	level = _LOG_LEVELS.get(level_name, logging.WARNING)
	logging.basicConfig(level=level, stream=sys.stderr)
	create_server().run(transport="stdio")


if __name__ == "__main__":
	main()
