#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The 0.8 canonical profile is the default registry.

The classic eight-engine registry is retired. ``DEFAULT_ENGINE_REGISTRY`` now
contains one implementation per tradition, and ``MoralEngineRunner()`` selects
it. This module keeps the 0.8 name for callers that used the first-pass
expanded profile; it introduces no second registry.
"""

from typing import Optional, Sequence

from .registry import DEFAULT_ENGINE_REGISTRY, EngineRegistration
from .runner import MoralEngineRunner

EXPANDED_ENGINE_REGISTRY: tuple[EngineRegistration, ...] = DEFAULT_ENGINE_REGISTRY

EXPANDED_ENGINE_IDS: tuple[str, ...] = tuple(
	registration.contract.engine_id for registration in EXPANDED_ENGINE_REGISTRY
)
EXPANDED_DISPLAY_NAMES: tuple[str, ...] = tuple(
	registration.contract.display_name for registration in EXPANDED_ENGINE_REGISTRY
)


def expanded_engine_registrations() -> tuple[EngineRegistration, ...]:
	"""Return the canonical registration descriptors in profile order."""
	return EXPANDED_ENGINE_REGISTRY


def expanded_runner(select: Optional[Sequence[str]] = None) -> MoralEngineRunner:
	"""Build a runner over the canonical registry, optionally selecting engines."""
	return MoralEngineRunner(select=select)


__all__ = [
	"EXPANDED_DISPLAY_NAMES",
	"EXPANDED_ENGINE_IDS",
	"EXPANDED_ENGINE_REGISTRY",
	"expanded_engine_registrations",
	"expanded_runner",
]
