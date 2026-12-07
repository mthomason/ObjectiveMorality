# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Reproduce the Rossian monotonicity and uncertainty-threshold observations.

Run from a checkout, or with the package installed::

    python3 research_rossian.py

The printed transcript backs Finding 3 of ``docs/research/experiments.md``:
adding a duty to a side is monotone in the core verdict order, adding a
relationship can move a definite verdict toward CONFLICTING, and the
uncertainty threshold counts duties and relationships.
"""

from itertools import combinations
from typing import Optional

from morals import (
	Agent,
	AgentType,
	Consequences,
	CooperativeOutcome,
	DutyAssessment,
	DutyType,
	MoralContext,
	MoralEngineRunner,
	RelationshipType,
	RossianEngine,
	TimeHorizon,
	TrustImpact,
	build_result_document,
)

DUTIES = list(DutyType)
CORE = {"IMPERMISSIBLE": 0, "CONFLICTING": 1, "PERMISSIBLE": 2}
ENGINE = RossianEngine()


def build(
	upheld: list[DutyType],
	violated: list[DutyType],
	horizon: TimeHorizon = TimeHorizon.MEDIUM,
	agent: AgentType = AgentType.STRANGER,
	relationships: Optional[list[RelationshipType]] = None,
	net_utility: int = 0,
	trust_change: int = 0,
) -> MoralContext:
	"""Build a context in which only the duty assessment and listed fields vary."""
	return MoralContext(
		consequences=Consequences(net_flourishing=0, net_utility=net_utility, time_horizon=horizon),
		cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=trust_change),
		trust_impact=TrustImpact(relationships_affected=list(relationships or [])),
		agent=Agent(agent_type=agent),
		duty_assessment=DutyAssessment(duties_upheld=list(upheld), duties_violated=list(violated)),
	)


def verdict(
	upheld: list[DutyType],
	violated: list[DutyType],
	horizon: TimeHorizon = TimeHorizon.MEDIUM,
	agent: AgentType = AgentType.STRANGER,
	relationships: Optional[list[RelationshipType]] = None,
	net_utility: int = 0,
	trust_change: int = 0,
) -> str:
	"""Return the Rossian verdict name for one duty assessment."""
	context = build(upheld, violated, horizon, agent, relationships, net_utility, trust_change)
	return ENGINE.evaluate("probe", context).name


def core(verdict_name: str) -> int:
	"""Map a verdict name to its position in the core GOOD/BAD/NEUTRAL order."""
	return CORE[verdict_name]


def print_identity() -> None:
	"""Print the package version and engine revision under test."""
	runner = MoralEngineRunner()
	results = runner.run_engines("probe", MoralContext())
	document = build_result_document("probe", MoralContext(), results, runner.consistency_log)
	print("Engine version:", document["engine"]["version"])
	print("Engine revision:", document["engine"]["revision"])


def count_violations() -> list[tuple[str, int, int]]:
	"""Exhaustively check core-order monotonicity over every pair of duty sets."""
	subsets = [
		frozenset(item) for size in range(len(DUTIES) + 1) for item in combinations(DUTIES, size)
	]
	contexts = (
		("MEDIUM/stranger", TimeHorizon.MEDIUM, AgentType.STRANGER, 0, 0),
		("SHORT/friend", TimeHorizon.SHORT, AgentType.FRIEND, 0, 0),
		("LONG/family + harm/trust modifiers", TimeHorizon.LONG, AgentType.FAMILY_MEMBER, -20, -10),
	)
	results: list[tuple[str, int, int]] = []
	for label, horizon, agent, net_utility, trust_change in contexts:
		upheld_violations = 0
		violated_violations = 0
		for upheld in subsets:
			for violated in subsets:
				base = core(
					verdict(
						list(upheld),
						list(violated),
						horizon,
						agent,
						None,
						net_utility,
						trust_change,
					)
				)
				for duty in DUTIES:
					if duty not in upheld:
						after = core(
							verdict(
								list(upheld | {duty}),
								list(violated),
								horizon,
								agent,
								None,
								net_utility,
								trust_change,
							)
						)
						if after < base:
							upheld_violations += 1
					if duty not in violated:
						after = core(
							verdict(
								list(upheld),
								list(violated | {duty}),
								horizon,
								agent,
								None,
								net_utility,
								trust_change,
							)
						)
						if after > base:
							violated_violations += 1
		results.append((label, upheld_violations, violated_violations))
	return results


def main() -> None:
	"""Print the identity, the monotonicity check, and the threshold examples."""
	print_identity()
	print()
	print("Monotonicity (core order IMPERMISSIBLE < CONFLICTING < PERMISSIBLE):")
	for label, upheld_violations, violated_violations in count_violations():
		print(f"  {label}: upheld-add {upheld_violations}, violated-add {violated_violations}")
	print()
	beneficence = [DutyType.BENEFICENCE]
	non_maleficence = [DutyType.NON_MALEFICENCE]
	print("Uncertainty threshold (2 + duties + relationships):")
	print("  empty ->", verdict([], []))
	print("  BENEFICENCE vs NON_MALEFICENCE ->", verdict(beneficence, non_maleficence))
	print(
		"  BENEFICENCE case, plus SELF_IMPROVEMENT upheld ->",
		verdict(beneficence + [DutyType.SELF_IMPROVEMENT], non_maleficence),
	)
	print(
		"  BENEFICENCE case, plus three FRIEND relationships ->",
		verdict(beneficence, non_maleficence, relationships=[RelationshipType.FRIEND_FRIEND] * 3),
	)
	print()
	print("Adding relationships can lower a definite verdict:")
	print(
		"  FIDELITY vs SELF_IMPROVEMENT ->",
		verdict([DutyType.FIDELITY], [DutyType.SELF_IMPROVEMENT]),
	)
	print(
		"  FIDELITY case, plus three FRIEND relationships ->",
		verdict(
			[DutyType.FIDELITY],
			[DutyType.SELF_IMPROVEMENT],
			relationships=[RelationshipType.FRIEND_FRIEND] * 3,
		),
	)


if __name__ == "__main__":
	main()
