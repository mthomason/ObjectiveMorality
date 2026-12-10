#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Precomputed execution plans for complete-context evaluations.

The philosophical rules stay in the tradition files. This module only removes
repeated infrastructure work once a runner's selected profile is fixed:
projection paths, definition readers, view argument indexes, and the static
part of consistency-check scope are prepared once and reused.

A complete-context plan is used only when every selected contract reads the
built-in definitions and declares a typed premise view. The generic
``run_case`` path remains authoritative for partial assessments, custom
definitions, and legacy engines. Each evaluation still reads the current
context values and freezes collection-valued leaves, so a later context change
is observed by the next run.
"""

from dataclasses import dataclass
from functools import lru_cache
from operator import attrgetter, itemgetter
from typing import Any, Callable, Mapping, Optional, Sequence, cast

from .assessment import AssessedCase, AssessmentKind, PremiseCase
from .consistency import (
	DEFAULT_CONSISTENCY_CHECKS,
	ConsistencyCheck,
	ConsistencyNote,
	ConsistencyScope,
	SkippedCheck,
	run_consistency_checks,
)
from .contracts import (
	PREMISE_DEFINITIONS,
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	TextType,
)
from .engine import (
	EngineAssessment,
	EngineDecision,
	EngineResult,
	EngineVerdictError,
	MoralEngine,
	_result_fields,
)
from .premises import MoralContext
from .registry import DEFAULT_ENGINE_IDS, EngineRegistration

Reader = Callable[[MoralContext], Any]
ValueGetter = Callable[[tuple[Any, ...]], tuple[Any, ...]]


@dataclass(frozen=True)
class _CompleteStep:
	"""One selected engine and the precomputed way to build its view."""

	contract: EngineContract
	engine: MoralEngine[Any, Any]
	view_type: type
	getter: ValueGetter


@dataclass(frozen=True)
class _PlanSource:
	"""The exact premise values needed by the plan's consistency checks."""

	values: tuple[Any, ...]
	index: Mapping[str, int]
	definitions = PREMISE_DEFINITIONS

	def exact_value(self, key: str) -> Any:
		return self.values[self.index[key]]

	def has_exact(self, key: str) -> bool:
		return key in self.index


class _DecisionValue:
	"""The value-only decision view used by the complete plan's checks."""

	__slots__ = ("value",)

	def __init__(self, value: Any) -> None:
		self.value = value


@dataclass(frozen=True)
class CompletePlan:
	"""A reusable complete-context plan for one selected profile."""

	registrations: tuple[EngineRegistration, ...]
	keys: tuple[str, ...]
	readers: tuple[Reader, ...]
	steps: tuple[_CompleteStep, ...]
	checks_run: tuple[ConsistencyCheck, ...]
	checks_skipped: tuple[SkippedCheck, ...]
	scope: ConsistencyScope
	decision_values: tuple[_DecisionValue, ...]
	by_engine_id: Mapping[str, _DecisionValue]
	key_index: Mapping[str, int]

	def evaluate(
		self, action: str, context: MoralContext
	) -> tuple[dict[str, EngineResult], tuple[ConsistencyNote, ...], ConsistencyScope]:
		"""Read, evaluate, and run the plan's statically available checks.

		The complete-case path returns the version-1 result dictionaries
		directly. It still executes the same engine rules; it avoids constructing
		a status-aware ``EngineDecision`` for a result shape that cannot contain
		an undetermined engine.
		"""
		readers = self.readers
		steps = self.steps
		flat = tuple([reader(context) for reader in readers])
		results: dict[str, EngineResult] = {}
		decision_values = self.decision_values
		for index, step in enumerate(steps):
			contract = step.contract
			value = step.engine.evaluate_case(action, step.view_type(*step.getter(flat)))
			verdict_type = contract.verdict_type
			if value is None or not isinstance(value, verdict_type):
				actual = "None" if value is None else type(value).__name__
				raise EngineVerdictError(
					f"Engine {contract.display_name!r} returned {actual}; expected a "
					f"{verdict_type.__name__} verdict"
				)
			value_str, quality, core = _result_fields(value)
			results[contract.display_name] = {
				"value_obj": value,
				"value_str": value_str,
				"quality": quality,
				"core": core,
			}
			decision_values[index].value = value

		notes: list[ConsistencyNote] = []
		checks_run = self.checks_run
		if checks_run:
			source = cast(PremiseCase, _PlanSource(flat, self.key_index))
			by_id = cast(Mapping[str, EngineDecision], self.by_engine_id)
			for check in checks_run:
				message = check.describe(by_id, source, action)
				if message is not None:
					notes.append(
						ConsistencyNote(
							check.check_id,
							check.engine_ids,
							(
								"default_engines"
								if check.requires_default_engines
								else "selected_profile"
							),
							message,
						)
					)
		return results, tuple(notes), self.scope


class AssessedPlan:
	"""A reusable plan for evaluated cases whose values may be partial."""

	registrations: tuple[EngineRegistration, ...]

	def __init__(
		self,
		registrations: Sequence[EngineRegistration],
		instances: Mapping[str, MoralEngine[Any, Any]],
	) -> None:
		selected = tuple(registrations)
		self.registrations = selected
		keys: list[str] = []
		key_index: dict[str, int] = {}
		for registration in selected:
			for binding in registration.contract.bindings:
				key = binding.definition.key
				if key not in key_index:
					key_index[key] = len(keys)
					keys.append(key)
		engine_ids = tuple(registration.contract.engine_id for registration in selected)
		self.checks_run, self.checks_skipped = _static_checks(engine_ids)
		for check in self.checks_run:
			for premise in check.premises:
				if premise.key not in key_index:
					key_index[premise.key] = len(keys)
					keys.append(premise.key)
		self.keys = tuple(keys)
		self.key_index = key_index
		self.steps: tuple[_CompleteStep, ...] = tuple(
			_CompleteStep(
				registration.contract,
				instances[registration.contract.display_name],
				cast(type, registration.contract.premise_type),
				_getter_for(
					tuple(
						key_index[binding.definition.key]
						for binding in registration.contract.bindings
					)
				),
			)
			for registration in selected
		)
		self.scope = ConsistencyScope(
			engine_ids,
			tuple(check.check_id for check in self.checks_run),
			self.checks_skipped,
		)

	def evaluate(
		self, action: str, case: AssessedCase
	) -> tuple[tuple[EngineDecision, ...], tuple[ConsistencyNote, ...], ConsistencyScope]:
		"""Evaluate one immutable assessed case through the prepared steps."""
		exact = _exact_values(case)
		builtin_case = case.definitions is PREMISE_DEFINITIONS
		if builtin_case and all(key in exact for key in self.keys):
			flat = tuple([exact[key] for key in self.keys])
			decisions: list[EngineDecision] = []
			for step in self.steps:
				contract = step.contract
				assessment = step.engine.assess_case(action, step.view_type(*step.getter(flat)))
				decisions.append(_decision_from_assessment(contract, assessment))
			notes: list[ConsistencyNote] = []
			by_id = {decision.engine_id: decision for decision in decisions}
			source = cast(PremiseCase, _PlanSource(flat, self.key_index))
			for check in self.checks_run:
				message = check.describe(by_id, source, action)
				if message is not None:
					notes.append(
						ConsistencyNote(
							check.check_id,
							check.engine_ids,
							(
								"default_engines"
								if check.requires_default_engines
								else "selected_profile"
							),
							message,
						)
					)
			return tuple(decisions), tuple(notes), self.scope

		flat = tuple(exact.get(key) for key in self.keys)
		if not builtin_case:
			for step in self.steps:
				case.validate_contract(step.contract)
		decisions = []
		for step in self.steps:
			keys = tuple(binding.definition.key for binding in step.contract.bindings)
			if all(key in exact for key in keys):
				contract = step.contract
				assessment = step.engine.assess_case(action, step.view_type(*step.getter(flat)))
				decisions.append(_decision_from_assessment(contract, assessment))
				continue
			missing: list[str] = []
			constrained: list[str] = []
			inapplicable: list[str] = []
			for key in keys:
				entry = case.entries.get(key)
				if entry is None:
					missing.append(key)
				elif entry.kind is AssessmentKind.CONSTRAINED:
					constrained.append(key)
				elif entry.kind is AssessmentKind.INAPPLICABLE:
					inapplicable.append(key)
			contract = step.contract
			supplied = {key: exact[key] for key in keys if key in exact}
			partial = step.engine.partial_judgment(action, supplied)
			if partial is not None:
				_validate_assessment(contract, partial)
				decisions.append(
					_decision_from_assessment(
						contract,
						partial,
						missing=tuple(missing),
						constrained=tuple(constrained),
						inapplicable=tuple(inapplicable),
						partial_basis=True,
					)
				)
				continue
			decisions.append(
				EngineDecision._from_validated(
					contract.engine_id,
					contract.display_name,
					missing=tuple(missing),
					constrained=tuple(constrained),
					inapplicable=tuple(inapplicable),
				)
			)
		dynamic_notes, scope = run_consistency_checks(
			DEFAULT_CONSISTENCY_CHECKS,
			decisions,
			case,
			action,
			self.scope.selected_engines,
		)
		return tuple(decisions), dynamic_notes, scope


def _validate_assessment(contract: Any, assessment: EngineAssessment) -> None:
	"""Raise when an engine's assessment is outside its contract."""
	if not isinstance(assessment, EngineAssessment):
		raise EngineVerdictError(
			f"Engine {contract.display_name!r} returned {type(assessment).__name__}; "
			"expected an EngineAssessment"
		)
	if not isinstance(assessment.verdict, contract.verdict_type):
		raise EngineVerdictError(
			f"Engine {contract.display_name!r} returned "
			f"{type(assessment.verdict).__name__}; expected a "
			f"{contract.verdict_type.__name__} verdict"
		)
	binding_keys = {binding.definition.key for binding in contract.bindings}
	for label, keys in (
		("decisive_premises", assessment.decisive_premises),
		("considered_premises", assessment.considered_premises),
	):
		unknown = [key for key in keys if key not in binding_keys]
		if unknown:
			raise EngineVerdictError(
				f"Engine {contract.display_name!r} reported {label} outside its "
				f"contract: {', '.join(unknown)}"
			)


def _decision_from_assessment(
	contract: Any,
	assessment: EngineAssessment,
	*,
	missing: tuple[str, ...] = (),
	constrained: tuple[str, ...] = (),
	inapplicable: tuple[str, ...] = (),
	partial_basis: bool = False,
) -> EngineDecision:
	"""Build a validated decision from an engine execution assessment."""
	_validate_assessment(contract, assessment)
	return EngineDecision._from_validated(
		contract.engine_id,
		contract.display_name,
		value=assessment.verdict,
		missing=missing,
		constrained=constrained,
		inapplicable=inapplicable,
		partial_basis=partial_basis,
		decisive_premises=assessment.decisive_premises,
		considered_premises=assessment.considered_premises,
		branch_id=assessment.branch_id,
		explanation=assessment.explanation,
		sources=assessment.sources,
		limitations=assessment.limitations,
	)


def _exact_values(case: AssessedCase) -> dict[str, Any]:
	"""Return the case's exact values, cached on the immutable case object."""
	cached = getattr(case, "_exact_values_cache", None)
	if isinstance(cached, dict):
		return cached
	values: dict[str, Any] = {
		key: assessment.value
		for key, assessment in case.entries.items()
		if assessment.kind is AssessmentKind.EXACT
	}
	object.__setattr__(case, "_exact_values_cache", values)
	return values


@lru_cache(maxsize=32)
def _reader_for(key: str) -> Reader:
	"""Compile one validated, frozen complete-context premise reader.

	Scalar context fields are immutable once their dataclass is constructed, so
	the reader checks the expected Python type inline and avoids a method call
	on the hot path. Collections still go through ``freeze`` so each run copies
	and validates caller-owned lists and mappings. A definition with a domain
	constraint uses the fully general path.
	"""
	definition = PREMISE_DEFINITIONS[key]
	get = attrgetter(key)
	value_type = definition.value_type
	freeze = value_type.freeze
	constraint = definition.domain_constraint
	expected_type: Optional[type] = None
	exact_type = False
	if constraint is None:
		if isinstance(value_type, BooleanType):
			expected_type = bool
			exact_type = True
		elif isinstance(value_type, IntegerType):
			expected_type = int
			exact_type = True
		elif isinstance(value_type, TextType):
			expected_type = str
			exact_type = True
		elif isinstance(value_type, EnumType):
			expected_type = value_type.enum_type

	def read(context: MoralContext) -> Any:
		raw = get(context)
		if expected_type is not None:
			if (type(raw) is expected_type) if exact_type else isinstance(raw, expected_type):
				return raw
			try:
				return freeze(raw)
			except TypeError as error:
				raise ValueError(f"{key}: {error}") from None
		try:
			frozen = freeze(raw)
		except TypeError as error:
			raise ValueError(f"{key}: {error}") from None
		if constraint is not None and not constraint.allows(frozen):
			raise ValueError(f"{key}: value is outside the premise's admissible domain")
		return frozen

	return read


@lru_cache(maxsize=1024)
def _getter_for(indices: tuple[int, ...]) -> ValueGetter:
	"""Compile a flat-value tuple reader for one view's arguments."""
	if len(indices) == 1:
		index = indices[0]

		def one(flat: tuple[Any, ...]) -> tuple[Any, ...]:
			return (flat[index],)

		return one
	return itemgetter(*indices)


@lru_cache(maxsize=512)
def _static_checks(
	selected_ids: tuple[str, ...],
) -> tuple[tuple[ConsistencyCheck, ...], tuple[SkippedCheck, ...]]:
	"""Return checks that must run for an all-determined complete profile."""
	selected = set(selected_ids)
	run: list[ConsistencyCheck] = []
	skipped: list[SkippedCheck] = []
	for check in DEFAULT_CONSISTENCY_CHECKS:
		reason: Optional[SkippedCheck] = None
		for engine_id in check.engine_ids:
			if engine_id not in selected:
				reason = SkippedCheck(check.check_id, "engine_not_selected", engine_id)
				break
		if reason is None:
			for premise in check.premises:
				if not premise.is_compatible_with(PREMISE_DEFINITIONS[premise.key]):
					reason = SkippedCheck(check.check_id, "premise_incompatible", premise.key)
					break
		if reason is None and check.requires_default_engines:
			for engine_id in DEFAULT_ENGINE_IDS:
				if engine_id not in selected:
					reason = SkippedCheck(check.check_id, "default_engines_not_selected", engine_id)
					break
		if reason is None:
			run.append(check)
		else:
			skipped.append(reason)
	return tuple(run), tuple(skipped)


def build_complete_plan(
	registrations: Sequence[EngineRegistration],
	instances: Mapping[str, MoralEngine[Any, Any]],
) -> Optional[CompletePlan]:
	"""Build a complete-context plan, or return None when it is unsafe.

	The plan requires every selected engine to be canonical, have a typed view,
	and read only the built-in definitions. That makes every selected premise
	available from a complete ``MoralContext``, every check's built-in premise
	compatible, and the eager reads safe for the package's pure engines. Custom
	runners use the generic path, which preserves their context-reading hooks.
	"""
	selected = tuple(registrations)
	if not selected:
		return None
	if any(
		not registration.canonical
		or registration.contract.premise_type is None
		or not registration.contract.uses_builtin_definitions
		for registration in selected
	):
		return None

	keys: list[str] = []
	key_index: dict[str, int] = {}
	for registration in selected:
		for binding in registration.contract.bindings:
			key = binding.definition.key
			if key not in key_index:
				key_index[key] = len(keys)
				keys.append(key)

	engine_ids = tuple(registration.contract.engine_id for registration in selected)
	checks_run, checks_skipped = _static_checks(engine_ids)
	for check in checks_run:
		for premise in check.premises:
			if premise.key not in key_index:
				key_index[premise.key] = len(keys)
				keys.append(premise.key)

	steps: list[_CompleteStep] = []
	for registration in selected:
		contract = registration.contract
		indices = tuple(key_index[binding.definition.key] for binding in contract.bindings)
		steps.append(
			_CompleteStep(
				contract,
				instances[contract.display_name],
				cast(type, contract.premise_type),
				_getter_for(indices),
			)
		)

	wrappers = tuple(_DecisionValue(None) for _ in selected)
	return CompletePlan(
		selected,
		tuple(keys),
		tuple(_reader_for(key) for key in keys),
		tuple(steps),
		checks_run,
		checks_skipped,
		ConsistencyScope(
			engine_ids,
			tuple(check.check_id for check in checks_run),
			checks_skipped,
		),
		wrappers,
		{
			registration.contract.engine_id: wrappers[index]
			for index, registration in enumerate(selected)
		},
		key_index,
	)


def build_assessed_plan(
	registrations: Sequence[EngineRegistration],
	instances: Mapping[str, MoralEngine[Any, Any]],
) -> Optional[AssessedPlan]:
	"""Build an assessed-case plan, or return None for a generic contract."""
	selected = tuple(registrations)
	if not selected:
		return None
	if any(
		not registration.canonical
		or registration.contract.premise_type is None
		or not registration.contract.uses_builtin_definitions
		for registration in selected
	):
		return None
	return AssessedPlan(selected, instances)


__all__ = ["AssessedPlan", "CompletePlan", "build_assessed_plan", "build_complete_plan"]
