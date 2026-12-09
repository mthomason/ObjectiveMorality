#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Three-valued conditional relevance over unresolved leaves.

A leaf is **unresolved** when more than one value is currently admissible for it,
whether it was left free or is constrained but not fixed. Exact and
singleton-constrained leaves are fixed and are not tested.

A leaf is **relevant** when there are two admissible completions that agree on
every other leaf, differ at this leaf, and produce two distinct **successful**
verdicts. It is **proven irrelevant** when the applicable declared finite domain
has been examined exhaustively and no such pair exists. It is **unknown** when
the evaluation budget stops the examination.

The algorithm streams contexts:

- only unresolved leaves are targets;
- for one target, every combination of the other unresolved leaves is fixed, and
  every allowed value of the target is evaluated against that same context;
- two distinct successful verdicts in one context are a witness pair, so the
  target stops immediately;
- completing every context with no pair proves verdict-irrelevance.

No Cartesian product or table of evaluated assignments is materialised. An
assignment is built only for the classifier call currently in flight; the first
successful assignment of a context is retained until a second verdict is found,
and a report stores at most one witness pair per relevant leaf.

**Failures.** A failure is not a verdict. A failed evaluation cannot witness
relevance, but failures are counted and exposed. An ``IRRELEVANT_PROVEN`` result
concerns successful verdicts only; it does not establish that the leaf cannot
affect evaluation success or unconditional determination. ``RelevanceReport``
exposes the failure counts and a ``failure_scope`` note when failures occurred.

**Accounting.** Validation, domain/constraint checks, and every evaluation share
the supplied ``BudgetLedger``. The admissible completion product is charged
**once**, as a hard ``completions`` guard, before any target is examined. Each
target's examination spans that whole product (every context times every target
value), so the operation's completion space is the product itself, not one
product per target. ``evaluations`` separately charges the actual classifier
calls, one unit before each call, at most ``v · D`` and fewer when a witness
stops a target. This matches ``scan()``, which streams its product but charges
it before enumeration, so relevance cannot examine a completion space that a
scan would refuse under the same budget. A point space with no unresolved leaves
charges the one completion it contains, as a point scan does. A soft
``evaluations`` exhaustion preserves completed leaf
results, marks the interrupted and remaining leaves ``UNKNOWN``, and performs no
further evaluations. A hard resource failure (including a completion product over
the cap) or an already-terminated operation propagates.

**Memory.** Let ``L`` be the number of classifier leaves, ``v`` unresolved
leaves, and ``K`` the failure kinds. The algorithm retains the input
domain/constraint/classifier, the partition tuples (O(L)), one in-flight
assignment (O(L)), one first-success assignment per context (O(L)), one witness
pair per relevant leaf (O(v·L) mapping entries plus the nested witness values it
freezes), and the failure counters (O(K)). It does not retain the context product
or a table of all assignments.
"""

from __future__ import annotations

import itertools
from collections import Counter
from dataclasses import dataclass
from types import MappingProxyType
from typing import Dict, Mapping, Optional, Tuple

from .budget import BudgetExhausted, BudgetLedger, BudgetPool, BudgetUsage, ResourceBudget
from .classifier import Classifier
from .domain import Constraint, DeclaredDomain
from .space import _product_size
from .types import RelevanceStatus
from .validation import validate_classifier, validate_constraint, validate_domain
from .values import StructuralValidator, ValueValidator, freeze_assignment, value_key


@dataclass(frozen=True)
class Relevance:
	"""One unresolved leaf's relevance result.

	A ``RELEVANT`` record carries the two admissible assignments and the two
	successful verdicts they produce. The assignments agree on every other leaf
	and differ at this leaf. The assignments are deep-frozen and the verdict pair
	is stored as a plain tuple, so later mutation of caller-owned objects cannot
	change the record. ``failure_count`` records failed evaluations observed during
	this leaf's examination. For ``UNKNOWN``, ``detail`` names the stop.
	"""

	leaf: str
	status: RelevanceStatus
	witness: Optional[Tuple[Mapping[str, object], Mapping[str, object]]] = None
	verdicts: Optional[Tuple[str, str]] = None
	failure_count: int = 0
	detail: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.leaf, str) or not self.leaf:
			raise TypeError("leaf must be a non-empty string")
		if not isinstance(self.status, RelevanceStatus):
			raise TypeError("status must be a RelevanceStatus")
		if isinstance(self.failure_count, bool) or not isinstance(self.failure_count, int):
			raise TypeError("failure_count must be an integer")
		if self.failure_count < 0:
			raise ValueError("failure_count must be non-negative")
		if self.detail is not None and not isinstance(self.detail, str):
			raise TypeError("detail must be a string or None")
		if self.status is RelevanceStatus.RELEVANT:
			if self.witness is None or not isinstance(self.witness, tuple):
				raise ValueError("a relevant leaf needs a witness pair")
			if len(self.witness) != 2:
				raise ValueError("a witness is exactly two assignments")
			if self.verdicts is None or not isinstance(self.verdicts, tuple):
				raise ValueError("a relevant leaf needs two witness verdicts as a tuple")
			if len(self.verdicts) != 2:
				raise ValueError("a witness is exactly two verdicts")
			verdicts = (self.verdicts[0], self.verdicts[1])
			if any(not isinstance(verdict, str) or not verdict for verdict in verdicts):
				raise ValueError("witness verdicts must be non-empty strings")
			if verdicts[0] == verdicts[1]:
				raise ValueError("witness verdicts must differ")
			first, second = self.witness
			if not isinstance(first, Mapping) or not isinstance(second, Mapping):
				raise TypeError("witness assignments must be mappings")
			first_frozen = freeze_assignment(first)
			second_frozen = freeze_assignment(second)
			if set(first_frozen) != set(second_frozen):
				raise ValueError("witness assignments must cover the same leaves")
			if self.leaf not in first_frozen:
				raise ValueError("witness assignments must contain the target leaf")
			if value_key(first_frozen[self.leaf]) == value_key(second_frozen[self.leaf]):
				raise ValueError("witness assignments must differ at the target leaf")
			for leaf in first_frozen:
				if leaf == self.leaf:
					continue
				if value_key(first_frozen[leaf]) != value_key(second_frozen[leaf]):
					raise ValueError("witness assignments must agree on every other leaf")
			object.__setattr__(self, "witness", (first_frozen, second_frozen))
			object.__setattr__(self, "verdicts", verdicts)
		else:
			if self.witness is not None:
				raise ValueError("only a relevant leaf carries a witness")
			if self.verdicts is not None:
				raise ValueError("only a relevant leaf carries witness verdicts")
			if self.status is RelevanceStatus.UNKNOWN:
				if not isinstance(self.detail, str) or not self.detail:
					raise ValueError("an unknown relevance result needs a detail")


@dataclass(frozen=True)
class RelevanceReport:
	"""The relevance result for every unresolved leaf of one analysis."""

	per_leaf: Mapping[str, Relevance]
	complete: bool
	evaluations: int
	exhausted: bool
	budget_usage: BudgetUsage
	failures: Mapping[str, int]
	leaves: Tuple[str, ...]
	unresolved_leaves: Tuple[str, ...]
	fixed_leaves: Tuple[str, ...]
	exhausted_reason: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.per_leaf, Mapping):
			raise TypeError("per_leaf must be a mapping")
		if not isinstance(self.complete, bool):
			raise TypeError("complete must be a boolean")
		if not isinstance(self.exhausted, bool):
			raise TypeError("exhausted must be a boolean")
		if isinstance(self.evaluations, bool) or not isinstance(self.evaluations, int):
			raise TypeError("evaluations must be an integer")
		if self.evaluations < 0:
			raise ValueError("evaluations must be non-negative")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if self.exhausted_reason is not None and not isinstance(self.exhausted_reason, str):
			raise TypeError("exhausted_reason must be a string or None")
		if self.exhausted:
			if not self.exhausted_reason:
				raise ValueError("an exhausted relevance report needs a reason")
			if self.complete:
				raise ValueError("an exhausted relevance report is not complete")
		elif self.exhausted_reason is not None:
			raise ValueError("a non-exhausted report has no exhausted reason")

		leaves = _string_tuple(self.leaves, "leaves")
		unresolved = _string_tuple(self.unresolved_leaves, "unresolved_leaves")
		fixed = _string_tuple(self.fixed_leaves, "fixed_leaves")
		if len(set(leaves)) != len(leaves):
			raise ValueError("leaves must be unique")
		if set(unresolved) | set(fixed) != set(leaves):
			raise ValueError("unresolved and fixed leaves must partition the declared leaves")
		if set(unresolved) & set(fixed):
			raise ValueError("unresolved and fixed leaves must be disjoint")
		if len(set(unresolved)) != len(unresolved) or len(set(fixed)) != len(fixed):
			raise ValueError("unresolved and fixed leaves must be unique")

		results: Dict[str, Relevance] = {}
		for leaf, result in self.per_leaf.items():
			if not isinstance(leaf, str) or not leaf:
				raise TypeError("per_leaf keys must be non-empty strings")
			if not isinstance(result, Relevance):
				raise TypeError("per_leaf values must be Relevance records")
			if result.leaf != leaf:
				raise ValueError("a relevance record must name its per_leaf key")
			results[leaf] = result
		if set(results) != set(unresolved):
			raise ValueError("per_leaf must contain exactly one result per unresolved leaf")
		for result in results.values():
			if result.status is not RelevanceStatus.RELEVANT:
				continue
			assert result.witness is not None
			for assignment in result.witness:
				if set(assignment) != set(leaves):
					raise ValueError("a relevance witness must cover exactly the declared leaves")
		unknown = any(result.status is RelevanceStatus.UNKNOWN for result in results.values())
		if unknown and self.complete:
			raise ValueError("a complete relevance report cannot contain an unknown leaf")
		if not unknown and not self.complete:
			raise ValueError("every unresolved leaf is resolved, so the report is complete")
		if unknown and not self.exhausted:
			raise ValueError("an unknown leaf requires an exhausted examination")
		if self.exhausted and not unknown:
			raise ValueError("an exhausted report needs an unknown leaf")

		failures: Dict[str, int] = {}
		for kind, count in self.failures.items():
			if not isinstance(kind, str) or not kind:
				raise ValueError("failure kinds must be non-empty strings")
			if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
				raise ValueError("failure counts must be positive integers")
			failures[kind] = count
		if sum(failures.values()) > self.evaluations:
			raise ValueError("failures cannot exceed evaluations")
		if sum(result.failure_count for result in results.values()) != sum(failures.values()):
			raise ValueError("per-leaf failure counts must sum to the aggregate failures")

		object.__setattr__(self, "per_leaf", MappingProxyType(results))
		object.__setattr__(self, "failures", MappingProxyType(failures))
		object.__setattr__(self, "leaves", leaves)
		object.__setattr__(self, "unresolved_leaves", unresolved)
		object.__setattr__(self, "fixed_leaves", fixed)

	@property
	def has_failures(self) -> bool:
		return bool(self.failures)

	@property
	def failure_scope(self) -> Optional[str]:
		"""Return the scope limitation when failures occurred, or None."""
		if not self.failures:
			return None
		return (
			"relevance covers successful verdicts only; failed evaluations occurred, "
			"so IRRELEVANT_PROVEN does not establish irrelevance for evaluation "
			"success or unconditional determination, and leaf-level irrelevance does "
			"not by itself establish a unique successful verdict when the successful "
			"domain is disconnected"
		)

	def statuses(self) -> Dict[str, str]:
		"""Return a leaf-to-status-value mapping in unresolved-leaf order."""
		return {leaf: result.status.value for leaf, result in self.per_leaf.items()}


def _string_tuple(values: Tuple[str, ...], name: str) -> Tuple[str, ...]:
	if not isinstance(values, tuple):
		raise TypeError(f"{name} must be a tuple")
	for value in values:
		if not isinstance(value, str) or not value:
			raise TypeError(f"{name} must contain non-empty strings")
	return tuple(values)


def _assignment(leaves: Tuple[str, ...], values: Mapping[str, object]) -> Mapping[str, object]:
	"""Build an n-wide read-only assignment sharing the frozen values."""
	return MappingProxyType({leaf: values[leaf] for leaf in leaves})


def relevance(
	classifier: Classifier,
	constraint: Constraint,
	domain: DeclaredDomain,
	ledger: Optional[BudgetLedger] = None,
	*,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
) -> RelevanceReport:
	"""Return three-valued conditional relevance over the unresolved leaves.

	Pass a shared ``ledger`` to keep validation, construction, and evaluation
	cumulative across one analysis operation, or a fresh ``budget`` for a standalone
	operation. With neither, a provisional ledger is created. The admissible
	product is charged once as a hard ``completions`` guard before any target is
	examined; each classifier call then charges ``evaluations``. A soft evaluation
	exhaustion returns an honest partial report: completed leaf results are kept,
	the interrupted target and all later unresolved leaves are ``UNKNOWN``, and no
	further evaluation occurs. A product over the completions cap, other hard
	exhaustion, and an already-terminated ledger propagate.

	The statuses concern successful verdicts. Failure counts and
	``RelevanceReport.failure_scope`` record the separate success/unconditional
	question; a failed evaluation is never a relevance witness.
	"""
	if ledger is not None and budget is not None:
		raise ValueError("pass a ledger or a budget, not both")
	actual_ledger = ledger if ledger is not None else BudgetLedger(budget)
	actual_ledger.ensure_active()
	actual_validator: ValueValidator = validator if validator is not None else StructuralValidator()
	validate_classifier(classifier)
	validate_domain(domain, classifier, actual_validator, actual_ledger)
	validate_constraint(constraint, domain, classifier, actual_validator, actual_ledger)

	leaves = classifier.leaves
	allowed: Dict[str, Tuple[object, ...]] = {
		leaf: constraint.allowed.get(leaf, domain.values[leaf]) for leaf in leaves
	}
	admissible_product = _product_size([allowed[leaf] for leaf in leaves], actual_ledger)
	actual_ledger.charge(BudgetPool.COMPLETIONS, admissible_product)
	unresolved = tuple(leaf for leaf in leaves if len(allowed[leaf]) > 1)
	fixed = tuple(leaf for leaf in leaves if len(allowed[leaf]) == 1)
	fixed_values: Dict[str, object] = {leaf: allowed[leaf][0] for leaf in fixed}

	results: Dict[str, Relevance] = {}
	failures: Counter[str] = Counter()
	evaluations = 0
	exhausted = False
	exhausted_reason: Optional[str] = None

	for target_index, target in enumerate(unresolved):
		others = tuple(leaf for leaf in unresolved if leaf != target)
		other_values = [allowed[leaf] for leaf in others]
		target_values = allowed[target]
		witness: Optional[Tuple[Mapping[str, object], Mapping[str, object]]] = None
		witness_verdicts: Optional[Tuple[str, str]] = None
		target_failures = 0
		abandoned = False

		for combo in itertools.product(*other_values):
			base: Dict[str, object] = dict(fixed_values)
			base.update(dict(zip(others, combo)))
			first_verdict: Optional[str] = None
			first_assignment: Optional[Mapping[str, object]] = None
			for value in target_values:
				try:
					actual_ledger.charge(BudgetPool.EVALUATIONS)
				except BudgetExhausted as error:
					if error.hard or error.terminated:
						raise
					exhausted = True
					exhausted_reason = "max_evaluations"
					abandoned = True
					break
				values = dict(base)
				values[target] = value
				assignment = _assignment(leaves, values)
				result = classifier.evaluate(assignment)
				evaluations += 1
				if result.ok:
					assert result.value is not None
					if first_verdict is None:
						first_verdict = result.value
						first_assignment = assignment
					elif result.value != first_verdict:
						assert first_assignment is not None
						witness = (first_assignment, assignment)
						witness_verdicts = (first_verdict, result.value)
						break
				else:
					assert result.failure_kind is not None
					failures[result.failure_kind] += 1
					target_failures += 1
			if witness is not None or abandoned:
				break

		if witness is not None:
			assert witness_verdicts is not None
			results[target] = Relevance(
				leaf=target,
				status=RelevanceStatus.RELEVANT,
				witness=witness,
				verdicts=witness_verdicts,
				failure_count=target_failures,
			)
			continue
		if abandoned:
			results[target] = Relevance(
				leaf=target,
				status=RelevanceStatus.UNKNOWN,
				failure_count=target_failures,
				detail="max_evaluations",
			)
			for remaining in unresolved[target_index + 1 :]:
				results[remaining] = Relevance(
					leaf=remaining,
					status=RelevanceStatus.UNKNOWN,
					detail="max_evaluations",
				)
			break
		detail: Optional[str] = None
		if target_failures:
			detail = (
				"verdict-irrelevant among successful completions; failures observed, "
				"so success and unconditional determination are not covered"
			)
		results[target] = Relevance(
			leaf=target,
			status=RelevanceStatus.IRRELEVANT_PROVEN,
			failure_count=target_failures,
			detail=detail,
		)

	return RelevanceReport(
		per_leaf={leaf: results[leaf] for leaf in unresolved},
		complete=not exhausted,
		evaluations=evaluations,
		exhausted=exhausted,
		budget_usage=actual_ledger.usage(),
		failures=dict(failures),
		leaves=leaves,
		unresolved_leaves=unresolved,
		fixed_leaves=fixed,
		exhausted_reason=exhausted_reason,
	)


__all__ = ["Relevance", "RelevanceReport", "relevance"]
