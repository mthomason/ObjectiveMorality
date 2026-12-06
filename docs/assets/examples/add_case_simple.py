# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Add a minimal case: an action and two duties, with everything else default."""

from morals.moral_context import DutyAssessment, DutyType, MoralContext
from morals.moral_engine import MoralEngineRunner


def main() -> None:
	"""Run the case and print every engine's verdict."""
	case = MoralContext(
		action_description="Returned a lost wallet with the cash still inside.",
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.FIDELITY, DutyType.BENEFICENCE],
			duties_violated=[],
		),
	)
	results = MoralEngineRunner().run_engines("returned_wallet", case)
	print("Action:", case.action_description)
	for name, result in results.items():
		print(f"{name}: {result['value_str']} ({result['core'].name})")


if __name__ == "__main__":
	main()
