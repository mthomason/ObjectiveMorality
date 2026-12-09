# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The public typed sufficiency analysis: orchestration and retained evidence."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass, replace
from typing import Any

import pytest

from morals import AssessedCase, Assessment, IntegerRange, MoralEngineRunner, TimeHorizon
from morals.adapters.declared_domains import FiniteDomainDeclaration, research_preset
from morals.adapters.engine_adapter import prove_engine_threshold
from morals.adapters.sufficiency import (
	AcquisitionSectionStatus,
	TerminationKind,
	analyze_sufficiency,
)
from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	ClaimStrength,
	FactorizedPrior,
	IntegerRegion,
	InvalidAcquisitionInput,
	ReasonEstablishment,
	ResourceBudget,
	Scan,
	ScanStatus,
	SymbolicConstraint,
	TargetMismatch,
	UniformPrior,
	UnitCostModel,
)

_SELF_COLLAPSE = "universalized_result.self_collapse"
_CONTRADICTION = "universalized_result.contradiction_in_will"
_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_BREACH = "trust_impact.breach"


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries)


def test_partial_analysis_separates_established_and_compatible_reasons() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency(
		"test action",
		case,
		engine_ids=("kantian",),
		include_reasons=True,
	)
	assert result.terminated is False
	record = result.engines[0]
	assert record.scan is not None
	assert record.scan.status is ScanStatus.EXHAUSTIVE
	assert record.reason_target == "IMPERMISSIBLE"
	establishments = {reason.establishment for reason in record.reasons}
	assert establishments == {
		ReasonEstablishment.ESTABLISHED_CONSTRAINT,
		ReasonEstablishment.COMPATIBLE_COMPLETION,
	}
	compatible = [
		family.reasons
		for family in record.reasons
		if family.establishment is ReasonEstablishment.COMPATIBLE_COMPLETION
	]
	assert compatible
	assert all(reason.hypothetical_leaves for family in compatible for reason in family)


def test_no_reason_target_is_inferred_from_multiple_witnessed_verdicts() -> None:
	case = _case("kantian", {})
	result = analyze_sufficiency(
		"test action",
		case,
		engine_ids=("kantian",),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.scan is not None
	assert len(record.scan.witnessed) == 2
	assert record.reason_target is None
	assert record.reasons == ()
	assert record.reason_note is not None


def test_symbolic_only_target_discovery_does_not_upgrade_finite_analysis() -> None:
	case = _case(
		"rawlsian",
		{
			_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1)),
		},
	)
	result = analyze_sufficiency(
		"symbolic action",
		case,
		engine_ids=("rawlsian",),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.scan is None
	assert record.reason_target == "UNJUST"
	assert [proof.status.value for proof in record.symbolic] == [
		"counterexample",
		"proven",
	]
	assert record.symbolic[-1].proved
	assert record.reason_note is not None


def test_explicit_target_produces_one_symbolic_proof() -> None:
	case = _case(
		"rawlsian",
		{
			_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1)),
		},
	)
	result = analyze_sufficiency(
		"symbolic action",
		case,
		engine_ids=("rawlsian",),
		target="UNJUST",
	)
	record = result.engines[0]
	assert len(record.symbolic) == 1
	assert record.symbolic[0].proved
	assert record.reason_target == "UNJUST"


def test_symbolic_discovery_stops_on_a_non_refuting_attempt() -> None:
	case = _case(
		"rawlsian",
		{
			_RAWLSIAN_TRUST: Assessment.inapplicable("no trust change is known"),
		},
	)
	result = analyze_sufficiency(
		"symbolic action",
		case,
		engine_ids=("rawlsian",),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target is None
	assert len(record.symbolic) == 1
	assert record.symbolic[0].status.value == "unsupported"
	assert record.symbolic_note is not None
	assert "non-refuting" in record.symbolic_note


def test_target_mismatch_is_an_input_error() -> None:
	case = _case(
		"kantian",
		{
			_SELF_COLLAPSE: Assessment.exact(True),
			_CONTRADICTION: Assessment.exact(False),
		},
	)
	with pytest.raises(TargetMismatch):
		analyze_sufficiency(
			"action",
			case,
			engine_ids=("kantian",),
			target="PERMISSIBLE",
			include_reasons=True,
		)


def test_target_must_be_a_verdict_member() -> None:
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian",),
			target="NOT_A_VERDICT",
		)


def test_assessment_not_sufficient_is_a_documented_note() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		target="IMPERMISSIBLE",
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reasons == ()
	assert record.reason_note is not None
	assert "not sufficient" in record.reason_note.lower()


def test_case_has_no_verdict_is_a_documented_note() -> None:
	case = _case(
		"utilitarian",
		{
			"consequences.net_utility": Assessment.exact(10**400),
			"consequences.time_horizon": Assessment.exact(TimeHorizon.LONG),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("utilitarian",),
		target="PERMISSIBLE",
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reasons == ()
	assert record.reason_note is not None
	assert "did not evaluate to a verdict" in record.reason_note


def test_explicit_target_requires_one_selected_engine() -> None:
	case = _case("kantian", {})
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			case,
			engine_ids=("kantian", "utilitarian"),
			target="IMPERMISSIBLE",
		)


def test_runner_selection_path_is_supported() -> None:
	runner = MoralEngineRunner(select=("kantian",))
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		runner=runner,
	)
	assert result.engine_ids == ("kantian",)
	assert result.selection[0].engine_id == "kantian"


def test_caller_engine_order_is_preserved() -> None:
	result = analyze_sufficiency(
		"action",
		_case("profile", {_BREACH: Assessment.exact(False)}),
		engine_ids=("Rawlsian", "Kantian"),
	)
	assert result.engine_ids == ("rawlsian", "kantian")
	assert tuple(item.engine_id for item in result.selection) == ("rawlsian", "kantian")


def test_profile_is_present_only_for_a_multi_engine_selection() -> None:
	single = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
	)
	assert single.profile is None
	multi = analyze_sufficiency(
		"action",
		_case("profile", {_RAWLSIAN_TRUST: Assessment.exact(-1), _BREACH: Assessment.exact(True)}),
		engine_ids=("rawlsian", "contractualist"),
	)
	assert multi.profile is not None
	assert multi.profile.engines == ("rawlsian", "contractualist")
	assert "consensus" in multi.profile.note.lower()
	assert "aggregate" in multi.profile.note.lower()


def test_profile_components_support_reason_families() -> None:
	case = _case(
		"profile",
		{
			_RAWLSIAN_TRUST: Assessment.exact(-1),
			_BREACH: Assessment.exact(True),
		},
	)
	result = analyze_sufficiency(
		"profile action",
		case,
		engine_ids=("rawlsian", "contractualist"),
		include_reasons=True,
	)
	assert result.terminated is False
	assert result.profile is not None
	assert result.budget_usage.profile_evaluations > 0
	for record in result.engines:
		assert record.reason_target is not None
		assert record.reasons


def test_profile_presets_are_serialized_from_declared_sizes() -> None:
	case = _case("profile", {_BREACH: Assessment.exact(False)})
	result = analyze_sufficiency(
		"profile action",
		case,
		engine_ids=("rawlsian", "contractualist"),
		declarations={
			"rawlsian": research_preset("rawlsian"),
			"contractualist": research_preset("contractualist"),
		},
	)
	assert result.terminated is False
	assert result.profile is not None
	assert all(item.strategy.value == "experimental_preset" for item in result.domain_declarations)
	assert all(item.values is None for item in result.domain_declarations)
	assert all(item.sizes is not None for item in result.domain_declarations)


def test_foil_on_a_partial_assessment_is_a_documented_unavailable_section() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		foil="PERMISSIBLE",
	)
	record = result.engines[0]
	assert record.foil is None
	assert record.foil_note is not None


def test_foil_on_a_complete_point_case_is_recorded() -> None:
	case = _case(
		"kantian",
		{
			_SELF_COLLAPSE: Assessment.exact(True),
			_CONTRADICTION: Assessment.exact(False),
		},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		foil="PERMISSIBLE",
	)
	record = result.engines[0]
	assert record.foil is not None
	assert record.foil.foil == "PERMISSIBLE"
	assert record.foil.reasons


def test_foil_equal_to_the_case_verdict_is_a_documented_unavailable_section() -> None:
	case = _case(
		"kantian",
		{
			_SELF_COLLAPSE: Assessment.exact(True),
			_CONTRADICTION: Assessment.exact(True),
		},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		foil="IMPERMISSIBLE",
	)
	record = result.engines[0]
	assert record.foil is None
	assert record.foil_note is not None
	assert "foil" in record.foil_note.lower()


def test_foil_requires_one_selected_engine() -> None:
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian", "utilitarian"),
			foil="PERMISSIBLE",
		)


def test_permissive_sets_require_a_fully_finite_background() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		permissive_leaves=(_SELF_COLLAPSE,),
	)
	record = result.engines[0]
	assert record.permissive_requested is True
	assert len(record.permissive) == 1
	assert record.permissive[0].leaf == _SELF_COLLAPSE
	assert record.permissive_note is None


def test_permissive_sets_are_unavailable_for_restricted_backgrounds() -> None:
	case = _case(
		"rawlsian",
		{_RAWLSIAN_TRUST: Assessment.exact(-1)},
	)
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("rawlsian",),
		permissive_leaves=(_RAWLSIAN_TRUST,),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "supported"
	assert record.permissive == ()
	assert record.permissive_note is not None


def test_explicit_expected_cost_keeps_probability_and_determination_separate() -> None:
	case = _case("kantian", {})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		prior=UniformPrior(),
		cost_model=UnitCostModel(),
	)
	record = result.engines[0]
	assert record.expected_cost is not None
	assert record.expected_cost_model is not None
	assert record.expected_cost_model.prior_implementation == "uniform"
	assert record.expected_cost_model.cost_implementation == "unit"
	assert record.expected_cost.failure_probability_exact is not None
	assert record.expected_cost.unconditional_over_admissible is not None
	assert record.expected_cost.probability_one_under_model is not None


def test_malformed_explicit_prior_is_not_hidden_by_a_skipped_preflight() -> None:
	case = _case("kantian", {})
	prior = FactorizedPrior.from_values({_SELF_COLLAPSE: {False: 1, True: 1}})
	with pytest.raises(InvalidAcquisitionInput):
		analyze_sufficiency(
			"action",
			case,
			engine_ids=("kantian",),
			prior=prior,
			cost_model=UnitCostModel(),
			budget=ResourceBudget(max_states=1),
		)


def test_partial_reason_evidence_is_retained_when_a_later_family_terminates() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
		include_reasons=True,
		budget=ResourceBudget(max_completions=11),
	)
	assert result.terminated is True
	assert len(result.engines[0].reasons) == 1
	assert result.engines[0].reason_note is not None


def test_partial_permissive_evidence_is_retained_when_a_later_leaf_terminates() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
		permissive_leaves=(_SELF_COLLAPSE, _CONTRADICTION),
		budget=ResourceBudget(max_completions=11),
	)
	assert result.terminated is True
	assert len(result.engines[0].permissive) == 1
	assert result.engines[0].permissive_note is not None


def test_profile_unknown_keeps_the_honest_status() -> None:
	result = analyze_sufficiency(
		"action",
		_case("profile", {}),
		engine_ids=("rawlsian", "contractualist"),
	)
	assert result.profile is not None
	assert result.profile.status.value == "unknown"
	assert result.profile.common_domain is None


def test_hard_termination_returns_a_preserved_partial_result() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		budget=ResourceBudget(max_completions=1),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.HARD
	assert result.termination_reason == "completions"
	assert result.engines == ()
	assert result.not_examined_engine_ids == ("kantian",)


def test_hard_termination_during_reasons_preserves_the_partial_result() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
		include_reasons=True,
		budget=ResourceBudget(max_completions=4),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.HARD
	record = result.engines[0]
	assert record.scan is not None
	assert record.relevance is not None
	assert record.reason_note is not None


def test_soft_termination_preserves_an_exhausted_scan() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		budget=ResourceBudget(max_evaluations=0),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.SOFT
	record = result.engines[0]
	assert record.scan is not None
	assert record.scan.status is ScanStatus.EXHAUSTED
	assert record.scan.upper_bound is None


def test_a_reused_ledger_accounts_cumulatively() -> None:
	ledger = BudgetLedger()
	ledger.charge(BudgetPool.VALIDATIONS, 7)
	before = ledger.usage()
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
		ledger=ledger,
	)
	assert result.terminated is False
	assert result.budget is ledger.budget
	assert result.budget_usage.validations >= before.validations + 7


def test_an_already_terminated_ledger_raises_before_analysis() -> None:
	ledger = BudgetLedger()
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.COMPLETIONS, 1_000_000_000)
	with pytest.raises(BudgetExhausted):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian",),
			ledger=ledger,
		)


def test_public_result_graph_has_no_ledger_or_scan_handle() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency(
		"action",
		case,
		engine_ids=("kantian",),
		include_reasons=True,
		permissive_leaves=(_SELF_COLLAPSE,),
	)
	record = result.engines[0]

	def walk(value: Any, seen: set[int]) -> None:
		if id(value) in seen:
			return
		seen.add(id(value))
		assert "_ledger" not in getattr(value, "__dict__", {})
		assert not hasattr(value, "run_scan")
		assert not hasattr(value, "run_relevance")
		assert not hasattr(value, "operation_ledger")
		assert not hasattr(value, "classifier")
		assert not hasattr(value, "validator")
		if is_dataclass(value):
			for item in fields(value):
				walk(getattr(value, item.name), seen)
		elif isinstance(value, tuple):
			for item in value:
				walk(item, seen)
		elif isinstance(value, Mapping):
			for item in value.values():
				walk(item, seen)

	walk(result, set())
	assert result.engine_ids == ("kantian",)
	assert result.selection[0].engine_id == "kantian"
	assert record.finite_analysis.engine_id == "kantian"


def test_strict_determination_accepts_a_finite_unconditional_scan() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)}),
		engine_ids=("kantian",),
	)
	assert result.strictly_determined is True
	assert result.undetermined_engine_ids == ()


def test_strict_determination_accepts_a_symbolic_only_proof() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case(
			"rawlsian",
			{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1))},
		),
		engine_ids=("rawlsian",),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.finite_analysis.reason is not None
	assert "has no enumerated finite domain in M2" in record.finite_analysis.reason
	assert record.unconditionally_determined() is True
	assert result.strictly_determined is True


def test_multi_premise_symbolic_only_strictness_survives_an_unbounded_leaf() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case("contractualist", {_BREACH: Assessment.exact(True)}),
		engine_ids=("contractualist",),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.finite_analysis.reason is not None
	assert "premise is absent and the integer contract domain" in record.finite_analysis.reason
	assert any(proof.status.value == "proven" for proof in record.symbolic)
	assert record.unconditionally_determined() is True
	assert result.strictly_determined is True


def test_strict_determination_rejects_a_symbolic_proof_outside_the_declared_domain() -> None:
	declaration = FiniteDomainDeclaration(
		{_RAWLSIAN_TRUST: (0, 1, 2)},
		note="declared values do not include the exact assessment",
	)
	result = analyze_sufficiency(
		"symbolic action",
		_case("rawlsian", {_RAWLSIAN_TRUST: Assessment.exact(-1)}),
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.finite_analysis.reason is not None
	assert "outside the declared finite domain" in record.finite_analysis.reason
	assert any(proof.status.value == "proven" for proof in record.symbolic)
	assert record.unconditionally_determined() is False
	assert result.strictly_determined is False


def test_strict_determination_rejects_a_symbolic_proof_with_an_empty_intersection() -> None:
	declaration = FiniteDomainDeclaration(
		{_RAWLSIAN_TRUST: (0, 1, 2)},
		note="declared values do not intersect the constrained assessment",
	)
	result = analyze_sufficiency(
		"symbolic action",
		_case(
			"rawlsian",
			{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1))},
		),
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "inconsistent"
	assert record.finite_analysis.reason is not None
	assert "admits no value" in record.finite_analysis.reason
	assert any(proof.status.value == "proven" for proof in record.symbolic)
	assert record.unconditionally_determined() is False
	assert result.strictly_determined is False


def test_strict_determination_accepts_a_symbolic_proof_with_a_compatible_declaration() -> None:
	declaration = FiniteDomainDeclaration(
		{_RAWLSIAN_TRUST: (-1, 0, 1)},
		note="declared values include the exact assessment",
	)
	result = analyze_sufficiency(
		"symbolic action",
		_case("rawlsian", {_RAWLSIAN_TRUST: Assessment.exact(-1)}),
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "supported"
	assert record.unconditionally_determined() is True
	assert result.strictly_determined is True


def test_strict_determination_rejects_an_unsupported_engine_without_a_proof() -> None:
	result = analyze_sufficiency(
		"action",
		_case("rawlsian", {}),
		engine_ids=("rawlsian",),
	)
	assert result.engines[0].unconditionally_determined() is False
	assert result.strictly_determined is False
	assert result.undetermined_engine_ids == ("rawlsian",)


def test_strict_determination_rejects_a_narrower_symbolic_claim() -> None:
	base = analyze_sufficiency(
		"symbolic action",
		_case(
			"rawlsian",
			{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1))},
		),
		engine_ids=("rawlsian",),
	)
	narrow = prove_engine_threshold(
		"rawlsian",
		"symbolic action",
		"UNJUST",
		assessment=SymbolicConstraint(regions={_RAWLSIAN_TRUST: IntegerRegion.at_most(-1)}),
		constraint=SymbolicConstraint(regions={_RAWLSIAN_TRUST: IntegerRegion.singleton(-1)}),
	)
	record = replace(base.engines[0], symbolic=(narrow,))
	assert narrow.proved and narrow.constraint is not None
	assert record.unconditionally_determined() is False


def test_strict_determination_rejects_a_conditional_finite_scan() -> None:
	base = analyze_sufficiency(
		"action",
		_case("kantian", {}),
		engine_ids=("kantian",),
	)
	conditional = Scan(
		status=ScanStatus.EXHAUSTIVE,
		total_completions=2,
		evaluations=2,
		successful=1,
		failures={"error": 1},
		witnessed=frozenset({"IMPERMISSIBLE"}),
		witnesses={
			"IMPERMISSIBLE": {
				_SELF_COLLAPSE: False,
				_CONTRADICTION: True,
			}
		},
		upper_bound=frozenset({"IMPERMISSIBLE"}),
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		budget_usage=BudgetUsage(),
	)
	record = replace(base.engines[0], scan=conditional, symbolic=())
	assert record.scan is not None
	assert record.scan.determination.value == "conditional_on_success"
	assert record.unconditionally_determined() is False


def test_conflicting_finite_and_symbolic_targets_do_not_satisfy_strictness() -> None:
	base = analyze_sufficiency(
		"action",
		_case("rawlsian", {_RAWLSIAN_TRUST: Assessment.exact(0)}),
		engine_ids=("rawlsian",),
	)
	record = base.engines[0]
	assert record.scan is not None
	assert record.scan.witnessed == frozenset({"JUST"})
	conflicting = prove_engine_threshold(
		"rawlsian",
		"action",
		"UNJUST",
		assessment=SymbolicConstraint(regions={_RAWLSIAN_TRUST: IntegerRegion.at_most(-1)}),
	)
	record = replace(record, symbolic=(conflicting,))
	assert record.unconditionally_determined() is False


def test_acquisition_sections_are_typed_and_not_implicit() -> None:
	case = _case("kantian", {_SELF_COLLAPSE: Assessment.exact(True)})
	result = analyze_sufficiency("action", case, engine_ids=("kantian",))
	record = result.engines[0]
	assert record.acquisition_status is AcquisitionSectionStatus.ANALYSED
	assert record.acquisition is not None
	assert record.expected_cost is None
