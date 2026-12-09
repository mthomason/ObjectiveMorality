#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The canonical 0.8 registry: the classic eight plus the new traditions.

The classic registry remains the complete-context compatibility path for the
eight engines whose premises live in ``MoralContext``. The expanded registry
is the profile for the 0.8 comparison: every canonical engine, including the
traditions whose premises are supplied through an assessed case.
"""

from typing import Optional, Sequence

from .registry import DEFAULT_ENGINE_REGISTRY, EngineRegistration
from .runner import MoralEngineRunner
from .traditions.buddhist import BUDDHIST_CONTRACT, BuddhistEngine

BUDDHIST_REGISTRATION = EngineRegistration(
	BUDDHIST_CONTRACT,
	"morals.philosophy.traditions.buddhist:BuddhistEngine",
	BuddhistEngine,
)

EXPANDED_ENGINE_REGISTRY: tuple[EngineRegistration, ...] = (
	DEFAULT_ENGINE_REGISTRY + (BUDDHIST_REGISTRATION,)
)

EXPANDED_ENGINE_IDS: tuple[str, ...] = tuple(
	registration.contract.engine_id for registration in EXPANDED_ENGINE_REGISTRY
)
EXPANDED_DISPLAY_NAMES: tuple[str, ...] = tuple(
	registration.contract.display_name for registration in EXPANDED_ENGINE_REGISTRY
)


def expanded_engine_registrations() -> tuple[EngineRegistration, ...]:
	"""Return every canonical 0.8 registration in profile order."""
	return EXPANDED_ENGINE_REGISTRY


def expanded_runner(select: Optional[Sequence[str]] = None) -> MoralEngineRunner:
	"""Build a runner over the expanded canonical registry."""
	return MoralEngineRunner(registrations=EXPANDED_ENGINE_REGISTRY, select=select)


__all__ = [
	"BUDDHIST_REGISTRATION",
	"EXPANDED_DISPLAY_NAMES",
	"EXPANDED_ENGINE_IDS",
	"EXPANDED_ENGINE_REGISTRY",
	"expanded_engine_registrations",
	"expanded_runner",
]
