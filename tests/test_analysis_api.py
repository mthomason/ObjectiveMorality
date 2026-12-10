# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The public typed sufficiency analysis: orchestration and retained evidence.

Every case uses the canonical 0.8 premise keys and verdict members. A finite
scan is exact only over the declared domain shown; it is not the complete
philosophical judgment. No canonical engine has an audited symbolic fragment,
so symbolic evidence is always an honest refusal.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import replace
from typing import Any

import pytest

from morals import (
	CONTRACTUALIST_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	IntegerRange,
	KantianMoralVerdict,
	KantianMotive,
	MoralEngineRunner,
	PremiseDefinition,
	RawlsianInstitutionalVerdict,
	ValueSet,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration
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
	ProofStatus,
	ReasonEstablishment,
	ResourceBudget,
	Scan,
	ScanStatus,
	SymbolicConstraint,
	TargetMismatch,
	UniformPrior,
	UnitCostModel,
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

_RAWLSIAN_ENGINE = "rawlsian"
_RAWLSIAN_DIFFERENCE_VIOLATION = RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE.name
_RAWLSIAN_JUST_STRUCTURE = RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE.name

_KANTIAN_FINITE_COMPLETIONS = 2**5 * len(KantianMotive)
_RAWLSIAN_DOMAIN_LEAVES = (
	_R_LIBERTIES,
	_R_FAIR_VALUE,
	_R_OPPORTUNITY,
	_R_POSITION,
	_R_BEST_ALTERNATIVE,
)


def _definitions(
	*contracts: Any,
) -> tuple[PremiseDefinition, ...]:
	definitions: list[PremiseDefinition] = []
	seen: set[str] = set()
	for contract in contracts:
		for binding in contract.bindings:
			key = binding.definition.key
			if key in seen:
				continue
			seen.add(key)
			definitions.append(binding.definition)
	return tuple(definitions)


_DEFINITIONS = _definitions(
	CONTRACTUALIST_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
)


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries, _DEFINITIONS)


def _kantian_point_entries() -> dict[str, Assessment]:
	"""One complete Kantian point: permitted from inclination."""
	entries = {
		binding.definition.key: Assessment.exact(False)
		for binding in CORRECTED_KANTIAN_CONTRACT.bindings
	}
	entries[_K_HUMANITY_ENDS] = Assessment.exact(True)
	entries[_K_MOTIVE] = Assessment.exact(KantianMotive.INCLINATION)
	return entries


def _kantian_partial_entries() -> dict[str, Assessment]:
	"""A partial assessment whose only witnessed verdict is a perfect-duty failure."""
	return {_K_MAXIM_CONCEPTION: Assessment.exact(True)}


def _rawlsian_point_entries() -> dict[str, Assessment]:
	"""One complete Rawlsian point: a just basic structure."""
	return {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
		_R_POSITION: Assessment.exact(1),
		_R_BEST_ALTERNATIVE: Assessment.exact(1),
	}


def _rawlsian_unsupported_entries() -> dict[str, Assessment]:
	"""Boolean leaves exact; the two integer leaves remain unresolved."""
	return {
		_R_LIBERTIES: Assessment.exact(True),
		_R_FAIR_VALUE: Assessment.exact(True),
		_R_OPPORTUNITY: Assessment.exact(True),
	}


def _finite_completion_count(record: Any) -> int:
	domain = record.finite_analysis.domain
	assert domain is not None
	return int(math.prod(len(values) for values in domain.values.values()))


def test_partial_analysis_separates_established_and_compatible_reasons() -> None:
	# A multi-valued supplied constraint leaves a compatible-completion family
	# in addition to the established constraints.
	entries = {
		_K_MAXIM_CONCEPTION: Assessment.exact(False),
		_K_HUMANITY_MEANS: Assessment.exact(False),
		_K_OMISSION_CONCEPTION: Assessment.exact(True),
		_K_MOTIVE: Assessment.exact(KantianMotive.DUTY),
		_K_MAXIM_WILL: Assessment.constrained(ValueSet((False, True))),
	}
	result = analyze_sufficiency(
		"test action",
		_case("kantian", entries),
		engine_ids=("kantian",),
		include_reasons=True,
	)
	assert result.terminated is False
	record = result.engines[0]
	assert record.scan is not None
	assert record.scan.status is ScanStatus.EXHAUSTIVE
	assert record.reason_target == KantianMoralVerdict.OBLIGATORY_FROM_DUTY.name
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
	result = analyze_sufficiency(
		"test action",
		_case("kantian", {}),
		engine_ids=("kantian",),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.scan is not None
	assert len(record.scan.witnessed) == len(KantianMoralVerdict)
	assert record.reason_target is None
	assert record.reasons == ()
	assert record.reason_note is not None


def test_symbolic_discovery_is_refused_without_an_audited_fragment() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case(_RAWLSIAN_ENGINE, _rawlsian_unsupported_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.scan is None
	assert record.reason_target is None
	assert record.symbolic == ()
	assert record.symbolic_note is not None
	assert "no audited fragment" in record.symbolic_note
	assert result.strictly_determined is False


def test_explicit_target_produces_one_honest_unsupported_proof() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case(_RAWLSIAN_ENGINE, _rawlsian_unsupported_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
		target=_RAWLSIAN_DIFFERENCE_VIOLATION,
	)
	record = result.engines[0]
	assert len(record.symbolic) == 1
	proof = record.symbolic[0]
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.proved is False
	assert proof.claim_strength is None
	assert proof.eligibility is None
	assert proof.unsupported is not None
	assert "no audited symbolic fragment" in proof.unsupported
	assert record.reason_target == _RAWLSIAN_DIFFERENCE_VIOLATION


def test_symbolic_discovery_is_not_attempted_without_an_audited_fragment() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case(
			_RAWLSIAN_ENGINE,
			{_R_POSITION: Assessment.inapplicable("no index is known")},
		),
		engine_ids=(_RAWLSIAN_ENGINE,),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target is None
	assert record.symbolic == ()
	assert record.symbolic_note is not None
	assert "no audited fragment" in record.symbolic_note


def test_target_mismatch_is_an_input_error() -> None:
	with pytest.raises(TargetMismatch):
		analyze_sufficiency(
			"action",
			_case("rawlsian", _rawlsian_point_entries()),
			engine_ids=(_RAWLSIAN_ENGINE,),
			target=_RAWLSIAN_DIFFERENCE_VIOLATION,
			include_reasons=True,
		)


def test_target_must_be_a_verdict_member() -> None:
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			_case("rawlsian", _rawlsian_point_entries()),
			engine_ids=(_RAWLSIAN_ENGINE,),
			target="UNJUST",
		)


def test_assessment_not_sufficient_is_a_documented_note() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {_K_MAXIM_CONCEPTION: Assessment.exact(False)}),
		engine_ids=("kantian",),
		target=KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name,
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reasons == ()
	assert record.reason_note is not None
	assert "not sufficient" in record.reason_note.lower()


def test_explicit_target_requires_one_selected_engine() -> None:
	with pytest.raises(ValueError):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian", "utilitarian"),
			target=KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name,
		)


def test_runner_selection_path_is_supported() -> None:
	runner = MoralEngineRunner(select=("kantian",))
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		runner=runner,
	)
	assert result.engine_ids == ("kantian",)
	assert result.selection[0].engine_id == "kantian"


def test_caller_engine_order_is_preserved() -> None:
	entries = {**_kantian_point_entries(), **_rawlsian_point_entries()}
	result = analyze_sufficiency(
		"action",
		_case("profile", entries),
		engine_ids=("Rawlsian", "Kantian"),
	)
	assert result.engine_ids == ("rawlsian", "kantian")
	assert tuple(item.engine_id for item in result.selection) == ("rawlsian", "kantian")


def test_profile_is_present_only_for_a_multi_engine_selection() -> None:
	entries = {**_kantian_point_entries(), **_rawlsian_point_entries()}
	single = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
	)
	assert single.profile is None
	multi = analyze_sufficiency(
		"action",
		_case("profile", entries),
		engine_ids=("rawlsian", "kantian"),
	)
	assert multi.profile is not None
	assert multi.profile.engines == ("rawlsian", "kantian")
	assert "consensus" in multi.profile.note.lower()
	assert "aggregate" in multi.profile.note.lower()


def test_profile_components_support_reason_families() -> None:
	entries = {**_kantian_point_entries(), **_rawlsian_point_entries()}
	result = analyze_sufficiency(
		"profile action",
		_case("profile", entries),
		engine_ids=("rawlsian", "kantian"),
		include_reasons=True,
	)
	assert result.terminated is False
	assert result.profile is not None
	assert result.budget_usage.profile_evaluations > 0
	for record in result.engines:
		assert record.reason_target is not None
		assert record.reasons


def test_explicit_domain_declarations_are_serialized() -> None:
	entries = {**_kantian_point_entries(), **_rawlsian_point_entries()}
	declaration = FiniteDomainDeclaration(
		{
			_R_POSITION: (1,),
			_R_BEST_ALTERNATIVE: (1,),
		},
		note="explicit test declaration",
		engine_id="rawlsian",
	)
	result = analyze_sufficiency(
		"profile action",
		_case("profile", entries),
		engine_ids=("rawlsian", "kantian"),
		declarations={"rawlsian": declaration},
	)
	assert result.terminated is False
	assert len(result.domain_declarations) == 1
	snapshot = result.domain_declarations[0]
	assert snapshot.engine_id == "rawlsian"
	assert snapshot.strategy.value == "explicit_finite"
	assert snapshot.values is not None
	assert snapshot.sizes is None


def test_foil_on_a_partial_assessment_is_a_documented_unavailable_section() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		foil=KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION.name,
	)
	record = result.engines[0]
	assert record.foil is None
	assert record.foil_note is not None


def test_foil_on_a_complete_point_case_is_recorded() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_point_entries()),
		engine_ids=("kantian",),
		foil=KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name,
	)
	record = result.engines[0]
	assert record.foil is not None
	assert record.foil.foil == KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name
	assert record.foil.reasons


def test_foil_equal_to_the_case_verdict_is_a_documented_unavailable_section() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_point_entries()),
		engine_ids=("kantian",),
		foil=KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION.name,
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
			foil=KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION.name,
		)


def test_permissive_sets_require_a_fully_finite_background() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		permissive_leaves=(_K_MAXIM_CONCEPTION,),
	)
	record = result.engines[0]
	assert record.permissive_requested is True
	assert len(record.permissive) == 1
	assert record.permissive[0].leaf == _K_MAXIM_CONCEPTION
	assert record.permissive_note is None


def test_permissive_sets_are_unavailable_for_restricted_backgrounds() -> None:
	result = analyze_sufficiency(
		"action",
		_case("rawlsian", _rawlsian_point_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
		permissive_leaves=(_R_POSITION,),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "supported"
	assert record.permissive == ()
	assert record.permissive_note is not None


def test_explicit_expected_cost_keeps_probability_and_determination_separate() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", {}),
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
	prior = FactorizedPrior.from_values({_K_MAXIM_CONCEPTION: {False: 1, True: 1}})
	with pytest.raises(InvalidAcquisitionInput):
		analyze_sufficiency(
			"action",
			_case("kantian", {}),
			engine_ids=("kantian",),
			prior=prior,
			cost_model=UnitCostModel(),
			budget=ResourceBudget(max_states=1),
		)


def test_partial_reason_evidence_is_retained_when_a_later_family_terminates() -> None:
	full = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		include_reasons=True,
	)
	required = full.budget_usage.validations
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		include_reasons=True,
		budget=ResourceBudget(max_validations=required - 1),
	)
	assert result.terminated is True
	assert result.termination_reason == "validations"
	assert result.engines[0].reasons
	assert result.engines[0].reason_target is not None


def test_partial_permissive_evidence_is_retained_when_a_later_leaf_terminates() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		permissive_leaves=(_K_MAXIM_CONCEPTION, _K_MAXIM_WILL),
		budget=ResourceBudget(max_candidates=1),
	)
	assert result.terminated is True
	assert len(result.engines[0].permissive) == 1
	assert result.engines[0].permissive_note is not None


def test_profile_unknown_keeps_the_honest_status() -> None:
	result = analyze_sufficiency(
		"action",
		_case("profile", _rawlsian_unsupported_entries()),
		engine_ids=("rawlsian", "kantian"),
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
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		include_reasons=True,
		budget=ResourceBudget(max_completions=_KANTIAN_FINITE_COMPLETIONS * 2),
	)
	assert result.terminated is True
	assert result.termination_kind is TerminationKind.HARD
	record = result.engines[0]
	assert record.scan is not None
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
		_case("kantian", _kantian_partial_entries()),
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
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
		include_reasons=True,
		permissive_leaves=(_K_MAXIM_CONCEPTION,),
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
		if hasattr(value, "__dataclass_fields__"):
			for name in value.__dataclass_fields__:
				walk(getattr(value, name), seen)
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
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
	)
	assert result.strictly_determined is True
	assert result.undetermined_engine_ids == ()


def test_strict_determination_rejects_a_symbolic_only_analysis_without_a_fragment() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case(_RAWLSIAN_ENGINE, _rawlsian_unsupported_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.finite_analysis.reason is not None
	assert "no enumerated finite domain in M2" in record.finite_analysis.reason
	assert record.symbolic == ()
	assert record.unconditionally_determined() is False
	assert result.strictly_determined is False
	assert result.undetermined_engine_ids == (_RAWLSIAN_ENGINE,)


def test_multi_premise_engine_refusal_does_not_determine_strictness() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case("contractualist", {"contractualist.informed": Assessment.exact(True)}),
		engine_ids=("contractualist",),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.finite_analysis.reason is not None
	assert "text contract domain" in record.finite_analysis.reason
	assert record.symbolic == ()
	assert record.unconditionally_determined() is False
	assert result.strictly_determined is False


def test_strict_determination_rejects_an_out_of_domain_exact_assessment() -> None:
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (0, 2, 3), _R_BEST_ALTERNATIVE: (0,)},
		note="declared values do not include the exact assessment",
		engine_id="rawlsian",
	)
	result = analyze_sufficiency(
		"symbolic action",
		_case(
			_RAWLSIAN_ENGINE,
			{
				_R_LIBERTIES: Assessment.exact(True),
				_R_OPPORTUNITY: Assessment.exact(True),
				_R_POSITION: Assessment.exact(1),
				_R_BEST_ALTERNATIVE: Assessment.exact(0),
			},
		),
		engine_ids=(_RAWLSIAN_ENGINE,),
		declarations={_RAWLSIAN_ENGINE: declaration},
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "unsupported"
	assert record.finite_analysis.reason is not None
	assert "outside the declared finite domain" in record.finite_analysis.reason
	assert record.symbolic == ()
	assert result.strictly_determined is False


def test_strict_determination_rejects_an_empty_domain_intersection() -> None:
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (0, 1, 2), _R_BEST_ALTERNATIVE: (0,)},
		note="declared values do not intersect the constrained assessment",
		engine_id="rawlsian",
	)
	result = analyze_sufficiency(
		"symbolic action",
		_case(
			_RAWLSIAN_ENGINE,
			{
				_R_LIBERTIES: Assessment.exact(True),
				_R_OPPORTUNITY: Assessment.exact(True),
				_R_POSITION: Assessment.constrained(IntegerRange(minimum=10)),
				_R_BEST_ALTERNATIVE: Assessment.exact(0),
			},
		),
		engine_ids=(_RAWLSIAN_ENGINE,),
		declarations={_RAWLSIAN_ENGINE: declaration},
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "inconsistent"
	assert record.finite_analysis.reason is not None
	assert "admits no value" in record.finite_analysis.reason
	assert record.symbolic == ()
	assert result.strictly_determined is False


def test_finite_determination_does_not_depend_on_a_symbolic_proof() -> None:
	result = analyze_sufficiency(
		"symbolic action",
		_case(_RAWLSIAN_ENGINE, _rawlsian_point_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "supported"
	assert len(record.symbolic) == 1
	assert record.symbolic[0].status is ProofStatus.UNSUPPORTED
	assert record.symbolic[0].proved is False
	assert record.unconditionally_determined() is True
	assert result.strictly_determined is True


def test_strict_determination_rejects_an_unsupported_engine_without_a_proof() -> None:
	result = analyze_sufficiency(
		"action",
		_case(_RAWLSIAN_ENGINE, {}),
		engine_ids=(_RAWLSIAN_ENGINE,),
	)
	assert result.engines[0].unconditionally_determined() is False
	assert result.strictly_determined is False
	assert result.undetermined_engine_ids == (_RAWLSIAN_ENGINE,)


def test_strict_determination_rejects_a_refused_narrower_symbolic_claim() -> None:
	base = analyze_sufficiency(
		"symbolic action",
		_case(_RAWLSIAN_ENGINE, _rawlsian_unsupported_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
	)
	narrow = prove_engine_threshold(
		_RAWLSIAN_ENGINE,
		"symbolic action",
		_RAWLSIAN_DIFFERENCE_VIOLATION,
		assessment=SymbolicConstraint(regions={_R_POSITION: IntegerRegion.at_least(0)}),
		constraint=SymbolicConstraint(regions={_R_POSITION: IntegerRegion.singleton(1)}),
	)
	assert narrow.status is ProofStatus.UNSUPPORTED
	assert narrow.proved is False
	assert narrow.claim_strength is None
	record = replace(base.engines[0], symbolic=(narrow,))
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
		witnessed=frozenset({KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name}),
		witnesses={
			KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name: {
				_K_MAXIM_CONCEPTION: True,
				_K_MAXIM_WILL: False,
				_K_OMISSION_CONCEPTION: False,
				_K_HUMANITY_MEANS: False,
				_K_HUMANITY_ENDS: True,
				_K_MOTIVE: KantianMotive.DUTY,
			}
		},
		upper_bound=frozenset({KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name}),
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		budget_usage=BudgetUsage(),
	)
	record = replace(base.engines[0], scan=conditional, symbolic=())
	assert record.scan is not None
	assert record.scan.determination.value == "conditional_on_success"
	assert record.unconditionally_determined() is False


def test_a_refused_symbolic_attempt_does_not_disturb_finite_determination() -> None:
	base = analyze_sufficiency(
		"action",
		_case(_RAWLSIAN_ENGINE, _rawlsian_point_entries()),
		engine_ids=(_RAWLSIAN_ENGINE,),
	)
	record = base.engines[0]
	assert record.scan is not None
	assert record.scan.witnessed == frozenset({_RAWLSIAN_JUST_STRUCTURE})
	refused = prove_engine_threshold(
		_RAWLSIAN_ENGINE,
		"action",
		_RAWLSIAN_DIFFERENCE_VIOLATION,
		assessment=SymbolicConstraint(regions={_R_POSITION: IntegerRegion.at_least(0)}),
	)
	assert refused.status is ProofStatus.UNSUPPORTED
	record = replace(record, symbolic=(refused,))
	assert record.unconditionally_determined() is True


def test_acquisition_sections_are_typed_and_not_implicit() -> None:
	result = analyze_sufficiency(
		"action",
		_case("kantian", _kantian_partial_entries()),
		engine_ids=("kantian",),
	)
	record = result.engines[0]
	assert record.acquisition_status is AcquisitionSectionStatus.ANALYSED
	assert record.acquisition is not None
	assert record.expected_cost is None
