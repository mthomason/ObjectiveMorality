# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Differential tests: the finite analysis agrees with the authoritative engines."""

from __future__ import annotations

import itertools
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, cast

import pytest

from morals import (
	AssessedCase,
	Assessment,
	EngineContract,
	EngineRegistration,
	ImpactSubject,
	MoralEngine,
	PhilosophicalMoralValue,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	default_engine_registrations,
	load_bundled_case,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration, research_preset
from morals.adapters.engine_adapter import (
	EngineAnalysis,
	EngineAnalysisStatus,
	build_engine_analysis,
)
from morals.computation import (
	BudgetLedger,
	ClaimStrength,
	Determination,
	EvaluationStatus,
	ResourceBudget,
	ScanStatus,
	Verdict,
)
from morals.data.catalog import BUNDLED_CASES

_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_CARE_RELATIONSHIPS = "trust_impact.relationships_affected"
_CARE_INDIVIDUAL = "consequences.individual_impact"
_CARE_ACTION = "action_description"
_CARE_IMPACT = "trust_impact.impact_type"
_CARE_FLOURISHING = "consequences.net_flourishing"


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _view(contract: EngineContract, assignment: Mapping[str, object]) -> object:
	fields: dict[str, object] = {}
	for binding in contract.bindings:
		fields[binding.field_name] = assignment[binding.definition.key]
	premise_type = contract.premise_type
	assert premise_type is not None
	return premise_type(**fields)


def _direct(
	contract: EngineContract,
	engine: MoralEngine[Any, Any],
	action: str,
	assignment: Mapping[str, object],
) -> PhilosophicalMoralValue:
	return cast(
		PhilosophicalMoralValue,
		engine.evaluate_case(action, _view(contract, assignment)),
	)


def _scanned_assignments(
	analysis: EngineAnalysis,
) -> tuple[tuple[str, ...], list[tuple[object, ...]]]:
	assert analysis.domain is not None
	assert analysis.constraint is not None
	assert analysis.classifier is not None
	leaves = analysis.classifier.leaves
	per_leaf = [
		analysis.constraint.allowed.get(leaf, analysis.domain.values[leaf]) for leaf in leaves
	]
	return leaves, per_leaf


def _assert_matches_direct(analysis: EngineAnalysis, engine: MoralEngine[Any, Any]) -> None:
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	leaves, per_leaf = _scanned_assignments(analysis)
	classifier = analysis.classifier
	assert classifier is not None
	combinations = list(itertools.product(*per_leaf))
	direct_verdicts: set[str] = set()
	for combo in combinations:
		assignment = MappingProxyType(dict(zip(leaves, combo)))
		direct = _direct(analysis.contract, engine, analysis.action, assignment)
		assert classifier.evaluate(assignment) == Verdict.verdict(direct.name)
		direct_verdicts.add(direct.name)
	result = analysis.run_scan()
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert result.evaluations == len(combinations)
	assert result.successful == result.evaluations
	assert result.failures == {}
	assert result.witnessed == frozenset(direct_verdicts)
	assert result.upper_bound == frozenset(direct_verdicts)


@pytest.mark.parametrize("case_name", BUNDLED_CASES)  # type: ignore[untyped-decorator]
def test_bundled_cases_match_direct_engine_evaluation(case_name: str) -> None:
	context = load_bundled_case(case_name)
	case = AssessedCase.from_context(context, label=case_name)
	for registration in default_engine_registrations():
		analysis = build_engine_analysis(registration, case_name, case)
		assert analysis.status is EngineAnalysisStatus.SUPPORTED, (
			case_name,
			registration.contract.engine_id,
			analysis.reason,
		)
		engine = registration.engine_factory()
		direct = engine.evaluate_case(
			case_name, registration.contract.premise_from_context(context)
		)
		result = analysis.run_scan()
		assert result.status is ScanStatus.EXHAUSTIVE
		assert result.evaluations == 1
		assert result.failures == {}
		assert result.witnessed == frozenset({direct.name})
		assert result.determination is Determination.UNCONDITIONAL


def test_kantian_boolean_contract_domain_matches_direct() -> None:
	registration = _registration("kantian")
	analysis = build_engine_analysis(
		registration, "kantian", AssessedCase.from_entries("kantian", {})
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	_assert_matches_direct(analysis, registration.engine_factory())
	result = analysis.run_scan()
	assert result.evaluations == 4
	assert result.witnessed == frozenset({"IMPERMISSIBLE", "PERMISSIBLE"})
	assert result.determination is Determination.NOT_DETERMINED


def test_rawlsian_declared_integer_domain_matches_direct() -> None:
	registration = _registration("rawlsian")
	declaration = FiniteDomainDeclaration(
		{_RAWLSIAN_TRUST: (-3, -1, 0, 1, 3)}, note="finite test slice"
	)
	case = AssessedCase.from_entries("rawlsian", {})
	analysis = build_engine_analysis(registration, "rawlsian", case, declaration=declaration)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	_assert_matches_direct(analysis, registration.engine_factory())
	result = analysis.run_scan()
	assert result.evaluations == 5
	assert result.witnessed == frozenset({"JUST", "UNJUST"})


def test_contractualist_mixed_contract_and_declared_domain_matches_direct() -> None:
	registration = _registration("contractualist")
	declaration = FiniteDomainDeclaration({_RAWLSIAN_TRUST: (-2, 0, 2)}, note="finite trust slice")
	case = AssessedCase.from_entries("contractualist", {})
	analysis = build_engine_analysis(registration, "contractualist", case, declaration=declaration)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["trust_impact.breach"] == (False, True)
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (-2, 0, 2)
	_assert_matches_direct(analysis, registration.engine_factory())
	result = analysis.run_scan()
	assert result.evaluations == 6
	assert result.witnessed == frozenset({"IMPERMISSIBLE", "PERMISSIBLE"})


def _care_counterexample_case() -> AssessedCase:
	return AssessedCase.from_entries(
		"care_order",
		{
			_CARE_ACTION: Assessment.exact("a routine administrative filing"),
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_INDIVIDUAL: Assessment.exact({}),
			_CARE_FLOURISHING: Assessment.exact(0),
		},
	)


def test_care_ordering_counterexample_matches_direct() -> None:
	registration = _registration("ethics_of_care")
	small = RelationshipType.CITIZEN_STATE
	big = RelationshipType.NEIGHBOR_NEIGHBOR
	orders = ((big,) + (small,) * 5, (small,) * 5 + (big,))
	declaration = FiniteDomainDeclaration(
		{_CARE_RELATIONSHIPS: orders}, note="ordering counterexample"
	)
	analysis = build_engine_analysis(
		registration,
		"care_order",
		_care_counterexample_case(),
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert _CARE_RELATIONSHIPS in analysis.domain.order_sensitive
	_assert_matches_direct(analysis, registration.engine_factory())
	result = analysis.run_scan()
	assert result.evaluations == 2
	assert result.witnessed == frozenset({"CARING", "NEUTRAL"})
	assert result.determination is Determination.NOT_DETERMINED
	# The big-first order truncates the float sum to 1 and returns NEUTRAL; the
	# big-last order crosses to 2 and returns CARING.
	neutral_order = cast(
		tuple[RelationshipType, ...],
		result.witnesses["NEUTRAL"][_CARE_RELATIONSHIPS],
	)
	caring_order = cast(
		tuple[RelationshipType, ...],
		result.witnesses["CARING"][_CARE_RELATIONSHIPS],
	)
	assert neutral_order[0] is big
	assert caring_order[-1] is big


def test_care_mapping_iteration_order_does_not_change_the_verdict() -> None:
	registration = _registration("ethics_of_care")
	first = AssessedCase.from_entries(
		"care_mapping_first",
		{
			_CARE_ACTION: Assessment.exact("a routine administrative filing"),
			_CARE_IMPACT: Assessment.exact(()),
			_CARE_RELATIONSHIPS: Assessment.exact(()),
			_CARE_INDIVIDUAL: Assessment.exact({ImpactSubject.CHILD: 1, ImpactSubject.PARENT: 2}),
			_CARE_FLOURISHING: Assessment.exact(0),
		},
	)
	second = AssessedCase.from_entries(
		"care_mapping_second",
		{
			_CARE_ACTION: Assessment.exact("a routine administrative filing"),
			_CARE_IMPACT: Assessment.exact(()),
			_CARE_RELATIONSHIPS: Assessment.exact(()),
			_CARE_INDIVIDUAL: Assessment.exact({ImpactSubject.PARENT: 2, ImpactSubject.CHILD: 1}),
			_CARE_FLOURISHING: Assessment.exact(0),
		},
	)
	first_analysis = build_engine_analysis(registration, "care_mapping_first", first)
	second_analysis = build_engine_analysis(registration, "care_mapping_second", second)
	assert first_analysis.supported
	assert second_analysis.supported
	assert first_analysis.run_scan().witnessed == frozenset({"CARING"})
	assert second_analysis.run_scan().witnessed == frozenset({"CARING"})


def test_utilitarian_mixed_overflow_is_a_recorded_failure() -> None:
	registration = _registration("utilitarian")
	declaration = FiniteDomainDeclaration(
		{"consequences.net_utility": (0, 10**400)}, note="overflow boundary"
	)
	case = AssessedCase.from_entries(
		"utilitarian_overflow",
		{
			"consequences.time_horizon": Assessment.exact(TimeHorizon.LONG),
			"consequences.net_flourishing": Assessment.exact(1),
		},
	)
	analysis = build_engine_analysis(
		registration, "utilitarian_overflow", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.classifier is not None
	assert analysis.constraint is not None
	safe = MappingProxyType(
		{
			"consequences.net_utility": 0,
			"consequences.time_horizon": TimeHorizon.LONG,
			"consequences.net_flourishing": 1,
		}
	)
	overflowing = MappingProxyType(
		{
			"consequences.net_utility": 10**400,
			"consequences.time_horizon": TimeHorizon.LONG,
			"consequences.net_flourishing": 1,
		}
	)
	assert analysis.classifier.evaluate(safe) == Verdict.verdict("PERMISSIBLE")
	failure = analysis.classifier.evaluate(overflowing)
	assert failure.status is EvaluationStatus.FAILURE
	assert failure.failure_kind == "overflow"
	with pytest.raises(OverflowError):
		_direct(analysis.contract, registration.engine_factory(), analysis.action, overflowing)
	result = analysis.run_scan()
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.evaluations == 2
	assert result.successful == 1
	assert result.failures == {"overflow": 1}
	assert result.witnessed == frozenset({"PERMISSIBLE"})
	assert result.determination is Determination.CONDITIONAL_ON_SUCCESS


def test_all_overflowing_completions_are_not_determined() -> None:
	registration = _registration("utilitarian")
	case = AssessedCase.from_entries(
		"utilitarian_overflow_only",
		{
			"consequences.net_utility": Assessment.exact(10**400),
			"consequences.time_horizon": Assessment.exact(TimeHorizon.LONG),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	analysis = build_engine_analysis(registration, "utilitarian_overflow_only", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	result = analysis.run_scan()
	assert result.evaluations == 1
	assert result.successful == 0
	assert result.failures == {"overflow": 1}
	assert result.witnessed == frozenset()
	assert result.determination is Determination.NOT_DETERMINED


def test_one_ledger_is_cumulative_across_construction_and_evaluation() -> None:
	registration = _registration("kantian")
	ledger = BudgetLedger()
	case = AssessedCase.from_entries("kantian", {})
	analysis = build_engine_analysis(registration, "kantian", case, ledger=ledger)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	# Two source pulls and two candidate freezes per Boolean leaf, plus four
	# domain freezes.
	assert analysis.budget_usage.validations == 12
	# No ledger argument: the scan continues on the construction ledger.
	result = analysis.run_scan()
	assert result.budget_usage.validations == 16
	assert result.budget_usage.completions == 4
	assert result.budget_usage.evaluations == 4
	assert ledger.usage() == result.budget_usage
	assert analysis.current_budget_usage == result.budget_usage


def test_an_explicit_budget_starts_a_separate_scan_operation() -> None:
	registration = _registration("kantian")
	case = AssessedCase.from_entries("kantian", {})
	analysis = build_engine_analysis(registration, "kantian", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.budget_usage.validations == 12
	result = analysis.run_scan(budget=ResourceBudget())
	# A fresh ledger deliberately excludes construction charges.
	assert result.budget_usage.validations == 4
	assert result.budget_usage.completions == 4
	assert result.budget_usage.evaluations == 4
	assert analysis.current_budget_usage.validations == 12


def test_research_preset_builds_the_same_domain_as_an_explicit_declaration() -> None:
	registration = _registration("rawlsian")
	preset = research_preset("rawlsian")
	preset_analysis = build_engine_analysis(
		registration, "rawlsian", AssessedCase.from_entries("rawlsian", {}), declaration=preset
	)
	explicit_analysis = build_engine_analysis(
		registration,
		"rawlsian",
		AssessedCase.from_entries("rawlsian", {}),
		declaration=FiniteDomainDeclaration(
			{_RAWLSIAN_TRUST: tuple(range(-3, 4))}, note="same slice"
		),
	)
	assert preset_analysis.domain is not None
	assert explicit_analysis.domain is not None
	assert preset_analysis.domain.values == explicit_analysis.domain.values
	assert preset_analysis.domain.strategy.name == "EXPERIMENTAL_PRESET"
	assert explicit_analysis.domain.strategy.name == "EXPLICIT_FINITE"
	assert preset_analysis.run_scan().claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
