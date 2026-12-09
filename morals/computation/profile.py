#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Basic selected-profile determination over a common admissible domain.

The profile map returns the ordered vector of verdicts from every selected
classifier on a common assignment. Determination is a claim about that vector, not
an enumeration of every reachable vector and not a global explanation. The
component classifiers are examined over projections of one common finite domain:
shared leaves represent the same facts, and no component is evaluated over an
unrelated domain or assessment.

The primary algorithm composes the component scans. Their ordinary cost is the sum
of the projected products, not the union product. Component witnesses are combined
only as evidence: a compatible combination is a real joint-success witness because
each component's witness already succeeded on its own leaves. A combination that
is incompatible does not prove that no other joint success exists. When the
component evidence is inconclusive, an explicitly bounded common-domain
enumeration may resolve the result if the completions budget allows it; it is never
the automatic primary path. Failure to find a witness is UNKNOWN, not
NO_JOINT_SUCCESS. NO_JOINT_SUCCESS requires either a completely examined component
with no successful outcome or a completed common-domain enumeration.

Failures are not verdicts and never appear as entries in a successful vector.
Incomplete component examinations, incomplete joint searches, unsupported
components, inconsistent domains, and established mathematical conclusions are
distinct. This module does not implement global profile explanations, all-reachable
vector enumeration as a general feature, shared-premise acquisition, moral
consensus scoring, or aggregation into one verdict. A finite profile result is
exact only for its declared common domain; it never substitutes a bounded integer
sample for a broader symbolic scope.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Dict, FrozenSet, List, Mapping, Optional, Sequence, Set, Tuple

from .budget import BudgetExhausted, BudgetLedger, BudgetPool, BudgetUsage, ResourceBudget
from .classifier import Classifier
from .domain import Constraint, DeclaredDomain
from .space import Scan, _product_size
from .types import ClaimStrength, ProfileStatus, ScanStatus
from .validation import (
	InvalidConstraint,
	InvalidDomain,
	validate_classifier,
	validate_constraint,
	validate_domain,
)
from .values import (
	StructuralValidator,
	UnsupportedValue,
	ValueValidator,
	_key_of_frozen,
	freeze_assignment,
	value_key,
)


class InvalidProfileInput(ValueError):
	"""A profile input is malformed, duplicated, or inconsistent with its domain."""


class ProfileComponentStatus(str, Enum):
	"""How one selected component was examined."""

	SUPPORTED = "supported"
	EXHAUSTED = "exhausted"
	NOT_EXAMINED = "not_examined"
	UNSUPPORTED = "unsupported"
	INCONSISTENT = "inconsistent"


@dataclass(frozen=True)
class ProfileComponent:
	"""One selected classifier and the leaves it requires.

	The common domain is the authority for values. ``classifier`` is ``None`` when
	the adapter has already found the component unsupported or inconsistent.
	``unavailable_status`` distinguishes those cases; a reason is required. Such a
	component is reported but cannot participate in a joint-success proof.
	"""

	engine_id: str
	leaves: Tuple[str, ...]
	classifier: Optional[Classifier] = None
	validator: ValueValidator = field(default_factory=StructuralValidator)
	unavailable_status: Optional[ProfileComponentStatus] = None
	unavailable_reason: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id.strip():
			raise InvalidProfileInput("engine_id must be a non-empty string")
		if not isinstance(self.leaves, tuple):
			raise InvalidProfileInput("leaves must be a tuple")
		seen: Set[str] = set()
		for leaf in self.leaves:
			if not isinstance(leaf, str) or not leaf:
				raise InvalidProfileInput("every component leaf must be a non-empty string")
			if leaf in seen:
				raise InvalidProfileInput(f"duplicate component leaf {leaf!r}")
			seen.add(leaf)
		if not isinstance(self.validator, ValueValidator):
			raise InvalidProfileInput("validator must implement validate_value")
		if self.classifier is None:
			if self.unavailable_status not in (
				ProfileComponentStatus.UNSUPPORTED,
				ProfileComponentStatus.INCONSISTENT,
			):
				raise InvalidProfileInput(
					"an unavailable component must be unsupported or inconsistent"
				)
			if not isinstance(self.unavailable_reason, str) or not self.unavailable_reason.strip():
				raise InvalidProfileInput("an unavailable component needs a non-empty reason")
			return
		if self.unavailable_status is not None or self.unavailable_reason is not None:
			raise InvalidProfileInput("a supported component cannot be unavailable")
		if not isinstance(self.classifier, Classifier):
			raise InvalidProfileInput("classifier must implement leaves and evaluate")
		if not isinstance(self.classifier.leaves, tuple):
			raise InvalidProfileInput("classifier.leaves must be a tuple")
		if self.classifier.leaves != self.leaves:
			raise InvalidProfileInput(
				f"{self.engine_id}: component leaves must equal classifier.leaves"
			)


@dataclass(frozen=True)
class ProfileComponentResult:
	"""The examination evidence for one selected component."""

	engine_id: str
	status: ProfileComponentStatus
	leaves: Tuple[str, ...]
	scan: Optional[Scan] = None
	projected_domain: Optional[DeclaredDomain] = None
	projected_constraint: Optional[Constraint] = None
	reason: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise InvalidProfileInput("component result engine_id must be non-empty")
		if not isinstance(self.status, ProfileComponentStatus):
			raise InvalidProfileInput("component result status must be a ProfileComponentStatus")
		if not isinstance(self.leaves, tuple):
			raise InvalidProfileInput("component result leaves must be a tuple")
		for leaf in self.leaves:
			if not isinstance(leaf, str) or not leaf:
				raise InvalidProfileInput("component result leaves must be non-empty strings")
		if self.scan is not None and not isinstance(self.scan, Scan):
			raise InvalidProfileInput("component scan must be a Scan or None")
		if self.projected_domain is not None and not isinstance(
			self.projected_domain, DeclaredDomain
		):
			raise InvalidProfileInput("projected_domain must be a DeclaredDomain or None")
		if self.projected_constraint is not None and not isinstance(
			self.projected_constraint, Constraint
		):
			raise InvalidProfileInput("projected_constraint must be a Constraint or None")
		if self.status in (
			ProfileComponentStatus.UNSUPPORTED,
			ProfileComponentStatus.INCONSISTENT,
		):
			if self.scan is not None or self.projected_domain is not None:
				raise InvalidProfileInput("an unavailable component cannot carry scan evidence")
			if self.projected_constraint is not None:
				raise InvalidProfileInput("an unavailable component cannot carry a constraint")
			if not isinstance(self.reason, str) or not self.reason:
				raise InvalidProfileInput("an unavailable component needs a reason")
		else:
			if self.reason is not None:
				raise InvalidProfileInput("an examined component result cannot be unavailable")
			if self.status is ProfileComponentStatus.NOT_EXAMINED:
				if self.scan is not None:
					raise InvalidProfileInput("a not-examined component cannot carry a scan")
			else:
				if self.scan is None:
					raise InvalidProfileInput("an examined component needs a scan")
				if self.status is ProfileComponentStatus.SUPPORTED and not self.scan.complete:
					raise InvalidProfileInput("a supported component needs an exhaustive scan")
				if self.status is ProfileComponentStatus.EXHAUSTED and self.scan.complete:
					raise InvalidProfileInput("an exhausted component needs an incomplete scan")

	@property
	def failure_count(self) -> int:
		if self.scan is None:
			return 0
		return sum(self.scan.failures.values())


def _require_string_tuple(value: object, name: str) -> Tuple[str, ...]:
	if not isinstance(value, tuple):
		raise InvalidProfileInput(f"{name} must be a tuple")
	seen: Set[str] = set()
	for item in value:
		if not isinstance(item, str) or not item:
			raise InvalidProfileInput(f"{name} must contain non-empty strings")
		if item in seen:
			raise InvalidProfileInput(f"{name} contains duplicate {item!r}")
		seen.add(item)
	return value


def _require_vector(
	value: object, name: str, engines: Tuple[str, ...]
) -> Tuple[Tuple[str, str], ...]:
	if not isinstance(value, tuple):
		raise InvalidProfileInput(f"{name} must be a tuple")
	if len(value) != len(engines):
		raise InvalidProfileInput(f"{name} must contain one entry per selected engine")
	seen_engines: Set[str] = set()
	for entry in value:
		if not isinstance(entry, tuple) or len(entry) != 2:
			raise InvalidProfileInput(f"{name} entries must be (engine_id, verdict) pairs")
		engine_id, verdict = entry
		if engine_id not in engines:
			raise InvalidProfileInput(f"{name} names unknown engine {engine_id!r}")
		if engine_id in seen_engines:
			raise InvalidProfileInput(f"{name} duplicates engine {engine_id!r}")
		if not isinstance(verdict, str) or not verdict:
			raise InvalidProfileInput(f"{name} verdicts must be non-empty strings")
		seen_engines.add(engine_id)
	if tuple(entry[0] for entry in value) != engines:
		raise InvalidProfileInput(f"{name} must follow the selected engine order")
	return value


@dataclass(frozen=True)
class ProfileReport:
	"""One selected-profile determination report.

	The vector fields contain successful verdict vectors only. Evaluation failures
	remain in the per-component scans and in ``failure_components``.
	``vectors_complete`` is true only when the result establishes that
	``distinct_successful_vectors`` is the complete set of distinct vectors; a
	determination or no-joint proof does, a bounded search that found two vectors
	does not.
	"""

	status: ProfileStatus
	engines: Tuple[str, ...]
	budget_usage: BudgetUsage
	note: str
	common_domain: Optional[DeclaredDomain] = None
	common_constraint: Optional[Constraint] = None
	successful_vector: Optional[Tuple[Tuple[str, str], ...]] = None
	joint_success_witness: Optional[Mapping[str, object]] = None
	distinct_successful_vectors: Tuple[Tuple[Tuple[str, str], ...], ...] = ()
	vectors_complete: bool = False
	component_results: Tuple[ProfileComponentResult, ...] = ()
	failure_components: Tuple[str, ...] = ()
	unsupported_components: Mapping[str, str] = field(default_factory=dict)
	inconsistent_components: Mapping[str, str] = field(default_factory=dict)
	exhausted: bool = False
	exhausted_reason: Optional[str] = None
	claim_strength: Optional[ClaimStrength] = None

	def __post_init__(self) -> None:
		if not isinstance(self.status, ProfileStatus):
			raise InvalidProfileInput("status must be a ProfileStatus")
		engines = _require_string_tuple(self.engines, "engines")
		if not engines and self.status is not ProfileStatus.INCONSISTENT:
			if self.status is not ProfileStatus.UNKNOWN:
				raise InvalidProfileInput("a profile needs at least one selected engine")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise InvalidProfileInput("budget_usage must be a BudgetUsage")
		if not isinstance(self.note, str):
			raise InvalidProfileInput("note must be a string")
		if self.common_domain is not None and not isinstance(self.common_domain, DeclaredDomain):
			raise InvalidProfileInput("common_domain must be a DeclaredDomain or None")
		if self.common_constraint is not None and not isinstance(
			self.common_constraint, Constraint
		):
			raise InvalidProfileInput("common_constraint must be a Constraint or None")
		if self.common_domain is None and self.common_constraint is not None:
			raise InvalidProfileInput("a common constraint needs a common domain")
		if self.successful_vector is not None:
			_require_vector(self.successful_vector, "successful_vector", engines)
		if self.joint_success_witness is not None:
			if not isinstance(self.joint_success_witness, Mapping):
				raise InvalidProfileInput("joint_success_witness must be a mapping or None")
			if self.common_domain is None:
				raise InvalidProfileInput("a joint witness needs a common domain")
			if set(self.joint_success_witness) != set(self.common_domain.leaves):
				raise InvalidProfileInput("a joint witness must cover exactly the common leaves")
			frozen = freeze_assignment(
				{leaf: self.joint_success_witness[leaf] for leaf in self.common_domain.leaves}
			)
			if self.common_constraint is not None:
				effective = _effective_allowed(self.common_domain, self.common_constraint)
				for leaf, value in frozen.items():
					if not any(
						value_key(value) == value_key(candidate) for candidate in effective[leaf]
					):
						raise InvalidProfileInput(
							f"joint witness value for {leaf!r} is outside the common domain"
						)
			object.__setattr__(self, "joint_success_witness", frozen)
		if not isinstance(self.distinct_successful_vectors, tuple):
			raise InvalidProfileInput("distinct_successful_vectors must be a tuple")
		seen_vectors: Set[Tuple[Tuple[str, str], ...]] = set()
		for vector in self.distinct_successful_vectors:
			_require_vector(vector, "a distinct successful vector", engines)
			if vector in seen_vectors:
				raise InvalidProfileInput("distinct_successful_vectors contains a duplicate")
			seen_vectors.add(vector)
		if not isinstance(self.component_results, tuple):
			raise InvalidProfileInput("component_results must be a tuple")
		seen_result_engines: Set[str] = set()
		for result in self.component_results:
			if not isinstance(result, ProfileComponentResult):
				raise InvalidProfileInput(
					"component_results must contain ProfileComponentResult values"
				)
			if result.engine_id not in engines:
				raise InvalidProfileInput(
					f"component result names unknown engine {result.engine_id!r}"
				)
			if result.engine_id in seen_result_engines:
				raise InvalidProfileInput(f"duplicate component result for {result.engine_id!r}")
			seen_result_engines.add(result.engine_id)
		failure_components = _require_string_tuple(self.failure_components, "failure_components")
		if any(engine not in engines for engine in failure_components):
			raise InvalidProfileInput("failure_components names an unknown engine")
		if not isinstance(self.unsupported_components, Mapping):
			raise InvalidProfileInput("unsupported_components must be a mapping")
		unsupported: Dict[str, str] = {}
		for engine, reason in self.unsupported_components.items():
			if engine not in engines:
				raise InvalidProfileInput(f"unsupported_components names unknown engine {engine!r}")
			if not isinstance(reason, str) or not reason:
				raise InvalidProfileInput("an unsupported component needs a reason")
			unsupported[engine] = reason
		object.__setattr__(self, "unsupported_components", MappingProxyType(unsupported))
		if not isinstance(self.inconsistent_components, Mapping):
			raise InvalidProfileInput("inconsistent_components must be a mapping")
		inconsistent: Dict[str, str] = {}
		for engine, reason in self.inconsistent_components.items():
			if engine not in engines:
				raise InvalidProfileInput(
					f"inconsistent_components names unknown engine {engine!r}"
				)
			if not isinstance(reason, str) or not reason:
				raise InvalidProfileInput("an inconsistent component needs a reason")
			inconsistent[engine] = reason
		if set(inconsistent) & set(unsupported):
			raise InvalidProfileInput("a component cannot be both unsupported and inconsistent")
		object.__setattr__(self, "inconsistent_components", MappingProxyType(inconsistent))
		if not isinstance(self.exhausted, bool):
			raise InvalidProfileInput("exhausted must be a boolean")
		if self.exhausted and self.exhausted_reason is None:
			raise InvalidProfileInput("an exhausted report needs a reason")
		if not self.exhausted and self.exhausted_reason is not None:
			raise InvalidProfileInput("a non-exhausted report cannot carry a reason")
		if self.claim_strength is not None and not isinstance(self.claim_strength, ClaimStrength):
			raise InvalidProfileInput("claim_strength must be a ClaimStrength or None")
		if not isinstance(self.vectors_complete, bool):
			raise InvalidProfileInput("vectors_complete must be a boolean")
		self._validate_status(engines, seen_vectors, failure_components)

	def _validate_status(
		self,
		engines: Tuple[str, ...],
		seen_vectors: Set[Tuple[Tuple[str, str], ...]],
		failure_components: Tuple[str, ...],
	) -> None:
		status = self.status
		if status in (
			ProfileStatus.DETERMINED,
			ProfileStatus.DETERMINED_CONDITIONAL,
			ProfileStatus.NO_JOINT_SUCCESS,
			ProfileStatus.INCONSISTENT,
		):
			if self.exhausted:
				raise InvalidProfileInput("a complete profile conclusion cannot be exhausted")
		if status in (
			ProfileStatus.DETERMINED,
			ProfileStatus.DETERMINED_CONDITIONAL,
			ProfileStatus.NOT_DETERMINED,
			ProfileStatus.NO_JOINT_SUCCESS,
			ProfileStatus.INCONSISTENT,
		):
			if self.common_domain is None or self.common_constraint is None:
				raise InvalidProfileInput(
					"a profile conclusion needs a common domain and constraint"
				)
			if self.unsupported_components and status not in (
				ProfileStatus.NO_JOINT_SUCCESS,
				ProfileStatus.INCONSISTENT,
			):
				raise InvalidProfileInput(
					"a determination or non-determination cannot carry an unsupported component"
				)
			if self.inconsistent_components and status is not ProfileStatus.INCONSISTENT:
				raise InvalidProfileInput(
					"only an inconsistent profile can carry an inconsistent component"
				)
		if status is ProfileStatus.DETERMINED:
			if self.successful_vector is None:
				raise InvalidProfileInput("a determined profile needs a successful vector")
			if self.successful_vector not in seen_vectors:
				raise InvalidProfileInput("the successful vector must be among the known vectors")
			if len(seen_vectors) != 1:
				raise InvalidProfileInput("a determined profile has exactly one vector")
			if not self.vectors_complete:
				raise InvalidProfileInput("a determined profile has the complete vector set")
			if failure_components:
				raise InvalidProfileInput("a determined profile cannot have failing components")
			if self.claim_strength is not ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN:
				raise InvalidProfileInput("a determined profile claims the declared domain")
		elif status is ProfileStatus.DETERMINED_CONDITIONAL:
			if self.successful_vector is None:
				raise InvalidProfileInput("a conditional profile needs a successful vector")
			if self.successful_vector not in seen_vectors:
				raise InvalidProfileInput("the successful vector must be among the known vectors")
			if len(seen_vectors) != 1:
				raise InvalidProfileInput("a conditional profile has exactly one vector")
			if not self.vectors_complete:
				raise InvalidProfileInput("a conditional profile has the complete vector set")
			if self.joint_success_witness is None:
				raise InvalidProfileInput("a conditional profile needs a joint-success witness")
			if not failure_components:
				raise InvalidProfileInput("a conditional profile needs a failing component")
			if self.claim_strength is not ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN:
				raise InvalidProfileInput(
					"a complete conditional profile claims the declared domain"
				)
		elif status is ProfileStatus.NOT_DETERMINED:
			if self.successful_vector is not None:
				raise InvalidProfileInput(
					"a non-determined profile has no single successful vector"
				)
			if len(seen_vectors) < 2:
				raise InvalidProfileInput("non-determination needs two distinct successful vectors")
			if self.claim_strength not in (
				ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
				ClaimStrength.CONSERVATIVE,
			):
				raise InvalidProfileInput("non-determination needs a sound evidence strength")
			if self.exhausted and self.claim_strength is not ClaimStrength.CONSERVATIVE:
				raise InvalidProfileInput("an interrupted non-determination is conservative")
			if (
				self.vectors_complete
				and self.claim_strength is not ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
			):
				raise InvalidProfileInput("a complete vector set is an exhaustive claim")
		elif status is ProfileStatus.NO_JOINT_SUCCESS:
			if (
				self.successful_vector is not None
				or seen_vectors
				or self.joint_success_witness is not None
			):
				raise InvalidProfileInput("no-joint-success cannot carry joint evidence")
			if not self.vectors_complete:
				raise InvalidProfileInput("a no-joint proof has the complete empty vector set")
			if self.claim_strength is not ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN:
				raise InvalidProfileInput("a proved no-joint-success claims the declared domain")
		elif status is ProfileStatus.INCONSISTENT:
			if (
				self.successful_vector is not None
				or seen_vectors
				or self.joint_success_witness is not None
			):
				raise InvalidProfileInput(
					"an inconsistent profile cannot carry successful evidence"
				)
			if not self.vectors_complete:
				raise InvalidProfileInput(
					"an inconsistent profile has the complete empty vector set"
				)
			if self.claim_strength is not ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN:
				raise InvalidProfileInput("an inconsistent finite domain is decided exactly")
		elif status is ProfileStatus.UNKNOWN:
			if self.claim_strength is not None:
				raise InvalidProfileInput("an unknown profile makes no claim")
			if self.vectors_complete:
				raise InvalidProfileInput("an unknown profile does not claim a complete vector set")
			if self.successful_vector is not None and self.successful_vector not in seen_vectors:
				raise InvalidProfileInput("a known successful vector must be listed")


def _validated_budget(
	ledger: Optional[BudgetLedger],
	budget: Optional[ResourceBudget],
) -> BudgetLedger:
	if ledger is not None and budget is not None:
		raise InvalidProfileInput("pass a ledger or a budget, not both")
	if ledger is not None:
		if not isinstance(ledger, BudgetLedger):
			raise InvalidProfileInput("ledger must be a BudgetLedger or None")
		return ledger
	if budget is not None and not isinstance(budget, ResourceBudget):
		raise InvalidProfileInput("budget must be a ResourceBudget or None")
	return BudgetLedger(budget)


def _project_domain(common: DeclaredDomain, leaves: Tuple[str, ...]) -> DeclaredDomain:
	"""Project a common domain onto one component, reusing frozen values."""
	values = {leaf: common.values[leaf] for leaf in leaves}
	instance = object.__new__(DeclaredDomain)
	instance._finalize(
		values,
		strategy=common.strategy,
		note=f"projection of common profile domain: {common.note}",
		order_sensitive=frozenset(common.order_sensitive) & set(leaves),
	)
	return instance


def _project_constraint(common: Constraint, leaves: Tuple[str, ...]) -> Constraint:
	"""Project a common constraint onto one component, reusing frozen values."""
	allowed = {leaf: common.allowed[leaf] for leaf in leaves if leaf in common.allowed}
	return Constraint._from_frozen(allowed)


def _effective_allowed(
	domain: DeclaredDomain, constraint: Constraint
) -> Dict[str, Tuple[object, ...]]:
	return {leaf: constraint.allowed.get(leaf, domain.values[leaf]) for leaf in domain.leaves}


def _validate_common_records(
	domain: DeclaredDomain,
	constraint: Constraint,
	ledger: BudgetLedger,
) -> None:
	"""Structurally validate every common domain and constraint value.

	Per-component projection validation is deferred or skipped for unavailable
	components; this check ensures malformed common records cannot hide behind one.
	It checks canonical duplicate identity and constraint membership without
	applying a component-specific type validator.
	"""
	domain_keys: Dict[str, Set[object]] = {}
	for leaf in domain.leaves:
		seen: Dict[object, object] = {}
		keys: Set[object] = set()
		for value in domain.values[leaf]:
			try:
				key = _key_of_frozen(value, ledger=ledger)
			except UnsupportedValue as error:
				raise InvalidProfileInput(str(error)) from None
			if key in seen:
				raise InvalidProfileInput(f"{leaf}: duplicate domain value {seen[key]!r}")
			seen[key] = value
			keys.add(key)
		domain_keys[leaf] = keys
	for leaf in constraint.leaves:
		allowed = constraint.allowed[leaf]
		seen_allowed: Dict[object, object] = {}
		domain_leaf_keys = domain_keys.get(leaf)
		if domain_leaf_keys is None:
			domain_leaf_keys = set()
			for value in domain.values[leaf]:
				try:
					domain_leaf_keys.add(_key_of_frozen(value, ledger=ledger))
				except UnsupportedValue as error:
					raise InvalidProfileInput(str(error)) from None
		for value in allowed:
			try:
				key = _key_of_frozen(value, ledger=ledger)
			except UnsupportedValue as error:
				raise InvalidProfileInput(str(error)) from None
			if key in seen_allowed:
				raise InvalidProfileInput(f"{leaf}: duplicate allowed value {seen_allowed[key]!r}")
			seen_allowed[key] = value
			if key not in domain_leaf_keys:
				raise InvalidProfileInput(
					f"{leaf}: allowed value {value!r} is outside the common domain"
				)


def _charge_evaluation_pair(ledger: BudgetLedger) -> Optional[BudgetExhausted]:
	"""Charge both evaluation pools before one classifier call.

	The remaining counts are checked before either charge, so a call is either paid
	in both pools or not made. The helper returns the soft exhaustion it caused; a
	hard exhaustion or an already-terminated ledger propagates.
	"""
	for pool in (BudgetPool.EVALUATIONS, BudgetPool.PROFILE_EVALUATIONS):
		if ledger.remaining(pool) == 0:
			try:
				ledger.charge(pool)
			except BudgetExhausted as error:
				if error.hard or error.terminated:
					raise
				return error
	ledger.charge(BudgetPool.EVALUATIONS)
	ledger.charge(BudgetPool.PROFILE_EVALUATIONS)
	return None


def _profile_scan(
	classifier: Classifier,
	constraint: Constraint,
	domain: DeclaredDomain,
	ledger: BudgetLedger,
) -> Scan:
	"""Scan one projected component, charging evaluations and profile evaluations."""
	leaves = classifier.leaves
	per_leaf = [constraint.allowed.get(leaf, domain.values[leaf]) for leaf in leaves]
	total = _product_size(per_leaf, ledger)
	ledger.charge(BudgetPool.COMPLETIONS, total)
	witnessed: Set[str] = set()
	witnesses: Dict[str, Mapping[str, object]] = {}
	failures: Dict[str, int] = {}
	successful = 0
	evaluations = 0
	status = ScanStatus.EXHAUSTIVE
	exhausted_reason: Optional[str] = None
	for combo in itertools.product(*per_leaf):
		error = _charge_evaluation_pair(ledger)
		if error is not None:
			status = ScanStatus.EXHAUSTED
			exhausted_reason = error.pool.value
			break
		assignment = MappingProxyType(dict(zip(leaves, combo)))
		result = classifier.evaluate(assignment)
		evaluations += 1
		if result.ok:
			assert result.value is not None
			successful += 1
			witnessed.add(result.value)
			if result.value not in witnesses:
				witnesses[result.value] = assignment
		else:
			assert result.failure_kind is not None
			failures[result.failure_kind] = failures.get(result.failure_kind, 0) + 1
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
		failures=failures,
		witnessed=frozenset(witnessed),
		witnesses=witnesses,
		upper_bound=upper_bound,
		claim_strength=claim_strength,
		budget_usage=ledger.usage(),
		exhausted_reason=exhausted_reason,
	)


def _component_results(
	components: Sequence[ProfileComponent],
	scans: Mapping[str, Scan],
	projected: Mapping[str, Tuple[DeclaredDomain, Constraint]],
	unsupported: Mapping[str, str],
	inconsistent: Mapping[str, str],
) -> Tuple[ProfileComponentResult, ...]:
	results: List[ProfileComponentResult] = []
	for component in components:
		if component.engine_id in unsupported:
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=ProfileComponentStatus.UNSUPPORTED,
					leaves=component.leaves,
					reason=unsupported[component.engine_id],
				)
			)
			continue
		if component.engine_id in inconsistent:
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=ProfileComponentStatus.INCONSISTENT,
					leaves=component.leaves,
					reason=inconsistent[component.engine_id],
				)
			)
			continue
		projection = projected.get(component.engine_id)
		domain: Optional[DeclaredDomain] = None
		constraint: Optional[Constraint] = None
		if projection is not None:
			domain, constraint = projection
		scan = scans.get(component.engine_id)
		if scan is None:
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=ProfileComponentStatus.NOT_EXAMINED,
					leaves=component.leaves,
					projected_domain=domain,
					projected_constraint=constraint,
				)
			)
		else:
			status = (
				ProfileComponentStatus.SUPPORTED
				if scan.complete
				else ProfileComponentStatus.EXHAUSTED
			)
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=status,
					leaves=component.leaves,
					scan=scan,
					projected_domain=domain,
					projected_constraint=constraint,
				)
			)
	return tuple(results)


def _compose_witness(
	components: Sequence[ProfileComponent],
	items: Sequence[Tuple[str, Mapping[str, object]]],
	domain: DeclaredDomain,
	constraint: Constraint,
) -> Optional[Mapping[str, object]]:
	assignment: Dict[str, object] = {}
	for component, (verdict, witness) in zip(components, items):
		if not isinstance(verdict, str) or not verdict:
			raise InvalidProfileInput("a component witness must name a verdict")
		for leaf in component.leaves:
			if leaf not in witness:
				raise InvalidProfileInput(f"a component witness is missing leaf {leaf!r}")
			value = witness[leaf]
			if leaf in assignment:
				if value_key(assignment[leaf]) != value_key(value):
					return None
			else:
				assignment[leaf] = value
	for leaf in domain.leaves:
		if leaf not in assignment:
			allowed = constraint.allowed.get(leaf, domain.values[leaf])
			if not allowed:
				return None
			assignment[leaf] = allowed[0]
	if set(assignment) != set(domain.leaves):
		raise InvalidProfileInput("a composed witness does not cover the common leaves")
	effective = _effective_allowed(domain, constraint)
	for leaf, value in assignment.items():
		allowed = effective[leaf]
		if not any(value_key(value) == value_key(candidate) for candidate in allowed):
			raise InvalidProfileInput(
				f"a composed witness value for {leaf!r} is outside the domain"
			)
	return freeze_assignment({leaf: assignment[leaf] for leaf in domain.leaves})


def _seed_assignment(
	component: ProfileComponent,
	witness: Mapping[str, object],
	domain: DeclaredDomain,
	constraint: Constraint,
) -> Mapping[str, object]:
	"""Complete one component witness into a common assignment.

	Leaves outside the seed component use the first effective common value. The
	seed is evaluated against every component rather than assumed compatible, so
	an unfavourable default cannot manufacture a joint success.
	"""
	effective = _effective_allowed(domain, constraint)
	assignment: Dict[str, object] = {}
	for leaf in component.leaves:
		if leaf not in witness:
			raise InvalidProfileInput(f"{component.engine_id}: witness is missing {leaf!r}")
		assignment[leaf] = witness[leaf]
	for leaf in domain.leaves:
		if leaf not in assignment:
			allowed = effective[leaf]
			if not allowed:
				raise InvalidProfileInput(f"{leaf}: the effective common domain is empty")
			assignment[leaf] = allowed[0]
	return freeze_assignment({leaf: assignment[leaf] for leaf in domain.leaves})


def _seed_vectors(
	components: Sequence[ProfileComponent],
	scans: Mapping[str, Scan],
	domain: DeclaredDomain,
	constraint: Constraint,
	ledger: BudgetLedger,
	all_unique: bool,
) -> Tuple[
	Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]], bool, Optional[BudgetExhausted]
]:
	"""Evaluate one seeded common assignment per component verdict witness.

	This is bounded by the number of witnessed verdicts and the number of selected
	components, not by the union product. A seed is a real joint-success candidate:
	every component is evaluated on the completed common assignment, and a vector
	is recorded only when all of them return a verdict. Trying each component's
	witness as a seed costs one component scan's worth of evidence rather than a
	cartesian enumeration.
	"""
	seen_assignments: Set[Tuple[object, ...]] = set()
	vectors: Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]] = {}
	for seed_component in components:
		scan = scans[seed_component.engine_id]
		for _verdict, witness in scan.witnesses.items():
			try:
				ledger.charge(BudgetPool.CANDIDATES)
			except BudgetExhausted as charge_error:
				if charge_error.hard or charge_error.terminated:
					raise
				return vectors, True, charge_error
			assignment = _seed_assignment(seed_component, witness, domain, constraint)
			assignment_key = tuple(value_key(assignment[leaf]) for leaf in domain.leaves)
			if assignment_key in seen_assignments:
				continue
			seen_assignments.add(assignment_key)
			vector_entries: List[Tuple[str, str]] = []
			for component in components:
				error = _charge_evaluation_pair(ledger)
				if error is not None:
					return vectors, True, error
				if component.classifier is None:  # Defensive; supported plans only.
					raise InvalidProfileInput(
						f"{component.engine_id}: seed search received an unsupported component"
					)
				result = component.classifier.evaluate(assignment)
				if not result.ok:
					break
				assert result.value is not None
				vector_entries.append((component.engine_id, result.value))
			if len(vector_entries) != len(components):
				continue
			vector = tuple(vector_entries)
			if vector not in vectors:
				vectors[vector] = assignment
			if len(vectors) >= 2:
				return vectors, False, None
			if all_unique:
				return vectors, False, None
	return vectors, False, None


def _witness_vectors(
	components: Sequence[ProfileComponent],
	scans: Mapping[str, Scan],
	domain: DeclaredDomain,
	constraint: Constraint,
	ledger: BudgetLedger,
) -> Tuple[
	Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]], bool, Optional[BudgetExhausted]
]:
	"""Find verified joint vectors from component witness evidence.

	Two bounded constructions are tried before any common-domain enumeration. The
	seed search evaluates one complete common assignment for each component verdict
	witness; the witness-combination search composes one witness per component and
	rejects shared-leaf conflicts. Both are sound: a recorded vector comes from
	components that actually return those verdicts on a common assignment. Absence
	of a vector is not proof that no joint success exists; the caller uses the
	explicitly bounded fallback for that question.
	"""
	items: List[List[Tuple[str, Mapping[str, object]]]] = []
	for component in components:
		scan = scans[component.engine_id]
		items.append([(verdict, witness) for verdict, witness in scan.witnesses.items()])
	if any(not component_items for component_items in items):
		return {}, False, None
	all_unique = all(len(scan.witnessed) == 1 for scan in scans.values())
	vectors, exhausted, error = _seed_vectors(
		components,
		scans,
		domain,
		constraint,
		ledger,
		all_unique,
	)
	if exhausted or error is not None:
		return vectors, exhausted, error
	if len(vectors) >= 2 or (all_unique and vectors):
		return vectors, False, None
	for combination in itertools.product(*items):
		try:
			ledger.charge(BudgetPool.CANDIDATES)
		except BudgetExhausted as charge_error:
			if charge_error.hard or charge_error.terminated:
				raise
			return vectors, True, charge_error
		witness = _compose_witness(components, combination, domain, constraint)
		if witness is None:
			continue
		vector = tuple(
			(component.engine_id, item[0]) for component, item in zip(components, combination)
		)
		if vector not in vectors:
			vectors[vector] = witness
			if len(vectors) >= 2 or all_unique:
				return vectors, False, None
	return vectors, False, None


def _merge_vectors(
	*vector_maps: Mapping[Tuple[Tuple[str, str], ...], Mapping[str, object]],
) -> Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]]:
	"""Merge verified vector evidence without losing earlier witnesses."""
	merged: Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]] = {}
	for vector_map in vector_maps:
		for vector, witness in vector_map.items():
			if vector not in merged:
				merged[vector] = witness
	return merged


def _fallback_vectors(
	components: Sequence[ProfileComponent],
	domain: DeclaredDomain,
	constraint: Constraint,
	ledger: BudgetLedger,
) -> Tuple[
	Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]],
	FrozenSet[str],
	bool,
	bool,
	Optional[BudgetExhausted],
	bool,
]:
	"""Enumerate the common effective domain, bounded by the completions guard.

	Returns (vectors, failing components, saw failure, complete, exhaustion,
	skipped). A skipped enumeration was not affordable; no work was done.
	"""
	effective = _effective_allowed(domain, constraint)
	per_leaf = [effective[leaf] for leaf in domain.leaves]
	total = _product_size(per_leaf, ledger)
	remaining = ledger.remaining(BudgetPool.COMPLETIONS)
	if remaining is not None and total > remaining:
		return {}, frozenset(), False, False, None, True
	ledger.charge(BudgetPool.COMPLETIONS, total)
	vectors: Dict[Tuple[Tuple[str, str], ...], Mapping[str, object]] = {}
	failing: Set[str] = set()
	saw_failure = False
	complete = True
	exhaustion: Optional[BudgetExhausted] = None
	for combo in itertools.product(*per_leaf):
		vector_entries: List[Tuple[str, str]] = []
		common_assignment: Dict[str, object] = {}
		for leaf, value in zip(domain.leaves, combo):
			common_assignment[leaf] = value
		assignment = MappingProxyType(common_assignment)
		failed = False
		for component in components:
			error = _charge_evaluation_pair(ledger)
			if error is not None:
				exhaustion = error
				complete = False
				break
			if component.classifier is None:  # Defensive; supported plans only.
				raise InvalidProfileInput(
					f"{component.engine_id}: the fallback received an unsupported component"
				)
			result = component.classifier.evaluate(assignment)
			if not result.ok:
				failed = True
				saw_failure = True
				failing.add(component.engine_id)
				break
			assert result.value is not None
			vector_entries.append((component.engine_id, result.value))
		if exhaustion is not None:
			break
		if failed:
			continue
		vector = tuple(vector_entries)
		if vector not in vectors:
			vectors[vector] = freeze_assignment(assignment)
			if len(vectors) >= 2:
				# Two vectors are decisive; stop without claiming a full vector set.
				complete = False
				break
	return vectors, frozenset(failing), saw_failure, complete, exhaustion, False


def profile_determination(
	components: Sequence[ProfileComponent],
	common_domain: Optional[DeclaredDomain],
	common_constraint: Optional[Constraint],
	*,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
) -> ProfileReport:
	"""Determine the selected profile vector over a common admissible domain.

	A finite result is exact only for this declared common domain. The function is
	not a global profile explanation, not an all-reachable-vector enumeration, and
	not shared-premise acquisition. A compatible set of component witnesses is a
	joint-success witness; an incompatible set is not proof that no joint success
	exists. The bounded common-domain enumeration fallback runs only when the
	component evidence cannot settle the result and the completions budget allows
	it. Failure to find a joint success within budget is ``UNKNOWN``, never
	``NO_JOINT_SUCCESS``.
	"""
	operation_ledger = _validated_budget(ledger, budget)
	operation_ledger.ensure_active()
	if not isinstance(components, Sequence) or isinstance(components, (str, bytes)):
		raise InvalidProfileInput("components must be a sequence of ProfileComponent values")
	component_tuple = tuple(components)
	if not component_tuple:
		raise InvalidProfileInput("a profile needs at least one selected component")
	for component in component_tuple:
		if not isinstance(component, ProfileComponent):
			raise InvalidProfileInput("components must contain ProfileComponent values")
	component_ids = tuple(component.engine_id for component in component_tuple)
	if len(set(component_ids)) != len(component_ids):
		raise InvalidProfileInput("selected components must have unique engine IDs")
	classifier_ids = {
		id(component.classifier)
		for component in component_tuple
		if component.classifier is not None
	}
	if len(classifier_ids) != sum(
		1 for component in component_tuple if component.classifier is not None
	):
		raise InvalidProfileInput("selected components must not share classifier identities")
	for component in component_tuple:
		if component.classifier is not None:
			validate_classifier(component.classifier)
	union_order: List[str] = []
	for component in component_tuple:
		for leaf in component.leaves:
			if leaf not in union_order:
				union_order.append(leaf)
	union = tuple(union_order)
	unsupported = {
		component.engine_id: component.unavailable_reason or "unsupported component"
		for component in component_tuple
		if component.classifier is None
		and component.unavailable_status is ProfileComponentStatus.UNSUPPORTED
	}
	inconsistent = {
		component.engine_id: component.unavailable_reason or "inconsistent component"
		for component in component_tuple
		if component.classifier is None
		and component.unavailable_status is ProfileComponentStatus.INCONSISTENT
	}
	if common_domain is None:
		if common_constraint is not None:
			raise InvalidProfileInput("a common constraint needs a common domain")
		if not unsupported and not inconsistent:
			raise InvalidProfileInput(
				"a common domain is required when every selected component is supported"
			)
		results = tuple(
			ProfileComponentResult(
				engine_id=component.engine_id,
				status=(
					component.unavailable_status
					if component.unavailable_status is not None
					else ProfileComponentStatus.NOT_EXAMINED
				),
				leaves=component.leaves,
				reason=component.unavailable_reason,
			)
			for component in component_tuple
		)
		return ProfileReport(
			status=ProfileStatus.UNKNOWN,
			engines=component_ids,
			budget_usage=operation_ledger.usage(),
			note=(
				"No common finite domain is available, so no selected component was "
				"examined. This is not a determination. Basic selected-profile "
				"determination does not implement global explanations or shared "
				"acquisition."
			),
			component_results=results,
			unsupported_components=unsupported,
			inconsistent_components=inconsistent,
		)
	if not isinstance(common_domain, DeclaredDomain):
		raise InvalidProfileInput("common_domain must be a DeclaredDomain or None")
	if common_domain.leaves != union:
		raise InvalidProfileInput(
			"the common domain must cover exactly the selected leaves in first-occurrence order"
		)
	if not isinstance(common_constraint, Constraint):
		raise InvalidProfileInput("common_constraint must be a Constraint")
	if set(common_constraint.leaves) - set(common_domain.leaves):
		raise InvalidProfileInput("the common constraint names a leaf outside the common domain")
	try:
		_validate_common_records(common_domain, common_constraint, operation_ledger)
	except BudgetExhausted as error:
		if error.hard or error.terminated:
			raise
		results = _component_results(
			component_tuple,
			{},
			{},
			unsupported,
			inconsistent,
		)
		return ProfileReport(
			status=ProfileStatus.UNKNOWN,
			engines=component_ids,
			budget_usage=operation_ledger.usage(),
			note=(
				f"Common-record validation stopped at {error.pool.value}; no "
				"determination is claimed. Basic selected-profile determination does "
				"not implement global explanations or shared acquisition."
			),
			common_domain=common_domain,
			common_constraint=common_constraint,
			component_results=results,
			unsupported_components=unsupported,
			inconsistent_components=inconsistent,
			exhausted=True,
			exhausted_reason=error.pool.value,
		)
	if inconsistent:
		return _inconsistent_report(
			component_tuple,
			component_ids,
			common_domain,
			common_constraint,
			operation_ledger,
			unsupported,
			inconsistent,
			"a selected component analysis is inconsistent",
		)
	for leaf in common_domain.leaves:
		if not common_domain.values[leaf]:
			return _inconsistent_report(
				component_tuple,
				component_ids,
				common_domain,
				common_constraint,
				operation_ledger,
				unsupported,
				inconsistent,
				f"empty common domain value-set for {leaf!r}",
			)
		if leaf in common_constraint.allowed and not common_constraint.allowed[leaf]:
			return _inconsistent_report(
				component_tuple,
				component_ids,
				common_domain,
				common_constraint,
				operation_ledger,
				unsupported,
				inconsistent,
				f"empty common constraint value-set for {leaf!r}",
			)
	effective = _effective_allowed(common_domain, common_constraint)
	for leaf, allowed in effective.items():
		if not allowed:
			return _inconsistent_report(
				component_tuple,
				component_ids,
				common_domain,
				common_constraint,
				operation_ledger,
				unsupported,
				inconsistent,
				f"empty effective common domain for {leaf!r}",
			)
	projected: Dict[str, Tuple[DeclaredDomain, Constraint]] = {}
	scans: Dict[str, Scan] = {}
	try:
		for component in component_tuple:
			if component.classifier is None:
				continue
			projected_domain = _project_domain(common_domain, component.leaves)
			projected_constraint = _project_constraint(common_constraint, component.leaves)
			validate_classifier(component.classifier)
			validate_domain(
				projected_domain,
				component.classifier,
				component.validator,
				operation_ledger,
			)
			validate_constraint(
				projected_constraint,
				projected_domain,
				component.classifier,
				component.validator,
				operation_ledger,
			)
			projected[component.engine_id] = (projected_domain, projected_constraint)
	except BudgetExhausted as error:
		if error.hard or error.terminated:
			raise
		results = _component_results(
			component_tuple,
			scans,
			projected,
			unsupported,
			inconsistent,
		)
		return ProfileReport(
			status=ProfileStatus.UNKNOWN,
			engines=component_ids,
			budget_usage=operation_ledger.usage(),
			note=(
				f"Profile validation stopped at {error.pool.value}; no determination "
				"is claimed. Basic selected-profile determination does not implement "
				"global explanations or shared acquisition."
			),
			common_domain=common_domain,
			common_constraint=common_constraint,
			component_results=results,
			unsupported_components=unsupported,
			exhausted=True,
			exhausted_reason=error.pool.value,
		)
	except (InvalidDomain, InvalidConstraint, UnsupportedValue) as error:
		raise InvalidProfileInput(str(error)) from None

	# Scan supported components over their projections.
	for component in component_tuple:
		if component.classifier is None:
			continue
		if operation_ledger.terminated:
			continue
		projected_domain, projected_constraint = projected[component.engine_id]
		scan = _profile_scan(
			component.classifier,
			projected_constraint,
			projected_domain,
			operation_ledger,
		)
		scans[component.engine_id] = scan
		if not scan.complete:
			# The ledger is terminated; remaining components were not examined.
			continue
	results = _component_results(
		component_tuple,
		scans,
		projected,
		unsupported,
		inconsistent,
	)
	failure_components = tuple(
		component.engine_id
		for component in component_tuple
		if component.engine_id in scans and scans[component.engine_id].failures
	)
	zero_success = any(scan.complete and scan.successful == 0 for scan in scans.values())

	def build_report(
		status: ProfileStatus,
		*,
		successful_vector: Optional[Tuple[Tuple[str, str], ...]] = None,
		joint_success_witness: Optional[Mapping[str, object]] = None,
		vectors: Optional[Mapping[Tuple[Tuple[str, str], ...], Mapping[str, object]]] = None,
		vectors_complete: bool = False,
		claim_strength: Optional[ClaimStrength] = None,
		exhausted: bool = False,
		exhausted_reason: Optional[str] = None,
		note: str = "",
	) -> ProfileReport:
		vector_map = vectors or {}
		distinct = tuple(sorted(vector_map))
		return ProfileReport(
			status=status,
			engines=component_ids,
			budget_usage=operation_ledger.usage(),
			note=(
				"Basic selected-profile determination over one common finite domain; "
				"not a global explanation, all-reachable-vector enumeration, shared "
				"acquisition, consensus score, or aggregate moral verdict."
				+ (f" {note}" if note else "")
			),
			common_domain=common_domain,
			common_constraint=common_constraint,
			successful_vector=successful_vector,
			joint_success_witness=joint_success_witness,
			distinct_successful_vectors=distinct,
			vectors_complete=vectors_complete,
			component_results=results,
			failure_components=failure_components,
			unsupported_components=unsupported,
			inconsistent_components=inconsistent,
			exhausted=exhausted,
			exhausted_reason=exhausted_reason,
			claim_strength=claim_strength,
		)

	if zero_success:
		return build_report(
			ProfileStatus.NO_JOINT_SUCCESS,
			vectors_complete=True,
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			note="An exhaustively examined component has no successful outcome.",
		)
	if unsupported:
		termination = operation_ledger.termination
		return ProfileReport(
			status=ProfileStatus.UNKNOWN,
			engines=component_ids,
			budget_usage=operation_ledger.usage(),
			note=(
				"At least one selected component is unsupported; joint success is not "
				"established. Basic selected-profile determination does not implement "
				"global explanations or shared acquisition."
			),
			common_domain=common_domain,
			common_constraint=common_constraint,
			component_results=results,
			failure_components=failure_components,
			unsupported_components=unsupported,
			inconsistent_components=inconsistent,
			exhausted=termination is not None,
			exhausted_reason=None if termination is None else termination.pool.value,
		)
	all_examined = all(component.engine_id in scans for component in component_tuple)
	all_exhaustive = all_examined and all(scan.complete for scan in scans.values())
	if not all_exhaustive:
		exhausted = operation_ledger.terminated or not all_examined
		reason: Optional[str] = None
		if operation_ledger.termination is not None:
			reason = operation_ledger.termination.pool.value
		return build_report(
			ProfileStatus.UNKNOWN,
			exhausted=bool(exhausted),
			exhausted_reason=reason,
			note=(
				"A component examination is incomplete; observed component evidence is "
				"not an exhaustive profile result."
			),
		)
	all_unique = all(len(scan.witnessed) == 1 for scan in scans.values())
	no_failures = all(not scan.failures for scan in scans.values())
	if all_unique and no_failures:
		vector = tuple(
			(component.engine_id, next(iter(scans[component.engine_id].witnessed)))
			for component in component_tuple
		)
		# Every component succeeds with its sole verdict on every projected
		# completion. One common assignment therefore witnesses the joint vector.
		effective_common = _effective_allowed(common_domain, common_constraint)
		common_assignment = {leaf: effective_common[leaf][0] for leaf in common_domain.leaves}
		vector_map = {vector: freeze_assignment(common_assignment)}
		return build_report(
			ProfileStatus.DETERMINED,
			successful_vector=vector,
			vectors=vector_map,
			vectors_complete=True,
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			note="Every component is exhaustively determined with one successful verdict.",
		)
	vectors, witness_exhausted, witness_error = _witness_vectors(
		component_tuple,
		scans,
		common_domain,
		common_constraint,
		operation_ledger,
	)
	if len(vectors) >= 2:
		return build_report(
			ProfileStatus.NOT_DETERMINED,
			vectors=vectors,
			claim_strength=(
				ClaimStrength.CONSERVATIVE
				if witness_exhausted
				else ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
			),
			exhausted=witness_exhausted,
			exhausted_reason=witness_error.pool.value
			if witness_exhausted and witness_error
			else None,
			note="Two verified jointly successful assignments give distinct vectors.",
		)
	if witness_exhausted:
		return build_report(
			ProfileStatus.UNKNOWN,
			vectors=vectors,
			joint_success_witness=(next(iter(vectors.values())) if len(vectors) == 1 else None),
			exhausted=True,
			exhausted_reason=witness_error.pool.value if witness_error else "candidates",
			note="The joint-witness combination search stopped before a conclusion.",
		)
	if len(vectors) == 1 and all_unique:
		vector, witness = next(iter(vectors.items()))
		return build_report(
			ProfileStatus.DETERMINED_CONDITIONAL,
			successful_vector=vector,
			joint_success_witness=witness,
			vectors=vectors,
			vectors_complete=True,
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			note="A verified joint-success witness fixes the only possible component verdicts.",
		)
	# Component composition is inconclusive; the bounded common-domain fallback is explicit.
	fallback, _fallback_failing, saw_failure, fallback_complete, fallback_error, skipped = (
		_fallback_vectors(
			component_tuple,
			common_domain,
			common_constraint,
			operation_ledger,
		)
	)
	combined = _merge_vectors(vectors, fallback)
	single_witness = next(iter(combined.values())) if len(combined) == 1 else None
	if skipped:
		if len(combined) >= 2:
			return build_report(
				ProfileStatus.NOT_DETERMINED,
				vectors=combined,
				claim_strength=ClaimStrength.CONSERVATIVE,
				note=(
					"Two verified joint assignments give distinct vectors; the "
					"unaffordable fallback left the vector set incomplete."
				),
			)
		if len(combined) == 1 and all_unique:
			vector, witness = next(iter(combined.items()))
			return build_report(
				ProfileStatus.DETERMINED_CONDITIONAL,
				successful_vector=vector,
				joint_success_witness=witness,
				vectors=combined,
				vectors_complete=True,
				claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
				note="A verified joint-success witness fixes the unique component verdicts.",
			)
		return build_report(
			ProfileStatus.UNKNOWN,
			vectors=combined,
			joint_success_witness=single_witness,
			note=(
				"The optional common-domain fallback was not affordable under the "
				"remaining completions budget; no exhaustive negative claim is made."
			),
		)
	if fallback_error is not None:
		if len(combined) >= 2:
			return build_report(
				ProfileStatus.NOT_DETERMINED,
				vectors=combined,
				claim_strength=ClaimStrength.CONSERVATIVE,
				exhausted=True,
				exhausted_reason=fallback_error.pool.value,
				note=(
					"Two verified joint assignments give distinct vectors before the "
					"fallback stopped."
				),
			)
		if len(combined) == 1 and all_unique:
			vector, witness = next(iter(combined.items()))
			return build_report(
				ProfileStatus.DETERMINED_CONDITIONAL,
				successful_vector=vector,
				joint_success_witness=witness,
				vectors=combined,
				vectors_complete=True,
				claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
				note="A verified joint-success witness fixes the unique component verdicts.",
			)
		return build_report(
			ProfileStatus.UNKNOWN,
			vectors=combined,
			joint_success_witness=single_witness,
			exhausted=True,
			exhausted_reason=fallback_error.pool.value,
			note="The common-domain fallback stopped before a conclusion.",
		)
	if len(combined) >= 2:
		return build_report(
			ProfileStatus.NOT_DETERMINED,
			vectors=combined,
			vectors_complete=fallback_complete,
			claim_strength=(
				ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
				if fallback_complete
				else ClaimStrength.CONSERVATIVE
			),
			note=(
				"Two jointly successful common assignments give distinct vectors; "
				"the fallback stopped once non-determination was established."
			),
		)
	if fallback_complete:
		if not combined:
			return build_report(
				ProfileStatus.NO_JOINT_SUCCESS,
				vectors_complete=True,
				claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
				note="The completed common-domain enumeration found no joint success.",
			)
		if len(combined) == 1:
			vector, witness = next(iter(combined.items()))
			if saw_failure or failure_components:
				return build_report(
					ProfileStatus.DETERMINED_CONDITIONAL,
					successful_vector=vector,
					joint_success_witness=witness,
					vectors=combined,
					vectors_complete=True,
					claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
					note=(
						"Every jointly successful completion has the same vector; "
						"some completions fail."
					),
				)
			return build_report(
				ProfileStatus.DETERMINED,
				successful_vector=vector,
				vectors=combined,
				vectors_complete=True,
				claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
				note="Every common completion succeeds with the same vector.",
			)
		# A complete fallback that found multiple vectors would normally have
		# stopped after the second; retain the defensive complete-status branch.
		return build_report(
			ProfileStatus.NOT_DETERMINED,
			vectors=combined,
			vectors_complete=True,
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			note="The completed common-domain enumeration found distinct joint vectors.",
		)
	return build_report(
		ProfileStatus.UNKNOWN,
		vectors=combined,
		joint_success_witness=single_witness,
		note=(
			"The optional common-domain fallback stopped without a conclusion; a "
			"bounded search is not an exhaustive negative result."
		),
		exhausted=operation_ledger.terminated,
		exhausted_reason=(
			operation_ledger.termination.pool.value
			if operation_ledger.termination is not None
			else None
		),
	)


def _inconsistent_report(
	components: Sequence[ProfileComponent],
	engines: Tuple[str, ...],
	domain: DeclaredDomain,
	constraint: Constraint,
	ledger: BudgetLedger,
	unsupported: Mapping[str, str],
	inconsistent: Mapping[str, str],
	note: str,
) -> ProfileReport:
	results: List[ProfileComponentResult] = []
	for component in components:
		if component.engine_id in unsupported:
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=ProfileComponentStatus.UNSUPPORTED,
					leaves=component.leaves,
					reason=unsupported[component.engine_id],
				)
			)
		elif component.engine_id in inconsistent:
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=ProfileComponentStatus.INCONSISTENT,
					leaves=component.leaves,
					reason=inconsistent[component.engine_id],
				)
			)
		else:
			results.append(
				ProfileComponentResult(
					engine_id=component.engine_id,
					status=ProfileComponentStatus.NOT_EXAMINED,
					leaves=component.leaves,
				)
			)
	return ProfileReport(
		status=ProfileStatus.INCONSISTENT,
		engines=engines,
		budget_usage=ledger.usage(),
		note=(
			f"The profile is inconsistent: {note}. Basic selected-profile "
			"determination does not implement global explanations or shared acquisition."
		),
		common_domain=domain,
		common_constraint=constraint,
		vectors_complete=True,
		component_results=tuple(results),
		unsupported_components=unsupported,
		inconsistent_components=inconsistent,
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
	)


__all__ = [
	"InvalidProfileInput",
	"ProfileComponent",
	"ProfileComponentResult",
	"ProfileComponentStatus",
	"ProfileReport",
	"ProfileStatus",
	"profile_determination",
]
