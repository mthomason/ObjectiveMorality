#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generic, standard-library-only computation contracts for sufficiency analysis.

This package is independent of the philosophical engines, adapters, application
code, and CLI. It operates on classifiers over declared finite domains and does
not import ``morals.philosophy``, ``morals.adapters``, ``morals.application``, or
``morals.cli``. Engine integration lives in the adapter layer.

Reading order: ``types.py``, ``budget.py``, ``values.py``, ``validation.py``,
``domain.py``, ``classifier.py``, ``space.py``; the analysis modules build on
those. See ``README.md`` in this package.
"""

from .acquisition import (
	MAX_CORRELATED_SUPPORT,
	MAX_CUSTOM_PRIOR_SUPPORT,
	AcquisitionOutcome,
	AcquisitionResult,
	CorrelatedPrior,
	CostModel,
	ExpectedCostResult,
	FactorizedPrior,
	InvalidAcquisitionInput,
	PerLeafCostModel,
	Prior,
	UniformPrior,
	UnitCostModel,
	assignment_key,
	expected_cost_acquisition,
	information_gain,
	minimax_acquisition,
)
from .budget import (
	HARD_POOLS,
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	ResourceBudget,
)
from .classifier import (
	Classifier,
	FunctionClassifier,
	Verdict,
	constant_classifier,
	function_classifier,
)
from .domain import Constraint, DeclaredDomain
from .profile import (
	InvalidProfileInput,
	ProfileComponent,
	ProfileComponentResult,
	ProfileComponentStatus,
	ProfileReport,
	profile_determination,
)
from .proofs import (
	Atom,
	Eligibility,
	FunctionSymbolicRunner,
	IntegerRegion,
	IntegerRegionKind,
	InvalidProofInput,
	ProofStatus,
	SymbolicConstraint,
	SymbolicFork,
	SymbolicLiteral,
	SymbolicRelation,
	SymbolicRunner,
	SymbolicWitness,
	SymInt,
	ThresholdProof,
	UnsupportedSymbolicOperation,
	prove_threshold,
)
from .reasons import (
	AssessmentNotSufficient,
	CaseHasNoVerdict,
	FoilReason,
	FoilReport,
	InvalidReasonInput,
	PermissiveResult,
	PermissiveValue,
	Reason,
	ReasonSet,
	TargetMismatch,
	UnreachableFoil,
	compatible_completions,
	established_reasons,
	foil_reasons,
	permissive_single_leaf,
	point_reasons,
)
from .relevance import Relevance, RelevanceReport, relevance
from .space import Scan, scan
from .types import (
	AcquisitionStatus,
	ClaimStrength,
	Determination,
	DomainStrategy,
	EvaluationStatus,
	FoilExclusionStatus,
	FoilReachabilityStatus,
	MinimalityStatus,
	PermissiveValueStatus,
	ProfileStatus,
	ReasonEstablishment,
	ReasonMode,
	ReasonScope,
	RelevanceStatus,
	ScanStatus,
	SuccessSemantics,
	SufficiencyKind,
)
from .validation import (
	InconsistentConstraint,
	InconsistentDomain,
	InvalidConstraint,
	InvalidDomain,
	validate_classifier,
	validate_constraint,
	validate_domain,
)
from .values import (
	MAX_NESTING_DEPTH,
	StructuralValidator,
	UnsupportedValue,
	ValueValidator,
	freeze_assignment,
	freeze_value,
	value_key,
)

__all__ = [
	# Enumerated statuses
	"AcquisitionStatus",
	"ClaimStrength",
	"Determination",
	"DomainStrategy",
	"EvaluationStatus",
	"FoilExclusionStatus",
	"FoilReachabilityStatus",
	"MinimalityStatus",
	"PermissiveValueStatus",
	"ProfileStatus",
	"ReasonEstablishment",
	"ReasonMode",
	"ReasonScope",
	"RelevanceStatus",
	"ScanStatus",
	"SuccessSemantics",
	"SufficiencyKind",
	# Budgets
	"BudgetExhausted",
	"BudgetLedger",
	"BudgetPool",
	"BudgetUsage",
	"HARD_POOLS",
	"ResourceBudget",
	# Values and validation
	"MAX_NESTING_DEPTH",
	"StructuralValidator",
	"UnsupportedValue",
	"ValueValidator",
	"freeze_assignment",
	"freeze_value",
	"value_key",
	"InconsistentConstraint",
	"InconsistentDomain",
	"InvalidConstraint",
	"InvalidDomain",
	"validate_classifier",
	"validate_constraint",
	"validate_domain",
	# Domains and constraints
	"Constraint",
	"DeclaredDomain",
	# Classifiers and outcomes
	"Classifier",
	"FunctionClassifier",
	"Verdict",
	"constant_classifier",
	"function_classifier",
	# Enumeration
	"Scan",
	"scan",
	# Symbolic proofs
	"Atom",
	"Eligibility",
	"FunctionSymbolicRunner",
	"IntegerRegion",
	"IntegerRegionKind",
	"InvalidProofInput",
	"ProofStatus",
	"SymbolicConstraint",
	"SymbolicFork",
	"SymbolicLiteral",
	"SymbolicRelation",
	"SymbolicRunner",
	"SymbolicWitness",
	"SymInt",
	"ThresholdProof",
	"UnsupportedSymbolicOperation",
	"prove_threshold",
	# Profile determination
	"InvalidProfileInput",
	"ProfileComponent",
	"ProfileComponentResult",
	"ProfileComponentStatus",
	"ProfileReport",
	"profile_determination",
	# Acquisition
	"MAX_CORRELATED_SUPPORT",
	"MAX_CUSTOM_PRIOR_SUPPORT",
	"AcquisitionOutcome",
	"AcquisitionResult",
	"CorrelatedPrior",
	"CostModel",
	"ExpectedCostResult",
	"FactorizedPrior",
	"InvalidAcquisitionInput",
	"PerLeafCostModel",
	"Prior",
	"UniformPrior",
	"UnitCostModel",
	"assignment_key",
	"expected_cost_acquisition",
	"information_gain",
	"minimax_acquisition",
	# Relevance
	"Relevance",
	"RelevanceReport",
	"relevance",
	# Reasons
	"AssessmentNotSufficient",
	"CaseHasNoVerdict",
	"FoilReason",
	"FoilReport",
	"InvalidReasonInput",
	"PermissiveResult",
	"PermissiveValue",
	"Reason",
	"ReasonSet",
	"TargetMismatch",
	"UnreachableFoil",
	"compatible_completions",
	"established_reasons",
	"foil_reasons",
	"permissive_single_leaf",
	"point_reasons",
]
