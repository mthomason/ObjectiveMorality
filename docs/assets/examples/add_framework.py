# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Add a custom Stoic engine and register it on one runner."""

from enum import auto

from morals.moral_context import DutyAssessment, DutyType, MoralContext
from morals.moral_engine import MoralEngine, MoralEngineRunner
from morals.moral_value import MoralValue, PhilosophicalMoralValue


class StoicMoralValue(PhilosophicalMoralValue):
	"""A small verdict type for the example engine."""

	VIRTUOUS = auto()
	VICIOUS = auto()
	INDIFFERENT = auto()

	def to_core(self) -> MoralValue:
		if self == StoicMoralValue.VIRTUOUS:
			return MoralValue.GOOD
		if self == StoicMoralValue.VICIOUS:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self == StoicMoralValue.VIRTUOUS:
			return "Accords with virtue and a well-ordered life"
		if self == StoicMoralValue.VICIOUS:
			return "Corrupts character or undermines flourishing"
		return "Outside the agent's control; morally indifferent"


class StoicEngine(MoralEngine):
	"""A deliberately simple engine that reads only flourishing and stability."""

	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		if context.consequences.net_flourishing < 0:
			return StoicMoralValue.VICIOUS
		if context.consequences.net_flourishing > 0 and context.cooperative_outcome.stable:
			return StoicMoralValue.VIRTUOUS
		return StoicMoralValue.INDIFFERENT


def main() -> None:
	"""Register the engine for this runner only and print its verdict."""
	case = MoralContext(
		action_description="Returned a lost wallet with the cash still inside.",
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.BENEFICENCE],
			duties_violated=[],
		),
	)
	runner = MoralEngineRunner()
	runner.register_engine("Stoic", StoicEngine())
	results = runner.run_engines("returned_wallet", case)
	print("Stoic:", results["Stoic"]["value_str"], f"({results['Stoic']['core'].name})")


if __name__ == "__main__":
	main()
