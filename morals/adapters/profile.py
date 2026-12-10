#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The adapter bridge for basic selected-profile determination.

This module resolves the finite analysis of every selected engine, checks that a
shared premise means the same fact in every selected contract, intersects the
per-engine finite domains and constraining assessments into one common admissible
domain, and delegates determination to
:func:`morals.computation.profile.profile_determination`. It contains no
philosophical rule.

**Supported boundary.** M7 profiles are determined over an explicit common finite
domain. A selected engine whose analysis needs an infinite leaf and has no finite
declaration is reported as unsupported; the adapter never substitutes a bounded
integer sample for the symbolic scope. A compatible M6 symbolic proof is a
separate sufficient-reason path, not a finite joint-domain witness. General mixed
symbolic/finite joint solving is deliberately not implemented. The computation
module records that an exact result is exact only for this declared common domain.

The result is not a global profile explanation, not all-reachable-vector
enumeration, not optimal shared-premise acquisition, not a consensus score, and
not an aggregate moral verdict. No profile-result document or engine-selection
behavior is changed here.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Dict, FrozenSet, List, Optional, Tuple

from ..computation import (
	BudgetLedger,
	BudgetUsage,
	Constraint,
	DeclaredDomain,
	DomainStrategy,
	ProfileComponent,
	ProfileComponentStatus,
	ProfileReport,
	ResourceBudget,
	profile_determination,
)
from ..computation.values import _key_of_frozen
from ..philosophy.assessment import AssessedCase
from ..philosophy.contracts import PremiseContractConflict, PremiseDefinition
from ..philosophy.registry import EngineRegistration, default_engine_registrations
from .declared_domains import FiniteDomainSource
from .engine_adapter import EngineAnalysis, EngineAnalysisStatus, build_engine_analysis


class InvalidProfileAnalysis(ValueError):
	"""A selected set of engine analyses cannot form one common profile domain."""


class ProfileAnalysisStatus(str, Enum):
	"""Whether the selected analyses have one common finite domain."""

	SUPPORTED = "supported"
	UNSUPPORTED = "unsupported"
	INCONSISTENT = "inconsistent"


@dataclass(frozen=True)
class ProfileLeafSource:
	"""One selected engine's contribution to one common leaf."""

	engine_id: str
	status: EngineAnalysisStatus
	strategy: Optional[DomainStrategy]
	constrained: bool
	note: str

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise TypeError("engine_id must be a non-empty string")
		if not isinstance(self.status, EngineAnalysisStatus):
			raise TypeError("status must be an EngineAnalysisStatus")
		if self.strategy is not None and not isinstance(self.strategy, DomainStrategy):
			raise TypeError("strategy must be a DomainStrategy or None")
		if not isinstance(self.constrained, bool):
			raise TypeError("constrained must be a boolean")
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")


@dataclass(frozen=True)
class ProfileLeafProvenance:
	"""Why one leaf has the common domain and constraint values it has."""

	leaf: str
	sources: Tuple[ProfileLeafSource, ...]
	note: str

	def __post_init__(self) -> None:
		if not isinstance(self.leaf, str) or not self.leaf:
			raise ValueError("leaf must be a non-empty string")
		if not isinstance(self.sources, tuple) or not self.sources:
			raise ValueError("a leaf provenance needs at least one source")
		seen: set[str] = set()
		for source in self.sources:
			if not isinstance(source, ProfileLeafSource):
				raise TypeError("sources must contain ProfileLeafSource values")
			if source.engine_id in seen:
				raise ValueError(f"duplicate provenance source for {source.engine_id!r}")
			seen.add(source.engine_id)
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")


@dataclass(frozen=True, eq=False)
class ProfileAnalysis:
	"""The resolved common finite analysis for a selected profile.

	``SUPPORTED`` has a common domain and constraint and a classifier-backed
	component for every selected engine. ``INCONSISTENT`` records an empty
	effective common domain, including an engine analysis that found no admissible
	completion. ``UNSUPPORTED`` records at least one selected analysis that has no
	finite domain; no common domain is invented for it. The retained ledger makes
	``run()`` cumulative by default, matching the engine analysis.
	"""

	status: ProfileAnalysisStatus
	engine_ids: Tuple[str, ...]
	action: str
	analyses: Tuple[EngineAnalysis, ...]
	components: Tuple[ProfileComponent, ...]
	budget_usage: BudgetUsage
	_ledger: BudgetLedger = field(repr=False, compare=False)
	common_domain: Optional[DeclaredDomain] = None
	common_constraint: Optional[Constraint] = None
	leaf_provenance: Tuple[ProfileLeafProvenance, ...] = ()
	reason: Optional[str] = None
	leaf: Optional[str] = None
	remedy: Optional[str] = None
	note: str = ""

	def __post_init__(self) -> None:
		if not isinstance(self.status, ProfileAnalysisStatus):
			raise TypeError("status must be a ProfileAnalysisStatus")
		if not isinstance(self.engine_ids, tuple) or not self.engine_ids:
			raise ValueError("engine_ids must be a non-empty tuple")
		seen_engines: set[str] = set()
		for engine_id in self.engine_ids:
			if not isinstance(engine_id, str) or not engine_id:
				raise TypeError("engine_ids must contain non-empty strings")
			if engine_id in seen_engines:
				raise ValueError(f"duplicate selected engine {engine_id!r}")
			seen_engines.add(engine_id)
		if not isinstance(self.action, str):
			raise TypeError("action must be a string")
		if not isinstance(self.analyses, tuple) or len(self.analyses) != len(self.engine_ids):
			raise ValueError("analyses must contain one EngineAnalysis per selected engine")
		for analysis, engine_id in zip(self.analyses, self.engine_ids):
			if not isinstance(analysis, EngineAnalysis):
				raise TypeError("analyses must contain EngineAnalysis values")
			if analysis.engine_id != engine_id:
				raise ValueError("analyses must follow the selected engine order")
		if not isinstance(self.components, tuple) or len(self.components) != len(self.engine_ids):
			raise ValueError("components must contain one component per selected engine")
		for component, engine_id in zip(self.components, self.engine_ids):
			if not isinstance(component, ProfileComponent):
				raise TypeError("components must contain ProfileComponent values")
			if component.engine_id != engine_id:
				raise ValueError("components must follow the selected engine order")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if not isinstance(self._ledger, BudgetLedger):
			raise TypeError("the profile analysis must retain its BudgetLedger")
		if self.common_domain is not None and not isinstance(self.common_domain, DeclaredDomain):
			raise TypeError("common_domain must be a DeclaredDomain or None")
		if self.common_constraint is not None and not isinstance(
			self.common_constraint, Constraint
		):
			raise TypeError("common_constraint must be a Constraint or None")
		if self.common_domain is None and self.common_constraint is not None:
			raise ValueError("a common constraint needs a common domain")
		if not isinstance(self.leaf_provenance, tuple):
			raise TypeError("leaf_provenance must be a tuple")
		for item in self.leaf_provenance:
			if not isinstance(item, ProfileLeafProvenance):
				raise TypeError("leaf_provenance must contain ProfileLeafProvenance values")
		provenance_leaves = tuple(item.leaf for item in self.leaf_provenance)
		if len(set(provenance_leaves)) != len(provenance_leaves):
			raise ValueError("leaf_provenance contains a duplicate leaf")
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")
		union: list[str] = []
		for component in self.components:
			for leaf in component.leaves:
				if leaf not in union:
					union.append(leaf)
		if self.status is ProfileAnalysisStatus.SUPPORTED:
			if not isinstance(self.common_domain, DeclaredDomain):
				raise TypeError("a supported profile needs a common domain")
			if not isinstance(self.common_constraint, Constraint):
				raise TypeError("a supported profile needs a common constraint")
			if self.common_domain.leaves != tuple(union):
				raise ValueError("the common domain must cover the selected leaves in order")
			if self.common_constraint.leaves and set(self.common_constraint.leaves) - set(
				self.common_domain.leaves
			):
				raise ValueError("the common constraint names a leaf outside the common domain")
			if any(
				analysis.status is not EngineAnalysisStatus.SUPPORTED for analysis in self.analyses
			):
				raise ValueError("a supported profile needs supported engine analyses")
			if any(component.classifier is None for component in self.components):
				raise ValueError("a supported profile needs every component classifier")
			if self.reason is not None or self.leaf is not None or self.remedy is not None:
				raise ValueError("a supported profile cannot carry an unavailable reason")
			if set(provenance_leaves) != set(self.common_domain.leaves):
				raise ValueError("leaf provenance must cover exactly the common leaves")
		elif self.status is ProfileAnalysisStatus.INCONSISTENT:
			if not isinstance(self.common_domain, DeclaredDomain):
				raise TypeError("an inconsistent profile records its empty common domain")
			if not isinstance(self.common_constraint, Constraint):
				raise TypeError("an inconsistent profile records its common constraint")
			if self.common_domain.leaves != tuple(union):
				raise ValueError("the common domain must cover the selected leaves in order")
			if self.common_constraint.leaves and set(self.common_constraint.leaves) - set(
				self.common_domain.leaves
			):
				raise ValueError("the common constraint names a leaf outside the common domain")
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("an inconsistent profile needs a reason")
			if set(provenance_leaves) != set(self.common_domain.leaves):
				raise ValueError("leaf provenance must cover exactly the common leaves")
		else:
			if self.common_domain is not None or self.common_constraint is not None:
				raise ValueError("an unsupported profile has no common domain")
			if self.leaf_provenance:
				raise ValueError("an unsupported profile has no common leaf provenance")
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("an unsupported profile needs a reason")
			if not isinstance(self.leaf, str) or not self.leaf:
				raise ValueError("an unsupported profile names its unsupported leaf")
			if not isinstance(self.remedy, str) or not self.remedy:
				raise ValueError("an unsupported profile needs a remedy")
			if not any(
				analysis.status is EngineAnalysisStatus.UNSUPPORTED for analysis in self.analyses
			):
				raise ValueError("an unsupported profile needs an unsupported engine analysis")
			if not any(component.classifier is None for component in self.components):
				raise ValueError("an unsupported profile needs an unsupported component")

	@property
	def operation_ledger(self) -> BudgetLedger:
		"""Return the cumulative ledger retained by this analysis."""
		return self._ledger

	@property
	def current_budget_usage(self) -> BudgetUsage:
		"""Return the retained ledger's current usage."""
		return self._ledger.usage()

	def run(
		self,
		*,
		ledger: Optional[BudgetLedger] = None,
		budget: Optional[ResourceBudget] = None,
	) -> ProfileReport:
		"""Determine the selected profile on the retained or supplied ledger.

		With neither argument the operation continues on the construction ledger,
		so construction, validation, component scans, witness search, and any
		fallback are cumulative. Passing a new ledger or budget is an explicit
		separate operation.
		"""
		if ledger is not None and budget is not None:
			raise ValueError("pass a ledger or a budget, not both")
		selected_ledger = ledger
		if ledger is None and budget is None:
			selected_ledger = self._ledger
		if selected_ledger is not None:
			selected_ledger.ensure_active()
		report = profile_determination(
			self.components,
			self.common_domain,
			self.common_constraint,
			ledger=selected_ledger,
			budget=budget,
		)
		if self.status is not ProfileAnalysisStatus.SUPPORTED and self.reason:
			return replace(
				report,
				note=(
					f"{report.note} Selected analysis status: {self.status.value}; {self.reason}"
				),
			)
		return report


def _contract_leaves(registration: EngineRegistration) -> Tuple[str, ...]:
	return tuple(binding.definition.key for binding in registration.contract.bindings)


def _validate_shared_definitions(registrations: Sequence[EngineRegistration]) -> None:
	seen: Dict[str, Tuple[str, PremiseDefinition]] = {}
	for registration in registrations:
		engine_id = registration.contract.engine_id
		for binding in registration.contract.bindings:
			definition = binding.definition
			previous = seen.get(definition.key)
			if previous is None:
				seen[definition.key] = (engine_id, definition)
				continue
			previous_engine, previous_definition = previous
			if not previous_definition.is_compatible_with(definition):
				fields = previous_definition.compatibility_differences(definition)
				raise PremiseContractConflict(
					definition.key,
					(previous_engine, engine_id),
					fields,
				)


def _intersect_domain_values(
	leaf: str,
	analyses: Sequence[EngineAnalysis],
	ledger: BudgetLedger,
) -> Tuple[object, ...]:
	"""Intersect finite domain values, preserving the first analysis's order."""
	first = analyses[0].domain
	if first is None:  # Defensive; callers pass supported analyses.
		raise InvalidProfileAnalysis(f"{leaf}: a supported analysis has no domain")
	selected: List[object] = []
	for value in first.values[leaf]:
		_key_of_frozen(value, ledger=ledger)
		selected.append(value)
	for analysis in analyses[1:]:
		domain = analysis.domain
		if domain is None:  # Defensive.
			raise InvalidProfileAnalysis(f"{leaf}: a supported analysis has no domain")
		keys: set[object] = set()
		for value in domain.values[leaf]:
			keys.add(_key_of_frozen(value, ledger=ledger))
		intersected: List[object] = []
		for value in selected:
			if _key_of_frozen(value, ledger=ledger) in keys:
				intersected.append(value)
		selected = intersected
	return tuple(selected)


def _effective_values(analysis: EngineAnalysis, leaf: str) -> Tuple[object, ...]:
	domain = analysis.domain
	constraint = analysis.constraint
	if domain is None or constraint is None:  # Defensive.
		raise InvalidProfileAnalysis(f"{leaf}: a supported analysis has no domain/constraint")
	return constraint.allowed.get(leaf, domain.values[leaf])


def _intersect_effective_values(
	leaf: str,
	analyses: Sequence[EngineAnalysis],
	common_values: Tuple[object, ...],
	ledger: BudgetLedger,
) -> Optional[Tuple[object, ...]]:
	"""Return the common restriction for a leaf, or None when unrestricted.

	The result is a subset of the common domain, ordered by the first analysis's
	domain. An empty tuple is a real empty effective domain, not a malformed
	constraint; the computation layer reports it as ``INCONSISTENT``.
	"""
	any_constraint = any(
		analysis.constraint is not None and leaf in analysis.constraint.allowed
		for analysis in analyses
	)
	if not any_constraint:
		return None
	effective: Optional[Tuple[object, ...]] = None
	for analysis in analyses:
		values = _effective_values(analysis, leaf)
		keys: set[object] = set()
		for value in values:
			keys.add(_key_of_frozen(value, ledger=ledger))
		if effective is None:
			effective_keys = keys
		else:
			effective_keys = {_key_of_frozen(value, ledger=ledger) for value in effective} & keys
		effective = tuple(
			value for value in values if _key_of_frozen(value, ledger=ledger) in effective_keys
		)
	if effective is None:
		return None
	effective_value_keys = {_key_of_frozen(candidate, ledger=ledger) for candidate in effective}
	allowed: List[object] = []
	for value in common_values:
		if _key_of_frozen(value, ledger=ledger) in effective_value_keys:
			allowed.append(value)
	if len(allowed) == len(common_values):
		return None
	return tuple(allowed)


def _common_strategy(analyses: Sequence[EngineAnalysis]) -> DomainStrategy:
	strategies = {analysis.domain.strategy for analysis in analyses if analysis.domain is not None}
	if DomainStrategy.EXPERIMENTAL_PRESET in strategies:
		return DomainStrategy.EXPERIMENTAL_PRESET
	if DomainStrategy.EXPLICIT_FINITE in strategies:
		return DomainStrategy.EXPLICIT_FINITE
	return DomainStrategy.CONTRACT_DOMAIN


def _common_order_sensitive(
	analyses_by_leaf: Mapping[str, Sequence[EngineAnalysis]],
) -> FrozenSet[str]:
	sensitive: set[str] = set()
	for leaf, analyses in analyses_by_leaf.items():
		for analysis in analyses:
			if analysis.domain is not None and leaf in analysis.domain.order_sensitive:
				sensitive.add(leaf)
	return frozenset(sensitive)


def _build_common_domain(
	values: Mapping[str, Tuple[object, ...]],
	analyses: Sequence[EngineAnalysis],
	analyses_by_leaf: Mapping[str, Sequence[EngineAnalysis]],
) -> DeclaredDomain:
	"""Build a common domain from already-frozen, already-validated values."""
	instance = object.__new__(DeclaredDomain)
	instance._finalize(
		values,
		strategy=_common_strategy(analyses),
		note=(
			"Common profile domain over the union of selected-engine leaves. A leaf "
			"read by several engines keeps the intersection of their finite domains; "
			"a leaf read by one engine keeps that engine's domain. Canonical engines "
			"share few or no leaf keys, so the profile is usually a union, not an "
			"intersection of engine domains."
		),
		order_sensitive=_common_order_sensitive(analyses_by_leaf),
	)
	return instance


def _build_common_constraint(allowed: Mapping[str, Tuple[object, ...]]) -> Constraint:
	"""Build a derived constraint, including a real empty allowed value-set."""
	instance = object.__new__(Constraint)
	instance._finalize(allowed)
	return instance


def _leaf_provenance(
	leaf: str,
	analyses: Sequence[EngineAnalysis],
) -> ProfileLeafProvenance:
	sources: List[ProfileLeafSource] = []
	for analysis in analyses:
		domain = analysis.domain
		constraint = analysis.constraint
		sources.append(
			ProfileLeafSource(
				engine_id=analysis.engine_id,
				status=analysis.status,
				strategy=None if domain is None else domain.strategy,
				constrained=(constraint is not None and leaf in constraint.allowed),
				note="" if domain is None else domain.note,
			)
		)
	return ProfileLeafProvenance(
		leaf=leaf,
		sources=tuple(sources),
		note=(
			"Each shared leaf's values come from the intersection of the domains of the "
			"selected engines that read it, plus any effective assessment constraint. "
			"A leaf read by one engine keeps that engine's domain."
		),
	)


def _components_for_analyses(
	registrations: Sequence[EngineRegistration],
	analyses: Sequence[EngineAnalysis],
) -> Tuple[ProfileComponent, ...]:
	components: List[ProfileComponent] = []
	for registration, analysis in zip(registrations, analyses):
		leaves = _contract_leaves(registration)
		if analysis.status is EngineAnalysisStatus.SUPPORTED:
			validator = analysis.validator
			if validator is None:  # Defensive; EngineAnalysis validated this.
				raise InvalidProfileAnalysis(
					f"{analysis.engine_id}: a supported analysis has no validator"
				)
			components.append(
				ProfileComponent(
					engine_id=analysis.engine_id,
					leaves=leaves,
					classifier=analysis.classifier,
					validator=validator,
				)
			)
		else:
			unavailable_status = (
				ProfileComponentStatus.INCONSISTENT
				if analysis.status is EngineAnalysisStatus.INCONSISTENT
				else ProfileComponentStatus.UNSUPPORTED
			)
			components.append(
				ProfileComponent(
					engine_id=analysis.engine_id,
					leaves=leaves,
					classifier=None,
					unavailable_status=unavailable_status,
					unavailable_reason=f"{analysis.reason} (leaf {analysis.leaf!r})",
				)
			)
	return tuple(components)


def _analyses_by_leaf(
	registrations: Sequence[EngineRegistration],
	analyses: Sequence[EngineAnalysis],
) -> Dict[str, Tuple[EngineAnalysis, ...]]:
	by_leaf: Dict[str, List[EngineAnalysis]] = {}
	for registration, analysis in zip(registrations, analyses):
		for leaf in _contract_leaves(registration):
			by_leaf.setdefault(leaf, []).append(analysis)
	return {leaf: tuple(items) for leaf, items in by_leaf.items()}


def _unavailable_profile(
	status: ProfileAnalysisStatus,
	engine_ids: Tuple[str, ...],
	action: str,
	analyses: Tuple[EngineAnalysis, ...],
	components: Tuple[ProfileComponent, ...],
	ledger: BudgetLedger,
	*,
	reason: str,
	leaf: str,
	remedy: Optional[str],
	common_domain: Optional[DeclaredDomain] = None,
	common_constraint: Optional[Constraint] = None,
	provenance: Tuple[ProfileLeafProvenance, ...] = (),
) -> ProfileAnalysis:
	return ProfileAnalysis(
		status=status,
		engine_ids=engine_ids,
		action=action,
		analyses=analyses,
		components=components,
		budget_usage=ledger.usage(),
		_ledger=ledger,
		common_domain=common_domain,
		common_constraint=common_constraint,
		leaf_provenance=provenance,
		reason=reason,
		leaf=leaf,
		remedy=remedy,
		note=(
			"Basic selected-profile determination over a common finite domain; "
			"not a global explanation, all-reachable-vector enumeration, shared "
			"acquisition, consensus score, or aggregate moral verdict."
		),
	)


def build_profile_analysis(
	registrations: Sequence[EngineRegistration],
	action: str,
	case: AssessedCase,
	*,
	declarations: Optional[Mapping[str, FiniteDomainSource]] = None,
	ledger: Optional[BudgetLedger] = None,
	bind_explanations: bool = False,
) -> ProfileAnalysis:
	"""Resolve one common finite analysis for a selected profile.

	Every selected engine is analyzed with its declaration (when supplied) on one
	shared ledger. Shared premise keys must be compatible definitions; the common
	domain and constraint are the intersections of the per-engine finite domains and
	effective assessment constraints. A missing finite domain is reported as
	``UNSUPPORTED``; an empty effective intersection is ``INCONSISTENT``. No
	implicit finite bound is supplied for an infinite leaf.

	``bind_explanations=True`` forwards the explanation input binding to every
	component analysis. A caller that may compute reasons or foil evidence from the
	profile's component analyses should set it; ordinary determination callers
	should leave it false so construction does not pay for unused fingerprints.
	"""
	if not isinstance(registrations, Sequence) or isinstance(registrations, (str, bytes)):
		raise TypeError("registrations must be a sequence of EngineRegistration values")
	registration_tuple = tuple(registrations)
	if not registration_tuple:
		raise ValueError("a profile needs at least one selected engine")
	if not isinstance(action, str):
		raise TypeError("action must be a string")
	if not isinstance(case, AssessedCase):
		raise TypeError("case must be an AssessedCase")
	if declarations is not None and not isinstance(declarations, Mapping):
		raise TypeError("declarations must be a mapping from engine ID to finite source or None")
	actual_ledger = ledger if ledger is not None else BudgetLedger()
	if not isinstance(actual_ledger, BudgetLedger):
		raise TypeError("ledger must be a BudgetLedger or None")
	if not isinstance(bind_explanations, bool):
		raise TypeError("bind_explanations must be a boolean")
	actual_ledger.ensure_active()
	for registration in registration_tuple:
		if not isinstance(registration, EngineRegistration):
			raise TypeError("registrations must contain EngineRegistration values")
	engine_ids = tuple(registration.contract.engine_id for registration in registration_tuple)
	if len(set(engine_ids)) != len(engine_ids):
		raise InvalidProfileAnalysis("selected engines must have unique IDs")
	declaration_map: Dict[str, FiniteDomainSource] = {}
	if declarations is not None:
		for engine_id, declaration in declarations.items():
			if engine_id not in engine_ids:
				raise InvalidProfileAnalysis(f"declaration names unselected engine {engine_id!r}")
			if not isinstance(declaration, FiniteDomainSource):
				raise TypeError(f"{engine_id}: declaration must implement FiniteDomainSource")
			pinned = declaration.engine_id
			if pinned is not None and pinned != engine_id:
				raise InvalidProfileAnalysis(f"{engine_id}: declaration is pinned to {pinned!r}")
			declaration_map[engine_id] = declaration
	_validate_shared_definitions(registration_tuple)
	analyses: List[EngineAnalysis] = []
	for registration in registration_tuple:
		engine_id = registration.contract.engine_id
		analysis = build_engine_analysis(
			registration,
			action,
			case,
			declaration=declaration_map.get(engine_id),
			ledger=actual_ledger,
			bind_explanations=bind_explanations,
			# The profile examines the intersection, not each preliminary domain.
			# Resolution still charges validations and retains its full accounting.
			require_affordable_completions=False,
		)
		analyses.append(analysis)
	analysis_tuple = tuple(analyses)
	component_tuple = _components_for_analyses(registration_tuple, analysis_tuple)
	by_leaf = _analyses_by_leaf(registration_tuple, analysis_tuple)
	union = tuple(by_leaf)
	provenance = tuple(_leaf_provenance(leaf, by_leaf[leaf]) for leaf in union)
	first_inconsistent = next(
		(
			analysis
			for analysis in analysis_tuple
			if analysis.status is EngineAnalysisStatus.INCONSISTENT
		),
		None,
	)
	first_unsupported = next(
		(
			analysis
			for analysis in analysis_tuple
			if analysis.status is EngineAnalysisStatus.UNSUPPORTED
		),
		None,
	)
	if first_inconsistent is not None:
		# At least one selected engine has no admissible completion. The common
		# domain is empty; represent that directly rather than inventing values.
		common_values: Dict[str, Tuple[object, ...]] = {}
		for leaf, leaf_analyses in by_leaf.items():
			supported = [
				analysis
				for analysis in leaf_analyses
				if analysis.status is EngineAnalysisStatus.SUPPORTED
			]
			if any(
				analysis.status is EngineAnalysisStatus.INCONSISTENT for analysis in leaf_analyses
			):
				common_values[leaf] = ()
			elif supported:
				common_values[leaf] = _intersect_domain_values(leaf, supported, actual_ledger)
			else:
				common_values[leaf] = ()
		common_domain = _build_common_domain(common_values, analysis_tuple, by_leaf)
		common_constraint = _build_common_constraint({})
		return _unavailable_profile(
			ProfileAnalysisStatus.INCONSISTENT,
			engine_ids,
			action,
			analysis_tuple,
			component_tuple,
			actual_ledger,
			reason=first_inconsistent.reason or "an engine analysis has no completion",
			leaf=first_inconsistent.leaf or union[0],
			remedy=None,
			common_domain=common_domain,
			common_constraint=common_constraint,
			provenance=provenance,
		)
	if first_unsupported is not None:
		return _unavailable_profile(
			ProfileAnalysisStatus.UNSUPPORTED,
			engine_ids,
			action,
			analysis_tuple,
			component_tuple,
			actual_ledger,
			reason=first_unsupported.reason or "an engine analysis has no finite domain",
			leaf=first_unsupported.leaf or union[0],
			remedy=first_unsupported.remedy,
		)
	common_values = {}
	common_allowed: Dict[str, Tuple[object, ...]] = {}
	for leaf, leaf_analyses in by_leaf.items():
		values = _intersect_domain_values(leaf, leaf_analyses, actual_ledger)
		common_values[leaf] = values
		restriction = _intersect_effective_values(leaf, leaf_analyses, values, actual_ledger)
		if restriction is not None:
			common_allowed[leaf] = restriction
	common_domain = _build_common_domain(common_values, analysis_tuple, by_leaf)
	common_constraint = _build_common_constraint(common_allowed)
	empty_leaf = next(
		(leaf for leaf, values in common_values.items() if not values),
		None,
	)
	if empty_leaf is None:
		empty_leaf = next(
			(leaf for leaf, allowed in common_allowed.items() if not allowed),
			None,
		)
	if empty_leaf is not None:
		return _unavailable_profile(
			ProfileAnalysisStatus.INCONSISTENT,
			engine_ids,
			action,
			analysis_tuple,
			component_tuple,
			actual_ledger,
			reason="the effective common domain is empty",
			leaf=empty_leaf,
			remedy=None,
			common_domain=common_domain,
			common_constraint=common_constraint,
			provenance=provenance,
		)
	# An allowance can be nonempty while the effective domain is empty for a
	# different reason; the computation layer performs the authoritative check.
	return ProfileAnalysis(
		status=ProfileAnalysisStatus.SUPPORTED,
		engine_ids=engine_ids,
		action=action,
		analyses=analysis_tuple,
		components=component_tuple,
		budget_usage=actual_ledger.usage(),
		_ledger=actual_ledger,
		common_domain=common_domain,
		common_constraint=common_constraint,
		leaf_provenance=provenance,
		note=(
			"Basic selected-profile determination over a common finite domain; "
			"not a global explanation, all-reachable-vector enumeration, shared "
			"acquisition, consensus score, or aggregate moral verdict."
		),
	)


def build_builtin_profile_analysis(
	engine_ids: Sequence[str],
	action: str,
	case: AssessedCase,
	*,
	declarations: Optional[Mapping[str, FiniteDomainSource]] = None,
	ledger: Optional[BudgetLedger] = None,
	bind_explanations: bool = False,
) -> ProfileAnalysis:
	"""Build a profile from built-in engine IDs in the caller's selected order.

	The order is preserved because it is the order of the profile vector and of
	first-occurrence leaves. Unknown IDs and duplicates are rejected. Declarations
	remain explicit; no research preset is selected automatically.
	"""
	if not isinstance(engine_ids, Sequence) or isinstance(engine_ids, (str, bytes)):
		raise TypeError("engine_ids must be a sequence of strings")
	selected = tuple(engine_ids)
	if not selected:
		raise ValueError("a profile needs at least one selected engine")
	if len(set(selected)) != len(selected):
		raise InvalidProfileAnalysis("selected engines must have unique IDs")
	by_id = {
		registration.contract.engine_id: registration
		for registration in default_engine_registrations()
	}
	registrations: List[EngineRegistration] = []
	for engine_id in selected:
		if not isinstance(engine_id, str) or not engine_id:
			raise TypeError("engine_ids must contain non-empty strings")
		try:
			registration = by_id[engine_id]
		except KeyError:
			raise InvalidProfileAnalysis(f"unknown built-in engine {engine_id!r}") from None
		registrations.append(registration)
	return build_profile_analysis(
		registrations,
		action,
		case,
		declarations=declarations,
		ledger=ledger,
		bind_explanations=bind_explanations,
	)


__all__ = [
	"InvalidProfileAnalysis",
	"ProfileAnalysis",
	"ProfileAnalysisStatus",
	"ProfileLeafProvenance",
	"ProfileLeafSource",
	"build_builtin_profile_analysis",
	"build_profile_analysis",
]
