# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Reproduce the corrected Care model, the Rawlsian proxy, and Nietzschean observations.

Run from a checkout, or with the package installed::

    python3 research_engines.py

The printed transcript backs the care-ethics, Rawlsian-proxy, shared-trust, and
Nietzschean findings in ``docs/research/experiments.md``. The legacy
``RawlsianEngine`` remains the trust-proxy reference in this example; the
corrected institutional engine is ``RawlsianJusticeAsFairnessEngine``.
"""

from morals import (
	Agent,
	AgentType,
	Consequences,
	ContractualistEngine,
	CooperativeOutcome,
	DutyAssessment,
	EthicsOfCareEngine,
	ImpactSubject,
	MoralContext,
	MoralEngineRunner,
	NietzscheanEngine,
	RawlsianEngine,
	RelationshipImpact,
	RelationshipType,
	TrustImpact,
	build_result_document,
	bundled_case_names,
	load_bundled_case,
)

CARE = EthicsOfCareEngine()
RAWLS = RawlsianEngine()
CONTRACT = ContractualistEngine()
NIETZSCHE = NietzscheanEngine()


def care_context(
	relationship: RelationshipType,
	impact: RelationshipImpact,
	individual_impact: dict[ImpactSubject, int],
) -> MoralContext:
	"""Build a context with a directed relation and a particular impact."""
	return MoralContext(
		action_description="the agent does the thing",
		consequences=Consequences(
			net_flourishing=0,
			net_utility=0,
			individual_impact=individual_impact,
		),
		cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=0),
		trust_impact=TrustImpact(
			breach=False,
			relationships_affected=[relationship],
			impact_type=[impact],
		),
		agent=Agent(agent_type=AgentType.STRANGER),
		duty_assessment=DutyAssessment(),
	)


def print_identity() -> None:
	"""Print the package version and engine revision under test."""
	runner = MoralEngineRunner()
	results = runner.run_engines("probe", MoralContext())
	document = build_result_document("probe", MoralContext(), results, runner.consistency_log)
	print("Engine version:", document["engine"]["version"])
	print("Engine revision:", document["engine"]["revision"])


def main() -> None:
	"""Print the three observation tables."""
	print_identity()
	print()
	print("Ethics of Care: particular impact on the cared-for:")
	for label, relationship, impact, individual_impact in (
		(
			"child served",
			RelationshipType.PARENT_CHILD,
			RelationshipImpact.NURTURES,
			{ImpactSubject.CHILD: 2},
		),
		(
			"child harmed",
			RelationshipType.PARENT_CHILD,
			RelationshipImpact.WEAKENS,
			{ImpactSubject.CHILD: -2},
		),
		(
			"no particular service",
			RelationshipType.FRIEND_FRIEND,
			RelationshipImpact.NURTURES,
			{},
		),
	):
		print(
			"  {:22} -> {}".format(
				label,
				CARE.evaluate(
					"probe",
					care_context(relationship, impact, individual_impact),
				).name,
			)
		)
	print()
	print("Rawlsian and Contractualist share the trust premise:")
	for label, trust, breach in (
		("trust 0,  no breach", 0, False),
		("trust -1, no breach", -1, False),
		("trust 0,  breach", 0, True),
		("trust +5, no breach", 5, False),
	):
		context = MoralContext(
			cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=trust),
			trust_impact=TrustImpact(breach=breach),
		)
		print(
			"  {:20} Rawlsian={:6} Contractualist={}".format(
				label,
				RAWLS.evaluate("probe", context).name,
				CONTRACT.evaluate("probe", context).name,
			)
		)
	print()
	print("Nietzschean over the public bundled cases (suicide excluded):")
	counts: dict[str, int] = {}
	for name in bundled_case_names():
		if name == "suicide":
			continue
		value = NIETZSCHE.evaluate(name, load_bundled_case(name)).name
		counts[value] = counts.get(value, 0) + 1
	for value in sorted(counts):
		print("  {}: {}".format(value, counts[value]))
	print()
	print("Empty context (absence of adverse premises reads as positive):")
	runner = MoralEngineRunner()
	for name, result in runner.run_engines("probe", MoralContext()).items():
		print("  {:15} {:22} core={}".format(name, result["value_str"], result["core"].name))


if __name__ == "__main__":
	main()
