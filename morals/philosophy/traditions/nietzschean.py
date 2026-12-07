#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Nietzsche's engine: master and slave moralities, will to power."""

from ..contracts import NIETZSCHEAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import NietzscheanPremises
from ..values import NietzscheanMoralValue


class NietzscheanEngine(MoralEngine[NietzscheanPremises, NietzscheanMoralValue]):
	"""Authentic Nietzschean evaluation based on:

	1. Does the action express will to power or will to weakness?
	2. Is it active/creative or reactive/resentful?
	3. Does it affirm or deny life?
	4. Does it originate from strength or fear?
	"""

	contract = NIETZSCHEAN_CONTRACT

	def evaluate_case(self, action: str, premises: NietzscheanPremises) -> NietzscheanMoralValue:
		# Nietzschean analysis of the action's character
		is_active = premises.power_expression > 2 and not premises.breach

		is_reactive = premises.breach or premises.power_expression < 0

		is_life_affirming = premises.net_flourishing > 0 or premises.power_expression > 5

		is_life_denying = premises.net_flourishing < -5 or premises.societal_trust_change < -3

		originates_from_strength = premises.power_expression > 3 and len(premises.virtues) > len(
			premises.vices
		)

		originates_from_fear = premises.power_expression < 0 or not premises.stable

		# Master morality: active, creative, life-affirming, from strength
		if is_active and is_life_affirming and originates_from_strength:
			return NietzscheanMoralValue.MASTER_GOOD

		# Slave morality: reactive, resentful, life-denying, from fear/weakness
		elif is_reactive and is_life_denying and originates_from_fear:
			return NietzscheanMoralValue.SLAVE_BAD

		# Borderline cases that might align with slave morality's "good"
		elif not premises.breach and premises.net_flourishing >= 0:
			return NietzscheanMoralValue.SLAVE_GOOD

		else:
			# Truly ambiguous or complex cases
			return NietzscheanMoralValue.SLAVE_BAD  # Default skeptical position


__all__ = ["NietzscheanEngine"]
