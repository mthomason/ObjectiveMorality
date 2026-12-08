#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The only bridge between the philosophical engines and the computation core.

This module maps an :class:`~morals.philosophy.assessment.AssessedCase` onto a
finite :class:`~morals.computation.domain.DeclaredDomain` and a
:class:`~morals.computation.domain.Constraint`, and supplies a classifier that
calls the engine's authoritative ``evaluate_case`` method. It never restates a
philosophical rule.

**Assessment mapping.** ``EXACT`` is a singleton domain and constraint.
``CONSTRAINED`` filters a finite source (the full Boolean/enum contract domain, a
caller-declared finite domain, or a ``ValueSet`` supplied by the assessment).
``Absent`` uses the full Boolean/enum contract domain, or a custom definition's
explicitly finite ``ValueSet`` domain, when there is one; it is unsupported
otherwise unless the caller declared a finite domain. ``INAPPLICABLE`` is
unsupported, never a substituted value. An exact value outside a caller's explicit
finite declaration is refused rather than silently narrowed.

**No implicit bounds.** An integer, text, list, or mapping leaf has no production
finite default beyond a custom definition's explicitly finite ``ValueSet``
domain. A caller must supply an exact assessment or a
:class:`~morals.adapters.declared_domains.FiniteDomainSource`. The accepted
research presets are available only through an explicit
``research_preset(engine_id)`` call and are labelled ``EXPERIMENTAL_PRESET``.

**Accounting.** Every sub-operation shares one ``BudgetLedger``. A declaration
candidate is frozen with the ledger before it is validated or filtered; the
domain and constraint builders then freeze their own copies with the same ledger.
A known source cardinality is checked against ``completions`` before the source is
consumed; a filtered source is checked as values accumulate. No research preset
is materialised before the budget allows it.

**Canonical equivalence at the engine boundary.** The classifier consumes the
computation layer's frozen values, so list type is tuple, mappings are read-only,
and exact types are preserved. This module does not claim that an arbitrary
classifier respects those canonical equivalences. The specific engine classifier
is tested for the real rule's behaviour: every list-typed leaf is conservatively
marked order-sensitive, and the Ethics of Care float-accumulation counterexample
is a regression.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Any, FrozenSet, Iterator, Mapping, Optional, Tuple

from ..computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	Constraint,
	DeclaredDomain,
	DomainStrategy,
	ResourceBudget,
	Scan,
	UnsupportedValue,
	Verdict,
	freeze_value,
	scan,
	value_key,
)
from ..philosophy.assessment import AssessedCase, Assessment, AssessmentKind
from ..philosophy.contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	ListType,
	MappingType,
	PremiseConstraint,
	PremiseDefinition,
	PremiseValueType,
	TextType,
	ValueSet,
)
from ..philosophy.engine import EngineVerdictError, MoralEngine
from ..philosophy.registry import EngineRegistration
from .declared_domains import FiniteDomainSource


class InvalidAnalysisInput(ValueError):
	"""An analysis input is malformed or inconsistent with the engine contract."""


class EngineAnalysisNotSupported(ValueError):
	"""A scan was requested for an analysis that is not supported."""


class EngineAnalysisStatus(str, Enum):
	"""Whether one engine can be analysed over the resolved finite domain."""

	SUPPORTED = "supported"
	UNSUPPORTED = "unsupported"
	INCONSISTENT = "inconsistent"


class _Unsupported(Exception):
	"""Internal control flow: a valid input cannot be analysed."""

	def __init__(self, leaf: str, reason: str, remedy: str) -> None:
		self.leaf = leaf
		self.reason = reason
		self.remedy = remedy
		super().__init__(reason)


class _Inconsistent(Exception):
	"""Internal control flow: a valid assessment admits no completion."""

	def __init__(self, leaf: str, reason: str) -> None:
		self.leaf = leaf
		self.reason = reason
		super().__init__(reason)


@dataclass(frozen=True, eq=False)
class PremiseValueValidator:
	"""The computation ``ValueValidator`` backed by the real premise definitions.

	The computation layer calls this after keying a frozen domain or constraint
	value. The definition's own type and domain checks are authoritative, so a
	value cannot enter a scan merely because it is structurally supported by the
	generic value contract.
	"""

	definitions: Mapping[str, PremiseDefinition]

	def __post_init__(self) -> None:
		if not isinstance(self.definitions, Mapping):
			raise TypeError("definitions must be a mapping from leaf to PremiseDefinition")
		copied: dict[str, PremiseDefinition] = {}
		for leaf, definition in self.definitions.items():
			if not isinstance(leaf, str) or not leaf:
				raise TypeError("definition keys must be non-empty strings")
			if not isinstance(definition, PremiseDefinition):
				raise TypeError(f"{leaf}: definition must be a PremiseDefinition")
			if definition.key != leaf:
				raise ValueError(f"definition key {definition.key!r} does not match {leaf!r}")
			copied[leaf] = definition
		object.__setattr__(self, "definitions", MappingProxyType(copied))

	def validate_value(self, leaf: str, value: object) -> None:
		definition = self.definitions.get(leaf)
		if definition is None:
			raise UnsupportedValue(f"{leaf}: no premise definition for this leaf")
		errors = definition.validate_value(value, leaf)
		if errors:
			raise UnsupportedValue("; ".join(errors))


@dataclass(frozen=True, eq=False)
class EngineClassifier:
	"""A classifier that calls one engine's authoritative ``evaluate_case``.

	The assignment values are the computation layer's frozen values. The typed
	premise view is built with the contract's field names and binding order, and
	the engine receives exactly the same method the shipped runner calls.
	``OverflowError`` and other engine exceptions become recorded failures; a
	wrong verdict type or a resource-control exception is a hard error.
	"""

	contract: EngineContract
	engine: MoralEngine[Any, Any]
	action: str

	def __post_init__(self) -> None:
		if not isinstance(self.contract, EngineContract):
			raise TypeError("contract must be an EngineContract")
		if not isinstance(self.engine, MoralEngine):
			raise TypeError("engine must be a MoralEngine")
		if not isinstance(self.action, str):
			raise TypeError("action must be a string")
		if self.contract.premise_type is None:
			raise ValueError("the engine contract must declare a typed premise view")
		engine_contract = self.engine.contract
		if engine_contract is not None and engine_contract is not self.contract:
			raise ValueError("the engine's declared contract must match the analysis contract")

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(binding.definition.key for binding in self.contract.bindings)

	def evaluate(self, assignment: Mapping[str, object]) -> Verdict:
		fields: dict[str, object] = {}
		for binding in self.contract.bindings:
			fields[binding.field_name] = assignment[binding.definition.key]
		premise_type = self.contract.premise_type
		if premise_type is None:  # Defensive; __post_init__ checks.
			raise EngineVerdictError("the engine contract does not declare a premise view")
		view = premise_type(**fields)
		try:
			result = self.engine.evaluate_case(self.action, view)
		except BudgetExhausted:
			raise
		except EngineVerdictError:
			raise
		except OverflowError as error:
			return Verdict.failure("overflow", str(error))
		except Exception as error:  # noqa: BLE001 - a recorded partial-function failure
			return Verdict.failure("error", f"{type(error).__name__}: {error}")
		if not isinstance(result, self.contract.verdict_type):
			actual = "None" if result is None else type(result).__name__
			raise EngineVerdictError(
				f"Engine {self.contract.display_name!r} returned {actual}; expected a "
				f"{self.contract.verdict_type.__name__} verdict"
			)
		return Verdict.verdict(result.name)


@dataclass(frozen=True, eq=False)
class EngineAnalysis:
	"""The resolved finite analysis for one engine, or the reason it is unavailable.

	For ``SUPPORTED``, ``domain``, ``constraint``, ``classifier``, and
	``validator`` are present. For ``UNSUPPORTED`` or ``INCONSISTENT`` they are
	absent, and ``reason``, ``leaf``, and (for unsupported) ``remedy`` explain the
	result. ``budget_usage`` is a snapshot taken when construction finished; a
	subsequent scan adds its own charges when passed the same ledger.
	"""

	contract: EngineContract
	action: str
	status: EngineAnalysisStatus
	budget_usage: BudgetUsage
	domain: Optional[DeclaredDomain] = None
	constraint: Optional[Constraint] = None
	classifier: Optional[EngineClassifier] = None
	validator: Optional[PremiseValueValidator] = None
	reason: Optional[str] = None
	leaf: Optional[str] = None
	remedy: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.contract, EngineContract):
			raise TypeError("contract must be an EngineContract")
		if not isinstance(self.action, str):
			raise TypeError("action must be a string")
		if not isinstance(self.status, EngineAnalysisStatus):
			raise TypeError("status must be an EngineAnalysisStatus")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise TypeError("budget_usage must be a BudgetUsage")
		if self.status is EngineAnalysisStatus.SUPPORTED:
			if not isinstance(self.domain, DeclaredDomain):
				raise TypeError("a supported analysis needs a DeclaredDomain")
			if not isinstance(self.constraint, Constraint):
				raise TypeError("a supported analysis needs a Constraint")
			if not isinstance(self.classifier, EngineClassifier):
				raise TypeError("a supported analysis needs an engine classifier")
			if not isinstance(self.validator, PremiseValueValidator):
				raise TypeError("a supported analysis needs a premise validator")
			if self.reason is not None or self.leaf is not None or self.remedy is not None:
				raise ValueError("a supported analysis cannot carry an unsupported reason")
		else:
			if (
				self.domain is not None
				or self.constraint is not None
				or self.classifier is not None
				or self.validator is not None
			):
				raise ValueError("an unavailable analysis cannot carry a domain or classifier")
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("an unavailable analysis needs a reason")
			if not isinstance(self.leaf, str) or not self.leaf:
				raise ValueError("an unavailable analysis needs a premise leaf")
			if self.status is EngineAnalysisStatus.UNSUPPORTED:
				if not isinstance(self.remedy, str) or not self.remedy:
					raise ValueError("an unsupported analysis needs a remedy")
			elif self.remedy is not None:
				if not isinstance(self.remedy, str) or not self.remedy:
					raise ValueError("remedy must be a non-empty string or None")

	@property
	def supported(self) -> bool:
		return self.status is EngineAnalysisStatus.SUPPORTED

	@property
	def engine_id(self) -> str:
		return self.contract.engine_id

	def run_scan(
		self,
		*,
		ledger: Optional[BudgetLedger] = None,
		budget: Optional[ResourceBudget] = None,
	) -> Scan:
		"""Scan the supported domain with the premise-backed validator.

		Pass the same ``ledger`` used to build the analysis to keep construction,
		validation, and evaluation cumulative. With neither argument, the scan uses
		a fresh provisional ledger (whose usage does not include construction).
		"""
		if self.status is not EngineAnalysisStatus.SUPPORTED:
			raise EngineAnalysisNotSupported(
				f"{self.engine_id}: {self.status.value}; {self.reason}"
			)
		domain = self.domain
		constraint = self.constraint
		classifier = self.classifier
		validator = self.validator
		if (
			domain is None or constraint is None or classifier is None or validator is None
		):  # Defensive; __post_init__ checks.
			raise EngineAnalysisNotSupported(f"{self.engine_id}: incomplete analysis record")
		return scan(
			classifier,
			constraint,
			domain,
			ledger=ledger,
			budget=budget,
			validator=validator,
		)


@dataclass(frozen=True)
class _LeafResolution:
	domain_values: Tuple[object, ...]
	constraint_values: Optional[Tuple[object, ...]]


def _value_type_name(value_type: PremiseValueType) -> str:
	if isinstance(value_type, BooleanType):
		return "boolean"
	if isinstance(value_type, EnumType):
		return "enum"
	if isinstance(value_type, IntegerType):
		return "integer"
	if isinstance(value_type, TextType):
		return "text"
	if isinstance(value_type, ListType):
		return "list"
	if isinstance(value_type, MappingType):
		return "mapping"
	return type(value_type).__name__


def _declaration_hint(leaf: str, value_type: PremiseValueType) -> str:
	name = _value_type_name(value_type)
	if isinstance(value_type, IntegerType):
		return (
			f"declare a finite integer domain for {leaf!r}, or supply an exact or "
			f"value-set assessment; enumerating an unbounded integer domain is not "
			f"implicit (range reasoning is M6 symbolic work)"
		)
	if isinstance(value_type, TextType):
		return (
			f"declare a finite text domain for {leaf!r}, or supply an exact or value-set assessment"
		)
	if isinstance(value_type, ListType):
		return f"declare a finite list domain for {leaf!r}, or supply an exact assessment"
	if isinstance(value_type, MappingType):
		return f"declare a finite mapping domain for {leaf!r}, or supply an exact assessment"
	return f"supply an exact assessment or an explicit finite {name} domain for {leaf!r}"


def _contract_source(value_type: PremiseValueType) -> Optional[Iterator[object]]:
	"""Return the finite type domain for bool/enum, or None."""
	if isinstance(value_type, BooleanType):
		return iter((False, True))
	if isinstance(value_type, EnumType):
		return iter(value_type.enum_type)
	return None


def _finite_contract_source(
	definition: PremiseDefinition,
) -> Optional[Tuple[Iterator[object], str]]:
	"""Return the definition's finite contract source and a label, or None.

	A Boolean or enum type is finite. An integer or text definition whose
	``domain_constraint`` is an explicit ``ValueSet`` is also finite; its values
	are the definition's contract domain. A custom non-``ValueSet`` constraint has
	no generic finite enumeration and is unsupported without a declaration.
	"""
	value_type = definition.value_type
	constraint = definition.domain_constraint
	if isinstance(constraint, ValueSet) and isinstance(
		value_type, (BooleanType, EnumType, IntegerType, TextType)
	):
		return iter(constraint.values), "definition domain value set"
	type_source = _contract_source(value_type)
	if type_source is not None:
		return type_source, "contract domain"
	return None


def _definition_allows(definition: PremiseDefinition, value: object) -> bool:
	"""Return whether the definition's declared domain admits a frozen value."""
	constraint = definition.domain_constraint
	return constraint is None or constraint.allows(value)


def _freeze_candidate(
	value: object,
	leaf: str,
	definition: PremiseDefinition,
	ledger: BudgetLedger,
	*,
	validate_definition: bool,
) -> object:
	"""Freeze one candidate with the ledger, then validate it when required."""
	try:
		frozen = freeze_value(value, ledger=ledger)
	except UnsupportedValue as error:
		raise InvalidAnalysisInput(f"{leaf}: {error}") from error
	if validate_definition:
		errors = definition.validate_value(frozen, leaf)
		if errors:
			raise InvalidAnalysisInput("; ".join(errors))
	return frozen


def _declaration_size(declaration: FiniteDomainSource, leaf: str) -> Optional[int]:
	size = declaration.size_for(leaf)
	if size is None:
		return None
	if isinstance(size, bool) or not isinstance(size, int) or size < 0:
		raise InvalidAnalysisInput(f"{leaf}: the finite source returned an invalid size {size!r}")
	return size


def _raise_completions(ledger: BudgetLedger, amount: int) -> None:
	"""Raise the hard completions cap without materialising the product."""
	ledger.charge(BudgetPool.COMPLETIONS, amount)
	raise AssertionError("an over-limit completions charge must raise")


def _early_size(
	assessment: Optional[Assessment],
	definition: PremiseDefinition,
	declaration: Optional[FiniteDomainSource],
	leaf: str,
) -> Optional[int]:
	"""Return a known leaf count before filtering, when one is known.

	Only exact assessments and absent leaves have a source count that filtering
	cannot reduce. A constrained source must be filtered, so its count is checked
	as values accumulate instead.
	"""
	if assessment is not None:
		if assessment.kind is AssessmentKind.EXACT:
			return 1
		return None
	if declaration is not None:
		# A declared value outside a restricted definition domain is an invalid
		# declaration; resolving it reports that error instead of a size guard.
		if definition.domain_constraint is not None:
			return None
		return _declaration_size(declaration, leaf)
	value_type = definition.value_type
	constraint = definition.domain_constraint
	if isinstance(constraint, ValueSet) and isinstance(
		value_type, (BooleanType, EnumType, IntegerType, TextType)
	):
		return len(constraint.values)
	if constraint is not None:
		# A custom boolean/enum restriction is filtered during resolution.
		return None
	if isinstance(value_type, BooleanType):
		return 2
	if isinstance(value_type, EnumType):
		return len(tuple(value_type.enum_type))
	return None


def _collect_values(
	source: Iterator[object],
	leaf: str,
	definition: PremiseDefinition,
	ledger: BudgetLedger,
	max_completions: Optional[int],
	*,
	validate_definition: bool,
) -> list[object]:
	values: list[object] = []
	for candidate in source:
		frozen = _freeze_candidate(
			candidate,
			leaf,
			definition,
			ledger,
			validate_definition=validate_definition,
		)
		if not _definition_allows(definition, frozen):
			continue
		values.append(frozen)
		if max_completions is not None and len(values) > max_completions:
			_raise_completions(ledger, len(values))
	return values


def _collect_constrained(
	source: Iterator[object],
	constraint: PremiseConstraint,
	leaf: str,
	definition: PremiseDefinition,
	ledger: BudgetLedger,
	max_completions: Optional[int],
	*,
	validate_definition: bool,
) -> Tuple[list[object], list[object]]:
	"""Return (all source values, allowed values) from one charged pass."""
	all_values: list[object] = []
	allowed: list[object] = []
	for candidate in source:
		frozen = _freeze_candidate(
			candidate,
			leaf,
			definition,
			ledger,
			validate_definition=validate_definition,
		)
		if not _definition_allows(definition, frozen):
			continue
		all_values.append(frozen)
		if constraint.allows(frozen):
			allowed.append(frozen)
			if max_completions is not None and len(allowed) > max_completions:
				_raise_completions(ledger, len(allowed))
	return all_values, allowed


def _declaration_accepts_exact(
	exact: object,
	leaf: str,
	definition: PremiseDefinition,
	declaration: FiniteDomainSource,
	ledger: BudgetLedger,
) -> bool:
	target = value_key(exact)
	for candidate in declaration.values_for(leaf):
		frozen = _freeze_candidate(
			candidate,
			leaf,
			definition,
			ledger,
			validate_definition=True,
		)
		if value_key(frozen) == target:
			return True
	return False


def _constrained_source(
	assessment: Assessment,
	definition: PremiseDefinition,
	declaration: Optional[FiniteDomainSource],
	leaf: str,
) -> Optional[Tuple[Iterator[object], str]]:
	"""Return a finite constrained source and a label, or None."""
	if declaration is not None:
		return declaration.values_for(leaf), "declared finite domain"
	finite_contract = _finite_contract_source(definition)
	if finite_contract is not None:
		return finite_contract
	constraint = assessment.constraint
	if isinstance(constraint, ValueSet) and isinstance(
		definition.value_type, (IntegerType, TextType)
	):
		return iter(constraint.values), "assessment value set"
	return None


def _resolve_leaf(
	leaf: str,
	definition: PremiseDefinition,
	assessment: Optional[Assessment],
	declaration: Optional[FiniteDomainSource],
	ledger: BudgetLedger,
	max_completions: Optional[int],
) -> _LeafResolution:
	"""Resolve one leaf's domain and assessment constraint, or raise control flow."""
	if assessment is not None and assessment.kind is AssessmentKind.INAPPLICABLE:
		raise _Unsupported(
			leaf,
			f"{leaf}: INAPPLICABLE assessment ({assessment.reason}); sufficiency "
			f"semantics are not established for an inapplicable premise",
			"supply an exact or constrained assessment; do not substitute a value",
		)
	if assessment is not None and assessment.kind is AssessmentKind.EXACT:
		exact = _freeze_candidate(
			assessment.value,
			leaf,
			definition,
			ledger,
			validate_definition=False,
		)
		if declaration is not None and not _declaration_accepts_exact(
			exact, leaf, definition, declaration, ledger
		):
			raise _Unsupported(
				leaf,
				f"{leaf}: exact value is outside the declared finite domain",
				"include the exact value in the declared finite domain, or remove the "
				"declaration for this leaf",
			)
		return _LeafResolution((exact,), (exact,))

	if assessment is not None and assessment.kind is AssessmentKind.CONSTRAINED:
		constraint = assessment.constraint
		if constraint is None:  # Defensive; Assessment checks.
			raise InvalidAnalysisInput(f"{leaf}: constrained assessment has no constraint")
		constrained_source = _constrained_source(assessment, definition, declaration, leaf)
		if constrained_source is None:
			raise _Unsupported(
				leaf,
				f"{leaf}: the {_value_type_name(definition.value_type)} contract domain "
				f"has no enumerated finite domain in M2 and the assessment constraint "
				f"does not enumerate a finite value set",
				_declaration_hint(leaf, definition.value_type),
			)
		source, label = constrained_source
		all_values, allowed = _collect_constrained(
			source,
			constraint,
			leaf,
			definition,
			ledger,
			max_completions,
			validate_definition=declaration is not None,
		)
		if not allowed:
			raise _Inconsistent(
				leaf,
				f"{leaf}: the constrained assessment admits no value of the {label}",
			)
		return _LeafResolution(tuple(all_values), tuple(allowed))

	# Absent assessment.
	if declaration is not None:
		values = _collect_values(
			declaration.values_for(leaf),
			leaf,
			definition,
			ledger,
			max_completions,
			validate_definition=True,
		)
		if not values:
			raise InvalidAnalysisInput(f"{leaf}: the declared finite domain has no values")
		return _LeafResolution(tuple(values), None)

	finite_contract = _finite_contract_source(definition)
	if finite_contract is None:
		raise _Unsupported(
			leaf,
			f"{leaf}: the premise is absent and the "
			f"{_value_type_name(definition.value_type)} contract domain has no "
			f"enumerated finite domain in M2",
			_declaration_hint(leaf, definition.value_type),
		)
	contract_source, _label = finite_contract
	values = _collect_values(
		contract_source,
		leaf,
		definition,
		ledger,
		max_completions,
		validate_definition=False,
	)
	if not values:
		raise _Inconsistent(leaf, f"{leaf}: the contract domain has no values")
	return _LeafResolution(tuple(values), None)


def _validate_declaration(
	declaration: Optional[FiniteDomainSource],
	contract: EngineContract,
) -> None:
	if declaration is None:
		return
	if not isinstance(declaration, FiniteDomainSource):
		raise InvalidAnalysisInput("declaration must implement FiniteDomainSource")
	if not isinstance(declaration.strategy, DomainStrategy):
		raise InvalidAnalysisInput("declaration.strategy must be a DomainStrategy")
	if declaration.strategy not in (
		DomainStrategy.EXPLICIT_FINITE,
		DomainStrategy.EXPERIMENTAL_PRESET,
	):
		raise InvalidAnalysisInput("a declaration must be EXPLICIT_FINITE or EXPERIMENTAL_PRESET")
	if not isinstance(declaration.note, str):
		raise InvalidAnalysisInput("declaration.note must be a string")
	if declaration.strategy is DomainStrategy.EXPERIMENTAL_PRESET and not declaration.note.strip():
		raise InvalidAnalysisInput("an experimental preset needs a provenance note")
	if declaration.engine_id is not None:
		if not isinstance(declaration.engine_id, str) or not declaration.engine_id:
			raise InvalidAnalysisInput("declaration.engine_id must be a non-empty string or None")
		if declaration.engine_id != contract.engine_id:
			raise InvalidAnalysisInput(
				f"declaration is for engine {declaration.engine_id!r}, not {contract.engine_id!r}"
			)
	if not isinstance(declaration.leaves, tuple) or not declaration.leaves:
		raise InvalidAnalysisInput("declaration.leaves must be a non-empty tuple")
	contract_leaves = {binding.definition.key for binding in contract.bindings}
	for leaf in declaration.leaves:
		if not isinstance(leaf, str) or not leaf:
			raise InvalidAnalysisInput("declaration leaves must be non-empty strings")
		if leaf not in contract_leaves:
			raise InvalidAnalysisInput(
				f"declaration names leaf {leaf!r}, which engine {contract.engine_id!r} "
				f"does not bind"
			)
	if not isinstance(declaration.order_sensitive, frozenset):
		raise InvalidAnalysisInput("declaration.order_sensitive must be a frozenset")
	for leaf in declaration.order_sensitive:
		if leaf not in declaration.leaves:
			raise InvalidAnalysisInput(
				f"declaration.order_sensitive names undeclared leaf {leaf!r}"
			)
	if not callable(declaration.values_for) or not callable(declaration.size_for):
		raise InvalidAnalysisInput("declaration must implement values_for and size_for")


def _order_sensitive(
	contract: EngineContract, declaration: Optional[FiniteDomainSource]
) -> FrozenSet[str]:
	"""Return every list-typed leaf, plus any declaration addendum.

	The production analysis does not assume that permuting a list value is
	verdict-preserving, even where a research experiment observed invariance.
	The Care float-accumulation counterexample is therefore always honoured.
	"""
	leaves = {
		binding.definition.key
		for binding in contract.bindings
		if isinstance(binding.definition.value_type, ListType)
	}
	if declaration is not None:
		leaves.update(declaration.order_sensitive)
	return frozenset(leaves)


def _domain_provenance(
	declaration: Optional[FiniteDomainSource],
	domain_leaves: Tuple[str, ...],
) -> Tuple[DomainStrategy, str]:
	if declaration is None:
		return (
			DomainStrategy.CONTRACT_DOMAIN,
			"contract domain: Boolean/enum values filtered by each premise "
			"definition; finite definition value sets and constrained-assessment "
			"value sets; exact assessments are singletons; no research slice",
		)
	note = declaration.note.strip() or "explicit finite declaration"
	declared = set(declaration.leaves)
	if set(domain_leaves) - declared:
		note += (
			" Leaves not named by the declaration use the finite contract domain where one exists."
		)
	return declaration.strategy, note


def _premise_validator(contract: EngineContract) -> PremiseValueValidator:
	definitions = {binding.definition.key: binding.definition for binding in contract.bindings}
	return PremiseValueValidator(definitions)


def build_engine_analysis(
	registration: EngineRegistration,
	action: str,
	case: AssessedCase,
	*,
	declaration: Optional[FiniteDomainSource] = None,
	ledger: Optional[BudgetLedger] = None,
) -> EngineAnalysis:
	"""Resolve one engine's finite analysis from an assessed case.

	``action`` is passed unchanged to the authoritative ``evaluate_case`` method,
	matching the shipped runner's use of the case label as the action. The same
	``ledger`` is used for declaration resolution, domain/constraint construction,
	and (if the caller passes it to ``EngineAnalysis.run_scan``) validation and
	evaluation.

	Invalid declarations, contract conflicts, and values outside the 0.7 value
	contract raise :class:`InvalidAnalysisInput` (or the specific philosophy
	exception). A valid assessment that cannot be analysed over a finite domain
	returns ``UNSUPPORTED``; a valid but empty intersection returns
	``INCONSISTENT``. Resource caps raise
	:class:`~morals.computation.budget.BudgetExhausted`; construction stops before
	the charged work. An engine evaluation failure during a later scan is a
	``Verdict.failure``, not a construction error.
	"""
	if not isinstance(registration, EngineRegistration):
		raise TypeError("registration must be an EngineRegistration")
	if not isinstance(action, str):
		raise TypeError("action must be a string")
	if not isinstance(case, AssessedCase):
		raise TypeError("case must be an AssessedCase")
	if declaration is not None and not isinstance(declaration, FiniteDomainSource):
		raise TypeError("declaration must implement FiniteDomainSource")
	if ledger is not None and not isinstance(ledger, BudgetLedger):
		raise TypeError("ledger must be a BudgetLedger or None")
	contract = registration.contract
	if contract.premise_type is None:
		leaf = contract.bindings[0].definition.key
		return EngineAnalysis(
			contract=contract,
			action=action,
			status=EngineAnalysisStatus.UNSUPPORTED,
			budget_usage=BudgetUsage(),
			reason=(
				f"{leaf}: the engine contract does not declare a typed premise view; "
				f"analysis requires evaluate_case with one"
			),
			leaf=leaf,
			remedy="use a contract that declares a premise_type, or extend the adapter",
		)
	case.validate_contract(contract)
	_validate_declaration(declaration, contract)
	actual_ledger = ledger if ledger is not None else BudgetLedger()
	max_completions = actual_ledger.budget.max_completions
	domain_values: dict[str, Tuple[object, ...]] = {}
	constraint_values: dict[str, Tuple[object, ...]] = {}
	product = 1
	leaves: list[str] = []

	for binding in contract.bindings:
		leaf = binding.definition.key
		definition = binding.definition
		assessment = case.entry(leaf)
		declared = declaration if declaration is not None and leaf in declaration.leaves else None
		leaves.append(leaf)
		early = _early_size(assessment, definition, declared, leaf)
		if early is not None and max_completions is not None:
			planned = product * early
			if planned > max_completions:
				_raise_completions(actual_ledger, planned)
		try:
			resolution = _resolve_leaf(
				leaf,
				definition,
				assessment,
				declared,
				actual_ledger,
				max_completions,
			)
		except _Unsupported as stop:
			return EngineAnalysis(
				contract=contract,
				action=action,
				status=EngineAnalysisStatus.UNSUPPORTED,
				budget_usage=actual_ledger.usage(),
				reason=stop.reason,
				leaf=stop.leaf,
				remedy=stop.remedy,
			)
		except _Inconsistent as stop:
			return EngineAnalysis(
				contract=contract,
				action=action,
				status=EngineAnalysisStatus.INCONSISTENT,
				budget_usage=actual_ledger.usage(),
				reason=stop.reason,
				leaf=stop.leaf,
			)
		domain_values[leaf] = resolution.domain_values
		if resolution.constraint_values is not None:
			constraint_values[leaf] = resolution.constraint_values
		scan_leaf_count = (
			len(resolution.constraint_values)
			if resolution.constraint_values is not None
			else len(resolution.domain_values)
		)
		product *= scan_leaf_count
		if max_completions is not None and product > max_completions:
			_raise_completions(actual_ledger, product)

	strategy, note = _domain_provenance(declaration, tuple(leaves))
	order_sensitive = _order_sensitive(contract, declaration)
	try:
		domain = DeclaredDomain.build(
			domain_values,
			strategy=strategy,
			note=note,
			order_sensitive=order_sensitive,
			ledger=actual_ledger,
		)
		constraint = Constraint.build(constraint_values, ledger=actual_ledger)
	except UnsupportedValue as error:
		raise InvalidAnalysisInput(str(error)) from error
	classifier = EngineClassifier(
		contract=contract,
		engine=registration.engine_factory(),
		action=action,
	)
	return EngineAnalysis(
		contract=contract,
		action=action,
		status=EngineAnalysisStatus.SUPPORTED,
		budget_usage=actual_ledger.usage(),
		domain=domain,
		constraint=constraint,
		classifier=classifier,
		validator=_premise_validator(contract),
	)


__all__ = [
	"EngineAnalysis",
	"EngineAnalysisNotSupported",
	"EngineAnalysisStatus",
	"EngineClassifier",
	"InvalidAnalysisInput",
	"PremiseValueValidator",
	"build_engine_analysis",
]
