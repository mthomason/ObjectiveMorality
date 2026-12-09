# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Compare model-free minimax acquisition with an explicit expected-cost model.

Minimax is prior-free. Expected cost uses the caller's explicit uniform prior and
unit cost model. The two probability claims are printed separately from the
model-free determination.
"""

from morals import AssessedCase, UniformPrior, UnitCostModel, analyze_sufficiency


def main() -> None:
	"""Analyze one engine and print its acquisition evidence."""
	case = AssessedCase.from_entries("acquisition", {})
	result = analyze_sufficiency(
		"acquisition case",
		case,
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
	)
	record = result.engines[0]
	acquisition = record.acquisition
	expected = record.expected_cost
	assert acquisition is not None
	assert expected is not None
	assert expected.unconditional_expected_cost_exact is not None
	assert expected.conditional_expected_cost_exact is not None

	print("Minimax status:", acquisition.status.value)
	print("Minimax depth:", acquisition.depth)
	print("First question:", acquisition.first_question)
	print("Minimax complete:", acquisition.complete)
	print("Expected-cost status:", expected.status.value)
	print("Unconditional expected cost:", expected.unconditional_expected_cost)
	print(
		"Unconditional expected cost (exact):",
		f"{expected.unconditional_expected_cost_exact.numerator}/"
		f"{expected.unconditional_expected_cost_exact.denominator}",
	)
	print(
		"Conditional expected cost (exact):",
		f"{expected.conditional_expected_cost_exact.numerator}/"
		f"{expected.conditional_expected_cost_exact.denominator}",
	)
	print("Failure probability:", expected.failure_probability)
	print(
		"Probability one under the model:",
		expected.probability_one_under_model,
	)
	print(
		"Unconditional over admissible completions:",
		expected.unconditional_over_admissible,
	)
	print("Scope: expected cost exists only under the named prior and cost model.")


if __name__ == "__main__":
	main()
