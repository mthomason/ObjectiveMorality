#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The typed premises each engine reads.

Each frozen dataclass names only the leaves one tradition actually consults.
The field order follows the engine's contract bindings. Collections are tuples
or read-only mappings so a caller cannot change a view after it is built.

These classes are deliberately simple. Validation happens where a view is
projected from a complete :class:`MoralContext`; a caller that constructs a
view directly is responsible for supplying values of the annotated types.
"""

from dataclasses import dataclass
from typing import Mapping

from .premises import (
	AgentType,
	DutyType,
	ImpactSubject,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	Vice,
	Virtue,
)


@dataclass(frozen=True, slots=True)
class KantianPremises:
	"""The two universalization questions the Kantian rule asks."""

	self_collapse: bool
	contradiction_in_will: bool


@dataclass(frozen=True, slots=True)
class UtilitarianPremises:
	"""The utility and horizon the utilitarian rule discounts."""

	net_utility: int
	time_horizon: TimeHorizon
	net_flourishing: int


@dataclass(frozen=True, slots=True)
class AristotelianPremises:
	"""The outcomes and character evidence Aristotle's rule weighs."""

	net_flourishing: int
	net_utility: int
	time_horizon: TimeHorizon
	stable: bool
	virtues: tuple[Virtue, ...]
	vices: tuple[Vice, ...]


@dataclass(frozen=True, slots=True)
class ContractualistPremises:
	"""The breach and trust change a reasonable person would reject."""

	breach: bool
	societal_trust_change: int


@dataclass(frozen=True, slots=True)
class RossianPremises:
	"""The duties and context Ross's weighing procedure uses."""

	duties_upheld: tuple[DutyType, ...]
	duties_violated: tuple[DutyType, ...]
	time_horizon: TimeHorizon
	agent_type: AgentType
	net_utility: int
	societal_trust_change: int
	relationships_affected: tuple[RelationshipType, ...]


@dataclass(frozen=True, slots=True)
class NietzscheanPremises:
	"""The power, life-affirmation, and character proxies Nietzsche's rule reads."""

	power_expression: int
	net_flourishing: int
	societal_trust_change: int
	stable: bool
	breach: bool
	virtues: tuple[Virtue, ...]
	vices: tuple[Vice, ...]


@dataclass(frozen=True, slots=True)
class CarePremises:
	"""The relational facts the ethics-of-care rule attends to."""

	action_description: str
	impact_type: tuple[RelationshipImpact, ...]
	relationships_affected: tuple[RelationshipType, ...]
	individual_impact: Mapping[ImpactSubject, int]
	net_flourishing: int


@dataclass(frozen=True, slots=True)
class RawlsianPremises:
	"""The one justice proxy the Rawlsian rule reads."""

	societal_trust_change: int


__all__ = [
	"AristotelianPremises",
	"CarePremises",
	"ContractualistPremises",
	"KantianPremises",
	"NietzscheanPremises",
	"RawlsianPremises",
	"RossianPremises",
	"UtilitarianPremises",
]
