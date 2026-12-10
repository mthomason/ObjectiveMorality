# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Supporting analysis preparation: profile binding and acquisition preflight.

The cases use canonical 0.8 premise keys. All acquisition bounds are derived
from the live finite domain rather than pinned to a first-pass example.
"""

from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction

import pytest

from morals import (
	CONTRACTUALIST_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	BooleanType,
	ComplaintStanding,
	EngineRegistration,
	KantianMotive,
	PremiseDefinition,
	default_engine_registrations,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration
from morals.adapters.engine_adapter import EngineAnalysisStatus, build_engine_analysis
from morals.adapters.explanations import BackgroundStatus, resolve_background_domain
from morals.adapters.profile import build_builtin_profile_analysis
from morals.adapters.sufficiency import (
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

_K_MAXIM_CONCEPTION = "kantian.maxim_fails_conception"
_K_MAXIM_WILL = "kantian.maxim_fails_will"
_R_POSITION = "rawlsian.least_advantaged_position"
_R_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"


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
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	CONTRACTUALIST_CONTRACT,
)


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries, _DEFINITIONS)


def _exact_for(contract: object, overrides: Mapping[str, Assessment]) -> dict[str, Assessment]:
	entries: dict[str, Assessment] = {}
	for binding in contract.bindings:  # type: ignore[attr-defined]
		value_type = binding.definition.value_type
		if isinstance(value_type, BooleanType):
			value = False
		else:
			value = next(iter(value_type.enum_type))
		entries[binding.definition.key] = Assessment.exact(value)
	entries.update(overrides)
	return entries


def _rawlsian_point_entries() -> dict[str, Assessment]:
	return {
		"rawlsian.equal_basic_liberties": Assessment.exact(True),
		"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
		_R_POSITION: Assessment.exact(1),
		_R_BEST_ALTERNATIVE: Assessment.exact(1),
	}


def _contractualist_point_entries() -> dict[str, Assessment]:
	return {
		"contractualist.principle": Assessment.exact("a permitting principle"),
		"contractualist.alternative_principle": Assessment.exact("a forbidding principle"),
		"contractualist.objection_burdens": Assessment.exact((0,)),
		"contractualist.alternative_burdens": Assessment.exact((1,)),
		"contractualist.objection_reasonableness": Assessment.exact(()),
		"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
		"contractualist.informed": Assessment.exact(True),
		"contractualist.unforced": Assessment.exact(True),
		"contractualist.general": Assessment.exact(True),
	}


def _kantian_point_entries() -> dict[str, Assessment]:
	return _exact_for(
		CORRECTED_KANTIAN_CONTRACT,
		{
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.INCLINATION),
		},
	)


def _analysis(engine_id: str, action: str, case: AssessedCase) -> object:
	return build_engine_analysis(_registration(engine_id), action, case)


def _state_bound(analysis: object) -> int:
	domain = analysis.domain  # type: ignore[attr-defined]
	constraint = analysis.constraint  # type: ignore[attr-defined]
	assert domain is not None
	assert constraint is not None
	bound = 1
	for leaf, values in domain.values.items():
		allowed = constraint.allowed.get(leaf, values)
		if len(allowed) > 1:
			bound *= len(allowed) + 1
	return bound


def test_profile_analysis_binds_every_component_for_explanations() -> None:
	entries = {**_rawlsian_point_entries(), **_contractualist_point_entries()}
	case = _case("profile", entries)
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
	entries = {**_rawlsian_point_entries(), **_contractualist_point_entries()}
	case = _case("profile", entries)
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
	assert bound == _state_bound(analysis)
	result = minimax_acquisition(
		analysis.classifier,
		analysis.domain,
		analysis.constraint,
		ledger=analysis.operation_ledger,
		validator=analysis.validator,
	)
	assert result.state_bound == bound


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
	assert bound == _state_bound(analysis)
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
			Constraint({_K_MAXIM_CONCEPTION: ()}),
		)


def test_acquisition_preflight_is_reported_without_charging_states() -> None:
	case = _case("kantian", {})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		permissive_leaves=(_K_MAXIM_CONCEPTION,),
		budget=ResourceBudget(max_states=5),
	)
	assert result.terminated is False
	record = result.engines[0]
	required = _state_bound(_analysis("kantian", "action", case))
	assert record.acquisition_status.value == "not_attempted"
	assert record.acquisition is None
	assert record.acquisition_preflight is not None
	assert record.acquisition_preflight.required_states == required
	assert record.acquisition_preflight.remaining_states == 5
	assert result.budget_usage.states == 0
	assert record.permissive


def test_expected_cost_requires_a_supplied_model() -> None:
	case = _case("kantian", {_K_MAXIM_CONCEPTION: Assessment.exact(True)})
	result = analyze_sufficiency("action", case, engine_ids=("kantian",))
	record = result.engines[0]
	assert record.expected_cost is None
	assert record.expected_cost_model is None
	assert record.expected_cost_note


def test_explicit_declaration_is_snapshotted() -> None:
	case = _case("rawlsian", _rawlsian_point_entries())
	declaration = FiniteDomainDeclaration(
		{
			_R_POSITION: (1,),
			_R_BEST_ALTERNATIVE: (1,),
		},
		note="explicit test declaration",
		engine_id="rawlsian",
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
	)
	assert result.terminated is False
	assert len(result.domain_declarations) == 1
	snapshot = result.domain_declarations[0]
	assert snapshot.strategy is DomainStrategy.EXPLICIT_FINITE
	assert snapshot.values is not None
	assert snapshot.sizes is None


def test_research_presets_are_built_explicitly_and_refused_honestly() -> None:
	from morals.adapters.sufficiency_inputs import build_research_preset_declarations

	declarations = build_research_preset_declarations(
		["kantian", "aristotelian", "buddhist", "nietzschean", "rawlsian"]
	)
	assert set(declarations) == {
		"kantian",
		"aristotelian",
		"buddhist",
		"nietzschean",
		"rawlsian",
	}
	assert declarations["rawlsian"].total_size() == 36
	with pytest.raises(ValueError, match="no research preset"):
		build_research_preset_declarations(["ethics_of_care"])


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
	case = _case("kantian", {_K_MAXIM_CONCEPTION: Assessment.exact(True)})
	declaration = FiniteDomainDeclaration(
		{
			_K_MAXIM_CONCEPTION: (False, True),
			_K_MAXIM_WILL: (False, True),
		},
		note="test declaration",
		engine_id="kantian",
	)
	full = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration},
		include_reasons=True,
	)
	required = full.budget_usage.validations
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration},
		include_reasons=True,
		budget=ResourceBudget(max_validations=required // 2),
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
	assert record.expected_cost_preflight.required_states == _state_bound(
		build_engine_analysis(_registration("kantian"), "action", case)
	)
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
	assert record.expected_cost.prior_callback_queries == prior.calls
	assert record.expected_cost.cost_queries == cost_model.calls
	assert prior.calls > 0
	assert cost_model.calls == len(CORRECTED_KANTIAN_CONTRACT.bindings)


def test_model_validation_exhaustion_preserves_an_honest_partial_record() -> None:
	full = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
	)
	required = full.budget_usage.validations
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
		budget=ResourceBudget(max_validations=required - 1),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.SOFT
	assert result.termination_reason == "validations"
	record = result.engines[0]
	assert record.expected_cost is None
	assert record.expected_cost_model is not None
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
	entries = {**_kantian_point_entries(), **_rawlsian_point_entries()}
	result = analyze_sufficiency(
		"action",
		_case("profile", entries),
		engine_ids=("rawlsian", "kantian"),
		permissive_leaves=(_K_MAXIM_CONCEPTION,),
	)
	rawlsian = result.engine_record("rawlsian")
	assert rawlsian.permissive == ()
	assert rawlsian.permissive_note is not None
	assert "not bound" in rawlsian.permissive_note


def test_acquisition_preflight_boundary_is_exact() -> None:
	case = _case("kantian", {})
	analysis = build_engine_analysis(_registration("kantian"), "action", case)
	required = _state_bound(analysis)
	exact = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		budget=ResourceBudget(max_states=required),
	)
	assert exact.terminated is False
	assert exact.engines[0].acquisition_status.value == "analysed"
	skipped = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		budget=ResourceBudget(max_states=required - 1),
	)
	assert skipped.terminated is False
	preflight = skipped.engines[0].acquisition_preflight
	assert preflight is not None
	assert preflight.required_states == required
	assert preflight.remaining_states == required - 1
	assert "not a proof that acquisition is impossible" in preflight.note
