#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Typed premise views for the shared and legacy contracts.

The corrected 0.8 engines declare their own typed premise dataclasses in their
tradition modules. The views here serve the shared contracts retained for the
legacy complete-context path and for historical replay; ``CarePremises`` is also
the canonical Ethics of Care view because its contract is shared. Each frozen
dataclass names only the leaves that contract actually consults, in binding
order.

The annotations describe the validated form produced by
:meth:`EngineContract.premise_from_context`: tuples and read-only mappings,
checked against the premise definitions before the view is built. Direct
construction is a trusted, low-level interface for tests and custom callers.
It does not validate or deep-freeze; a list or mapping passed directly stays
mutable and aliased. Use the projection path whenever untrusted or shared
input must be validated and isolated.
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
	"""The relational facts the ethics-of-care rule attends to.

	The engine deliberately does not read the action text or a total
	flourishing score: care is particular, and a care-related word or a positive
	total is not evidence that a particular cared-for person was served.
	"""

	impact_type: tuple[RelationshipImpact, ...]
	relationships_affected: tuple[RelationshipType, ...]
	individual_impact: Mapping[ImpactSubject, int]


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
