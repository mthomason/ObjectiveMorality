#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The shared shape of an engine's verdict and the engine abstraction."""

from dataclasses import dataclass
from enum import Enum
from typing import ClassVar, Generic, Mapping, Optional, TypedDict, TypeVar, cast

from .contracts import EngineContract
from .premises import MoralContext
from .values import JudgmentStatus, MoralValue, PhilosophicalMoralValue


class EngineResult(TypedDict):
	"""The public result entry for one engine."""

	value_obj: PhilosophicalMoralValue
	value_str: str
	quality: str
	core: MoralValue


class EngineVerdictError(ValueError):
	"""An engine returned a value outside its declared verdict contract."""


class DecisionStatus(Enum):
	"""Whether an engine produced a verdict for this evaluation."""

	DETERMINED = "determined"
	UNDETERMINED = "undetermined"


@dataclass(frozen=True)
class EngineAssessment:
	"""One engine's verdict plus the execution path that produced it.

	The assessment is the authoritative result of a rule. ``evaluate_case`` is
	kept as the simple verdict-returning interface; an engine that publishes an
	assessment must derive both from the same branch logic.
	"""

	verdict: PhilosophicalMoralValue
	branch_id: str
	explanation: str
	decisive_premises: tuple[str, ...] = ()
	considered_premises: tuple[str, ...] = ()
	sources: tuple[str, ...] = ()
	limitations: tuple[str, ...] = ()

	def __post_init__(self) -> None:
		if not isinstance(self.verdict, PhilosophicalMoralValue):
			raise TypeError("verdict must be a PhilosophicalMoralValue")
		for name in ("branch_id", "explanation"):
			value = getattr(self, name)
			if not isinstance(value, str) or not value:
				raise TypeError(f"{name} must be a non-empty string")
		for name in (
			"decisive_premises",
			"considered_premises",
			"sources",
			"limitations",
		):
			value = getattr(self, name)
			if not isinstance(value, tuple) or not all(
				isinstance(item, str) and item for item in value
			):
				raise TypeError(f"{name} must be a tuple of non-empty strings")


@dataclass(frozen=True)
class EngineDecision:
	"""One selected engine's outcome, determined or undetermined."""

	engine_id: str
	display_name: str
	status: DecisionStatus
	value: Optional[PhilosophicalMoralValue] = None
	missing: tuple[str, ...] = ()
	constrained: tuple[str, ...] = ()
	inapplicable: tuple[str, ...] = ()
	judgment_status: Optional[JudgmentStatus] = None
	partial_basis: bool = False
	decisive_premises: tuple[str, ...] = ()
	considered_premises: tuple[str, ...] = ()
	branch_id: Optional[str] = None
	explanation: Optional[str] = None
	sources: tuple[str, ...] = ()
	limitations: tuple[str, ...] = ()

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise TypeError("engine_id must be a non-empty string")
		if not isinstance(self.display_name, str) or not self.display_name:
			raise TypeError("display_name must be a non-empty string")
		if not isinstance(self.status, DecisionStatus):
			raise TypeError("status must be a DecisionStatus")
		for name in ("missing", "constrained", "inapplicable"):
			value = getattr(self, name)
			if not isinstance(value, tuple) or not all(isinstance(key, str) for key in value):
				raise TypeError(f"{name} must be a tuple of premise keys")
		for name in (
			"decisive_premises",
			"considered_premises",
			"sources",
			"limitations",
		):
			value = getattr(self, name)
			if not isinstance(value, tuple) or not all(
				isinstance(item, str) and item for item in value
			):
				raise TypeError(f"{name} must be a tuple of non-empty strings")
		if self.branch_id is not None and (
			not isinstance(self.branch_id, str) or not self.branch_id
		):
			raise TypeError("branch_id must be a non-empty string or None")
		if self.explanation is not None and (
			not isinstance(self.explanation, str) or not self.explanation
		):
			raise TypeError("explanation must be a non-empty string or None")
		if self.judgment_status is None:
			if isinstance(self.value, PhilosophicalMoralValue):
				computed_status = self.value.judgment_status()
			elif self.inapplicable and not self.missing and not self.constrained:
				computed_status = JudgmentStatus.INAPPLICABLE
			else:
				computed_status = JudgmentStatus.UNDETERMINED
			object.__setattr__(self, "judgment_status", computed_status)
		elif not isinstance(self.judgment_status, JudgmentStatus):
			raise TypeError("judgment_status must be a JudgmentStatus or None")
		elif isinstance(self.value, PhilosophicalMoralValue) and (
			self.judgment_status is not self.value.judgment_status()
		):
			# The verdict type owns its status. An explicitly supplied status
			# that disagrees would silently reclassify a verdict, so it is a
			# programming error rather than a second judgment.
			raise ValueError(
				f"judgment_status {self.judgment_status.value!r} does not match "
				f"verdict {self.value.name!r}, which is "
				f"{self.value.judgment_status().value!r}"
			)
		if self.status is DecisionStatus.DETERMINED:
			if not isinstance(self.value, PhilosophicalMoralValue):
				raise TypeError("a determined decision needs a PhilosophicalMoralValue")
			if (self.missing or self.constrained or self.inapplicable) and not (
				self.partial_basis and self.decisive_premises
			):
				raise ValueError(
					"a determined decision cannot carry unresolved premises unless it is "
					"a partial basis with decisive premises"
				)
		else:
			if self.value is not None:
				raise ValueError("an undetermined decision cannot carry a verdict")
			if not (self.missing or self.constrained or self.inapplicable):
				raise ValueError("an undetermined decision needs a reason")
			if self.partial_basis:
				raise ValueError("an undetermined decision cannot claim a partial basis")

	@classmethod
	def _from_validated(
		cls,
		engine_id: str,
		display_name: str,
		value: Optional[PhilosophicalMoralValue] = None,
		missing: tuple[str, ...] = (),
		constrained: tuple[str, ...] = (),
		inapplicable: tuple[str, ...] = (),
		judgment_status: Optional[JudgmentStatus] = None,
		partial_basis: bool = False,
		decisive_premises: tuple[str, ...] = (),
		considered_premises: tuple[str, ...] = (),
		branch_id: Optional[str] = None,
		explanation: Optional[str] = None,
		sources: tuple[str, ...] = (),
		limitations: tuple[str, ...] = (),
	) -> "EngineDecision":
		"""Build a decision already checked by the runner.

		The contract supplies the identities, readiness supplies the premise
		keys, and an engine's verdict type is its contract's. This bypasses the
		public invariant checks on the hot evaluation path; use the public
		constructor at untrusted boundaries.
		"""
		if value is not None and not isinstance(value, PhilosophicalMoralValue):
			raise TypeError("value must be a PhilosophicalMoralValue")
		decision = object.__new__(cls)
		decision.__dict__.update(
			engine_id=engine_id,
			display_name=display_name,
			status=(
				DecisionStatus.DETERMINED if value is not None else DecisionStatus.UNDETERMINED
			),
			value=value,
			missing=missing,
			constrained=constrained,
			inapplicable=inapplicable,
			judgment_status=(
				judgment_status
				if judgment_status is not None
				else (
					value.judgment_status()
					if isinstance(value, PhilosophicalMoralValue)
					else (
						JudgmentStatus.INAPPLICABLE
						if inapplicable and not missing and not constrained
						else JudgmentStatus.UNDETERMINED
					)
				)
			),
			partial_basis=partial_basis,
			decisive_premises=decisive_premises,
			considered_premises=considered_premises,
			branch_id=branch_id,
			explanation=explanation,
			sources=sources,
			limitations=limitations,
		)
		return decision

	def to_result(self) -> EngineResult:
		"""Return the legacy complete-case result shape."""
		if self.status is not DecisionStatus.DETERMINED or self.value is None:
			raise ValueError(
				f"Engine {self.display_name!r} is undetermined; use the status-aware result"
			)
		value_str, quality, core = _result_fields(self.value)
		return {
			"value_obj": self.value,
			"value_str": value_str,
			"quality": quality,
			"core": core,
		}


_CANONICAL_VERDICT_TYPES = frozenset(PhilosophicalMoralValue.__subclasses__())
_RESULT_FIELDS: dict[PhilosophicalMoralValue, tuple[str, str, MoralValue]] = {}


def _result_fields(value: PhilosophicalMoralValue) -> tuple[str, str, MoralValue]:
	"""Return display fields, caching only the finite canonical verdict set.

	Custom verdict types are not retained in a process-wide dictionary and are
	not assumed to have immutable display methods.
	"""
	if type(value) not in _CANONICAL_VERDICT_TYPES:
		return (str(value), value.moral_quality(), value.to_core())
	try:
		return _RESULT_FIELDS[value]
	except KeyError:
		fields = (str(value), value.moral_quality(), value.to_core())
		_RESULT_FIELDS[value] = fields
		return fields


PremiseView = TypeVar("PremiseView")
VerdictType = TypeVar("VerdictType", bound=PhilosophicalMoralValue)


class MoralEngine(Generic[PremiseView, VerdictType]):
	"""One philosophical decision rule over a typed premise view.

	The preferred implementation is :meth:`assess_case`: it returns the verdict
	together with the branch, explanation, decisive and considered premises, and
	sources. :meth:`evaluate_case` remains the simple verdict-returning interface
	and derives from the same assessment, so the two cannot drift. For the
	transition, an engine that still implements only ``evaluate_case`` is
	supported; its assessment has an explicitly unavailable explanation.
	"""

	contract: ClassVar[Optional[EngineContract]] = None

	def assess_case(self, action: str, premises: PremiseView) -> EngineAssessment:
		"""Apply the tradition's rule and return its execution-derived basis.

		The view is trusted: it must satisfy the engine contract's annotation
		and must not be changed while the rule runs. Use
		:meth:`EngineContract.premise_from_context` when input must be
		validated and frozen first.
		"""
		bound_evaluate = self.evaluate_case
		instance_override = "evaluate_case" in self.__dict__
		class_override = getattr(bound_evaluate, "__func__", None) is not MoralEngine.evaluate_case
		if instance_override or class_override:
			verdict = bound_evaluate(action, premises)
			if not isinstance(verdict, PhilosophicalMoralValue):
				actual = "None" if verdict is None else type(verdict).__name__
				expected = (
					self.contract.verdict_type.__name__
					if self.contract is not None
					else "PhilosophicalMoralValue"
				)
				raise EngineVerdictError(f"Engine returned {actual}; expected a {expected} verdict")
			return EngineAssessment(
				verdict=verdict,
				branch_id="unavailable",
				explanation="This engine does not publish an execution explanation.",
			)
		raise NotImplementedError(
			"Each moral engine must implement assess_case() or evaluate_case()"
		)

	def evaluate_case(self, action: str, premises: PremiseView) -> VerdictType:
		"""Return the authoritative verdict for this rule."""
		return cast(VerdictType, self.assess_case(action, premises).verdict)

	def partial_judgment(
		self,
		action: str,
		supplied: Mapping[str, object],
	) -> Optional[EngineAssessment]:
		"""Return a verdict established by a sufficient supplied subset, or None.

		An engine overrides this only when its own rule has a defensible
		early-conclusion structure (for example, a lexically prior principle
		whose violation is decisive). The hook must use the same branch logic as
		the full rule. ``supplied`` contains exact values for the engine's
		premises; absent keys are not defaulted.
		"""
		return None

	def evaluate(self, action: str, context: MoralContext) -> VerdictType:
		"""Evaluate a complete context through the same decision rule."""
		contract = self.contract
		if contract is None:
			raise NotImplementedError(
				"This engine does not declare a premise contract; implement evaluate_case()."
			)
		premises = contract.premise_from_context(context)
		return self.evaluate_case(action, premises)


__all__ = [
	"DecisionStatus",
	"EngineAssessment",
	"EngineDecision",
	"EngineResult",
	"EngineVerdictError",
	"MoralEngine",
]
