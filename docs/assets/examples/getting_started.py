# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A first selected-profile workflow using assessments and decisions."""

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	assessment_document_from_case,
	validate_assessment_for,
)


def verdict_text(decision: EngineDecision) -> str:
	"""Describe one decision without treating undetermined as neutral."""
	if decision.status is DecisionStatus.UNDETERMINED or decision.value is None:
		return "undetermined (missing: " + ", ".join(decision.missing) + ")"
	return f"{decision.value} ({decision.value.to_core().name})"


def main() -> None:
	"""Evaluate one- and two-premise assessments and one mixed profile."""
	rawlsian_case = AssessedCase.from_entries(
		"rawlsian_trust",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(1)},
	)
	rawlsian = MoralEngineRunner(select=["rawlsian"]).run_case("rawlsian_trust", rawlsian_case)
	print("Rawlsian:", verdict_text(rawlsian.decision("rawlsian")))

	kantian_case = AssessedCase.from_entries(
		"kantian_promise",
		{
			"universalized_result.self_collapse": Assessment.exact(False),
			"universalized_result.contradiction_in_will": Assessment.exact(False),
		},
	)
	kantian = MoralEngineRunner(select=["kantian"]).run_case("kantian_promise", kantian_case)
	print("Kantian:", verdict_text(kantian.decision("kantian")))

	partial_case = AssessedCase.from_entries(
		"partial_kantian",
		{"universalized_result.self_collapse": Assessment.exact(False)},
	)
	partial = MoralEngineRunner(select=["kantian"]).run_case("partial_kantian", partial_case)
	print("Kantian partial:", verdict_text(partial.decision("kantian")))

	readiness = validate_assessment_for(
		assessment_document_from_case(partial_case),
		["kantian"],
	)
	print("Kantian ready:", readiness["readiness"]["kantian"]["ready"])

	mixed = AssessedCase.from_entries(
		"mixed_profile",
		{
			"universalized_result.self_collapse": Assessment.exact(False),
			"universalized_result.contradiction_in_will": Assessment.exact(False),
		},
	)
	selected = MoralEngineRunner(select=["kantian", "rawlsian"]).run_case("mixed_profile", mixed)
	print("Selected engines:", ", ".join(selected.profile.engine_ids))
	print("Kantian selected:", verdict_text(selected.decision("kantian")))
	print("Rawlsian selected:", verdict_text(selected.decision("rawlsian")))
	print("Readiness is not logical sufficiency.")


if __name__ == "__main__":
	main()
