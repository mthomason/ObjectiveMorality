# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Adapter integration for canonical selected-profile determination.

Canonical 0.8 engines do not share premise keys, so a profile's common domain
is the union of each engine's own resolved domain. Independence is not a
sharing relation: every leaf still appears once, in first-occurrence order.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from morals import (
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	EngineRegistration,
	KantianMotive,
	PremiseContractConflict,
	PremiseDefinition,
	RawlsianJusticeAsFairnessEngine,
	ValueSet,
	default_engine_registrations,
)
from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
	FiniteDomainSource,
)
from morals.adapters.engine_adapter import build_engine_analysis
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

_R_LIBERTIES = "rawlsian.equal_basic_liberties"
_R_FAIR_VALUE = "rawlsian.fair_value_of_political_liberties"
_R_OPPORTUNITY = "rawlsian.fair_equality_of_opportunity"
_R_POSITION = "rawlsian.least_advantaged_position"
_R_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"
_K_MAXIM_CONCEPTION = "kantian.maxim_fails_conception"
_K_HUMANITY_ENDS = "kantian.humanity_end_adopted"
_K_MOTIVE = "kantian.motive"

_RAWLSIAN_LEAVES = (
	_R_LIBERTIES,
	_R_FAIR_VALUE,
	_R_OPPORTUNITY,
	_R_POSITION,
	_R_BEST_ALTERNATIVE,
)
_KANTIAN_LEAVES = tuple(binding.definition.key for binding in CORRECTED_KANTIAN_CONTRACT.bindings)


def _definitions(*contracts: object) -> tuple[PremiseDefinition, ...]:
	definitions: list[PremiseDefinition] = []
	seen: set[str] = set()
	for contract in contracts:
		for binding in contract.bindings:  # type: ignore[attr-defined]
			key = binding.definition.key
			if key in seen:
				continue
			seen.add(key)
			definitions.append(binding.definition)
	return tuple(definitions)


_DEFINITIONS = _definitions(
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
)


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _case(label: str, entries: dict[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries, _DEFINITIONS)


def _rawlsian_point_entries() -> dict[str, Assessment]:
	return {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
		_R_POSITION: Assessment.exact(1),
		_R_BEST_ALTERNATIVE: Assessment.exact(1),
	}


def _kantian_point_entries() -> dict[str, Assessment]:
	entries = {
		binding.definition.key: Assessment.exact(False)
		for binding in CORRECTED_KANTIAN_CONTRACT.bindings
	}
	entries[_K_HUMANITY_ENDS] = Assessment.exact(True)
	entries[_K_MOTIVE] = Assessment.exact(KantianMotive.INCLINATION)
	return entries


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


def test_determined_profile_uses_one_common_domain_for_both_engines() -> None:
	entries = {**_rawlsian_point_entries(), **_kantian_point_entries()}
	analysis = build_builtin_profile_analysis(
		("rawlsian", "kantian"), "profile", _case("profile", entries)
	)
	assert analysis.status is ProfileAnalysisStatus.SUPPORTED
	assert analysis.common_domain is not None
	assert analysis.common_domain.leaves == _RAWLSIAN_LEAVES + _KANTIAN_LEAVES
	for leaf in analysis.common_domain.leaves:
		assert len(analysis.common_domain.values[leaf]) == 1

	report = analysis.run()
	assert report.status is ProfileStatus.DETERMINED
	assert report.successful_vector == (
		("rawlsian", "JUST_BASIC_STRUCTURE"),
		("kantian", "PERMISSIBLE_FROM_INCLINATION"),
	)
	assert report.vectors_complete is True
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.failure_components == ()
	assert report.budget_usage.completions == 2
	_assert_evidence_replays(analysis.components, report)


def test_a_partial_engine_makes_the_profile_not_determined() -> None:
	# The complete Kantian contract has 96 finite completions and all six
	# canonical verdicts; the Rawlsian point is exact.
	analysis = build_builtin_profile_analysis(
		("rawlsian", "kantian"),
		"profile",
		_case("profile", _rawlsian_point_entries()),
	)
	assert analysis.status is ProfileAnalysisStatus.SUPPORTED
	report = analysis.run()
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert report.successful_vector is None
	assert len(report.distinct_successful_vectors) >= 2
	assert report.failure_components == ()
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert "not a global explanation" in report.note
	_assert_evidence_replays(analysis.components, report)


def test_profile_affordability_uses_the_actual_common_product() -> None:
	entries = {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
		_R_BEST_ALTERNATIVE: Assessment.exact(0),
		**_kantian_point_entries(),
	}
	case = _case("affordability", entries)
	narrow = FiniteDomainDeclaration(
		{_R_POSITION: (5,)},
		note="narrow intersecting domain",
		engine_id="rawlsian",
	)
	declarations: dict[str, FiniteDomainSource] = {"rawlsian": narrow}
	for order in (("rawlsian", "kantian"), ("kantian", "rawlsian")):
		ledger = BudgetLedger(ResourceBudget(max_completions=2))
		analysis = build_builtin_profile_analysis(
			order,
			"affordability",
			case,
			declarations=declarations,
			ledger=ledger,
		)
		assert analysis.status is ProfileAnalysisStatus.SUPPORTED
		assert analysis.common_domain is not None
		assert analysis.common_domain.values[_R_POSITION] == (5,)
		assert analysis.common_domain.values[_R_BEST_ALTERNATIVE] == (0,)
		report = analysis.run()
		assert report.status is ProfileStatus.DETERMINED
		assert report.budget_usage.completions == 2
		assert report.vectors_complete is True


def test_ordinary_engine_analysis_keeps_early_completion_refusal() -> None:
	entries = {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
		_R_BEST_ALTERNATIVE: Assessment.exact(0),
	}
	case = _case("affordability", entries)
	large = FiniteDomainDeclaration(
		{_R_POSITION: tuple(range(100))},
		note="large preliminary rawlsian domain",
		engine_id="rawlsian",
	)
	with pytest.raises(BudgetExhausted) as raised:
		build_engine_analysis(
			_registration("rawlsian"),
			"affordability",
			case,
			declaration=large,
			ledger=BudgetLedger(ResourceBudget(max_completions=2)),
		)
	assert raised.value.hard is True
	assert raised.value.pool.value == "completions"


def test_missing_finite_declaration_is_unsupported_and_not_sampled() -> None:
	analysis = build_builtin_profile_analysis(
		("rawlsian", "kantian"),
		"profile",
		_case("unconstrained", {}),
	)
	assert analysis.status is ProfileAnalysisStatus.UNSUPPORTED
	assert analysis.common_domain is None
	assert analysis.common_constraint is None
	assert analysis.current_budget_usage.evaluations == 0
	report = analysis.run()
	assert report.status is ProfileStatus.UNKNOWN
	assert report.common_domain is None
	assert "rawlsian" in report.unsupported_components
	assert report.claim_strength is None
	assert report.budget_usage.evaluations == 0
	rawlsian = next(result for result in report.component_results if result.engine_id == "rawlsian")
	assert rawlsian.status is ProfileComponentStatus.UNSUPPORTED


def test_refused_symbolic_claim_is_not_substituted_into_a_finite_profile() -> None:
	from morals.adapters.engine_adapter import prove_engine_threshold

	proof = prove_engine_threshold(
		"rawlsian",
		"probe",
		"VIOLATES_DIFFERENCE_PRINCIPLE",
		constraint=SymbolicConstraint(regions={_R_POSITION: IntegerRegion.at_least(0)}),
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None
	assert proof.eligibility is None

	analysis = build_builtin_profile_analysis(
		("rawlsian", "kantian"),
		"profile",
		_case("symbolic-boundary", {}),
	)
	assert analysis.status is ProfileAnalysisStatus.UNSUPPORTED
	assert analysis.common_domain is None
	assert analysis.current_budget_usage.evaluations == 0


def test_inconsistent_engine_analysis_is_distinct_from_unsupported() -> None:
	entries = {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
		_R_POSITION: Assessment.constrained(ValueSet((0,))),
		_R_BEST_ALTERNATIVE: Assessment.exact(0),
	}
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (1, 2)},
		note="excludes the constrained value",
		engine_id="rawlsian",
	)
	analysis = build_builtin_profile_analysis(
		("rawlsian",),
		"profile",
		_case("inconsistent", entries),
		declarations={"rawlsian": declaration},
	)
	assert analysis.status is ProfileAnalysisStatus.INCONSISTENT
	assert analysis.common_domain is not None
	assert analysis.common_domain.values[_R_POSITION] == ()
	report = analysis.run()
	assert report.status is ProfileStatus.INCONSISTENT
	assert report.inconsistent_components
	assert report.unsupported_components == {}
	assert report.component_results[0].status is ProfileComponentStatus.INCONSISTENT


def test_an_empty_per_engine_intersection_is_inconsistent() -> None:
	entries = {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
		_R_POSITION: Assessment.constrained(ValueSet((2, 3))),
		_R_BEST_ALTERNATIVE: Assessment.exact(0),
	}
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (0, 1)},
		note="disjoint from the constrained assessment",
		engine_id="rawlsian",
	)
	analysis = build_builtin_profile_analysis(
		("rawlsian",),
		"profile",
		_case("disjoint", entries),
		declarations={"rawlsian": declaration},
	)
	assert analysis.status is ProfileAnalysisStatus.INCONSISTENT
	report = analysis.run()
	assert report.status is ProfileStatus.INCONSISTENT
	assert report.inconsistent_components
	assert report.unsupported_components == {}


def test_shared_premise_definition_conflict_is_refused() -> None:
	altered_definition = replace(
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings[0].definition,
		semantics_id="profile-conflict-test",
	)
	altered_bindings = tuple(
		replace(binding, definition=altered_definition)
		if binding.definition.key == altered_definition.key
		else binding
		for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings
	)
	altered_contract = replace(
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
		engine_id="rawlsian_altered",
		display_name="Rawlsian Altered",
		bindings=altered_bindings,
	)
	altered = EngineRegistration(
		altered_contract,
		"test.altered.rawlsian",
		RawlsianJusticeAsFairnessEngine,
		canonical=False,
	)
	with pytest.raises(PremiseContractConflict) as raised:
		build_profile_analysis(
			(_registration("rawlsian"), altered),
			"profile",
			_case("conflict", {}),
		)
	assert raised.value.premise_key == _R_LIBERTIES
	assert set(raised.value.engine_ids) == {"rawlsian", "rawlsian_altered"}


def test_per_engine_declarations_are_sliced_to_their_own_contract() -> None:
	entries = {**_kantian_point_entries()}
	rawlsian_declaration = FiniteDomainDeclaration(
		{
			_R_POSITION: (0, 1),
			_R_BEST_ALTERNATIVE: (0, 1),
		},
		note="rawlsian only",
		engine_id="rawlsian",
	)
	analysis = build_builtin_profile_analysis(
		("rawlsian", "kantian"),
		"profile",
		_case("sliced", entries),
		declarations={"rawlsian": rawlsian_declaration},
	)
	assert analysis.status is ProfileAnalysisStatus.SUPPORTED
	assert analysis.common_domain is not None
	assert analysis.common_domain.leaves == _RAWLSIAN_LEAVES + _KANTIAN_LEAVES
	assert analysis.common_domain.values[_R_POSITION] == (0, 1)
	# One selected engine used an explicit declaration, so the common domain
	# reports the strongest provenance in the profile rather than pretending it
	# was wholly contract-derived.
	assert analysis.common_domain.strategy is DomainStrategy.EXPLICIT_FINITE
	for source in analysis.leaf_provenance:
		if source.leaf in (_R_POSITION, _R_BEST_ALTERNATIVE):
			assert source.sources[0].strategy is DomainStrategy.EXPLICIT_FINITE


def test_declaration_for_an_unselected_engine_is_refused() -> None:
	with pytest.raises(InvalidProfileAnalysis, match="unselected"):
		build_builtin_profile_analysis(
			("rawlsian",),
			"profile",
			_case("declaration", _rawlsian_point_entries()),
			declarations={
				"kantian": FiniteDomainDeclaration(
					{_K_MAXIM_CONCEPTION: (False, True)},
					engine_id="kantian",
				)
			},
		)


def test_declaration_pinned_to_another_engine_is_refused() -> None:
	with pytest.raises(InvalidProfileAnalysis, match="pinned"):
		build_builtin_profile_analysis(
			("rawlsian",),
			"profile",
			_case("pinned", _rawlsian_point_entries()),
			declarations={
				"rawlsian": FiniteDomainDeclaration(
					{_R_POSITION: (1,)},
					engine_id="kantian",
				)
			},
		)


def test_run_continues_on_the_construction_ledger() -> None:
	entries = {**_rawlsian_point_entries(), **_kantian_point_entries()}
	analysis = build_builtin_profile_analysis(
		("rawlsian", "kantian"), "profile", _case("profile", entries)
	)
	before = analysis.current_budget_usage
	report = analysis.run()
	after = analysis.current_budget_usage
	assert after.evaluations > before.evaluations
	assert report.budget_usage == after
	assert report.budget_usage.profile_evaluations == report.budget_usage.evaluations


def test_builtin_profile_preserves_selected_order() -> None:
	entries = {**_rawlsian_point_entries(), **_kantian_point_entries()}
	analysis = build_builtin_profile_analysis(
		("kantian", "rawlsian"),
		"profile",
		_case("profile", entries),
	)
	assert analysis.engine_ids == ("kantian", "rawlsian")
	assert analysis.common_domain is not None
	assert analysis.common_domain.leaves == _KANTIAN_LEAVES + _RAWLSIAN_LEAVES
	report = analysis.run()
	assert report.engines == ("kantian", "rawlsian")
	assert report.status is ProfileStatus.DETERMINED
	assert report.successful_vector == (
		("kantian", "PERMISSIBLE_FROM_INCLINATION"),
		("rawlsian", "JUST_BASIC_STRUCTURE"),
	)
