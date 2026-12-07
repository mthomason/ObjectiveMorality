#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The shared shape of an engine's verdict and the engine abstraction."""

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


__all__ = ["EngineResult", "MoralEngine"]
