# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read selected-profile determination without turning it into a consensus.

The profile reports a vector of per-engine verdicts for a jointly successful
completion. Two jointly successful completions with different vectors are
non-determination, not a tie to be averaged.
"""

from typing import Any

from morals import (
	FiniteDomainDeclaration,
	MoralEngineRunner,
	analyze_sufficiency,
	parse_case_document,
)

CONTRACTUALIST_PREMISES: dict[str, Any] = {
	"contractualist.principle": {"value": "A principle permitting the practice."},
	"contractualist.alternative_principle": {"value": "A principle forbidding it."},
	"contractualist.objection_burdens": {"value": [1]},
	"contractualist.alternative_burdens": {"value": [2]},
	"contractualist.objection_reasonableness": {"value": []},
	"contractualist.standing": {"value": ["PERSONAL_COMPLAINT"]},
	"contractualist.informed": {"value": True},
	"contractualist.unforced": {"value": True},
	"contractualist.general": {"value": True},
}

DETERMINED_DOCUMENT: dict[str, Any] = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "determined_profile",
	"action": "A basic institution distributes primary goods.",
	"premises": {
		"rawlsian.equal_basic_liberties": {"value": True},
		"rawlsian.fair_value_of_political_liberties": {"value": True},
		"rawlsian.fair_equality_of_opportunity": {"value": True},
		"rawlsian.least_advantaged_position": {"value": 10},
		"rawlsian.best_alternative_least_advantaged_position": {"value": 8},
		**CONTRACTUALIST_PREMISES,
	},
}

TWO_VECTOR_DOCUMENT: dict[str, Any] = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "two_vectors",
	"action": "A basic institution distributes primary goods.",
	"premises": {
		"rawlsian.equal_basic_liberties": {"value": True},
		"rawlsian.fair_value_of_political_liberties": {"value": True},
		"rawlsian.fair_equality_of_opportunity": {"value": True},
		"rawlsian.least_advantaged_position": {
			"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10}
		},
		"rawlsian.best_alternative_least_advantaged_position": {"value": 8},
		**CONTRACTUALIST_PREMISES,
	},
}

DECLARATIONS = {
	"rawlsian": FiniteDomainDeclaration(
		{
			"rawlsian.equal_basic_liberties": (False, True),
			"rawlsian.fair_value_of_political_liberties": (False, True),
			"rawlsian.fair_equality_of_opportunity": (False, True),
			"rawlsian.least_advantaged_position": (0, 5, 10),
			"rawlsian.best_alternative_least_advantaged_position": (0, 5, 8),
		},
		note="explicit Rawlsian finite domain",
	),
	"contractualist": FiniteDomainDeclaration(
		{
			"contractualist.informed": (False, True),
			"contractualist.unforced": (False, True),
			"contractualist.general": (False, True),
		},
		note="explicit Contractualist boolean domain",
	),
}


def main() -> None:
	"""Print one determined and one non-determined selected profile."""
	runner = MoralEngineRunner(select=["rawlsian", "contractualist"])

	determined_load = parse_case_document(DETERMINED_DOCUMENT, runner.profile)
	determined = analyze_sufficiency(
		determined_load.action,
		determined_load.case,
		engine_ids=("rawlsian", "contractualist"),
		declarations=DECLARATIONS,
	)
	profile = determined.profile
	assert profile is not None
	print("Determined status:", profile.status.value)
	print("Determined vector:", profile.successful_vector)
	print(
		"Evidence source:",
		None if profile.evidence_source is None else profile.evidence_source.value,
	)
	print("Vectors complete:", profile.vectors_complete)

	not_determined_load = parse_case_document(TWO_VECTOR_DOCUMENT, runner.profile)
	not_determined = analyze_sufficiency(
		not_determined_load.action,
		not_determined_load.case,
		engine_ids=("rawlsian", "contractualist"),
		declarations=DECLARATIONS,
	)
	two_vectors = not_determined.profile
	assert two_vectors is not None
	print("Non-determined status:", two_vectors.status.value)
	print("Distinct vectors:", len(two_vectors.distinct_successful_vectors))
	print("Vectors complete:", two_vectors.vectors_complete)
	print("A profile is not a consensus, average, ranking, or aggregate verdict.")


if __name__ == "__main__":
	main()
