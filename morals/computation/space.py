#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Exact finite enumeration over a declared domain.

The scan evaluates every admissible completion, up to a cumulative evaluation cap.
It keeps successful verdicts and evaluation failures apart, records the first
witness of each verdict, and reports whether it finished. Sufficiency is only
claimed when the scan is exhaustive and the determination is unconditional.

A completed scan obeys the invariants that a truthful record must satisfy:
``evaluations`` equals successful evaluations plus failures, an exhaustive scan
evaluates every completion, witnessed verdicts and their first witnesses agree,
failure counts are positive, and an exhausted scan has no upper bound. For a
partial (exhausted) scan, a witnessed verdict different from a target **refutes**
both unconditional and conditional sufficiency for that target, and a witnessed
evaluation failure refutes unconditional sufficiency while conditional
sufficiency may remain unknown; these are known facts, not unknown conclusions.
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
from .types import ClaimStrength, Determination, ScanStatus, SufficiencyKind
from .validation import validate_classifier, validate_constraint, validate_domain
from .values import StructuralValidator, ValueValidator, freeze_assignment, value_key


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
		if self.exhausted_reason is not None and not isinstance(self.exhausted_reason, str):
			raise TypeError("exhausted_reason must be a string or None")
		for name in ("total_completions", "evaluations", "successful"):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, int) or value < 0:
				raise ValueError(f"{name} must be a non-negative integer")

		frozen_failures = dict(self.failures)
		for kind, count in frozen_failures.items():
			if not isinstance(kind, str) or not kind:
				raise ValueError("failure kinds must be non-empty strings")
			if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
				raise ValueError("failure counts must be positive integers")
		if self.evaluations != self.successful + sum(frozen_failures.values()):
			raise ValueError("evaluations must equal successful evaluations plus failures")
		if self.evaluations > self.total_completions:
			raise ValueError("evaluations cannot exceed total_completions")

		if self.status is ScanStatus.EXHAUSTIVE:
			if self.evaluations != self.total_completions:
				raise ValueError("an exhaustive scan evaluates every completion")
			if self.claim_strength is not ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN:
				raise ValueError("an exhaustive scan claims the declared domain")
		else:
			if self.evaluations >= self.total_completions:
				raise ValueError("an exhausted scan evaluated fewer than the total")
			if self.claim_strength is not ClaimStrength.EMPIRICAL:
				raise ValueError("an exhausted scan is empirical")
			if self.upper_bound is not None:
				raise ValueError("an exhausted scan has no upper bound")

		frozen_witnesses: Dict[str, Mapping[str, object]] = {}
		for verdict, assignment in self.witnesses.items():
			if not isinstance(verdict, str) or not verdict:
				raise ValueError("witness verdicts must be non-empty strings")
			frozen_witnesses[verdict] = freeze_assignment(assignment)
		witnessed = frozenset(self.witnessed)
		if set(frozen_witnesses) != set(witnessed):
			raise ValueError("witnesses must contain exactly one assignment per witnessed verdict")
		if self.successful < len(witnessed):
			raise ValueError(
				"successful evaluations must be at least the number of witnessed verdicts"
			)
		if self.successful > 0 and not witnessed:
			raise ValueError("a successful evaluation must witness a verdict")
		if self.successful == 0 and witnessed:
			raise ValueError("no witnessed verdicts when there are no successes")
		if self.status is ScanStatus.EXHAUSTIVE:
			if self.upper_bound is None or frozenset(self.upper_bound) != witnessed:
				raise ValueError("an exhaustive scan has the witnessed set as its upper bound")
			object.__setattr__(self, "upper_bound", frozenset(self.upper_bound))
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

	def sufficiency(self, target: str, conditional: bool = False) -> SufficiencyKind:
		"""Return the sufficiency kind of this scan for ``target``.

		The ``conditional`` flag selects the question. By default it asks about
		*unconditional* sufficiency over every admissible completion; with
		``conditional=True`` it asks about sufficiency over successful completions
		only. For an incomplete (exhausted) scan:

		- a witnessed verdict different from ``target`` is a known counterexample
		  and refutes both questions (``NOT_SUFFICIENT``);
		- a witnessed evaluation failure refutes unconditional sufficiency, while
		  conditional sufficiency may still be unknown;
		- otherwise the conclusion is unknown.
		"""
		determination = self.determination
		if determination is Determination.INCONSISTENT:
			return SufficiencyKind.INCONSISTENT
		if determination is Determination.UNKNOWN:
			if any(verdict != target for verdict in self.witnessed):
				return SufficiencyKind.NOT_SUFFICIENT
			if self.has_failures and not conditional:
				return SufficiencyKind.NOT_SUFFICIENT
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
		"""Return True/False if established, or None when the conclusion is unknown.

		``False`` means a counterexample is known: either another exhaustive verdict,
		a conditional-on-success result, a witnessed verdict different from
		``target`` in an incomplete scan, or (for the unconditional question) a
		witnessed evaluation failure. ``None`` means the scan did not finish and no
		counterexample has been witnessed for the selected question.
		"""
		kind = self.sufficiency(target, conditional=not require_unconditional)
		if kind is SufficiencyKind.UNKNOWN:
			return None
		if require_unconditional:
			return kind is SufficiencyKind.UNCONDITIONAL
		return kind in (SufficiencyKind.UNCONDITIONAL, SufficiencyKind.CONDITIONAL_ONLY)

	@classmethod
	def inconsistent(
		cls,
		*,
		claim_strength: ClaimStrength = ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		budget_usage: Optional[BudgetUsage] = None,
		exhausted_reason: Optional[str] = None,
	) -> "Scan":
		"""Return a scan representing an admissible set with no completion.

		This is the honest representation of a *valid* constraint whose intersection
		with its domain admits no completion. It is ``INCONSISTENT``, and
		``sufficiency`` reports ``INCONSISTENT`` for every target — never vacuous
		sufficiency. It is distinct from a malformed empty value-set, which raises
		``InconsistentConstraint`` at validation.
		"""
		usage = budget_usage if budget_usage is not None else BudgetUsage()
		return cls(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=0,
			evaluations=0,
			successful=0,
			failures={},
			witnessed=frozenset(),
			witnesses={},
			upper_bound=frozenset(),
			claim_strength=claim_strength,
			budget_usage=usage,
			exhausted_reason=exhausted_reason,
		)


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
	upper bound. A soft validation cap propagates ``BudgetExhausted`` (``hard=False``)
	without a partial ``Scan``, because no completion count or conclusion exists.
	"""
	if ledger is not None and budget is not None:
		raise ValueError("pass a ledger or a budget, not both")
	actual_ledger = ledger if ledger is not None else BudgetLedger(budget)
	actual_validator: ValueValidator = validator if validator is not None else StructuralValidator()
	validate_classifier(classifier)
	validate_domain(domain, classifier, actual_validator, actual_ledger)
	validate_constraint(constraint, domain, classifier, actual_validator, actual_ledger)
	return _scan_core(
		classifier,
		constraint,
		domain,
		actual_ledger,
		charge_product=True,
	)


def _scan_core(
	classifier: Classifier,
	constraint: Constraint,
	domain: DeclaredDomain,
	ledger: BudgetLedger,
	*,
	charge_product: bool,
) -> Scan:
	"""Enumerate a candidate already validated by the central authority.

	This is the trusted internal path shared by ``scan`` and the explanation
	engine. The caller must have validated the classifier, domain, and any
	constraint values before invoking it. When ``charge_product`` is false, the
	operation has already paid the analysis-background completion guard; the
	candidate is a sub-cube of that space.
	"""
	leaves = classifier.leaves
	leaf_names = set(leaves)
	for leaf in constraint.allowed:
		if leaf not in leaf_names:
			raise ValueError(f"{leaf}: the prevalidated constraint names an unknown leaf")
	per_leaf: list[Tuple[object, ...]] = []
	for leaf in leaves:
		allowed = constraint.allowed.get(leaf)
		if allowed is None:
			allowed = domain.values[leaf]
		if len(allowed) == 0:
			raise ValueError(f"{leaf}: the prevalidated constraint has no values")
		if leaf in constraint.allowed:
			# Integrity check for the trusted internal path: every candidate value
			# must come from the analysis domain. Public ``scan`` already validated
			# this; the check here prevents a private caller from widening a cube.
			# It is candidate-assembly work covered by the caller's candidate visit.
			domain_keys = {value_key(domain_value) for domain_value in domain.values[leaf]}
			for value in allowed:
				if value_key(value) not in domain_keys:
					raise ValueError(
						f"{leaf}: the prevalidated constraint value {value!r} is not in the domain"
					)
		per_leaf.append(allowed)
	total = _product_size(per_leaf, ledger)
	if charge_product:
		ledger.charge(BudgetPool.COMPLETIONS, total)

	witnessed: set[str] = set()
	witnesses: dict[str, Mapping[str, object]] = {}
	failures: Counter[str] = Counter()
	successful = 0
	evaluations = 0
	status = ScanStatus.EXHAUSTIVE
	exhausted_reason: Optional[str] = None

	for combo in itertools.product(*per_leaf):
		try:
			ledger.charge(BudgetPool.EVALUATIONS)
		except BudgetExhausted as error:
			if error.hard or error.terminated:
				raise
			status = ScanStatus.EXHAUSTED
			exhausted_reason = "max_evaluations"
			break
		assignment = _shared_assignment(leaves, combo)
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
		budget_usage=ledger.usage(),
		exhausted_reason=exhausted_reason,
	)


def _product_size(per_leaf: list[Tuple[object, ...]], ledger: BudgetLedger) -> int:
	"""Return the number of completions, short-circuiting before a huge multiply.

	The declared-domain and constraint values are already validated, so every leaf
	has at least one value. If the running product would exceed the completions
	cap, the function stops early and returns a sentinel greater than the cap, so
	the later ``charge`` fails without computing an astronomically large integer.

	``scan`` and ``relevance`` share this bounded computation; both charge the
	returned product once, as a hard ``completions`` guard, before examining it.
	"""
	max_completions = ledger.budget.max_completions
	total = 1
	for allowed in per_leaf:
		width = len(allowed)
		if max_completions is not None and total > max_completions // width:
			return max_completions + 1
		total *= width
	return total


def _shared_assignment(leaves: Tuple[str, ...], combo: Tuple[object, ...]) -> Mapping[str, object]:
	"""Return a read-only assignment sharing the already-frozen domain values.

	The values in ``combo`` come from the declared domain or constraint, which
	freeze them at construction, so no deep copy is needed here.
	"""
	return MappingProxyType(dict(zip(leaves, combo)))


__all__ = ["Scan", "scan"]
