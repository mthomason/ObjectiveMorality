#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rawls's justice-as-fairness engine."""

from ..contracts import RAWLSIAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import RawlsianPremises
from ..values import RawlsianMoralValue


class RawlsianEngine(MoralEngine[RawlsianPremises, RawlsianMoralValue]):
	"""An action is unjust when societal trust change is negative; otherwise just.

	The implementation is a sign test on one trust proxy. It does not compare
	distributions or directly evaluate the position of the least advantaged.
	"""

	contract = RAWLSIAN_CONTRACT

	def evaluate_case(self, action: str, premises: RawlsianPremises) -> RawlsianMoralValue:
		if premises.societal_trust_change < 0:
			return RawlsianMoralValue.UNJUST
		else:
			return RawlsianMoralValue.JUST


__all__ = ["RawlsianEngine"]
