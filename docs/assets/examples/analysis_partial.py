# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read finite sufficiency evidence for one partial keyed case.

The case supplies one exact Kantian premise. Every other leaf has an explicit
finite domain, so the scan is exact over that declared domain only. The report
keeps the scan, relevance, and scope separate.
"""

from typing import Any

from morals import (
	FiniteDomainDeclaration,
	KantianMotive,
	MoralEngineRunner,
	analyze_sufficiency,
	parse_case_document,
)

DOCUMENT: dict[str, Any] = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "partial_kantian",
	"action": "A person considers whether to make a promise.",
	"premises": {"kantian.maxim_fails_conception": {"value": True}},
}

DECLARATION = FiniteDomainDeclaration(
	{
		"kantian.maxim_fails_conception": (False, True),
		"kantian.maxim_fails_will": (False, True),
		"kantian.omission_fails_conception": (False, True),
		"kantian.humanity_used_merely_as_means": (False, True),
		"kantian.humanity_end_adopted": (False, True),
		"kantian.motive": (
			KantianMotive.DUTY,
			KantianMotive.INCLINATION,
			KantianMotive.SELF_INTEREST,
		),
	},
	note="explicit finite example domain",
)


def main() -> None:
	"""Analyze the partial case over the declared finite domain."""
	runner = MoralEngineRunner(select=["kantian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = analyze_sufficiency(
		loaded.action,
		loaded.case,
		engine_ids=("kantian",),
		declarations={"kantian": DECLARATION},
	)
	record = result.engines[0]
	scan = record.scan
	relevance = record.relevance
	assert scan is not None
	assert relevance is not None

	witnessed = ", ".join(sorted(scan.witnessed))
	print("Finite status:", record.finite_analysis.status.value)
	print("Completions:", scan.total_completions)
	print("Evaluations:", scan.evaluations)
	print("Determination:", scan.determination.value)
	print("Claim strength:", scan.claim_strength.value)
	print("Witnessed verdicts:", witnessed)
	print(
		"Contradiction-in-will relevance:",
		relevance.per_leaf["kantian.maxim_fails_will"].status.value,
	)
	print("No evaluation failures:", not scan.failures)
	print("Scope: finite claims are exact only over the declared domain.")


if __name__ == "__main__":
	main()
