#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Public typed sufficiency analysis and immutable result records.

This module turns the internal finite-analysis, explanation, acquisition,
symbolic, and profile layers into one caller-facing operation. It is the only
adapter that orchestrates all of them on one cumulative ``BudgetLedger``. It
contains no philosophical rule.

**One operation, one ledger.** Every construction, scan, relevance examination,
reason search, permissive examination, acquisition search, symbolic proof, and
profile determination in one :func:`analyze_sufficiency` call charges the same
ledger. A caller may supply that ledger explicitly. If any charge terminates it,
the operation records the originating termination, preserves the evidence
already obtained, and performs no later expensive section. A soft termination
may produce a complete truthful report with incomplete sections; a hard
termination produces a preserved partial report. A ledger that was already
terminated before the call raises, matching the lower-level APIs.

**Separate kinds of evidence.** The result keeps the finite scan, relevance,
established and hypothetical reason families, foil report, permissive sets,
minimax acquisition, explicit-model expected cost, symbolic proofs, and profile
determination as separate typed sections. No section is upgraded into another:
a symbolic proof does not make an unsupported finite analysis determined, a
compatible completion is never an established reason, and a profile report is
never a consensus or aggregate verdict.

**Acquisition affordability.** Before minimax or expected-cost acquisition the
orchestrator computes the acquisition state-space upper bound without charging
or terminating the ledger. If the bound exceeds the remaining ``states``
budget, that section is reported as conservatively not attempted with the
required and remaining counts. This is an affordability decision, not a proof
that acquisition is mathematically impossible.

The corresponding versioned JSON document is built by
:mod:`morals.adapters.sufficiency_document`. That module serializes these
records and never evaluates or charges.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from enum import Enum
from types import MappingProxyType
from typing import FrozenSet, Optional, Tuple

from ..computation import (
	AcquisitionResult,
	AssessmentNotSufficient,
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	CaseHasNoVerdict,
	Constraint,
	CorrelatedPrior,
	CostModel,
	DeclaredDomain,
	Determination,
	DomainStrategy,
	Eligibility,
	ExpectedCostResult,
	FactorizedPrior,
	FoilReport,
	IntegerRegion,
	PerLeafCostModel,
	PermissiveResult,
	Prior,
	ProfileReport,
	ProofStatus,
	ReasonMode,
	ReasonSet,
	RelevanceReport,
	ResourceBudget,
	Scan,
	SuccessSemantics,
	SymbolicConstraint,
	ThresholdProof,
	UniformPrior,
	UnitCostModel,
	UnreachableFoil,
	acquisition_state_bound,
	compatible_completions,
	established_reasons,
	expected_cost_acquisition,
	foil_reasons,
	freeze_value,
	minimax_acquisition,
	permissive_single_leaf,
	point_reasons,
	validate_prior_and_cost,
)
from ..computation.acquisition import _ModelSnapshot
from ..philosophy.assessment import AssessedCase, AssessmentKind
from ..philosophy.contracts import (
	EngineContract,
	IntegerRange,
	IntegerType,
	PremiseDefinition,
	ValueSet,
)
from ..philosophy.registry import (
	EngineRegistration,
	EngineSelectionError,
	default_engine_registrations,
)
from ..philosophy.runner import MoralEngineRunner
from ..philosophy.values import JudgmentStatus, PhilosophicalMoralValue
from .analysis_revision import analysis_revision
from .declared_domains import (
	FiniteDomainDeclaration,
	FiniteDomainSource,
)
from .engine_adapter import (
	EngineAnalysis,
	EngineAnalysisStatus,
	build_engine_analysis,
	prove_engine_threshold,
	resolve_symbolic_eligibility,
)
from .explanations import BackgroundResolution, BackgroundStatus, resolve_background_domain
from .profile import ProfileAnalysis, build_profile_analysis
from .selection import revision_metadata


class AcquisitionSectionStatus(str, Enum):
	"""Whether the minimax acquisition section was examined."""

	ANALYSED = "analysed"
	NOT_ATTEMPTED = "not_attempted"
	UNAVAILABLE = "unavailable"
	NOT_APPLICABLE = "not_applicable"


class TerminationKind(str, Enum):
	"""How the shared ledger terminated during an analysis call."""

	SOFT = "soft"
	HARD = "hard"


@dataclass(frozen=True)
class EngineSelection:
	"""The frozen identity of one selected engine."""

	engine_id: str
	display_name: str
	contract_version: str
	implementation_id: str
	canonical: bool
	revision_covered: bool

	def __post_init__(self) -> None:
		for name in (
			"engine_id",
			"display_name",
			"contract_version",
			"implementation_id",
		):
			value = getattr(self, name)
			if not isinstance(value, str) or not value:
				raise ValueError(f"{name} must be a non-empty string")
		if not isinstance(self.canonical, bool):
			raise TypeError("canonical must be a boolean")
		if not isinstance(self.revision_covered, bool):
			raise TypeError("revision_covered must be a boolean")
		if self.revision_covered and not self.canonical:
			raise ValueError("a revision-covered engine must be canonical")


@dataclass(frozen=True)
class DomainDeclaration:
	"""The provenance of one explicit finite declaration or research preset.

	An explicit declaration's values are recorded in ``values``. A research
	preset, or any source that is not a ``FiniteDomainDeclaration``, is recorded
	by its declared sizes and any leaves whose size is not known without
	enumeration. Values are never materialized for a preset.
	"""

	engine_id: str
	strategy: DomainStrategy
	note: str
	leaves: Tuple[str, ...]
	order_sensitive: FrozenSet[str]
	values: Optional[Mapping[str, Tuple[object, ...]]] = None
	sizes: Optional[Mapping[str, int]] = None
	unknown_sizes: Tuple[str, ...] = ()

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise ValueError("engine_id must be a non-empty string")
		if not isinstance(self.strategy, DomainStrategy):
			raise TypeError("strategy must be a DomainStrategy")
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")
		leaves = tuple(self.leaves)
		if not leaves or any(not isinstance(leaf, str) or not leaf for leaf in leaves):
			raise ValueError("leaves must be a non-empty tuple of premise keys")
		if len(set(leaves)) != len(leaves):
			raise ValueError("leaves must be unique")
		if not isinstance(self.order_sensitive, frozenset):
			raise TypeError("order_sensitive must be a frozenset")
		for leaf in self.order_sensitive:
			if leaf not in leaves:
				raise ValueError(f"{leaf}: order-sensitive leaf is not declared")
		if self.values is not None and self.sizes is not None:
			raise ValueError("a declaration has values or sizes, not both")
		if self.values is None and self.sizes is None:
			raise ValueError("a declaration needs values or sizes")
		if self.values is not None:
			if not isinstance(self.values, Mapping):
				raise TypeError("values must be a mapping or None")
			copied: dict[str, Tuple[object, ...]] = {}
			for leaf, leaf_values in self.values.items():
				if leaf not in leaves:
					raise ValueError(f"{leaf}: value leaf is not declared")
				if not isinstance(leaf_values, tuple):
					raise TypeError(f"{leaf}: declared values must be a tuple")
				copied[leaf] = tuple(freeze_value(value) for value in leaf_values)
			for leaf in leaves:
				if leaf not in copied:
					raise ValueError(f"{leaf}: every declared leaf needs values")
			object.__setattr__(self, "values", MappingProxyType(copied))
		if self.sizes is not None:
			if not isinstance(self.sizes, Mapping):
				raise TypeError("sizes must be a mapping or None")
			copied_sizes: dict[str, int] = {}
			for leaf, size in self.sizes.items():
				if leaf not in leaves:
					raise ValueError(f"{leaf}: size leaf is not declared")
				if isinstance(size, bool) or not isinstance(size, int) or size < 0:
					raise ValueError(f"{leaf}: size must be a non-negative integer")
				copied_sizes[leaf] = size
			object.__setattr__(self, "sizes", MappingProxyType(copied_sizes))
		unknown = tuple(self.unknown_sizes)
		if any(not isinstance(leaf, str) or not leaf for leaf in unknown):
			raise ValueError("unknown_sizes must contain premise keys")
		if len(set(unknown)) != len(unknown):
			raise ValueError("unknown_sizes must be unique")
		for leaf in unknown:
			if leaf not in leaves:
				raise ValueError(f"{leaf}: unknown-size leaf is not declared")
			if self.sizes is not None and leaf in self.sizes:
				raise ValueError(f"{leaf}: a leaf cannot have both a known and unknown size")
		if self.values is not None and unknown:
			raise ValueError("an explicit declaration records values, not unknown sizes")
		covered = set(self.values or {}) | set(self.sizes or {}) | set(unknown)
		if covered != set(leaves):
			raise ValueError("declaration values, sizes, and unknown sizes must cover every leaf")
		object.__setattr__(self, "leaves", leaves)
		object.__setattr__(self, "order_sensitive", frozenset(self.order_sensitive))
		object.__setattr__(self, "unknown_sizes", unknown)


@dataclass(frozen=True)
class AcquisitionPreflight:
	"""A conservative acquisition affordability decision.

	``remaining_states`` is the ledger's remaining ``states`` budget at the
	decision point. The record is present only when the bound exceeded that
	remainder and the section was not attempted. The note states that the bound
	is conservative, not an impossibility proof.
	"""

	required_states: int
	remaining_states: Optional[int]
	note: str

	def __post_init__(self) -> None:
		if isinstance(self.required_states, bool) or not isinstance(self.required_states, int):
			raise TypeError("required_states must be an integer")
		if self.required_states < 1:
			raise ValueError("required_states must be positive")
		if self.remaining_states is not None:
			if (
				isinstance(self.remaining_states, bool)
				or not isinstance(self.remaining_states, int)
				or self.remaining_states < 0
			):
				raise ValueError("remaining_states must be a non-negative integer or None")
			if self.remaining_states >= self.required_states:
				raise ValueError("a not-attempted preflight must exceed the remaining states")
		if not isinstance(self.note, str) or not self.note:
			raise ValueError("a preflight record needs a note")


@dataclass(frozen=True)
class ModelIdentity:
	"""The explicit prior and cost-model identity used for expected cost."""

	prior_implementation: str
	cost_implementation: str
	note: str

	def __post_init__(self) -> None:
		for name in ("prior_implementation", "cost_implementation", "note"):
			value = getattr(self, name)
			if not isinstance(value, str) or not value:
				raise ValueError(f"{name} must be a non-empty string")


@dataclass(frozen=True)
class EngineFiniteAnalysis:
	"""A public projection of one engine's finite analysis.

	This record deliberately omits the internal classifier, validator, mutable
	analysis ledger, and ``run_scan``/``run_relevance`` methods. It is evidence,
	not a handle that can perform more work. ``domain`` is the determination
	domain, not the explanation background.
	"""

	contract: EngineContract
	status: EngineAnalysisStatus
	budget_usage: BudgetUsage
	domain: Optional[DeclaredDomain] = None
	constraint: Optional[Constraint] = None
	reason: Optional[str] = None
	leaf: Optional[str] = None
	remedy: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.contract, EngineContract):
			raise TypeError("contract must be an EngineContract")
		if not isinstance(self.status, EngineAnalysisStatus):
			raise TypeError("status must be an EngineAnalysisStatus")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if self.status is EngineAnalysisStatus.SUPPORTED:
			if not isinstance(self.domain, DeclaredDomain):
				raise TypeError("a supported finite analysis needs a DeclaredDomain")
			if not isinstance(self.constraint, Constraint):
				raise TypeError("a supported finite analysis needs a Constraint")
			if self.reason is not None or self.leaf is not None or self.remedy is not None:
				raise ValueError("a supported finite analysis cannot carry an unavailable reason")
		else:
			if self.domain is not None or self.constraint is not None:
				raise ValueError(
					"an unavailable finite analysis cannot carry a domain or constraint"
				)
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("an unavailable finite analysis needs a reason")
			if not isinstance(self.leaf, str) or not self.leaf:
				raise ValueError("an unavailable finite analysis needs a leaf")
			if self.status is EngineAnalysisStatus.UNSUPPORTED:
				if not isinstance(self.remedy, str) or not self.remedy:
					raise ValueError("an unsupported finite analysis needs a remedy")
			elif self.remedy is not None:
				raise ValueError("an inconsistent finite analysis has no remedy")

	@property
	def engine_id(self) -> str:
		return str(self.contract.engine_id)


@dataclass(frozen=True)
class EngineSufficiency:
	"""The complete retained sufficiency evidence for one engine."""

	finite_analysis: EngineFiniteAnalysis
	acquisition_status: AcquisitionSectionStatus
	budget_usage: BudgetUsage
	scan: Optional[Scan] = None
	relevance: Optional[RelevanceReport] = None
	reasons: Tuple[ReasonSet, ...] = ()
	foil: Optional[FoilReport] = None
	foil_note: Optional[str] = None
	permissive: Tuple[PermissiveResult, ...] = ()
	acquisition: Optional[AcquisitionResult] = None
	acquisition_preflight: Optional[AcquisitionPreflight] = None
	acquisition_note: Optional[str] = None
	expected_cost: Optional[ExpectedCostResult] = None
	expected_cost_preflight: Optional[AcquisitionPreflight] = None
	expected_cost_model: Optional[ModelIdentity] = None
	expected_cost_note: Optional[str] = None
	symbolic: Tuple[ThresholdProof, ...] = ()
	reason_target: Optional[str] = None
	reason_note: Optional[str] = None
	symbolic_note: Optional[str] = None
	permissive_note: Optional[str] = None
	reasons_requested: bool = False
	foil_requested: bool = False
	permissive_requested: bool = False
	notes: Tuple[str, ...] = ()

	def __post_init__(self) -> None:
		if not isinstance(self.finite_analysis, EngineFiniteAnalysis):
			raise TypeError("finite_analysis must be an EngineFiniteAnalysis")
		if not isinstance(self.acquisition_status, AcquisitionSectionStatus):
			raise TypeError("acquisition_status must be an AcquisitionSectionStatus")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if self.scan is not None:
			if not isinstance(self.scan, Scan):
				raise TypeError("scan must be a Scan or None")
			if self.finite_analysis.status is not EngineAnalysisStatus.SUPPORTED:
				raise ValueError("only a supported finite analysis can carry a scan")
		if self.relevance is not None:
			if not isinstance(self.relevance, RelevanceReport):
				raise TypeError("relevance must be a RelevanceReport or None")
			if self.scan is None:
				raise ValueError("relevance evidence needs a finite scan")
		if not isinstance(self.reasons, tuple) or any(
			not isinstance(reason, ReasonSet) for reason in self.reasons
		):
			raise TypeError("reasons must be a tuple of ReasonSet records")
		for reason in self.reasons:
			if self.reason_target is None:
				raise ValueError("a reason family needs a reason target")
			if reason.target != self.reason_target:
				raise ValueError("every reason family must share the reason target")
			if self.finite_analysis.status is not EngineAnalysisStatus.SUPPORTED:
				raise ValueError("a finite reason family needs a supported finite analysis")
		if self.foil is not None and not isinstance(self.foil, FoilReport):
			raise TypeError("foil must be a FoilReport or None")
		if self.foil is not None:
			if self.finite_analysis.status is not EngineAnalysisStatus.SUPPORTED:
				raise ValueError("foil evidence needs a supported finite analysis")
			if (
				self.reason_target is not None
				and self.foil.target is not None
				and self.foil.target != self.reason_target
			):
				raise ValueError("foil and reason families must share the reason target")
		for name in ("foil_note", "acquisition_note", "expected_cost_note"):
			value = getattr(self, name)
			if value is not None and (not isinstance(value, str) or not value):
				raise ValueError(f"{name} must be a non-empty string or None")
		if not isinstance(self.permissive, tuple) or any(
			not isinstance(result, PermissiveResult) for result in self.permissive
		):
			raise TypeError("permissive must be a tuple of PermissiveResult records")
		permissive_leaves = tuple(result.leaf for result in self.permissive)
		if len(set(permissive_leaves)) != len(permissive_leaves):
			raise ValueError("permissive results must name distinct leaves")
		if self.permissive and self.finite_analysis.status is not EngineAnalysisStatus.SUPPORTED:
			raise ValueError("permissive sets need a supported finite analysis")
		contract_leaves = {
			binding.definition.key for binding in self.finite_analysis.contract.bindings
		}
		for leaf in permissive_leaves:
			if leaf not in contract_leaves:
				raise ValueError(f"{leaf}: a permissive result names an unbound leaf")
		if self.acquisition is not None and not isinstance(self.acquisition, AcquisitionResult):
			raise TypeError("acquisition must be an AcquisitionResult or None")
		if (
			self.acquisition is not None
			and self.finite_analysis.status is not EngineAnalysisStatus.SUPPORTED
		):
			raise ValueError("acquisition needs a supported finite analysis")
		if self.acquisition_preflight is not None and not isinstance(
			self.acquisition_preflight, AcquisitionPreflight
		):
			raise TypeError("acquisition_preflight must be an AcquisitionPreflight or None")
		if self.expected_cost is not None and not isinstance(
			self.expected_cost, ExpectedCostResult
		):
			raise TypeError("expected_cost must be an ExpectedCostResult or None")
		if (
			self.expected_cost is not None
			and self.finite_analysis.status is not EngineAnalysisStatus.SUPPORTED
		):
			raise ValueError("expected cost needs a supported finite analysis")
		if self.expected_cost_preflight is not None and not isinstance(
			self.expected_cost_preflight, AcquisitionPreflight
		):
			raise TypeError("expected_cost_preflight must be an AcquisitionPreflight or None")
		if self.expected_cost_model is not None and not isinstance(
			self.expected_cost_model, ModelIdentity
		):
			raise TypeError("expected_cost_model must be a ModelIdentity or None")
		if self.acquisition_status is AcquisitionSectionStatus.ANALYSED:
			if self.acquisition is None:
				raise ValueError("an analysed acquisition section needs a result")
			if self.acquisition_preflight is not None:
				raise ValueError("an analysed acquisition section has no preflight skip")
		elif self.acquisition is not None:
			raise ValueError("a non-analysed acquisition section cannot carry a result")
		if self.acquisition_status is AcquisitionSectionStatus.NOT_ATTEMPTED:
			if self.acquisition_preflight is None:
				raise ValueError("a not-attempted section needs its preflight record")
		elif self.acquisition_preflight is not None:
			raise ValueError("only a not-attempted acquisition section has a preflight record")
		if self.acquisition_status in (
			AcquisitionSectionStatus.UNAVAILABLE,
			AcquisitionSectionStatus.NOT_APPLICABLE,
		):
			if not self.acquisition_note:
				raise ValueError("an unavailable acquisition section needs a note")
		if self.expected_cost is not None and self.expected_cost_preflight is not None:
			raise ValueError("an expected-cost result cannot also be a preflight skip")
		if self.expected_cost_preflight is not None and self.expected_cost is not None:
			raise ValueError("an expected-cost preflight skip cannot carry a result")
		if self.expected_cost is not None and self.expected_cost_model is None:
			raise ValueError("an expected-cost result needs its model identity")
		if self.expected_cost_model is not None and self.expected_cost is None:
			if self.expected_cost_preflight is None and not self.expected_cost_note:
				raise ValueError("a model identity needs a result, preflight, or note")
		if not isinstance(self.symbolic, tuple) or any(
			not isinstance(proof, ThresholdProof) for proof in self.symbolic
		):
			raise TypeError("symbolic must be a tuple of ThresholdProof records")
		for proof in self.symbolic:
			if proof.engine_id != self.finite_analysis.engine_id:
				raise ValueError("a symbolic proof must name the engine it belongs to")
		for name in ("reason_target", "reason_note", "symbolic_note", "permissive_note"):
			value = getattr(self, name)
			if value is not None and (not isinstance(value, str) or not value):
				raise ValueError(f"{name} must be a non-empty string or None")
		for name in ("reasons_requested", "foil_requested", "permissive_requested"):
			if not isinstance(getattr(self, name), bool):
				raise TypeError(f"{name} must be a boolean")
		if self.foil_requested and not self.reasons_requested:
			raise ValueError("foil requires the reason request")
		notes = tuple(self.notes)
		if any(not isinstance(note, str) or not note for note in notes):
			raise ValueError("notes must be non-empty strings")
		object.__setattr__(self, "notes", notes)

	@property
	def engine_id(self) -> str:
		return self.finite_analysis.engine_id

	def _finite_scope_can_be_certified_symbolically(self) -> bool:
		"""Whether missing finite evidence is only a missing finite bound.

		A complete symbolic proof may certify a verdict when the finite analysis
		is unsupported because the applicable domain is unbounded. It may not
		certify a verdict when the requested finite domain is inconsistent with
		the assessment: an exact value outside the declaration, an empty
		intersection, or any other unavailable finite scope. The unsupported
		reason names an enumerated finite domain only in the unbounded case.
		"""
		if self.finite_analysis.status is EngineAnalysisStatus.SUPPORTED:
			return True
		if self.finite_analysis.status is not EngineAnalysisStatus.UNSUPPORTED:
			return False
		reason = self.finite_analysis.reason
		# The current audited fragments place an unbounded symbolic leaf after
		# their finite leaves, so a later binding cannot conceal a conflicting
		# declaration. A future fragment that changes that order must revisit
		# this predicate or collect every leaf conflict before certifying.
		return reason is not None and "has no enumerated finite domain in M2" in reason

	def unconditionally_determined(self) -> bool:
		"""Return whether this engine is unconditionally determined.

		A finite exhaustive scan with one verdict and no failures satisfies the
		question. So does a complete ``PROVEN`` symbolic proof that carries no
		narrowing claim constraint when the finite analysis is supported or is
		unsupported only because the applicable domain is unbounded. A proof over
		a narrower claim constraint, an inconsistent finite scope, or an exact
		assessment outside the declared finite domain cannot certify the requested
		scope.

		When finite evidence names a sole witnessed verdict, a complete proof for
		a different target is treated as conflicting evidence and does not
		satisfy strict determination.
		"""
		scan = self.scan
		finite_target: Optional[str] = None
		if scan is not None and scan.determination is Determination.UNCONDITIONAL:
			finite_target = next(iter(scan.witnessed))
			for proof in self.symbolic:
				if (
					proof.proved
					and proof.complete
					and proof.constraint is None
					and proof.target != finite_target
				):
					return False
			return True
		if scan is not None and len(scan.witnessed) == 1:
			finite_target = next(iter(scan.witnessed))
		if not self._finite_scope_can_be_certified_symbolically():
			return False
		for proof in self.symbolic:
			if not proof.proved or not proof.complete or proof.constraint is not None:
				continue
			if finite_target is not None and proof.target != finite_target:
				return False
			return True
		return False

	def established_verdict_name(self) -> Optional[str]:
		"""Return the computationally established verdict member name, if any.

		This is the unique outcome the finite scan or a complete unnarrowed
		symbolic proof establishes. It is not itself a claim of philosophical
		determination: ``NOT_ASSESSED`` is a real established outcome whose
		judgment status is insufficient information.
		"""
		if not self.unconditionally_determined():
			return None
		scan = self.scan
		if scan is not None and scan.determination is Determination.UNCONDITIONAL:
			return next(iter(scan.witnessed))
		for proof in self.symbolic:
			if proof.proved and proof.complete and proof.constraint is None:
				return proof.target
		return None

	def established_verdict(self) -> Optional[PhilosophicalMoralValue]:
		"""Return the established verdict member, or None when none is established."""
		name = self.established_verdict_name()
		if name is None:
			return None
		verdict_type = self.finite_analysis.contract.verdict_type
		try:
			return verdict_type[name]
		except KeyError:
			raise ValueError(
				f"Established verdict {name!r} is not a member of "
				f"{verdict_type.__name__} for {self.engine_id!r}"
			) from None

	def judgment_status(self) -> Optional[JudgmentStatus]:
		"""Return the established outcome's judgment status, or None."""
		verdict = self.established_verdict()
		if verdict is None:
			return None
		return verdict.judgment_status()

	def determinate_judgment(self) -> bool:
		"""Return whether the established outcome is a determinate moral judgment.

		A finite proof that an engine invariably returns ``NOT_ASSESSED`` proves
		the computational outcome, not a determinate philosophical judgment.
		"""
		return self.judgment_status() is JudgmentStatus.DETERMINATE


@dataclass(frozen=True)
class SufficiencyAnalysis:
	"""One complete or honestly partial sufficiency analysis."""

	action: str
	case: AssessedCase
	engine_ids: Tuple[str, ...]
	selection: Tuple[EngineSelection, ...]
	engines: Tuple[EngineSufficiency, ...]
	not_examined_engine_ids: Tuple[str, ...]
	profile: Optional[ProfileReport]
	budget: ResourceBudget
	budget_usage: BudgetUsage
	terminated: bool
	termination_kind: Optional[TerminationKind]
	termination_reason: Optional[str]
	engine_revision: str
	analysis_revision: str
	domain_declarations: Tuple[DomainDeclaration, ...] = ()
	notes: Tuple[str, ...] = ()

	def __post_init__(self) -> None:
		if not isinstance(self.action, str):
			raise TypeError("action must be a string")
		if not isinstance(self.case, AssessedCase):
			raise TypeError("case must be an AssessedCase")
		ids = tuple(self.engine_ids)
		if not ids or any(not isinstance(engine_id, str) or not engine_id for engine_id in ids):
			raise ValueError("engine_ids must be a non-empty tuple of engine IDs")
		if len(set(ids)) != len(ids):
			raise ValueError("engine_ids must be unique")
		if not isinstance(self.selection, tuple) or len(self.selection) != len(ids):
			raise ValueError("selection must contain one identity per selected engine")
		for item in self.selection:
			if not isinstance(item, EngineSelection):
				raise TypeError("selection must contain EngineSelection records")
		if tuple(item.engine_id for item in self.selection) != ids:
			raise ValueError("selection must follow the selected engine order")
		if not isinstance(self.engines, tuple):
			raise TypeError("engines must be a tuple")
		examined: list[str] = []
		for engine in self.engines:
			if not isinstance(engine, EngineSufficiency):
				raise TypeError("engines must contain EngineSufficiency records")
			if engine.engine_id not in ids:
				raise ValueError(f"examined engine {engine.engine_id!r} was not selected")
			examined.append(engine.engine_id)
		if len(set(examined)) != len(examined):
			raise ValueError("examined engine IDs must be unique")
		expected_order = [engine_id for engine_id in ids if engine_id in set(examined)]
		if examined != expected_order:
			raise ValueError("engines must preserve the selected engine order")
		not_examined = tuple(self.not_examined_engine_ids)
		if not_examined != tuple(engine_id for engine_id in ids if engine_id not in set(examined)):
			raise ValueError("not_examined_engine_ids must be the unexamined selected engines")
		if self.profile is not None:
			if not isinstance(self.profile, ProfileReport):
				raise TypeError("profile must be a ProfileReport or None")
			if len(ids) < 2:
				raise ValueError("a profile report needs more than one selected engine")
			if set(examined) != set(ids):
				raise ValueError("a profile report needs every selected engine's record")
			if tuple(self.profile.engines) != ids:
				raise ValueError("the profile report must follow the selected engine order")
		if not isinstance(self.budget, ResourceBudget):
			raise TypeError("budget must be a ResourceBudget")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if not isinstance(self.terminated, bool):
			raise TypeError("terminated must be a boolean")
		if self.terminated:
			if not isinstance(self.termination_kind, TerminationKind):
				raise ValueError("a terminated analysis needs a termination kind")
			if not isinstance(self.termination_reason, str) or not self.termination_reason:
				raise ValueError("a terminated analysis needs a termination reason")
		else:
			if self.termination_kind is not None or self.termination_reason is not None:
				raise ValueError("a non-terminated analysis cannot carry a termination record")
		for name, value in (
			("engine_revision", self.engine_revision),
			("analysis_revision", self.analysis_revision),
		):
			if (
				not isinstance(value, str)
				or len(value) != 64
				or any(character not in "0123456789abcdef" for character in value)
			):
				raise ValueError(f"{name} must be a 64-character lowercase hex digest")
		if not isinstance(self.domain_declarations, tuple):
			raise TypeError("domain_declarations must be a tuple")
		declared_ids: list[str] = []
		for declaration in self.domain_declarations:
			if not isinstance(declaration, DomainDeclaration):
				raise TypeError("domain_declarations must contain DomainDeclaration records")
			if declaration.engine_id not in ids:
				raise ValueError("a declaration names an unselected engine")
			declared_ids.append(declaration.engine_id)
		if len(set(declared_ids)) != len(declared_ids):
			raise ValueError("domain_declarations must name distinct engines")
		notes = tuple(self.notes)
		if any(not isinstance(note, str) or not note for note in notes):
			raise ValueError("notes must be non-empty strings")
		object.__setattr__(self, "engine_ids", ids)
		object.__setattr__(self, "not_examined_engine_ids", not_examined)
		object.__setattr__(self, "notes", notes)

	@property
	def engine(self) -> Tuple[EngineSufficiency, ...]:
		"""Alias for ``engines`` to make iteration read naturally."""
		return self.engines

	def engine_record(self, engine_id: str) -> EngineSufficiency:
		"""Return one examined engine record, or raise ``KeyError``."""
		for record in self.engines:
			if record.engine_id == engine_id:
				return record
		raise KeyError(engine_id)

	@property
	def undetermined_engine_ids(self) -> Tuple[str, ...]:
		"""Return selected engines whose strict determination is unmet."""
		records = {record.engine_id: record for record in self.engines}
		return tuple(
			engine_id
			for engine_id in self.engine_ids
			if engine_id not in records or not records[engine_id].unconditionally_determined()
		)

	@property
	def strictly_determined(self) -> bool:
		"""Return whether every selected engine is unconditionally determined."""
		return not self.undetermined_engine_ids

	@property
	def determinate_judgment_engine_ids(self) -> Tuple[str, ...]:
		"""Return selected engines whose established outcome is a determinate judgment."""
		records = {record.engine_id: record for record in self.engines}
		return tuple(
			engine_id
			for engine_id in self.engine_ids
			if engine_id in records and records[engine_id].determinate_judgment()
		)

	@property
	def non_determinate_judgment_engine_ids(self) -> Tuple[str, ...]:
		"""Return selected engines without a determinate moral judgment."""
		determinate = set(self.determinate_judgment_engine_ids)
		return tuple(engine_id for engine_id in self.engine_ids if engine_id not in determinate)

	@property
	def strictly_determined_judgments(self) -> bool:
		"""Whether every selected engine established a determinate moral judgment.

		This is the strict gate used by ``--require-determined``. It is stronger
		than computational strict determination: an invariant ``NOT_ASSESSED``
		outcome is not a determinate judgment.
		"""
		return not self.non_determinate_judgment_engine_ids


ACQUISITION_NOT_ATTEMPTED = "Acquisition has not been attempted for this engine."


_FIXED_NOTES = (
	"Finite analysis status 'supported' means a finite domain was constructed; it is not "
	"evidence that a moral verdict is supported.",
	"Finite determinations are exact only over the declared finite domain actually examined.",
	"Witnessed possible verdicts are a lower bound; an exhausted scan reports no upper bound.",
	"Conditional-on-success determination is not unconditional determination.",
	"Symbolic claims apply only to the audited fragment and effective domain shown.",
	"UNSUPPORTED, INCOMPLETE, UNKNOWN, and evaluation FAILURE are not verdicts.",
	"A counterexample is a verified refutation; an incomplete or unsupported search is not.",
	"ESTABLISHED_CONSTRAINT reasons use supplied values; COMPATIBLE_COMPLETION reasons are hypothetical.",
	"Probability one under a supplied model is distinct from unconditional determination over admissible completions.",
	"A selected-profile result is not a consensus, average, ranking, or aggregate verdict.",
	"Budget counts are operation counts, not time or memory guarantees.",
	"Global profile explanation, all-vector enumeration, shared-premise acquisition, exhaustive value-set reason enumeration, general symbolic execution, and decision-tree extraction are deferred.",
)


class _SymbolicConversionError(ValueError):
	"""A case assessment cannot be represented in the audited symbolic fragment."""


def _selection_for_registration(registration: EngineRegistration) -> EngineSelection:
	contract = registration.contract
	return EngineSelection(
		engine_id=contract.engine_id,
		display_name=contract.display_name,
		contract_version=contract.version,
		implementation_id=registration.implementation_id,
		canonical=registration.canonical,
		revision_covered=registration.canonical,
	)


def _resolve_registrations(
	engine_ids: Optional[Sequence[str]],
	runner: Optional[MoralEngineRunner],
) -> Tuple[EngineRegistration, ...]:
	if engine_ids is not None and runner is not None:
		raise ValueError("pass engine_ids or runner, not both")
	if runner is not None:
		if not isinstance(runner, MoralEngineRunner):
			raise TypeError("runner must be a MoralEngineRunner or None")
		by_id = {
			registration.contract.engine_id: registration for registration in runner.registrations
		}
		runner_selected = tuple(by_id[engine_id] for engine_id in runner.selected_engine_ids)
		if not runner_selected:
			raise ValueError("runner must select at least one engine")
		return runner_selected
	if engine_ids is None:
		return tuple(default_engine_registrations())
	if isinstance(engine_ids, (str, bytes)) or not isinstance(engine_ids, Sequence):
		raise TypeError("engine_ids must be a sequence of engine IDs or display names")
	tokens = tuple(engine_ids)
	if not tokens:
		raise EngineSelectionError("a sufficiency analysis needs at least one selected engine")
	selected: list[EngineRegistration] = []
	seen: set[str] = set()
	for token in tokens:
		if not isinstance(token, str) or not token:
			raise TypeError("engine selection tokens must be non-empty strings")
		matches = [
			registration
			for registration in default_engine_registrations()
			if token == registration.contract.engine_id
			or token == registration.contract.display_name
		]
		if not matches:
			available = ", ".join(
				registration.contract.engine_id for registration in default_engine_registrations()
			)
			raise EngineSelectionError(f"Unknown engine {token!r}; available IDs: {available}")
		if len(matches) > 1:
			raise EngineSelectionError(f"Engine identity {token!r} is ambiguous")
		registration = matches[0]
		if registration.contract.engine_id in seen:
			raise EngineSelectionError(
				f"Engine {registration.contract.engine_id!r} is selected more than once"
			)
		seen.add(registration.contract.engine_id)
		selected.append(registration)
	return tuple(selected)


def _declaration_map(
	declarations: Optional[Mapping[str, FiniteDomainSource]],
	engine_ids: Tuple[str, ...],
) -> dict[str, FiniteDomainSource]:
	if declarations is None:
		return {}
	if not isinstance(declarations, Mapping):
		raise TypeError("declarations must be a mapping from engine ID to finite source")
	selected = set(engine_ids)
	result: dict[str, FiniteDomainSource] = {}
	for engine_id, declaration in declarations.items():
		if not isinstance(engine_id, str) or not engine_id:
			raise TypeError("declaration engine IDs must be non-empty strings")
		if engine_id not in selected:
			raise ValueError(f"declaration names unselected engine {engine_id!r}")
		if not isinstance(declaration, FiniteDomainSource):
			raise TypeError(f"{engine_id}: declaration must implement FiniteDomainSource")
		pinned = declaration.engine_id
		if pinned is not None and pinned != engine_id:
			raise ValueError(f"{engine_id}: declaration is pinned to {pinned!r}")
		result[engine_id] = declaration
	return result


def _declaration_snapshots(
	declarations: Mapping[str, FiniteDomainSource],
	engine_ids: Tuple[str, ...],
) -> Tuple[DomainDeclaration, ...]:
	snapshots: list[DomainDeclaration] = []
	for engine_id in engine_ids:
		declaration = declarations.get(engine_id)
		if declaration is None:
			continue
		leaves = tuple(declaration.leaves)
		if isinstance(declaration, FiniteDomainDeclaration):
			values = {leaf: tuple(declaration.values[leaf]) for leaf in leaves}
			snapshots.append(
				DomainDeclaration(
					engine_id=engine_id,
					strategy=declaration.strategy,
					note=declaration.note,
					leaves=leaves,
					order_sensitive=declaration.order_sensitive,
					values=values,
				)
			)
			continue
		sizes: dict[str, int] = {}
		unknown: list[str] = []
		for leaf in leaves:
			size = declaration.size_for(leaf)
			if size is None:
				unknown.append(leaf)
			else:
				sizes[leaf] = size
		snapshots.append(
			DomainDeclaration(
				engine_id=engine_id,
				strategy=declaration.strategy,
				note=declaration.note,
				leaves=leaves,
				order_sensitive=declaration.order_sensitive,
				sizes=sizes,
				unknown_sizes=tuple(unknown),
			)
		)
	return tuple(snapshots)


def _finite_projection(analysis: EngineAnalysis) -> EngineFiniteAnalysis:
	return EngineFiniteAnalysis(
		contract=analysis.contract,
		status=analysis.status,
		budget_usage=analysis.budget_usage,
		domain=analysis.domain,
		constraint=analysis.constraint,
		reason=analysis.reason,
		leaf=analysis.leaf,
		remedy=analysis.remedy,
	)


def _initial_engine_record(
	analysis: EngineAnalysis,
	ledger: BudgetLedger,
	*,
	reasons_requested: bool,
	foil_requested: bool,
	permissive_requested: bool,
) -> EngineSufficiency:
	status = (
		AcquisitionSectionStatus.UNAVAILABLE
		if analysis.status is EngineAnalysisStatus.SUPPORTED
		else AcquisitionSectionStatus.NOT_APPLICABLE
	)
	note = (
		ACQUISITION_NOT_ATTEMPTED
		if status is AcquisitionSectionStatus.UNAVAILABLE
		else "The finite analysis is unavailable; acquisition is not applicable."
	)
	return EngineSufficiency(
		finite_analysis=_finite_projection(analysis),
		acquisition_status=status,
		budget_usage=ledger.usage(),
		acquisition_note=note,
		reasons_requested=reasons_requested,
		foil_requested=foil_requested,
		permissive_requested=permissive_requested,
	)


def _termination_kind(termination: BudgetExhausted) -> TerminationKind:
	return TerminationKind.HARD if termination.hard else TerminationKind.SOFT


def _success_semantics(
	scan: Optional[Scan],
	requested: Optional[SuccessSemantics],
) -> SuccessSemantics:
	if requested is not None:
		return requested
	if scan is not None and scan.determination is Determination.CONDITIONAL_ON_SUCCESS:
		return SuccessSemantics.CONDITIONAL_ON_SUCCESS
	return SuccessSemantics.UNCONDITIONAL


def _target_from_scan(scan: Optional[Scan]) -> Optional[str]:
	if scan is None or len(scan.witnessed) != 1:
		return None
	return next(iter(scan.witnessed))


def _definition_map(contract: EngineContract) -> dict[str, PremiseDefinition]:
	return {binding.definition.key: binding.definition for binding in contract.bindings}


def _verdict_members(contract: EngineContract) -> Tuple[str, ...]:
	return tuple(contract.verdict_type.__members__)


def _canonical_registration_for(engine_id: str) -> Optional[EngineRegistration]:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	return None


def _case_to_symbolic(
	case: AssessedCase,
	contract: EngineContract,
	eligibility: Eligibility,
) -> SymbolicConstraint:
	regions: dict[str, IntegerRegion] = {}
	finite_values: dict[str, Tuple[object, ...]] = {}
	definitions = _definition_map(contract)
	for leaf in eligibility.symbolic_leaves:
		assessment = case.entry(leaf)
		if assessment is None:
			continue
		if assessment.kind is AssessmentKind.INAPPLICABLE:
			raise _SymbolicConversionError(
				f"{leaf}: an INAPPLICABLE assessment cannot enter a symbolic proof"
			)
		definition = definitions[leaf]
		if not isinstance(definition.value_type, IntegerType):
			raise _SymbolicConversionError(f"{leaf}: a symbolic leaf must be an integer")
		if assessment.kind is AssessmentKind.EXACT:
			value = assessment.value
			if type(value) is not int:
				raise _SymbolicConversionError(f"{leaf}: a symbolic value must be an exact integer")
			regions[leaf] = IntegerRegion.singleton(value)
			continue
		constraint = assessment.constraint
		if isinstance(constraint, IntegerRange):
			regions[leaf] = IntegerRegion.between(constraint.minimum, constraint.maximum)
		elif isinstance(constraint, ValueSet):
			values = tuple(constraint.values)
			if any(type(value) is not int for value in values):
				raise _SymbolicConversionError(
					f"{leaf}: a symbolic value set must contain exact integers"
				)
			regions[leaf] = IntegerRegion.from_finite(values)
		else:
			raise _SymbolicConversionError(
				f"{leaf}: this constraint kind has no symbolic representation"
			)
	for leaf in eligibility.finite_leaves:
		assessment = case.entry(leaf)
		if assessment is None:
			continue
		if assessment.kind is AssessmentKind.INAPPLICABLE:
			raise _SymbolicConversionError(
				f"{leaf}: an INAPPLICABLE assessment cannot enter a symbolic proof"
			)
		background = eligibility.finite_domains[leaf]
		if assessment.kind is AssessmentKind.EXACT:
			finite_values[leaf] = (assessment.value,)
			continue
		constraint = assessment.constraint
		if isinstance(constraint, ValueSet):
			finite_values[leaf] = tuple(constraint.values)
			continue
		if isinstance(constraint, IntegerRange):
			finite_values[leaf] = tuple(value for value in background if constraint.allows(value))
			continue
		raise _SymbolicConversionError(
			f"{leaf}: this constraint kind has no finite symbolic representation"
		)
	return SymbolicConstraint(regions=regions, finite_values=finite_values)


def _unsupported_symbolic(
	engine_id: str,
	action: str,
	target: str,
	reason: str,
	remedy: str,
	ledger: BudgetLedger,
) -> ThresholdProof:
	return ThresholdProof.unsupported_result(
		engine_id=engine_id,
		action=action,
		target=target,
		reason=reason,
		remedy=remedy,
		budget_usage=ledger.usage(),
	)


def _prove_symbolic(
	analysis: EngineAnalysis,
	registration: EngineRegistration,
	action: str,
	case: AssessedCase,
	target: str,
	ledger: BudgetLedger,
) -> ThresholdProof:
	engine_id = analysis.engine_id
	canonical = _canonical_registration_for(engine_id)
	if canonical is None or registration is not canonical:
		return _unsupported_symbolic(
			engine_id,
			action,
			target,
			"Only the canonical audited built-in registration is eligible for a symbolic proof.",
			"Use the canonical registration, or use a finite analysis.",
			ledger,
		)
	resolution = resolve_symbolic_eligibility(engine_id)
	if not resolution.eligible or resolution.eligibility is None:
		return _unsupported_symbolic(
			engine_id,
			action,
			target,
			resolution.reason or "The engine has no audited symbolic fragment.",
			resolution.remedy or "Use a finite analysis or audit the fragment.",
			ledger,
		)
	try:
		assessment = _case_to_symbolic(case, analysis.contract, resolution.eligibility)
	except _SymbolicConversionError as error:
		return _unsupported_symbolic(
			engine_id,
			action,
			target,
			str(error),
			"Use an exact integer, an integer range, or a finite value set compatible with the audited fragment.",
			ledger,
		)
	return prove_engine_threshold(
		engine_id,
		action,
		target,
		assessment=assessment,
		ledger=ledger,
	)


def _discover_symbolic_target(
	analysis: EngineAnalysis,
	registration: EngineRegistration,
	action: str,
	case: AssessedCase,
	ledger: BudgetLedger,
) -> Tuple[Optional[str], Tuple[ThresholdProof, ...], Optional[str]]:
	resolution = resolve_symbolic_eligibility(analysis.engine_id)
	if not resolution.eligible:
		return (
			None,
			(),
			"A symbolic target was not discovered because the engine has no audited fragment.",
		)
	proofs: list[ThresholdProof] = []
	for member in _verdict_members(analysis.contract):
		try:
			proof = _prove_symbolic(analysis, registration, action, case, member, ledger)
		except BudgetExhausted:
			if ledger.termination is None:
				raise
			return (
				None,
				tuple(proofs),
				"Symbolic target discovery stopped at the shared budget termination.",
			)
		proofs.append(proof)
		if ledger.termination is not None:
			return (
				None,
				tuple(proofs),
				"Symbolic target discovery stopped at the shared budget termination.",
			)
		if proof.status is ProofStatus.PROVEN and proof.complete:
			return member, tuple(proofs), None
		if proof.status is ProofStatus.COUNTEREXAMPLE and proof.complete:
			continue
		return (
			None,
			tuple(proofs),
			"Symbolic target discovery stopped at a non-refuting attempt.",
		)
	return (
		None,
		tuple(proofs),
		"No declared verdict member was proven over the audited fragment.",
	)


def _resolve_background(
	analysis: EngineAnalysis,
	case: AssessedCase,
	declaration: Optional[FiniteDomainSource],
	ledger: BudgetLedger,
) -> BackgroundResolution:
	return resolve_background_domain(
		analysis,
		case,
		declaration=declaration,
		ledger=ledger,
	)


def _reason_note_for_unavailable(background: BackgroundResolution) -> str:
	return (
		f"The explanation background is unavailable: {background.reason} "
		f"(leaf {background.leaf!r})."
	)


def _compute_reasons(
	analysis: EngineAnalysis,
	case: AssessedCase,
	declaration: Optional[FiniteDomainSource],
	ledger: BudgetLedger,
	record: EngineSufficiency,
	target: Optional[str],
	reason_mode: ReasonMode,
	success_semantics: Optional[SuccessSemantics],
	foil: Optional[str],
) -> Tuple[EngineSufficiency, bool]:
	"""Return the updated record and whether the ledger terminated."""
	if target is None:
		return (
			replace(
				record,
				reason_note=(
					"No single witnessed verdict was available, so no finite reason target "
					"was inferred."
				),
				foil_note=(
					"No single witnessed verdict was available, so foil reasoning is unavailable."
					if foil is not None
					else None
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	if analysis.status is not EngineAnalysisStatus.SUPPORTED:
		return (
			replace(
				record,
				reason_note=(
					"The finite analysis is unsupported or inconsistent, so no finite "
					"reason family is available."
				),
				foil_note=(
					"The finite analysis is unsupported or inconsistent, so foil reasoning "
					"is unavailable."
					if foil is not None
					else None
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	background = _resolve_background(analysis, case, declaration, ledger)
	if ledger.termination is not None:
		return replace(record, budget_usage=ledger.usage()), True
	if background.status is not BackgroundStatus.SUPPORTED:
		return (
			replace(
				record,
				reason_note=_reason_note_for_unavailable(background),
				foil_note=(
					"The explanation background is unavailable, so foil reasoning is unavailable."
					if foil is not None
					else None
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	semantics = _success_semantics(record.scan, success_semantics)
	classifier = analysis.classifier
	validator = analysis.validator
	background_domain = background.domain
	supplied = background.supplied
	if background_domain is None or supplied is None:
		return (
			replace(
				record,
				reason_note="The explanation background is incomplete.",
				budget_usage=ledger.usage(),
			),
			False,
		)
	if classifier is None or validator is None:  # Defensive; supported analyses have them.
		return (
			replace(
				record,
				reason_note="The finite analysis has no classifier for explanation.",
				budget_usage=ledger.usage(),
			),
			False,
		)
	families: list[ReasonSet] = []
	notes: list[str] = []
	foil_report: Optional[FoilReport] = None
	foil_note: Optional[str] = None

	def partial(
		note: str,
		*,
		foil_result: Optional[FoilReport] = None,
		foil_message: Optional[str] = None,
	) -> Tuple[EngineSufficiency, bool]:
		return (
			replace(
				record,
				reasons=tuple(families),
				foil=foil_result,
				foil_note=foil_message,
				reason_target=target,
				reason_note=note or "; ".join(notes) or None,
				budget_usage=ledger.usage(),
			),
			True,
		)

	ready = case.readiness(analysis.contract)
	if ready.ready:
		case_point = background.case_point
		if case_point is None:
			notes.append("The complete case point was not available from the background.")
		else:
			try:
				family = point_reasons(
					classifier,
					dict(case_point),
					background_domain,
					target=target,
					success_semantics=semantics,
					mode=reason_mode,
					ledger=ledger,
					validator=validator,
					restricted_leaves=background.restricted_leaves,
				)
			except (AssessmentNotSufficient, CaseHasNoVerdict) as error:
				notes.append(str(error))
			except BudgetExhausted:
				if ledger.termination is None:
					raise
				return partial("The reason examination stopped at the shared budget termination.")
			else:
				families.append(family)
		if foil is not None:
			if ledger.termination is not None:
				return partial("The reason examination stopped at the shared budget termination.")
			if case_point is None:
				foil_note = (
					"The complete case point was not available from the background, "
					"so foil reasoning is unavailable."
				)
			else:
				try:
					foil_report = foil_reasons(
						classifier,
						dict(case_point),
						foil,
						background_domain,
						target=target,
						ledger=ledger,
						validator=validator,
						restricted_leaves=background.restricted_leaves,
					)
				except (CaseHasNoVerdict, UnreachableFoil) as error:
					foil_note = str(error)
				except BudgetExhausted:
					if ledger.termination is None:
						raise
					return partial(
						"The foil examination stopped at the shared budget termination.",
						foil_message="The foil examination stopped at the shared budget termination.",
					)
	else:
		try:
			families.append(
				established_reasons(
					classifier,
					supplied,
					background_domain,
					target,
					success_semantics=semantics,
					mode=reason_mode,
					ledger=ledger,
					validator=validator,
					restricted_leaves=background.restricted_leaves,
				)
			)
		except AssessmentNotSufficient as error:
			notes.append(str(error))
		except BudgetExhausted:
			if ledger.termination is None:
				raise
			return partial("The reason examination stopped at the shared budget termination.")
		if ledger.termination is not None:
			return partial("The reason examination stopped at the shared budget termination.")
		try:
			families.append(
				compatible_completions(
					classifier,
					supplied,
					background_domain,
					target,
					success_semantics=semantics,
					mode=reason_mode,
					ledger=ledger,
					validator=validator,
					restricted_leaves=background.restricted_leaves,
				)
			)
		except AssessmentNotSufficient as error:
			notes.append(str(error))
		except BudgetExhausted:
			if ledger.termination is None:
				raise
			return partial("The reason examination stopped at the shared budget termination.")
		foil_report = None
		foil_note = (
			"Foil reasoning requires a complete point case; this assessment is partial."
			if foil is not None
			else None
		)
	if ledger.termination is not None:
		return partial(
			"The reason examination stopped at the shared budget termination.",
			foil_result=foil_report,
			foil_message=foil_note,
		)
	return (
		replace(
			record,
			reasons=tuple(families),
			foil=foil_report,
			foil_note=foil_note,
			reason_target=target,
			reason_note="; ".join(notes) or None,
			budget_usage=ledger.usage(),
		),
		False,
	)


def _permissive_for_engine(
	analysis: EngineAnalysis,
	case: AssessedCase,
	declaration: Optional[FiniteDomainSource],
	ledger: BudgetLedger,
	record: EngineSufficiency,
	requested_leaves: Tuple[str, ...],
) -> Tuple[EngineSufficiency, bool]:
	contract_leaves = {binding.definition.key for binding in analysis.contract.bindings}
	leaves = tuple(leaf for leaf in requested_leaves if leaf in contract_leaves)
	if not leaves:
		return (
			replace(
				record,
				permissive_note=("The requested permissive leaves are not bound by this engine."),
				budget_usage=ledger.usage(),
			),
			False,
		)
	if analysis.status is not EngineAnalysisStatus.SUPPORTED:
		return (
			replace(
				record,
				permissive_note=(
					"The finite analysis is unsupported or inconsistent, so permissive "
					"sets are unavailable."
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	background = _resolve_background(analysis, case, declaration, ledger)
	if ledger.termination is not None:
		return replace(record, budget_usage=ledger.usage()), True
	if background.status is not BackgroundStatus.SUPPORTED:
		return (
			replace(
				record,
				permissive_note=_reason_note_for_unavailable(background),
				budget_usage=ledger.usage(),
			),
			False,
		)
	if background.restricted_leaves:
		return (
			replace(
				record,
				permissive_note=(
					"Permissive sets require a fully finite background; this background "
					"has finite assessment restrictions whose removal is unanalysable."
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	permissive_domain = background.domain
	if permissive_domain is None:
		return (
			replace(
				record,
				permissive_note="The explanation background is incomplete.",
				budget_usage=ledger.usage(),
			),
			False,
		)
	classifier = analysis.classifier
	validator = analysis.validator
	if classifier is None or validator is None:  # Defensive.
		return (
			replace(
				record,
				permissive_note="The finite analysis has no classifier for permissive sets.",
				budget_usage=ledger.usage(),
			),
			False,
		)
	results: list[PermissiveResult] = []
	for leaf in leaves:
		if ledger.termination is not None:
			return (
				replace(
					record,
					permissive=tuple(results),
					permissive_note=(
						"The permissive examination stopped at the shared budget termination."
					),
					budget_usage=ledger.usage(),
				),
				True,
			)
		try:
			perm_result = permissive_single_leaf(
				classifier,
				leaf,
				permissive_domain,
				ledger=ledger,
				validator=validator,
			)
		except BudgetExhausted:
			if ledger.termination is None:
				raise
			return (
				replace(
					record,
					permissive=tuple(results),
					permissive_note=(
						"The permissive examination stopped at the shared budget termination."
					),
					budget_usage=ledger.usage(),
				),
				True,
			)
		results.append(perm_result)
		if ledger.termination is not None:
			return (
				replace(
					record,
					permissive=tuple(results),
					permissive_note=(
						"The permissive examination stopped at the shared budget termination."
					),
					budget_usage=ledger.usage(),
				),
				True,
			)
	return (
		replace(
			record,
			permissive=tuple(results),
			budget_usage=ledger.usage(),
		),
		False,
	)


def _model_identity(prior: Prior, cost_model: CostModel) -> ModelIdentity:
	if isinstance(prior, UniformPrior):
		prior_name = "uniform"
	elif isinstance(prior, FactorizedPrior):
		prior_name = "factorized"
	elif isinstance(prior, CorrelatedPrior):
		prior_name = "correlated"
	else:
		prior_name = f"{type(prior).__module__}:{type(prior).__qualname__}"
	if isinstance(cost_model, UnitCostModel):
		cost_name = "unit"
	elif isinstance(cost_model, PerLeafCostModel):
		cost_name = "per_leaf"
	else:
		cost_name = f"{type(cost_model).__module__}:{type(cost_model).__qualname__}"
	return ModelIdentity(
		prior_implementation=prior_name,
		cost_implementation=cost_name,
		note=(
			"The prior and cost model were supplied explicitly by the caller. "
			"No default model is used; supply the same objects to reproduce these quantities."
		),
	)


def _preflight(
	bound: int,
	ledger: BudgetLedger,
	label: str,
) -> Optional[AcquisitionPreflight]:
	remaining = ledger.remaining(BudgetPool.STATES)
	if remaining is None or bound <= remaining:
		return None
	return AcquisitionPreflight(
		required_states=bound,
		remaining_states=remaining,
		note=(
			f"{label} was conservatively not attempted: the acquisition state-space "
			f"upper bound is {bound} and the remaining states budget is {remaining}. "
			"This is a conservative bound, not a proof that acquisition is impossible."
		),
	)


def _acquisition_for_engine(
	analysis: EngineAnalysis,
	ledger: BudgetLedger,
	record: EngineSufficiency,
	prior: Optional[Prior],
	cost_model: Optional[CostModel],
	include_expected_cost: bool,
) -> Tuple[EngineSufficiency, bool]:
	if analysis.status is not EngineAnalysisStatus.SUPPORTED:
		return record, False
	if record.scan is None:
		return (
			replace(
				record,
				acquisition_status=AcquisitionSectionStatus.UNAVAILABLE,
				acquisition_note=(
					"The finite scan did not complete, so acquisition was not attempted."
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	classifier = analysis.classifier
	domain = analysis.domain
	constraint = analysis.constraint
	validator = analysis.validator
	if (
		classifier is None or domain is None or constraint is None or validator is None
	):  # Defensive.
		return (
			replace(
				record,
				acquisition_status=AcquisitionSectionStatus.UNAVAILABLE,
				acquisition_note="The finite analysis is incomplete, so acquisition was not attempted.",
				budget_usage=ledger.usage(),
			),
			False,
		)
	bound = acquisition_state_bound(classifier, domain, constraint)
	expected_preflight_safe = False
	expected_snapshot: Optional[_ModelSnapshot] = None
	expected_identity: Optional[ModelIdentity] = None
	if include_expected_cost and prior is not None and cost_model is not None:
		# Validate every explicit model once before any acquisition work, so a
		# minimax stop cannot hide a malformed prior or cost model and built-in
		# and custom models follow the same accounting and snapshot policy.
		expected_identity = _model_identity(prior, cost_model)
		try:
			expected_snapshot = validate_prior_and_cost(
				prior,
				cost_model,
				classifier,
				domain,
				ledger=ledger,
			)
		except BudgetExhausted:
			if ledger.termination is None:
				raise
			return (
				replace(
					record,
					acquisition_status=AcquisitionSectionStatus.UNAVAILABLE,
					acquisition_note=(
						"Model validation stopped at the shared budget termination "
						"before acquisition."
					),
					expected_cost_model=expected_identity,
					expected_cost_note=(
						"Model validation stopped at the shared budget termination."
					),
					budget_usage=ledger.usage(),
				),
				True,
			)
		expected_preflight_safe = True
	preflight = _preflight(bound, ledger, "Minimax acquisition")
	if preflight is not None:
		record = replace(
			record,
			acquisition_status=AcquisitionSectionStatus.NOT_ATTEMPTED,
			acquisition_preflight=preflight,
			acquisition_note=preflight.note,
			budget_usage=ledger.usage(),
		)
	else:
		try:
			result = minimax_acquisition(
				classifier,
				domain,
				constraint,
				ledger=ledger,
				validator=validator,
			)
		except BudgetExhausted:
			if ledger.termination is None:
				raise
			record = replace(
				record,
				acquisition_status=AcquisitionSectionStatus.UNAVAILABLE,
				acquisition_note=(
					"Minimax acquisition stopped at the shared budget termination without a result."
				),
				budget_usage=ledger.usage(),
			)
			return record, True
		record = replace(
			record,
			acquisition_status=AcquisitionSectionStatus.ANALYSED,
			acquisition=result,
			acquisition_note=None,
			budget_usage=ledger.usage(),
		)
		if ledger.termination is not None:
			return record, True
	if not include_expected_cost or prior is None or cost_model is None:
		return (
			replace(
				record,
				expected_cost_note=(
					"No explicit prior and cost model were supplied, so expected cost "
					"and information gain were not computed."
					if prior is None
					else record.expected_cost_note
				),
				budget_usage=ledger.usage(),
			),
			False,
		)
	if not expected_preflight_safe:
		expected_preflight = None
	else:
		expected_preflight = _preflight(bound, ledger, "Expected-cost acquisition")
	if expected_preflight is not None:
		return (
			replace(
				record,
				expected_cost_preflight=expected_preflight,
				expected_cost_model=expected_identity,
				expected_cost_note=expected_preflight.note,
				budget_usage=ledger.usage(),
			),
			False,
		)
	try:
		expected = expected_cost_acquisition(
			classifier,
			domain,
			prior,
			cost_model,
			constraint,
			ledger=ledger,
			validator=validator,
			snapshot=expected_snapshot,
		)
	except BudgetExhausted:
		if ledger.termination is None:
			raise
		return (
			replace(
				record,
				expected_cost_model=expected_identity,
				expected_cost_note=(
					"Expected-cost acquisition stopped at the shared budget termination "
					"without a result."
				),
				budget_usage=ledger.usage(),
			),
			True,
		)
	return (
		replace(
			record,
			expected_cost=expected,
			expected_cost_model=expected_identity,
			budget_usage=ledger.usage(),
		),
		ledger.termination is not None,
	)


def _finalize(
	action: str,
	case: AssessedCase,
	engine_ids: Tuple[str, ...],
	selection: Tuple[EngineSelection, ...],
	records: Mapping[str, EngineSufficiency],
	profile_report: Optional[ProfileReport],
	profile_analysis: Optional[ProfileAnalysis],
	ledger: BudgetLedger,
	domain_declarations: Tuple[DomainDeclaration, ...],
	engine_revision_value: str,
	analysis_revision_value: str,
) -> SufficiencyAnalysis:
	final_usage = ledger.usage()
	final_records: list[EngineSufficiency] = []
	for engine_id in engine_ids:
		record = records.get(engine_id)
		if record is None:
			continue
		if (
			record.acquisition_status is AcquisitionSectionStatus.UNAVAILABLE
			and record.acquisition_note == ACQUISITION_NOT_ATTEMPTED
		):
			record = replace(
				record,
				acquisition_note=(
					"Acquisition was not attempted because the shared budget terminated "
					"before its turn."
					if ledger.termination is not None
					else "Acquisition was not attempted for this engine."
				),
			)
		if (
			record.expected_cost is None
			and record.expected_cost_note is None
			and record.expected_cost_preflight is None
		):
			record = replace(
				record,
				expected_cost_note="Expected cost was not computed for this engine.",
			)
		if ledger.termination is not None:
			if record.reasons_requested and not record.reasons and record.reason_note is None:
				record = replace(
					record,
					reason_note="The reason examination was not reached before termination.",
				)
			if not record.symbolic and record.symbolic_note is None:
				record = replace(
					record,
					symbolic_note="No symbolic proof was attempted before termination.",
				)
			if record.foil_requested and record.foil is None and record.foil_note is None:
				record = replace(
					record,
					foil_note="Foil reasoning was not reached before termination.",
				)
			if (
				record.permissive_requested
				and not record.permissive
				and record.permissive_note is None
			):
				record = replace(
					record,
					permissive_note="Permissive sets were not reached before termination.",
				)
		final_records.append(replace(record, budget_usage=final_usage))
	examined = tuple(record.engine_id for record in final_records)
	not_examined = tuple(engine_id for engine_id in engine_ids if engine_id not in set(examined))
	termination = ledger.termination
	notes = list(_FIXED_NOTES)
	if termination is not None:
		notes.append(
			f"The shared ledger terminated at {termination.pool.value}; no later "
			f"expensive section was attempted."
		)
	if profile_analysis is not None and profile_report is None:
		notes.append("Profile determination was not attempted after the budget termination.")
	return SufficiencyAnalysis(
		action=action,
		case=case,
		engine_ids=engine_ids,
		selection=selection,
		engines=tuple(final_records),
		not_examined_engine_ids=not_examined,
		profile=profile_report,
		budget=ledger.budget,
		budget_usage=final_usage,
		terminated=termination is not None,
		termination_kind=None if termination is None else _termination_kind(termination),
		termination_reason=None if termination is None else termination.pool.value,
		engine_revision=engine_revision_value,
		analysis_revision=analysis_revision_value,
		domain_declarations=domain_declarations,
		notes=tuple(notes),
	)


def analyze_sufficiency(
	action: str,
	case: AssessedCase,
	engine_ids: Optional[Sequence[str]] = None,
	*,
	runner: Optional[MoralEngineRunner] = None,
	declarations: Optional[Mapping[str, FiniteDomainSource]] = None,
	include_reasons: bool = False,
	foil: Optional[str] = None,
	target: Optional[str] = None,
	reason_mode: ReasonMode = ReasonMode.GREEDY,
	success_semantics: Optional[SuccessSemantics] = None,
	permissive_leaves: Sequence[str] = (),
	prior: Optional[Prior] = None,
	cost_model: Optional[CostModel] = None,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
) -> SufficiencyAnalysis:
	"""Run one typed sufficiency analysis on one cumulative ledger.

	The result separates finite determination, relevance, reasons, foil,
	permissive sets, acquisition, symbolic proofs, and selected-profile
	determination. No output text is generated here. See the module docstring and
	:mod:`morals.adapters.sufficiency_document` for the evidence contract.

	``engine_ids`` preserves the caller's order. ``runner`` supplies a custom
	selection in the runner's selected order and is mutually exclusive with
	``engine_ids``. An explicit ``target`` names one verdict for one selected
	engine. ``foil`` requires one selected engine and implies reason computation.
	"""
	if not isinstance(action, str):
		raise TypeError("action must be a string")
	if not isinstance(case, AssessedCase):
		raise TypeError("case must be an AssessedCase")
	if not isinstance(include_reasons, bool):
		raise TypeError("include_reasons must be a boolean")
	if foil is not None and (not isinstance(foil, str) or not foil):
		raise ValueError("foil must be a non-empty verdict string or None")
	if target is not None and (not isinstance(target, str) or not target):
		raise ValueError("target must be a non-empty verdict string or None")
	if not isinstance(reason_mode, ReasonMode):
		raise TypeError("reason_mode must be a ReasonMode")
	if success_semantics is not None and not isinstance(success_semantics, SuccessSemantics):
		raise TypeError("success_semantics must be a SuccessSemantics or None")
	if isinstance(permissive_leaves, (str, bytes)) or not isinstance(permissive_leaves, Sequence):
		raise TypeError("permissive_leaves must be a sequence of premise keys")
	leaf_requests = tuple(permissive_leaves)
	if any(not isinstance(leaf, str) or not leaf for leaf in leaf_requests):
		raise ValueError("permissive_leaves must contain non-empty premise keys")
	if len(set(leaf_requests)) != len(leaf_requests):
		raise ValueError("permissive_leaves must not contain duplicates")
	if prior is None and cost_model is not None:
		raise ValueError("cost_model requires a prior")
	if prior is not None and cost_model is None:
		raise ValueError("prior requires a cost_model")
	if ledger is not None and budget is not None:
		raise ValueError("pass a ledger or a budget, not both")
	if ledger is not None and not isinstance(ledger, BudgetLedger):
		raise TypeError("ledger must be a BudgetLedger or None")
	if budget is not None and not isinstance(budget, ResourceBudget):
		raise TypeError("budget must be a ResourceBudget or None")
	registrations = _resolve_registrations(engine_ids, runner)
	selected_ids = tuple(registration.contract.engine_id for registration in registrations)
	selection = tuple(_selection_for_registration(registration) for registration in registrations)
	declaration_map = _declaration_map(declarations, selected_ids)
	if target is not None and len(registrations) != 1:
		raise ValueError("an explicit target requires exactly one selected engine")
	if foil is not None and len(registrations) != 1:
		raise ValueError("foil requires exactly one selected engine")
	if (prior is not None or cost_model is not None) and len(registrations) != 1:
		raise ValueError("a prior and cost model require exactly one selected engine")
	verdict_contract = registrations[0].contract
	verdict_members = ", ".join(verdict_contract.verdict_type.__members__)
	if target is not None:
		if target not in verdict_contract.verdict_type.__members__:
			raise ValueError(
				f"target {target!r} is not a member of "
				f"{verdict_contract.verdict_type.__name__}; expected one of: {verdict_members}"
			)
	if foil is not None:
		if foil not in verdict_contract.verdict_type.__members__:
			raise ValueError(
				f"foil {foil!r} is not a member of "
				f"{verdict_contract.verdict_type.__name__}; expected one of: {verdict_members}"
			)
	if success_semantics is not None and not (include_reasons or foil is not None or target):
		raise ValueError(
			"success_semantics is meaningful only with reasons, foil, or an explicit target"
		)
	known_leaves = {
		binding.definition.key
		for registration in registrations
		for binding in registration.contract.bindings
	}
	for leaf in leaf_requests:
		if leaf not in known_leaves:
			raise ValueError(f"permissive leaf {leaf!r} is not bound by a selected engine")
	actual_ledger = ledger if ledger is not None else BudgetLedger(budget)
	actual_ledger.ensure_active()
	engine_revision_value = str(revision_metadata()["revision"])
	analysis_revision_value = analysis_revision()
	reasons_requested = include_reasons or foil is not None
	need_explanations = reasons_requested or bool(leaf_requests)
	records: dict[str, EngineSufficiency] = {}
	profile_analysis: Optional[ProfileAnalysis] = None
	profile_report = None
	domain_declarations: Tuple[DomainDeclaration, ...] = ()
	try:
		if len(registrations) > 1:
			profile_analysis = build_profile_analysis(
				registrations,
				action,
				case,
				declarations=declaration_map,
				ledger=actual_ledger,
				bind_explanations=need_explanations,
			)
			analyses = profile_analysis.analyses
		else:
			registration = registrations[0]
			analysis = build_engine_analysis(
				registration,
				action,
				case,
				declaration=declaration_map.get(selected_ids[0]),
				ledger=actual_ledger,
				bind_explanations=need_explanations,
			)
			analyses = (analysis,)
	except BudgetExhausted:
		if actual_ledger.termination is None:
			raise
		return _finalize(
			action,
			case,
			selected_ids,
			selection,
			records,
			None,
			profile_analysis,
			actual_ledger,
			domain_declarations,
			engine_revision_value,
			analysis_revision_value,
		)
	domain_declarations = _declaration_snapshots(declaration_map, selected_ids)
	for analysis in analyses:
		records[analysis.engine_id] = _initial_engine_record(
			analysis,
			actual_ledger,
			reasons_requested=reasons_requested,
			foil_requested=foil is not None,
			permissive_requested=bool(leaf_requests),
		)
	if actual_ledger.termination is not None:
		return _finalize(
			action,
			case,
			selected_ids,
			selection,
			records,
			None,
			profile_analysis,
			actual_ledger,
			domain_declarations,
			engine_revision_value,
			analysis_revision_value,
		)
	# Step 2: finite scans in selected order.
	for analysis in analyses:
		if analysis.status is not EngineAnalysisStatus.SUPPORTED:
			continue
		try:
			scan = analysis.run_scan()
		except BudgetExhausted:
			if actual_ledger.termination is None:
				raise
			record = records[analysis.engine_id]
			records[analysis.engine_id] = replace(
				record,
				notes=record.notes + ("The finite scan stopped at the shared budget termination.",),
				budget_usage=actual_ledger.usage(),
			)
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				None,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
		records[analysis.engine_id] = replace(
			records[analysis.engine_id],
			scan=scan,
			budget_usage=actual_ledger.usage(),
		)
		if actual_ledger.termination is not None:
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				None,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
	# Step 3: profile joint determination.
	if profile_analysis is not None:
		try:
			profile_report = profile_analysis.run()
		except BudgetExhausted:
			if actual_ledger.termination is None:
				raise
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				None,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
		if actual_ledger.termination is not None:
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				profile_report,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
	# Step 4: relevance.
	for analysis in analyses:
		record = records[analysis.engine_id]
		if record.scan is None:
			continue
		try:
			relevance = analysis.run_relevance()
		except BudgetExhausted:
			if actual_ledger.termination is None:
				raise
			records[analysis.engine_id] = replace(
				record,
				notes=record.notes
				+ ("The relevance examination stopped at the shared budget termination.",),
				budget_usage=actual_ledger.usage(),
			)
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				profile_report,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
		records[analysis.engine_id] = replace(
			record,
			relevance=relevance,
			budget_usage=actual_ledger.usage(),
		)
		if actual_ledger.termination is not None:
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				profile_report,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
	# Step 5: symbolic target discovery and proofs.
	for analysis in analyses:
		record = records[analysis.engine_id]
		registration = next(
			item for item in registrations if item.contract.engine_id == analysis.engine_id
		)
		discovered_target: Optional[str] = None
		symbolic: Tuple[ThresholdProof, ...] = ()
		symbolic_note: Optional[str] = None
		selection_target = target if len(registrations) == 1 else None
		candidate = selection_target or _target_from_scan(record.scan)
		if candidate is None and analysis.status in (
			EngineAnalysisStatus.UNSUPPORTED,
			EngineAnalysisStatus.INCONSISTENT,
		):
			try:
				discovered_target, symbolic, symbolic_note = _discover_symbolic_target(
					analysis,
					registration,
					action,
					case,
					actual_ledger,
				)
			except BudgetExhausted:
				if actual_ledger.termination is None:
					raise
				records[analysis.engine_id] = replace(
					record,
					symbolic_note="Symbolic target discovery stopped at the shared budget termination.",
					budget_usage=actual_ledger.usage(),
				)
				return _finalize(
					action,
					case,
					selected_ids,
					selection,
					records,
					profile_report,
					profile_analysis,
					actual_ledger,
					domain_declarations,
					engine_revision_value,
					analysis_revision_value,
				)
		elif candidate is not None:
			try:
				proof = _prove_symbolic(
					analysis,
					registration,
					action,
					case,
					candidate,
					actual_ledger,
				)
			except BudgetExhausted:
				if actual_ledger.termination is None:
					raise
				records[analysis.engine_id] = replace(
					record,
					symbolic_note="The symbolic proof stopped at the shared budget termination.",
					budget_usage=actual_ledger.usage(),
				)
				return _finalize(
					action,
					case,
					selected_ids,
					selection,
					records,
					profile_report,
					profile_analysis,
					actual_ledger,
					domain_declarations,
					engine_revision_value,
					analysis_revision_value,
				)
			symbolic = (proof,)
		else:
			symbolic_note = (
				"No single witnessed verdict was available and the finite analysis was "
				"supported, so no symbolic target was examined."
			)
		effective_target = candidate if candidate is not None else discovered_target
		records[analysis.engine_id] = replace(
			record,
			symbolic=symbolic,
			reason_target=effective_target,
			symbolic_note=symbolic_note,
			budget_usage=actual_ledger.usage(),
		)
		if actual_ledger.termination is not None:
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				profile_report,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
	# Step 6: reasons and foil.
	if reasons_requested:
		for analysis in analyses:
			record = records[analysis.engine_id]
			try:
				record, stopped = _compute_reasons(
					analysis,
					case,
					declaration_map.get(analysis.engine_id),
					actual_ledger,
					record,
					record.reason_target,
					reason_mode,
					success_semantics,
					foil,
				)
			except BudgetExhausted:
				if actual_ledger.termination is None:
					raise
				records[analysis.engine_id] = replace(
					record,
					reason_note=(
						"The reason examination stopped at the shared budget termination."
					),
					budget_usage=actual_ledger.usage(),
				)
				return _finalize(
					action,
					case,
					selected_ids,
					selection,
					records,
					profile_report,
					profile_analysis,
					actual_ledger,
					domain_declarations,
					engine_revision_value,
					analysis_revision_value,
				)
			records[analysis.engine_id] = record
			if stopped:
				return _finalize(
					action,
					case,
					selected_ids,
					selection,
					records,
					profile_report,
					profile_analysis,
					actual_ledger,
					domain_declarations,
					engine_revision_value,
					analysis_revision_value,
				)
	# Step 7: permissive sets.
	if leaf_requests:
		for analysis in analyses:
			record = records[analysis.engine_id]
			try:
				record, stopped = _permissive_for_engine(
					analysis,
					case,
					declaration_map.get(analysis.engine_id),
					actual_ledger,
					record,
					leaf_requests,
				)
			except BudgetExhausted:
				if actual_ledger.termination is None:
					raise
				records[analysis.engine_id] = replace(
					record,
					permissive_note=(
						"The permissive examination stopped at the shared budget termination."
					),
					budget_usage=actual_ledger.usage(),
				)
				return _finalize(
					action,
					case,
					selected_ids,
					selection,
					records,
					profile_report,
					profile_analysis,
					actual_ledger,
					domain_declarations,
					engine_revision_value,
					analysis_revision_value,
				)
			records[analysis.engine_id] = record
			if stopped:
				return _finalize(
					action,
					case,
					selected_ids,
					selection,
					records,
					profile_report,
					profile_analysis,
					actual_ledger,
					domain_declarations,
					engine_revision_value,
					analysis_revision_value,
				)
	# Step 8: acquisition.
	include_expected_cost = prior is not None and cost_model is not None
	for analysis in analyses:
		record = records[analysis.engine_id]
		record, stopped = _acquisition_for_engine(
			analysis,
			actual_ledger,
			record,
			prior,
			cost_model,
			include_expected_cost and len(registrations) == 1,
		)
		records[analysis.engine_id] = record
		if stopped:
			return _finalize(
				action,
				case,
				selected_ids,
				selection,
				records,
				profile_report,
				profile_analysis,
				actual_ledger,
				domain_declarations,
				engine_revision_value,
				analysis_revision_value,
			)
	return _finalize(
		action,
		case,
		selected_ids,
		selection,
		records,
		profile_report,
		profile_analysis,
		actual_ledger,
		domain_declarations,
		engine_revision_value,
		analysis_revision_value,
	)


__all__ = [
	"AcquisitionPreflight",
	"AcquisitionSectionStatus",
	"DomainDeclaration",
	"EngineFiniteAnalysis",
	"EngineSelection",
	"EngineSufficiency",
	"ModelIdentity",
	"SufficiencyAnalysis",
	"TerminationKind",
	"analyze_sufficiency",
]
