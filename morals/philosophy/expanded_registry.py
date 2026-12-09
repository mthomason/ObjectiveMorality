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
from .traditions.confucian import CONFUCIAN_CONTRACT, ConfucianEngine
from .traditions.kantian import CORRECTED_KANTIAN_CONTRACT, CorrectedKantianEngine
from .traditions.mohist import MOHIST_CONTRACT, MohistEngine
from .traditions.natural_law import NATURAL_LAW_CONTRACT, NaturalLawEngine
from .traditions.rawlsian import (
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	RawlsianJusticeAsFairnessEngine,
)
from .traditions.stoic import STOIC_CONTRACT, StoicEngine
from .traditions.ubuntu import UBUNTU_CONTRACT, UbuntuEngine

BUDDHIST_REGISTRATION = EngineRegistration(
	BUDDHIST_CONTRACT,
	"morals.philosophy.traditions.buddhist:BuddhistEngine",
	BuddhistEngine,
)

CONFUCIAN_REGISTRATION = EngineRegistration(
	CONFUCIAN_CONTRACT,
	"morals.philosophy.traditions.confucian:ConfucianEngine",
	ConfucianEngine,
)

CORRECTED_KANTIAN_REGISTRATION = EngineRegistration(
	CORRECTED_KANTIAN_CONTRACT,
	"morals.philosophy.traditions.kantian:CorrectedKantianEngine",
	CorrectedKantianEngine,
)

CORRECTED_RAWLSIAN_REGISTRATION = EngineRegistration(
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	"morals.philosophy.traditions.rawlsian:RawlsianJusticeAsFairnessEngine",
	RawlsianJusticeAsFairnessEngine,
)

MOHIST_REGISTRATION = EngineRegistration(
	MOHIST_CONTRACT,
	"morals.philosophy.traditions.mohist:MohistEngine",
	MohistEngine,
)

NATURAL_LAW_REGISTRATION = EngineRegistration(
	NATURAL_LAW_CONTRACT,
	"morals.philosophy.traditions.natural_law:NaturalLawEngine",
	NaturalLawEngine,
)

STOIC_REGISTRATION = EngineRegistration(
	STOIC_CONTRACT,
	"morals.philosophy.traditions.stoic:StoicEngine",
	StoicEngine,
)

UBUNTU_REGISTRATION = EngineRegistration(
	UBUNTU_CONTRACT,
	"morals.philosophy.traditions.ubuntu:UbuntuEngine",
	UbuntuEngine,
)


# The expanded profile keeps the classic order but binds the corrected Kantian
# rule in place of the v1 complete-context engine. The classic registry is
# unchanged so the complete-context path and the 0.7 fixture remain valid
# until the case migration replaces that path.
def _corrected_registration(registration: EngineRegistration) -> EngineRegistration:
	"""Return the corrected 0.8 rule for a classic slot, when one exists."""
	if registration.contract.engine_id == "kantian":
		return CORRECTED_KANTIAN_REGISTRATION
	if registration.contract.engine_id == "rawlsian":
		return CORRECTED_RAWLSIAN_REGISTRATION
	return registration


_CLASSIC_WITH_CORRECTED_RULES: tuple[EngineRegistration, ...] = tuple(
	_corrected_registration(registration) for registration in DEFAULT_ENGINE_REGISTRY
)

EXPANDED_ENGINE_REGISTRY: tuple[EngineRegistration, ...] = _CLASSIC_WITH_CORRECTED_RULES + (
	BUDDHIST_REGISTRATION,
	CONFUCIAN_REGISTRATION,
	MOHIST_REGISTRATION,
	NATURAL_LAW_REGISTRATION,
	STOIC_REGISTRATION,
	UBUNTU_REGISTRATION,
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
	"CONFUCIAN_REGISTRATION",
	"CORRECTED_KANTIAN_REGISTRATION",
	"CORRECTED_RAWLSIAN_REGISTRATION",
	"EXPANDED_DISPLAY_NAMES",
	"EXPANDED_ENGINE_IDS",
	"EXPANDED_ENGINE_REGISTRY",
	"MOHIST_REGISTRATION",
	"NATURAL_LAW_REGISTRATION",
	"STOIC_REGISTRATION",
	"UBUNTU_REGISTRATION",
	"expanded_engine_registrations",
	"expanded_runner",
]
