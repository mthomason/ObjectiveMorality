# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read selected-profile determination without turning it into a consensus.

The profile reports a vector of per-engine verdicts for a jointly successful
completion. Two jointly successful completions with different vectors are
non-determination, not a tie to be averaged.
"""

from morals import (
	AssessedCase,
	Assessment,
	analyze_sufficiency,
	research_preset,
)


def main() -> None:
	"""Print one determined and one non-determined selected profile."""
	determined_case = AssessedCase.from_entries(
		"determined_profile",
		{
			"cooperative_outcome.societal_trust_change": Assessment.exact(-1),
			"trust_impact.breach": Assessment.exact(True),
		},
	)
	determined = analyze_sufficiency(
		"determined profile",
		determined_case,
		engine_ids=("rawlsian", "contractualist"),
	)
	profile = determined.profile
	assert profile is not None
	assert profile.evidence_source is not None
	print("Determined status:", profile.status.value)
	print("Determined vector:", profile.successful_vector)
	print("Evidence source:", profile.evidence_source.value)
	print("Vectors complete:", profile.vectors_complete)

	not_determined_case = AssessedCase.from_entries(
		"two_vectors",
		{"trust_impact.breach": Assessment.exact(False)},
	)
	not_determined = analyze_sufficiency(
		"two vectors",
		not_determined_case,
		engine_ids=("rawlsian", "contractualist"),
		declarations={
			"rawlsian": research_preset("rawlsian"),
			"contractualist": research_preset("contractualist"),
		},
	)
	two_vectors = not_determined.profile
	assert two_vectors is not None
	print("Non-determined status:", two_vectors.status.value)
	print("Distinct vectors:", len(two_vectors.distinct_successful_vectors))
	print("Vectors complete:", two_vectors.vectors_complete)
	print("A profile is not a consensus, average, ranking, or aggregate verdict.")


if __name__ == "__main__":
	main()
