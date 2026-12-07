#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Kant's deontological engine."""

from ..contracts import KANTIAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import KantianPremises
from ..values import KantianMoralValue


class KantianEngine(MoralEngine[KantianPremises, KantianMoralValue]):
	"""Impermissible when universalization self-collapses or contradicts the will.

	Otherwise the action is permissible. Both premises are supplied by the case;
	the engine does not derive them from the action description.
	"""

	contract = KANTIAN_CONTRACT

	def evaluate_case(self, action: str, premises: KantianPremises) -> KantianMoralValue:
		if premises.self_collapse or premises.contradiction_in_will:
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE


__all__ = ["KantianEngine"]
