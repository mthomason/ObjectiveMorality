#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Human-readable rendering for the demo. No engine logic lives here."""

from ..philosophy.engine import EngineResult
from ..philosophy.premises import MoralContext
from ..philosophy.values import MoralValue

RULE_SCOPE_NOTE = (
	"Verdicts apply the implemented computational rules to the supplied premises. "
	"They are not independent proof of a tradition's philosophical claims."
)


def display_consistency_report(consistency_log: list[str]) -> None:
	"""Display any detected consistency issues"""
	if consistency_log:
		print(f"\n{'!' * 80}")
		print("CROSS-ENGINE CONSISTENCY REPORT:")
		print("Please note, these are not errors.")
		print(f"{'!' * 80}")
		for issue in consistency_log:
			print(f"• {issue}")


def display_results(action: str, context: MoralContext, results: dict[str, EngineResult]) -> None:
	"""Display the results with context information for better understanding."""
	print(f"\n{'=' * 80}")
	print(f"MORAL ANALYSIS: {action.upper()}")
	print(f"{'=' * 80}")

	# Display context information first
	print("\nCONTEXT:")
	print(f"  Action: {context.action_description}")
	print(
		f"  Universalization: Self-collapse={context.universalized_result.self_collapse}, "
		f"Contradiction={context.universalized_result.contradiction_in_will}"
	)
	print(
		f"  Consequences: Net flourishing={context.consequences.net_flourishing}, "
		f"Net utility={context.consequences.net_utility}"
	)
	print(f"  Time horizon: {context.consequences.time_horizon.name}")
	print(f"  Power expression: {context.consequences.power_expression}")
	print(
		f"  Cooperative outcome: Stable={context.cooperative_outcome.stable}, "
		f"Trust change={context.cooperative_outcome.societal_trust_change}"
	)
	print(
		f"  Trust impact: Breach={context.trust_impact.breach}, "
		f"Relationships affected={[r.name for r in context.trust_impact.relationships_affected]}"
	)
	print(
		f"  Agent: Type={context.agent.agent_type.name}, "
		f"Virtues={[v.name for v in context.agent.virtues]}, "
		f"Vices={[v.name for v in context.agent.vices]}"
	)
	print(
		f"  Duties: Upheld={[d.name for d in context.duty_assessment.duties_upheld]}, "
		f"Violated={[d.name for d in context.duty_assessment.duties_violated]}"
	)

	# Individual impacts (if any)
	if context.consequences.individual_impact:
		print("  Individual impacts:")
		for entity, impact in context.consequences.individual_impact.items():
			print(f"	{entity}: {impact:+d}")

	# Group by core moral value ENUM for quick overview
	core_groups: dict[MoralValue, list[str]] = {
		MoralValue.GOOD: [],
		MoralValue.BAD: [],
		MoralValue.NEUTRAL: [],
	}

	for philosopher, data in results.items():
		core_value = data["core"]
		core_groups[core_value].append(f"  {philosopher:.<25}: {data['value_str']}")

	print(f"\n{'─' * 80}")
	print("CORE VERDICT SUMMARY:")
	print(f"{'─' * 80}")
	print(f"✓ GOOD ({len(core_groups[MoralValue.GOOD])}):")
	for item in core_groups[MoralValue.GOOD]:
		print(f"   {item}")

	print(f"\n✗ BAD ({len(core_groups[MoralValue.BAD])}):")
	for item in core_groups[MoralValue.BAD]:
		print(f"   {item}")

	neutral_count = len(core_groups[MoralValue.NEUTRAL])
	if neutral_count > 0:
		print(f"\n~ NEUTRAL ({neutral_count}):")
		for item in core_groups[MoralValue.NEUTRAL]:
			print(f"   {item}")

	print(f"\n{'─' * 80}")
	print("DETAILED ANALYSIS:")
	print(f"{'─' * 80}")

	for philosopher, data in results.items():
		print(f"\n{philosopher}:")
		print(f"  Verdict: {data['value_str']}")
		print(f"  Meaning: {data['quality']}")
		print(f"  Core: {data['core'].name}")

	# Optional: Show the core moral value mapping
	print(f"\n{'─' * 80}")
	print("CORE MORAL VALUE MAPPING:")
	print(f"{'─' * 80}")
	core_summary: dict[MoralValue, list[str]] = {}
	for philosopher, data in results.items():
		core_value = data["core"]
		if core_value not in core_summary:
			core_summary[core_value] = []
		core_summary[core_value].append(philosopher)

	for core_value, philosophers in core_summary.items():
		print(f"{core_value.name}: {', '.join(philosophers)}")

	print("\nINTERPRETATION:")
	print(f"  {RULE_SCOPE_NOTE}")


__all__ = ["RULE_SCOPE_NOTE", "display_consistency_report", "display_results"]
