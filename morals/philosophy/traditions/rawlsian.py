#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rawls's justice-as-fairness engine."""

from ..engine import MoralEngine
from ..premises import MoralContext
from ..values import PhilosophicalMoralValue, RawlsianMoralValue


class RawlsianEngine(MoralEngine):
	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		# An action is unjust if it increases inequality or harms the least advantaged.
		# We use `societal_trust_change` as a proxy for social stability/justice.
		if context.cooperative_outcome.societal_trust_change < 0:
			return RawlsianMoralValue.UNJUST
		else:
			return RawlsianMoralValue.JUST


__all__ = ["RawlsianEngine"]
