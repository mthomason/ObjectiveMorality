# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Adapter integration for basic selected-profile determination."""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

import pytest

from morals import (
	CONTRACTUALIST_CONTRACT,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	PREMISE_TRUST_BREACH,
	AssessedCase,
	Assessment,
	ContractualistEngine,
	EngineRegistration,
	PremiseContractConflict,
	ValueSet,
	default_engine_registrations,
)
from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
	FiniteDomainSource,
	research_preset,
)
from morals.adapters.engine_adapter import build_engine_analysis, prove_engine_threshold
from morals.adapters.profile import (
	InvalidProfileAnalysis,
	ProfileAnalysisStatus,
	build_builtin_profile_analysis,
	build_profile_analysis,
)
from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	ClaimStrength,
	DomainStrategy,
	IntegerRegion,
	ProfileComponent,
	ProfileComponentStatus,
	ProfileEvidenceSource,
	ProfileReport,
	ProfileStatus,
	ProofStatus,
	ResourceBudget,
	SymbolicConstraint,
)

TRUST = PREMISE_SOCIETAL_TRUST_CHANGE.key
BREACH = PREMISE_TRUST_BREACH.key


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _profile_case(
	label: str,
	*,
	trust_values: Optional[tuple[int, ...]] = None,
) -> AssessedCase:
	entries = {}
	if trust_values is not None:
		entries[TRUST] = Assessment.constrained(ValueSet(trust_values))
	return AssessedCase.from_entries(label, entries)


def _declarations() -> dict[str, FiniteDomainSource]:
	return {
		"rawlsian": research_preset("rawlsian"),
		"contractualist": research_preset("contractualist"),
	}


def _affordability_case() -> AssessedCase:
	return AssessedCase.from_entries(
		"affordability",
		{BREACH: Assessment.exact(False)},
	)


def _assert_evidence_replays(
	components: tuple[ProfileComponent, ...],
	report: ProfileReport,
) -> None:
	for retained in report.successful_witnesses:
		observed: list[tuple[str, str]] = []
		for component in components:
			assert component.classifier is not None
			result = component.classifier.evaluate(retained.assignment)
			assert result.ok and result.value is not None
			observed.append((component.engine_id, result.value))
		assert tuple(observed) == retained.vector


def test_negative_trust_profile_is_determined() -> None:
	case = _profile_case("negative", trust_values=(-3, -2, -1))
	analysis = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile",
		case,
		declarations=_declarations(),
	)
	assert analysis.status is ProfileAnalysisStatus.SUPPORTED
	assert analysis.common_domain is not None
	assert analysis.common_domain.leaves == (TRUST, BREACH)
	assert analysis.common_domain.values[TRUST] == (-3, -2, -1, 0, 1, 2, 3)
	assert analysis.common_domain.values[BREACH] == (False, True)
	assert analysis.common_constraint is not None
	assert analysis.common_constraint.allowed[TRUST] == (-3, -2, -1)
	trust_provenance = next(item for item in analysis.leaf_provenance if item.leaf == TRUST)
	assert {source.engine_id for source in trust_provenance.sources} == {
		"rawlsian",
		"contractualist",
	}
	assert all(source.constrained for source in trust_provenance.sources)
	assert all(
		source.strategy is DomainStrategy.EXPERIMENTAL_PRESET for source in trust_provenance.sources
	)

	report = analysis.run()
	assert report.status is ProfileStatus.DETERMINED
	assert report.successful_vector == (
		("rawlsian", "UNJUST"),
		("contractualist", "IMPERMISSIBLE"),
	)
	assert report.vectors_complete is True
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.failure_components == ()
	# Rawlsian paid 3 projected completions; Contractualist paid 6.
	assert report.budget_usage.completions == 9
	_assert_evidence_replays(analysis.components, report)


def test_nonnegative_trust_profile_is_not_determined() -> None:
	case = _profile_case("nonnegative", trust_values=(1, 2, 3))
	analysis = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile",
		case,
		declarations=_declarations(),
	)
	report = analysis.run()
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert report.successful_vector is None
	assert len(report.distinct_successful_vectors) == 2
	assert report.vectors_complete is False
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert report.failure_components == ()
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert "not a global explanation" in report.note
	assert "all-reachable-vector enumeration" in report.note
	_assert_evidence_replays(analysis.components, report)


def test_unconstrained_profile_is_not_determined() -> None:
	case = _profile_case("unconstrained")
	analysis = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile",
		case,
		declarations=_declarations(),
	)
	report = analysis.run()
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert len(report.distinct_successful_vectors) >= 2
	assert report.failure_components == ()
	assert report.budget_usage.completions == 21
	_assert_evidence_replays(analysis.components, report)


def test_profile_affordability_uses_the_intersected_common_domain() -> None:
	large = FiniteDomainDeclaration(
		{TRUST: tuple(range(100))},
		note="large preliminary rawlsian domain",
	)
	narrow = FiniteDomainDeclaration(
		{TRUST: (5,), BREACH: (False, True)},
		note="narrow intersecting domain",
	)
	declarations: dict[str, FiniteDomainSource] = {
		"rawlsian": large,
		"contractualist": narrow,
	}
	for order in (
		("rawlsian", "contractualist"),
		("contractualist", "rawlsian"),
	):
		ledger = BudgetLedger(ResourceBudget(max_completions=2))
		analysis = build_builtin_profile_analysis(
			order,
			"affordability",
			_affordability_case(),
			declarations=declarations,
			ledger=ledger,
		)
		assert analysis.status is ProfileAnalysisStatus.SUPPORTED
		assert analysis.common_domain is not None
		assert analysis.common_domain.values[TRUST] == (5,)
		report = analysis.run()
		assert report.status is ProfileStatus.DETERMINED
		assert report.budget_usage.completions == 2
		assert report.budget_usage.candidates == 0
		assert report.vectors_complete is True


def test_ordinary_engine_analysis_keeps_early_completion_refusal() -> None:
	large = FiniteDomainDeclaration(
		{TRUST: tuple(range(100))},
		note="large preliminary rawlsian domain",
	)
	with pytest.raises(BudgetExhausted) as raised:
		build_engine_analysis(
			_registration("rawlsian"),
			"affordability",
			_affordability_case(),
			declaration=large,
			ledger=BudgetLedger(ResourceBudget(max_completions=2)),
		)
	assert raised.value.hard is True
	assert raised.value.pool.value == "completions"


def test_missing_finite_declaration_is_unsupported_and_not_sampled() -> None:
	case = _profile_case("unconstrained")
	analysis = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile",
		case,
	)
	assert analysis.status is ProfileAnalysisStatus.UNSUPPORTED
	assert analysis.common_domain is None
	assert analysis.common_constraint is None
	assert analysis.current_budget_usage.evaluations == 0
	report = analysis.run()
	assert report.status is ProfileStatus.UNKNOWN
	assert report.common_domain is None
	assert set(report.unsupported_components) == {"rawlsian", "contractualist"}
	assert report.claim_strength is None
	assert report.budget_usage.evaluations == 0
	assert all(
		result.status is ProfileComponentStatus.UNSUPPORTED for result in report.component_results
	)


def test_symbolic_scope_is_not_substituted_into_a_finite_profile() -> None:
	# M6 can prove the Rawlsian threshold over all integers...
	proof = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.between(-3, -1)}),
	)
	assert proof.status is ProofStatus.PROVEN
	# ...but M7 does not turn that proof into a bounded finite sample of the
	# selected profile. A finite common domain still has to be declared.
	case = _profile_case("symbolic-boundary")
	analysis = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile",
		case,
	)
	assert analysis.status is ProfileAnalysisStatus.UNSUPPORTED
	assert analysis.common_domain is None
	assert analysis.current_budget_usage.evaluations == 0


def test_inconsistent_engine_analysis_is_distinct_from_unsupported() -> None:
	case = _profile_case("inconsistent", trust_values=(0,))
	declaration = FiniteDomainDeclaration(
		{TRUST: (-1, 1)},
		note="excludes the constrained value",
	)
	analysis = build_builtin_profile_analysis(
		("rawlsian",),
		"profile",
		case,
		declarations={"rawlsian": declaration},
	)
	assert analysis.status is ProfileAnalysisStatus.INCONSISTENT
	assert analysis.common_domain is not None
	assert analysis.common_domain.values[TRUST] == ()
	report = analysis.run()
	assert report.status is ProfileStatus.INCONSISTENT
	assert report.inconsistent_components
	assert report.unsupported_components == {}
	assert report.component_results[0].status is ProfileComponentStatus.INCONSISTENT


def test_shared_leaf_domains_are_intersected_in_selected_order() -> None:
	case = _profile_case("intersection")
	contractualist = FiniteDomainDeclaration(
		{TRUST: (2, 1, 0), BREACH: (True, False)},
		note="restricted contractualist domain",
	)
	analysis = build_profile_analysis(
		(_registration("rawlsian"), _registration("contractualist")),
		"profile",
		case,
		declarations={
			"rawlsian": research_preset("rawlsian"),
			"contractualist": contractualist,
		},
	)
	assert analysis.status is ProfileAnalysisStatus.SUPPORTED
	assert analysis.common_domain is not None
	# The first selected engine supplies the value order; the intersection
	# removes values the second selected engine does not admit.
	assert analysis.common_domain.values[TRUST] == (0, 1, 2)
	assert analysis.common_domain.values[BREACH] == (True, False)
	report = analysis.run()
	assert report.common_domain is not None
	assert report.common_domain.values[TRUST] == (0, 1, 2)


def test_disjoint_engine_domains_are_inconsistent() -> None:
	case = _profile_case("disjoint")
	rawlsian = FiniteDomainDeclaration({TRUST: (0, 1)}, note="left")
	contractualist = FiniteDomainDeclaration(
		{TRUST: (2, 3), BREACH: (False, True)},
		note="right",
	)
	analysis = build_profile_analysis(
		(_registration("rawlsian"), _registration("contractualist")),
		"profile",
		case,
		declarations={
			"rawlsian": rawlsian,
			"contractualist": contractualist,
		},
	)
	assert analysis.status is ProfileAnalysisStatus.INCONSISTENT
	report = analysis.run()
	assert report.status is ProfileStatus.INCONSISTENT
	assert report.inconsistent_components == {}
	assert report.unsupported_components == {}


def test_shared_premise_definition_conflict_is_refused() -> None:
	altered_trust = replace(
		PREMISE_SOCIETAL_TRUST_CHANGE,
		semantics_id="profile-conflict-test",
	)
	altered_bindings = tuple(
		replace(binding, definition=altered_trust) if binding.definition.key == TRUST else binding
		for binding in CONTRACTUALIST_CONTRACT.bindings
	)
	altered_contract = replace(CONTRACTUALIST_CONTRACT, bindings=altered_bindings)
	altered = EngineRegistration(
		altered_contract,
		"test.altered.contractualist",
		ContractualistEngine,
		canonical=False,
	)
	with pytest.raises(PremiseContractConflict) as raised:
		build_profile_analysis(
			(_registration("rawlsian"), altered),
			"profile",
			_profile_case("conflict"),
		)
	assert raised.value.premise_key == TRUST
	assert set(raised.value.engine_ids) == {"rawlsian", "contractualist"}


def test_declaration_for_an_unselected_engine_is_refused() -> None:
	with pytest.raises(InvalidProfileAnalysis, match="unselected"):
		build_builtin_profile_analysis(
			("rawlsian",),
			"profile",
			_profile_case("declaration"),
			declarations={"contractualist": research_preset("contractualist")},
		)


def test_declaration_pinned_to_another_engine_is_refused() -> None:
	with pytest.raises(InvalidProfileAnalysis, match="pinned"):
		build_builtin_profile_analysis(
			("rawlsian",),
			"profile",
			_profile_case("pinned"),
			declarations={"rawlsian": research_preset("contractualist")},
		)


def test_run_continues_on_the_construction_ledger() -> None:
	case = _profile_case("negative", trust_values=(-3, -2, -1))
	analysis = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile",
		case,
		declarations=_declarations(),
	)
	before = analysis.current_budget_usage
	report = analysis.run()
	after = analysis.current_budget_usage
	assert after.evaluations > before.evaluations
	assert report.budget_usage == after
	assert report.budget_usage.profile_evaluations == report.budget_usage.evaluations


def test_builtin_profile_preserves_selected_order() -> None:
	case = _profile_case("negative", trust_values=(-3, -2, -1))
	analysis = build_builtin_profile_analysis(
		("contractualist", "rawlsian"),
		"profile",
		case,
		declarations=_declarations(),
	)
	assert analysis.engine_ids == ("contractualist", "rawlsian")
	assert analysis.common_domain is not None
	assert analysis.common_domain.leaves == (BREACH, TRUST)
	report = analysis.run()
	assert report.engines == ("contractualist", "rawlsian")
	assert report.status is ProfileStatus.DETERMINED
	assert report.successful_vector == (
		("contractualist", "IMPERMISSIBLE"),
		("rawlsian", "UNJUST"),
	)
