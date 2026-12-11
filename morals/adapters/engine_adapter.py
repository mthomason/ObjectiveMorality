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

**Accounting.** Every sub-operation shares one ``BudgetLedger``, and the result
retains it: ``EngineAnalysis.run_scan()`` and ``run_relevance()`` with no
arguments continue on the construction ledger, so cumulative accounting is the
default. Passing a new ledger or budget is an explicit separate operation. A finite source is never
advanced before the ledger permits it: one ``validations`` unit is charged before
``values_for`` and before every iterator pull. A known cardinality costs exactly
that many pull charges; an unknown cardinality also pays for the final
``StopIteration`` observation. Affordability guards use the ledger's remaining
budget and ``refuse`` without recording a charge; the scan, or a relevance
operation, later charges the actual admissible product (relevance charges it once
per operation, not once per target). A declaration candidate is frozen and
validated before filtering, and duplicate values are rejected. Exact-in-declaration
membership validates the whole declaration, so a malformed suffix cannot hide
behind the exact singleton. No research preset is materialised before the budget
allows it.

**Determination and background domains.** ``EngineAnalysis.domain`` is the
determination domain (singleton for an exact assessment). It is not the
background domain for M4 constraint removal; the module README records the
mathematical separation and the proposed M4 interface.

**Canonical equivalence at the engine boundary.** The classifier consumes the
computation layer's frozen values, so list type is tuple, mappings are read-only,
and exact types are preserved. This module does not claim that an arbitrary
classifier respects those canonical equivalences. The specific engine classifier
is tested for the real rule's behaviour: every list-typed leaf is conservatively
marked order-sensitive, and the Ethics of Care float-accumulation counterexample
is a regression.
"""

from __future__ import annotations

import hashlib
from collections.abc import Hashable
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Any, Callable, FrozenSet, Iterator, Mapping, Optional, Tuple

from ..computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	Constraint,
	DeclaredDomain,
	DomainStrategy,
	Eligibility,
	RelevanceReport,
	ResourceBudget,
	Scan,
	SymbolicConstraint,
	ThresholdProof,
	UnsupportedSymbolicOperation,
	UnsupportedValue,
	Verdict,
	freeze_value,
	prove_threshold,
	relevance,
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
from ..philosophy.registry import EngineRegistration, default_engine_registrations
from .analysis_revision import analysis_revision
from .declared_domains import FiniteDomainSource
from .symbolic_manifest import ManifestStatus, SymbolicManifest, resolve_manifest


class InvalidAnalysisInput(ValueError):
	"""An analysis input is malformed or inconsistent with the engine contract."""


class EngineAnalysisNotSupported(ValueError):
	"""A scan was requested for an analysis that is not supported."""


class InvalidSymbolicInput(ValueError):
	"""A symbolic proof input or registration is malformed or not audited."""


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


@dataclass(frozen=True)
class AnalysisInputBinding:
	"""A private fingerprint of the inputs one EngineAnalysis was built from.

	Explanation resolution compares a freshly computed binding with this record so
	case, declaration, contract, and action inputs cannot be silently mixed. The
	declaration fingerprint is computed from frozen values with the shared ledger,
	not supplied by the caller.
	"""

	action: str
	contract_fingerprint: str
	case_fingerprint: str
	declaration_fingerprint: Optional[str] = None
	declaration_values: Optional[Mapping[str, Tuple[object, ...]]] = None

	def __post_init__(self) -> None:
		if self.declaration_values is not None:
			if not isinstance(self.declaration_values, Mapping):
				raise TypeError("declaration_values must be a mapping or None")
			copied: dict[str, Tuple[object, ...]] = {}
			for leaf, values in self.declaration_values.items():
				if not isinstance(leaf, str) or not leaf or not isinstance(values, tuple):
					raise TypeError("declaration_values must map leaves to tuples")
				copied[leaf] = tuple(values)
			object.__setattr__(self, "declaration_values", MappingProxyType(copied))


@dataclass(frozen=True, eq=False)
class EngineAnalysis:
	"""The resolved finite analysis for one engine, or the reason it is unavailable.

	For ``SUPPORTED``, ``domain``, ``constraint``, ``classifier``, and
	``validator`` are present. For ``UNSUPPORTED`` or ``INCONSISTENT`` they are
	absent, and ``reason``, ``leaf``, and (for unsupported) ``remedy`` explain the
	result.

	``domain`` is the **determination domain**: the assessment-resolved domain
	used for the scan. It is a singleton for an exact assessment and may be an
	assessment ``ValueSet`` for an otherwise infinite type. It is not
	automatically the background domain for constraint-removal reasoning; see
	``run_scan``/``run_relevance`` and the M4 note in the module README.

	``budget_usage`` is a snapshot taken when construction finished. The analysis
	retains the construction ledger; ``run_scan()`` and ``run_relevance()`` with no
	arguments continue on that same ledger, so construction, validation, and
	evaluation are cumulative by default. Passing a new ``ledger`` or a ``budget``
	is an explicit separate operation.
	"""

	contract: EngineContract
	action: str
	status: EngineAnalysisStatus
	budget_usage: BudgetUsage
	_ledger: BudgetLedger = field(repr=False, compare=False)
	_input_binding: Optional[AnalysisInputBinding] = field(default=None, repr=False, compare=False)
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
		if not isinstance(self._ledger, BudgetLedger):
			raise TypeError("the analysis must retain its BudgetLedger")
		if self._input_binding is not None and not isinstance(
			self._input_binding, AnalysisInputBinding
		):
			raise TypeError("_input_binding must be an AnalysisInputBinding or None")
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

	@property
	def operation_ledger(self) -> BudgetLedger:
		"""Return the cumulative ledger retained by this analysis."""
		return self._ledger

	@property
	def current_budget_usage(self) -> BudgetUsage:
		"""Return the retained ledger's current usage, including later scans."""
		return self._ledger.usage()

	def run_scan(
		self,
		*,
		ledger: Optional[BudgetLedger] = None,
		budget: Optional[ResourceBudget] = None,
	) -> Scan:
		"""Scan the supported domain with the premise-backed validator.

		Cumulative accounting is the default: with neither argument, the scan
		continues on the ledger that built this analysis. Pass a new ``ledger`` or
		a ``budget`` only for an intentionally separate operation; that explicitly
		excludes construction charges. A terminated retained ledger fails before
		the scan begins.
		"""
		if self.status is not EngineAnalysisStatus.SUPPORTED:
			raise EngineAnalysisNotSupported(
				f"{self.engine_id}: {self.status.value}; {self.reason}"
			)
		if ledger is not None and budget is not None:
			raise ValueError("pass a ledger or a budget, not both")
		domain = self.domain
		constraint = self.constraint
		classifier = self.classifier
		validator = self.validator
		if (
			domain is None or constraint is None or classifier is None or validator is None
		):  # Defensive; __post_init__ checks.
			raise EngineAnalysisNotSupported(f"{self.engine_id}: incomplete analysis record")
		selected_ledger = ledger
		if ledger is None and budget is None:
			selected_ledger = self._ledger
		if selected_ledger is not None:
			selected_ledger.ensure_active()
		return scan(
			classifier,
			constraint,
			domain,
			ledger=selected_ledger,
			budget=budget,
			validator=validator,
		)

	def run_relevance(
		self,
		*,
		ledger: Optional[BudgetLedger] = None,
		budget: Optional[ResourceBudget] = None,
	) -> RelevanceReport:
		"""Return conditional relevance over this analysis's unresolved leaves.

		Cumulative accounting is the default, exactly as for ``run_scan``: with
		neither argument this continues on the construction ledger and charges the
		admissible product once as a hard ``completions`` guard. A new ledger or
		budget is an explicit separate operation.
		"""
		if self.status is not EngineAnalysisStatus.SUPPORTED:
			raise EngineAnalysisNotSupported(
				f"{self.engine_id}: {self.status.value}; {self.reason}"
			)
		if ledger is not None and budget is not None:
			raise ValueError("pass a ledger or a budget, not both")
		domain = self.domain
		constraint = self.constraint
		classifier = self.classifier
		validator = self.validator
		if (
			domain is None or constraint is None or classifier is None or validator is None
		):  # Defensive; __post_init__ checks.
			raise EngineAnalysisNotSupported(f"{self.engine_id}: incomplete analysis record")
		selected_ledger = ledger
		if ledger is None and budget is None:
			selected_ledger = self._ledger
		if selected_ledger is not None:
			selected_ledger.ensure_active()
		return relevance(
			classifier,
			constraint,
			domain,
			ledger=selected_ledger,
			budget=budget,
			validator=validator,
		)


@dataclass(frozen=True)
class _LeafResolution:
	domain_values: Tuple[object, ...]
	constraint_values: Optional[Tuple[object, ...]]
	declaration_values: Optional[Tuple[object, ...]] = None


@dataclass(frozen=True)
class _FiniteSource:
	"""A finite value source that is invoked only through the budget.

	``factory`` is called after the first source-consumption charge, so a
	caller-supplied ``values_for`` cannot run before the ledger permits it.
	``size`` is the declared cardinality when it is O(1) metadata; ``None`` means
	the adapter must pull until ``StopIteration``. A known size is trusted: the
	adapter consumes exactly that many values and does not perform an extra
	end-of-iteration pull. A source that declares more values than it yields is
	rejected; a source that yields a surplus is outside the declared contract.
	"""

	factory: Callable[[], Iterator[object]]
	size: Optional[int]
	label: str
	declaration: bool = False


def _literal_finite_source(
	values: Tuple[object, ...],
	label: str,
	*,
	declaration: bool = False,
) -> _FiniteSource:
	return _FiniteSource(lambda: iter(values), len(values), label, declaration)


def _finite_contract_source(definition: PremiseDefinition) -> Optional[_FiniteSource]:
	"""Return the definition's finite contract source, or None.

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
		return _literal_finite_source(constraint.values, "definition domain value set")
	if isinstance(value_type, BooleanType):
		return _literal_finite_source((False, True), "contract domain")
	if isinstance(value_type, EnumType):
		return _literal_finite_source(tuple(value_type.enum_type), "contract domain")
	return None


def _declaration_source(declaration: FiniteDomainSource, leaf: str) -> _FiniteSource:
	size = _declaration_size(declaration, leaf)
	return _FiniteSource(
		lambda: declaration.values_for(leaf),
		size,
		"declared finite domain",
		True,
	)


def _consume_source(source: _FiniteSource, ledger: BudgetLedger, leaf: str) -> Iterator[object]:
	"""Yield a finite source's values, charging before each pull attempt.

	A known cardinality costs exactly ``size`` source-consumption charges and does
	not perform a final end-of-iteration pull. An unknown cardinality charges one
	unit before every ``next`` attempt, including the final attempt that observes
	``StopIteration``; it therefore costs one more unit than the number of values
	yielded. Every charge happens before the source factory or iterator is
	invoked, and an already-terminated ledger fails before either.
	"""
	ledger.ensure_active()
	size = source.size
	if size is not None and size == 0:
		return
	if size is not None:
		ledger.charge(BudgetPool.VALIDATIONS)
		iterator = iter(source.factory())
		for index in range(size):
			if index > 0:
				ledger.charge(BudgetPool.VALIDATIONS)
			try:
				value = next(iterator)
			except StopIteration:
				raise InvalidAnalysisInput(
					f"{leaf}: finite source declared {size} values but yielded fewer"
				) from None
			yield value
		return
	ledger.charge(BudgetPool.VALIDATIONS)
	iterator = iter(source.factory())
	while True:
		try:
			value = next(iterator)
		except StopIteration:
			return
		yield value
		ledger.charge(BudgetPool.VALIDATIONS)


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


def _refuse_completions(ledger: BudgetLedger, amount: int) -> None:
	"""Terminate because a planned enumeration product cannot fit."""
	ledger.refuse(BudgetPool.COMPLETIONS, amount)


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


def _record_unique(
	seen: set[Hashable],
	value: object,
	leaf: str,
	label: str,
) -> None:
	key = value_key(value)
	if key in seen:
		raise InvalidAnalysisInput(f"{leaf}: duplicate value {value!r} in the {label}")
	seen.add(key)


def _collect_values(
	source: _FiniteSource,
	leaf: str,
	definition: PremiseDefinition,
	ledger: BudgetLedger,
	*,
	validate_definition: bool,
	require_affordable_completions: bool = True,
) -> list[object]:
	values: list[object] = []
	seen: set[Hashable] = set()
	for candidate in _consume_source(source, ledger, leaf):
		frozen = _freeze_candidate(
			candidate,
			leaf,
			definition,
			ledger,
			validate_definition=validate_definition,
		)
		if not _definition_allows(definition, frozen):
			continue
		_record_unique(seen, frozen, leaf, source.label)
		values.append(frozen)
		if require_affordable_completions:
			remaining = ledger.remaining(BudgetPool.COMPLETIONS)
			if remaining is not None and len(values) > remaining:
				_refuse_completions(ledger, len(values))
	return values


def _collect_constrained(
	source: _FiniteSource,
	constraint: PremiseConstraint,
	leaf: str,
	definition: PremiseDefinition,
	ledger: BudgetLedger,
	*,
	validate_definition: bool,
	require_affordable_completions: bool = True,
) -> Tuple[list[object], list[object]]:
	"""Return (all source values, allowed values) from one charged pass."""
	all_values: list[object] = []
	allowed: list[object] = []
	seen: set[Hashable] = set()
	for candidate in _consume_source(source, ledger, leaf):
		frozen = _freeze_candidate(
			candidate,
			leaf,
			definition,
			ledger,
			validate_definition=validate_definition,
		)
		if not _definition_allows(definition, frozen):
			continue
		_record_unique(seen, frozen, leaf, source.label)
		all_values.append(frozen)
		if constraint.allows(frozen):
			allowed.append(frozen)
			if require_affordable_completions:
				remaining = ledger.remaining(BudgetPool.COMPLETIONS)
				if remaining is not None and len(allowed) > remaining:
					_refuse_completions(ledger, len(allowed))
	if source.declaration and not all_values:
		raise InvalidAnalysisInput(f"{leaf}: the declared finite domain has no values")
	return all_values, allowed


def _declaration_accepts_exact(
	exact: object,
	source: _FiniteSource,
	leaf: str,
	definition: PremiseDefinition,
	ledger: BudgetLedger,
) -> Tuple[bool, Tuple[object, ...]]:
	"""Validate the whole declaration and report whether it contains ``exact``.

	Every value is frozen and validated against the real definition, and duplicate
	values are rejected. A malformed value after a match is therefore still
	reported; the exact singleton cannot hide it. The source is streamed, not
	materialised.
	"""
	target = value_key(exact)
	seen: set[Hashable] = set()
	count = 0
	found = False
	collected: list[object] = []
	for candidate in _consume_source(source, ledger, leaf):
		frozen = _freeze_candidate(
			candidate,
			leaf,
			definition,
			ledger,
			validate_definition=True,
		)
		key = value_key(frozen)
		if key in seen:
			raise InvalidAnalysisInput(f"{leaf}: duplicate value {frozen!r} in the {source.label}")
		seen.add(key)
		collected.append(frozen)
		if key == target:
			found = True
		count += 1
	if count == 0:
		raise InvalidAnalysisInput(f"{leaf}: the declared finite domain has no values")
	return found, tuple(collected)


def _constrained_source(
	assessment: Assessment,
	definition: PremiseDefinition,
	declaration: Optional[FiniteDomainSource],
	leaf: str,
) -> Optional[_FiniteSource]:
	"""Return a finite constrained source, or None."""
	if declaration is not None:
		return _declaration_source(declaration, leaf)
	finite_contract = _finite_contract_source(definition)
	if finite_contract is not None:
		return finite_contract
	constraint = assessment.constraint
	if isinstance(constraint, ValueSet) and isinstance(
		definition.value_type, (IntegerType, TextType)
	):
		return _literal_finite_source(constraint.values, "assessment value set")
	return None


def _resolve_leaf(
	leaf: str,
	definition: PremiseDefinition,
	assessment: Optional[Assessment],
	declaration: Optional[FiniteDomainSource],
	ledger: BudgetLedger,
	*,
	require_affordable_completions: bool = True,
) -> _LeafResolution:
	"""Resolve one leaf's domain and assessment constraint, or raise control flow."""
	ledger.ensure_active()
	if assessment is not None and assessment.kind is AssessmentKind.INAPPLICABLE:
		raise _Unsupported(
			leaf,
			f"{leaf}: INAPPLICABLE assessment ({assessment.reason}); sufficiency "
			f"semantics are not established for an inapplicable premise",
			"this premise is deliberately inapplicable, so do not invent a value. "
			"The finite analysis lies outside this premise's scope; consult the "
			"engine's interpretation or analyze a case where the premise applies",
		)
	if assessment is not None and assessment.kind is AssessmentKind.EXACT:
		exact = _freeze_candidate(
			assessment.value,
			leaf,
			definition,
			ledger,
			validate_definition=False,
		)
		if declaration is not None:
			declared_source = _declaration_source(declaration, leaf)
			found, declared_values = _declaration_accepts_exact(
				exact, declared_source, leaf, definition, ledger
			)
			if not found:
				raise _Unsupported(
					leaf,
					f"{leaf}: exact value is outside the declared finite domain",
					"include the exact value in the declared finite domain, or remove the "
					"declaration for this leaf",
				)
			return _LeafResolution((exact,), (exact,), declared_values)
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
		all_values, allowed = _collect_constrained(
			constrained_source,
			constraint,
			leaf,
			definition,
			ledger,
			validate_definition=declaration is not None,
			require_affordable_completions=require_affordable_completions,
		)
		if not allowed:
			raise _Inconsistent(
				leaf,
				f"{leaf}: the constrained assessment admits no value of the "
				f"{constrained_source.label}",
			)
		declaration_values = (
			tuple(all_values) if declaration is not None and leaf in declaration.leaves else None
		)
		return _LeafResolution(tuple(all_values), tuple(allowed), declaration_values)

	# Absent assessment.
	if declaration is not None:
		declared_source = _declaration_source(declaration, leaf)
		values = _collect_values(
			declared_source,
			leaf,
			definition,
			ledger,
			validate_definition=True,
			require_affordable_completions=require_affordable_completions,
		)
		if not values:
			raise InvalidAnalysisInput(f"{leaf}: the declared finite domain has no values")
		return _LeafResolution(tuple(values), None, tuple(values))

	finite_contract = _finite_contract_source(definition)
	if finite_contract is None:
		raise _Unsupported(
			leaf,
			f"{leaf}: the premise is absent and the "
			f"{_value_type_name(definition.value_type)} contract domain has no "
			f"enumerated finite domain in M2",
			_declaration_hint(leaf, definition.value_type),
		)
	values = _collect_values(
		finite_contract,
		leaf,
		definition,
		ledger,
		validate_definition=False,
		require_affordable_completions=require_affordable_completions,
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


def _fingerprint(parts: object) -> str:
	return hashlib.sha256(repr(parts).encode("utf-8")).hexdigest()


def _case_binding_fingerprint(case: AssessedCase) -> str:
	entries: list[object] = []
	for key in sorted(case.entries):
		assessment = case.entries[key]
		if assessment.kind is AssessmentKind.EXACT:
			payload: object = ("exact", value_key(assessment.value), assessment.source.value)
		elif assessment.kind is AssessmentKind.CONSTRAINED:
			assert assessment.constraint is not None
			payload = ("constrained", assessment.constraint.signature(), assessment.source.value)
		else:
			payload = ("inapplicable", assessment.reason, assessment.source.value)
		entries.append((key, payload))
	definitions = tuple(
		(key, case.definitions[key].compatibility_signature()) for key in sorted(case.definitions)
	)
	return _fingerprint((tuple(entries), definitions))


def _contract_binding_fingerprint(contract: EngineContract) -> str:
	bindings = tuple(
		(
			binding.field_name,
			binding.definition.key,
			binding.definition.compatibility_signature(),
			binding.definition.semantic_signature(),
			binding.interpretation,
		)
		for binding in contract.bindings
	)
	return _fingerprint(
		(
			contract.engine_id,
			contract.version,
			bindings,
			contract.verdict_type.__name__,
			None if contract.premise_type is None else contract.premise_type.__name__,
		)
	)


def _declaration_binding_fingerprint(
	declaration: Optional[FiniteDomainSource],
	contract: EngineContract,
	ledger: BudgetLedger,
) -> Optional[str]:
	if declaration is None:
		return None
	definitions = {binding.definition.key: binding.definition for binding in contract.bindings}
	parts: list[object] = [
		declaration.engine_id,
		declaration.strategy.value,
		declaration.note,
		tuple(sorted(declaration.order_sensitive)),
		declaration.leaves,
	]
	for leaf in declaration.leaves:
		definition = definitions.get(leaf)
		if definition is None:
			raise InvalidAnalysisInput(f"{leaf}: the declaration names an unknown premise")
		source = _declaration_source(declaration, leaf)
		values: list[Hashable] = []
		for candidate in _consume_source(source, ledger, leaf):
			frozen = _freeze_candidate(
				candidate,
				leaf,
				definition,
				ledger,
				validate_definition=True,
			)
			values.append(value_key(frozen))
		parts.append((leaf, tuple(values)))
	return _fingerprint(tuple(parts))


def _declaration_snapshot_fingerprint(
	declaration: Optional[FiniteDomainSource],
	snapshot: Mapping[str, Tuple[object, ...]],
) -> Optional[str]:
	if declaration is None:
		return None
	parts: list[object] = [
		declaration.engine_id,
		declaration.strategy.value,
		declaration.note,
		tuple(sorted(declaration.order_sensitive)),
		declaration.leaves,
	]
	for leaf in declaration.leaves:
		if leaf not in snapshot:
			raise InvalidAnalysisInput(f"{leaf}: the declaration snapshot is missing a leaf")
		parts.append((leaf, tuple(value_key(value) for value in snapshot[leaf])))
	return _fingerprint(tuple(parts))


def build_engine_analysis(
	registration: EngineRegistration,
	action: str,
	case: AssessedCase,
	*,
	declaration: Optional[FiniteDomainSource] = None,
	ledger: Optional[BudgetLedger] = None,
	bind_explanations: bool = False,
	require_affordable_completions: bool = True,
) -> EngineAnalysis:
	"""Resolve one engine's finite analysis from an assessed case.

	``action`` is passed unchanged to the authoritative ``evaluate_case`` method,
	matching the shipped runner's use of the case label as the action. The same
	``ledger`` is retained by the result; ``EngineAnalysis.run_scan()`` with no
	arguments continues on it, so construction, validation, and evaluation are
	cumulative by default. ``bind_explanations=True`` additionally records a private
	input fingerprint for the M4 explanation layer; the declaration fingerprint is
	computed from frozen values with the shared ledger, so it is not a caller-supplied
	claim. Ordinary determination callers should leave it false.

	``require_affordable_completions=False`` is the profile-resolution mode: it
	defers only the completion-product refusal until the caller has intersected
	the selected domains and can charge the actual common projections. Validation,
	freezing, source consumption, and every other operation remain charged to the
	same cumulative ledger. Ordinary single-engine analysis keeps the default
	``True`` and its early refusal.

	Invalid declarations, contract conflicts, and values outside the 0.7 value
	contract raise :class:`InvalidAnalysisInput` (or the specific philosophy
	exception). A valid assessment that cannot be analysed over a finite domain
	returns ``UNSUPPORTED``; a valid but empty intersection returns
	``INCONSISTENT``. Resource caps raise
	:class:`~morals.computation.budget.BudgetExhausted`; construction stops before
	the charged work. Affordability checks use the ledger's **remaining** budget,
	not only the configured maximum, and refuse without recording a charge. An
	engine evaluation failure during a later scan is a ``Verdict.failure``, not a
	construction error.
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
	if not isinstance(bind_explanations, bool):
		raise TypeError("bind_explanations must be a boolean")
	if not isinstance(require_affordable_completions, bool):
		raise TypeError("require_affordable_completions must be a boolean")
	actual_ledger = ledger if ledger is not None else BudgetLedger()
	actual_ledger.ensure_active()
	contract = registration.contract
	if contract.premise_type is None:
		leaf = contract.bindings[0].definition.key
		return EngineAnalysis(
			contract=contract,
			action=action,
			status=EngineAnalysisStatus.UNSUPPORTED,
			budget_usage=actual_ledger.usage(),
			_ledger=actual_ledger,
			reason=(
				f"{leaf}: the engine contract does not declare a typed premise view; "
				f"analysis requires evaluate_case with one"
			),
			leaf=leaf,
			remedy="use a contract that declares a premise_type, or extend the adapter",
		)
	case.validate_contract(contract)
	_validate_declaration(declaration, contract)
	domain_values: dict[str, Tuple[object, ...]] = {}
	constraint_values: dict[str, Tuple[object, ...]] = {}
	declaration_snapshot: dict[str, Tuple[object, ...]] = {}
	product = 1
	leaves: list[str] = []

	for binding in contract.bindings:
		actual_ledger.ensure_active()
		leaf = binding.definition.key
		definition = binding.definition
		assessment = case.entry(leaf)
		declared = declaration if declaration is not None and leaf in declaration.leaves else None
		leaves.append(leaf)
		early = _early_size(assessment, definition, declared, leaf)
		remaining = actual_ledger.remaining(BudgetPool.COMPLETIONS)
		if require_affordable_completions and early is not None and remaining is not None:
			planned = product * early
			if planned > remaining:
				_refuse_completions(actual_ledger, planned)
		try:
			resolution = _resolve_leaf(
				leaf,
				definition,
				assessment,
				declared,
				actual_ledger,
				require_affordable_completions=require_affordable_completions,
			)
		except _Unsupported as stop:
			return EngineAnalysis(
				contract=contract,
				action=action,
				status=EngineAnalysisStatus.UNSUPPORTED,
				budget_usage=actual_ledger.usage(),
				_ledger=actual_ledger,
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
				_ledger=actual_ledger,
				reason=stop.reason,
				leaf=stop.leaf,
			)
		domain_values[leaf] = resolution.domain_values
		if resolution.declaration_values is not None:
			declaration_snapshot[leaf] = resolution.declaration_values
		if resolution.constraint_values is not None:
			constraint_values[leaf] = resolution.constraint_values
		scan_leaf_count = (
			len(resolution.constraint_values)
			if resolution.constraint_values is not None
			else len(resolution.domain_values)
		)
		product *= scan_leaf_count
		remaining = actual_ledger.remaining(BudgetPool.COMPLETIONS)
		if require_affordable_completions and remaining is not None and product > remaining:
			_refuse_completions(actual_ledger, product)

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
	input_binding: Optional[AnalysisInputBinding] = None
	if bind_explanations:
		input_binding = AnalysisInputBinding(
			action=action,
			contract_fingerprint=_contract_binding_fingerprint(contract),
			case_fingerprint=_case_binding_fingerprint(case),
			declaration_fingerprint=_declaration_snapshot_fingerprint(
				declaration, declaration_snapshot
			),
			declaration_values=declaration_snapshot or None,
		)
	return EngineAnalysis(
		contract=contract,
		action=action,
		status=EngineAnalysisStatus.SUPPORTED,
		budget_usage=actual_ledger.usage(),
		_ledger=actual_ledger,
		_input_binding=input_binding,
		domain=domain,
		constraint=constraint,
		classifier=classifier,
		validator=_premise_validator(contract),
	)


@dataclass(frozen=True, eq=False)
class EngineSymbolicRunner:
	"""The audited adapter bridge for one engine's symbolic proof.

	This record is built by :func:`build_symbolic_runner` from the canonical
	registration. It constructs the same typed premise view the shipped adapter
	uses and calls the real ``evaluate_case``. Symbolic fork and unsupported
	control flow propagate to the computation executor; an unexpected engine
	exception is converted there to an unsupported result, never a failure verdict.

	Constructing this record directly does not authenticate the engine. Audited
	claims must go through :func:`prove_engine_threshold`, which resolves the
	canonical registration internally, or through :func:`build_symbolic_runner`,
	which enforces the canonical registration and engine class identity.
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
		if self.engine.contract is not self.contract:
			raise ValueError("the engine's declared contract must match the audited contract")

	@property
	def engine_id(self) -> str:
		return self.contract.engine_id

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(binding.definition.key for binding in self.contract.bindings)

	def evaluate(self, assignment: Mapping[str, object]) -> Verdict:
		fields: dict[str, object] = {}
		for binding in self.contract.bindings:
			fields[binding.field_name] = assignment[binding.definition.key]
		premise_type = self.contract.premise_type
		if premise_type is None:  # Defensive; __post_init__ checks.
			raise UnsupportedSymbolicOperation("the contract does not declare a premise view")
		view = premise_type(**fields)
		result = self.engine.evaluate_case(self.action, view)
		if not isinstance(result, self.contract.verdict_type):
			actual = "None" if result is None else type(result).__name__
			raise UnsupportedSymbolicOperation(
				f"Engine {self.contract.display_name!r} returned {actual}; expected a "
				f"{self.contract.verdict_type.__name__} verdict"
			)
		return Verdict.verdict(result.name)


@dataclass(frozen=True)
class SymbolicEligibilityResolution:
	"""The adapter's conversion from a manifest to computation eligibility."""

	status: ManifestStatus
	engine_id: str
	current_engine_revision: str
	audited_engine_revision: Optional[str]
	eligibility: Optional[Eligibility]
	manifest: Optional[SymbolicManifest]
	reason: Optional[str]
	remedy: Optional[str]

	def __post_init__(self) -> None:
		if not isinstance(self.status, ManifestStatus):
			raise TypeError("status must be a ManifestStatus")
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise ValueError("engine_id must be a non-empty string")
		if self.eligibility is not None and not isinstance(self.eligibility, Eligibility):
			raise TypeError("eligibility must be an Eligibility or None")
		if self.manifest is not None and not isinstance(self.manifest, SymbolicManifest):
			raise TypeError("manifest must be a SymbolicManifest or None")
		if self.status is ManifestStatus.ELIGIBLE:
			if self.eligibility is None or self.manifest is None:
				raise ValueError("an eligible resolution needs eligibility and a manifest")
			if self.reason is not None or self.remedy is not None:
				raise ValueError("an eligible resolution carries no refusal")
		else:
			if self.eligibility is not None:
				raise ValueError("a refusal cannot carry eligibility")
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("a refusal needs a reason")
			if not isinstance(self.remedy, str) or not self.remedy:
				raise ValueError("a refusal needs a remedy")

	@property
	def eligible(self) -> bool:
		return self.status is ManifestStatus.ELIGIBLE


def _canonical_registration(engine_id: str) -> EngineRegistration:
	"""Return the trusted canonical registration for an engine id."""
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise InvalidSymbolicInput(f"no canonical engine registration for {engine_id!r}")


def _contract_finite_values(definition: PremiseDefinition) -> Optional[Tuple[object, ...]]:
	"""Return the definition's finite contract values, or None."""
	value_type = definition.value_type
	constraint = definition.domain_constraint
	if isinstance(constraint, ValueSet) and isinstance(
		value_type, (BooleanType, EnumType, IntegerType, TextType)
	):
		return tuple(constraint.values)
	if isinstance(value_type, BooleanType):
		return (False, True)
	if isinstance(value_type, EnumType):
		return tuple(value_type.enum_type)
	return None


def _manifest_contract_problem(
	manifest: SymbolicManifest, contract: EngineContract
) -> Optional[str]:
	"""Return a description of a manifest/contract disagreement, or None."""
	if manifest.engine_id != contract.engine_id:
		return (
			f"manifest engine {manifest.engine_id!r} does not match contract {contract.engine_id!r}"
		)
	definitions = {binding.definition.key: binding.definition for binding in contract.bindings}
	keys = set(definitions)
	symbolic = set(manifest.symbolic_leaves)
	finite = set(manifest.finite_leaves)
	if symbolic | finite != keys:
		return "manifest symbolic and finite leaves do not partition the contract bindings"
	if symbolic & finite:
		return "manifest leaves cannot be both symbolic and finite"
	for leaf in manifest.symbolic_leaves:
		definition = definitions[leaf]
		if not isinstance(definition.value_type, IntegerType):
			return f"{leaf}: a symbolic leaf must have an IntegerType contract definition"
		if _contract_finite_values(definition) is not None:
			return f"{leaf}: a symbolic leaf must not have a finite contract domain"
	for leaf in manifest.finite_leaves:
		definition = definitions[leaf]
		contract_values = _contract_finite_values(definition)
		if contract_values is None:
			return f"{leaf}: a finite leaf has no enumerated contract domain"
		declared = manifest.finite_domains[leaf]
		if tuple(value_key(value) for value in declared) != tuple(
			value_key(value) for value in contract_values
		):
			return f"{leaf}: manifest finite domain disagrees with the contract domain"
	return None


def build_symbolic_runner(
	registration: EngineRegistration,
	action: str,
) -> EngineSymbolicRunner:
	"""Build the audited runner from the trusted canonical registration.

	Only the exact canonical registration object is accepted. A custom factory,
	an alternative class, a subclass overriding ``evaluate_case``, or a custom
	registration claiming the canonical metadata is refused.

	The engine-revision pin identifies source files. It assumes a trusted
	installation whose package source does not change during the process; it is
	not authentication of arbitrary runtime callables.
	"""
	if not isinstance(registration, EngineRegistration):
		raise InvalidSymbolicInput("registration must be an EngineRegistration")
	if not isinstance(action, str):
		raise InvalidSymbolicInput("action must be a string")
	canonical = _canonical_registration(registration.contract.engine_id)
	if registration is not canonical:
		raise InvalidSymbolicInput(
			"only the canonical registered implementation is audited for symbolic proofs"
		)
	engine_type = canonical.engine_factory
	if not isinstance(engine_type, type) or not issubclass(engine_type, MoralEngine):
		raise InvalidSymbolicInput("the canonical registration must use an engine class")
	engine = engine_type()
	if type(engine) is not engine_type:
		raise InvalidSymbolicInput("the canonical factory produced an alternative class")
	if engine.contract is not canonical.contract:
		raise InvalidSymbolicInput("the engine instance does not use the canonical contract")
	if type(engine).evaluate_case is not engine_type.evaluate_case:
		raise InvalidSymbolicInput("the engine instance overrides evaluate_case")
	return EngineSymbolicRunner(
		contract=canonical.contract,
		engine=engine,
		action=action,
	)


def resolve_symbolic_eligibility(engine_id: str) -> SymbolicEligibilityResolution:
	"""Resolve the audited fragment for an engine, or explain the refusal."""
	if not isinstance(engine_id, str) or not engine_id:
		raise InvalidSymbolicInput("engine_id must be a non-empty string")
	resolution = resolve_manifest(engine_id)
	if not resolution.eligible or resolution.manifest is None:
		return SymbolicEligibilityResolution(
			status=resolution.status,
			engine_id=engine_id,
			current_engine_revision=resolution.current_engine_revision,
			audited_engine_revision=resolution.audited_engine_revision,
			eligibility=None,
			manifest=resolution.manifest,
			reason=resolution.reason,
			remedy=resolution.remedy,
		)
	manifest = resolution.manifest
	try:
		registration = _canonical_registration(engine_id)
	except InvalidSymbolicInput as error:
		return SymbolicEligibilityResolution(
			status=ManifestStatus.MANIFEST_MISMATCH,
			engine_id=engine_id,
			current_engine_revision=resolution.current_engine_revision,
			audited_engine_revision=resolution.audited_engine_revision,
			eligibility=None,
			manifest=manifest,
			reason=str(error),
			remedy="restore the canonical engine registration or re-audit the fragment",
		)
	problem = _manifest_contract_problem(manifest, registration.contract)
	if problem is not None:
		return SymbolicEligibilityResolution(
			status=ManifestStatus.MANIFEST_MISMATCH,
			engine_id=engine_id,
			current_engine_revision=resolution.current_engine_revision,
			audited_engine_revision=resolution.audited_engine_revision,
			eligibility=None,
			manifest=manifest,
			reason=problem,
			remedy="re-audit the manifest against the current contract",
		)
	eligibility = Eligibility(
		engine_id=manifest.engine_id,
		engine_revision=manifest.engine_revision,
		analysis_revision=analysis_revision(),
		fragment_id=manifest.fragment_id,
		fragment_version=manifest.fragment_version,
		manifest_version=manifest.manifest_version,
		manifest_digest=manifest.manifest_digest,
		symbolic_leaves=manifest.symbolic_leaves,
		finite_leaves=manifest.finite_leaves,
		finite_domains=manifest.finite_domains,
	)
	return SymbolicEligibilityResolution(
		status=ManifestStatus.ELIGIBLE,
		engine_id=engine_id,
		current_engine_revision=resolution.current_engine_revision,
		audited_engine_revision=resolution.audited_engine_revision,
		eligibility=eligibility,
		manifest=manifest,
		reason=None,
		remedy=None,
	)


def _symbolic_budget(
	ledger: Optional[BudgetLedger],
	budget: Optional[ResourceBudget],
) -> BudgetLedger:
	if ledger is not None and budget is not None:
		raise InvalidSymbolicInput("pass a ledger or a budget, not both")
	if ledger is not None:
		if not isinstance(ledger, BudgetLedger):
			raise InvalidSymbolicInput("ledger must be a BudgetLedger or None")
		return ledger
	if budget is not None and not isinstance(budget, ResourceBudget):
		raise InvalidSymbolicInput("budget must be a ResourceBudget or None")
	return BudgetLedger(budget)


def prove_engine_threshold(
	engine_id: str,
	action: str,
	target: str,
	*,
	assessment: Optional[SymbolicConstraint] = None,
	constraint: Optional[SymbolicConstraint] = None,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
) -> ThresholdProof:
	"""Prove a threshold claim with the audited built-in engine, or refuse honestly."""
	if not isinstance(engine_id, str) or not engine_id:
		raise InvalidSymbolicInput("engine_id must be a non-empty string")
	if not isinstance(action, str):
		raise InvalidSymbolicInput("action must be a string")
	if not isinstance(target, str) or not target:
		raise InvalidSymbolicInput("target must be a non-empty string")
	operation_ledger = _symbolic_budget(ledger, budget)
	operation_ledger.ensure_active()
	resolution = resolve_symbolic_eligibility(engine_id)
	if not resolution.eligible or resolution.eligibility is None:
		return ThresholdProof.unsupported_result(
			engine_id=engine_id,
			action=action,
			target=target,
			reason=resolution.reason or "the engine has no audited symbolic fragment",
			remedy=resolution.remedy or "use a finite analysis or audit the fragment",
			budget_usage=operation_ledger.usage(),
		)
	registration = _canonical_registration(engine_id)
	if target not in registration.contract.verdict_type.__members__:
		raise InvalidSymbolicInput(
			f"target {target!r} is not a member of {registration.contract.verdict_type.__name__}"
		)
	runner = build_symbolic_runner(registration, action)
	return prove_threshold(
		runner,
		resolution.eligibility,
		target,
		assessment=assessment,
		constraint=constraint,
		ledger=operation_ledger,
	)


__all__ = [
	"AnalysisInputBinding",
	"EngineAnalysis",
	"EngineAnalysisNotSupported",
	"EngineAnalysisStatus",
	"EngineClassifier",
	"EngineSymbolicRunner",
	"InvalidAnalysisInput",
	"InvalidSymbolicInput",
	"PremiseValueValidator",
	"SymbolicEligibilityResolution",
	"build_engine_analysis",
	"build_symbolic_runner",
	"prove_engine_threshold",
	"resolve_symbolic_eligibility",
]
