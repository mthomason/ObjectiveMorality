#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Aristotle's virtue-ethics engine."""

from ..contracts import ARISTOTELIAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import AristotelianPremises
from ..premises import TimeHorizon, effective_utility
from ..values import AristotelianMoralValue


class AristotelianEngine(MoralEngine[AristotelianPremises, AristotelianMoralValue]):
	"""Classify an action from flourishing, utility, stability, and character lists.

	The implementation maps those proxies to Aristotle's four character states.
	It does not model practical wisdom, habituation, or the mean directly.
	"""

	contract = ARISTOTELIAN_CONTRACT

	def evaluate_case(self, action: str, premises: AristotelianPremises) -> AristotelianMoralValue:
		net_flourishing: int = premises.net_flourishing
		stable: bool = premises.stable
		has_virtues: bool = len(premises.virtues) > 0
		has_vices: bool = len(premises.vices) > 0

		# Long-term negative consequences might indicate vice even if short-term looks good
		if (
			premises.net_flourishing > 0
			and premises.time_horizon == TimeHorizon.SHORT
			and effective_utility(premises.net_utility, premises.time_horizon) < 0
		):
			return AristotelianMoralValue.INCONTINENT  # Short-sighted action

		if net_flourishing < 0 and not stable:
			return AristotelianMoralValue.VICIOUS
		elif net_flourishing < 0:
			if has_vices:
				return AristotelianMoralValue.VICIOUS
			else:
				return AristotelianMoralValue.INCONTINENT
		elif net_flourishing > 0 and stable:
			if has_virtues and not has_vices:
				return AristotelianMoralValue.VIRTUOUS
			else:
				return AristotelianMoralValue.CONTINENT
		elif net_flourishing > 0 and not stable:
			if has_virtues:
				return AristotelianMoralValue.CONTINENT
			else:
				return AristotelianMoralValue.INCONTINENT
		else:  # net_flourishing == 0
			if stable:
				return AristotelianMoralValue.CONTINENT
			else:
				return AristotelianMoralValue.INCONTINENT


__all__ = ["AristotelianEngine"]
