#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Kant's deontological engine."""

from ..contracts import KANTIAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import KantianPremises
from ..values import KantianMoralValue


class KantianEngine(MoralEngine[KantianPremises, KantianMoralValue]):
	"""Action is wrong if universalizing it causes contradiction."""

	contract = KANTIAN_CONTRACT

	def evaluate_case(self, action: str, premises: KantianPremises) -> KantianMoralValue:
		if premises.self_collapse or premises.contradiction_in_will:
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE


__all__ = ["KantianEngine"]
