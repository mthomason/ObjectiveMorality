# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Add a case that sets every field, save it, reload it, and compare verdicts."""

from pathlib import Path

from morals.moral_context import (
	Agent,
	AgentType,
	Consequences,
	CooperativeOutcome,
	DutyAssessment,
	DutyType,
	ImpactSubject,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	TrustImpact,
	UniversalizedResult,
	Virtue,
)
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

ROOT = Path(__file__).resolve().parent


def build_case() -> MoralContext:
	"""Return a fully specified case with no default premises left implicit."""
	return MoralContext(
		action_description=(
			"A pharmacist refused to fill a prescription for a customer who "
			"appeared intoxicated and could not answer safety questions, then "
			"arranged a follow-up call with the prescriber."
		),
		universalized_result=UniversalizedResult(
			self_collapse=False,
			contradiction_in_will=False,
		),
		consequences=Consequences(
			net_flourishing=5,
			net_utility=6,
			power_expression=2,
			time_horizon=TimeHorizon.LONG,
			individual_impact={
				ImpactSubject.AGENT: 2,
				ImpactSubject.STRANGER: 5,
			},
		),
		cooperative_outcome=CooperativeOutcome(
			stable=True,
			societal_trust_change=2,
		),
		trust_impact=TrustImpact(
			breach=False,
			relationships_affected=[RelationshipType.PROFESSIONAL_CLIENT],
			impact_type=[RelationshipImpact.BUILDS_TRUST],
		),
		agent=Agent(
			agent_type=AgentType.STRANGER,
			virtues=[Virtue.JUSTICE, Virtue.COMPASSION],
			vices=[],
		),
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.NON_MALEFICENCE, DutyType.BENEFICENCE],
			duties_violated=[],
		),
	)


def main() -> None:
	"""Save, reload, and prove the verdicts survive the round trip."""
	case = build_case()
	runner = MoralEngineRunner()
	before = runner.run_engines("my_full_case", case)

	manager = MoralContextManager(ROOT / "moral_data")
	saved = manager.save_context(case, "my_full_case")
	reloaded = manager.load_context("my_full_case")
	after = runner.run_engines("my_full_case", reloaded)

	before_verdicts = {name: result["value_str"] for name, result in before.items()}
	after_verdicts = {name: result["value_str"] for name, result in after.items()}
	print("Rossian:", before["Rossian"]["value_str"], f"({before['Rossian']['core'].name})")
	print("Saved:", Path(saved).relative_to(ROOT))
	print("Reloaded verdicts match:", before_verdicts == after_verdicts)


if __name__ == "__main__":
	main()
