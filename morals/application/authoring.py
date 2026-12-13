#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The model behind interactive case authoring.

This module owns the authoring session, not the terminal. It decides which
premise to ask next, records exact, constrained, inapplicable, and skipped
answers, evaluates the selected engines after every change, and serializes the
result as the canonical keyed case document. The command-line interface renders
questions and reads keystrokes; tests can drive the session without a terminal.

Adaptive question selection has two layers:

* a deterministic layer that prefers a premise several still-undetermined
  engines need, then booleans, then smaller domains, then contract order;
* the existing finite minimax acquisition analysis, used when one engine's
  whole contract has naturally finite boolean or enum domains and the declared
  completion space is small enough to examine honestly.

The mathematical layer is an aid, not a claim that the chosen question is
globally optimal for a multi-engine profile. A skipped premise stays unknown;
it is never defaulted to false, zero, or an empty collection.
"""

from dataclasses import dataclass
from functools import lru_cache
from types import MappingProxyType
from typing import Any, Mapping, Optional, Sequence

from ..adapters.case_document import (
	LoadedCase,
	parse_case_document,
)
from ..adapters.declared_domains import FiniteDomainDeclaration
from ..adapters.engine_adapter import EngineAnalysisStatus, build_engine_analysis
from ..adapters.keyed import KeyedCaseInput, case_document_from_input
from ..computation import BudgetExhausted, minimax_acquisition
from ..philosophy.assessment import AssessedCase, Assessment
from ..philosophy.canonical import CANONICAL_ENGINE_REGISTRY
from ..philosophy.contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	ListType,
	MappingType,
	PremiseConstraint,
	PremiseDefinition,
	TextType,
)
from ..philosophy.engine import DecisionStatus, EngineDecision
from ..philosophy.registry import EngineRegistration
from ..philosophy.runner import MoralEngineRunner, ProfileResult
from ..philosophy.values import JudgmentStatus

# A beginner should meet a small, argumentatively rich set first.
STARTER_ENGINE_IDS: tuple[str, ...] = (
	"kantian",
	"utilitarian",
	"rossian",
	"ethics_of_care",
)

# The declared profile an interactive draft records. Other commands treat it as
# metadata; the interactive flow uses it to resume the same engine selection.
INTERACTIVE_PROFILE_PREFIX = "interactive:"

# The largest declared finite completion space the minimax layer will examine.
# This is a practical input bound, not a claim about the engines' full domains.
MAX_MINIMAX_STATES = 4096


class AuthoringError(ValueError):
	"""An interactive authoring input cannot be recorded or resumed."""


@lru_cache(maxsize=1)
def canonical_premise_definitions() -> Mapping[str, PremiseDefinition]:
	"""Return every premise the canonical engines declare, keyed by premise key.

	Composition guarantees that two engines binding the same key use compatible
	definitions. The identity check below documents that guarantee and turns a
	future contract mistake into a clear error rather than a silent merge.
	"""
	definitions: dict[str, PremiseDefinition] = {}
	for registration in CANONICAL_ENGINE_REGISTRY:
		for binding in registration.contract.bindings:
			definition = binding.definition
			existing = definitions.get(definition.key)
			if existing is not None and existing is not definition:
				if not existing.is_compatible_with(definition):
					raise AuthoringError(
						f"Canonical engines disagree about premise {definition.key!r}"
					)
			definitions.setdefault(definition.key, definition)
	return MappingProxyType(definitions)


def canonical_contract(engine_id: str) -> EngineContract:
	"""Return one canonical contract by engine ID, or raise ``AuthoringError``."""
	for registration in CANONICAL_ENGINE_REGISTRY:
		if registration.contract.engine_id == engine_id:
			return registration.contract
	raise _unknown_engine_error(engine_id)


def _unknown_engine_error(engine_id: str) -> AuthoringError:
	available = ", ".join(
		registration.contract.engine_id for registration in CANONICAL_ENGINE_REGISTRY
	)
	return AuthoringError(f"Unknown engine {engine_id!r}; available engines: {available}")


def interactive_profile_identifier(engine_ids: Sequence[str]) -> str:
	"""Return the declared profile identifier for an interactive selection."""
	if isinstance(engine_ids, str):
		raise TypeError("engine_ids must be a sequence of engine IDs")
	ids = list(engine_ids)
	if not ids:
		raise AuthoringError("An interactive profile needs at least one engine")
	for engine_id in ids:
		if not isinstance(engine_id, str) or not engine_id:
			raise AuthoringError("Engine IDs must be non-empty strings")
		canonical_contract(engine_id)
	return INTERACTIVE_PROFILE_PREFIX + ",".join(ids)


def engine_ids_from_profile(profile: Optional[str]) -> Optional[tuple[str, ...]]:
	"""Return the engine IDs recorded by an interactive profile, if any.

	Any other declared profile is left to the caller; it is not interpreted as
	an interactive selection.
	"""
	if profile is None or not profile.startswith(INTERACTIVE_PROFILE_PREFIX):
		return None
	raw = profile[len(INTERACTIVE_PROFILE_PREFIX) :]
	ids = tuple(part.strip() for part in raw.split(",") if part.strip())
	if not ids:
		return None
	for engine_id in ids:
		canonical_contract(engine_id)
	return ids


@dataclass(frozen=True)
class QuestionPlan:
	"""One premise the interactive flow proposes to ask next."""

	key: str
	definition: PremiseDefinition
	engine_ids: tuple[str, ...]
	basis: str
	explanation: str

	def __post_init__(self) -> None:
		if not isinstance(self.key, str) or not self.key:
			raise TypeError("key must be a non-empty string")
		if not isinstance(self.definition, PremiseDefinition):
			raise TypeError("definition must be a PremiseDefinition")
		if self.definition.key != self.key:
			raise ValueError("definition must describe the question's premise")
		if not isinstance(self.engine_ids, tuple) or not self.engine_ids:
			raise ValueError("a question must be needed by at least one engine")
		if self.basis not in ("mathematical", "deterministic"):
			raise ValueError("basis must be 'mathematical' or 'deterministic'")
		if not isinstance(self.explanation, str) or not self.explanation:
			raise TypeError("explanation must be a non-empty string")


@dataclass(frozen=True)
class EngineProgress:
	"""One selected engine's current readiness and verdict state."""

	engine_id: str
	display_name: str
	determined: bool
	partial_basis: bool
	unresolved: tuple[str, ...]
	judgment_status: Optional[JudgmentStatus] = None

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise TypeError("engine_id must be a non-empty string")
		if not isinstance(self.display_name, str) or not self.display_name:
			raise TypeError("display_name must be a non-empty string")
		if not isinstance(self.determined, bool):
			raise TypeError("determined must be a boolean")
		if not isinstance(self.partial_basis, bool):
			raise TypeError("partial_basis must be a boolean")
		if not isinstance(self.unresolved, tuple):
			raise TypeError("unresolved must be a tuple")
		if self.judgment_status is not None and not isinstance(
			self.judgment_status, JudgmentStatus
		):
			raise TypeError("judgment_status must be a JudgmentStatus or None")


@dataclass(frozen=True)
class AuthoringProgress:
	"""The progress shown between questions."""

	answered: int
	determined: int
	total_engines: int
	engines: tuple[EngineProgress, ...]

	@property
	def undetermined_names(self) -> tuple[str, ...]:
		"""Return the display names of the engines still without a result."""
		return tuple(engine.display_name for engine in self.engines if not engine.determined)

	@property
	def determinate(self) -> int:
		"""Return the engines that produced a determinate moral judgment."""
		return sum(
			1
			for engine in self.engines
			if engine.determined and engine.judgment_status is JudgmentStatus.DETERMINATE
		)

	@property
	def non_determinate(self) -> int:
		"""Return determined engines whose judgment is not determinate."""
		return sum(
			1
			for engine in self.engines
			if engine.determined and engine.judgment_status is not JudgmentStatus.DETERMINATE
		)


class AuthoringSession:
	"""One interactive authoring session over the canonical contracts."""

	def __init__(
		self,
		label: str,
		action: str,
		runner: MoralEngineRunner,
		entries: Optional[Mapping[str, Assessment]] = None,
		skipped_order: Optional[Sequence[str]] = None,
		citations: Optional[Mapping[str, tuple[str, ...]]] = None,
		use_minimax: bool = True,
	) -> None:
		if not isinstance(label, str) or not label.strip():
			raise AuthoringError("A case needs a non-empty label")
		if not isinstance(action, str) or not action.strip():
			raise AuthoringError("A case needs a non-empty action description")
		if not isinstance(runner, MoralEngineRunner):
			raise TypeError("runner must be a MoralEngineRunner")
		if not isinstance(use_minimax, bool):
			raise TypeError("use_minimax must be a boolean")
		self._use_minimax = use_minimax
		self.label = label
		self.action = action
		self.runner = runner
		self.entries: dict[str, Assessment] = dict(entries or {})
		self.citations: dict[str, tuple[str, ...]] = {
			key: tuple(values) for key, values in (citations or {}).items()
		}
		self.skipped_order: list[str] = [
			key for key in (skipped_order or ()) if key not in self.entries
		]
		self._revision = 0
		self._result_cache: Optional[tuple[int, ProfileResult]] = None
		self._minimax_cache: dict[str, tuple[int, Optional[str]]] = {}
		self._validate_entries()

	def _validate_entries(self) -> None:
		"""Validate the current entries against the canonical definitions."""
		AssessedCase.from_entries(self.label, self.entries, canonical_premise_definitions())

	def _mark_changed(self) -> None:
		self._revision += 1
		self._result_cache = None

	@property
	def selected_engine_ids(self) -> tuple[str, ...]:
		"""Return the selected engine IDs in registry order."""
		return self.runner.selected_engine_ids

	def record_exact(self, key: str, value: object) -> None:
		"""Record one exact premise value, validating it immediately."""
		definition = self.definition(key)
		errors = definition.validate_value(value, key)
		if errors:
			raise AuthoringError("; ".join(errors))
		self.entries[key] = Assessment.exact(value)
		self._discard_skip(key)
		self._mark_changed()

	def record_constraint(self, key: str, constraint: PremiseConstraint) -> None:
		"""Record one constrained assessment, validating it immediately."""
		definition = self.definition(key)
		if not isinstance(constraint, PremiseConstraint):
			raise AuthoringError("A constrained assessment needs a premise constraint")
		errors = definition.validate_constraint(constraint, key)
		if errors:
			raise AuthoringError("; ".join(errors))
		self.entries[key] = Assessment.constrained(constraint)
		self._discard_skip(key)
		self._mark_changed()

	def record_inapplicable(self, key: str, reason: str) -> None:
		"""Record a premise as inapplicable with its required justification."""
		if not isinstance(reason, str) or not reason.strip():
			raise AuthoringError("An inapplicable premise needs a non-empty reason")
		self.definition(key)
		self.entries[key] = Assessment.inapplicable(reason)
		self._discard_skip(key)
		self._mark_changed()

	def record_skip(self, key: str) -> None:
		"""Leave a premise unknown and move it to the end of the skip rotation."""
		self.definition(key)
		self.entries.pop(key, None)
		self._discard_skip(key)
		self.skipped_order.append(key)
		self._mark_changed()

	def remove_answer(self, key: str) -> None:
		"""Remove one recorded assessment, leaving the premise unknown."""
		self.entries.pop(key, None)
		self._discard_skip(key)
		self._mark_changed()

	def _discard_skip(self, key: str) -> None:
		self.skipped_order = [skipped for skipped in self.skipped_order if skipped != key]

	def definition(self, key: str) -> PremiseDefinition:
		"""Return one canonical premise definition, or raise ``AuthoringError``."""
		definition = canonical_premise_definitions().get(key)
		if definition is None:
			raise AuthoringError(f"Premise {key!r} is not declared by the canonical engines")
		return definition

	def answered_keys(self) -> tuple[str, ...]:
		"""Return the recorded premise keys in insertion order."""
		return tuple(self.entries)

	def assessed_case(self) -> AssessedCase:
		"""Build the canonical assessed case for the current answers."""
		return AssessedCase.from_entries(
			self.label,
			self.entries,
			canonical_premise_definitions(),
		)

	def evaluate(self) -> ProfileResult:
		"""Evaluate the selected engines over the current answers."""
		cached = self._result_cache
		if cached is not None and cached[0] == self._revision:
			return cached[1]
		result = self.runner.run_case(self.action, self.assessed_case())
		self._result_cache = (self._revision, result)
		return result

	def progress(self) -> AuthoringProgress:
		"""Return the current per-engine progress without inventing a total."""
		result = self.evaluate()
		engine_progress: list[EngineProgress] = []
		for decision in result.decisions:
			engine_progress.append(
				EngineProgress(
					engine_id=decision.engine_id,
					display_name=decision.display_name,
					determined=decision.status is DecisionStatus.DETERMINED,
					partial_basis=decision.partial_basis,
					unresolved=tuple(
						decision.missing + decision.constrained + decision.inapplicable
					),
					judgment_status=decision.judgment_status,
				)
			)
		return AuthoringProgress(
			answered=len(self.entries),
			determined=sum(1 for engine in engine_progress if engine.determined),
			total_engines=len(engine_progress),
			engines=tuple(engine_progress),
		)

	def _undetermined_decisions(self) -> tuple[EngineDecision, ...]:
		return tuple(
			decision
			for decision in self.evaluate().decisions
			if decision.status is DecisionStatus.UNDETERMINED
		)

	def _missing_by_key(self, undetermined: Sequence[EngineDecision]) -> dict[str, list[str]]:
		"""Return each absent premise and the undetermined engines that need it."""
		missing: dict[str, list[str]] = {}
		for decision in undetermined:
			for key in decision.missing:
				missing.setdefault(key, []).append(decision.engine_id)
		return missing

	def next_question(self) -> Optional[QuestionPlan]:
		"""Return the next useful unresolved premise, or None when none remains."""
		undetermined = self._undetermined_decisions()
		if not undetermined:
			return None
		missing = self._missing_by_key(undetermined)
		if not missing:
			return None
		candidates = self._ordered_candidates(missing)
		chosen_key, basis = self._choose_candidate(candidates, missing, undetermined)
		engines = tuple(missing[chosen_key])
		definition = self.definition(chosen_key)
		explanation = _question_explanation(engines, basis)
		return QuestionPlan(
			key=chosen_key,
			definition=definition,
			engine_ids=engines,
			basis=basis,
			explanation=explanation,
		)

	def plan_for(self, key: str) -> QuestionPlan:
		"""Return a question plan for one premise the user asked to revisit."""
		definition = self.definition(key)
		undetermined = self._undetermined_decisions()
		missing = self._missing_by_key(undetermined)
		engines = tuple(missing.get(key, ()))
		if not engines:
			binding_engines = tuple(
				decision.engine_id
				for decision in self.evaluate().decisions
				if any(
					binding.definition.key == key
					for binding in canonical_contract(decision.engine_id).bindings
				)
			)
			engines = binding_engines
		if not engines:
			engines = tuple(
				registration.contract.engine_id
				for registration in CANONICAL_ENGINE_REGISTRY
				if any(binding.definition.key == key for binding in registration.contract.bindings)
			)
		if not engines:
			raise AuthoringError(f"No canonical engine reads premise {key!r}")
		return QuestionPlan(
			key=key,
			definition=definition,
			engine_ids=engines,
			basis="deterministic",
			explanation="You chose to revise this answer.",
		)

	def remaining_missing_keys(self) -> tuple[str, ...]:
		"""Return every absent premise a still-undetermined engine currently needs."""
		missing = self._missing_by_key(self._undetermined_decisions())
		return tuple(missing)

	def all_remaining_questions_skipped(self) -> bool:
		"""Return whether every currently useful question was previously skipped."""
		remaining = set(self.remaining_missing_keys())
		if not remaining:
			return False
		return remaining <= set(self.skipped_order)

	def _ordered_candidates(self, missing: Mapping[str, list[str]]) -> list[str]:
		"""Order every unskipped candidate before any skipped one.

		Skipping means "leave this unknown for now", so a skipped premise must
		not jump ahead of an unread premise merely because several engines share
		it. Within each group, shared premises, simpler domains, and contract
		order still break ties.
		"""
		skipped_positions = {key: position for position, key in enumerate(self.skipped_order)}
		contract_positions = _contract_positions()

		def sort_key(key: str) -> tuple[int, int, int, int, int, int]:
			definition = self.definition(key)
			engines = missing[key]
			skipped_rank = 1 if key in skipped_positions else 0
			shared = -len(engines)
			skipped_position = skipped_positions.get(key, 0)
			type_rank = _type_rank(definition)
			domain_size = _natural_domain_size(definition)
			return (
				skipped_rank,
				shared,
				skipped_position,
				type_rank,
				domain_size,
				contract_positions[engines[0]],
			)

		return sorted(missing, key=sort_key)

	def _choose_candidate(
		self,
		candidates: Sequence[str],
		missing: Mapping[str, list[str]],
		undetermined: Sequence[EngineDecision],
	) -> tuple[str, str]:
		"""Choose the best unskipped candidate; revisit skips only as a last resort."""
		skipped = set(self.skipped_order)
		unskipped = [key for key in candidates if key not in skipped]
		pool = unskipped if unskipped else list(candidates)
		top_shared = len(missing[pool[0]])
		leading = [key for key in pool if len(missing[key]) == top_shared]
		if self._use_minimax:
			for decision in undetermined:
				proposed = self._minimax_question(decision.engine_id)
				if proposed is not None and proposed in leading:
					return proposed, "mathematical"
		return pool[0], "deterministic"

	def _minimax_question(self, engine_id: str) -> Optional[str]:
		"""Return the finite minimax first question for one engine, if supported."""
		cached = self._minimax_cache.get(engine_id)
		if cached is not None and cached[0] == self._revision:
			return cached[1]
		proposed = self._compute_minimax_question(engine_id)
		self._minimax_cache[engine_id] = (self._revision, proposed)
		return proposed

	def _compute_minimax_question(self, engine_id: str) -> Optional[str]:
		contract = canonical_contract(engine_id)
		size = _finite_domain_product(contract)
		if size is None or size > MAX_MINIMAX_STATES:
			return None
		values = _finite_domain_values(contract)
		if values is None:
			return None
		registration = self._registration(engine_id)
		try:
			declaration = FiniteDomainDeclaration(
				values,
				note=(
					"Interactive finite domains: the natural boolean and enum values "
					"of each premise; integers, text, lists, and mappings are excluded."
				),
				engine_id=engine_id,
			)
			analysis = build_engine_analysis(
				registration,
				self.action,
				self.assessed_case(),
				declaration=declaration,
			)
			if analysis.status is not EngineAnalysisStatus.SUPPORTED:
				return None
			if analysis.classifier is None or analysis.domain is None:
				return None
			acquisition = minimax_acquisition(
				analysis.classifier,
				analysis.domain,
				analysis.constraint,
			)
		except (ArithmeticError, BudgetExhausted, KeyError, TypeError, ValueError):
			# The finite analysis refuses contracts it cannot represent honestly;
			# the deterministic layer remains available.
			return None
		first_question = acquisition.first_question
		if not isinstance(first_question, str) or not first_question:
			return None
		return first_question

	def _registration(self, engine_id: str) -> EngineRegistration:
		for registration in self.runner.registrations:
			if registration.contract.engine_id == engine_id:
				return registration
		raise _unknown_engine_error(engine_id)

	def case_document(self) -> dict[str, Any]:
		"""Return the canonical keyed case document for the current answers.

		Citations are recorded metadata. A citation whose premise is no longer
		assessed is omitted, because the canonical loader requires every citation
		to name a supplied assessment.
		"""
		kept_citations = {
			key: values for key, values in self.citations.items() if key in self.entries
		}
		return case_document_from_input(
			KeyedCaseInput(
				label=self.label,
				action=self.action,
				case=self.assessed_case(),
				profile=interactive_profile_identifier(self.selected_engine_ids),
				citations=kept_citations,
			)
		)


def _contract_positions() -> dict[str, int]:
	return {
		registration.contract.engine_id: position
		for position, registration in enumerate(CANONICAL_ENGINE_REGISTRY)
	}


def _type_rank(definition: PremiseDefinition) -> int:
	"""Rank value types from cheapest to most demanding for a beginner."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return 0
	if isinstance(value_type, EnumType):
		return 1
	if isinstance(value_type, IntegerType):
		return 2
	if isinstance(value_type, TextType):
		return 3
	if isinstance(value_type, ListType):
		return 4
	if isinstance(value_type, MappingType):
		return 5
	return 6


def _natural_domain_size(definition: PremiseDefinition) -> int:
	"""Return a finite domain size, or a large sentinel for open-ended types."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return 2
	if isinstance(value_type, EnumType):
		return len(tuple(value_type.enum_type))
	return 1_000_000


def _finite_domain_product(contract: EngineContract) -> Optional[int]:
	"""Return the product of the contract's natural finite domains, or None."""
	values = _finite_domain_values(contract)
	if values is None:
		return None
	product = 1
	for domain in values.values():
		product *= len(domain)
	return product


def _finite_domain_values(
	contract: EngineContract,
) -> Optional[dict[str, tuple[object, ...]]]:
	"""Return natural boolean/enum domains for a wholly finite contract, or None."""
	values: dict[str, tuple[object, ...]] = {}
	for binding in contract.bindings:
		value_type = binding.definition.value_type
		if isinstance(value_type, BooleanType):
			values[binding.definition.key] = (False, True)
			continue
		if isinstance(value_type, EnumType):
			values[binding.definition.key] = tuple(value_type.enum_type)
			continue
		return None
	return values


def _question_explanation(
	engine_ids: Sequence[str],
	basis: str,
) -> str:
	names = [canonical_contract(engine_id).display_name for engine_id in engine_ids]
	needs = _join_names(names)
	verb = "needs" if len(names) == 1 else "need"
	text = f"{needs} still {verb} this premise."
	if basis == "mathematical":
		first_name = names[0]
		text += (
			f" The finite minimax analysis for {first_name} over its natural boolean "
			"and enum domains lists this premise first."
		)
	return text


def _join_names(names: Sequence[str]) -> str:
	if len(names) == 1:
		return names[0]
	if len(names) == 2:
		return f"{names[0]} and {names[1]}"
	return ", ".join(names[:-1]) + f", and {names[-1]}"


def load_session_from_document(
	document: Mapping[str, object],
	runner: MoralEngineRunner,
) -> AuthoringSession:
	"""Build a session from a keyed case document and a selected runner."""
	loaded: LoadedCase = parse_case_document(document, canonical_premise_definitions())
	return AuthoringSession(
		label=loaded.case.label,
		action=loaded.action,
		runner=runner,
		entries=loaded.case.entries,
		citations=loaded.citations,
	)


def session_from_loaded_case(
	loaded: LoadedCase,
	runner: MoralEngineRunner,
) -> AuthoringSession:
	"""Build a session from an already parsed keyed case document."""
	return AuthoringSession(
		label=loaded.case.label,
		action=loaded.action,
		runner=runner,
		entries=loaded.case.entries,
		citations=loaded.citations,
	)


__all__ = [
	"AuthoringError",
	"AuthoringProgress",
	"AuthoringSession",
	"EngineProgress",
	"INTERACTIVE_PROFILE_PREFIX",
	"MAX_MINIMAX_STATES",
	"QuestionPlan",
	"STARTER_ENGINE_IDS",
	"canonical_contract",
	"canonical_premise_definitions",
	"engine_ids_from_profile",
	"interactive_profile_identifier",
	"load_session_from_document",
	"session_from_loaded_case",
]
