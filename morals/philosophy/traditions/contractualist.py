#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Scanlon-style contractualist engine."""

from ..contracts import CONTRACTUALIST_CONTRACT
from ..engine import MoralEngine
from ..premise_views import ContractualistPremises
from ..values import ContractualistMoralValue


class ContractualistEngine(MoralEngine[ContractualistPremises, ContractualistMoralValue]):
	"""Action is wrong if reasonable persons behind a veil of ignorance
	would reject the rule permitting it.
	"""

	contract = CONTRACTUALIST_CONTRACT

	def evaluate_case(
		self, action: str, premises: ContractualistPremises
	) -> ContractualistMoralValue:
		if premises.breach or premises.societal_trust_change < 0:
			return ContractualistMoralValue.IMPERMISSIBLE
		return ContractualistMoralValue.PERMISSIBLE


__all__ = ["ContractualistEngine"]
