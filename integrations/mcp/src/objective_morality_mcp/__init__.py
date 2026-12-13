#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A local, read-only MCP server for the Objective Morality ethics engine."""

from ._version import __version__
from .server import create_server

__all__ = ["__version__", "create_server"]
