#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Adaptive acquisition over a finite classification problem.

The acquisition layer chooses which unresolved leaf to reveal next. It is
model-free by default: ``minimax_acquisition`` reports a structural worst-case
depth and never invents a probability. Expected cost and information gain are
available only when the caller supplies an explicit :class:`Prior` and
:class:`CostModel`.

A failure is not a verdict. Unconditional acquisition requires every admissible
completion to succeed and yield the same verdict; conditional-on-success
acquisition is a separate question over successful completions only. The two
questions are never merged, and a zero-success branch invalidates unconditional
viability even if it contributes no probability mass.

All exact state exploration is lazy and memory-budgeted through the cumulative
``BudgetLedger``. ``states`` is a hard guard; ``evaluations`` and ``validations``
remain soft. A fully fixed assignment is evaluated once. A wider state is
assembled from its children, so the classifier is not re-run over every
sub-product.
"""

from __future__ import annotations

import itertools
import math
from collections import Counter
from dataclasses import dataclass
from types import MappingProxyType
from typing import (
	Dict,
	Hashable,
	Iterable,
	Mapping,
	Optional,
	Protocol,
	Sequence,
	Tuple,
	runtime_checkable,
)

from .budget import BudgetExhausted, BudgetLedger, BudgetPool, BudgetUsage, ResourceBudget
from .classifier import Classifier, Verdict
from .domain import Constraint, DeclaredDomain
from .space import _product_size
from .types import AcquisitionStatus, Determination
from .validation import validate_classifier, validate_constraint, validate_domain
from .values import StructuralValidator, ValueValidator, value_key


class InvalidAcquisitionInput(ValueError):
	"""An acquisition input, prior, or cost model is malformed."""


MAX_CORRELATED_SUPPORT = 4096


@runtime_checkable
class Prior(Protocol):
	"""A caller-supplied probability weight over a complete assignment."""

	def weight(self, assignment: Mapping[str, object]) -> float:
		"""Return a finite nonnegative unnormalised weight."""
		...


@dataclass(frozen=True)
class UniformPrior:
	"""Explicit uniform weights: every admissible completion has weight one."""

	def weight(self, assignment: Mapping[str, object]) -> float:
		return 1.0


@dataclass(frozen=True)
class FactorizedPrior:
	"""A product of per-leaf value weights.

	Keys in ``per_leaf`` are canonical value keys (``value_key``). Acquisition
	validation requires every classifier leaf and every admissible value to be
	recorded explicitly; zero weights are allowed. Use :meth:`from_pairs` when
	boolean/integer identity matters and the same leaf contains both kinds of key.
	"""

	per_leaf: Mapping[str, Mapping[Hashable, float]]

	def __post_init__(self) -> None:
		if not isinstance(self.per_leaf, Mapping):
			raise InvalidAcquisitionInput("per_leaf must be a mapping")
		normalized: Dict[str, Mapping[Hashable, float]] = {}
		for leaf, weights in self.per_leaf.items():
			if not isinstance(leaf, str) or not leaf:
				raise InvalidAcquisitionInput("prior leaf names must be non-empty strings")
			if not isinstance(weights, Mapping):
				raise InvalidAcquisitionInput(f"{leaf}: prior weights must be a mapping")
			copied: Dict[Hashable, float] = {}
			for key, weight in weights.items():
				if not isinstance(key, Hashable):
					raise InvalidAcquisitionInput(f"{leaf}: prior keys must be hashable")
				if isinstance(weight, bool) or not isinstance(weight, (int, float)):
					raise InvalidAcquisitionInput(f"{leaf}: prior weights must be numbers")
				number = float(weight)
				if not math.isfinite(number) or number < 0:
					raise InvalidAcquisitionInput(
						f"{leaf}: prior weights must be finite and nonnegative"
					)
				copied[key] = number
			normalized[leaf] = MappingProxyType(copied)
		object.__setattr__(self, "per_leaf", MappingProxyType(normalized))

	@classmethod
	def from_values(cls, per_leaf: Mapping[str, Mapping[object, float]]) -> "FactorizedPrior":
		"""Build from ordinary values; boolean/integer keys must not collide."""
		converted: Dict[str, Mapping[Hashable, float]] = {}
		for leaf, weights in per_leaf.items():
			by_key: Dict[Hashable, float] = {}
			for value, weight in weights.items():
				key = value_key(value)
				if key in by_key:
					raise InvalidAcquisitionInput(f"{leaf}: duplicate prior value {value!r}")
				by_key[key] = weight
			converted[leaf] = by_key
		return cls(converted)

	@classmethod
	def from_pairs(
		cls, per_leaf: Mapping[str, Sequence[Tuple[object, float]]]
	) -> "FactorizedPrior":
		"""Build from explicit pairs, preserving boolean/integer identity."""
		converted: Dict[str, Mapping[Hashable, float]] = {}
		for leaf, pairs in per_leaf.items():
			by_key: Dict[Hashable, float] = {}
			for value, weight in pairs:
				key = value_key(value)
				if key in by_key:
					raise InvalidAcquisitionInput(f"{leaf}: duplicate prior value {value!r}")
				by_key[key] = weight
			converted[leaf] = by_key
		return cls(converted)

	def weight(self, assignment: Mapping[str, object]) -> float:
		product = 1.0
		for leaf, value in assignment.items():
			weights = self.per_leaf[leaf]
			weight = weights.get(value_key(value), 0.0)
			if weight == 0:
				return 0.0
			product *= weight
			if not math.isfinite(product):
				raise InvalidAcquisitionInput(f"{leaf}: the factorized prior product is not finite")
		return product


@dataclass(frozen=True)
class CorrelatedPrior:
	"""An explicit full support table over the classifier's leaves.

	``table`` is keyed by canonical tuples built with :func:`assignment_key`.
	The acquisition layer requires the table to cover the entire finite domain,
	so zero weights are explicit rather than hidden by omission. The support cap
	is intentionally small; a correlated model is never silently factorized.
	"""

	table: Mapping[Hashable, float]
	leaves: Tuple[str, ...]

	def __post_init__(self) -> None:
		leaves = tuple(self.leaves)
		if not leaves or any(not isinstance(leaf, str) or not leaf for leaf in leaves):
			raise InvalidAcquisitionInput("correlated prior leaves must be non-empty strings")
		if len(set(leaves)) != len(leaves):
			raise InvalidAcquisitionInput("correlated prior leaves must be unique")
		if not isinstance(self.table, Mapping):
			raise InvalidAcquisitionInput("correlated prior table must be a mapping")
		if len(self.table) > MAX_CORRELATED_SUPPORT:
			raise InvalidAcquisitionInput(
				f"correlated prior support exceeds {MAX_CORRELATED_SUPPORT} entries"
			)
		copied: Dict[Hashable, float] = {}
		for key, weight in self.table.items():
			if isinstance(weight, bool) or not isinstance(weight, (int, float)):
				raise InvalidAcquisitionInput("correlated prior weights must be numbers")
			number = float(weight)
			if not math.isfinite(number) or number < 0:
				raise InvalidAcquisitionInput(
					"correlated prior weights must be finite and nonnegative"
				)
			copied[key] = number
		object.__setattr__(self, "leaves", leaves)
		object.__setattr__(self, "table", MappingProxyType(copied))

	@classmethod
	def from_assignments(
		cls,
		entries: Iterable[Tuple[Mapping[str, object], float]],
		leaves: Sequence[str],
	) -> "CorrelatedPrior":
		"""Build a table from complete assignments and weights."""
		ordered = tuple(leaves)
		table: Dict[Hashable, float] = {}
		for assignment, weight in entries:
			if set(assignment) != set(ordered):
				raise InvalidAcquisitionInput(
					"every correlated prior assignment must name exactly the declared leaves"
				)
			key = assignment_key(assignment, ordered)
			if key in table:
				raise InvalidAcquisitionInput("duplicate correlated prior assignment")
			table[key] = weight
		return cls(table, ordered)

	def weight(self, assignment: Mapping[str, object]) -> float:
		return self.table.get(assignment_key(assignment, self.leaves), 0.0)


def assignment_key(assignment: Mapping[str, object], leaves: Sequence[str]) -> Hashable:
	"""Return a canonical key for a complete assignment in ``leaves`` order."""
	return tuple((leaf, value_key(assignment[leaf])) for leaf in leaves)


@runtime_checkable
class CostModel(Protocol):
	"""A caller-supplied finite nonnegative cost for querying a leaf."""

	def cost(self, leaf: str) -> float:
		"""Return the cost of revealing ``leaf``."""
		...


@dataclass(frozen=True)
class UnitCostModel:
	"""Every leaf costs one unit."""

	def cost(self, leaf: str) -> float:
		return 1.0


@dataclass(frozen=True)
class PerLeafCostModel:
	"""Explicit per-leaf costs; every classifier leaf must be present."""

	costs: Mapping[str, float]

	def __post_init__(self) -> None:
		if not isinstance(self.costs, Mapping):
			raise InvalidAcquisitionInput("costs must be a mapping")
		copied: Dict[str, float] = {}
		for leaf, cost in self.costs.items():
			if not isinstance(leaf, str) or not leaf:
				raise InvalidAcquisitionInput("cost leaf names must be non-empty strings")
			if isinstance(cost, bool) or not isinstance(cost, (int, float)):
				raise InvalidAcquisitionInput(f"{leaf}: cost must be a number")
			number = float(cost)
			if not math.isfinite(number) or number < 0:
				raise InvalidAcquisitionInput(f"{leaf}: cost must be finite and nonnegative")
			copied[leaf] = number
		object.__setattr__(self, "costs", MappingProxyType(copied))

	def cost(self, leaf: str) -> float:
		try:
			return self.costs[leaf]
		except KeyError as error:
			raise InvalidAcquisitionInput(
				f"{leaf}: cost model has no cost for this leaf"
			) from error


@dataclass(frozen=True)
class AcquisitionOutcome:
	"""The complete outcome summary for one constraint."""

	total_completions: int
	verdict_counts: Mapping[str, int]
	failure_counts: Mapping[str, int]

	def __post_init__(self) -> None:
		if (
			isinstance(self.total_completions, bool)
			or not isinstance(self.total_completions, int)
			or self.total_completions < 0
		):
			raise ValueError("total_completions must be a non-negative integer")
		verdicts = _freeze_counts(self.verdict_counts, "verdict_counts")
		failures = _freeze_counts(self.failure_counts, "failure_counts")
		if sum(verdicts.values()) + sum(failures.values()) != self.total_completions:
			raise ValueError("outcome counts must sum to total_completions")
		object.__setattr__(self, "verdict_counts", verdicts)
		object.__setattr__(self, "failure_counts", failures)

	@property
	def successful(self) -> int:
		return sum(self.verdict_counts.values())

	@property
	def determination(self) -> Determination:
		if self.total_completions == 0:
			return Determination.INCONSISTENT
		if self.successful == 0:
			return Determination.NOT_DETERMINED
		if len(self.verdict_counts) != 1:
			return Determination.NOT_DETERMINED
		if self.failure_counts:
			return Determination.CONDITIONAL_ON_SUCCESS
		return Determination.UNCONDITIONAL


@dataclass(frozen=True)
class AcquisitionResult:
	"""The model-free minimax acquisition result."""

	status: AcquisitionStatus
	outcome: Optional[AcquisitionOutcome]
	depth: Optional[int]
	conditional_depth: Optional[int]
	first_question: Optional[str]
	first_questions: Tuple[str, ...]
	states: int
	state_bound: int
	complete: bool
	exhausted: bool
	exhausted_reason: Optional[str]
	budget_usage: BudgetUsage
	note: str = ""

	def __post_init__(self) -> None:
		_validate_common_result(
			self.status,
			self.outcome,
			self.first_question,
			self.first_questions,
			self.states,
			self.state_bound,
			self.complete,
			self.exhausted,
			self.exhausted_reason,
			self.budget_usage,
		)
		for name, value in (("depth", self.depth), ("conditional_depth", self.conditional_depth)):
			if value is not None:
				if isinstance(value, bool) or not isinstance(value, int) or value < 0:
					raise ValueError(f"{name} must be a non-negative integer or None")


@dataclass(frozen=True)
class ExpectedCostResult:
	"""An explicit-prior expected-cost acquisition result.

	``conditional_expected_cost`` is normalized over successful outcomes and is
	defined whenever positive successful mass exists and a policy exists.
	``unconditional_expected_cost`` is defined only when no admissible completion
	fails and a policy exists. Failure probability is always reported separately.
	"""

	status: AcquisitionStatus
	outcome: Optional[AcquisitionOutcome]
	conditional_expected_cost: Optional[float]
	unconditional_expected_cost: Optional[float]
	first_question: Optional[str]
	first_questions: Tuple[str, ...]
	first_question_information_gain: Optional[float]
	failure_probability: float
	success_probability: float
	probability_one_under_model: bool
	unconditional_over_admissible: bool
	prior_total_mass: float
	prior_support_size: int
	prior_domain_mass: float
	prior_domain_support_size: int
	model_queries: int
	cost_queries: int
	greedy: bool
	states: int
	state_bound: int
	complete: bool
	exhausted: bool
	exhausted_reason: Optional[str]
	budget_usage: BudgetUsage
	note: str = ""

	def __post_init__(self) -> None:
		_validate_common_result(
			self.status,
			self.outcome,
			self.first_question,
			self.first_questions,
			self.states,
			self.state_bound,
			self.complete,
			self.exhausted,
			self.exhausted_reason,
			self.budget_usage,
		)
		for name, value in (
			("conditional_expected_cost", self.conditional_expected_cost),
			("unconditional_expected_cost", self.unconditional_expected_cost),
		):
			if value is not None:
				if isinstance(value, bool) or not isinstance(value, (int, float)):
					raise ValueError(f"{name} must be a finite non-negative number or None")
				number = float(value)
				if not math.isfinite(number) or number < 0:
					raise ValueError(f"{name} must be a finite non-negative number or None")
		for name, value in (
			("failure_probability", self.failure_probability),
			("success_probability", self.success_probability),
		):
			if isinstance(value, bool) or not isinstance(value, (int, float)):
				raise ValueError(f"{name} must be a finite probability")
			number = float(value)
			if not math.isfinite(number) or number < 0 or number > 1:
				raise ValueError(f"{name} must be a finite probability")
		if self.first_question_information_gain is not None:
			gain = self.first_question_information_gain
			if isinstance(gain, bool) or not isinstance(gain, (int, float)):
				raise ValueError("first_question_information_gain must be a number or None")
			number = float(gain)
			if not math.isfinite(number) or number < 0:
				raise ValueError("first_question_information_gain must be finite and nonnegative")
		if not isinstance(self.probability_one_under_model, bool):
			raise TypeError("probability_one_under_model must be a boolean")
		if not isinstance(self.unconditional_over_admissible, bool):
			raise TypeError("unconditional_over_admissible must be a boolean")
		if not isinstance(self.greedy, bool):
			raise TypeError("greedy must be a boolean")
		for name in (
			"prior_total_mass",
			"prior_support_size",
			"prior_domain_mass",
			"prior_domain_support_size",
			"model_queries",
			"cost_queries",
		):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
				raise ValueError(f"{name} must be a non-negative number")
		if self.exhausted and (
			self.conditional_expected_cost is not None
			or self.unconditional_expected_cost is not None
		):
			raise ValueError("an exhausted expected-cost result cannot claim a cost")


@dataclass(frozen=True)
class _State:
	constraint: Constraint
	outcome: AcquisitionOutcome
	verdict_weight: Mapping[str, float]
	failure_weight: float
	total_weight: float
	support_size: int

	@property
	def success_weight(self) -> float:
		return sum(self.verdict_weight.values())


@dataclass(frozen=True)
class _PriorInfo:
	total_mass: float
	support_size: int
	description: str


def _freeze_counts(counts: Mapping[str, int], name: str) -> Mapping[str, int]:
	if not isinstance(counts, Mapping):
		raise TypeError(f"{name} must be a mapping")
	copied: Dict[str, int] = {}
	for key, count in counts.items():
		if not isinstance(key, str) or not key:
			raise ValueError(f"{name} keys must be non-empty strings")
		if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
			raise ValueError(f"{name} counts must be positive integers")
		copied[key] = count
	return MappingProxyType(copied)


def _validate_common_result(
	status: AcquisitionStatus,
	outcome: Optional[AcquisitionOutcome],
	first_question: Optional[str],
	first_questions: Tuple[str, ...],
	states: int,
	state_bound: int,
	complete: bool,
	exhausted: bool,
	exhausted_reason: Optional[str],
	budget_usage: BudgetUsage,
) -> None:
	if not isinstance(status, AcquisitionStatus):
		raise TypeError("status must be an AcquisitionStatus")
	if outcome is not None and not isinstance(outcome, AcquisitionOutcome):
		raise TypeError("outcome must be an AcquisitionOutcome or None")
	if first_question is not None and (not isinstance(first_question, str) or not first_question):
		raise ValueError("first_question must be a non-empty string or None")
	questions = tuple(first_questions)
	for question in questions:
		if not isinstance(question, str) or not question:
			raise ValueError("first_questions must contain non-empty strings")
	if len(set(questions)) != len(questions):
		raise ValueError("first_questions must be unique")
	if first_question is not None and first_question not in questions:
		raise ValueError("first_question must be one of first_questions")
	for name, value in (("states", states), ("state_bound", state_bound)):
		if isinstance(value, bool) or not isinstance(value, int) or value < 0:
			raise ValueError(f"{name} must be a non-negative integer")
	if not isinstance(complete, bool) or not isinstance(exhausted, bool):
		raise TypeError("complete and exhausted must be booleans")
	if exhausted and complete:
		raise ValueError("an exhausted result is not complete")
	if exhausted and not exhausted_reason:
		raise ValueError("an exhausted result needs a reason")
	if not exhausted and exhausted_reason is not None:
		raise ValueError("a non-exhausted result has no exhausted reason")
	if status is AcquisitionStatus.UNKNOWN:
		if not exhausted:
			raise ValueError("an unknown acquisition result is exhausted")
	else:
		if outcome is None:
			raise ValueError("an examined acquisition result needs an outcome")
	if not isinstance(budget_usage, BudgetUsage):
		raise TypeError("budget_usage must be a BudgetUsage")


def _canonical_constraint(allowed: Mapping[str, Tuple[object, ...]]) -> Constraint:
	return Constraint._from_frozen({leaf: tuple(values) for leaf, values in allowed.items()})


class _BaseEngine:
	"""Lazy outcome states shared by minimax and expected-cost acquisition."""

	def __init__(
		self,
		classifier: Classifier,
		domain: DeclaredDomain,
		constraint: Constraint,
		ledger: BudgetLedger,
		validator: ValueValidator,
		prior: Optional[Prior],
	) -> None:
		validate_classifier(classifier)
		validate_domain(domain, classifier, validator, ledger)
		validate_constraint(constraint, domain, classifier, validator, ledger)
		self.classifier = classifier
		self.domain = domain
		self.constraint = _canonical_constraint(constraint.allowed)
		self.ledger = ledger
		self.prior = prior
		self._states: Dict[Constraint, _State] = {}
		self._state_bound = self._compute_state_bound()
		self._completions = _product_size(
			[self._allowed(leaf, self.constraint) for leaf in classifier.leaves], ledger
		)
		ledger.charge(BudgetPool.COMPLETIONS, self._completions)
		self.model_queries = 0
		self.cost_queries = 0

	def _compute_state_bound(self) -> int:
		bound = 1
		for leaf in self.classifier.leaves:
			width = len(self._allowed(leaf, self.constraint))
			if width > 1:
				bound *= width + 1
		return bound

	def _allowed(self, leaf: str, constraint: Constraint) -> Tuple[object, ...]:
		allowed = constraint.allowed.get(leaf)
		if allowed is None:
			return self.domain.values[leaf]
		return allowed

	def unresolved(self, constraint: Constraint) -> Tuple[str, ...]:
		"""Return leaves with more than one currently admissible value."""
		return tuple(
			leaf for leaf in self.classifier.leaves if len(self._allowed(leaf, constraint)) > 1
		)

	def _child(self, constraint: Constraint, leaf: str, value: object) -> Constraint:
		allowed = {other: values for other, values in constraint.allowed.items()}
		allowed[leaf] = (value,)
		return _canonical_constraint(allowed)

	def _evaluate_assignment(self, assignment: Mapping[str, object]) -> Verdict:
		self.ledger.charge(BudgetPool.EVALUATIONS)
		return self.classifier.evaluate(assignment)

	def _weight(self, assignment: Mapping[str, object]) -> float:
		if self.prior is None:
			return 0.0
		self.model_queries += 1
		try:
			weight = self.prior.weight(assignment)
		except BudgetExhausted:
			raise
		except Exception as error:
			raise InvalidAcquisitionInput(f"prior weight failed: {error}") from error
		if isinstance(weight, bool) or not isinstance(weight, (int, float)):
			raise InvalidAcquisitionInput("prior weights must be numbers")
		number = float(weight)
		if not math.isfinite(number) or number < 0:
			raise InvalidAcquisitionInput("prior weights must be finite and nonnegative")
		return number

	def state(self, constraint: Constraint) -> _State:
		cached = self._states.get(constraint)
		if cached is not None:
			return cached
		self.ledger.charge(BudgetPool.STATES)
		unresolved = self.unresolved(constraint)
		if not unresolved:
			assignment = {
				leaf: self._allowed(leaf, constraint)[0] for leaf in self.classifier.leaves
			}
			result = self._evaluate_assignment(assignment)
			weight = self._weight(assignment)
			if result.ok:
				assert result.value is not None
				outcome = AcquisitionOutcome(1, {result.value: 1}, {})
				fixed_verdict_weight: Mapping[str, float] = MappingProxyType(
					{result.value: weight} if weight > 0 else {}
				)
				failure_weight = 0.0
			else:
				outcome = AcquisitionOutcome(1, {}, {result.failure_kind or "failure": 1})
				fixed_verdict_weight = MappingProxyType({})
				failure_weight = weight
			state = _State(
				constraint,
				outcome,
				fixed_verdict_weight,
				failure_weight,
				weight,
				1 if weight > 0 else 0,
			)
		else:
			leaf = unresolved[0]
			children = [
				self.state(self._child(constraint, leaf, value))
				for value in self._allowed(leaf, constraint)
			]
			counts: Counter[str] = Counter()
			failures: Counter[str] = Counter()
			verdict_weight: Counter[str] = Counter()
			failure_weight = 0.0
			total_weight = 0.0
			support = 0
			for child in children:
				counts.update(child.outcome.verdict_counts)
				failures.update(child.outcome.failure_counts)
				verdict_weight.update(child.verdict_weight)
				failure_weight += child.failure_weight
				total_weight += child.total_weight
				support += child.support_size
			outcome = AcquisitionOutcome(
				sum(counts.values()) + sum(failures.values()), dict(counts), dict(failures)
			)
			state = _State(
				constraint,
				outcome,
				MappingProxyType(dict(verdict_weight)),
				failure_weight,
				total_weight,
				support,
			)
		self._states[constraint] = state
		return state

	def result_common(self) -> Tuple[int, int, BudgetUsage]:
		return (
			len(self._states),
			self._state_bound,
			self.ledger.usage(),
		)


@dataclass(frozen=True)
class _MinimaxValue:
	depth: Optional[int]
	conditional_depth: Optional[int]
	status: AcquisitionStatus
	first_questions: Tuple[str, ...]


class _MinimaxEngine(_BaseEngine):
	def __init__(
		self,
		classifier: Classifier,
		domain: DeclaredDomain,
		constraint: Constraint,
		ledger: BudgetLedger,
		validator: ValueValidator,
	) -> None:
		super().__init__(classifier, domain, constraint, ledger, validator, None)
		self._memo: Dict[Constraint, _MinimaxValue] = {}

	def value(self, constraint: Constraint) -> _MinimaxValue:
		cached = self._memo.get(constraint)
		if cached is not None:
			return cached
		state = self.state(constraint)
		outcome = state.outcome
		if outcome.total_completions == 0:
			value = _MinimaxValue(None, None, AcquisitionStatus.INCONSISTENT, ())
		elif outcome.successful == 0:
			value = _MinimaxValue(None, None, AcquisitionStatus.ALL_FAILURE, ())
		elif len(outcome.verdict_counts) == 1:
			if outcome.failure_counts:
				value = _MinimaxValue(None, 0, AcquisitionStatus.DETERMINED_CONDITIONAL, ())
			else:
				value = _MinimaxValue(0, 0, AcquisitionStatus.DETERMINED, ())
		else:
			unresolved = self.unresolved(constraint)
			if not unresolved:
				value = _MinimaxValue(None, None, AcquisitionStatus.UNDETERMINED, ())
			else:
				best_unconditional: Optional[int] = None
				best_conditional: Optional[int] = None
				unconditional_questions: list[str] = []
				conditional_questions: list[str] = []
				for leaf in unresolved:
					child_values = [
						self.value(self._child(constraint, leaf, value))
						for value in self._allowed(leaf, constraint)
					]
					children = [
						self.state(self._child(constraint, leaf, value))
						for value in self._allowed(leaf, constraint)
					]
					success_children = [
						(child, value)
						for child, value in zip(children, child_values)
						if child.outcome.successful > 0
					]
					if success_children:
						if all(
							value.conditional_depth is not None for _, value in success_children
						):
							conditional = 1 + max(
								value.conditional_depth or 0 for _, value in success_children
							)
							if best_conditional is None or conditional < best_conditional:
								best_conditional = conditional
								conditional_questions = [leaf]
							elif conditional == best_conditional:
								conditional_questions.append(leaf)
						if not outcome.failure_counts and all(
							child.outcome.successful > 0 and value.depth is not None
							for child, value in zip(children, child_values)
						):
							unconditional = 1 + max(value.depth or 0 for value in child_values)
							if best_unconditional is None or unconditional < best_unconditional:
								best_unconditional = unconditional
								unconditional_questions = [leaf]
							elif unconditional == best_unconditional:
								unconditional_questions.append(leaf)
				if best_unconditional is not None:
					value = _MinimaxValue(
						best_unconditional,
						best_conditional,
						AcquisitionStatus.DETERMINED,
						tuple(unconditional_questions),
					)
				elif best_conditional is not None:
					value = _MinimaxValue(
						None,
						best_conditional,
						AcquisitionStatus.DETERMINED_CONDITIONAL,
						tuple(conditional_questions),
					)
				else:
					value = _MinimaxValue(None, None, AcquisitionStatus.UNDETERMINED, ())
		self._memo[constraint] = value
		return value


@dataclass(frozen=True)
class _ExpectedValue:
	conditional: Optional[float]
	unconditional: Optional[float]
	first_questions: Tuple[str, ...]


class _ExpectedEngine(_BaseEngine):
	def __init__(
		self,
		classifier: Classifier,
		domain: DeclaredDomain,
		constraint: Constraint,
		ledger: BudgetLedger,
		validator: ValueValidator,
		prior: Prior,
		cost_model: CostModel,
		greedy: bool,
	) -> None:
		super().__init__(classifier, domain, constraint, ledger, validator, prior)
		self.cost_model = cost_model
		self.greedy = greedy
		self._memo: Dict[Constraint, _ExpectedValue] = {}
		self._viable: Dict[Constraint, bool] = {}
		self._validate_cost_model()

	def _validate_cost_model(self) -> None:
		if isinstance(self.cost_model, PerLeafCostModel):
			unknown = set(self.cost_model.costs) - set(self.classifier.leaves)
			if unknown:
				raise InvalidAcquisitionInput(
					f"cost model names unknown leaves: {sorted(unknown)!r}"
				)
		for leaf in self.classifier.leaves:
			self._cost(leaf)

	def _cost(self, leaf: str) -> float:
		self.cost_queries += 1
		try:
			cost = self.cost_model.cost(leaf)
		except BudgetExhausted:
			raise
		except Exception as error:
			raise InvalidAcquisitionInput(f"{leaf}: cost model lookup failed: {error}") from error
		if isinstance(cost, bool) or not isinstance(cost, (int, float)):
			raise InvalidAcquisitionInput(f"{leaf}: cost must be a number")
		number = float(cost)
		if not math.isfinite(number) or number < 0:
			raise InvalidAcquisitionInput(f"{leaf}: cost must be finite and nonnegative")
		return number

	def _entropy(self, weights: Mapping[str, float]) -> float:
		total = sum(weights.values())
		if total <= 0:
			return 0.0
		return -sum(
			(weight / total) * math.log2(weight / total)
			for weight in weights.values()
			if weight > 0
		)

	def information_gain(self, constraint: Constraint, leaf: str) -> float:
		if leaf not in self.classifier.leaves:
			raise InvalidAcquisitionInput(f"{leaf}: unknown classifier leaf")
		state = self.state(constraint)
		if state.success_weight <= 0:
			return 0.0
		base = self._entropy(state.verdict_weight)
		weighted = 0.0
		for value in self._allowed(leaf, constraint):
			child = self.state(self._child(constraint, leaf, value))
			if child.success_weight <= 0:
				continue
			weighted += (child.success_weight / state.success_weight) * self._entropy(
				child.verdict_weight
			)
		return base - weighted

	def _unconditional_viable(self, constraint: Constraint) -> bool:
		cached = self._viable.get(constraint)
		if cached is not None:
			return cached
		state = self.state(constraint)
		outcome = state.outcome
		if outcome.successful == 0 or outcome.failure_counts:
			result = False
		elif len(outcome.verdict_counts) == 1:
			result = True
		else:
			unresolved = self.unresolved(constraint)
			result = False
			for leaf in unresolved:
				children = [
					self._child(constraint, leaf, value)
					for value in self._allowed(leaf, constraint)
				]
				if all(self._unconditional_viable(child) for child in children):
					result = True
					break
		self._viable[constraint] = result
		return result

	def _leaf_value(
		self, constraint: Constraint, leaf: str
	) -> Tuple[Optional[float], Optional[float]]:
		state = self.state(constraint)
		cost = self._cost(leaf)
		conditional: Optional[float] = None
		if state.success_weight > 0:
			total = cost
			valid = True
			for value in self._allowed(leaf, constraint):
				child = self.state(self._child(constraint, leaf, value))
				if child.success_weight <= 0:
					continue
				child_value = self.value(child.constraint).conditional
				if child_value is None:
					valid = False
					break
				total += (child.success_weight / state.success_weight) * child_value
			if valid:
				conditional = total
		unconditional: Optional[float] = None
		if not state.outcome.failure_counts:
			total = cost
			valid = True
			for value in self._allowed(leaf, constraint):
				child = self.state(self._child(constraint, leaf, value))
				if child.total_weight > 0:
					child_value = self.value(child.constraint).unconditional
					if child_value is None:
						valid = False
						break
					total += (child.total_weight / state.total_weight) * child_value
				elif not self._unconditional_viable(child.constraint):
					valid = False
					break
			if valid:
				unconditional = total
		return (conditional, unconditional)

	def _candidate_key(self, constraint: Constraint, leaf: str) -> Tuple[float, str]:
		gain = self.information_gain(constraint, leaf)
		cost = self._cost(leaf)
		if cost == 0:
			ratio = math.inf if gain > 0 else 0.0
		else:
			ratio = gain / cost
		return (ratio, leaf)

	def value(self, constraint: Constraint) -> _ExpectedValue:
		cached = self._memo.get(constraint)
		if cached is not None:
			return cached
		state = self.state(constraint)
		outcome = state.outcome
		if state.total_weight <= 0:
			# No model mass here means no expected cost, even if a policy would
			# exist over the admissible completions.
			value = _ExpectedValue(None, None, ())
		elif outcome.successful == 0:
			value = _ExpectedValue(None, None, ())
		elif len(outcome.verdict_counts) == 1:
			value = _ExpectedValue(
				0.0 if state.success_weight > 0 else None,
				0.0 if not outcome.failure_counts else None,
				(),
			)
		else:
			unresolved = self.unresolved(constraint)
			if not unresolved:
				value = _ExpectedValue(None, None, ())
			else:
				candidates: Dict[str, Tuple[Optional[float], Optional[float]]] = {
					leaf: self._leaf_value(constraint, leaf) for leaf in unresolved
				}
				if self.greedy:
					ordered = sorted(
						unresolved,
						key=lambda leaf: self._candidate_key(constraint, leaf),
						reverse=True,
					)
					chosen: Optional[str] = None
					for leaf in ordered:
						conditional, unconditional = candidates[leaf]
						if unconditional is not None or conditional is not None:
							chosen = leaf
							break
					if chosen is None:
						value = _ExpectedValue(None, None, ())
					else:
						conditional, unconditional = candidates[chosen]
						value = _ExpectedValue(conditional, unconditional, (chosen,))
				else:
					best_conditional: Optional[float] = None
					best_unconditional: Optional[float] = None
					conditional_questions: list[str] = []
					unconditional_questions: list[str] = []
					for leaf in unresolved:
						conditional, unconditional = candidates[leaf]
						if conditional is not None:
							if best_conditional is None or conditional < best_conditional - 1e-12:
								best_conditional = conditional
								conditional_questions = [leaf]
							elif math.isclose(conditional, best_conditional, abs_tol=1e-12):
								conditional_questions.append(leaf)
						if unconditional is not None:
							if (
								best_unconditional is None
								or unconditional < best_unconditional - 1e-12
							):
								best_unconditional = unconditional
								unconditional_questions = [leaf]
							elif math.isclose(unconditional, best_unconditional, abs_tol=1e-12):
								unconditional_questions.append(leaf)
					questions = (
						tuple(unconditional_questions)
						if best_unconditional is not None
						else tuple(conditional_questions)
					)
					value = _ExpectedValue(best_conditional, best_unconditional, questions)
		self._memo[constraint] = value
		return value


def _ledger_for(
	ledger: Optional[BudgetLedger], budget: Optional[ResourceBudget]
) -> Tuple[BudgetLedger, bool]:
	if ledger is not None and budget is not None:
		raise ValueError("pass a ledger or a budget, not both")
	if ledger is not None:
		return ledger, True
	return BudgetLedger(budget), False


def _validator_or_default(validator: Optional[ValueValidator]) -> ValueValidator:
	return validator if validator is not None else StructuralValidator()


def _constraint_or_empty(constraint: Optional[Constraint]) -> Constraint:
	if constraint is None:
		return Constraint({})
	if not isinstance(constraint, Constraint):
		raise TypeError("constraint must be a Constraint or None")
	return constraint


def minimax_acquisition(
	classifier: Classifier,
	domain: DeclaredDomain,
	constraint: Optional[Constraint] = None,
	*,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
) -> AcquisitionResult:
	"""Return the exact model-free minimax acquisition result."""
	actual_ledger, _ = _ledger_for(ledger, budget)
	actual_validator = _validator_or_default(validator)
	actual_constraint = _constraint_or_empty(constraint)
	engine = _MinimaxEngine(classifier, domain, actual_constraint, actual_ledger, actual_validator)
	try:
		value = engine.value(engine.constraint)
		states, state_bound, usage = engine.result_common()
	except BudgetExhausted as error:
		if error.hard or error.pool is not BudgetPool.EVALUATIONS:
			raise
		states = len(engine._states)
		state_bound = engine._state_bound
		return AcquisitionResult(
			status=AcquisitionStatus.UNKNOWN,
			outcome=None,
			depth=None,
			conditional_depth=None,
			first_question=None,
			first_questions=(),
			states=states,
			state_bound=state_bound,
			complete=False,
			exhausted=True,
			exhausted_reason=error.pool.value,
			budget_usage=actual_ledger.usage(),
			note="the examination stopped at the evaluation budget",
		)
	return AcquisitionResult(
		status=value.status,
		outcome=engine.state(engine.constraint).outcome,
		depth=value.depth,
		conditional_depth=value.conditional_depth,
		first_question=value.first_questions[0] if value.first_questions else None,
		first_questions=value.first_questions,
		states=states,
		state_bound=state_bound,
		complete=True,
		exhausted=False,
		exhausted_reason=None,
		budget_usage=usage,
		note="model-free minimax over currently admissible finite completions",
	)


def _validate_prior(
	prior: Prior, classifier: Classifier, domain: DeclaredDomain, ledger: BudgetLedger
) -> _PriorInfo:
	validate_classifier(classifier)
	validate_domain(domain, classifier, StructuralValidator(), ledger)
	if isinstance(prior, UniformPrior):
		count = _completion_count(domain, classifier)
		return _PriorInfo(float(count), count, "uniform prior supplied explicitly")
	if isinstance(prior, FactorizedPrior):
		total = 1.0
		support = 1
		for leaf in classifier.leaves:
			if leaf not in prior.per_leaf:
				raise InvalidAcquisitionInput(
					f"factorized prior must name every classifier leaf; missing {leaf!r}"
				)
			weights = prior.per_leaf[leaf]
			domain_keys = {value_key(value) for value in domain.values[leaf]}
			for key in weights:
				ledger.charge(BudgetPool.VALIDATIONS)
				if key not in domain_keys:
					raise InvalidAcquisitionInput(
						f"{leaf}: prior value is outside the declared domain"
					)
			for key in domain_keys:
				if key not in weights:
					raise InvalidAcquisitionInput(
						f"{leaf}: factorized prior must record every admissible value"
					)
			weight_sum = sum(weights.values())
			if weight_sum <= 0:
				raise InvalidAcquisitionInput(f"{leaf}: prior weights sum to zero")
			total *= weight_sum
			support *= sum(1 for weight in weights.values() if weight > 0)
		for leaf in prior.per_leaf:
			if leaf not in classifier.leaves:
				raise InvalidAcquisitionInput(f"prior names unknown leaf {leaf!r}")
		if not math.isfinite(total) or total <= 0:
			raise InvalidAcquisitionInput("factorized prior total mass must be finite and positive")
		return _PriorInfo(total, support, "factorized prior supplied explicitly")
	if isinstance(prior, CorrelatedPrior):
		if set(prior.leaves) != set(classifier.leaves):
			raise InvalidAcquisitionInput(
				"correlated prior leaves must match the classifier leaves"
			)
		product = _completion_count(domain, classifier)
		if product > MAX_CORRELATED_SUPPORT:
			raise InvalidAcquisitionInput(
				f"correlated prior domain has {product} completions, above the "
				f"support cap {MAX_CORRELATED_SUPPORT}"
			)
		expected: set[Hashable] = set()
		for values in itertools.product(*(domain.values[leaf] for leaf in prior.leaves)):
			assignment = dict(zip(prior.leaves, values))
			expected.add(assignment_key(assignment, prior.leaves))
		if set(prior.table) != expected:
			raise InvalidAcquisitionInput(
				"correlated prior must record a weight for every admissible completion"
			)
		total = 0.0
		support = 0
		for key in expected:
			ledger.charge(BudgetPool.VALIDATIONS)
			weight = prior.table[key]
			total += weight
			if weight > 0:
				support += 1
		if not math.isfinite(total) or total <= 0:
			raise InvalidAcquisitionInput("correlated prior total mass must be finite and positive")
		return _PriorInfo(total, support, "correlated prior supplied explicitly")
	total = 0.0
	support = 0
	for values in itertools.product(*(domain.values[leaf] for leaf in classifier.leaves)):
		assignment = dict(zip(classifier.leaves, values))
		ledger.charge(BudgetPool.VALIDATIONS)
		weight = prior.weight(assignment)
		if isinstance(weight, bool) or not isinstance(weight, (int, float)):
			raise InvalidAcquisitionInput("prior weights must be numbers")
		number = float(weight)
		if not math.isfinite(number) or number < 0:
			raise InvalidAcquisitionInput("prior weights must be finite and nonnegative")
		total += number
		if number > 0:
			support += 1
	if total <= 0:
		raise InvalidAcquisitionInput("prior total mass must be positive")
	if not math.isfinite(total):
		raise InvalidAcquisitionInput("prior total mass must be finite")
	return _PriorInfo(total, support, "custom prior supplied explicitly")


def _completion_count(domain: DeclaredDomain, classifier: Classifier) -> int:
	total = 1
	for leaf in classifier.leaves:
		total *= len(domain.values[leaf])
	return total


def expected_cost_acquisition(
	classifier: Classifier,
	domain: DeclaredDomain,
	prior: Prior,
	cost_model: CostModel,
	constraint: Optional[Constraint] = None,
	*,
	greedy: bool = False,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
) -> ExpectedCostResult:
	"""Return exact or greedy expected acquisition cost under an explicit model.

	No prior or cost model is implicit. ``greedy=True`` is a labelled heuristic;
	it chooses the largest information-gain-per-cost leaf and is not an
	optimality claim.
	"""
	if not isinstance(greedy, bool):
		raise TypeError("greedy must be a boolean")
	if not isinstance(prior, Prior):
		raise TypeError("prior must implement the Prior protocol")
	if not isinstance(cost_model, CostModel):
		raise TypeError("cost_model must implement the CostModel protocol")
	actual_ledger, _ = _ledger_for(ledger, budget)
	actual_validator = _validator_or_default(validator)
	actual_constraint = _constraint_or_empty(constraint)
	prior_info = _validate_prior(prior, classifier, domain, actual_ledger)
	engine = _ExpectedEngine(
		classifier,
		domain,
		actual_constraint,
		actual_ledger,
		actual_validator,
		prior,
		cost_model,
		greedy,
	)
	try:
		value = engine.value(engine.constraint)
		state = engine.state(engine.constraint)
		states, state_bound, usage = engine.result_common()
	except BudgetExhausted as error:
		if error.hard or error.pool is not BudgetPool.EVALUATIONS:
			raise
		states = len(engine._states)
		state_bound = engine._state_bound
		return ExpectedCostResult(
			status=AcquisitionStatus.UNKNOWN,
			outcome=None,
			conditional_expected_cost=None,
			unconditional_expected_cost=None,
			first_question=None,
			first_questions=(),
			first_question_information_gain=None,
			failure_probability=0.0,
			success_probability=0.0,
			probability_one_under_model=False,
			unconditional_over_admissible=False,
			prior_total_mass=prior_info.total_mass,
			prior_support_size=prior_info.support_size,
			prior_domain_mass=prior_info.total_mass,
			prior_domain_support_size=prior_info.support_size,
			model_queries=engine.model_queries,
			cost_queries=engine.cost_queries,
			greedy=greedy,
			states=states,
			state_bound=state_bound,
			complete=False,
			exhausted=True,
			exhausted_reason=error.pool.value,
			budget_usage=actual_ledger.usage(),
			note="the examination stopped at the evaluation budget",
		)
	outcome = state.outcome
	total_weight = state.total_weight
	failure_probability = state.failure_weight / total_weight if total_weight > 0 else 0.0
	success_probability = state.success_weight / total_weight if total_weight > 0 else 0.0
	probability_one = (
		total_weight > 0 and len(state.verdict_weight) == 1 and state.failure_weight == 0
	)
	unconditional_over_admissible = (
		outcome.total_completions > 0
		and not outcome.failure_counts
		and len(outcome.verdict_counts) == 1
	)
	if outcome.total_completions == 0:
		status = AcquisitionStatus.INCONSISTENT
	elif outcome.successful == 0:
		status = AcquisitionStatus.ALL_FAILURE
	elif total_weight <= 0:
		status = AcquisitionStatus.NO_MODEL_MASS
	elif value.unconditional is not None:
		status = AcquisitionStatus.DETERMINED
	elif value.conditional is not None:
		status = AcquisitionStatus.DETERMINED_CONDITIONAL
	else:
		status = AcquisitionStatus.UNDETERMINED
	first_question = value.first_questions[0] if value.first_questions else None
	first_gain: Optional[float] = None
	if first_question is not None:
		first_gain = max(0.0, engine.information_gain(engine.constraint, first_question))
	return ExpectedCostResult(
		status=status,
		outcome=outcome,
		conditional_expected_cost=value.conditional,
		unconditional_expected_cost=value.unconditional,
		first_question=first_question,
		first_questions=value.first_questions,
		first_question_information_gain=first_gain,
		failure_probability=failure_probability,
		success_probability=success_probability,
		probability_one_under_model=probability_one,
		unconditional_over_admissible=unconditional_over_admissible,
		prior_total_mass=total_weight,
		prior_support_size=state.support_size,
		prior_domain_mass=prior_info.total_mass,
		prior_domain_support_size=prior_info.support_size,
		model_queries=engine.model_queries,
		cost_queries=engine.cost_queries,
		greedy=greedy,
		states=states,
		state_bound=state_bound,
		complete=True,
		exhausted=False,
		exhausted_reason=None,
		budget_usage=usage,
		note=(
			"greedy information-gain heuristic; not an optimality claim"
			if greedy
			else "exact expected cost under the supplied prior and cost model"
		),
	)


def information_gain(
	classifier: Classifier,
	domain: DeclaredDomain,
	prior: Prior,
	constraint: Constraint,
	leaf: str,
	*,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
	validator: Optional[ValueValidator] = None,
) -> float:
	"""Return the conditional-on-success verdict entropy reduction for ``leaf``."""
	actual_ledger, _ = _ledger_for(ledger, budget)
	actual_validator = _validator_or_default(validator)
	_validate_prior(prior, classifier, domain, actual_ledger)
	engine = _ExpectedEngine(
		classifier,
		domain,
		constraint,
		actual_ledger,
		actual_validator,
		prior,
		UnitCostModel(),
		False,
	)
	return engine.information_gain(constraint, leaf)


__all__ = [
	"AcquisitionOutcome",
	"AcquisitionResult",
	"AcquisitionStatus",
	"CorrelatedPrior",
	"CostModel",
	"ExpectedCostResult",
	"FactorizedPrior",
	"InvalidAcquisitionInput",
	"MAX_CORRELATED_SUPPORT",
	"PerLeafCostModel",
	"Prior",
	"UniformPrior",
	"UnitCostModel",
	"assignment_key",
	"expected_cost_acquisition",
	"information_gain",
	"minimax_acquisition",
]
