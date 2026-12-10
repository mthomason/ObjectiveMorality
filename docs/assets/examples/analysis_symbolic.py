# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Show that symbolic proof requests are refused honestly.

The symbolic path is separate from the finite scan. After the 0.8
philosophical corrections, no canonical engine has an audited symbolic
fragment. A symbolic request is recorded as unsupported, never as a verdict
or a proof.
"""

from morals import (
	CONTRACTUALIST_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	FiniteDomainDeclaration,
	IntegerRange,
	analyze_sufficiency,
)

RAWLSIAN_DECLARATION = FiniteDomainDeclaration(
	{
		"rawlsian.equal_basic_liberties": (False, True),
		"rawlsian.fair_value_of_political_liberties": (False, True),
		"rawlsian.fair_equality_of_opportunity": (False, True),
		"rawlsian.least_advantaged_position": (0, 1, 2),
		"rawlsian.best_alternative_least_advantaged_position": (0, 1, 2),
	},
	note="explicit finite background for the refused symbolic request",
)


def main() -> None:
	"""Print honest unsupported symbolic outcomes."""
	rawlsian_definitions = tuple(
		binding.definition for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings
	)
	rawlsian_case = AssessedCase.from_entries(
		"rawlsian_institutional",
		{"rawlsian.least_advantaged_position": Assessment.constrained(IntegerRange(minimum=0))},
		definitions=rawlsian_definitions,
	)
	rawlsian = analyze_sufficiency(
		"rawlsian proof request",
		rawlsian_case,
		engine_ids=("rawlsian",),
		declarations={"rawlsian": RAWLSIAN_DECLARATION},
		target="VIOLATES_DIFFERENCE_PRINCIPLE",
	)
	rawlsian_proof = rawlsian.engines[0].symbolic[-1]
	print("Rawlsian finite status:", rawlsian.engines[0].finite_analysis.status.value)
	print("Rawlsian symbolic status:", rawlsian_proof.status.value)
	print("Rawlsian proof complete:", rawlsian_proof.complete)
	print("Rawlsian claim strength:", rawlsian_proof.claim_strength)
	print("Rawlsian unsupported reason:", rawlsian_proof.unsupported)
	print("Rawlsian strict determination:", rawlsian.strictly_determined)

	contractualist_definitions = tuple(
		binding.definition for binding in CONTRACTUALIST_CONTRACT.bindings
	)
	contractualist_case = AssessedCase.from_entries(
		"contractualist_partial",
		{"contractualist.informed": Assessment.exact(True)},
		definitions=contractualist_definitions,
	)
	contractualist = analyze_sufficiency(
		"contractualist proof request",
		contractualist_case,
		engine_ids=("contractualist",),
		target="JUSTIFIABLE",
	)
	contractualist_proof = contractualist.engines[0].symbolic[-1]
	print("Contractualist symbolic status:", contractualist_proof.status.value)
	print("Contractualist unsupported reason:", contractualist_proof.unsupported)
	print("Scope: unsupported symbolic requests are not verdicts or proofs.")


if __name__ == "__main__":
	main()
