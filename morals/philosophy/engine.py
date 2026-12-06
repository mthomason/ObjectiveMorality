#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The shared shape of an engine's verdict and the engine abstraction."""

from typing import TypedDict

from .premises import MoralContext
from .values import MoralValue, PhilosophicalMoralValue


class EngineResult(TypedDict):
	"""The public result entry for one engine."""

	value_obj: PhilosophicalMoralValue
	value_str: str
	quality: str
	core: MoralValue


class MoralEngine:
	"""The one method every ethical tradition implements."""

	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		raise NotImplementedError("Each moral engine must implement evaluate()")


__all__ = ["EngineResult", "MoralEngine"]
