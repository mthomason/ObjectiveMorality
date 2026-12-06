#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The utilitarian engine."""

from ..engine import MoralEngine
from ..premises import MoralContext
from ..values import PhilosophicalMoralValue, UtilitarianMoralValue


class UtilitarianEngine(MoralEngine):
	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		"""
		Action is right if net flourishing > 0
		"""
		net_value: int = context.consequences.effective_utility()
		if net_value == 0:
			net_value = context.consequences.net_flourishing

		if net_value > 0:
			return UtilitarianMoralValue.PERMISSIBLE
		elif net_value < 0:
			return UtilitarianMoralValue.IMPERMISSIBLE
		else:
			return UtilitarianMoralValue.NEUTRAL


__all__ = ["UtilitarianEngine"]
