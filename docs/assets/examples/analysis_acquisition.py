# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Compare model-free minimax acquisition with an explicit expected-cost model.

Minimax is prior-free. Expected cost uses the caller's explicit uniform prior
and unit cost model. The two probability claims are printed separately from
the model-free determination.
"""

from typing import Any

from morals import (
	FiniteDomainDeclaration,
	KantianMotive,
	MoralEngineRunner,
	UniformPrior,
	UnitCostModel,
	analyze_sufficiency,
	parse_case_document,
)

DOCUMENT: dict[str, Any] = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "acquisition",
	"action": "A person considers an action with uncertain effects.",
	"premises": {},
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
	"""Analyze one engine and print its acquisition evidence."""
	runner = MoralEngineRunner(select=["kantian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = analyze_sufficiency(
		loaded.action,
		loaded.case,
		engine_ids=("kantian",),
		declarations={"kantian": DECLARATION},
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
	print("Probability one under the model:", expected.probability_one_under_model)
	print(
		"Unconditional over admissible completions:",
		expected.unconditional_over_admissible,
	)
	print("Scope: expected cost exists only under the named prior and cost model.")


if __name__ == "__main__":
	main()
