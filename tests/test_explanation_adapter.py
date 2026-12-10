# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The adapter-side M4 background resolver and input binding.

Canonical 0.8 contracts supply the premise keys. Background resolution keeps a
restricted assessment visibly restricted, and no symbolic claim is inferred
from a finite background.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterator
from dataclasses import replace
from typing import FrozenSet, Optional

from morals import (
	CONTRACTUALIST_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
	ETHICS_OF_CARE_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	UTILITARIAN_CONTRACT,
	AssessedCase,
	Assessment,
	ComparisonCompleteness,
	ComplaintReasonableness,
	ComplaintStanding,
	EngineContract,
	EngineRegistration,
	ImpactSubject,
	IntegerType,
	KantianMotive,
	PremiseBinding,
	RawlsianJusticeAsFairnessEngine,
	RelationshipImpact,
	RelationshipType,
	UtilitarianAggregationRule,
	UtilitarianValueTheory,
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
	FoilReachabilityStatus,
	MinimalityStatus,
	ReasonMode,
	ReasonScope,
	SufficiencyKind,
	established_reasons,
	foil_reasons,
	point_reasons,
)

_K_MAXIM_CONCEPTION = "kantian.maxim_fails_conception"
_K_MAXIM_WILL = "kantian.maxim_fails_will"
_K_OMISSION_CONCEPTION = "kantian.omission_fails_conception"
_K_HUMANITY_MEANS = "kantian.humanity_used_merely_as_means"
_K_HUMANITY_ENDS = "kantian.humanity_end_adopted"
_K_MOTIVE = "kantian.motive"

_R_LIBERTIES = "rawlsian.equal_basic_liberties"
_R_FAIR_VALUE = "rawlsian.fair_value_of_political_liberties"
_R_OPPORTUNITY = "rawlsian.fair_equality_of_opportunity"
_R_POSITION = "rawlsian.least_advantaged_position"
_R_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"

_CARE_IMPACT = "trust_impact.impact_type"
_CARE_RELATIONSHIPS = "trust_impact.relationships_affected"
_CARE_INDIVIDUAL = "consequences.individual_impact"


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _analysis(
	engine_id: str,
	case: AssessedCase,
	declaration: Optional[FiniteDomainDeclaration] = None,
) -> EngineAnalysis:
	return build_engine_analysis(
		_registration(engine_id),
		engine_id,
		case,
		declaration=declaration,
		bind_explanations=True,
	)


def _kantian_point_entries() -> dict[str, Assessment]:
	entries = {
		binding.definition.key: Assessment.exact(False)
		for binding in CORRECTED_KANTIAN_CONTRACT.bindings
	}
	entries[_K_MAXIM_CONCEPTION] = Assessment.exact(True)
	entries[_K_HUMANITY_ENDS] = Assessment.exact(True)
	entries[_K_MOTIVE] = Assessment.exact(KantianMotive.DUTY)
	return entries


def test_kantian_exact_background_is_not_the_determination_singleton() -> None:
	case = AssessedCase.from_entries(
		"kantian", _kantian_point_entries(), CORRECTED_KANTIAN_CONTRACT.may_read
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
	assert set(resolution.domain.values[_K_MAXIM_CONCEPTION]) == {False, True}
	assert set(resolution.domain.values[_K_MOTIVE]) == set(KantianMotive)
	reasons = point_reasons(
		analysis.classifier,
		dict(resolution.case_point),
		resolution.domain,
		mode=ReasonMode.GREEDY,
		validator=analysis.validator,
		ledger=resolution._ledger,
	)
	assert len(reasons.reasons) == 1
	assert reasons.reasons[0].target == "IMPERMISSIBLE_PERFECT_DUTY"
	assert reasons.reasons[0].constraint.allowed == {_K_MAXIM_CONCEPTION: (True,)}
	assert reasons.reasons[0].minimality is MinimalityStatus.PROVEN_MINIMAL


def test_rawlsian_range_is_established_without_an_exact_value() -> None:
	declaration = FiniteDomainDeclaration(
		{
			_R_POSITION: (0, 1, 2),
			_R_BEST_ALTERNATIVE: (0, 1, 2),
		},
		note="rawlsian background",
		engine_id="rawlsian",
	)
	case = AssessedCase.from_entries(
		"rawlsian_range",
		{
			_R_LIBERTIES: Assessment.exact(True),
			_R_FAIR_VALUE: Assessment.exact(True),
			_R_OPPORTUNITY: Assessment.exact(True),
			_R_POSITION: Assessment.constrained(ValueSet((0, 1))),
			_R_BEST_ALTERNATIVE: Assessment.exact(2),
		},
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.may_read,
	)
	analysis = _analysis("rawlsian", case, declaration)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case, declaration=declaration)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.supplied is not None
	assert resolution.restricted_leaves == frozenset()
	assert resolution.domain.values[_R_POSITION] == (0, 1, 2)
	assert resolution.domain.values[_R_BEST_ALTERNATIVE] == (0, 1, 2)
	report = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"VIOLATES_DIFFERENCE_PRINCIPLE",
		mode=ReasonMode.EXHAUSTIVE,
		validator=analysis.validator,
		ledger=resolution._ledger,
	)
	assert report.complete is True
	assert len(report.reasons) == 1
	assert report.reasons[0].constraint.allowed[_R_POSITION] == (0, 1)
	assert report.reasons[0].constraint.allowed[_R_BEST_ALTERNATIVE] == (2,)


def test_custom_finite_contract_domain_and_declaration_provenance() -> None:
	integer_definitions = tuple(
		binding.definition
		for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings
		if isinstance(binding.definition.value_type, IntegerType)
	)
	assert len(integer_definitions) == 2
	restricted = tuple(
		replace(definition, domain_constraint=ValueSet((0, 1)))
		for definition in integer_definitions
	)
	bindings = tuple(
		PremiseBinding(
			restricted[0]
			if binding.definition.key == integer_definitions[0].key
			else restricted[1]
			if binding.definition.key == integer_definitions[1].key
			else binding.definition,
			binding.field_name,
			binding.interpretation,
		)
		for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings
	)
	contract = EngineContract(
		engine_id="rawlsian_restricted_explanations",
		display_name="Rawlsian Restricted Explanations",
		version="2",
		verdict_type=RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.verdict_type,
		premise_type=RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.premise_type,
		bindings=bindings,
	)

	class _RestrictedRawlsian(RawlsianJusticeAsFairnessEngine):
		pass

	_RestrictedRawlsian.contract = contract
	registration = EngineRegistration(
		contract,
		"tests:RestrictedRawlsianExplanations",
		_RestrictedRawlsian,
		canonical=False,
	)
	leaf = integer_definitions[0].key
	definitions = tuple(binding.definition for binding in contract.bindings)
	case = AssessedCase.from_entries("restricted_explanations", {}, definitions)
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
		{
			_R_LIBERTIES: Assessment.exact(True),
			_R_FAIR_VALUE: Assessment.exact(True),
			_R_OPPORTUNITY: Assessment.exact(True),
			_R_POSITION: Assessment.exact(1),
			_R_BEST_ALTERNATIVE: Assessment.exact(1),
		},
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.may_read,
	)
	analysis = _analysis("rawlsian", case)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.strategy is BackgroundStrategy.MIXED_RESTRICTED
	assert resolution.restricted_leaves == frozenset({_R_POSITION, _R_BEST_ALTERNATIVE})
	assert resolution.domain is not None
	assert resolution.supplied is not None
	report = established_reasons(
		analysis.classifier,
		resolution.supplied,
		resolution.domain,
		"JUST_BASIC_STRUCTURE",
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
	case = AssessedCase.from_entries(
		"rawlsian_empty", {}, RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.may_read
	)
	analysis = _analysis("rawlsian", case)
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.UNSUPPORTED
	assert resolution.remedy is not None


def test_mismatched_case_is_rejected_by_the_input_binding() -> None:
	first = AssessedCase.from_entries(
		"first",
		{_K_MAXIM_CONCEPTION: Assessment.exact(True)},
		CORRECTED_KANTIAN_CONTRACT.may_read,
	)
	second = AssessedCase.from_entries(
		"second",
		{_K_MAXIM_CONCEPTION: Assessment.exact(False)},
		CORRECTED_KANTIAN_CONTRACT.may_read,
	)
	analysis = _analysis("kantian", first)
	resolution = resolve_background_domain(analysis, second)
	assert resolution.status is BackgroundStatus.INCOMPATIBLE


class _MutableSource:
	engine_id = "rawlsian"
	strategy = DomainStrategy.EXPLICIT_FINITE
	note = "mutable test source"
	order_sensitive: FrozenSet[str] = frozenset()
	leaves = (_R_POSITION,)

	def __init__(self, values: tuple[int, ...]) -> None:
		self.values = values

	def values_for(self, leaf: str) -> Iterator[int]:
		return iter(self.values)

	def size_for(self, leaf: str) -> int:
		return len(self.values)


def test_mutated_declaration_fails_the_input_binding() -> None:
	source = _MutableSource((0, 1, 2))
	case = AssessedCase.from_entries(
		"rawlsian_mutable",
		{
			_R_LIBERTIES: Assessment.exact(True),
			_R_FAIR_VALUE: Assessment.exact(True),
			_R_OPPORTUNITY: Assessment.exact(True),
			_R_POSITION: Assessment.exact(1),
			_R_BEST_ALTERNATIVE: Assessment.exact(0),
		},
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.may_read,
	)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"rawlsian_mutable",
		case,
		declaration=source,
		bind_explanations=True,
	)
	assert analysis.status.value == "supported"
	source.values = (1, 2, 3)
	resolution = resolve_background_domain(analysis, case, declaration=source)
	assert resolution.status is BackgroundStatus.INCOMPATIBLE


def test_contractualist_exact_text_and_list_assessments_remain_restricted() -> None:
	entries = {
		"contractualist.principle": Assessment.exact("a permitting principle"),
		"contractualist.alternative_principle": Assessment.exact("a forbidding principle"),
		"contractualist.objection_burdens": Assessment.exact((0,)),
		"contractualist.alternative_burdens": Assessment.exact((1,)),
		"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
		"contractualist.objection_reasonableness": Assessment.exact(
			(ComplaintReasonableness.REASONABLE_BASIS,)
		),
		"contractualist.informed": Assessment.exact(True),
		"contractualist.unforced": Assessment.exact(True),
		"contractualist.general": Assessment.exact(True),
	}
	case = AssessedCase.from_entries(
		"contractualist_explanations",
		entries,
		CONTRACTUALIST_CONTRACT.may_read,
	)
	analysis = _analysis("contractualist", case)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.strategy is BackgroundStrategy.MIXED_RESTRICTED
	assert resolution.restricted_leaves == frozenset(
		{
			"contractualist.principle",
			"contractualist.alternative_principle",
			"contractualist.objection_burdens",
			"contractualist.alternative_burdens",
			"contractualist.standing",
			"contractualist.objection_reasonableness",
		}
	)
	domain = resolution.domain
	supplied = resolution.supplied
	classifier = analysis.classifier
	validator = analysis.validator
	assert domain is not None
	assert supplied is not None
	assert classifier is not None
	assert validator is not None
	report = established_reasons(
		classifier,
		supplied,
		domain,
		"JUSTIFIABLE",
		mode=ReasonMode.GREEDY,
		validator=validator,
		ledger=resolution._ledger,
		restricted_leaves=resolution.restricted_leaves,
	)
	assert report.complete is False
	assert report.necessary_leaves is None
	assert report.reasons
	assert report.reasons[0].scope is ReasonScope.ASSESSMENT


def test_care_multivalued_foil_matches_the_relational_rule() -> None:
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
	declaration = FiniteDomainDeclaration(
		{
			_CARE_IMPACT: impact_values,
			_CARE_RELATIONSHIPS: tuple(relationship_values),
			_CARE_INDIVIDUAL: (
				{},
				{ImpactSubject.CHILD: 1},
				{ImpactSubject.CHILD: -1},
				{ImpactSubject.STRANGER: 1},
			),
		},
		note="Care explicit relational domain",
		engine_id="ethics_of_care",
		order_sensitive=frozenset({_CARE_RELATIONSHIPS}),
	)
	case = AssessedCase.from_entries(
		"care_multivalued_foil",
		{
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_RELATIONSHIPS: Assessment.exact((RelationshipType.PARENT_CHILD,)),
			_CARE_INDIVIDUAL: Assessment.exact({ImpactSubject.CHILD: 1}),
		},
		ETHICS_OF_CARE_CONTRACT.may_read,
	)
	analysis = _analysis("ethics_of_care", case, declaration)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case, declaration=declaration)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.case_point is not None
	assert resolution.restricted_leaves == frozenset()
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
	assert reason.foil == "NEUTRAL"
	assert reason.target == "CARING"
	assert _CARE_RELATIONSHIPS in reason.constraint.allowed
	assert reason.target_sufficiency is not None


def test_utilitarian_point_reasons_match_the_corrected_rule() -> None:
	entries = {
		"consequences.net_utility": Assessment.exact(1),
		"utilitarian.alternative_utilities": Assessment.exact((0,)),
		"utilitarian.comparison_completeness": Assessment.exact(ComparisonCompleteness.COMPLETE),
		"utilitarian.value_theory": Assessment.exact(UtilitarianValueTheory.HEDONISTIC),
		"utilitarian.aggregation_rule": Assessment.exact(UtilitarianAggregationRule.TOTAL),
	}
	case = AssessedCase.from_entries("utilitarian", entries, UTILITARIAN_CONTRACT.may_read)
	analysis = _analysis("utilitarian", case)
	assert analysis.classifier is not None
	assert analysis.validator is not None
	resolution = resolve_background_domain(analysis, case)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.case_point is not None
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
	assert reason.target == "OPTIMAL"
	assert reason.sufficiency is SufficiencyKind.UNCONDITIONAL
	assert reason.minimality is MinimalityStatus.PROVEN_MINIMAL
	assert "utilitarian.comparison_completeness" in reason.constraint.allowed


# The corrected care rule ignores action prose. The old
# action-description-constraint reason test described the keyword heuristic and
# was removed. The relational premises and their verdict effects are covered in
# tests/test_tradition_ethics_of_care.py.


class _AlternatingSource:
	engine_id = "rawlsian"
	strategy = DomainStrategy.EXPLICIT_FINITE
	note = "alternating test source"
	order_sensitive: FrozenSet[str] = frozenset()
	leaves = (_R_POSITION,)

	def __init__(self) -> None:
		self.calls = 0
		self.sequences = [(0, 1, 2), (7, 8, 9)]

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
		{
			_R_LIBERTIES: Assessment.exact(True),
			_R_FAIR_VALUE: Assessment.exact(True),
			_R_OPPORTUNITY: Assessment.exact(True),
			_R_POSITION: Assessment.exact(0),
			_R_BEST_ALTERNATIVE: Assessment.exact(0),
		},
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.may_read,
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
