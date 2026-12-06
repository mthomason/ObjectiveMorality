# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the original library-shift case and save its premises as JSON.

Run this from the project folder, or copy it beside ``README.md`` so the
``morals`` package is importable.
"""

from pathlib import Path

from morals.moral_context import Agent, AgentType, DutyAssessment, DutyType, MoralContext
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

ROOT = Path(__file__).resolve().parent


def build_case() -> MoralContext:
	"""Describe the original promise and the two competing duties."""
	return MoralContext(
		action_description=(
			"I promised to cover a friend's library shift. "
			"I left to help a classmate study, without arranging cover."
		),
		agent=Agent(agent_type=AgentType.FRIEND),
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.BENEFICENCE],
			duties_violated=[DutyType.FIDELITY],
		),
	)


def main() -> None:
	"""Run the case, print the Rossian verdict, and save the inputs."""
	case = build_case()
	runner = MoralEngineRunner()
	results = runner.run_engines("library_shift", case)
	print("Rossian:", results["Rossian"]["value_str"])
	print("Comparison group:", results["Rossian"]["core"].name)

	manager = MoralContextManager(ROOT / "moral_data")
	saved = manager.save_context(case, "my_library_shift")
	print("Saved:", Path(saved).relative_to(ROOT))


if __name__ == "__main__":
	main()
