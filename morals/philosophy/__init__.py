#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The coded philosophy: premises, verdicts, engines, and the runner."""

from .engine import EngineResult, MoralEngine
from .premises import (
	Agent,
	AgentType,
	Consequences,
	CooperativeOutcome,
	DutyAssessment,
	DutyType,
	ImpactSubject,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	TrustImpact,
	UniversalizedResult,
	Vice,
	Virtue,
)
from .runner import MoralEngineRunner
from .traditions import (
	AristotelianEngine,
	ContractualistEngine,
	EthicsOfCareEngine,
	EthicsOfCareEngineBasic,
	KantianEngine,
	NietzscheanEngine,
	RawlsianEngine,
	RossianEngine,
	UtilitarianEngine,
)
from .values import (
	AristotelianMoralValue,
	CareMoralValue,
	ContractualistMoralValue,
	KantianMoralValue,
	MoralValue,
	NietzscheanMoralValue,
	PhilosophicalMoralValue,
	RawlsianMoralValue,
	RossianMoralValue,
	UtilitarianMoralValue,
)

__all__ = [
	# Premises
	"Agent",
	"AgentType",
	"Consequences",
	"CooperativeOutcome",
	"DutyAssessment",
	"DutyType",
	"ImpactSubject",
	"MoralContext",
	"RelationshipImpact",
	"RelationshipType",
	"TimeHorizon",
	"TrustImpact",
	"UniversalizedResult",
	"Vice",
	"Virtue",
	# Verdicts
	"AristotelianMoralValue",
	"CareMoralValue",
	"ContractualistMoralValue",
	"KantianMoralValue",
	"MoralValue",
	"NietzscheanMoralValue",
	"PhilosophicalMoralValue",
	"RawlsianMoralValue",
	"RossianMoralValue",
	"UtilitarianMoralValue",
	# Engines and orchestration
	"AristotelianEngine",
	"ContractualistEngine",
	"EngineResult",
	"EthicsOfCareEngine",
	"EthicsOfCareEngineBasic",
	"KantianEngine",
	"MoralEngine",
	"MoralEngineRunner",
	"NietzscheanEngine",
	"RawlsianEngine",
	"RossianEngine",
	"UtilitarianEngine",
]
