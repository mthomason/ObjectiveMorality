# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Reproduce the Rossian monotonicity and uncertainty-threshold observations.

Run from a checkout, or with the package installed::

    python3 research_rossian.py

The printed transcript backs Finding 3 of ``docs/research/experiments.md``:
the engine is monotone in the core verdict order when a duty is added, and
the uncertainty threshold counts duties and relationships.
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
) -> MoralContext:
	"""Build a context in which only the duty assessment and listed fields vary."""
	return MoralContext(
		consequences=Consequences(net_flourishing=0, net_utility=0, time_horizon=horizon),
		cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=0),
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
) -> str:
	"""Return the Rossian verdict name for one duty assessment."""
	return ENGINE.evaluate("probe", build(upheld, violated, horizon, agent, relationships)).name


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


def count_violations() -> tuple[int, int]:
	"""Exhaustively check core-order monotonicity over every pair of duty sets."""
	subsets = [
		frozenset(item) for size in range(len(DUTIES) + 1) for item in combinations(DUTIES, size)
	]
	contexts = (
		(TimeHorizon.MEDIUM, AgentType.STRANGER),
		(TimeHorizon.SHORT, AgentType.FRIEND),
	)
	upheld_violations = 0
	violated_violations = 0
	for horizon, agent in contexts:
		for upheld in subsets:
			for violated in subsets:
				base = core(verdict(list(upheld), list(violated), horizon, agent))
				for duty in DUTIES:
					if duty not in upheld:
						after = core(verdict(list(upheld | {duty}), list(violated), horizon, agent))
						if after < base:
							upheld_violations += 1
					if duty not in violated:
						after = core(verdict(list(upheld), list(violated | {duty}), horizon, agent))
						if after > base:
							violated_violations += 1
	return upheld_violations, violated_violations


def main() -> None:
	"""Print the identity, the monotonicity check, and the threshold examples."""
	print_identity()
	upheld_violations, violated_violations = count_violations()
	print()
	print("Monotonicity (core order IMPERMISSIBLE < CONFLICTING < PERMISSIBLE):")
	print("  upheld-add core-order violations:", upheld_violations)
	print("  violated-add core-order violations:", violated_violations)
	print()
	beneficence = [DutyType.BENEFICENCE]
	non_maleficence = [DutyType.NON_MALEFICENCE]
	print("Uncertainty threshold (2 + duties + relationships):")
	print("  empty ->", verdict([], []))
	print("  BENEFICENCE vs NON_MALEFICENCE ->", verdict(beneficence, non_maleficence))
	print(
		"  plus SELF_IMPROVEMENT upheld ->",
		verdict(beneficence + [DutyType.SELF_IMPROVEMENT], non_maleficence),
	)
	print(
		"  same duties, three FRIEND relationships ->",
		verdict(
			beneficence,
			non_maleficence,
			relationships=[RelationshipType.FRIEND_FRIEND] * 3,
		),
	)


if __name__ == "__main__":
	main()
