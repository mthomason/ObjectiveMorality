# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Show a symbolic proof, a counterexample, and an unsupported symbolic request.

The symbolic path is separate from the finite scan. A proven result is a claim
about the audited fragment and the effective domain shown in the proof. An
unsupported request is recorded as unsupported, never as a verdict.
"""

from morals import (
	AssessedCase,
	Assessment,
	IntegerRange,
	TimeHorizon,
	analyze_sufficiency,
)


def main() -> None:
	"""Print three honest symbolic outcomes."""
	proved_case = AssessedCase.from_entries(
		"rawlsian_negative",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				IntegerRange(maximum=-1)
			)
		},
	)
	proved = analyze_sufficiency(
		"proved case",
		proved_case,
		engine_ids=("rawlsian",),
		target="UNJUST",
	)
	proved_record = proved.engines[0]
	proved_proof = proved_record.symbolic[-1]
	print("Rawlsian proof status:", proved_proof.status.value)
	print("Rawlsian proof complete:", proved_proof.complete)
	assert proved_proof.claim_strength is not None
	print("Rawlsian claim strength:", proved_proof.claim_strength.value)
	print("Rawlsian target:", proved_proof.target)
	assert proved_proof.effective_domain is not None
	region = proved_proof.effective_domain.regions[
		"cooperative_outcome.societal_trust_change"
	]
	print("Rawlsian effective upper bound:", region.maximum)
	print("Symbolic-only strict determination:", proved.strictly_determined)

	refuted_case = AssessedCase.from_entries(
		"rawlsian_wide",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				IntegerRange(minimum=-2, maximum=2)
			)
		},
	)
	refuted = analyze_sufficiency(
		"refuted case",
		refuted_case,
		engine_ids=("rawlsian",),
		target="UNJUST",
	)
	refuted_proof = refuted.engines[0].symbolic[-1]
	assert refuted_proof.counterexample is not None
	print("Rawlsian counterexample status:", refuted_proof.status.value)
	print("Rawlsian counterexample verdict:", refuted_proof.counterexample.verdict)
	print("Rawlsian counterexample verified:", refuted_proof.counterexample.replay_verified)

	unsupported_case = AssessedCase.from_entries(
		"utilitarian_point",
		{
			"consequences.net_utility": Assessment.exact(1),
			"consequences.time_horizon": Assessment.exact(TimeHorizon.SHORT),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	unsupported = analyze_sufficiency(
		"unsupported case",
		unsupported_case,
		engine_ids=("utilitarian",),
		target="PERMISSIBLE",
	)
	unsupported_proof = unsupported.engines[0].symbolic[-1]
	print("Utilitarian symbolic status:", unsupported_proof.status.value)
	print("Utilitarian symbolic reason:", unsupported_proof.unsupported)
	print("Scope: unsupported and incomplete symbolic results are not verdicts.")


if __name__ == "__main__":
	main()
