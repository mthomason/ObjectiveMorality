#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Scanlon-style contractualist engine."""

from ..engine import MoralEngine
from ..premises import MoralContext
from ..values import ContractualistMoralValue, PhilosophicalMoralValue


class ContractualistEngine(MoralEngine):
	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		"""
		Action is wrong if reasonable persons behind a veil of ignorance
		would reject the rule permitting it.
		"""
		if context.trust_impact.breach or context.cooperative_outcome.societal_trust_change < 0:
			return ContractualistMoralValue.IMPERMISSIBLE
		return ContractualistMoralValue.PERMISSIBLE


__all__ = ["ContractualistEngine"]
