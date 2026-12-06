#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Objective Morality: a deterministic ethics engine with eight verdicts.

Import from the package root. The module layout under ``philosophy/``,
``application/``, and ``adapters/`` is internal and may change.
"""

from ._version import __version__
from .adapters.comparison import (
	COMPARISON_SCHEMA_VERSION,
	PremiseDiff,
	build_comparison_document,
	compare_premises,
)
from .adapters.results import (
	RESULT_SCHEMA_VERSION,
	build_result_document,
	verdict_summary,
)
from .adapters.schema import (
	INPUT_SCHEMA_VERSION,
	build_case_schema,
	build_case_template,
	validate_case,
)
from .adapters.serialization import (
	MoralContextManager,
	context_from_json,
	context_to_json,
)
from .application.guardrail import (
	POLICY_VERSION,
	AuditRecord,
	AuthorizationEvidence,
	AuthorizationStatus,
	ReleaseDecision,
	ReplayReport,
	build_audit_record,
	decide_release,
	replay_audit,
	replay_audit_file,
)
from .data.cases import bundled_case_names, load_bundled_case
from .philosophy import (
	Agent,
	AgentType,
	AristotelianEngine,
	AristotelianMoralValue,
	CareMoralValue,
	Consequences,
	ContractualistEngine,
	ContractualistMoralValue,
	CooperativeOutcome,
	DutyAssessment,
	DutyType,
	EngineResult,
	EthicsOfCareEngine,
	EthicsOfCareEngineBasic,
	ImpactSubject,
	KantianEngine,
	KantianMoralValue,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	NietzscheanEngine,
	NietzscheanMoralValue,
	PhilosophicalMoralValue,
	RawlsianEngine,
	RawlsianMoralValue,
	RelationshipImpact,
	RelationshipType,
	RossianEngine,
	RossianMoralValue,
	TimeHorizon,
	TrustImpact,
	UniversalizedResult,
	UtilitarianEngine,
	UtilitarianMoralValue,
	Vice,
	Virtue,
)

__all__ = [
	"__version__",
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
	# Serialization and structured results
	"MoralContextManager",
	"context_from_json",
	"context_to_json",
	"INPUT_SCHEMA_VERSION",
	"RESULT_SCHEMA_VERSION",
	"COMPARISON_SCHEMA_VERSION",
	"PremiseDiff",
	"build_case_schema",
	"build_case_template",
	"build_comparison_document",
	"build_result_document",
	"compare_premises",
	"validate_case",
	"verdict_summary",
	# Bundled case data
	"bundled_case_names",
	"load_bundled_case",
	# Provider policy and replay
	"POLICY_VERSION",
	"AuditRecord",
	"AuthorizationEvidence",
	"AuthorizationStatus",
	"ReplayReport",
	"ReleaseDecision",
	"build_audit_record",
	"decide_release",
	"replay_audit",
	"replay_audit_file",
]
