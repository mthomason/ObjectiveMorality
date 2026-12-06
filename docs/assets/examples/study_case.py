# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

from morals.moral_context import Agent, AgentType, DutyAssessment, DutyType, MoralContext
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

case = MoralContext(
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

runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
print("Rossian:", results["Rossian"]["value_str"])
print("Comparison group:", results["Rossian"]["core"].name)

files = MoralContextManager()
print("Saved:", files.save_context(case, "my_library_shift"))
