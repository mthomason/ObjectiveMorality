#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The shared shape of an engine's verdict and the engine abstraction."""

from dataclasses import dataclass
from enum import Enum
from typing import ClassVar, Generic, Optional, TypedDict, TypeVar

from .contracts import EngineContract
from .premises import MoralContext
from .values import MoralValue, PhilosophicalMoralValue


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
class EngineDecision:
	"""One selected engine's outcome, determined or undetermined."""

	engine_id: str
	display_name: str
	status: DecisionStatus
	value: Optional[PhilosophicalMoralValue] = None
	missing: tuple[str, ...] = ()
	constrained: tuple[str, ...] = ()
	inapplicable: tuple[str, ...] = ()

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
		if self.status is DecisionStatus.DETERMINED:
			if not isinstance(self.value, PhilosophicalMoralValue):
				raise TypeError("a determined decision needs a PhilosophicalMoralValue")
			if self.missing or self.constrained or self.inapplicable:
				raise ValueError("a determined decision cannot carry unresolved premises")
		else:
			if self.value is not None:
				raise ValueError("an undetermined decision cannot carry a verdict")
			if not (self.missing or self.constrained or self.inapplicable):
				raise ValueError("an undetermined decision needs a reason")

	@classmethod
	def _from_validated(
		cls,
		engine_id: str,
		display_name: str,
		value: Optional[PhilosophicalMoralValue] = None,
		missing: tuple[str, ...] = (),
		constrained: tuple[str, ...] = (),
		inapplicable: tuple[str, ...] = (),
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

	An engine implements :meth:`evaluate_case` and declares the view type and
	contract as class attributes. The inherited :meth:`evaluate` is only the
	complete-context compatibility path: it projects the bound leaves from a
	:class:`MoralContext` into that view and calls the same rule.
	"""

	contract: ClassVar[Optional[EngineContract]] = None

	def evaluate_case(self, action: str, premises: PremiseView) -> VerdictType:
		"""Apply this tradition's rule to its typed premises.

		The view is trusted: it must satisfy the engine contract's annotation
		and must not be changed while the rule runs. Use
		:meth:`EngineContract.premise_from_context` when input must be
		validated and frozen first.
		"""
		raise NotImplementedError("Each moral engine must implement evaluate_case()")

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
	"EngineDecision",
	"EngineResult",
	"EngineVerdictError",
	"MoralEngine",
]
