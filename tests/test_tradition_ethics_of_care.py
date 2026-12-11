# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Public-behavior tests for the corrected ethics-of-care engine."""

from typing import Mapping, Optional

from legacy_cases import load_legacy_case

from morals import (
	AssessedCase,
	Assessment,
	CareMoralValue,
	DecisionStatus,
	EngineDecision,
	EthicsOfCareEngine,
	ImpactSubject,
	MoralEngineRunner,
	MoralValue,
	RelationshipImpact,
	RelationshipType,
)
from morals.philosophy.premise_views import CarePremises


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


def _decision(case: AssessedCase) -> EngineDecision:
	return (
		MoralEngineRunner(select=["ethics_of_care"])
		.run_case(case.label, case)
		.decision("ethics_of_care")
	)


def _verdict(case: AssessedCase) -> CareMoralValue:
	decision = _decision(case)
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


def test_no_recorded_impact_is_insufficient_information_not_a_zero() -> None:
	# The case does not say what happened to the child. Silence is not a
	# finding that the child was not served, so it is neither neutral nor
	# exploitation.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={},
	)
	assert _verdict(case) is CareMoralValue.INSUFFICIENT_INFORMATION


def test_recorded_zero_is_established_none_but_not_exploitation() -> None:
	# An exact zero says the child was neither helped nor harmed. The parent's
	# benefit does not turn non-service into exploitation, and a recorded zero
	# remains a determined neutral result rather than insufficient information.
	unknown = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.PARENT: 3},
	)
	established_none = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.PARENT: 3, ImpactSubject.CHILD: 0},
	)
	assert _verdict(unknown) is CareMoralValue.INSUFFICIENT_INFORMATION
	assert _verdict(established_none) is CareMoralValue.NEUTRAL


def test_power_holder_benefit_alone_is_not_exploitation() -> None:
	# A parent may benefit from an action that is not about the child at all.
	# The power relation alone does not establish exploitation. With no entry
	# for the cared-for the result is insufficient information; a recorded
	# zero is a determined neutral result.
	unknown_cared_for = (
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			individual_impact={ImpactSubject.PARENT: 3},
		),
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			individual_impact={ImpactSubject.AGENT: 3},
		),
		_care_case(
			relationships=(RelationshipType.CITIZEN_STATE,),
			individual_impact={ImpactSubject.GOVERNMENT: 3},
		),
	)
	for case in unknown_cared_for:
		assert _verdict(case) is CareMoralValue.INSUFFICIENT_INFORMATION

	established_none = _care_case(
		relationships=(RelationshipType.CITIZEN_STATE,),
		individual_impact={ImpactSubject.GOVERNMENT: 3, ImpactSubject.CITIZENS: 0},
	)
	assert _verdict(established_none) is CareMoralValue.NEUTRAL


def test_established_harm_with_asymmetric_benefit_is_uncaring() -> None:
	# Exploitation requires established harm to the cared-for together with
	# established benefit to the carer or power holder. The verdict is the
	# same as harm alone, but the relation is read as exploitation.
	cases = (
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			individual_impact={ImpactSubject.PARENT: 3, ImpactSubject.CHILD: -2},
		),
		_care_case(
			relationships=(RelationshipType.CHILD_PARENT,),
			individual_impact={ImpactSubject.CHILD: 3, ImpactSubject.PARENT: -2},
		),
		_care_case(
			relationships=(RelationshipType.CITIZEN_STATE,),
			individual_impact={ImpactSubject.GOVERNMENT: 3, ImpactSubject.CITIZENS: -2},
		),
	)
	for case in cases:
		assert _verdict(case) is CareMoralValue.UNCARING


def test_established_harm_without_asymmetric_benefit_is_still_uncaring() -> None:
	# Harm does not need an exploitation finding to be wrong.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.CHILD: -2},
	)
	assert _verdict(case) is CareMoralValue.UNCARING


def test_explicit_exploitation_label_is_uncaring_without_particular_impact() -> None:
	# The label is an explicit relation-level premise, not an inference from
	# silence. It applies in symmetrical relations too, where no power holder
	# is defined.
	cases = (
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(RelationshipImpact.EXPLOITS,),
			individual_impact={},
		),
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(RelationshipImpact.EXPLOITS,),
			individual_impact={ImpactSubject.CHILD: 0},
		),
		_care_case(
			relationships=(RelationshipType.FRIEND_FRIEND,),
			impact_type=(RelationshipImpact.EXPLOITS,),
			individual_impact={},
		),
	)
	for case in cases:
		assert _verdict(case) is CareMoralValue.UNCARING


def test_explicit_exploitation_label_is_decisive_over_positive_cared_for_impact() -> None:
	# The explicit label is an assessor finding about the assessment as a
	# whole. A positive particular entry does not erase it.
	cases = (
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(RelationshipImpact.EXPLOITS,),
			individual_impact={ImpactSubject.CHILD: 2},
		),
		_care_case(
			relationships=(RelationshipType.FRIEND_FRIEND,),
			impact_type=(RelationshipImpact.EXPLOITS,),
			individual_impact={ImpactSubject.FRIEND: 2},
		),
	)
	for case in cases:
		assert _verdict(case) is CareMoralValue.UNCARING

	# The label is decisive even when the case lists no affected relationship.
	no_listed_relationship = _care_case(
		impact_type=(RelationshipImpact.EXPLOITS,),
		individual_impact={},
	)
	assert _verdict(no_listed_relationship) is CareMoralValue.UNCARING


def test_positive_relation_labels_without_service_are_not_caring() -> None:
	# Serving an assumed need is not responsiveness to the cared-for's need.
	# Noddings distinguishes the virtue carer from the relational carer
	# (2012, p. 773) and care giving from caring (2019, pp. 114-115).
	for label in (
		RelationshipImpact.NURTURES,
		RelationshipImpact.STRENGTHENS,
		RelationshipImpact.BUILDS_TRUST,
	):
		unknown = _care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(label,),
			individual_impact={},
		)
		established_none = _care_case(
			relationships=(RelationshipType.PARENT_CHILD,),
			impact_type=(label,),
			individual_impact={ImpactSubject.CHILD: 0},
		)
		assert _verdict(unknown) is CareMoralValue.INSUFFICIENT_INFORMATION
		assert _verdict(established_none) is CareMoralValue.NEUTRAL


def test_harmful_relation_label_with_unknown_impact_is_uncaring() -> None:
	# WEAKENS and BREACHES_TRUST are explicit claims about the relationship,
	# not inferences from an absent impact entry.
	for label in (
		RelationshipImpact.WEAKENS,
		RelationshipImpact.BREACHES_TRUST,
	):
		for individual_impact in ({}, {ImpactSubject.CHILD: 0}):
			case = _care_case(
				relationships=(RelationshipType.PARENT_CHILD,),
				impact_type=(label,),
				individual_impact=individual_impact,
			)
			assert _verdict(case) is CareMoralValue.UNCARING


def test_a_global_harmful_label_is_not_attributed_across_distinct_relationships() -> None:
	# WEAKENS is a case-level label. With two distinct relationship types the
	# case does not say which cared-for person it concerns, so neither unknown
	# cared-for is treated as harmed.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.FRIEND_FRIEND),
		impact_type=(RelationshipImpact.WEAKENS,),
		individual_impact={},
	)
	assert _verdict(case) is CareMoralValue.INSUFFICIENT_INFORMATION


def test_a_global_harmful_label_still_applies_to_one_relation_repeated() -> None:
	# Repeats of one relationship type do not turn a single relation into
	# several. The engine's set-based reading preserves the label.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.PARENT_CHILD),
		impact_type=(RelationshipImpact.BREACHES_TRUST,),
		individual_impact={},
	)
	assert _verdict(case) is CareMoralValue.UNCARING


def test_unknown_evidence_in_one_relation_prevents_a_caring_verdict() -> None:
	# The friend is served, but the case is silent about the child. A known
	# response in one relation does not resolve the unknown cared-for in the
	# other.
	case = _care_case(
		relationships=(RelationshipType.FRIEND_FRIEND, RelationshipType.PARENT_CHILD),
		individual_impact={ImpactSubject.FRIEND: 3},
	)
	assert _verdict(case) is CareMoralValue.INSUFFICIENT_INFORMATION


def test_established_non_service_in_one_relation_defeats_caring_elsewhere() -> None:
	# The P0 correction: a served child and a student recorded at zero. The
	# action is responsive in one relation but established as non-service in
	# the other. Care is particular, so the whole action is not CARING.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.TEACHER_STUDENT),
		individual_impact={ImpactSubject.CHILD: 2, ImpactSubject.STUDENT: 0},
	)
	decision = _decision(case)

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CareMoralValue.NEUTRAL
	assert decision.branch_id == "responsive_and_established_non_service"
	assert decision.explanation is not None
	explanation = decision.explanation.lower()
	assert "parent child" in explanation
	assert "teacher student" in explanation
	assert "established non-service" in explanation
	assert "defeats a whole-action caring verdict" in explanation
	assert "not unknown information" in explanation
	assert decision.decisive_premises == (
		"trust_impact.relationships_affected",
		"consequences.individual_impact",
	)
	assert decision.limitations


def test_mixed_response_and_non_service_is_order_invariant() -> None:
	first = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.TEACHER_STUDENT),
		individual_impact={ImpactSubject.CHILD: 2, ImpactSubject.STUDENT: 0},
	)
	second = _care_case(
		relationships=(RelationshipType.TEACHER_STUDENT, RelationshipType.PARENT_CHILD),
		individual_impact={ImpactSubject.CHILD: 2, ImpactSubject.STUDENT: 0},
	)
	assert _verdict(first) is CareMoralValue.NEUTRAL
	assert _verdict(second) is CareMoralValue.NEUTRAL


def test_service_in_every_relation_is_still_caring() -> None:
	# The mixed rule must not defeat CARING when every affected cared-for is
	# established as served.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.TEACHER_STUDENT),
		individual_impact={ImpactSubject.CHILD: 2, ImpactSubject.STUDENT: 1},
	)
	assert _verdict(case) is CareMoralValue.CARING


def test_the_harm_branch_names_the_affected_relations() -> None:
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.FRIEND_FRIEND),
		individual_impact={ImpactSubject.CHILD: -2, ImpactSubject.FRIEND: 3},
	)
	decision = _decision(case)

	assert decision.value is CareMoralValue.UNCARING
	assert decision.branch_id == "exploited_or_harmed_relation"
	assert decision.explanation is not None
	assert "parent child (harmed)" in decision.explanation
	assert "friend friend" not in decision.explanation


def test_the_unknown_branch_names_the_relation_without_impact() -> None:
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.FRIEND_FRIEND),
		individual_impact={ImpactSubject.FRIEND: 3},
	)
	decision = _decision(case)

	assert decision.value is CareMoralValue.INSUFFICIENT_INFORMATION
	assert decision.branch_id == "unknown_cared_for_impact"
	assert decision.explanation is not None
	assert "parent child" in decision.explanation
	assert "no impact" in decision.explanation


def test_contract_metadata_declares_the_care_evaluand() -> None:
	contract = EthicsOfCareEngine.contract
	assert contract is not None
	assert "relationship" in contract.evaluand
	assert "respond" in contract.question.lower()
	assert contract.interpretation_id
	assert contract.maturity
	assert contract.public_sources


def test_evaluate_case_derives_from_the_same_assessment() -> None:
	engine = EthicsOfCareEngine()
	premises = CarePremises(
		impact_type=(),
		relationships_affected=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.CHILD: 2},
	)
	assessment = engine.assess_case("a routine action", premises)
	assert assessment.verdict is CareMoralValue.CARING
	assert engine.evaluate_case("a routine action", premises) is assessment.verdict


def test_explicit_exploitation_is_a_partial_basis() -> None:
	# Only the EXPLOITS label is supplied. The label alone decides the case, so
	# the runner reports a determined partial basis instead of undetermined.
	case = AssessedCase.from_entries(
		"partial_exploitation",
		{"trust_impact.impact_type": Assessment.exact((RelationshipImpact.EXPLOITS,))},
	)
	decision = _decision(case)

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CareMoralValue.UNCARING
	assert decision.partial_basis is True
	assert decision.branch_id == "explicit_exploitation_sufficient_subset"
	assert decision.decisive_premises == ("trust_impact.impact_type",)
	assert decision.missing
	assert decision.limitations == (
		"The remaining premises were not supplied and were not assessed.",
	)


def test_zero_and_unknown_together_are_insufficient_information() -> None:
	zero = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.FRIEND_FRIEND),
		individual_impact={ImpactSubject.CHILD: 0},
	)
	all_zero = _care_case(
		relationships=(RelationshipType.PARENT_CHILD, RelationshipType.FRIEND_FRIEND),
		individual_impact={ImpactSubject.CHILD: 0, ImpactSubject.FRIEND: 0},
	)
	assert _verdict(zero) is CareMoralValue.INSUFFICIENT_INFORMATION
	assert _verdict(all_zero) is CareMoralValue.NEUTRAL


def test_insufficient_information_is_not_a_neutral_verdict() -> None:
	insufficient = CareMoralValue.INSUFFICIENT_INFORMATION
	established_none = CareMoralValue.NEUTRAL
	assert insufficient.to_core() is MoralValue.NEUTRAL
	assert "not a neutral verdict" in insufficient.moral_quality().lower()
	assert "does not say" in insufficient.moral_quality().lower()
	assert "recorded zero" in established_none.moral_quality().lower()
	assert "not unknown information" in established_none.moral_quality().lower()


def test_positive_cared_for_impact_outranks_a_harmful_relation_label() -> None:
	# Supporting a cared-for person can weaken or end a relationship. When the
	# premises show the cared-for was served, the concrete evidence outranks a
	# general relation-level label.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		impact_type=(RelationshipImpact.WEAKENS,),
		individual_impact={ImpactSubject.CHILD: 2},
	)
	assert _verdict(case) is CareMoralValue.CARING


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
	assert (
		_verdict(child_benefits_in_child_parent_relation) is CareMoralValue.INSUFFICIENT_INFORMATION
	)
	assert _verdict(parent_served_in_child_parent_relation) is CareMoralValue.CARING


def test_benefit_to_an_unrelated_subject_is_not_responsiveness() -> None:
	# The child is the cared-for in PARENT_CHILD. A friend's benefit is not
	# evidence that the child was served.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.FRIEND: 5, ImpactSubject.PARENT: 3},
	)
	assert _verdict(case) is CareMoralValue.INSUFFICIENT_INFORMATION


def test_symmetric_relation_has_no_type_level_power_test() -> None:
	# A friendship names no carer and no power holder, so the engine does not
	# infer exploitation from the agent's benefit. An explicit EXPLOITS label
	# still applies.
	self_benefit = _care_case(
		relationships=(RelationshipType.FRIEND_FRIEND,),
		individual_impact={ImpactSubject.AGENT: 3},
	)
	explicit_exploitation = _care_case(
		relationships=(RelationshipType.FRIEND_FRIEND,),
		impact_type=(RelationshipImpact.EXPLOITS,),
		individual_impact={ImpactSubject.AGENT: 3},
	)
	assert _verdict(self_benefit) is CareMoralValue.INSUFFICIENT_INFORMATION
	assert _verdict(explicit_exploitation) is CareMoralValue.UNCARING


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
	particular_service = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={ImpactSubject.CHILD: 2},
		net_flourishing=-10,
	)

	assert _verdict(no_particular_impact) is CareMoralValue.INSUFFICIENT_INFORMATION
	assert _verdict(particular_harm) is CareMoralValue.UNCARING
	assert _verdict(particular_service) is CareMoralValue.CARING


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


def test_every_relationship_type_is_evaluable() -> None:
	for relationship in RelationshipType:
		case = _care_case(relationships=(relationship,), individual_impact={})
		assert _verdict(case) is CareMoralValue.INSUFFICIENT_INFORMATION


def test_tell_a_lie_reports_insufficient_information_about_the_citizen_relation() -> None:
	# The friend is served, but the case also affects the citizen-state
	# relation and reports BREACHES_TRUST at the case level. Because more than
	# one distinct relationship is affected, the global breach label cannot be
	# assigned to the citizen-state cared-for. The absent CITIZENS entry stays
	# unknown, so the public verdict is insufficient information rather than
	# a guessed relational harm.
	result = MoralEngineRunner(select=["ethics_of_care"]).run_engines(
		"tell_a_lie", load_legacy_case("tell_a_lie")
	)
	decision = result["Ethics of Care"]["value_obj"]
	assert decision is CareMoralValue.INSUFFICIENT_INFORMATION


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
	decision = _decision(case)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert "consequences.individual_impact" in decision.missing


def test_an_inapplicable_impact_premise_is_undetermined() -> None:
	# The shared contract requires the mapping. An inapplicable assessment is
	# not silently converted into an empty mapping or a zero.
	case = AssessedCase.from_entries(
		"inapplicable_individual_impact",
		{
			"action_description": Assessment.exact("a routine action"),
			"trust_impact.impact_type": Assessment.exact(()),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.PARENT_CHILD,)
			),
			"consequences.individual_impact": Assessment.inapplicable(
				"the case records no particular persons"
			),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	decision = _decision(case)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert "consequences.individual_impact" in decision.inapplicable
