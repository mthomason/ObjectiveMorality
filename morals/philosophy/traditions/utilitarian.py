#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The utilitarian engine."""

from ..contracts import UTILITARIAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import UtilitarianPremises
from ..premises import effective_utility
from ..values import UtilitarianMoralValue


class UtilitarianEngine(MoralEngine[UtilitarianPremises, UtilitarianMoralValue]):
	"""Discounted net utility decides the verdict, with a flourishing fallback.

	If time-discounted net utility is not zero, its sign gives PERMISSIBLE,
	IMPERMISSIBLE, or NEUTRAL. When it truncates to exactly zero, net
	flourishing decides instead.
	"""

	contract = UTILITARIAN_CONTRACT

	def evaluate_case(self, action: str, premises: UtilitarianPremises) -> UtilitarianMoralValue:
		net_value: int = effective_utility(premises.net_utility, premises.time_horizon)
		if net_value == 0:
			net_value = premises.net_flourishing

		if net_value > 0:
			return UtilitarianMoralValue.PERMISSIBLE
		elif net_value < 0:
			return UtilitarianMoralValue.IMPERMISSIBLE
		else:
			return UtilitarianMoralValue.NEUTRAL


__all__ = ["UtilitarianEngine"]
