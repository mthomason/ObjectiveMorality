# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The adapter-side M4 background resolver and input binding."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from typing import FrozenSet

from morals import (
	PREMISE_SOCIETAL_TRUST_CHANGE,
	RAWLSIAN_CONTRACT,
	AssessedCase,
	Assessment,
	EngineContract,
	EngineRegistration,
	ImpactSubject,
	PremiseBinding,
	RawlsianEngine,
	RawlsianMoralValue,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	ValueSet,
	default_engine_registrations,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration
from morals.adapters.engine_adapter import EngineAnalysis, build_engine_analysis
from morals.adapters.explanations import (
	BackgroundLeafSource,
	BackgroundStatus,
	BackgroundStrategy,
	resolve_background_domain,
)
from morals.computation import (
	DomainStrategy,
	FoilExclusionStatus,
	FoilReachabilityStatus,
	MinimalityStatus,
	ReasonMode,
	ReasonScope,
	SufficiencyKind,
	established_reasons,
	foil_reasons,
	point_reasons,
)


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _analysis(
	engine_id: str,
	case: AssessedCase,
	declaration: FiniteDomainDeclaration | None = None,
) -> EngineAnalysis:
	return build_engine_analysis(
		_registration(engine_id),
		engine_id,
		case,
		declaration=declaration,
		bind_explanations=True,
	)


def test_kantian_exact_background_is_not_the_determination_singleton() -> None:
	case = AssessedCase.from_entries(
		"kantian",
		{
			"universalized_result.self_collapse": Assessment.exact(True),
			"universalized_result.contradiction_in_will": Assessment.exact(False),
		},
	)
	analysis = _analysis("kantian", case)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.supplied is not None
	assert resolution.restricted_leaves == frozenset()
	assert resolution.case_point is not None
	assert set(resolution.domain.values["universalized_result.self_collapse"]) == {False, True}
	assert set(resolution.domain.values["universalized_result.contradiction_in_will"]) == {
		False,
		True,
	}
	reasons = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"IMPERMISSIBLE",
		mode=ReasonMode.GREEDY,
		validator=analysis.validator,
		ledger=resolution._ledger,
		restricted_leaves=resolution.restricted_leaves,
	)
	assert reasons.reasons
	assert reasons.reasons[0].constraint.allowed == {"universalized_result.self_collapse": (True,)}
	assert reasons.reasons[0].scope is ReasonScope.ASSESSMENT


def test_rawlsian_range_is_established_without_an_exact_value() -> None:
	declaration = FiniteDomainDeclaration(
		{"cooperative_outcome.societal_trust_change": (-3, -2, -1, 0, 1, 2, 3)},
		note="rawlsian background",
		engine_id="rawlsian",
	)
	case = AssessedCase.from_entries(
		"rawlsian_range",
		{
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				ValueSet((-3, -2, -1))
			)
		},
	)
	analysis = _analysis("rawlsian", case, declaration)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case, declaration=declaration)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.supplied is not None
	assert resolution.restricted_leaves == frozenset()
	assert resolution.domain.values["cooperative_outcome.societal_trust_change"] == (
		-3,
		-2,
		-1,
		0,
		1,
		2,
		3,
	)
	report = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"UNJUST",
		mode=ReasonMode.EXHAUSTIVE,
		validator=analysis.validator,
		ledger=resolution._ledger,
	)
	assert report.complete is True
	assert len(report.reasons) == 1
	assert report.reasons[0].constraint.allowed == {
		"cooperative_outcome.societal_trust_change": (-3, -2, -1)
	}


def test_custom_finite_contract_domain_and_declaration_provenance() -> None:
	restricted_trust = replace(PREMISE_SOCIETAL_TRUST_CHANGE, domain_constraint=ValueSet((0, 1)))
	contract = EngineContract(
		engine_id="rawlsian_restricted_explanations",
		display_name="Rawlsian Restricted Explanations",
		version="1",
		verdict_type=RawlsianMoralValue,
		premise_type=RAWLSIAN_CONTRACT.premise_type,
		bindings=(
			PremiseBinding(
				restricted_trust,
				"societal_trust_change",
				"Trust change restricted to a finite definition domain.",
			),
		),
	)

	class _RestrictedRawlsian(RawlsianEngine):
		pass

	_RestrictedRawlsian.contract = contract
	registration = EngineRegistration(
		contract,
		"tests:RestrictedRawlsianExplanations",
		_RestrictedRawlsian,
		canonical=False,
	)
	leaf = "cooperative_outcome.societal_trust_change"
	case = AssessedCase.from_entries(
		"restricted_explanations",
		{},
		definitions=(restricted_trust,),
	)
	analysis = build_engine_analysis(
		registration,
		"restricted_explanations",
		case,
		bind_explanations=True,
	)
	assert analysis.status.value == "supported"
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.domain.values[leaf] == (0, 1)
	assert resolution.supplied is not None
	assert dict(resolution.supplied.allowed) == {}
	assert resolution.strategy is BackgroundStrategy.CONTRACT_DOMAIN
	assert resolution.per_leaf[leaf].source is BackgroundLeafSource.DEFINITION_VALUE_SET
	assert resolution.per_leaf[leaf].restricted is False
	# The resolver's background projects to the same M2 determination domain.
	assert analysis.domain is not None
	assert analysis.domain.values[leaf] == (0, 1)
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}

	declaration = FiniteDomainDeclaration(
		{leaf: (1,)},
		note="custom finite contract narrowed to one value",
		engine_id=contract.engine_id,
	)
	declared_analysis = build_engine_analysis(
		registration,
		"restricted_explanations_declared",
		case,
		declaration=declaration,
		bind_explanations=True,
	)
	assert declared_analysis.status.value == "supported"
	declared_resolution = resolve_background_domain(
		declared_analysis,
		case,
		declaration=declaration,
	)
	assert declared_resolution.status is BackgroundStatus.SUPPORTED
	assert declared_resolution.domain is not None
	assert declared_resolution.domain.values[leaf] == (1,)
	assert declared_resolution.strategy is BackgroundStrategy.EXPLICIT_FINITE
	assert declared_resolution.per_leaf[leaf].source is BackgroundLeafSource.EXPLICIT_DECLARATION


def test_infinite_exact_assessment_is_a_visible_restriction() -> None:
	case = AssessedCase.from_entries(
		"rawlsian_exact",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(5)},
	)
	analysis = _analysis("rawlsian", case)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.strategy is BackgroundStrategy.MIXED_RESTRICTED
	assert resolution.restricted_leaves == frozenset({"cooperative_outcome.societal_trust_change"})
	assert resolution.domain is not None
	assert resolution.supplied is not None
	report = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"JUST",
		mode=ReasonMode.GREEDY,
		validator=analysis.validator,
		ledger=resolution._ledger,
		restricted_leaves=resolution.restricted_leaves,
	)
	assert report.complete is False
	assert report.necessary_leaves is None
	assert report.reasons
	assert report.reasons[0].minimality.value == "minimality_unknown"


def test_infinite_absent_assessment_is_unsupported() -> None:
	case = AssessedCase.from_entries("rawlsian_empty", {})
	analysis = _analysis("rawlsian", case)
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.UNSUPPORTED
	assert resolution.remedy is not None


def test_mismatched_case_is_rejected_by_the_input_binding() -> None:
	first = AssessedCase.from_entries(
		"first",
		{"universalized_result.self_collapse": Assessment.exact(True)},
	)
	second = AssessedCase.from_entries(
		"second",
		{"universalized_result.self_collapse": Assessment.exact(False)},
	)
	analysis = _analysis("kantian", first)
	resolution = resolve_background_domain(analysis, second)
	assert resolution.status is BackgroundStatus.INCOMPATIBLE


class _MutableSource:
	engine_id = "rawlsian"
	strategy = DomainStrategy.EXPLICIT_FINITE
	note = "mutable test source"
	order_sensitive: FrozenSet[str] = frozenset()
	leaves = ("cooperative_outcome.societal_trust_change",)

	def __init__(self, values: tuple[int, ...]) -> None:
		self.values = values

	def values_for(self, leaf: str) -> Iterator[int]:
		return iter(self.values)

	def size_for(self, leaf: str) -> int:
		return len(self.values)


def test_mutated_declaration_fails_the_input_binding() -> None:
	source = _MutableSource((-1, 0, 1))
	case = AssessedCase.from_entries(
		"rawlsian_mutable",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(1)},
	)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"rawlsian_mutable",
		case,
		declaration=source,
		bind_explanations=True,
	)
	assert analysis.status.value == "supported"
	source.values = (-2, -1, 0, 1, 2)
	resolution = resolve_background_domain(analysis, case, declaration=source)
	assert resolution.status is BackgroundStatus.INCOMPATIBLE


def test_contractualist_established_reasons_match_the_research_fixture() -> None:
	trust = "cooperative_outcome.societal_trust_change"
	breach = "trust_impact.breach"
	declaration = FiniteDomainDeclaration(
		{trust: (-3, -2, -1, 0, 1, 2, 3)},
		note="contractualist background",
		engine_id="contractualist",
	)
	case = AssessedCase.from_entries(
		"contractualist_explanations",
		{
			trust: Assessment.exact(-1),
			breach: Assessment.exact(True),
		},
	)
	analysis = _analysis("contractualist", case, declaration)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case, declaration=declaration)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.supplied is not None
	assert resolution.restricted_leaves == frozenset()
	report = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"IMPERMISSIBLE",
		mode=ReasonMode.EXHAUSTIVE,
		validator=analysis.validator,
		ledger=resolution._ledger,
	)
	assert report.complete is True
	assert report.necessary_leaves == ()
	assert report.minimum_cardinality == 1
	assert {tuple(sorted(reason.constraint.allowed)) for reason in report.reasons} == {
		(breach,),
		(trust,),
	}
	assert all(reason.minimality is MinimalityStatus.PROVEN_MINIMAL for reason in report.reasons)


def test_care_multivalued_foil_matches_the_research_fixture() -> None:
	import itertools

	impact_values = tuple(
		tuple(combination)
		for size in range(len(tuple(RelationshipImpact)) + 1)
		for combination in itertools.combinations(tuple(RelationshipImpact), size)
	)
	relationship_values: list[tuple[RelationshipType, ...]] = [()]
	relationship_values.extend((value,) for value in RelationshipType)
	relationship_values.extend(
		(first, second) for first in RelationshipType for second in RelationshipType
	)
	action = "action_description"
	impact = "trust_impact.impact_type"
	relationships = "trust_impact.relationships_affected"
	individual = "consequences.individual_impact"
	flourishing = "consequences.net_flourishing"
	declaration = FiniteDomainDeclaration(
		{
			action: (
				"a routine administrative filing",
				"an action that shows care",
			),
			impact: impact_values,
			relationships: tuple(relationship_values),
			individual: ({}, {ImpactSubject.CHILD: 1}),
			flourishing: (0, 1),
		},
		note="Care research domain",
		engine_id="ethics_of_care",
		order_sensitive=frozenset({relationships}),
	)
	case = AssessedCase.from_entries(
		"care_multivalued_foil",
		{
			action: Assessment.exact("a routine administrative filing"),
			impact: Assessment.exact((RelationshipImpact.NURTURES,)),
			relationships: Assessment.exact((RelationshipType.PARENT_CHILD,)),
			individual: Assessment.exact({}),
			flourishing: Assessment.exact(0),
		},
	)
	analysis = _analysis("ethics_of_care", case, declaration)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case, declaration=declaration)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.case_point is not None
	assert resolution.restricted_leaves == frozenset()
	assert resolution.analysis_completions == 175_616
	report = foil_reasons(
		analysis.classifier,
		{leaf: resolution.case_point[leaf] for leaf in resolution.case_point},
		"NEUTRAL",
		resolution.domain,
		target="CARING",
		validator=analysis.validator,
		ledger=resolution._ledger,
		restricted_leaves=resolution.restricted_leaves,
	)
	assert report.foil_reachability is FoilReachabilityStatus.REACHABLE
	assert report.complete is True
	assert report.exhausted is False
	assert len(report.reasons) == 1
	reason = report.reasons[0]
	assert reason.constraint.allowed == {
		impact: ((RelationshipImpact.NURTURES,),),
		relationships: ((RelationshipType.PARENT_CHILD,),),
	}
	assert reason.foil_exclusion is FoilExclusionStatus.FOIL_EXCLUDED_UNCONDITIONALLY
	# For a three-valued verdict this is a "not NEUTRAL" cube. Target
	# sufficiency is a separate field, not implied by foil exclusion.
	assert reason.target_sufficiency is not None


def test_utilitarian_truncation_reasons_match_the_research_fixture() -> None:
	utility = "consequences.net_utility"
	horizon = "consequences.time_horizon"
	flourishing = "consequences.net_flourishing"
	declaration = FiniteDomainDeclaration(
		{
			utility: tuple(range(-6, 7)),
			flourishing: tuple(range(-3, 4)),
		},
		note="Utilitarian truncation band around zero",
		engine_id="utilitarian",
	)
	fixtures = [
		(
			-6,
			TimeHorizon.SHORT,
			-3,
			"IMPERMISSIBLE",
			{utility: (-6,)},
		),
		(
			-1,
			TimeHorizon.MEDIUM,
			0,
			"NEUTRAL",
			{utility: (-1,), horizon: (TimeHorizon.MEDIUM,), flourishing: (0,)},
		),
		(
			-1,
			TimeHorizon.MEDIUM,
			1,
			"PERMISSIBLE",
			{utility: (-1,), horizon: (TimeHorizon.MEDIUM,), flourishing: (1,)},
		),
	]
	for index, (utility_value, horizon_value, flourishing_value, target, expected) in enumerate(
		fixtures
	):
		case = AssessedCase.from_entries(
			f"utilitarian_{index}",
			{
				utility: Assessment.exact(utility_value),
				horizon: Assessment.exact(horizon_value),
				flourishing: Assessment.exact(flourishing_value),
			},
		)
		analysis = _analysis("utilitarian", case, declaration)
		assert analysis.classifier is not None
		assert analysis.validator is not None
		resolution = resolve_background_domain(analysis, case, declaration=declaration)
		assert resolution.status is BackgroundStatus.SUPPORTED
		assert resolution.domain is not None
		assert resolution.case_point is not None
		assert resolution.restricted_leaves == frozenset()
		report = point_reasons(
			analysis.classifier,
			{leaf: resolution.case_point[leaf] for leaf in resolution.case_point},
			resolution.domain,
			mode=ReasonMode.GREEDY,
			validator=analysis.validator,
			ledger=resolution._ledger,
		)
		assert report.exhausted is False
		assert len(report.reasons) == 1
		reason = report.reasons[0]
		assert reason.target == target
		assert reason.constraint.allowed == expected
		assert reason.sufficiency is SufficiencyKind.UNCONDITIONAL
		# The research prototype reported these as minimality-unknown; the
		# production anchored one-pass proves immediate-subcube minimality.
		assert reason.minimality is MinimalityStatus.PROVEN_MINIMAL


def test_care_assessment_reasons_are_labelled_established_and_hypothetical() -> None:
	from morals.computation import ReasonEstablishment, compatible_completions

	case = AssessedCase.from_entries(
		"care_assess",
		{
			"action_description": Assessment.constrained(
				ValueSet(("an action that shows care", "a caring action that shows care"))
			),
			"trust_impact.impact_type": Assessment.exact(()),
			"trust_impact.relationships_affected": Assessment.exact(()),
			"consequences.individual_impact": Assessment.exact({}),
			"consequences.net_flourishing": Assessment.exact(1),
		},
	)
	analysis = _analysis("ethics_of_care", case)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.supplied is not None
	assert resolution.domain is not None
	assert "action_description" in resolution.restricted_leaves
	established = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"CARING",
		mode=ReasonMode.GREEDY,
		validator=analysis.validator,
		ledger=resolution._ledger,
		restricted_leaves=resolution.restricted_leaves,
	)
	assert established.reasons
	assert established.reasons[0].establishment is ReasonEstablishment.ESTABLISHED_CONSTRAINT
	assert established.reasons[0].constraint.allowed["action_description"] == (
		"an action that shows care",
		"a caring action that shows care",
	)
	assert established.reasons[0].minimality is MinimalityStatus.MINIMALITY_UNKNOWN
	compatible = compatible_completions(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"CARING",
		mode=ReasonMode.GREEDY,
		validator=analysis.validator,
		ledger=resolution._ledger,
		restricted_leaves=resolution.restricted_leaves,
	)
	assert compatible.reasons
	assert compatible.reasons[0].establishment is ReasonEstablishment.COMPATIBLE_COMPLETION
	assert compatible.reasons[0].hypothetical_leaves == ("action_description",)
	assert len(compatible.reasons[0].constraint.allowed["action_description"]) == 1


class _AlternatingSource:
	engine_id = "rawlsian"
	strategy = DomainStrategy.EXPLICIT_FINITE
	note = "alternating test source"
	order_sensitive: FrozenSet[str] = frozenset()
	leaves = ("cooperative_outcome.societal_trust_change",)

	def __init__(self) -> None:
		self.calls = 0
		self.sequences = [(-1, 0, 1), (7, 8, 9)]

	def values_for(self, leaf: str) -> Iterator[int]:
		sequence = self.sequences[self.calls % len(self.sequences)]
		self.calls += 1
		return iter(sequence)

	def size_for(self, leaf: str) -> int:
		return 3


def test_stateful_declaration_cannot_diverge_between_binding_and_resolution() -> None:
	source = _AlternatingSource()
	case = AssessedCase.from_entries(
		"rawlsian_alternating",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
	)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"rawlsian_alternating",
		case,
		declaration=source,
		bind_explanations=True,
	)
	assert analysis.status.value == "supported"
	resolution = resolve_background_domain(analysis, case, declaration=source)
	assert resolution.status is BackgroundStatus.INCOMPATIBLE
