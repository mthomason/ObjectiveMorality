# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Pin that the ethics-of-care rule ignores presentation-only action text."""

from morals import (
	AssessedCase,
	Assessment,
	CareMoralValue,
	ImpactSubject,
	MoralEngineRunner,
	RelationshipType,
)


def _care_verdict(action_description: str, child_impact: int) -> CareMoralValue:
	case = AssessedCase.from_entries(
		"description_probe",
		{
			"action_description": Assessment.exact(action_description),
			"trust_impact.impact_type": Assessment.exact(()),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.PARENT_CHILD,)
			),
			"consequences.individual_impact": Assessment.exact({ImpactSubject.CHILD: child_impact}),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	decision = (
		MoralEngineRunner(select=["ethics_of_care"])
		.run_case("description_probe", case)
		.decision("ethics_of_care")
	)
	assert isinstance(decision.value, CareMoralValue)
	return decision.value


def test_ethics_of_care_ignores_presentation_text() -> None:
	descriptions = (
		"I carried the boxes.",
		"I helped carry the boxes.",
		"I did not help.",
		"feedback scared",
		"protect the child",
	)
	for child_impact in (2, -2):
		verdicts = {_care_verdict(description, child_impact) for description in descriptions}
		assert len(verdicts) == 1
