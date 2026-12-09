# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read a finite sufficiency report for one partial assessment.

The report keeps the finite scan, the witness for relevance, and the scope of
the claim separate. The printed lines are a small selection from the retained
records, not a generated explanation.
"""

from morals import AssessedCase, Assessment, analyze_sufficiency


def main() -> None:
	"""Analyze a partial Kantian assessment over its declared finite domain."""
	case = AssessedCase.from_entries(
		"partial_kantian",
		{"universalized_result.self_collapse": Assessment.exact(True)},
	)
	result = analyze_sufficiency(
		"partial Kantian case",
		case,
		engine_ids=("kantian",),
	)
	record = result.engines[0]
	assert record.scan is not None
	assert record.relevance is not None

	print("Finite status:", record.finite_analysis.status.value)
	print("Completions:", record.scan.total_completions)
	print("Evaluations:", record.scan.evaluations)
	print("Determination:", record.scan.determination.value)
	print("Claim strength:", record.scan.claim_strength.value)
	print("Witnessed verdicts:", ", ".join(sorted(record.scan.witnessed)))
	print(
		"Contradiction-in-will relevance:",
		record.relevance.per_leaf[
			"universalized_result.contradiction_in_will"
		].status.value,
	)
	print("No evaluation failures:", not record.scan.failures)
	print("Scope: finite claims are exact only over the declared domain.")


if __name__ == "__main__":
	main()
