#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Adapter-side background resolution for the M4 explanation layer.

The determination domain in an ``EngineAnalysis`` is not the background domain
for explanation. This module resolves the full finite background from the
contract and an explicit declaration, retains a finite assessment restriction
for otherwise infinite leaves, and validates that the case/declaration/contract/
action still match the analysis they are used with. It contains no philosophical
rule.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Dict, FrozenSet, Mapping, Optional, Tuple

from ..computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	Constraint,
	DeclaredDomain,
	DomainStrategy,
	value_key,
)
from ..computation.space import _product_size
from ..philosophy.assessment import AssessedCase, Assessment, AssessmentKind
from ..philosophy.contracts import (
	PremiseBinding,
	ValueSet,
)
from .declared_domains import (
	FiniteDomainSource,
	InvalidDomainDeclaration,
)
from .engine_adapter import (
	AnalysisInputBinding,
	EngineAnalysis,
	EngineAnalysisStatus,
	_case_binding_fingerprint,
	_collect_constrained,
	_collect_values,
	_contract_binding_fingerprint,
	_declaration_binding_fingerprint,
	_finite_contract_source,
	_freeze_candidate,
	_literal_finite_source,
	_order_sensitive,
	_refuse_completions,
)


class BackgroundStatus(str, Enum):
	"""Whether a finite explanation background is available."""

	SUPPORTED = "supported"
	UNSUPPORTED = "unsupported"
	INCONSISTENT = "inconsistent"
	INCOMPATIBLE = "incompatible"


class BackgroundStrategy(str, Enum):
	"""How a background was obtained, retaining mixed restrictions visibly."""

	CONTRACT_DOMAIN = "contract_domain"
	EXPLICIT_FINITE = "explicit_finite"
	EXPERIMENTAL_PRESET = "experimental_preset"
	MIXED_RESTRICTED = "mixed_restricted"


class BackgroundLeafSource(str, Enum):
	"""The source of one leaf's analysis values."""

	CONTRACT_DOMAIN = "contract_domain"
	DEFINITION_VALUE_SET = "definition_value_set"
	EXPLICIT_DECLARATION = "explicit_declaration"
	EXPERIMENTAL_PRESET = "experimental_preset"
	ASSESSMENT_RESTRICTION = "assessment_restriction"


@dataclass(frozen=True)
class LeafBackground:
	"""Per-leaf provenance for the analysed background."""

	leaf: str
	source: BackgroundLeafSource
	restricted: bool
	note: str

	def __post_init__(self) -> None:
		if not isinstance(self.leaf, str) or not self.leaf:
			raise ValueError("leaf must be a non-empty string")
		if not isinstance(self.source, BackgroundLeafSource):
			raise TypeError("source must be a BackgroundLeafSource")
		if not isinstance(self.restricted, bool):
			raise TypeError("restricted must be a boolean")
		if not isinstance(self.note, str):
			raise TypeError("note must be a string")


@dataclass(frozen=True)
class BackgroundResolution:
	"""The finite analysis background for one engine analysis, or why unavailable."""

	engine_id: str
	status: BackgroundStatus
	budget_usage: BudgetUsage
	_ledger: BudgetLedger = field(repr=False, compare=False)
	domain: Optional[DeclaredDomain] = None
	supplied: Optional[Constraint] = None
	case_point: Optional[Mapping[str, object]] = None
	restricted_leaves: FrozenSet[str] = frozenset()
	per_leaf: Mapping[str, LeafBackground] = field(default_factory=dict)
	strategy: Optional[BackgroundStrategy] = None
	note: str = ""
	order_sensitive: FrozenSet[str] = frozenset()
	analysis_completions: Optional[int] = None
	reason: Optional[str] = None
	leaf: Optional[str] = None
	remedy: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise ValueError("engine_id must be a non-empty string")
		if not isinstance(self.status, BackgroundStatus):
			raise TypeError("status must be a BackgroundStatus")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if not isinstance(self._ledger, BudgetLedger):
			raise TypeError("the resolution must retain its BudgetLedger")
		if self.strategy is not None and not isinstance(self.strategy, BackgroundStrategy):
			raise TypeError("strategy must be a BackgroundStrategy or None")
		if not isinstance(self.order_sensitive, frozenset):
			raise TypeError("order_sensitive must be a frozenset")
		if self.status is BackgroundStatus.SUPPORTED:
			if not isinstance(self.domain, DeclaredDomain):
				raise TypeError("a supported background needs a DeclaredDomain")
			if not isinstance(self.supplied, Constraint):
				raise TypeError("a supported background needs a supplied Constraint")
			if not isinstance(self.restricted_leaves, frozenset):
				raise TypeError("restricted_leaves must be a frozenset")
			if self.restricted_leaves - set(self.domain.values):
				raise ValueError("restricted leaves must be in the analysis domain")
			leaves = tuple(item.leaf for item in self.per_leaf.values())
			if set(leaves) != set(self.domain.values):
				raise ValueError("per_leaf provenance must cover exactly the domain leaves")
			object.__setattr__(self, "per_leaf", MappingProxyType(dict(self.per_leaf)))
			if self.case_point is not None:
				if set(self.case_point) != set(self.domain.values):
					raise ValueError("case_point must cover exactly the domain leaves")
				object.__setattr__(self, "case_point", MappingProxyType(dict(self.case_point)))
		else:
			if self.domain is not None or self.supplied is not None:
				raise ValueError("an unavailable background cannot carry domain/constraint")
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("an unavailable background needs a reason")


def _resolve_leaf_background(
	declaration: Optional[FiniteDomainSource],
	declaration_values: Optional[Mapping[str, Tuple[object, ...]]],
	binding: PremiseBinding,
	assessment: Optional[Assessment],
	ledger: BudgetLedger,
) -> Tuple[
	Tuple[object, ...],
	Optional[Tuple[object, ...]],
	bool,
	BackgroundLeafSource,
	Optional[object],
]:
	definition = binding.definition
	leaf = definition.key
	declared = declaration if declaration is not None and leaf in declaration.leaves else None
	provenance = (
		BackgroundLeafSource.EXPERIMENTAL_PRESET
		if declared is not None and declared.strategy is DomainStrategy.EXPERIMENTAL_PRESET
		else BackgroundLeafSource.EXPLICIT_DECLARATION
		if declared is not None
		else BackgroundLeafSource.DEFINITION_VALUE_SET
		if isinstance(definition.domain_constraint, ValueSet)
		else BackgroundLeafSource.CONTRACT_DOMAIN
	)
	if declared is not None:
		if declaration_values is None or leaf not in declaration_values:
			raise _UnsupportedLeaf(
				leaf,
				"the declaration snapshot is unavailable",
				"rebuild the analysis with bind_explanations=True",
			)
		declared_values = declaration_values[leaf]
		if assessment is None:
			return tuple(declared_values), None, False, provenance, None
		if assessment.kind is AssessmentKind.EXACT:
			exact = _freeze_candidate(
				assessment.value, leaf, definition, ledger, validate_definition=True
			)
			keys = {value_key(value) for value in declared_values}
			if value_key(exact) not in keys:
				raise InvalidDomainDeclaration(
					f"{leaf}: the exact assessment is outside the declared finite domain"
				)
			return tuple(declared_values), (exact,), False, provenance, exact
		if assessment.kind is AssessmentKind.CONSTRAINED:
			assert assessment.constraint is not None
			allowed = tuple(
				value for value in declared_values if assessment.constraint.allows(value)
			)
			if not allowed:
				raise _InconsistentLeaf(leaf, "the assessment admits no value of its finite domain")
			return tuple(declared_values), allowed, False, provenance, None
		raise _UnsupportedLeaf(
			leaf,
			"an INAPPLICABLE premise cannot be analysed",
			"do not invent a value for a deliberately inapplicable premise; "
			"consult the interpretation or use a case where the premise applies",
		)
	source = _finite_contract_source(definition)
	if source is not None:
		if assessment is None:
			source_values = _collect_values(
				source, leaf, definition, ledger, validate_definition=True
			)
			return tuple(source_values), None, False, provenance, None
		if assessment.kind is AssessmentKind.EXACT:
			source_values = _collect_values(
				source, leaf, definition, ledger, validate_definition=True
			)
			exact = _freeze_candidate(
				assessment.value, leaf, definition, ledger, validate_definition=True
			)
			keys = {value_key(value) for value in source_values}
			if value_key(exact) not in keys:
				raise InvalidDomainDeclaration(
					f"{leaf}: the exact assessment is outside the finite domain"
				)
			return tuple(source_values), (exact,), False, provenance, exact
		if assessment.kind is AssessmentKind.CONSTRAINED:
			assert assessment.constraint is not None
			source_values, source_allowed = _collect_constrained(
				source,
				assessment.constraint,
				leaf,
				definition,
				ledger,
				validate_definition=True,
			)
			if not source_allowed:
				raise _InconsistentLeaf(leaf, "the assessment admits no value of its finite domain")
			return tuple(source_values), tuple(source_allowed), False, provenance, None
		raise _UnsupportedLeaf(
			leaf,
			"an INAPPLICABLE premise cannot be analysed",
			"do not invent a value for a deliberately inapplicable premise; "
			"consult the interpretation or use a case where the premise applies",
		)
	# Infinite background: only exact assessments and finite ValueSet constraints
	# provide a finite analysis restriction.
	if assessment is None:
		raise _UnsupportedLeaf(
			leaf,
			"the background is infinite and no finite declaration is present",
			"supply an explicit finite declaration or use M6 symbolic reasoning",
		)
	if assessment.kind is AssessmentKind.INAPPLICABLE:
		raise _UnsupportedLeaf(
			leaf,
			"an INAPPLICABLE premise cannot be analysed",
			"do not invent a value for a deliberately inapplicable premise; "
			"consult the interpretation or use a case where the premise applies",
		)
	if assessment.kind is AssessmentKind.EXACT:
		exact = _freeze_candidate(
			assessment.value, leaf, definition, ledger, validate_definition=True
		)
		return (exact,), (exact,), True, BackgroundLeafSource.ASSESSMENT_RESTRICTION, exact
	if isinstance(assessment.constraint, ValueSet):
		source = _literal_finite_source(assessment.constraint.values, "assessment value set")
		source_values, source_allowed = _collect_constrained(
			source,
			assessment.constraint,
			leaf,
			definition,
			ledger,
			validate_definition=True,
		)
		if not source_allowed:
			raise _InconsistentLeaf(leaf, "the assessment admits no value of its finite domain")
		return (
			tuple(source_allowed),
			tuple(source_allowed),
			True,
			BackgroundLeafSource.ASSESSMENT_RESTRICTION,
			None,
		)
	raise _UnsupportedLeaf(
		leaf,
		"the infinite background has no finite assessment restriction",
		"supply an explicit finite declaration or use M6 symbolic reasoning",
	)


class _UnsupportedLeaf(Exception):
	def __init__(self, leaf: str, reason: str, remedy: str) -> None:
		super().__init__(reason)
		self.leaf = leaf
		self.reason = reason
		self.remedy = remedy


class _InconsistentLeaf(Exception):
	def __init__(self, leaf: str, reason: str) -> None:
		super().__init__(reason)
		self.leaf = leaf
		self.reason = reason


def _determination_projection_matches(
	analysis: EngineAnalysis,
	case: AssessedCase,
	background: DeclaredDomain,
	supplied: Constraint,
) -> bool:
	"""Check the background's M2 determination projection against the analysis."""
	if analysis.domain is None or analysis.constraint is None:
		return False
	projected_domain: Dict[str, Tuple[object, ...]] = {}
	projected_constraint: Dict[str, Tuple[object, ...]] = {}
	for item in analysis.contract.bindings:
		leaf = item.definition.key
		assessment = case.entry(leaf)
		if assessment is not None and assessment.kind is AssessmentKind.EXACT:
			if leaf not in supplied.allowed:
				return False
			projected_domain[leaf] = supplied.allowed[leaf]
			projected_constraint[leaf] = supplied.allowed[leaf]
		else:
			projected_domain[leaf] = background.values[leaf]
			if leaf in supplied.allowed:
				projected_constraint[leaf] = supplied.allowed[leaf]

	def same(
		left: Mapping[str, Tuple[object, ...]], right: Mapping[str, Tuple[object, ...]]
	) -> bool:
		if set(left) != set(right):
			return False
		return all(
			tuple(value_key(value) for value in left[leaf])
			== tuple(value_key(value) for value in right[leaf])
			for leaf in left
		)

	return same(projected_domain, analysis.domain.values) and same(
		projected_constraint, analysis.constraint.allowed
	)


def resolve_background_domain(
	analysis: EngineAnalysis,
	case: AssessedCase,
	*,
	declaration: Optional[FiniteDomainSource] = None,
	ledger: Optional[BudgetLedger] = None,
) -> BackgroundResolution:
	"""Resolve the M4 background for an existing supported analysis.

	The analysis must have been built with ``bind_explanations=True`` and the
	passed case/declaration must match its input binding. A restricted leaf is
	visible in ``restricted_leaves``/``per_leaf``; an empty reason or a global
	claim over such a leaf is never implied.
	"""
	if not isinstance(analysis, EngineAnalysis):
		raise TypeError("analysis must be an EngineAnalysis")
	if not isinstance(case, AssessedCase):
		raise TypeError("case must be an AssessedCase")
	if declaration is not None and not isinstance(declaration, FiniteDomainSource):
		raise TypeError("declaration must implement FiniteDomainSource")
	if ledger is not None and not isinstance(ledger, BudgetLedger):
		raise TypeError("ledger must be a BudgetLedger or None")
	actual_ledger = ledger if ledger is not None else analysis.operation_ledger
	actual_ledger.ensure_active()
	contract = analysis.contract
	if analysis.status is EngineAnalysisStatus.UNSUPPORTED:
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.UNSUPPORTED,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason=analysis.reason or "the analysis is unsupported",
			leaf=analysis.leaf,
			remedy=analysis.remedy,
		)
	if analysis.status is EngineAnalysisStatus.INCONSISTENT:
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.INCONSISTENT,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason=analysis.reason or "the analysis is inconsistent",
			leaf=analysis.leaf,
		)
	binding = analysis._input_binding
	if binding is None:
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.INCOMPATIBLE,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason="the analysis has no explanation input binding",
			leaf=contract.bindings[0].definition.key,
			remedy="rebuild the analysis with bind_explanations=True",
		)
	try:
		case.validate_contract(contract)
		case_fingerprint = _case_binding_fingerprint(case)
		contract_fingerprint = _contract_binding_fingerprint(contract)
		declaration_fingerprint = _declaration_binding_fingerprint(
			declaration, contract, actual_ledger
		)
	except (InvalidDomainDeclaration, ValueError) as error:
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.INCOMPATIBLE,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason=str(error),
			leaf=contract.bindings[0].definition.key,
			remedy="supply the case and declaration used to build the analysis",
		)
	if (
		binding.action != analysis.action
		or binding.case_fingerprint != case_fingerprint
		or binding.contract_fingerprint != contract_fingerprint
		or binding.declaration_fingerprint != declaration_fingerprint
	):
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.INCOMPATIBLE,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason="the case, declaration, contract, or action does not match the analysis",
			leaf=contract.bindings[0].definition.key,
			remedy="supply the exact inputs used to build the analysis or rebuild it",
		)
	domain_values: Dict[str, Tuple[object, ...]] = {}
	constraint_values: Dict[str, Tuple[object, ...]] = {}
	restricted: set[str] = set()
	per_leaf: Dict[str, LeafBackground] = {}
	case_point: Dict[str, object] = {}
	all_exact = True
	try:
		for item in contract.bindings:
			leaf = item.definition.key
			assessment = case.entry(leaf)
			values, allowed, is_restricted, source_kind, exact = _resolve_leaf_background(
				declaration,
				binding.declaration_values,
				item,
				assessment,
				actual_ledger,
			)
			domain_values[leaf] = tuple(values)
			if allowed is not None:
				constraint_values[leaf] = tuple(allowed)
			if is_restricted:
				restricted.add(leaf)
			if assessment is None or assessment.kind is not AssessmentKind.EXACT:
				all_exact = False
			elif exact is not None:
				case_point[leaf] = exact
			per_leaf[leaf] = LeafBackground(
				leaf=leaf,
				source=source_kind,
				restricted=is_restricted,
				note=(
					"finite assessment restriction; removal is unanalysable without a "
					"declaration or M6"
					if is_restricted
					else ""
				),
			)
	except _UnsupportedLeaf as stop:
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.UNSUPPORTED,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason=stop.reason,
			leaf=stop.leaf,
			remedy=stop.remedy,
		)
	except _InconsistentLeaf as stop:
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.INCONSISTENT,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason=stop.reason,
			leaf=stop.leaf,
		)
	strategy = (
		BackgroundStrategy.MIXED_RESTRICTED
		if restricted
		else BackgroundStrategy.EXPERIMENTAL_PRESET
		if declaration is not None and declaration.strategy is DomainStrategy.EXPERIMENTAL_PRESET
		else BackgroundStrategy.EXPLICIT_FINITE
		if declaration is not None
		else BackgroundStrategy.CONTRACT_DOMAIN
	)
	domain_strategy = (
		declaration.strategy
		if declaration is not None
		else DomainStrategy.EXPLICIT_FINITE
		if restricted
		else DomainStrategy.CONTRACT_DOMAIN
	)
	note = (
		"analysis background"
		if not restricted
		else "analysis background with finite assessment restrictions: "
		+ ", ".join(sorted(restricted))
	)
	order_sensitive = _order_sensitive(contract, declaration)
	try:
		domain = DeclaredDomain.build(
			domain_values,
			strategy=domain_strategy,
			note=note,
			order_sensitive=order_sensitive,
			ledger=actual_ledger,
		)
		supplied = Constraint.build(constraint_values, ledger=actual_ledger)
	except BudgetExhausted:
		raise
	except Exception as error:
		raise InvalidDomainDeclaration(str(error)) from error
	if not _determination_projection_matches(analysis, case, domain, supplied):
		return BackgroundResolution(
			engine_id=contract.engine_id,
			status=BackgroundStatus.INCOMPATIBLE,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason="the resolved background does not project to the analysis determination domain",
			leaf=contract.bindings[0].definition.key,
			remedy="supply the exact inputs used to build the analysis or rebuild it",
		)
	product = _product_size(
		[domain.values[item.definition.key] for item in contract.bindings], actual_ledger
	)
	remaining = actual_ledger.remaining(BudgetPool.COMPLETIONS)
	if remaining is not None and product > remaining:
		_refuse_completions(actual_ledger, product)
	return BackgroundResolution(
		engine_id=contract.engine_id,
		status=BackgroundStatus.SUPPORTED,
		budget_usage=actual_ledger.usage(),
		_ledger=actual_ledger,
		domain=domain,
		supplied=supplied,
		case_point=MappingProxyType(case_point) if all_exact else None,
		restricted_leaves=frozenset(restricted),
		per_leaf=per_leaf,
		strategy=strategy,
		note=note,
		order_sensitive=order_sensitive,
		analysis_completions=product,
	)


__all__ = [
	"AnalysisInputBinding",
	"BackgroundLeafSource",
	"BackgroundResolution",
	"BackgroundStatus",
	"BackgroundStrategy",
	"LeafBackground",
	"resolve_background_domain",
]
