# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Public-behavior tests for the corrected ethics-of-care engine."""

from typing import Mapping, Optional

from morals import (
	AssessedCase,
	Assessment,
	CareMoralValue,
	DecisionStatus,
	ImpactSubject,
	MoralEngineRunner,
	RelationshipImpact,
	RelationshipType,
)


def _care_case(
	relationships: tuple[RelationshipType, ...] = (),
	impact_type: tuple[RelationshipImpact, ...] = (),
	individual_impact: Optional[Mapping[ImpactSubject, int]] = None,
	net_flourishing: int = 0,
	action_description: str = "a routine action",
) -> AssessedCase:
	return AssessedCase.from_entries(
		"care",
		{
			"action_description": Assessment.exact(action_description),
			"trust_impact.impact_type": Assessment.exact(impact_type),
			"trust_impact.relationships_affected": Assessment.exact(relationships),
			"consequences.individual_impact": Assessment.exact(
				{} if individual_impact is None else individual_impact
			),
			"consequences.net_flourishing": Assessment.exact(net_flourishing),
		},
	)


def _verdict(case: AssessedCase) -> CareMoralValue:
	decision = (
		MoralEngineRunner(select=["ethics_of_care"])
		.run_case(case.label, case)
		.decision("ethics_of_care")
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, CareMoralValue)
	return decision.value


def test_responsiveness_to_the_cared_for_is_caring() -> None:
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.CHILD: 2},
	)
	assert _verdict(case) is CareMoralValue.CARING


def test_harm_to_the_cared_for_is_uncaring() -> None:
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.CHILD: -2},
	)
	assert _verdict(case) is CareMoralValue.UNCARING


def test_no_response_and_no_relational_harm_is_neutral() -> None:
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={},
	)
	assert _verdict(case) is CareMoralValue.NEUTRAL


def test_direction_changes_who_counts_as_the_cared_for() -> None:
	child_served_in_parent_child_relation = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.CHILD: 3},
	)
	child_benefits_in_child_parent_relation = _care_case(
		relationships=(RelationshipType.CHILD_PARENT,),
		individual_impact={ImpactSubject.CHILD: 3},
	)
	parent_served_in_child_parent_relation = _care_case(
		relationships=(RelationshipType.CHILD_PARENT,),
		individual_impact={ImpactSubject.PARENT: 3},
	)

	assert _verdict(child_served_in_parent_child_relation) is CareMoralValue.CARING
	assert _verdict(child_benefits_in_child_parent_relation) is CareMoralValue.NEUTRAL
	assert _verdict(parent_served_in_child_parent_relation) is CareMoralValue.CARING


def test_a_positive_relation_label_without_service_is_not_caring() -> None:
	# An action can be described as nurturing while the cared-for is not
	# served. Noddings calls this serving an assumed need rather than caring
	# for the expressed need (2012, p. 773), and distinguishes care giving
	# from caring (2019, pp. 114-115).
	for label in (
		RelationshipImpact.NURTURES,
		RelationshipImpact.STRENGTHENS,
		RelationshipImpact.BUILDS_TRUST,
	):
		case = _care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(label,),
			individual_impact={},
		)
		assert _verdict(case) is CareMoralValue.NEUTRAL


def test_a_harmful_relation_label_without_particular_impact_is_uncaring() -> None:
	for label in (
		RelationshipImpact.WEAKENS,
		RelationshipImpact.BREACHES_TRUST,
		RelationshipImpact.EXPLOITS,
	):
		case = _care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(label,),
			individual_impact={},
		)
		assert _verdict(case) is CareMoralValue.UNCARING


def test_power_benefit_while_the_cared_for_is_unserved_is_uncaring() -> None:
	power_holder_benefits = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.PARENT: 3},
	)
	agent_benefits = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.AGENT: 3},
	)
	symmetric_self_benefit = _care_case(
		relationships=(RelationshipType.FRIEND_FRIEND,),
		individual_impact={ImpactSubject.AGENT: 3},
	)

	assert _verdict(power_holder_benefits) is CareMoralValue.UNCARING
	assert _verdict(agent_benefits) is CareMoralValue.UNCARING
	assert _verdict(symmetric_self_benefit) is CareMoralValue.NEUTRAL


def test_order_and_multiplicity_do_not_change_the_verdict() -> None:
	five_citizens = (RelationshipType.CITIZEN_STATE,) * 5
	last = five_citizens + (RelationshipType.COMMUNITY_MEMBER,)
	first = (RelationshipType.COMMUNITY_MEMBER,) + five_citizens

	both_served = {ImpactSubject.CITIZENS: 2, ImpactSubject.COMMUNITY: 2}
	one_harmed = {ImpactSubject.CITIZENS: -1, ImpactSubject.COMMUNITY: 2}

	assert _verdict(_care_case(last, individual_impact=both_served)) is CareMoralValue.CARING
	assert _verdict(_care_case(first, individual_impact=both_served)) is CareMoralValue.CARING
	assert _verdict(_care_case(last, individual_impact=one_harmed)) is CareMoralValue.UNCARING
	assert _verdict(_care_case(first, individual_impact=one_harmed)) is CareMoralValue.UNCARING


def test_net_flourishing_is_not_a_substitute_for_particular_care() -> None:
	no_particular_impact = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={},
		net_flourishing=10,
	)
	particular_harm = _care_case(
		relationships=(RelationshipType.FRIEND_FRIEND,),
		individual_impact={ImpactSubject.FRIEND: -1},
		net_flourishing=10,
	)

	assert _verdict(no_particular_impact) is CareMoralValue.NEUTRAL
	assert _verdict(particular_harm) is CareMoralValue.UNCARING


def test_description_alone_does_not_change_the_verdict() -> None:
	descriptions = (
		"I helped.",
		"I did not help.",
		"feedback scared",
		"protect the child",
	)
	verdicts = {
		_verdict(
			_care_case(
				relationships=(RelationshipType.PARENT_CHILD,),
				individual_impact={ImpactSubject.CHILD: 2},
				action_description=description,
			)
		)
		for description in descriptions
	}
	assert verdicts == {CareMoralValue.CARING}


def test_positive_particular_evidence_outranks_a_harmful_relation_label() -> None:
	# Supporting a cared-for person can weaken or end a relationship. When the
	# premises show the cared-for was served, the concrete evidence outranks a
	# general relation-level label.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		impact_type=(RelationshipImpact.WEAKENS,),
		individual_impact={ImpactSubject.CHILD: 2},
	)
	assert _verdict(case) is CareMoralValue.CARING


def test_every_relationship_type_is_evaluable() -> None:
	for relationship in RelationshipType:
		case = _care_case(relationships=(relationship,), individual_impact={})
		assert _verdict(case) is CareMoralValue.NEUTRAL


def test_a_missing_required_premise_is_undetermined() -> None:
	case = AssessedCase.from_entries(
		"missing_individual_impact",
		{
			"action_description": Assessment.exact("a routine action"),
			"trust_impact.impact_type": Assessment.exact(()),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.PARENT_CHILD,)
			),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	decision = (
		MoralEngineRunner(select=["ethics_of_care"])
		.run_case("missing_individual_impact", case)
		.decision("ethics_of_care")
	)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert "consequences.individual_impact" in decision.missing
