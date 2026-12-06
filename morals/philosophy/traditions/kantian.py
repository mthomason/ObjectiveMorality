#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Kant's deontological engine."""

from ..engine import MoralEngine
from ..premises import MoralContext
from ..values import KantianMoralValue, PhilosophicalMoralValue


class KantianEngine(MoralEngine):
	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		"""
		Action is wrong if universalizing it causes contradiction.
		"""
		if (
			context.universalized_result.self_collapse
			or context.universalized_result.contradiction_in_will
		):
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE


__all__ = ["KantianEngine"]
