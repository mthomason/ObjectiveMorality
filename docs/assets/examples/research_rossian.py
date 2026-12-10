# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Probe the canonical Rossian ordinal rule over keyed premise combinations.

The corrected rule does not assign cardinal weights or sum the two sides. It
applies an ordinal partial order and returns ``JUDGMENT_REQUIRED`` when the
order does not rank the listed duties. This probe reports representative
cases, a distribution over single upheld/violated duty pairs, and one
monotonicity check on violated-duty degree.
"""

from itertools import product
from typing import Any

from morals import (
	DutyDegree,
	DutyType,
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
)

CORE_ORDER = {
	DutyDegree.SLIGHT: 0,
	DutyDegree.MODERATE: 1,
	DutyDegree.SERIOUS: 2,
}

RepresentativeCase = tuple[str, list[str], list[str], dict[str, str], dict[str, str]]


def case_document(
	upheld: list[str],
	violated: list[str],
	upheld_degrees: dict[str, str],
	violated_degrees: dict[str, str],
) -> dict[str, Any]:
	"""Return one keyed Rossian case document."""
	return {
		"format": "objective-morality-case",
		"version": "1",
		"label": "rossian_probe",
		"action": "An action with the listed prima facie duties.",
		"premises": {
			"duty_assessment.duties_upheld": {"value": upheld},
			"duty_assessment.duties_violated": {"value": violated},
			"rossian.upheld_degrees": {"value": upheld_degrees},
			"rossian.violated_degrees": {"value": violated_degrees},
		},
	}


def verdict_name(
	runner: MoralEngineRunner,
	upheld: list[str],
	violated: list[str],
	upheld_degrees: dict[str, str],
	violated_degrees: dict[str, str],
) -> str:
	"""Evaluate one combination and return its verdict member name."""
	document = case_document(upheld, violated, upheld_degrees, violated_degrees)
	loaded = parse_case_document(document, runner.profile)
	decision = runner.run_case(loaded.action, loaded.case).decision("rossian")
	if decision.value is None:
		return decision.status.value
	return decision.value.name


def print_identity(runner: MoralEngineRunner) -> None:
	"""Print the package version and engine revision under test."""
	document = case_document(
		["BENEFICENCE"],
		["NON_MALEFICENCE"],
		{"BENEFICENCE": "MODERATE"},
		{"NON_MALEFICENCE": "MODERATE"},
	)
	loaded = parse_case_document(document, runner.profile)
	report = build_evaluation_report(runner.run_case(loaded.action, loaded.case))
	print("Engine version:", report.engine_version)
	print("Engine revision:", report.engine_revision)


def print_representative_cases(runner: MoralEngineRunner) -> None:
	"""Print cases that exercise each kind of conclusion."""
	cases: tuple[RepresentativeCase, ...] = (
		("empty duty lists", [], [], {}, {}),
		(
			"beneficence vs non-maleficence",
			["BENEFICENCE"],
			["NON_MALEFICENCE"],
			{"BENEFICENCE": "MODERATE"},
			{"NON_MALEFICENCE": "MODERATE"},
		),
		(
			"fidelity vs self-improvement",
			["FIDELITY"],
			["SELF_IMPROVEMENT"],
			{"FIDELITY": "MODERATE"},
			{"SELF_IMPROVEMENT": "MODERATE"},
		),
		(
			"non-maleficence vs fidelity",
			["NON_MALEFICENCE"],
			["FIDELITY"],
			{"NON_MALEFICENCE": "MODERATE"},
			{"FIDELITY": "MODERATE"},
		),
		(
			"missing violated degree",
			["BENEFICENCE"],
			["NON_MALEFICENCE"],
			{"BENEFICENCE": "MODERATE"},
			{},
		),
	)
	for label, upheld, violated, upheld_degrees, violated_degrees in cases:
		name = verdict_name(runner, upheld, violated, upheld_degrees, violated_degrees)
		print(f"  {label}: {name}")


def single_pair_distribution(runner: MoralEngineRunner) -> dict[str, int]:
	"""Count verdicts over every distinct single-duty pair and degree pair."""
	counts: dict[str, int] = {}
	for upheld, violated, upheld_degree, violated_degree in product(
		DutyType, DutyType, DutyDegree, DutyDegree
	):
		if upheld is violated:
			continue
		name = verdict_name(
			runner,
			[upheld.name],
			[violated.name],
			{upheld.name: upheld_degree.name},
			{violated.name: violated_degree.name},
		)
		counts[name] = counts.get(name, 0) + 1
	return counts


def violated_degree_reversals(runner: MoralEngineRunner) -> tuple[int, int]:
	"""Count comparisons and reversals when a violated duty's degree rises."""
	reversals = 0
	pairs = 0
	for upheld, violated in product(DutyType, DutyType):
		if upheld is violated:
			continue
		for upheld_degree in DutyDegree:
			for lower in (DutyDegree.SLIGHT, DutyDegree.MODERATE):
				higher = DutyDegree.MODERATE if lower is DutyDegree.SLIGHT else DutyDegree.SERIOUS
				if CORE_ORDER[higher] <= CORE_ORDER[lower]:
					continue
				before = verdict_name(
					runner,
					[upheld.name],
					[violated.name],
					{upheld.name: upheld_degree.name},
					{violated.name: lower.name},
				)
				after = verdict_name(
					runner,
					[upheld.name],
					[violated.name],
					{upheld.name: upheld_degree.name},
					{violated.name: higher.name},
				)
				pairs += 1
				if before == "PRIMA_FACIE_OVERRIDDEN" and after == "NOT_OVERRIDDEN":
					reversals += 1
	return pairs, reversals


def main() -> None:
	"""Print the identity, representative cases, and the pair distribution."""
	runner = MoralEngineRunner(select=["rossian"])
	print_identity(runner)
	print()
	print("Representative cases:")
	print_representative_cases(runner)
	print()
	print("Single upheld/violated duty pairs, three degrees each:")
	counts = single_pair_distribution(runner)
	for name in sorted(counts):
		print(f"  {name}: {counts[name]}")
	print("  total:", sum(counts.values()))
	print()
	comparisons, reversals = violated_degree_reversals(runner)
	print("Violated-degree comparisons:", comparisons)
	print("Overridden -> not overridden reversals:", reversals)
	print()
	print("Scope: an unranked conflict is JUDGMENT_REQUIRED, not a moral tie.")


if __name__ == "__main__":
	main()
