#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Sufficient reasons, established constraint reasons, foil cubes, and permissive sets.

The generic explanation layer. It knows nothing about moral traditions, engines, or
premise keys; it operates on a classifier over a validated finite analysis background
and a supplied constraint. The adapter resolves the background and supplies the
classifier/validator. See ``README.md`` for the definitions and resource model.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Dict, FrozenSet, Hashable, Mapping, Optional, Sequence, Tuple

from .budget import BudgetExhausted, BudgetLedger, BudgetPool, BudgetUsage, ResourceBudget
from .classifier import Classifier
from .domain import Constraint, DeclaredDomain
from .space import Scan, _product_size, _scan_core
from .types import (
	ClaimStrength,
	FoilExclusionStatus,
	FoilReachabilityStatus,
	MinimalityStatus,
	PermissiveValueStatus,
	ReasonEstablishment,
	ReasonMode,
	ReasonScope,
	SuccessSemantics,
	SufficiencyKind,
)
from .validation import validate_classifier, validate_constraint, validate_domain
from .values import StructuralValidator, ValueValidator, value_key


class InvalidReasonInput(ValueError):
	"""A reason request is malformed or has an invalid argument."""


class AssessmentNotSufficient(ValueError):
	"""The supplied assessment is decided not sufficient for the requested target."""

	def __init__(self, target: str, sufficiency: SufficiencyKind) -> None:
		super().__init__(
			f"the supplied assessment is not sufficient for {target!r} ({sufficiency.value})"
		)
		self.target = target
		self.sufficiency = sufficiency


class CaseHasNoVerdict(InvalidReasonInput):
	"""The complete case point did not evaluate to a verdict."""


class TargetMismatch(InvalidReasonInput):
	"""A supplied target is not the verdict produced by the complete case."""


class UnreachableFoil(InvalidReasonInput):
	"""The declared foil is equal to the case/target or provably unreachable."""


def _accepted(kind: SufficiencyKind, semantics: SuccessSemantics) -> bool:
	if kind is SufficiencyKind.UNCONDITIONAL:
		return True
	if semantics is SuccessSemantics.CONDITIONAL_ON_SUCCESS:
		return kind is SufficiencyKind.CONDITIONAL_ONLY
	return False


def _freeze_failures(failures: Mapping[str, int]) -> Mapping[str, int]:
	copied: Dict[str, int] = {}
	for kind, count in failures.items():
		if not isinstance(kind, str) or not kind:
			raise TypeError("failure kinds must be non-empty strings")
		if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
			raise ValueError("failure counts must be positive integers")
		copied[kind] = count
	return MappingProxyType(copied)


def _string_tuple(values: Sequence[str], name: str) -> Tuple[str, ...]:
	result = tuple(values)
	for value in result:
		if not isinstance(value, str) or not value:
			raise TypeError(f"{name} must contain non-empty strings")
	if len(set(result)) != len(result):
		raise ValueError(f"{name} must be unique")
	return result


@dataclass(frozen=True)
class Reason:
	"""One sufficient reason: a point cube or an established value-set cube."""

	constraint: Constraint
	target: str
	establishment: ReasonEstablishment
	scope: ReasonScope
	sufficiency: SufficiencyKind
	minimality: MinimalityStatus
	claim_strength: ClaimStrength
	hypothetical_leaves: Tuple[str, ...] = ()
	failures: Mapping[str, int] = field(default_factory=dict)
	scans: int = 0

	def __post_init__(self) -> None:
		if not isinstance(self.constraint, Constraint):
			raise TypeError("constraint must be a Constraint")
		if not isinstance(self.target, str) or not self.target:
			raise ValueError("target must be a non-empty string")
		if not isinstance(self.establishment, ReasonEstablishment):
			raise TypeError("establishment must be a ReasonEstablishment")
		if not isinstance(self.scope, ReasonScope):
			raise TypeError("scope must be a ReasonScope")
		if self.sufficiency not in (
			SufficiencyKind.UNCONDITIONAL,
			SufficiencyKind.CONDITIONAL_ONLY,
		):
			raise ValueError("an emitted reason must be sufficient")
		if not isinstance(self.minimality, MinimalityStatus):
			raise TypeError("minimality must be a MinimalityStatus")
		if not isinstance(self.claim_strength, ClaimStrength):
			raise TypeError("claim_strength must be a ClaimStrength")
		if isinstance(self.scans, bool) or not isinstance(self.scans, int) or self.scans < 0:
			raise ValueError("scans must be a non-negative integer")
		failures = _freeze_failures(self.failures)
		if self.sufficiency is SufficiencyKind.UNCONDITIONAL and failures:
			raise ValueError("an unconditional reason cannot carry failures")
		if self.sufficiency is SufficiencyKind.CONDITIONAL_ONLY and not failures:
			raise ValueError("a conditional-only reason must carry failures")
		hypothetical = _string_tuple(self.hypothetical_leaves, "hypothetical_leaves")
		if self.establishment is ReasonEstablishment.ESTABLISHED_CONSTRAINT:
			if hypothetical:
				raise ValueError("an established reason has no hypothetical leaves")
		else:
			if not hypothetical:
				raise ValueError("a compatible completion needs a hypothetical leaf")
			for leaf in hypothetical:
				if leaf not in self.constraint.allowed:
					raise ValueError("a hypothetical leaf must be in the reason constraint")
				if len(self.constraint.allowed[leaf]) != 1:
					raise ValueError("a compatible completion must be a point cube")
			for leaf, values in self.constraint.allowed.items():
				if len(values) != 1:
					raise ValueError("a compatible completion must be a point cube")
		object.__setattr__(self, "failures", failures)
		object.__setattr__(self, "hypothetical_leaves", hypothetical)

	@property
	def literals(self) -> Mapping[str, Tuple[object, ...]]:
		return self.constraint.allowed

	@property
	def leaves(self) -> Tuple[str, ...]:
		return self.constraint.leaves

	@property
	def cardinality(self) -> int:
		return len(self.constraint.allowed)

	@property
	def failure_count(self) -> int:
		return sum(self.failures.values())


@dataclass(frozen=True)
class ReasonSet:
	"""One explanation family for one target and success standard."""

	scope: ReasonScope
	establishment: ReasonEstablishment
	success_semantics: SuccessSemantics
	target: str
	mode: ReasonMode
	reasons: Tuple[Reason, ...]
	complete: bool
	necessary_leaves: Optional[Tuple[str, ...]]
	minimum_cardinality: Optional[int]
	unknown_subsets: int
	candidate_visits: int
	cache_hits: int
	cache_misses: int
	scans: int
	budget_usage: BudgetUsage
	exhausted: bool
	exhausted_reason: Optional[str] = None
	note: str = ""

	def __post_init__(self) -> None:
		if not isinstance(self.scope, ReasonScope):
			raise TypeError("scope must be a ReasonScope")
		if not isinstance(self.establishment, ReasonEstablishment):
			raise TypeError("establishment must be a ReasonEstablishment")
		if not isinstance(self.success_semantics, SuccessSemantics):
			raise TypeError("success_semantics must be a SuccessSemantics")
		if not isinstance(self.mode, ReasonMode):
			raise TypeError("mode must be a ReasonMode")
		if not isinstance(self.target, str) or not self.target:
			raise ValueError("target must be a non-empty string")
		if not isinstance(self.reasons, tuple):
			raise TypeError("reasons must be a tuple")
		for reason in self.reasons:
			if not isinstance(reason, Reason):
				raise TypeError("reasons must contain Reason records")
			if reason.scope is not self.scope or reason.establishment is not self.establishment:
				raise ValueError("all reasons must share the report scope and establishment")
			if reason.target != self.target:
				raise ValueError("all reasons must share the report target")
			if reason.minimality is MinimalityStatus.NOT_MINIMAL:
				raise ValueError("a minimal-reason report cannot contain a non-minimal reason")
		if not isinstance(self.complete, bool) or not isinstance(self.exhausted, bool):
			raise TypeError("complete and exhausted must be booleans")
		if self.exhausted:
			if self.complete:
				raise ValueError("an exhausted report is not complete")
			if not self.exhausted_reason:
				raise ValueError("an exhausted report needs a reason")
		elif self.exhausted_reason is not None:
			raise ValueError("a non-exhausted report has no exhausted reason")
		for name in (
			"unknown_subsets",
			"candidate_visits",
			"cache_hits",
			"cache_misses",
			"scans",
		):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, int) or value < 0:
				raise ValueError(f"{name} must be a non-negative integer")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if self.complete:
			if any(
				reason.minimality is not MinimalityStatus.PROVEN_MINIMAL for reason in self.reasons
			):
				raise ValueError("a complete report needs proven-minimal reasons")
			if self.establishment is ReasonEstablishment.ESTABLISHED_CONSTRAINT and self.reasons:
				if self.necessary_leaves is None or self.minimum_cardinality is None:
					raise ValueError(
						"a complete nonempty established report needs necessary/minimum"
					)
			elif self.necessary_leaves is not None or self.minimum_cardinality is not None:
				raise ValueError("this complete report cannot claim necessary/minimum fields")
		else:
			if self.necessary_leaves is not None or self.minimum_cardinality is not None:
				raise ValueError("an incomplete report has no necessary/minimum fields")
		if self.necessary_leaves is not None:
			necessary = _string_tuple(self.necessary_leaves, "necessary_leaves")
			object.__setattr__(self, "necessary_leaves", necessary)
		if isinstance(self.minimum_cardinality, bool) or (
			self.minimum_cardinality is not None
			and (not isinstance(self.minimum_cardinality, int) or self.minimum_cardinality < 0)
		):
			raise ValueError("minimum_cardinality must be a non-negative integer or None")


@dataclass(frozen=True)
class FoilReason:
	"""One cube that excludes a declared foil."""

	constraint: Constraint
	foil: str
	target: Optional[str]
	target_sufficiency: Optional[SufficiencyKind]
	foil_exclusion: FoilExclusionStatus
	minimality: MinimalityStatus
	scope: ReasonScope
	claim_strength: ClaimStrength
	failures: Mapping[str, int] = field(default_factory=dict)
	scans: int = 0

	def __post_init__(self) -> None:
		if not isinstance(self.constraint, Constraint):
			raise TypeError("constraint must be a Constraint")
		if not isinstance(self.foil, str) or not self.foil:
			raise ValueError("foil must be a non-empty string")
		if self.target is not None and (not isinstance(self.target, str) or not self.target):
			raise ValueError("target must be a non-empty string or None")
		if self.target_sufficiency is not None and not isinstance(
			self.target_sufficiency, SufficiencyKind
		):
			raise TypeError("target_sufficiency must be a SufficiencyKind or None")
		if not isinstance(self.foil_exclusion, FoilExclusionStatus):
			raise TypeError("foil_exclusion must be a FoilExclusionStatus")
		if not isinstance(self.minimality, MinimalityStatus):
			raise TypeError("minimality must be a MinimalityStatus")
		if not isinstance(self.scope, ReasonScope):
			raise TypeError("scope must be a ReasonScope")
		if not isinstance(self.claim_strength, ClaimStrength):
			raise TypeError("claim_strength must be a ClaimStrength")
		object.__setattr__(self, "failures", _freeze_failures(self.failures))


@dataclass(frozen=True)
class FoilReport:
	"""The foil-excluding cubes for one case and foil."""

	scope: ReasonScope
	foil: str
	target: Optional[str]
	foil_reachability: FoilReachabilityStatus
	reasons: Tuple[FoilReason, ...]
	vacuous_reasons: Tuple[FoilReason, ...]
	complete: bool
	unknown_subsets: int
	candidate_visits: int
	cache_hits: int
	cache_misses: int
	scans: int
	budget_usage: BudgetUsage
	exhausted: bool
	exhausted_reason: Optional[str] = None
	note: str = ""

	def __post_init__(self) -> None:
		if not isinstance(self.scope, ReasonScope):
			raise TypeError("scope must be a ReasonScope")
		if not isinstance(self.foil, str) or not self.foil:
			raise ValueError("foil must be a non-empty string")
		if self.target is not None and (not isinstance(self.target, str) or not self.target):
			raise ValueError("target must be a non-empty string or None")
		if not isinstance(self.foil_reachability, FoilReachabilityStatus):
			raise TypeError("foil_reachability must be a FoilReachabilityStatus")
		if not isinstance(self.reasons, tuple) or not isinstance(self.vacuous_reasons, tuple):
			raise TypeError("reasons and vacuous_reasons must be tuples")
		for reason in self.reasons + self.vacuous_reasons:
			if not isinstance(reason, FoilReason):
				raise TypeError("foil reasons must be FoilReason records")
		if not isinstance(self.complete, bool) or not isinstance(self.exhausted, bool):
			raise TypeError("complete and exhausted must be booleans")
		if self.exhausted and self.complete:
			raise ValueError("an exhausted foil report is not complete")
		if self.exhausted and not self.exhausted_reason:
			raise ValueError("an exhausted foil report needs a reason")
		if not self.exhausted and self.exhausted_reason is not None:
			raise ValueError("a non-exhausted foil report has no exhausted reason")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		for name in (
			"unknown_subsets",
			"candidate_visits",
			"cache_hits",
			"cache_misses",
			"scans",
		):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, int) or value < 0:
				raise ValueError(f"{name} must be a non-negative integer")


@dataclass(frozen=True)
class PermissiveValue:
	"""The classification of one leaf value's slice."""

	value: object
	status: PermissiveValueStatus
	verdict: Optional[str]
	verdicts: Tuple[str, ...]
	failures: Mapping[str, int] = field(default_factory=dict)

	def __post_init__(self) -> None:
		if not isinstance(self.status, PermissiveValueStatus):
			raise TypeError("status must be a PermissiveValueStatus")
		if self.verdict is not None and (not isinstance(self.verdict, str) or not self.verdict):
			raise ValueError("verdict must be a non-empty string or None")
		verdicts = tuple(self.verdicts)
		if any(not isinstance(item, str) or not item for item in verdicts):
			raise ValueError("verdicts must be non-empty strings")
		object.__setattr__(self, "verdicts", verdicts)
		object.__setattr__(self, "failures", _freeze_failures(self.failures))


@dataclass(frozen=True)
class PermissiveResult:
	"""Maximal permissive single-leaf sets for one leaf."""

	leaf: str
	values: Tuple[PermissiveValue, ...]
	unconditional: Mapping[str, Tuple[object, ...]]
	conditional_only: Mapping[str, Tuple[object, ...]]
	failure_only: Tuple[object, ...]
	maximal_unconditional: Optional[Mapping[str, Tuple[object, ...]]]
	maximal_conditional: Optional[Mapping[str, Tuple[object, ...]]]
	complete: bool
	candidate_visits: int
	scans: int
	budget_usage: BudgetUsage
	exhausted: bool
	exhausted_reason: Optional[str] = None
	claim_strength: ClaimStrength = ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	note: str = ""

	def __post_init__(self) -> None:
		if not isinstance(self.leaf, str) or not self.leaf:
			raise ValueError("leaf must be a non-empty string")
		if not isinstance(self.values, tuple) or any(
			not isinstance(value, PermissiveValue) for value in self.values
		):
			raise TypeError("values must be a tuple of PermissiveValue records")
		for mapping in (
			self.unconditional,
			self.conditional_only,
			self.maximal_unconditional,
			self.maximal_conditional,
		):
			if mapping is not None and not isinstance(mapping, Mapping):
				raise TypeError("permissive maps must be mappings or None")
		if not isinstance(self.complete, bool) or not isinstance(self.exhausted, bool):
			raise TypeError("complete and exhausted must be booleans")
		if self.exhausted and self.complete:
			raise ValueError("an exhausted permissive result is not complete")
		if self.exhausted and not self.exhausted_reason:
			raise ValueError("an exhausted permissive result needs a reason")
		if not self.exhausted and self.exhausted_reason is not None:
			raise ValueError("a non-exhausted permissive result has no exhausted reason")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if not isinstance(self.claim_strength, ClaimStrength):
			raise TypeError("claim_strength must be a ClaimStrength")
		for name in ("candidate_visits", "scans"):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, int) or value < 0:
				raise ValueError(f"{name} must be a non-negative integer")
		for mapping in (self.unconditional, self.conditional_only):
			for verdict, values in mapping.items():
				if not isinstance(verdict, str) or not verdict:
					raise ValueError("permissive map keys must be verdict strings")
				if not isinstance(values, tuple):
					raise TypeError("permissive map values must be tuples")


class _Engine:
	"""Prepared explanation evidence for one classifier/domain/ledger operation."""

	def __init__(
		self,
		classifier: Classifier,
		domain: DeclaredDomain,
		ledger: BudgetLedger,
		validator: ValueValidator,
		*,
		max_cache_entries: int = 4096,
	) -> None:
		validate_classifier(classifier)
		validate_domain(domain, classifier, validator, ledger)
		self.classifier = classifier
		self.domain = domain
		self.ledger = ledger
		self.validator = validator
		self.cache: Dict[Constraint, Scan] = {}
		self.candidate_visits = 0
		self.cache_hits = 0
		self.cache_misses = 0
		self.scans = 0
		self.max_cache_entries = max_cache_entries
		self.cache_truncated = False
		total = _product_size([domain.values[leaf] for leaf in classifier.leaves], ledger)
		ledger.charge(BudgetPool.COMPLETIONS, total)
		self.analysis_product = total

	def evidence(self, constraint: Constraint) -> Scan:
		self.ledger.charge(BudgetPool.CANDIDATES)
		self.candidate_visits += 1
		cached = self.cache.get(constraint)
		if cached is not None:
			self.cache_hits += 1
			return cached
		self.ledger.charge(BudgetPool.SCANS)
		self.scans += 1
		self.cache_misses += 1
		scan = _scan_core(
			self.classifier,
			constraint,
			self.domain,
			self.ledger,
			charge_product=False,
		)
		if len(self.cache) < self.max_cache_entries:
			self.cache[constraint] = scan
		else:
			self.cache_truncated = True
		return scan

	def kind(self, scan: Scan, target: str, semantics: SuccessSemantics) -> SufficiencyKind:
		return scan.sufficiency(
			target, conditional=semantics is SuccessSemantics.CONDITIONAL_ON_SUCCESS
		)


def _snapshot(
	engine: _Engine, start_candidates: int, start_hits: int, start_misses: int, start_scans: int
) -> Dict[str, int]:
	return {
		"candidate_visits": engine.candidate_visits - start_candidates,
		"cache_hits": engine.cache_hits - start_hits,
		"cache_misses": engine.cache_misses - start_misses,
		"scans": engine.scans - start_scans,
	}


def _apply_evidence_failure(error: BudgetExhausted) -> None:
	if error.hard or error.terminated:
		raise error


def _make_reason(
	engine: _Engine,
	constraint: Constraint,
	scan: Scan,
	target: str,
	establishment: ReasonEstablishment,
	scope: ReasonScope,
	semantics: SuccessSemantics,
	minimality: MinimalityStatus,
	hypothetical: Tuple[str, ...] = (),
) -> Reason:
	kind = engine.kind(scan, target, semantics)
	return Reason(
		constraint=constraint,
		target=target,
		establishment=establishment,
		scope=scope,
		sufficiency=kind,
		minimality=minimality,
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		hypothetical_leaves=hypothetical,
		failures=dict(scan.failures),
		scans=engine.scans,
	)


def _minimality(
	engine: _Engine,
	constraint: Constraint,
	target: str,
	semantics: SuccessSemantics,
	restricted: FrozenSet[str],
) -> MinimalityStatus:
	unknown = False
	for leaf in constraint.allowed:
		if leaf in restricted:
			unknown = True
			continue
		trial = Constraint._from_frozen(
			{other: values for other, values in constraint.allowed.items() if other != leaf}
		)
		try:
			scan = engine.evidence(trial)
		except BudgetExhausted as error:
			if error.hard or error.terminated:
				unknown = True
				break
			unknown = True
			break
		kind = engine.kind(scan, target, semantics)
		if _accepted(kind, semantics):
			return MinimalityStatus.NOT_MINIMAL
		if kind is SufficiencyKind.UNKNOWN:
			unknown = True
		if engine.ledger.terminated:
			unknown = True
			break
	return MinimalityStatus.MINIMALITY_UNKNOWN if unknown else MinimalityStatus.PROVEN_MINIMAL


def _foil_minimality(
	engine: _Engine,
	constraint: Constraint,
	foil: str,
	restricted: FrozenSet[str],
) -> MinimalityStatus:
	unknown = False
	for leaf in constraint.allowed:
		if leaf in restricted:
			unknown = True
			continue
		trial = Constraint._from_frozen(
			{other: values for other, values in constraint.allowed.items() if other != leaf}
		)
		try:
			scan = engine.evidence(trial)
		except BudgetExhausted:
			unknown = True
			break
		if scan.status.value == "exhaustive" and foil not in scan.witnessed:
			return MinimalityStatus.NOT_MINIMAL
		if scan.status.value != "exhaustive":
			unknown = True
		if engine.ledger.terminated:
			unknown = True
			break
	return MinimalityStatus.MINIMALITY_UNKNOWN if unknown else MinimalityStatus.PROVEN_MINIMAL


def _reserve_reason(engine: _Engine) -> bool:
	try:
		engine.ledger.charge(BudgetPool.REASONS)
		return True
	except BudgetExhausted as error:
		if error.hard:
			raise
		return False


def _emit_reason(engine: _Engine, reserved: bool) -> bool:
	if reserved:
		return True
	try:
		engine.ledger.charge(BudgetPool.REASONS)
		return True
	except BudgetExhausted as error:
		if error.hard:
			raise
		return False


def _family_result(
	engine: _Engine,
	*,
	scope: ReasonScope,
	establishment: ReasonEstablishment,
	semantics: SuccessSemantics,
	target: str,
	mode: ReasonMode,
	reasons: list[Reason],
	complete: bool,
	unknown_subsets: int,
	start: Mapping[str, int],
	exhausted: bool,
	exhausted_reason: Optional[str],
	note: str,
) -> ReasonSet:
	counter = _snapshot(
		engine,
		start["candidate_visits"],
		start["cache_hits"],
		start["cache_misses"],
		start["scans"],
	)
	if engine.ledger.terminated and not exhausted:
		exhausted = True
		exhausted_reason = exhausted_reason or "budget"
	complete = (
		complete
		and not exhausted
		and all(reason.minimality is MinimalityStatus.PROVEN_MINIMAL for reason in reasons)
	)
	necessary: Optional[Tuple[str, ...]] = None
	minimum: Optional[int] = None
	if complete and reasons and establishment is ReasonEstablishment.ESTABLISHED_CONSTRAINT:
		common = set(reasons[0].leaves)
		for reason in reasons[1:]:
			common &= set(reason.leaves)
		necessary = tuple(leaf for leaf in engine.classifier.leaves if leaf in common)
		minimum = min(reason.cardinality for reason in reasons)
	return ReasonSet(
		scope=scope,
		establishment=establishment,
		success_semantics=semantics,
		target=target,
		mode=mode,
		reasons=tuple(reasons),
		complete=complete,
		necessary_leaves=necessary,
		minimum_cardinality=minimum,
		unknown_subsets=unknown_subsets,
		candidate_visits=counter["candidate_visits"],
		cache_hits=counter["cache_hits"],
		cache_misses=counter["cache_misses"],
		scans=counter["scans"],
		budget_usage=engine.ledger.usage(),
		exhausted=exhausted,
		exhausted_reason=exhausted_reason,
		note=note,
	)


def _start(engine: _Engine) -> Dict[str, int]:
	return {
		"candidate_visits": engine.candidate_visits,
		"cache_hits": engine.cache_hits,
		"cache_misses": engine.cache_misses,
		"scans": engine.scans,
	}


def _constraint_from_restrictions(
	restrictions: Sequence[Tuple[str, Tuple[object, ...]]],
) -> Constraint:
	return Constraint._from_frozen({leaf: values for leaf, values in restrictions})


def _enumerate_restrictions(
	engine: _Engine,
	mandatory: Sequence[Tuple[str, Tuple[object, ...]]],
	optional: Sequence[Tuple[str, Tuple[object, ...]]],
	target: str,
	semantics: SuccessSemantics,
	establishment: ReasonEstablishment,
	scope: ReasonScope,
	restricted: FrozenSet[str],
	start: Mapping[str, int],
	reserved: bool,
	anchor_scan: Optional[Scan],
	anchor_constraint: Optional[Constraint],
) -> Tuple[ReasonSet, bool]:
	reasons: list[Reason] = []
	blocking: list[FrozenSet[Tuple[str, Tuple[Hashable, ...]]]] = []
	unknown_subsets = 0
	complete = True
	exhausted = False
	exhausted_reason: Optional[str] = None
	used_reserved = False

	def key(
		literals: Sequence[Tuple[str, Tuple[object, ...]]],
	) -> FrozenSet[Tuple[str, Tuple[Hashable, ...]]]:
		return frozenset(
			(leaf, tuple(value_key(value) for value in values)) for leaf, values in literals
		)

	def visit(literals: Sequence[Tuple[str, Tuple[object, ...]]]) -> Tuple[bool, bool]:
		nonlocal unknown_subsets, complete, exhausted, exhausted_reason, used_reserved
		candidate_key = key(literals)
		if any(blocked <= candidate_key for blocked in blocking):
			return (True, False)
		constraint = _constraint_from_restrictions(literals)
		try:
			scan = engine.evidence(constraint)
		except BudgetExhausted as error:
			if error.hard or error.terminated:
				exhausted = True
				exhausted_reason = (
					"max_candidates" if error.pool is BudgetPool.CANDIDATES else error.pool.value
				)
				return (False, True)
			exhausted = True
			exhausted_reason = error.pool.value
			return (False, True)
		kind = engine.kind(scan, target, semantics)
		if kind is SufficiencyKind.UNKNOWN:
			unknown_subsets += 1
			complete = False
			if engine.ledger.terminated:
				exhausted = True
				exhausted_reason = "evaluations"
				return (False, True)
			return (False, False)
		if not _accepted(kind, semantics):
			return (False, False)
		blocking.append(candidate_key)
		minimality = _minimality(engine, constraint, target, semantics, restricted)
		if minimality is MinimalityStatus.NOT_MINIMAL:
			return (True, False)
		if engine.ledger.terminated and minimality is MinimalityStatus.MINIMALITY_UNKNOWN:
			complete = False
		reason = _make_reason(
			engine, constraint, scan, target, establishment, scope, semantics, minimality
		)
		if not used_reserved:
			if reserved:
				used_reserved = True
			elif not _emit_reason(engine, False):
				exhausted = True
				exhausted_reason = "max_reasons"
				return (True, True)
		elif not _emit_reason(engine, False):
			exhausted = True
			exhausted_reason = "max_reasons"
			return (True, True)
		reasons.append(reason)
		return (True, False)

	# Visit the current cube and all cubes adding later optional restrictions.
	def rec(start_index: int, literals: list[Tuple[str, Tuple[object, ...]]]) -> bool:
		nonlocal complete
		if exhausted:
			return False
		sufficient, stop = visit(literals)
		if stop:
			return False
		if sufficient:
			return True  # supersets are non-minimal; do not generate descendants
		for index in range(start_index, len(optional)):
			if not rec(index + 1, literals + [optional[index]]):
				return False
		return True

	root = list(mandatory)
	# The root with mandatory-only is a candidate; optional literals are added below.
	rec(0, root)

	if not reasons and reserved and anchor_scan is not None and anchor_constraint is not None:
		# Preserve the accounted anchor if the DFS stopped before reporting it.
		anchor_kind = engine.kind(anchor_scan, target, semantics)
		if _accepted(anchor_kind, semantics):
			reasons.append(
				_make_reason(
					engine,
					anchor_constraint,
					anchor_scan,
					target,
					establishment,
					scope,
					semantics,
					MinimalityStatus.MINIMALITY_UNKNOWN,
				)
			)
			used_reserved = True
			complete = False

	result = _family_result(
		engine,
		scope=scope,
		establishment=establishment,
		semantics=semantics,
		target=target,
		mode=ReasonMode.EXHAUSTIVE,
		reasons=reasons,
		complete=complete,
		unknown_subsets=unknown_subsets,
		start=start,
		exhausted=exhausted,
		exhausted_reason=exhausted_reason,
		note="bounded inclusion-minimal reasons",
	)
	return result, used_reserved


def _build_engine(
	classifier: Classifier,
	background: DeclaredDomain,
	ledger: Optional[BudgetLedger],
	budget: Optional[ResourceBudget],
	validator: Optional[ValueValidator],
) -> Tuple[_Engine, BudgetLedger]:
	if ledger is not None and budget is not None:
		raise ValueError("pass a ledger or a budget, not both")
	actual_ledger = ledger if ledger is not None else BudgetLedger(budget)
	actual_validator: ValueValidator = validator if validator is not None else StructuralValidator()
	return _Engine(classifier, background, actual_ledger, actual_validator), actual_ledger


def point_reasons(
	classifier: Classifier,
	case: Mapping[str, object],
	background: DeclaredDomain,
	*,
	target: Optional[str] = None,
	success_semantics: SuccessSemantics = SuccessSemantics.UNCONDITIONAL,
	mode: ReasonMode = ReasonMode.GREEDY,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
	restricted_leaves: FrozenSet[str] = frozenset(),
) -> ReasonSet:
	"""Return point sufficient reasons for a complete case over ``background``."""
	engine, actual_ledger = _build_engine(classifier, background, ledger, budget, validator)
	leaves = classifier.leaves
	if set(case) != set(leaves):
		raise InvalidReasonInput("the case must assign exactly every classifier leaf")
	full = Constraint.build({leaf: (case[leaf],) for leaf in leaves}, ledger=actual_ledger)
	validate_constraint(full, background, classifier, engine.validator, actual_ledger)
	start = _start(engine)
	try:
		anchor = engine.evidence(full)
	except BudgetExhausted as error:
		if error.hard or target is None:
			raise
		return _family_result(
			engine,
			scope=ReasonScope.CASE,
			establishment=ReasonEstablishment.ESTABLISHED_CONSTRAINT,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=True,
			exhausted_reason=error.pool.value,
			note="the case point could not be established",
		)
	if anchor.successful == 0:
		raise CaseHasNoVerdict("the complete case point did not evaluate to a verdict")
	verdict = next(iter(anchor.witnessed))
	if target is None:
		target = verdict
	elif target != verdict:
		raise TargetMismatch(f"the case verdict is {verdict!r}, not {target!r}")
	if not _accepted(engine.kind(anchor, target, success_semantics), success_semantics):
		raise CaseHasNoVerdict("the complete case point is not sufficient for the target")
	restrictions = [(leaf, full.allowed[leaf]) for leaf in leaves]
	mandatory = [(leaf, values) for leaf, values in restrictions if leaf in restricted_leaves]
	optional = [(leaf, values) for leaf, values in restrictions if leaf not in restricted_leaves]
	if mode is ReasonMode.GREEDY:
		reserved = _reserve_reason(engine)
		current = list(restrictions)
		unknown = not reserved or any(leaf in restricted_leaves for leaf in leaves)
		final_scan = anchor
		while not engine.ledger.terminated:
			changed = False
			for leaf in [item for item, _ in current]:
				if leaf in restricted_leaves:
					unknown = True
					continue
				trial_restrictions = [(item, values) for item, values in current if item != leaf]
				trial = _constraint_from_restrictions(trial_restrictions)
				try:
					trial_scan = engine.evidence(trial)
				except BudgetExhausted:
					unknown = True
					break
				kind = engine.kind(trial_scan, target, success_semantics)
				if _accepted(kind, success_semantics):
					current = trial_restrictions
					final_scan = trial_scan
					changed = True
					break
				if kind is SufficiencyKind.UNKNOWN:
					unknown = True
					if engine.ledger.terminated:
						break
			if engine.ledger.terminated or not changed:
				break
		final_constraint = _constraint_from_restrictions(current)
		minimality = (
			MinimalityStatus.PROVEN_MINIMAL
			if not unknown and not engine.ledger.terminated
			else MinimalityStatus.MINIMALITY_UNKNOWN
		)
		reason = _make_reason(
			engine,
			final_constraint,
			final_scan,
			target,
			ReasonEstablishment.ESTABLISHED_CONSTRAINT,
			ReasonScope.CASE,
			success_semantics,
			minimality,
		)
		return _family_result(
			engine,
			scope=ReasonScope.CASE,
			establishment=ReasonEstablishment.ESTABLISHED_CONSTRAINT,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[reason] if reserved else [],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=engine.ledger.terminated,
			exhausted_reason="max_evaluations" if engine.ledger.terminated else None,
			note="one greedy reason",
		)
	reserved = _reserve_reason(engine)
	result, _ = _enumerate_restrictions(
		engine,
		mandatory,
		optional,
		target,
		success_semantics,
		ReasonEstablishment.ESTABLISHED_CONSTRAINT,
		ReasonScope.CASE,
		restricted_leaves,
		start,
		reserved,
		anchor,
		full,
	)
	return result


def established_reasons(
	classifier: Classifier,
	supplied: Constraint,
	background: DeclaredDomain,
	target: str,
	*,
	success_semantics: SuccessSemantics = SuccessSemantics.UNCONDITIONAL,
	mode: ReasonMode = ReasonMode.GREEDY,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
	restricted_leaves: FrozenSet[str] = frozenset(),
) -> ReasonSet:
	"""Return established reasons obtained by removing supplied leaf constraints."""
	engine, actual_ledger = _build_engine(classifier, background, ledger, budget, validator)
	validate_constraint(supplied, background, classifier, engine.validator, actual_ledger)
	start = _start(engine)
	try:
		baseline = engine.evidence(supplied)
	except BudgetExhausted as error:
		if error.hard:
			raise
		return _family_result(
			engine,
			scope=ReasonScope.ASSESSMENT,
			establishment=ReasonEstablishment.ESTABLISHED_CONSTRAINT,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=True,
			exhausted_reason=error.pool.value,
			note="the supplied assessment could not be examined",
		)
	kind = engine.kind(baseline, target, success_semantics)
	if not _accepted(kind, success_semantics):
		if kind is SufficiencyKind.UNKNOWN:
			return _family_result(
				engine,
				scope=ReasonScope.ASSESSMENT,
				establishment=ReasonEstablishment.ESTABLISHED_CONSTRAINT,
				semantics=success_semantics,
				target=target,
				mode=mode,
				reasons=[],
				complete=False,
				unknown_subsets=1,
				start=start,
				exhausted=True,
				exhausted_reason="evaluations",
				note="the supplied assessment sufficiency is unknown",
			)
		raise AssessmentNotSufficient(target, kind)
	restrictions = [(leaf, supplied.allowed[leaf]) for leaf in supplied.leaves]
	mandatory = [(leaf, values) for leaf, values in restrictions if leaf in restricted_leaves]
	optional = [(leaf, values) for leaf, values in restrictions if leaf not in restricted_leaves]
	if mode is ReasonMode.GREEDY:
		reserved = _reserve_reason(engine)
		current = list(restrictions)
		unknown = not reserved or any(leaf in restricted_leaves for leaf in supplied.leaves)
		final_scan = baseline
		while not engine.ledger.terminated:
			changed = False
			for leaf in [item for item, _ in current]:
				if leaf in restricted_leaves:
					unknown = True
					continue
				trial_restrictions = [(item, values) for item, values in current if item != leaf]
				trial = _constraint_from_restrictions(trial_restrictions)
				try:
					trial_scan = engine.evidence(trial)
				except BudgetExhausted:
					unknown = True
					break
				trial_kind = engine.kind(trial_scan, target, success_semantics)
				if _accepted(trial_kind, success_semantics):
					current = trial_restrictions
					final_scan = trial_scan
					changed = True
					break
				if trial_kind is SufficiencyKind.UNKNOWN:
					unknown = True
					if engine.ledger.terminated:
						break
			if engine.ledger.terminated or not changed:
				break
		final_constraint = _constraint_from_restrictions(current)
		minimality = (
			MinimalityStatus.PROVEN_MINIMAL
			if not unknown and not engine.ledger.terminated
			else MinimalityStatus.MINIMALITY_UNKNOWN
		)
		reason = _make_reason(
			engine,
			final_constraint,
			final_scan,
			target,
			ReasonEstablishment.ESTABLISHED_CONSTRAINT,
			ReasonScope.ASSESSMENT,
			success_semantics,
			minimality,
		)
		return _family_result(
			engine,
			scope=ReasonScope.ASSESSMENT,
			establishment=ReasonEstablishment.ESTABLISHED_CONSTRAINT,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[reason] if reserved else [],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=engine.ledger.terminated,
			exhausted_reason="max_evaluations" if engine.ledger.terminated else None,
			note="one greedy established reason",
		)
	reserved = _reserve_reason(engine)
	result, _ = _enumerate_restrictions(
		engine,
		mandatory,
		optional,
		target,
		success_semantics,
		ReasonEstablishment.ESTABLISHED_CONSTRAINT,
		ReasonScope.ASSESSMENT,
		restricted_leaves,
		start,
		reserved,
		baseline,
		supplied,
	)
	return result


def compatible_completions(
	classifier: Classifier,
	supplied: Constraint,
	background: DeclaredDomain,
	target: str,
	*,
	success_semantics: SuccessSemantics = SuccessSemantics.UNCONDITIONAL,
	mode: ReasonMode = ReasonMode.GREEDY,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
	restricted_leaves: FrozenSet[str] = frozenset(),
) -> ReasonSet:
	"""Return hypothetical point cubes using values the supplied assessment allows."""
	engine, actual_ledger = _build_engine(classifier, background, ledger, budget, validator)
	validate_constraint(supplied, background, classifier, engine.validator, actual_ledger)
	start = _start(engine)
	try:
		baseline = engine.evidence(supplied)
	except BudgetExhausted as error:
		if error.hard:
			raise
		return _family_result(
			engine,
			scope=ReasonScope.ASSESSMENT,
			establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=True,
			exhausted_reason=error.pool.value,
			note="the supplied assessment could not be examined",
		)
	kind = engine.kind(baseline, target, success_semantics)
	if not _accepted(kind, success_semantics):
		if kind is SufficiencyKind.UNKNOWN:
			return _family_result(
				engine,
				scope=ReasonScope.ASSESSMENT,
				establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
				semantics=success_semantics,
				target=target,
				mode=mode,
				reasons=[],
				complete=False,
				unknown_subsets=1,
				start=start,
				exhausted=True,
				exhausted_reason="evaluations",
				note="the supplied assessment sufficiency is unknown",
			)
		raise AssessmentNotSufficient(target, kind)
	if not supplied.leaves:
		return _family_result(
			engine,
			scope=ReasonScope.ASSESSMENT,
			establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[],
			complete=True,
			unknown_subsets=0,
			start=start,
			exhausted=False,
			exhausted_reason=None,
			note="no supplied leaf to refine",
		)
	witnesses = baseline.witnesses.get(target)
	if witnesses is None:
		return _family_result(
			engine,
			scope=ReasonScope.ASSESSMENT,
			establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=engine.ledger.terminated,
			exhausted_reason="no target witness" if not engine.ledger.terminated else "evaluations",
			note="no successful target witness",
		)
	witness = witnesses
	restrictions = [(leaf, (witness[leaf],)) for leaf in supplied.leaves]
	if mode is ReasonMode.GREEDY:
		constraint = _constraint_from_restrictions(restrictions)
		try:
			scan = engine.evidence(constraint)
		except BudgetExhausted as error:
			if error.hard:
				raise
			return _family_result(
				engine,
				scope=ReasonScope.ASSESSMENT,
				establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
				semantics=success_semantics,
				target=target,
				mode=mode,
				reasons=[],
				complete=False,
				unknown_subsets=0,
				start=start,
				exhausted=True,
				exhausted_reason=error.pool.value,
				note="the compatible point cube could not be scanned",
			)
		kind = engine.kind(scan, target, success_semantics)
		if not _accepted(kind, success_semantics):
			return _family_result(
				engine,
				scope=ReasonScope.ASSESSMENT,
				establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
				semantics=success_semantics,
				target=target,
				mode=mode,
				reasons=[],
				complete=False,
				unknown_subsets=0,
				start=start,
				exhausted=False,
				exhausted_reason=None,
				note="the point refinement was not sufficient",
			)
		hypothetical = tuple(leaf for leaf in supplied.leaves if len(supplied.allowed[leaf]) > 1)
		if not hypothetical:
			return _family_result(
				engine,
				scope=ReasonScope.ASSESSMENT,
				establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
				semantics=success_semantics,
				target=target,
				mode=mode,
				reasons=[],
				complete=False,
				unknown_subsets=0,
				start=start,
				exhausted=False,
				exhausted_reason=None,
				note="no multi-valued supplied leaf",
			)
		reserved = _reserve_reason(engine)
		reason = _make_reason(
			engine,
			constraint,
			scan,
			target,
			ReasonEstablishment.COMPATIBLE_COMPLETION,
			ReasonScope.ASSESSMENT,
			success_semantics,
			MinimalityStatus.MINIMALITY_UNKNOWN,
			hypothetical,
		)
		return _family_result(
			engine,
			scope=ReasonScope.ASSESSMENT,
			establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
			semantics=success_semantics,
			target=target,
			mode=mode,
			reasons=[reason] if reserved else [],
			complete=False,
			unknown_subsets=0,
			start=start,
			exhausted=engine.ledger.terminated,
			exhausted_reason="max_evaluations" if engine.ledger.terminated else None,
			note="one compatible point refinement",
		)
	# Exhaustive point-cube enumeration with mandatory restricted leaves.
	mandatory = [(leaf, (witness[leaf],)) for leaf in supplied.leaves if leaf in restricted_leaves]
	optional = [
		(leaf, supplied.allowed[leaf]) for leaf in supplied.leaves if leaf not in restricted_leaves
	]
	reasons: list[Reason] = []
	blocking: list[FrozenSet[Tuple[str, Tuple[Hashable, ...]]]] = []
	unknown_subsets = 0
	complete = True
	exhausted = False
	exhausted_reason: Optional[str] = None

	def key(
		literals: Sequence[Tuple[str, Tuple[object, ...]]],
	) -> FrozenSet[Tuple[str, Tuple[Hashable, ...]]]:
		return frozenset(
			(leaf, tuple(value_key(value) for value in values)) for leaf, values in literals
		)

	def visit(literals: Sequence[Tuple[str, Tuple[object, ...]]]) -> Tuple[bool, bool]:
		nonlocal unknown_subsets, complete, exhausted, exhausted_reason
		candidate_key = key(literals)
		if any(blocked <= candidate_key for blocked in blocking):
			return (True, False)
		constraint = _constraint_from_restrictions(literals)
		try:
			scan = engine.evidence(constraint)
		except BudgetExhausted as error:
			exhausted = True
			exhausted_reason = error.pool.value
			return (False, True)
		kind = engine.kind(scan, target, success_semantics)
		if kind is SufficiencyKind.UNKNOWN:
			unknown_subsets += 1
			complete = False
			if engine.ledger.terminated:
				exhausted = True
				exhausted_reason = "evaluations"
				return (False, True)
			return (False, False)
		if not _accepted(kind, success_semantics):
			return (False, False)
		blocking.append(candidate_key)
		minimality = _minimality(engine, constraint, target, success_semantics, restricted_leaves)
		if minimality is MinimalityStatus.NOT_MINIMAL:
			return (True, False)
		hypothetical = tuple(leaf for leaf in constraint.allowed if len(supplied.allowed[leaf]) > 1)
		if not hypothetical:
			return (True, False)
		if not _emit_reason(engine, False):
			exhausted = True
			exhausted_reason = "max_reasons"
			return (True, True)
		reasons.append(
			_make_reason(
				engine,
				constraint,
				scan,
				target,
				ReasonEstablishment.COMPATIBLE_COMPLETION,
				ReasonScope.ASSESSMENT,
				success_semantics,
				minimality,
				hypothetical,
			)
		)
		return (True, False)

	def rec(start_index: int, literals: list[Tuple[str, Tuple[object, ...]]]) -> bool:
		if exhausted:
			return False
		sufficient, stop = visit(literals)
		if stop:
			return False
		if sufficient:
			return True
		for index in range(start_index, len(optional)):
			leaf, values = optional[index]
			for value in values:
				if not rec(index + 1, literals + [(leaf, (value,))]):
					return False
		return True

	rec(0, list(mandatory))
	result = _family_result(
		engine,
		scope=ReasonScope.ASSESSMENT,
		establishment=ReasonEstablishment.COMPATIBLE_COMPLETION,
		semantics=success_semantics,
		target=target,
		mode=ReasonMode.EXHAUSTIVE,
		reasons=reasons,
		complete=complete,
		unknown_subsets=unknown_subsets,
		start=start,
		exhausted=exhausted,
		exhausted_reason=exhausted_reason,
		note="bounded compatible point cubes; necessary/minimum not claimed",
	)
	return result


def foil_reasons(
	classifier: Classifier,
	case: Mapping[str, object],
	foil: str,
	background: DeclaredDomain,
	*,
	target: Optional[str] = None,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
	restricted_leaves: FrozenSet[str] = frozenset(),
) -> FoilReport:
	"""Return inclusion-minimal point cubes that exclude a declared foil (CASE scope)."""
	engine, actual_ledger = _build_engine(classifier, background, ledger, budget, validator)
	leaves = classifier.leaves
	if set(case) != set(leaves):
		raise InvalidReasonInput("the case must assign exactly every classifier leaf")
	if not isinstance(foil, str) or not foil:
		raise InvalidReasonInput("foil must be a non-empty verdict string")
	full = Constraint.build({leaf: (case[leaf],) for leaf in leaves}, ledger=actual_ledger)
	validate_constraint(full, background, classifier, engine.validator, actual_ledger)
	start = _start(engine)
	full_scan = engine.evidence(full)
	if full_scan.successful == 0:
		raise CaseHasNoVerdict("the complete case point did not evaluate to a verdict")
	case_verdict = next(iter(full_scan.witnessed))
	if foil == case_verdict:
		raise UnreachableFoil("the foil equals the case verdict")
	if target is not None and foil == target:
		raise UnreachableFoil("the foil equals the requested target")
	try:
		reach_scan = engine.evidence(Constraint._from_frozen({}))
	except BudgetExhausted as error:
		if error.hard:
			raise
		reach_scan = None
	if reach_scan is None or engine.ledger.terminated:
		reachability = FoilReachabilityStatus.UNKNOWN
	elif foil in reach_scan.witnessed:
		reachability = FoilReachabilityStatus.REACHABLE
	elif reach_scan.complete and not restricted_leaves:
		raise UnreachableFoil("the foil is unreachable over the fully resolved background")
	else:
		reachability = FoilReachabilityStatus.UNKNOWN
	if reachability is FoilReachabilityStatus.UNKNOWN:
		return FoilReport(
			scope=ReasonScope.CASE,
			foil=foil,
			target=target,
			foil_reachability=reachability,
			reasons=(),
			vacuous_reasons=(),
			complete=False,
			unknown_subsets=0,
			candidate_visits=engine.candidate_visits - start["candidate_visits"],
			cache_hits=engine.cache_hits - start["cache_hits"],
			cache_misses=engine.cache_misses - start["cache_misses"],
			scans=engine.scans - start["scans"],
			budget_usage=engine.ledger.usage(),
			exhausted=engine.ledger.terminated,
			exhausted_reason="evaluations" if engine.ledger.terminated else None,
			note="foil reachability is unknown; no global unreachability claim",
		)
	# Enumerate point cubes over the case, pruning supersets of excluding cubes.
	restrictions = [(leaf, full.allowed[leaf]) for leaf in leaves]
	mandatory = [(leaf, values) for leaf, values in restrictions if leaf in restricted_leaves]
	optional = [(leaf, values) for leaf, values in restrictions if leaf not in restricted_leaves]
	reasons: list[FoilReason] = []
	vacuous: list[FoilReason] = []
	blocking: list[FrozenSet[Tuple[str, Tuple[Hashable, ...]]]] = []
	unknown_subsets = 0
	complete = True
	exhausted = False
	exhausted_reason: Optional[str] = None

	def key(
		literals: Sequence[Tuple[str, Tuple[object, ...]]],
	) -> FrozenSet[Tuple[str, Tuple[Hashable, ...]]]:
		return frozenset(
			(leaf, tuple(value_key(value) for value in values)) for leaf, values in literals
		)

	def excludes(scan: Scan) -> bool:
		return scan.status.value == "exhaustive" and foil not in scan.witnessed

	def classify(scan: Scan) -> FoilExclusionStatus:
		if scan.status.value != "exhaustive":
			return FoilExclusionStatus.UNKNOWN
		if foil in scan.witnessed:
			return FoilExclusionStatus.FOIL_POSSIBLE
		if scan.successful == 0:
			return FoilExclusionStatus.FOIL_EXCLUDED_VACUOUSLY
		if scan.failures:
			return FoilExclusionStatus.FOIL_EXCLUDED_CONDITIONALLY
		return FoilExclusionStatus.FOIL_EXCLUDED_UNCONDITIONALLY

	def visit(literals: Sequence[Tuple[str, Tuple[object, ...]]]) -> Tuple[bool, bool]:
		nonlocal unknown_subsets, complete, exhausted, exhausted_reason
		candidate_key = key(literals)
		if any(blocked <= candidate_key for blocked in blocking):
			return (True, False)
		constraint = _constraint_from_restrictions(literals)
		try:
			scan = engine.evidence(constraint)
		except BudgetExhausted as error:
			exhausted = True
			exhausted_reason = error.pool.value
			return (False, True)
		status = classify(scan)
		if status is FoilExclusionStatus.UNKNOWN:
			unknown_subsets += 1
			complete = False
			if engine.ledger.terminated:
				exhausted = True
				exhausted_reason = "evaluations"
				return (False, True)
			return (False, False)
		if not excludes(scan):
			return (False, False)
		blocking.append(candidate_key)
		minimality = _foil_minimality(engine, constraint, foil, restricted_leaves)
		if minimality is MinimalityStatus.NOT_MINIMAL:
			return (True, False)
		target_sufficiency: Optional[SufficiencyKind] = None
		if target is not None:
			target_sufficiency = engine.kind(scan, target, SuccessSemantics.UNCONDITIONAL)
		reason = FoilReason(
			constraint=constraint,
			foil=foil,
			target=target,
			target_sufficiency=target_sufficiency,
			foil_exclusion=status,
			minimality=minimality,
			scope=ReasonScope.CASE,
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			failures=dict(scan.failures),
			scans=engine.scans,
		)
		if status is FoilExclusionStatus.FOIL_EXCLUDED_VACUOUSLY:
			vacuous.append(reason)
		else:
			reasons.append(reason)
		return (True, False)

	def rec(start_index: int, literals: list[Tuple[str, Tuple[object, ...]]]) -> bool:
		if exhausted:
			return False
		sufficient, stop = visit(literals)
		if stop:
			return False
		if sufficient:
			return True
		for index in range(start_index, len(optional)):
			if not rec(index + 1, literals + [optional[index]]):
				return False
		return True

	rec(0, list(mandatory))
	complete = (
		complete
		and not exhausted
		and all(
			reason.minimality is MinimalityStatus.PROVEN_MINIMAL for reason in reasons + vacuous
		)
	)
	return FoilReport(
		scope=ReasonScope.CASE,
		foil=foil,
		target=target,
		foil_reachability=reachability,
		reasons=tuple(reasons),
		vacuous_reasons=tuple(vacuous),
		complete=complete,
		unknown_subsets=unknown_subsets,
		candidate_visits=engine.candidate_visits - start["candidate_visits"],
		cache_hits=engine.cache_hits - start["cache_hits"],
		cache_misses=engine.cache_misses - start["cache_misses"],
		scans=engine.scans - start["scans"],
		budget_usage=engine.ledger.usage(),
		exhausted=exhausted,
		exhausted_reason=exhausted_reason,
		note="inclusion-minimal point cubes excluding the declared foil",
	)


def permissive_single_leaf(
	classifier: Classifier,
	leaf: str,
	background: DeclaredDomain,
	*,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
) -> PermissiveResult:
	"""Return maximal permissive single-leaf sets over a fully finite background."""
	engine, actual_ledger = _build_engine(classifier, background, ledger, budget, validator)
	if leaf not in background.values:
		raise InvalidReasonInput(f"{leaf}: unknown leaf")
	values: list[PermissiveValue] = []
	unconditional: Dict[str, list[object]] = {}
	conditional_only: Dict[str, list[object]] = {}
	failure_only: list[object] = []
	complete = True
	exhausted = False
	exhausted_reason: Optional[str] = None
	start = _start(engine)
	for value in background.values[leaf]:
		try:
			constraint = Constraint._from_frozen({leaf: (value,)})
			scan = engine.evidence(constraint)
		except BudgetExhausted as error:
			exhausted = True
			exhausted_reason = error.pool.value
			break
		if scan.status.value != "exhaustive":
			complete = False
			exhausted = True
			exhausted_reason = "evaluations"
			values.append(
				PermissiveValue(
					value=value,
					status=PermissiveValueStatus.UNKNOWN,
					verdict=None,
					verdicts=tuple(sorted(scan.witnessed)),
					failures=dict(scan.failures),
				)
			)
			break
		verdicts = tuple(sorted(scan.witnessed))
		if not verdicts:
			failure_only.append(value)
			values.append(
				PermissiveValue(
					value=value,
					status=PermissiveValueStatus.FAILURE_ONLY,
					verdict=None,
					verdicts=(),
					failures=dict(scan.failures),
				)
			)
		elif len(verdicts) > 1:
			values.append(
				PermissiveValue(
					value=value,
					status=PermissiveValueStatus.MULTIPLE_VERDICTS,
					verdict=None,
					verdicts=verdicts,
					failures=dict(scan.failures),
				)
			)
		else:
			verdict = verdicts[0]
			if scan.failures:
				conditional_only.setdefault(verdict, []).append(value)
			else:
				unconditional.setdefault(verdict, []).append(value)
			values.append(
				PermissiveValue(
					value=value,
					status=PermissiveValueStatus.SINGLE_VERDICT,
					verdict=verdict,
					verdicts=verdicts,
					failures=dict(scan.failures),
				)
			)
	uncond = {verdict: tuple(items) for verdict, items in unconditional.items()}
	cond = {verdict: tuple(items) for verdict, items in conditional_only.items()}
	max_uncond: Optional[Dict[str, Tuple[object, ...]]] = None
	max_cond: Optional[Dict[str, Tuple[object, ...]]] = None
	if complete:
		max_uncond = {verdict: tuple(items) for verdict, items in unconditional.items()}
		max_cond = {}
		for verdict, items in unconditional.items():
			union = list(items) + list(conditional_only.get(verdict, ())) + list(failure_only)
			max_cond[verdict] = tuple(union)
		for verdict, items in conditional_only.items():
			if verdict not in max_cond:
				max_cond[verdict] = tuple(list(items) + list(failure_only))
		# A verdict with only failure-only values has no target success; it is not a
		# maximal conditional set and is omitted.
	return PermissiveResult(
		leaf=leaf,
		values=tuple(values),
		unconditional=uncond,
		conditional_only=cond,
		failure_only=tuple(failure_only),
		maximal_unconditional=max_uncond,
		maximal_conditional=max_cond,
		complete=complete and not exhausted,
		candidate_visits=engine.candidate_visits - start["candidate_visits"],
		scans=engine.scans - start["scans"],
		budget_usage=engine.ledger.usage(),
		exhausted=exhausted,
		exhausted_reason=exhausted_reason,
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		note="single-leaf permissive sets; maximal maps only when complete",
	)


__all__ = [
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
