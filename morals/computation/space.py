#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Exact finite enumeration over a declared domain.

The scan evaluates every admissible completion, up to a cumulative evaluation cap.
It keeps successful verdicts and evaluation failures apart, records the first
witness of each verdict, and reports whether it finished. Sufficiency is only
claimed when the scan is exhaustive and the determination is unconditional; a
singleton witnessed verdict under an incomplete scan proves nothing.
"""

from __future__ import annotations

import itertools
from collections import Counter
from dataclasses import dataclass
from types import MappingProxyType
from typing import Dict, FrozenSet, Mapping, Optional, Tuple

from .budget import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	ResourceBudget,
)
from .classifier import Classifier
from .domain import Constraint, DeclaredDomain
from .types import (
	ClaimStrength,
	Determination,
	ScanStatus,
	SufficiencyKind,
)
from .validation import validate_classifier, validate_constraint, validate_domain
from .values import StructuralValidator, ValueValidator


@dataclass(frozen=True)
class Scan:
	"""The result of enumerating a declared finite domain."""

	status: ScanStatus
	total_completions: int
	evaluations: int
	successful: int
	failures: Mapping[str, int]
	witnessed: FrozenSet[str]
	witnesses: Mapping[str, Mapping[str, object]]
	upper_bound: Optional[FrozenSet[str]]
	claim_strength: ClaimStrength
	budget_usage: BudgetUsage
	exhausted_reason: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.status, ScanStatus):
			raise TypeError("status must be a ScanStatus")
		if not isinstance(self.claim_strength, ClaimStrength):
			raise TypeError("claim_strength must be a ClaimStrength")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		for name in ("total_completions", "evaluations", "successful"):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, int) or value < 0:
				raise ValueError(f"{name} must be a non-negative integer")
		frozen_failures = dict(self.failures)
		for kind, count in frozen_failures.items():
			if not isinstance(kind, str) or not kind:
				raise ValueError("failure kinds must be non-empty strings")
			if isinstance(count, bool) or not isinstance(count, int) or count < 0:
				raise ValueError("failure counts must be non-negative integers")
		if self.evaluations != self.successful + sum(frozen_failures.values()):
			raise ValueError("evaluations must equal successful evaluations plus failures")
		if self.total_completions < self.evaluations:
			raise ValueError("evaluations cannot exceed total_completions")
		frozen_witnesses: Dict[str, Mapping[str, object]] = {}
		for verdict, assignment in self.witnesses.items():
			if not isinstance(verdict, str) or not verdict:
				raise ValueError("witness verdicts must be non-empty strings")
			frozen_witnesses[verdict] = MappingProxyType(dict(assignment))
		witnessed = frozenset(self.witnessed)
		if set(frozen_witnesses) != set(witnessed):
			raise ValueError("witnesses must contain exactly one assignment per witnessed verdict")
		if self.status is ScanStatus.EXHAUSTIVE:
			if self.upper_bound is None or frozenset(self.upper_bound) != witnessed:
				raise ValueError("an exhaustive scan has the witnessed set as its upper bound")
			object.__setattr__(self, "upper_bound", frozenset(self.upper_bound))
		elif self.upper_bound is not None:
			raise ValueError("an exhausted scan has no upper bound")
		object.__setattr__(self, "failures", MappingProxyType(frozen_failures))
		object.__setattr__(self, "witnessed", witnessed)
		object.__setattr__(self, "witnesses", MappingProxyType(frozen_witnesses))

	@property
	def complete(self) -> bool:
		return self.status is ScanStatus.EXHAUSTIVE

	@property
	def has_failures(self) -> bool:
		return bool(self.failures)

	@property
	def determination(self) -> Determination:
		if self.total_completions == 0:
			return Determination.INCONSISTENT
		if self.status is not ScanStatus.EXHAUSTIVE:
			return Determination.UNKNOWN
		if self.successful == 0:
			return Determination.NOT_DETERMINED
		if len(self.witnessed) != 1:
			return Determination.NOT_DETERMINED
		if self.failures:
			return Determination.CONDITIONAL_ON_SUCCESS
		return Determination.UNCONDITIONAL

	@property
	def determined(self) -> bool:
		"""True only for unconditional determination."""
		return self.determination is Determination.UNCONDITIONAL

	@property
	def determined_conditional(self) -> bool:
		"""True when a unique verdict is determined, possibly only on success."""
		return self.determination in (
			Determination.UNCONDITIONAL,
			Determination.CONDITIONAL_ON_SUCCESS,
		)

	def sufficiency(self, target: str) -> SufficiencyKind:
		"""Return the sufficiency kind of this scan for ``target``."""
		determination = self.determination
		if determination is Determination.INCONSISTENT:
			return SufficiencyKind.INCONSISTENT
		if determination is Determination.UNKNOWN:
			return SufficiencyKind.UNKNOWN
		if len(self.witnessed) != 1:
			return SufficiencyKind.NOT_SUFFICIENT
		sole = next(iter(self.witnessed))
		if sole != target:
			return SufficiencyKind.NOT_SUFFICIENT
		if determination is Determination.UNCONDITIONAL:
			return SufficiencyKind.UNCONDITIONAL
		if determination is Determination.CONDITIONAL_ON_SUCCESS:
			return SufficiencyKind.CONDITIONAL_ONLY
		return SufficiencyKind.NOT_SUFFICIENT

	def sufficient_for(self, target: str, require_unconditional: bool = True) -> Optional[bool]:
		"""Return True/False if established, or None when the scan is incomplete."""
		kind = self.sufficiency(target)
		if kind is SufficiencyKind.UNKNOWN:
			return None
		if require_unconditional:
			return kind is SufficiencyKind.UNCONDITIONAL
		return kind in (SufficiencyKind.UNCONDITIONAL, SufficiencyKind.CONDITIONAL_ONLY)


def scan(
	classifier: Classifier,
	constraint: Constraint,
	domain: DeclaredDomain,
	ledger: Optional[BudgetLedger] = None,
	*,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
) -> Scan:
	"""Evaluate every admissible completion, charging a cumulative ledger.

	Pass either a shared ``ledger`` (for cumulative accounting across
	sub-operations) or a ``budget`` (a fresh ledger is created). Validation charges
	are made before each value is examined; the product is charged as a hard
	``completions`` cost before enumeration; each evaluation is charged before the
	classifier is called. A soft evaluation cap yields an exhausted scan with no
	upper bound.
	"""
	if ledger is not None and budget is not None:
		raise ValueError("pass a ledger or a budget, not both")
	actual_ledger = ledger if ledger is not None else BudgetLedger(budget)
	actual_validator: ValueValidator = validator if validator is not None else StructuralValidator()
	validate_classifier(classifier)
	validate_domain(domain, classifier, actual_validator, actual_ledger)
	validate_constraint(constraint, domain, classifier, actual_validator, actual_ledger)

	leaves = classifier.leaves
	per_leaf: list[Tuple[object, ...]] = []
	for leaf in leaves:
		allowed = constraint.allowed.get(leaf)
		if allowed is None:
			allowed = domain.values[leaf]
		per_leaf.append(allowed)
	total = 1
	for allowed in per_leaf:
		total *= len(allowed)
	actual_ledger.charge(BudgetPool.COMPLETIONS, total)

	if total == 0:
		return Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=0,
			evaluations=0,
			successful=0,
			failures={},
			witnessed=frozenset(),
			witnesses={},
			upper_bound=frozenset(),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=actual_ledger.usage(),
			exhausted_reason="empty domain: no admissible completion",
		)

	witnessed: set[str] = set()
	witnesses: dict[str, Mapping[str, object]] = {}
	failures: Counter[str] = Counter()
	successful = 0
	evaluations = 0
	status = ScanStatus.EXHAUSTIVE
	exhausted_reason: Optional[str] = None

	for combo in itertools.product(*per_leaf):
		try:
			actual_ledger.charge(BudgetPool.EVALUATIONS)
		except BudgetExhausted as error:
			if error.hard:
				raise
			status = ScanStatus.EXHAUSTED
			exhausted_reason = "max_evaluations"
			break
		assignment: Mapping[str, object] = MappingProxyType(dict(zip(leaves, combo)))
		result = classifier.evaluate(assignment)
		evaluations += 1
		if result.ok:
			successful += 1
			assert result.value is not None
			witnessed.add(result.value)
			if result.value not in witnesses:
				witnesses[result.value] = assignment
		else:
			assert result.failure_kind is not None
			failures[result.failure_kind] += 1

	upper_bound = frozenset(witnessed) if status is ScanStatus.EXHAUSTIVE else None
	claim_strength = (
		ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
		if status is ScanStatus.EXHAUSTIVE
		else ClaimStrength.EMPIRICAL
	)
	return Scan(
		status=status,
		total_completions=total,
		evaluations=evaluations,
		successful=successful,
		failures=dict(failures),
		witnessed=frozenset(witnessed),
		witnesses=witnesses,
		upper_bound=upper_bound,
		claim_strength=claim_strength,
		budget_usage=actual_ledger.usage(),
		exhausted_reason=exhausted_reason,
	)


__all__ = ["Scan", "scan"]
