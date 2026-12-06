# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the library-shift case after the friend releases you from the promise."""

from pathlib import Path

from morals.moral_context import Agent, AgentType, DutyAssessment, DutyType, MoralContext
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

ROOT = Path(__file__).resolve().parent


def build_case() -> MoralContext:
	"""Describe the same story, with the promise discharged."""
	return MoralContext(
		action_description=(
			"I promised to cover a friend's library shift. "
			"My friend released me from the promise, so I left to help a classmate study."
		),
		agent=Agent(agent_type=AgentType.FRIEND),
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.BENEFICENCE],
			duties_violated=[],
		),
	)


def main() -> None:
	"""Run the released case, print the Rossian verdict, and save the inputs."""
	case = build_case()
	runner = MoralEngineRunner()
	results = runner.run_engines("library_shift_released", case)
	print("Rossian:", results["Rossian"]["value_str"])
	print("Comparison group:", results["Rossian"]["core"].name)

	manager = MoralContextManager(ROOT / "moral_data")
	saved = manager.save_context(case, "my_released_shift")
	print("Saved:", Path(saved).relative_to(ROOT))


if __name__ == "__main__":
	main()
