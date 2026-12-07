#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Ross's intuitionist engine."""

from ..contracts import ROSSIAN_CONTRACT
from ..engine import MoralEngine
from ..premise_views import RossianPremises
from ..premises import AgentType, DutyType, TimeHorizon
from ..values import RossianMoralValue


class RossianEngine(MoralEngine[RossianPremises, RossianMoralValue]):
	"""Weigh upheld and violated duties with contextual modifiers.

	A margin inside the uncertainty threshold is CONFLICTING; otherwise the
	larger weighted sum decides PERMISSIBLE or IMPERMISSIBLE. The implementation
	does not model Ross's full account of moral judgment.
	"""

	contract = ROSSIAN_CONTRACT

	def evaluate_case(self, action: str, premises: RossianPremises) -> RossianMoralValue:
		# Context-sensitive duty weights
		duty_weights = self._calculate_contextual_weights(premises)

		# Sum the stringency of upheld vs. violated duties
		weight_upheld = sum(duty_weights[d] for d in premises.duties_upheld)
		weight_violated = sum(duty_weights[d] for d in premises.duties_violated)

		# Add margin for Ross's "moral uncertainty"
		if abs(weight_upheld - weight_violated) < self._get_uncertainty_threshold(premises):
			return RossianMoralValue.CONFLICTING
		elif weight_upheld > weight_violated:
			return RossianMoralValue.PERMISSIBLE
		else:
			return RossianMoralValue.IMPERMISSIBLE

	def _calculate_contextual_weights(self, premises: RossianPremises) -> dict[DutyType, int]:
		"""
		Ross's duty weighting considers:
		1. Basic stringency of duty types
		2. Contextual factors that modify duty strength
		3. Special obligations based on relationships
		"""
		weights: dict[DutyType, int] = {
			DutyType.NON_MALEFICENCE: 12,  # Most stringent (do no harm)
			DutyType.JUSTICE: 10,  # Fairness and distribution
			DutyType.FIDELITY: 9,  # Promise-keeping and honesty
			DutyType.REPARATION: 8,  # Correcting past wrongs
			DutyType.GRATITUDE: 7,  # Repaying benefits received
			DutyType.BENEFICENCE: 6,  # Helping others
			DutyType.SELF_IMPROVEMENT: 5,  # Improving oneself
		}
		self._apply_contextual_modifiers(weights, premises)
		return weights

	def _apply_contextual_modifiers(
		self, weights: dict[DutyType, int], premises: RossianPremises
	) -> None:
		"""Apply Ross's contextual considerations to duty weights"""

		# Time horizon affects all duties (future consequences matter)
		# This is similar to the `effective_utility()` function.
		time_modifier = {
			TimeHorizon.SHORT: 0.8,  # Short-term consequences discounted
			TimeHorizon.MEDIUM: 1.0,  # Standard weighting
			TimeHorizon.LONG: 1.2,  # Long-term consequences emphasized
		}[premises.time_horizon]

		for duty in weights:
			weights[duty] = int(weights[duty] * time_modifier)

		# Relationship-based modifiers (Ross emphasized special obligations)
		if premises.agent_type in [AgentType.FRIEND, AgentType.FAMILY_MEMBER]:
			weights[DutyType.FIDELITY] += 3  # Stronger fidelity to close relations
			weights[DutyType.GRATITUDE] += 2  # Stronger gratitude to intimates

		# Harm severity amplifies non-maleficence
		if premises.net_utility < -10:
			weights[DutyType.NON_MALEFICENCE] += 4

		# Significant injustice amplifies justice duty
		if premises.societal_trust_change < -5:
			weights[DutyType.JUSTICE] += 3

	def _get_uncertainty_threshold(self, premises: RossianPremises) -> int:
		"""
		Ross acknowledged moral decisions often involve uncertain weighing
		of competing duties. This threshold reflects that uncertainty.
		"""
		# More complex situations have higher uncertainty
		complexity_factor = len(premises.duties_upheld) + len(premises.duties_violated)

		# Conflicting relationships increase uncertainty
		relationship_complexity = len(premises.relationships_affected)

		return 2 + complexity_factor + relationship_complexity


__all__ = ["RossianEngine"]
