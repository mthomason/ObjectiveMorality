# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Probe the canonical comparative act-utilitarian rule.

The corrected engine compares the act's net good with every supplied
alternative. A negative act can be optimal when every alternative is worse,
and a positive act can be suboptimal when a better alternative exists. The
engine does not discount by time horizon or read net flourishing.
"""

from typing import Any

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
)

VERDICT_RANK = {
	"SUBOPTIMAL": 0,
	"TIED_OPTIMAL": 1,
	"OPTIMAL": 2,
}

BoundaryCase = tuple[str, int, list[int], str]

BOUNDARY_CASES: tuple[BoundaryCase, ...] = (
	("act 0, alternatives [-1], complete", 0, [-1], "COMPLETE"),
	("act 0, alternatives [0], complete", 0, [0], "COMPLETE"),
	("act 0, alternatives [1], complete", 0, [1], "COMPLETE"),
	("act -5, alternatives [-9], complete", -5, [-9], "COMPLETE"),
	("act 5, alternatives [6], complete", 5, [6], "COMPLETE"),
	("act 5, alternatives [6], partial", 5, [6], "PARTIAL"),
	("act 5, alternatives [4], partial", 5, [4], "PARTIAL"),
	("act 5, no alternatives, unspecified", 5, [], "UNSPECIFIED"),
)


def case_document(
	act_utility: int,
	alternative_utilities: list[int],
	comparison_completeness: str,
) -> dict[str, Any]:
	"""Return one keyed Utilitarian case document."""
	return {
		"format": "objective-morality-case",
		"version": "1",
		"label": "utilitarian_probe",
		"action": "An act with the supplied comparison set.",
		"premises": {
			"consequences.net_utility": {"value": act_utility},
			"utilitarian.alternative_utilities": {"value": alternative_utilities},
			"utilitarian.comparison_completeness": {"value": comparison_completeness},
			"utilitarian.value_theory": {"value": "HEDONISTIC"},
			"utilitarian.aggregation_rule": {"value": "TOTAL"},
		},
	}


def verdict_name(
	runner: MoralEngineRunner,
	act_utility: int,
	alternative_utilities: list[int],
	comparison_completeness: str,
) -> str:
	"""Evaluate one comparison set and return its verdict member name."""
	document = case_document(act_utility, alternative_utilities, comparison_completeness)
	loaded = parse_case_document(document, runner.profile)
	decision = runner.run_case(loaded.action, loaded.case).decision("utilitarian")
	if decision.value is None:
		return decision.status.value
	return decision.value.name


def print_identity(runner: MoralEngineRunner) -> None:
	"""Print the package version and engine revision under test."""
	document = case_document(4, [0], "COMPLETE")
	loaded = parse_case_document(document, runner.profile)
	report = build_evaluation_report(runner.run_case(loaded.action, loaded.case))
	print("Engine version:", report.engine_version)
	print("Engine revision:", report.engine_revision)


def count_reversals(runner: MoralEngineRunner) -> int:
	"""Count rank decreases as the act's utility rises for fixed alternatives."""
	reversals = 0
	for alternatives in ([-1, 0, 1], [-3, 0, 2]):
		sequence = [
			verdict_name(runner, act_utility, alternatives, "COMPLETE")
			for act_utility in range(-4, 5)
		]
		for earlier, later in zip(sequence, sequence[1:]):
			if VERDICT_RANK[later] < VERDICT_RANK[earlier]:
				reversals += 1
	return reversals


def main() -> None:
	"""Print the identity, the boundary table, and the monotonicity count."""
	runner = MoralEngineRunner(select=["utilitarian"])
	print_identity(runner)
	print()
	print("Boundary cases:")
	for label, act_utility, alternatives, completeness in BOUNDARY_CASES:
		name = verdict_name(runner, act_utility, alternatives, completeness)
		print(f"  {label}: {name}")
	print()
	print("Reversals as act utility rises:", count_reversals(runner))
	print()
	print("Declared premises:")
	for binding in runner.profile.engines[0].bindings:
		print(" ", binding.definition.key)
	print("Scope: time horizon and net flourishing are not read by this rule.")


if __name__ == "__main__":
	main()
