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
sub-product. Expected-cost optimization uses exact ``Fraction`` arithmetic over
operation-local prior and cost snapshots; float fields in results are rounded
views and ``*_exact`` fields carry the mathematical values.
"""

from __future__ import annotations

import itertools
import math
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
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
	Union,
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


def _as_fraction(value: object, name: str = "weight") -> Fraction:
	"""Convert a validated finite nonnegative model number exactly.

	A Python float is converted by its exact binary value, not by a decimal
	rounding. This preserves support and supports exact comparisons after
	positive rescaling of otherwise representable inputs.
	"""
	if isinstance(value, bool):
		raise InvalidAcquisitionInput(f"{name} must be a number, not a boolean")
	if isinstance(value, Fraction):
		number = value
	elif isinstance(value, int):
		number = Fraction(value)
	elif isinstance(value, float):
		if not math.isfinite(value):
			raise InvalidAcquisitionInput(f"{name} must be finite")
		number = Fraction.from_float(value)
	else:
		raise InvalidAcquisitionInput(f"{name} must be an int, float, or Fraction")
	if number < 0:
		raise InvalidAcquisitionInput(f"{name} must be nonnegative")
	return number


def _finite_float(value: Optional[Fraction]) -> Optional[float]:
	"""Return a rounded float, or None when the exact value is not finite/representable."""
	if value is None:
		return None
	try:
		number = float(value)
	except (OverflowError, ValueError):
		return None
	if not math.isfinite(number):
		return None
	if value != 0 and number == 0.0:
		return None
	return number


def _small_probability(value: Optional[Fraction]) -> Optional[float]:
	"""Round a probability without manufacturing a zero from positive exact mass."""
	if value is None:
		return None
	number = _finite_float(value)
	if number is None:
		return None
	if value != 0 and number == 0.0:
		return None
	return number


MAX_CORRELATED_SUPPORT = 4096
MAX_CUSTOM_PRIOR_SUPPORT = 4096
MAX_CUSTOM_PRIOR_SUPPORT = 4096


@runtime_checkable
class Prior(Protocol):
	"""A caller-supplied probability weight over a complete assignment."""

	def weight(self, assignment: Mapping[str, object]) -> Union[int, float, Fraction]:
		"""Return a finite nonnegative unnormalised weight."""
		...


@dataclass(frozen=True)
class UniformPrior:
	"""Explicit uniform weights: every admissible completion has weight one."""

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return Fraction(1)


@dataclass(frozen=True)
class FactorizedPrior:
	"""A product of per-leaf value weights.

	Keys in ``per_leaf`` are canonical value keys (``value_key``). Acquisition
	validation requires every classifier leaf and every admissible value to be
	recorded explicitly; zero weights are allowed. Use :meth:`from_pairs` when
	boolean/integer identity matters and the same leaf contains both kinds of key.
	"""

	per_leaf: Mapping[str, Mapping[Hashable, Fraction]]

	def __post_init__(self) -> None:
		if not isinstance(self.per_leaf, Mapping):
			raise InvalidAcquisitionInput("per_leaf must be a mapping")
		normalized: Dict[str, Mapping[Hashable, Fraction]] = {}
		for leaf, weights in self.per_leaf.items():
			if not isinstance(leaf, str) or not leaf:
				raise InvalidAcquisitionInput("prior leaf names must be non-empty strings")
			if not isinstance(weights, Mapping):
				raise InvalidAcquisitionInput(f"{leaf}: prior weights must be a mapping")
			copied: Dict[Hashable, Fraction] = {}
			for key, weight in weights.items():
				if not isinstance(key, Hashable):
					raise InvalidAcquisitionInput(f"{leaf}: prior keys must be hashable")
				copied[key] = _as_fraction(weight, f"{leaf} prior weight")
			normalized[leaf] = MappingProxyType(copied)
		object.__setattr__(self, "per_leaf", MappingProxyType(normalized))

	@classmethod
	def from_values(
		cls, per_leaf: Mapping[str, Mapping[object, Union[int, float, Fraction]]]
	) -> "FactorizedPrior":
		"""Build from ordinary values; boolean/integer keys must not collide."""
		converted: Dict[str, Mapping[Hashable, Fraction]] = {}
		for leaf, weights in per_leaf.items():
			by_key: Dict[Hashable, Fraction] = {}
			for value, weight in weights.items():
				key = value_key(value)
				if key in by_key:
					raise InvalidAcquisitionInput(f"{leaf}: duplicate prior value {value!r}")
				by_key[key] = _as_fraction(weight, f"{leaf} prior weight")
			converted[leaf] = by_key
		return cls(converted)

	@classmethod
	def from_pairs(
		cls,
		per_leaf: Mapping[str, Sequence[Tuple[object, Union[int, float, Fraction]]]],
	) -> "FactorizedPrior":
		"""Build from explicit pairs, preserving boolean/integer identity."""
		converted: Dict[str, Mapping[Hashable, Fraction]] = {}
		for leaf, pairs in per_leaf.items():
			by_key: Dict[Hashable, Fraction] = {}
			for value, weight in pairs:
				key = value_key(value)
				if key in by_key:
					raise InvalidAcquisitionInput(f"{leaf}: duplicate prior value {value!r}")
				by_key[key] = _as_fraction(weight, f"{leaf} prior weight")
			converted[leaf] = by_key
		return cls(converted)

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		product = Fraction(1)
		for leaf, value in assignment.items():
			weight = self.per_leaf[leaf].get(value_key(value))
			if weight is None:
				return Fraction(0)
			product *= weight
		return product


@dataclass(frozen=True)
class CorrelatedPrior:
	"""An explicit full support table over the classifier's leaves.

	``table`` is keyed by canonical tuples built with :func:`assignment_key`.
	The acquisition layer requires the table to cover the entire finite domain,
	so zero weights are explicit rather than hidden by omission. The support cap
	is intentionally small; a correlated model is never silently factorized.
	"""

	table: Mapping[Hashable, Union[int, float, Fraction]]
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
		copied: Dict[Hashable, Fraction] = {}
		for key, weight in self.table.items():
			copied[key] = _as_fraction(weight, "correlated prior weight")
		object.__setattr__(self, "leaves", leaves)
		object.__setattr__(self, "table", MappingProxyType(copied))

	@classmethod
	def from_assignments(
		cls,
		entries: Iterable[Tuple[Mapping[str, object], Union[int, float, Fraction]]],
		leaves: Sequence[str],
	) -> "CorrelatedPrior":
		"""Build a table from complete assignments and weights."""
		ordered = tuple(leaves)
		table: Dict[Hashable, Fraction] = {}
		for assignment, weight in entries:
			if len(table) >= MAX_CORRELATED_SUPPORT:
				raise InvalidAcquisitionInput(
					f"correlated prior support exceeds {MAX_CORRELATED_SUPPORT} entries"
				)
			if set(assignment) != set(ordered):
				raise InvalidAcquisitionInput(
					"every correlated prior assignment must name exactly the declared leaves"
				)
			key = assignment_key(assignment, ordered)
			if key in table:
				raise InvalidAcquisitionInput("duplicate correlated prior assignment")
			table[key] = _as_fraction(weight, "correlated prior weight")
		return cls(table, ordered)

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return _as_fraction(
			self.table.get(assignment_key(assignment, self.leaves), Fraction(0)),
			"correlated prior weight",
		)


def assignment_key(assignment: Mapping[str, object], leaves: Sequence[str]) -> Hashable:
	"""Return a canonical key for a complete assignment in ``leaves`` order."""
	return tuple((leaf, value_key(assignment[leaf])) for leaf in leaves)


class _ExactPrior(Protocol):
	"""An operation-local exact prior snapshot."""

	def weight(self, assignment: Mapping[str, object]) -> Fraction: ...


@dataclass(frozen=True)
class _UniformExactPrior:
	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return Fraction(1)


@dataclass(frozen=True)
class _FactorizedExactPrior:
	per_leaf: Mapping[str, Mapping[Hashable, Fraction]]

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		product = Fraction(1)
		for leaf, value in assignment.items():
			weight = self.per_leaf[leaf].get(value_key(value))
			if weight is None:
				return Fraction(0)
			product *= weight
		return product


@dataclass(frozen=True)
class _CorrelatedExactPrior:
	table: Mapping[Hashable, Fraction]
	leaves: Tuple[str, ...]

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return _as_fraction(
			self.table.get(assignment_key(assignment, self.leaves), Fraction(0)),
			"correlated prior weight",
		)


@dataclass(frozen=True)
class _SampledExactPrior:
	table: Mapping[Hashable, Fraction]
	leaves: Tuple[str, ...]

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return _as_fraction(
			self.table.get(assignment_key(assignment, self.leaves), Fraction(0)),
			"correlated prior weight",
		)


@runtime_checkable
class CostModel(Protocol):
	"""A caller-supplied finite nonnegative cost for querying a leaf."""

	def cost(self, leaf: str) -> Union[int, float, Fraction]:
		"""Return the cost of revealing ``leaf``."""
		...


@dataclass(frozen=True)
class UnitCostModel:
	"""Every leaf costs one unit."""

	def cost(self, leaf: str) -> Fraction:
		return Fraction(1)


@dataclass(frozen=True)
class PerLeafCostModel:
	"""Explicit per-leaf costs; every classifier leaf must be present."""

	costs: Mapping[str, Union[int, float, Fraction]]

	def __post_init__(self) -> None:
		if not isinstance(self.costs, Mapping):
			raise InvalidAcquisitionInput("costs must be a mapping")
		copied: Dict[str, Fraction] = {}
		for leaf, cost in self.costs.items():
			if not isinstance(leaf, str) or not leaf:
				raise InvalidAcquisitionInput("cost leaf names must be non-empty strings")
			copied[leaf] = _as_fraction(cost, f"{leaf} cost")
		object.__setattr__(self, "costs", MappingProxyType(copied))

	def cost(self, leaf: str) -> Fraction:
		try:
			return _as_fraction(self.costs[leaf], f"{leaf} cost")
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
	states_attempted: int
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
			self.states_attempted,
			self.state_bound,
			self.complete,
			self.exhausted,
			self.exhausted_reason,
			self.budget_usage,
		)
		object.__setattr__(self, "first_questions", tuple(self.first_questions))
		for name, value in (("depth", self.depth), ("conditional_depth", self.conditional_depth)):
			if value is not None:
				if isinstance(value, bool) or not isinstance(value, int) or value < 0:
					raise ValueError(f"{name} must be a non-negative integer or None")
		if self.status is AcquisitionStatus.DETERMINED:
			if self.depth is None:
				raise ValueError("a determined result needs an unconditional depth")
		elif self.status is AcquisitionStatus.DETERMINED_CONDITIONAL:
			if self.depth is not None or self.conditional_depth is None:
				raise ValueError("a conditional result needs only a conditional depth")
		elif self.status in (
			AcquisitionStatus.UNDETERMINED,
			AcquisitionStatus.ALL_FAILURE,
			AcquisitionStatus.INCONSISTENT,
			AcquisitionStatus.UNKNOWN,
		):
			if self.depth is not None or self.conditional_depth is not None:
				raise ValueError("this status cannot claim an acquisition depth")
		if self.status is AcquisitionStatus.ALL_FAILURE:
			if self.outcome is None or self.outcome.successful != 0:
				raise ValueError("an all-failure result needs an all-failure outcome")
		if self.status is AcquisitionStatus.INCONSISTENT:
			if self.outcome is None or self.outcome.total_completions != 0:
				raise ValueError("an inconsistent result needs an empty outcome")


@dataclass(frozen=True)
class ExpectedCostResult:
	"""An explicit-prior expected-cost acquisition result.

	Floats are rounded views of exact rational computations. ``*_exact`` fields
	carry the exact values; a float is ``None`` when the exact value is not
	representable or would round positive mass to zero.
	"""

	status: AcquisitionStatus
	outcome: Optional[AcquisitionOutcome]
	conditional_expected_cost: Optional[float]
	unconditional_expected_cost: Optional[float]
	conditional_expected_cost_exact: Optional[Fraction]
	unconditional_expected_cost_exact: Optional[Fraction]
	first_question: Optional[str]
	first_questions: Tuple[str, ...]
	conditional_first_question: Optional[str]
	conditional_first_questions: Tuple[str, ...]
	unconditional_first_question: Optional[str]
	unconditional_first_questions: Tuple[str, ...]
	first_question_information_gain: Optional[float]
	failure_probability: Optional[float]
	success_probability: Optional[float]
	failure_probability_exact: Optional[Fraction]
	success_probability_exact: Optional[Fraction]
	probability_one_under_model: Optional[bool]
	unconditional_over_admissible: Optional[bool]
	prior_total_mass: Optional[float]
	prior_support_size: Optional[int]
	prior_domain_mass: Optional[float]
	prior_domain_support_size: int
	prior_callback_queries: int
	prior_total_mass_exact: Optional[Fraction]
	prior_success_mass_exact: Optional[Fraction]
	prior_failure_mass_exact: Optional[Fraction]
	prior_domain_mass_exact: Fraction
	model_queries: int
	cost_queries: int
	greedy: bool
	states: int
	states_attempted: int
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
			self.states_attempted,
			self.state_bound,
			self.complete,
			self.exhausted,
			self.exhausted_reason,
			self.budget_usage,
		)
		object.__setattr__(self, "first_questions", tuple(self.first_questions))
		for prefix in ("conditional", "unconditional"):
			questions = tuple(getattr(self, f"{prefix}_first_questions"))
			if len(set(questions)) != len(questions):
				raise ValueError(f"{prefix}_first_questions must be unique")
			for question in questions:
				if not isinstance(question, str) or not question:
					raise ValueError(f"{prefix}_first_questions must contain non-empty strings")
			object.__setattr__(self, f"{prefix}_first_questions", questions)
			first = getattr(self, f"{prefix}_first_question")
			if first is not None and first not in questions:
				raise ValueError(f"{prefix}_first_question must be one of its questions")
		for name, number_value in (
			("conditional_expected_cost", self.conditional_expected_cost),
			("unconditional_expected_cost", self.unconditional_expected_cost),
		):
			if number_value is not None:
				if isinstance(number_value, bool) or not isinstance(number_value, (int, float)):
					raise ValueError(f"{name} must be a finite non-negative number or None")
				number = float(number_value)
				if not math.isfinite(number) or number < 0:
					raise ValueError(f"{name} must be a finite non-negative number or None")
		for name, exact_value in (
			("conditional_expected_cost_exact", self.conditional_expected_cost_exact),
			("unconditional_expected_cost_exact", self.unconditional_expected_cost_exact),
		):
			if exact_value is not None and (
				not isinstance(exact_value, Fraction) or exact_value < 0
			):
				raise ValueError(f"{name} must be a non-negative Fraction or None")
		for name, probability_value in (
			("failure_probability", self.failure_probability),
			("success_probability", self.success_probability),
		):
			if probability_value is not None:
				if isinstance(probability_value, bool) or not isinstance(
					probability_value, (int, float)
				):
					raise ValueError(f"{name} must be a finite probability or None")
				number = float(probability_value)
				if not math.isfinite(number) or number < 0 or number > 1:
					raise ValueError(f"{name} must be a finite probability or None")
		for name, exact_probability in (
			("failure_probability_exact", self.failure_probability_exact),
			("success_probability_exact", self.success_probability_exact),
		):
			if exact_probability is not None and (
				not isinstance(exact_probability, Fraction)
				or exact_probability < 0
				or exact_probability > 1
			):
				raise ValueError(f"{name} must be a probability Fraction or None")
		if self.first_question_information_gain is not None:
			gain = self.first_question_information_gain
			if isinstance(gain, bool) or not isinstance(gain, (int, float)):
				raise ValueError("first_question_information_gain must be a number or None")
			number = float(gain)
			if not math.isfinite(number) or number < 0:
				raise ValueError("first_question_information_gain must be finite and nonnegative")
		for name, flag in (
			("probability_one_under_model", self.probability_one_under_model),
			("unconditional_over_admissible", self.unconditional_over_admissible),
		):
			if flag is not None and not isinstance(flag, bool):
				raise TypeError(f"{name} must be a boolean or None")
		if not isinstance(self.greedy, bool):
			raise TypeError("greedy must be a boolean")
		for name, mass_value in (
			("prior_total_mass", self.prior_total_mass),
			("prior_domain_mass", self.prior_domain_mass),
		):
			if mass_value is not None:
				if isinstance(mass_value, bool) or not isinstance(mass_value, (int, float)):
					raise ValueError(f"{name} must be a non-negative number or None")
				if not math.isfinite(float(mass_value)) or mass_value < 0:
					raise ValueError(f"{name} must be finite and non-negative or None")
		for name, exact_mass in (
			("prior_total_mass_exact", self.prior_total_mass_exact),
			("prior_success_mass_exact", self.prior_success_mass_exact),
			("prior_failure_mass_exact", self.prior_failure_mass_exact),
		):
			if exact_mass is not None and (not isinstance(exact_mass, Fraction) or exact_mass < 0):
				raise ValueError(f"{name} must be a non-negative Fraction or None")
		if not isinstance(self.prior_domain_mass_exact, Fraction):
			raise TypeError("prior_domain_mass_exact must be a Fraction")
		if self.prior_domain_mass_exact <= 0:
			raise ValueError("prior_domain_mass_exact must be positive")
		for name in (
			"prior_support_size",
			"prior_domain_support_size",
			"prior_callback_queries",
			"model_queries",
			"cost_queries",
		):
			value = getattr(self, name)
			if value is not None and (
				isinstance(value, bool) or not isinstance(value, int) or value < 0
			):
				raise ValueError(f"{name} must be a non-negative integer or None")

		def rounded_matches(exact: Optional[Fraction], rounded: Optional[float]) -> bool:
			return rounded == _finite_float(exact)

		for exact_name, rounded_name in (
			("conditional_expected_cost_exact", "conditional_expected_cost"),
			("unconditional_expected_cost_exact", "unconditional_expected_cost"),
			("failure_probability_exact", "failure_probability"),
			("success_probability_exact", "success_probability"),
			("prior_total_mass_exact", "prior_total_mass"),
		):
			if not rounded_matches(getattr(self, exact_name), getattr(self, rounded_name)):
				raise ValueError(f"{rounded_name} must be the rounded view of {exact_name}")
		if not rounded_matches(self.prior_domain_mass_exact, self.prior_domain_mass):
			raise ValueError(
				"prior_domain_mass must be the rounded view of prior_domain_mass_exact"
			)
		if self.exhausted:
			if (
				self.conditional_expected_cost is not None
				or self.unconditional_expected_cost is not None
				or self.first_question_information_gain is not None
				or self.first_questions
				or self.conditional_first_questions
				or self.unconditional_first_questions
				or self.outcome is not None
				or self.conditional_expected_cost_exact is not None
				or self.unconditional_expected_cost_exact is not None
				or self.failure_probability_exact is not None
				or self.success_probability_exact is not None
				or self.probability_one_under_model is not None
				or self.unconditional_over_admissible is not None
				or self.prior_total_mass_exact is not None
				or self.prior_support_size is not None
			):
				raise ValueError("an exhausted result cannot claim evaluated model quantities")
		if not self.exhausted:
			if self.prior_total_mass_exact is None or self.prior_support_size is None:
				raise ValueError("an examined result needs exact root mass and support")
			if self.prior_success_mass_exact is None or self.prior_failure_mass_exact is None:
				raise ValueError("an examined result needs exact success and failure mass")
			if (
				self.prior_total_mass_exact
				!= self.prior_success_mass_exact + self.prior_failure_mass_exact
			):
				raise ValueError("root total mass must equal success plus failure mass")
			if self.prior_total_mass_exact > self.prior_domain_mass_exact:
				raise ValueError("examined mass cannot exceed full model mass")
			if self.prior_support_size > self.prior_domain_support_size:
				raise ValueError("examined support cannot exceed full model support")
			if self.prior_total_mass_exact > 0:
				if self.failure_probability_exact != (
					self.prior_failure_mass_exact / self.prior_total_mass_exact
				):
					raise ValueError("failure probability does not match exact masses")
				if self.success_probability_exact != (
					self.prior_success_mass_exact / self.prior_total_mass_exact
				):
					raise ValueError("success probability does not match exact masses")
			else:
				if (
					self.failure_probability_exact is not None
					or self.success_probability_exact is not None
				):
					raise ValueError("zero model mass has undefined probabilities")
		if self.status is AcquisitionStatus.UNKNOWN and not self.exhausted:
			raise ValueError("an unknown expected-cost result is exhausted")
		if self.status is AcquisitionStatus.DETERMINED:
			if (
				self.unconditional_expected_cost_exact is None
				or self.conditional_expected_cost_exact is None
			):
				raise ValueError(
					"a determined expected-cost result needs unconditional and conditional costs"
				)
		elif self.status is AcquisitionStatus.DETERMINED_CONDITIONAL:
			if (
				self.unconditional_expected_cost_exact is not None
				or self.conditional_expected_cost_exact is None
			):
				raise ValueError("a conditional result needs only a conditional cost")
		elif self.status in (
			AcquisitionStatus.UNDETERMINED,
			AcquisitionStatus.ALL_FAILURE,
			AcquisitionStatus.INCONSISTENT,
			AcquisitionStatus.NO_MODEL_MASS,
		):
			if (
				self.conditional_expected_cost_exact is not None
				or self.unconditional_expected_cost_exact is not None
			):
				raise ValueError("this status cannot claim an expected cost")
			if self.status is AcquisitionStatus.ALL_FAILURE:
				if self.outcome is None or self.outcome.successful != 0:
					raise ValueError("an all-failure result needs an all-failure outcome")
			if self.status is AcquisitionStatus.INCONSISTENT:
				if self.outcome is None or self.outcome.total_completions != 0:
					raise ValueError("an inconsistent result needs an empty outcome")
			if self.status is AcquisitionStatus.NO_MODEL_MASS:
				if self.prior_total_mass_exact != 0:
					raise ValueError("a no-model-mass result needs zero examined mass")


@dataclass(frozen=True)
class _State:
	constraint: Constraint
	outcome: AcquisitionOutcome
	verdict_weight: Mapping[str, Fraction]
	failure_weight: Fraction
	total_weight: Fraction
	support_size: int

	@property
	def success_weight(self) -> Fraction:
		return sum(self.verdict_weight.values(), Fraction(0))


@dataclass(frozen=True)
class _PriorInfo:
	total_mass: Fraction
	support_size: int
	callback_queries: int
	description: str


@dataclass(frozen=True)
class _ModelSnapshot:
	"""One validated immutable prior/cost snapshot for acquisition reuse."""

	prior: Prior
	cost_model: CostModel
	exact_prior: _ExactPrior
	prior_info: _PriorInfo
	costs: Mapping[str, Fraction]
	cost_queries: int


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
	states_attempted: int,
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
	for name, value in (
		("states", states),
		("states_attempted", states_attempted),
		("state_bound", state_bound),
	):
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
	if states_attempted < states:
		raise ValueError("states_attempted cannot be smaller than completed states")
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
		prior: Optional[_ExactPrior],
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
		self.states_attempted = 0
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
		return self.classifier.evaluate(MappingProxyType(dict(assignment)))

	def _weight(self, assignment: Mapping[str, object]) -> Fraction:
		if self.prior is None:
			return Fraction(0)
		self.model_queries += 1
		return self.prior.weight(assignment)

	def state(self, constraint: Constraint) -> _State:
		cached = self._states.get(constraint)
		if cached is not None:
			return cached
		self.ledger.charge(BudgetPool.STATES)
		self.states_attempted += 1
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
				fixed_verdict_weight: Mapping[str, Fraction] = MappingProxyType(
					{result.value: weight} if weight > 0 else {}
				)
				failure_weight = Fraction(0)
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
			verdict_weight: Dict[str, Fraction] = {}
			failure_weight = Fraction(0)
			total_weight = Fraction(0)
			support = 0
			for child in children:
				counts.update(child.outcome.verdict_counts)
				failures.update(child.outcome.failure_counts)
				for verdict, weight in child.verdict_weight.items():
					verdict_weight[verdict] = verdict_weight.get(verdict, Fraction(0)) + weight
				failure_weight += child.failure_weight
				total_weight += child.total_weight
				support += child.support_size
			outcome = AcquisitionOutcome(
				sum(counts.values()) + sum(failures.values()), dict(counts), dict(failures)
			)
			state = _State(
				constraint,
				outcome,
				MappingProxyType(verdict_weight),
				failure_weight,
				total_weight,
				support,
			)
		self._states[constraint] = state
		return state

	def result_common(self) -> Tuple[int, int, int, BudgetUsage]:
		return (
			len(self._states),
			self.states_attempted,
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
	conditional: Optional[Fraction]
	unconditional: Optional[Fraction]
	conditional_questions: Tuple[str, ...]
	unconditional_questions: Tuple[str, ...]


def _snapshot_costs(
	cost_model: CostModel, classifier: Classifier
) -> Tuple[Mapping[str, Fraction], int]:
	"""Retrieve each leaf cost once and retain exact validated values."""
	if isinstance(cost_model, PerLeafCostModel):
		unknown = set(cost_model.costs) - set(classifier.leaves)
		if unknown:
			raise InvalidAcquisitionInput(f"cost model names unknown leaves: {sorted(unknown)!r}")
	costs: Dict[str, Fraction] = {}
	for leaf in classifier.leaves:
		try:
			cost = cost_model.cost(leaf)
		except BudgetExhausted:
			raise
		except Exception as error:
			raise InvalidAcquisitionInput(f"{leaf}: cost model lookup failed: {error}") from error
		costs[leaf] = _as_fraction(cost, f"{leaf} cost")
	return (MappingProxyType(costs), len(classifier.leaves))


class _ExpectedEngine(_BaseEngine):
	def __init__(
		self,
		classifier: Classifier,
		domain: DeclaredDomain,
		constraint: Constraint,
		ledger: BudgetLedger,
		validator: ValueValidator,
		prior: _ExactPrior,
		costs: Mapping[str, Fraction],
		cost_queries: int,
		greedy: bool,
	) -> None:
		super().__init__(classifier, domain, constraint, ledger, validator, prior)
		self.costs = costs
		self.cost_queries = cost_queries
		self.greedy = greedy
		self._memo: Dict[Constraint, _ExpectedValue] = {}
		self._viable: Dict[Constraint, bool] = {}

	def _cost(self, leaf: str) -> Fraction:
		return self.costs[leaf]

	def _entropy(self, weights: Mapping[str, Fraction]) -> float:
		total = sum(weights.values(), Fraction(0))
		if total <= 0:
			return 0.0
		terms = []
		for weight in weights.values():
			if weight <= 0:
				continue
			ratio = float(weight / total)
			if ratio <= 0:
				continue
			terms.append(-ratio * math.log2(ratio))
		return sum(terms)

	def information_gain(self, constraint: Constraint, leaf: str) -> Optional[float]:
		if leaf not in self.classifier.leaves:
			raise InvalidAcquisitionInput(f"{leaf}: unknown classifier leaf")
		state = self.state(constraint)
		if state.success_weight <= 0:
			return None
		allowed = self._allowed(leaf, constraint)
		if len(allowed) <= 1:
			return 0.0
		base = self._entropy(state.verdict_weight)
		weighted = 0.0
		for value in allowed:
			child = self.state(self._child(constraint, leaf, value))
			if child.success_weight <= 0:
				continue
			weighted += float(child.success_weight / state.success_weight) * self._entropy(
				child.verdict_weight
			)
		return max(0.0, base - weighted)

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
	) -> Tuple[Optional[Fraction], Optional[Fraction]]:
		state = self.state(constraint)
		cost = self._cost(leaf)
		conditional: Optional[Fraction] = None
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
		unconditional: Optional[Fraction] = None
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

	def _candidate_key(self, constraint: Constraint, leaf: str) -> Tuple[int, Fraction, str]:
		gain = self.information_gain(constraint, leaf)
		if gain is None or gain <= 0:
			return (0, Fraction(0), leaf)
		gain_fraction = Fraction.from_float(gain)
		cost = self._cost(leaf)
		if cost == 0:
			# A positive information gain at zero cost has infinite ratio.
			return (2, Fraction(0), leaf)
		return (1, gain_fraction / cost, leaf)

	def value(self, constraint: Constraint) -> _ExpectedValue:
		cached = self._memo.get(constraint)
		if cached is not None:
			return cached
		state = self.state(constraint)
		outcome = state.outcome
		if state.total_weight <= 0:
			# No model mass here means no expected cost, even if a policy would
			# exist over the admissible completions.
			value = _ExpectedValue(None, None, (), ())
		elif outcome.successful == 0:
			value = _ExpectedValue(None, None, (), ())
		else:
			conditional_base = (
				Fraction(0) if state.success_weight > 0 and len(state.verdict_weight) == 1 else None
			)
			unconditional_base = (
				Fraction(0)
				if not outcome.failure_counts and len(outcome.verdict_counts) == 1
				else None
			)
			if conditional_base is not None and unconditional_base is not None:
				value = _ExpectedValue(conditional_base, unconditional_base, (), ())
			elif not self.unresolved(constraint):
				value = _ExpectedValue(conditional_base, unconditional_base, (), ())
			elif conditional_base is not None:
				# The conditional policy is already terminal. Only unconditional
				# acquisition may need a question; never report a conditional one.
				value = self._value_with_missing_unconditional(constraint, conditional_base)
			elif unconditional_base is not None:
				value = self._value_with_missing_conditional(constraint, unconditional_base)
			else:
				candidates: Dict[str, Tuple[Optional[Fraction], Optional[Fraction]]] = {
					leaf: self._leaf_value(constraint, leaf) for leaf in self.unresolved(constraint)
				}
				if self.greedy:
					ordered = sorted(
						self.unresolved(constraint),
						key=lambda leaf: self._candidate_key(constraint, leaf),
						reverse=True,
					)
					chosen_conditional: Optional[str] = None
					chosen_unconditional: Optional[str] = None
					for leaf in ordered:
						candidate_conditional, candidate_unconditional = candidates[leaf]
						if chosen_conditional is None and candidate_conditional is not None:
							chosen_conditional = leaf
						if chosen_unconditional is None and candidate_unconditional is not None:
							chosen_unconditional = leaf
						if chosen_conditional is not None and chosen_unconditional is not None:
							break
					conditional = (
						candidates[chosen_conditional][0]
						if chosen_conditional is not None
						else None
					)
					unconditional = (
						candidates[chosen_unconditional][1]
						if chosen_unconditional is not None
						else None
					)
					value = _ExpectedValue(
						conditional,
						unconditional,
						(chosen_conditional,) if chosen_conditional is not None else (),
						((chosen_unconditional,) if chosen_unconditional is not None else ()),
					)
				else:
					best_conditional: Optional[Fraction] = None
					best_unconditional: Optional[Fraction] = None
					conditional_questions: list[str] = []
					unconditional_questions: list[str] = []
					for leaf in self.unresolved(constraint):
						conditional, unconditional = candidates[leaf]
						if conditional is not None:
							if best_conditional is None or conditional < best_conditional:
								best_conditional = conditional
								conditional_questions = [leaf]
							elif conditional == best_conditional:
								conditional_questions.append(leaf)
						if unconditional is not None:
							if best_unconditional is None or unconditional < best_unconditional:
								best_unconditional = unconditional
								unconditional_questions = [leaf]
							elif unconditional == best_unconditional:
								unconditional_questions.append(leaf)
					value = _ExpectedValue(
						best_conditional,
						best_unconditional,
						tuple(conditional_questions),
						tuple(unconditional_questions),
					)
		self._memo[constraint] = value
		return value

	def _value_with_missing_unconditional(
		self, constraint: Constraint, conditional_base: Fraction
	) -> _ExpectedValue:
		"""Find an unconditional policy when the conditional policy is terminal."""
		candidates = {
			leaf: self._leaf_value(constraint, leaf) for leaf in self.unresolved(constraint)
		}
		if self.greedy:
			ordered = sorted(
				self.unresolved(constraint),
				key=lambda leaf: self._candidate_key(constraint, leaf),
				reverse=True,
			)
			for leaf in ordered:
				_, unconditional = candidates[leaf]
				if unconditional is not None:
					return _ExpectedValue(conditional_base, unconditional, (), (leaf,))
			return _ExpectedValue(conditional_base, None, (), ())
		best: Optional[Fraction] = None
		questions: list[str] = []
		for leaf in self.unresolved(constraint):
			_, unconditional = candidates[leaf]
			if unconditional is None:
				continue
			if best is None or unconditional < best:
				best = unconditional
				questions = [leaf]
			elif unconditional == best:
				questions.append(leaf)
		return _ExpectedValue(conditional_base, best, (), tuple(questions))

	def _value_with_missing_conditional(
		self, constraint: Constraint, unconditional_base: Fraction
	) -> _ExpectedValue:
		"""Find a conditional policy when the unconditional policy is terminal."""
		candidates = {
			leaf: self._leaf_value(constraint, leaf) for leaf in self.unresolved(constraint)
		}
		if self.greedy:
			ordered = sorted(
				self.unresolved(constraint),
				key=lambda leaf: self._candidate_key(constraint, leaf),
				reverse=True,
			)
			for leaf in ordered:
				conditional, _ = candidates[leaf]
				if conditional is not None:
					return _ExpectedValue(conditional, unconditional_base, (leaf,), ())
			return _ExpectedValue(None, unconditional_base, (), ())
		best: Optional[Fraction] = None
		questions: list[str] = []
		for leaf in self.unresolved(constraint):
			conditional, _ = candidates[leaf]
			if conditional is None:
				continue
			if best is None or conditional < best:
				best = conditional
				questions = [leaf]
			elif conditional == best:
				questions.append(leaf)
		return _ExpectedValue(best, unconditional_base, tuple(questions), ())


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


def acquisition_state_bound(
	classifier: Classifier,
	domain: DeclaredDomain,
	constraint: Optional[Constraint] = None,
) -> int:
	"""Return the acquisition state-space upper bound, without doing any work.

	The bound is the same conservative count the acquisition engines use:
	``product(width + 1)`` over every leaf whose currently admissible width is
	larger than one. A leaf contributes one state when it is fixed. The helper is
	read-only: it neither validates through a ledger nor charges, refuses, or
	terminates one. Callers compare the result with the ledger's remaining
	``states`` budget before deciding whether to attempt acquisition.

	This is an upper bound, not the number of states an actual search visits and
	not a proof that acquisition is impossible. A malformed classifier, domain,
	or constraint is rejected with ``TypeError`` or ``ValueError``.
	"""
	if not isinstance(classifier, Classifier):
		raise TypeError("classifier must implement the Classifier protocol")
	if not isinstance(domain, DeclaredDomain):
		raise TypeError("domain must be a DeclaredDomain")
	actual_constraint = _constraint_or_empty(constraint)
	classifier_leaves = tuple(classifier.leaves)
	if not classifier_leaves:
		raise ValueError("classifier must declare at least one leaf")
	if len(set(classifier_leaves)) != len(classifier_leaves):
		raise ValueError("classifier leaves must be unique")
	for leaf in classifier_leaves:
		if not isinstance(leaf, str) or not leaf:
			raise ValueError("classifier leaves must be non-empty strings")
		if leaf not in domain.values:
			raise ValueError(f"{leaf}: the domain does not declare this leaf")
	for leaf in actual_constraint.leaves:
		if leaf not in classifier_leaves:
			raise ValueError(f"{leaf}: the constraint names a leaf outside the classifier")
	bound = 1
	for leaf in classifier_leaves:
		allowed = actual_constraint.allowed.get(leaf, domain.values[leaf])
		width = len(allowed)
		if width == 0:
			raise ValueError(f"{leaf}: the constraint admits no value")
		if width > 1:
			bound *= width + 1
	return bound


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
		states, states_attempted, state_bound, usage = engine.result_common()
	except BudgetExhausted as error:
		if error.hard or error.pool is not BudgetPool.EVALUATIONS:
			raise
		states = len(engine._states)
		states_attempted = engine.states_attempted
		state_bound = engine._state_bound
		return AcquisitionResult(
			status=AcquisitionStatus.UNKNOWN,
			outcome=None,
			depth=None,
			conditional_depth=None,
			first_question=None,
			first_questions=(),
			states=states,
			states_attempted=states_attempted,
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
		states_attempted=states_attempted,
		state_bound=state_bound,
		complete=True,
		exhausted=False,
		exhausted_reason=None,
		budget_usage=usage,
		note="model-free minimax over currently admissible finite completions",
	)


def _snapshot_prior(
	prior: Prior, classifier: Classifier, domain: DeclaredDomain, ledger: BudgetLedger
) -> Tuple[_ExactPrior, _PriorInfo]:
	"""Validate a prior once and return an exact operation-local snapshot."""
	validate_classifier(classifier)
	validate_domain(domain, classifier, StructuralValidator(), ledger)
	if isinstance(prior, UniformPrior):
		count = _completion_count(domain, classifier)
		return (
			_UniformExactPrior(),
			_PriorInfo(Fraction(count), count, 0, "uniform prior supplied explicitly"),
		)
	if isinstance(prior, FactorizedPrior):
		exact_leaf: Dict[str, Mapping[Hashable, Fraction]] = {}
		total = Fraction(1)
		support = 1
		for leaf in classifier.leaves:
			if leaf not in prior.per_leaf:
				raise InvalidAcquisitionInput(
					f"factorized prior must name every classifier leaf; missing {leaf!r}"
				)
			weights = prior.per_leaf[leaf]
			domain_keys = {value_key(value) for value in domain.values[leaf]}
			exact_weights: Dict[Hashable, Fraction] = {}
			for key, raw_weight in weights.items():
				ledger.charge(BudgetPool.VALIDATIONS)
				if key not in domain_keys:
					raise InvalidAcquisitionInput(
						f"{leaf}: prior value is outside the declared domain"
					)
				exact_weights[key] = _as_fraction(raw_weight, f"{leaf} prior weight")
			for key in domain_keys:
				if key not in exact_weights:
					raise InvalidAcquisitionInput(
						f"{leaf}: factorized prior must record every admissible value"
					)
			weight_sum = sum(exact_weights.values(), Fraction(0))
			if weight_sum <= 0:
				raise InvalidAcquisitionInput(f"{leaf}: prior weights sum to zero")
			total *= weight_sum
			support *= sum(1 for weight in exact_weights.values() if weight > 0)
			exact_leaf[leaf] = MappingProxyType(exact_weights)
		for leaf in prior.per_leaf:
			if leaf not in classifier.leaves:
				raise InvalidAcquisitionInput(f"prior names unknown leaf {leaf!r}")
		if total <= 0:
			raise InvalidAcquisitionInput("factorized prior total mass must be positive")
		return (
			_FactorizedExactPrior(MappingProxyType(exact_leaf)),
			_PriorInfo(total, support, 0, "factorized prior supplied explicitly"),
		)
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
		exact_table: Dict[Hashable, Fraction] = {}
		total = Fraction(0)
		support = 0
		for key in expected:
			ledger.charge(BudgetPool.VALIDATIONS)
			exact_weight = _as_fraction(prior.table[key], "correlated prior weight")
			exact_table[key] = exact_weight
			total += exact_weight
			if exact_weight > 0:
				support += 1
		if total <= 0:
			raise InvalidAcquisitionInput("correlated prior total mass must be positive")
		return (
			_CorrelatedExactPrior(MappingProxyType(exact_table), prior.leaves),
			_PriorInfo(total, support, 0, "correlated prior supplied explicitly"),
		)
	product = _completion_count(domain, classifier)
	if product > MAX_CUSTOM_PRIOR_SUPPORT:
		raise InvalidAcquisitionInput(
			f"custom prior validation would examine {product} assignments, above "
			f"the support cap {MAX_CUSTOM_PRIOR_SUPPORT}"
		)
	table: Dict[Hashable, Fraction] = {}
	total = Fraction(0)
	support = 0
	callback_queries = 0
	for values in itertools.product(*(domain.values[leaf] for leaf in classifier.leaves)):
		assignment = dict(zip(classifier.leaves, values))
		ledger.charge(BudgetPool.VALIDATIONS)
		callback_queries += 1
		try:
			custom_weight = prior.weight(MappingProxyType(dict(assignment)))
		except BudgetExhausted:
			raise
		except Exception as error:
			raise InvalidAcquisitionInput(f"prior weight failed: {error}") from error
		number = _as_fraction(custom_weight, "prior weight")
		key = assignment_key(assignment, classifier.leaves)
		table[key] = number
		total += number
		if number > 0:
			support += 1
	if total <= 0:
		raise InvalidAcquisitionInput("prior total mass must be positive")
	return (
		_SampledExactPrior(MappingProxyType(table), classifier.leaves),
		_PriorInfo(total, support, callback_queries, "custom prior supplied explicitly"),
	)


def _completion_count(domain: DeclaredDomain, classifier: Classifier) -> int:
	total = 1
	for leaf in classifier.leaves:
		total *= len(domain.values[leaf])
	return total


def validate_prior_and_cost(
	prior: Prior,
	cost_model: CostModel,
	classifier: Classifier,
	domain: DeclaredDomain,
	*,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
) -> _ModelSnapshot:
	"""Validate an explicit prior and cost model without acquisition search.

	This performs the same one-time input validation ``expected_cost_acquisition``
	does before its recurrence, including charging validation work to the supplied
	cumulative ledger. It builds no acquisition states and evaluates no
	completion. The returned immutable snapshot can be passed to
	``expected_cost_acquisition`` so a custom prior or cost model is not queried
	again. A caller can therefore report an affordability preflight after
	validation without hiding a malformed model or changing single-snapshot
	semantics.
	"""
	if not isinstance(prior, Prior):
		raise TypeError("prior must implement the Prior protocol")
	if not isinstance(cost_model, CostModel):
		raise TypeError("cost_model must implement the CostModel protocol")
	operation_ledger, _ = _ledger_for(ledger, budget)
	exact_prior, prior_info = _snapshot_prior(prior, classifier, domain, operation_ledger)
	costs, cost_queries = _snapshot_costs(cost_model, classifier)
	return _ModelSnapshot(
		prior=prior,
		cost_model=cost_model,
		exact_prior=exact_prior,
		prior_info=prior_info,
		costs=MappingProxyType(dict(costs)),
		cost_queries=cost_queries,
	)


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
	snapshot: Optional[_ModelSnapshot] = None,
) -> ExpectedCostResult:
	"""Return exact or greedy expected acquisition cost under an explicit model.

	No prior or cost model is implicit. The exact recurrence uses ``Fraction``
	arithmetic over the exact binary values supplied by the caller. Reported
	floats are rounded views; ``*_exact`` fields carry the mathematical values.
	``greedy=True`` is a labelled information-gain-per-cost heuristic, not an
	optimality claim; its entropy calculation uses floating-point logarithms.

	``snapshot`` is the optional immutable result of ``validate_prior_and_cost``.
	When supplied it must have been built from the same prior and cost-model
	objects; the acquisition reuses its exact snapshot instead of querying the
	caller's model again. Without it, one fresh snapshot is built here.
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
	if snapshot is None:
		exact_prior, prior_info = _snapshot_prior(prior, classifier, domain, actual_ledger)
		costs, cost_queries = _snapshot_costs(cost_model, classifier)
	else:
		if not isinstance(snapshot, _ModelSnapshot):
			raise TypeError("snapshot must be a validated model snapshot or None")
		if snapshot.prior is not prior or snapshot.cost_model is not cost_model:
			raise ValueError("snapshot was built from different prior or cost-model objects")
		exact_prior = snapshot.exact_prior
		prior_info = snapshot.prior_info
		costs = snapshot.costs
		cost_queries = snapshot.cost_queries
	engine = _ExpectedEngine(
		classifier,
		domain,
		actual_constraint,
		actual_ledger,
		actual_validator,
		exact_prior,
		costs,
		cost_queries,
		greedy,
	)
	try:
		value = engine.value(engine.constraint)
		state = engine.state(engine.constraint)
		states, states_attempted, state_bound, usage = engine.result_common()
	except BudgetExhausted as error:
		if error.hard or error.pool is not BudgetPool.EVALUATIONS:
			raise
		states = len(engine._states)
		states_attempted = engine.states_attempted
		state_bound = engine._state_bound
		return ExpectedCostResult(
			status=AcquisitionStatus.UNKNOWN,
			outcome=None,
			conditional_expected_cost=None,
			unconditional_expected_cost=None,
			conditional_expected_cost_exact=None,
			unconditional_expected_cost_exact=None,
			first_question=None,
			first_questions=(),
			conditional_first_question=None,
			conditional_first_questions=(),
			unconditional_first_question=None,
			unconditional_first_questions=(),
			first_question_information_gain=None,
			failure_probability=None,
			success_probability=None,
			failure_probability_exact=None,
			success_probability_exact=None,
			probability_one_under_model=None,
			unconditional_over_admissible=None,
			prior_total_mass=None,
			prior_support_size=None,
			prior_domain_mass=_small_probability(prior_info.total_mass),
			prior_domain_support_size=prior_info.support_size,
			prior_callback_queries=prior_info.callback_queries,
			prior_total_mass_exact=None,
			prior_success_mass_exact=None,
			prior_failure_mass_exact=None,
			prior_domain_mass_exact=prior_info.total_mass,
			model_queries=engine.model_queries,
			cost_queries=engine.cost_queries,
			greedy=greedy,
			states=states,
			states_attempted=states_attempted,
			state_bound=state_bound,
			complete=False,
			exhausted=True,
			exhausted_reason=error.pool.value,
			budget_usage=actual_ledger.usage(),
			note="the examination stopped at the evaluation budget",
		)
	outcome = state.outcome
	total_weight = state.total_weight
	success_weight = state.success_weight
	failure_weight = state.failure_weight
	total_exact: Optional[Fraction] = total_weight
	success_exact: Optional[Fraction] = success_weight
	failure_exact: Optional[Fraction] = failure_weight
	failure_probability_exact: Optional[Fraction] = None
	success_probability_exact: Optional[Fraction] = None
	if total_weight > 0:
		failure_probability_exact = failure_weight / total_weight
		success_probability_exact = success_weight / total_weight
	probability_one: Optional[bool]
	if total_weight > 0:
		probability_one = len(state.verdict_weight) == 1 and failure_weight == 0
	else:
		probability_one = None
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
	conditional_questions = value.conditional_questions
	unconditional_questions = value.unconditional_questions
	conditional_first = conditional_questions[0] if conditional_questions else None
	unconditional_first = unconditional_questions[0] if unconditional_questions else None
	primary_questions = (
		unconditional_questions if value.unconditional is not None else conditional_questions
	)
	first_question = primary_questions[0] if primary_questions else None
	first_gain: Optional[float] = None
	if first_question is not None:
		gain = engine.information_gain(engine.constraint, first_question)
		if gain is not None:
			first_gain = max(0.0, gain)
	return ExpectedCostResult(
		status=status,
		outcome=outcome,
		conditional_expected_cost=_finite_float(value.conditional),
		unconditional_expected_cost=_finite_float(value.unconditional),
		conditional_expected_cost_exact=value.conditional,
		unconditional_expected_cost_exact=value.unconditional,
		first_question=first_question,
		first_questions=primary_questions,
		conditional_first_question=conditional_first,
		conditional_first_questions=conditional_questions,
		unconditional_first_question=unconditional_first,
		unconditional_first_questions=unconditional_questions,
		first_question_information_gain=first_gain,
		failure_probability=_small_probability(failure_probability_exact),
		success_probability=_small_probability(success_probability_exact),
		failure_probability_exact=failure_probability_exact,
		success_probability_exact=success_probability_exact,
		probability_one_under_model=probability_one,
		unconditional_over_admissible=unconditional_over_admissible,
		prior_total_mass=_small_probability(total_exact),
		prior_support_size=state.support_size,
		prior_domain_mass=_small_probability(prior_info.total_mass),
		prior_domain_support_size=prior_info.support_size,
		prior_callback_queries=prior_info.callback_queries,
		prior_total_mass_exact=total_exact,
		prior_success_mass_exact=success_exact,
		prior_failure_mass_exact=failure_exact,
		prior_domain_mass_exact=prior_info.total_mass,
		model_queries=engine.model_queries,
		cost_queries=engine.cost_queries,
		greedy=greedy,
		states=states,
		states_attempted=states_attempted,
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
) -> Optional[float]:
	"""Return conditional-on-success verdict entropy reduction for ``leaf``.

	``None`` means the quantity is undefined because the examined constraint has
	no positive successful prior mass; ``0.0`` is a defined zero gain, including
	an already-fixed leaf. This standalone API deliberately requires only a prior:
	it reports raw entropy reduction, not cost-sensitive acquisition, so no cost
	model is involved.
	"""
	actual_ledger, _ = _ledger_for(ledger, budget)
	actual_validator = _validator_or_default(validator)
	exact_prior, _ = _snapshot_prior(prior, classifier, domain, actual_ledger)
	zero_costs = MappingProxyType({leaf_name: Fraction(0) for leaf_name in classifier.leaves})
	engine = _ExpectedEngine(
		classifier,
		domain,
		constraint,
		actual_ledger,
		actual_validator,
		exact_prior,
		zero_costs,
		0,
		False,
	)
	return engine.information_gain(engine.constraint, leaf)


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
	"MAX_CUSTOM_PRIOR_SUPPORT",
	"PerLeafCostModel",
	"Prior",
	"UniformPrior",
	"UnitCostModel",
	"acquisition_state_bound",
	"assignment_key",
	"expected_cost_acquisition",
	"information_gain",
	"minimax_acquisition",
	"validate_prior_and_cost",
]
