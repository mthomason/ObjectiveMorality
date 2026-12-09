# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Supporting analysis preparation: profile binding and acquisition preflight."""

from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction

import pytest

from morals import AssessedCase, Assessment, EngineRegistration, default_engine_registrations
from morals.adapters.declared_domains import FiniteDomainDeclaration, research_preset
from morals.adapters.engine_adapter import EngineAnalysisStatus, build_engine_analysis
from morals.adapters.explanations import BackgroundStatus, resolve_background_domain
from morals.adapters.profile import build_builtin_profile_analysis
from morals.adapters.sufficiency import (
	AcquisitionSectionStatus,
	TerminationKind,
	analyze_sufficiency,
)
from morals.computation import (
	BudgetLedger,
	BudgetUsage,
	Constraint,
	DomainStrategy,
	ResourceBudget,
	UniformPrior,
	UnitCostModel,
	acquisition_state_bound,
	minimax_acquisition,
)

_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_BREACH = "trust_impact.breach"
_SELF_COLLAPSE = "universalized_result.self_collapse"
_CONTRADICTION = "universalized_result.contradiction_in_will"


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries)


def test_profile_analysis_binds_every_component_for_explanations() -> None:
	case = _case(
		"profile",
		{
			_RAWLSIAN_TRUST: Assessment.exact(-1),
			_BREACH: Assessment.exact(True),
		},
	)
	profile = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile action",
		case,
		bind_explanations=True,
	)
	assert profile.status.value == "supported"
	for analysis in profile.analyses:
		assert analysis.status is EngineAnalysisStatus.SUPPORTED
		background = resolve_background_domain(analysis, case, ledger=profile.operation_ledger)
		assert background.status is BackgroundStatus.SUPPORTED


def test_profile_analysis_leaves_binding_off_by_default() -> None:
	case = _case(
		"profile",
		{
			_RAWLSIAN_TRUST: Assessment.exact(-1),
			_BREACH: Assessment.exact(True),
		},
	)
	profile = build_builtin_profile_analysis(
		("rawlsian", "contractualist"),
		"profile action",
		case,
	)
	for analysis in profile.analyses:
		background = resolve_background_domain(analysis, case, ledger=profile.operation_ledger)
		assert background.status is BackgroundStatus.INCOMPATIBLE


def test_acquisition_state_bound_matches_the_acquisition_engine() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.classifier is not None
	assert analysis.domain is not None
	assert analysis.constraint is not None
	bound = acquisition_state_bound(
		analysis.classifier,
		analysis.domain,
		analysis.constraint,
	)
	result = minimax_acquisition(
		analysis.classifier,
		analysis.domain,
		analysis.constraint,
		ledger=analysis.operation_ledger,
		validator=analysis.validator,
	)
	assert result.state_bound == bound
	assert bound == 9


def test_acquisition_state_bound_charges_nothing_and_does_not_terminate() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	assert analysis.classifier is not None
	assert analysis.domain is not None
	assert analysis.constraint is not None
	ledger = BudgetLedger(ResourceBudget(max_states=1))
	before: BudgetUsage = ledger.usage()
	bound = acquisition_state_bound(
		analysis.classifier,
		analysis.domain,
		analysis.constraint,
	)
	assert bound == 9
	assert ledger.usage() == before
	assert ledger.termination is None


def test_acquisition_state_bound_rejects_malformed_inputs() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	assert analysis.classifier is not None
	assert analysis.domain is not None
	with pytest.raises(TypeError):
		acquisition_state_bound(object(), analysis.domain)  # type: ignore[arg-type]
	with pytest.raises(TypeError):
		acquisition_state_bound(analysis.classifier, object())  # type: ignore[arg-type]
	with pytest.raises(ValueError):
		acquisition_state_bound(
			analysis.classifier,
			analysis.domain,
			Constraint({_SELF_COLLAPSE: ()}),
		)


def test_acquisition_preflight_is_reported_without_charging_states() -> None:
	case = _case("kantian", {})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		permissive_leaves=(_SELF_COLLAPSE,),
		budget=ResourceBudget(max_states=5),
	)
	assert result.terminated is False
	record = result.engines[0]
	assert record.acquisition_status.value == "not_attempted"
	assert record.acquisition is None
	assert record.acquisition_preflight is not None
	assert record.acquisition_preflight.required_states == 9
	assert record.acquisition_preflight.remaining_states == 5
	assert result.budget_usage.states == 0
	assert record.permissive


def test_expected_cost_requires_a_supplied_model() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency("action", case, engine_ids=("kantian",))
	record = result.engines[0]
	assert record.expected_cost is None
	assert record.expected_cost_model is None
	assert record.expected_cost_note


def test_explicit_declaration_is_snapshotted() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	declaration = FiniteDomainDeclaration(
		{
			_SELF_COLLAPSE: (False, True),
			_CONTRADICTION: (False, True),
		},
		note="explicit test declaration",
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration},
	)
	assert result.terminated is False
	assert len(result.domain_declarations) == 1
	snapshot = result.domain_declarations[0]
	assert snapshot.strategy is DomainStrategy.EXPLICIT_FINITE
	assert snapshot.values is not None
	assert snapshot.sizes is None


def test_research_preset_is_snapshotted_by_size_not_values() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": research_preset("kantian")},
	)
	assert result.terminated is False
	snapshot = result.domain_declarations[0]
	assert snapshot.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert snapshot.values is None
	assert snapshot.sizes == {_SELF_COLLAPSE: 2, _CONTRADICTION: 2}
	assert snapshot.unknown_sizes == ()


class _CustomPrior:
	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return Fraction(1)


class _CustomCostModel:
	def cost(self, leaf: str) -> Fraction:
		return Fraction(1)


class _CountingPrior:
	def __init__(self) -> None:
		self.calls = 0

	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		self.calls += 1
		return Fraction(1)


class _CountingCostModel:
	def __init__(self) -> None:
		self.calls = 0

	def cost(self, leaf: str) -> Fraction:
		self.calls += 1
		return Fraction(1)


class _NegativePrior:
	def weight(self, assignment: Mapping[str, object]) -> Fraction:
		return Fraction(-1)


class _NegativeCostModel:
	def cost(self, leaf: str) -> Fraction:
		return Fraction(-1)


def test_soft_validation_exhaustion_during_background_is_a_termination() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	declaration = FiniteDomainDeclaration(
		{
			_SELF_COLLAPSE: (False, True),
			_CONTRADICTION: (False, True),
		},
		note="test declaration",
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration},
		include_reasons=True,
		budget=ResourceBudget(max_validations=32),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.SOFT
	assert result.termination_reason == "validations"
	assert result.engines[0].reason_note is not None


def test_custom_model_preflight_is_skipped_without_state_charge() -> None:
	case = _case("kantian", {})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		prior=_CustomPrior(),
		cost_model=_CustomCostModel(),
		budget=ResourceBudget(max_states=5),
	)
	assert result.terminated is False
	record = result.engines[0]
	assert record.expected_cost is None
	assert record.expected_cost_preflight is not None
	assert record.expected_cost_preflight.required_states == 9
	assert record.expected_cost_preflight.remaining_states == 5
	assert result.budget_usage.states == 0


def test_custom_model_snapshot_is_reused_once() -> None:
	prior = _CountingPrior()
	cost_model = _CountingCostModel()
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=prior,
		cost_model=cost_model,
	)
	assert result.terminated is False
	record = result.engines[0]
	assert record.expected_cost is not None
	assert prior.calls == 4
	assert cost_model.calls == 2
	assert record.expected_cost.prior_callback_queries == 4
	assert record.expected_cost.cost_queries == 2


def test_model_validation_exhaustion_preserves_an_honest_partial_record() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
		budget=ResourceBudget(max_validations=20),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.SOFT
	assert result.termination_reason == "validations"
	record = result.engines[0]
	assert record.acquisition_status is AcquisitionSectionStatus.UNAVAILABLE
	assert record.expected_cost is None
	assert record.expected_cost_model is not None
	assert record.acquisition_note is not None
	assert "shared budget termination" in record.acquisition_note
	assert record.expected_cost_note is not None
	assert "shared budget termination" in record.expected_cost_note


def test_malformed_custom_prior_is_not_hidden_by_a_skipped_preflight() -> None:
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian",),
			prior=_NegativePrior(),
			cost_model=_CustomCostModel(),
			budget=ResourceBudget(max_states=1),
		)


def test_malformed_custom_cost_model_is_not_hidden_by_a_skipped_preflight() -> None:
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian",),
			prior=_CustomPrior(),
			cost_model=_NegativeCostModel(),
			budget=ResourceBudget(max_states=1),
		)


def test_permissive_leaf_unbound_by_one_engine_is_noted() -> None:
	case = _case(
		"profile",
		{
			_RAWLSIAN_TRUST: Assessment.exact(-1),
			_BREACH: Assessment.exact(False),
		},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("rawlsian", "contractualist"),
		permissive_leaves=(_BREACH,),
	)
	rawlsian = result.engine_record("rawlsian")
	assert rawlsian.permissive == ()
	assert rawlsian.permissive_note is not None
	assert "not bound" in rawlsian.permissive_note


def test_acquisition_preflight_boundary_is_exact() -> None:
	case = _case("kantian", {})
	exact = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		budget=ResourceBudget(max_states=9),
	)
	assert exact.terminated is False
	assert exact.engines[0].acquisition_status.value == "analysed"
	skipped = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		budget=ResourceBudget(max_states=8),
	)
	assert skipped.terminated is False
	preflight = skipped.engines[0].acquisition_preflight
	assert preflight is not None
	assert preflight.required_states == 9
	assert preflight.remaining_states == 8
	assert "not a proof that acquisition is impossible" in preflight.note
