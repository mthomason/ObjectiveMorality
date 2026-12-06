#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Adapters: serialization and the deterministic engine revision."""

from .revision import ENGINE_FILES, engine_revision
from .serialization import (
	JSONEncoder,
	MoralContextManager,
	context_from_json,
	context_to_json,
)

__all__ = [
	"ENGINE_FILES",
	"JSONEncoder",
	"MoralContextManager",
	"context_from_json",
	"context_to_json",
	"engine_revision",
]
