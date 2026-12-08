# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The real-engine adapter: assessment mapping, declarations, and statuses."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Iterator, Mapping
from dataclasses import replace
from typing import Optional

import pytest

from morals import (
	DEFAULT_ENGINE_IDS,
	KANTIAN_CONTRACT,
	PREMISE_CONTRADICTION_IN_WILL,
	PREMISE_SELF_COLLAPSE,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	RAWLSIAN_CONTRACT,
	AssessedCase,
	Assessment,
	EngineContract,
	EngineRegistration,
	ImpactSubject,
	IntegerRange,
	KantianEngine,
	KantianMoralValue,
	PremiseBinding,
	PremiseContractConflict,
	RawlsianEngine,
	RawlsianMoralValue,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	ValueSet,
	builtin_engine_contract,
	default_engine_registrations,
)
from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
	InvalidDomainDeclaration,
	ResearchDomainPreset,
	research_preset,
)
from morals.adapters.engine_adapter import (
	EngineAnalysisNotSupported,
	EngineAnalysisStatus,
	InvalidAnalysisInput,
	build_engine_analysis,
)
from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	ClaimStrength,
	Determination,
	DomainStrategy,
	ResourceBudget,
	ScanStatus,
)

_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_CARE_RELATIONSHIPS = "trust_impact.relationships_affected"
_CARE_IMPACT = "trust_impact.impact_type"
_CARE_ACTION = "action_description"
_CARE_INDIVIDUAL = "consequences.individual_impact"
_CARE_FLOURISHING = "consequences.net_flourishing"


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _case(label: str, entries: Mapping[str, Assessment]) -> AssessedCase:
	return AssessedCase.from_entries(label, entries)


def _declaration(
	values: Mapping[str, tuple[object, ...]],
	*,
	engine_id: Optional[str] = None,
	note: str = "test declaration",
	order_sensitive: frozenset[str] = frozenset(),
) -> FiniteDomainDeclaration:
	return FiniteDomainDeclaration(
		values,
		note=note,
		engine_id=engine_id,
		order_sensitive=order_sensitive,
	)


def _care_case(
	*,
	action_description: str = "a routine administrative filing",
	impact_type: tuple[RelationshipImpact, ...] = (RelationshipImpact.NURTURES,),
	relationships: tuple[RelationshipType, ...] = (),
	individual_impact: Optional[Mapping[ImpactSubject, int]] = None,
	net_flourishing: int = 0,
) -> AssessedCase:
	return _case(
		"care",
		{
			_CARE_ACTION: Assessment.exact(action_description),
			_CARE_IMPACT: Assessment.exact(impact_type),
			_CARE_RELATIONSHIPS: Assessment.exact(relationships),
			_CARE_INDIVIDUAL: Assessment.exact(
				{} if individual_impact is None else individual_impact
			),
			_CARE_FLOURISHING: Assessment.exact(net_flourishing),
		},
	)


def _care_case_without_relationships(
	*,
	individual_impact: Optional[Mapping[ImpactSubject, int]] = None,
) -> AssessedCase:
	return _case(
		"care",
		{
			_CARE_ACTION: Assessment.exact("a routine administrative filing"),
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_INDIVIDUAL: Assessment.exact(
				{} if individual_impact is None else individual_impact
			),
			_CARE_FLOURISHING: Assessment.exact(0),
		},
	)


def _care_case_without_individual_impact() -> AssessedCase:
	return _case(
		"care",
		{
			_CARE_ACTION: Assessment.exact("a routine administrative filing"),
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_RELATIONSHIPS: Assessment.exact(()),
			_CARE_FLOURISHING: Assessment.exact(0),
		},
	)


def test_absent_boolean_contract_domain_is_supported() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["universalized_result.self_collapse"] == (False, True)
	assert analysis.domain.values["universalized_result.contradiction_in_will"] == (
		False,
		True,
	)
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}
	result = analysis.run_scan()
	assert result.evaluations == 4
	assert result.witnessed == frozenset({"IMPERMISSIBLE", "PERMISSIBLE"})


def test_absent_enum_contract_domain_is_supported() -> None:
	case = _case(
		"utilitarian",
		{
			"consequences.net_utility": Assessment.exact(10),
			"consequences.net_flourishing": Assessment.exact(0),
		},
	)
	analysis = build_engine_analysis(_registration("utilitarian"), "utilitarian", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["consequences.time_horizon"] == tuple(TimeHorizon)
	assert analysis.constraint is not None
	assert "consequences.time_horizon" not in analysis.constraint.allowed
	assert analysis.constraint.allowed["consequences.net_utility"] == (10,)
	assert analysis.constraint.allowed["consequences.net_flourishing"] == (0,)
	result = analysis.run_scan()
	assert result.evaluations == len(TimeHorizon)
	assert result.witnessed == frozenset({"PERMISSIBLE"})


def test_absent_infinite_type_is_unsupported_without_a_declaration() -> None:
	analysis = build_engine_analysis(_registration("rawlsian"), "case", _case("case", {}))
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _RAWLSIAN_TRUST
	assert analysis.domain is None
	assert analysis.reason is not None and "no enumerated finite" in analysis.reason
	assert analysis.remedy is not None and "finite integer domain" in analysis.remedy
	assert analysis.budget_usage.validations == 0
	with pytest.raises(EngineAnalysisNotSupported):
		analysis.run_scan()


def test_exact_singleton_is_supported_for_an_infinite_type() -> None:
	case = _case("case", {_RAWLSIAN_TRUST: Assessment.exact(5)})
	analysis = build_engine_analysis(_registration("rawlsian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (5,)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_RAWLSIAN_TRUST] == (5,)
	result = analysis.run_scan()
	assert result.evaluations == 1
	assert result.witnessed == frozenset({"JUST"})
	assert result.determination is Determination.UNCONDITIONAL


def test_exact_value_outside_a_declaration_is_unsupported() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (0, 1)})
	case = _case("case", {_RAWLSIAN_TRUST: Assessment.exact(2)})
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _RAWLSIAN_TRUST
	assert analysis.reason is not None and "outside the declared" in analysis.reason
	assert analysis.remedy is not None and "include the exact value" in analysis.remedy


def test_exact_value_inside_a_declaration_is_a_singleton() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (0, 1)})
	case = _case("case", {_RAWLSIAN_TRUST: Assessment.exact(1)})
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (1,)


def test_constrained_boolean_keeps_the_contract_domain_and_constraint() -> None:
	case = _case(
		"case",
		{"universalized_result.self_collapse": Assessment.constrained(ValueSet((True,)))},
	)
	analysis = build_engine_analysis(_registration("kantian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["universalized_result.self_collapse"] == (False, True)
	assert analysis.domain.values["universalized_result.contradiction_in_will"] == (
		False,
		True,
	)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed["universalized_result.self_collapse"] == (True,)
	result = analysis.run_scan()
	assert result.evaluations == 2
	assert result.witnessed == frozenset({"IMPERMISSIBLE"})
	assert result.determination.name == "UNCONDITIONAL"


def test_constrained_enum_keeps_the_contract_domain_and_constraint() -> None:
	case = _case(
		"utilitarian",
		{
			"consequences.net_utility": Assessment.exact(1),
			"consequences.net_flourishing": Assessment.exact(0),
			"consequences.time_horizon": Assessment.constrained(ValueSet((TimeHorizon.SHORT,))),
		},
	)
	analysis = build_engine_analysis(_registration("utilitarian"), "utilitarian", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["consequences.time_horizon"] == tuple(TimeHorizon)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed["consequences.time_horizon"] == (TimeHorizon.SHORT,)
	result = analysis.run_scan()
	assert result.evaluations == 1
	assert result.witnessed == frozenset({"PERMISSIBLE"})


def test_constrained_integer_value_set_is_supported_without_a_declaration() -> None:
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(ValueSet((-1, 0, 1)))},
	)
	analysis = build_engine_analysis(_registration("rawlsian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (-1, 0, 1)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_RAWLSIAN_TRUST] == (-1, 0, 1)
	result = analysis.run_scan()
	assert result.evaluations == 3
	assert result.witnessed == frozenset({"JUST", "UNJUST"})


def test_constrained_integer_range_without_a_declaration_is_unsupported() -> None:
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(-1, 1))},
	)
	analysis = build_engine_analysis(_registration("rawlsian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _RAWLSIAN_TRUST
	assert analysis.reason is not None and "no enumerated finite" in analysis.reason
	assert analysis.remedy is not None and "M6" in analysis.remedy


def test_constrained_integer_range_with_a_declaration_is_supported() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (-2, -1, 0, 1, 2)})
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(-1, 1))},
	)
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (-2, -1, 0, 1, 2)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_RAWLSIAN_TRUST] == (-1, 0, 1)
	result = analysis.run_scan()
	assert result.evaluations == 3


def test_empty_constraint_intersection_is_inconsistent_not_invalid() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (0, 1)})
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(ValueSet((2,)))},
	)
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.INCONSISTENT
	assert analysis.leaf == _RAWLSIAN_TRUST
	assert analysis.domain is None
	assert analysis.reason is not None and "admits no value" in analysis.reason


def test_inapplicable_is_unsupported_and_never_substituted() -> None:
	case = _case(
		"case",
		{
			"universalized_result.self_collapse": Assessment.inapplicable(
				"no universalization question applies"
			)
		},
	)
	analysis = build_engine_analysis(_registration("kantian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == "universalized_result.self_collapse"
	assert analysis.domain is None
	assert analysis.reason is not None
	assert "no universalization question applies" in analysis.reason
	assert "INAPPLICABLE" in analysis.reason
	assert analysis.remedy is not None and "do not substitute" in analysis.remedy


def test_declaration_for_boolean_and_enum_leaves_is_supported() -> None:
	kantian = build_engine_analysis(
		_registration("kantian"),
		"case",
		_case("case", {}),
		declaration=_declaration(
			{
				"universalized_result.self_collapse": (True,),
				"universalized_result.contradiction_in_will": (False, True),
			},
			engine_id="kantian",
		),
	)
	assert kantian.status is EngineAnalysisStatus.SUPPORTED
	assert kantian.domain is not None
	assert kantian.domain.values["universalized_result.self_collapse"] == (True,)
	assert kantian.constraint is not None
	assert dict(kantian.constraint.allowed) == {}

	utilitarian = build_engine_analysis(
		_registration("utilitarian"),
		"utilitarian",
		_case(
			"utilitarian",
			{
				"consequences.net_utility": Assessment.exact(10),
				"consequences.net_flourishing": Assessment.exact(0),
			},
		),
		declaration=_declaration(
			{"consequences.time_horizon": (TimeHorizon.SHORT, TimeHorizon.LONG)},
			engine_id="utilitarian",
		),
	)
	assert utilitarian.status is EngineAnalysisStatus.SUPPORTED
	assert utilitarian.domain is not None
	assert utilitarian.domain.values["consequences.time_horizon"] == (
		TimeHorizon.SHORT,
		TimeHorizon.LONG,
	)
	assert utilitarian.run_scan().witnessed == frozenset({"PERMISSIBLE"})


def test_declaration_for_a_text_leaf_is_supported() -> None:
	declaration = _declaration(
		{
			_CARE_ACTION: (
				"a routine administrative filing",
				"an action that shows care",
			)
		},
		engine_id="ethics_of_care",
	)
	case = _case(
		"care",
		{
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_RELATIONSHIPS: Assessment.exact(()),
			_CARE_INDIVIDUAL: Assessment.exact({}),
			_CARE_FLOURISHING: Assessment.exact(0),
		},
	)
	analysis = build_engine_analysis(
		_registration("ethics_of_care"), "care", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_CARE_ACTION] == (
		"a routine administrative filing",
		"an action that shows care",
	)
	assert analysis.run_scan().witnessed == frozenset({"NEUTRAL"})


def test_declaration_can_cover_a_subset_of_the_engine_leaves() -> None:
	case = _case("contract", {})
	analysis = build_engine_analysis(
		_registration("contractualist"),
		"contract",
		case,
		declaration=_declaration(
			{
				"trust_impact.breach": (False, True),
				_RAWLSIAN_TRUST: (-1, 0, 1),
			},
			engine_id="contractualist",
		),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["trust_impact.breach"] == (False, True)
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (-1, 0, 1)
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}
	assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE


def test_research_preset_is_labelled_and_never_the_default() -> None:
	preset = research_preset("rawlsian")
	assert isinstance(preset, ResearchDomainPreset)
	assert preset.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert preset.note.startswith("Experimental research preset:")
	assert "not a claim over the full contract domain" in preset.note
	assert preset.size_for(_RAWLSIAN_TRUST) == 7

	default_analysis = build_engine_analysis(_registration("rawlsian"), "case", _case("case", {}))
	assert default_analysis.status is EngineAnalysisStatus.UNSUPPORTED

	preset_analysis = build_engine_analysis(
		_registration("rawlsian"), "case", _case("case", {}), declaration=preset
	)
	assert preset_analysis.status is EngineAnalysisStatus.SUPPORTED
	assert preset_analysis.domain is not None
	assert preset_analysis.domain.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert preset_analysis.domain.values[_RAWLSIAN_TRUST] == tuple(range(-3, 4))


def test_unknown_research_preset_is_rejected() -> None:
	with pytest.raises(KeyError):
		research_preset("not_an_engine")


def test_declaration_for_the_wrong_engine_is_invalid() -> None:
	preset = research_preset("rawlsian")
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("kantian"),
			"case",
			_case("case", {}),
			declaration=preset,
		)


def test_declaration_with_an_unknown_leaf_is_invalid() -> None:
	declaration = _declaration({"not.a.bound.leaf": (0,)})
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case("case", {}),
			declaration=declaration,
		)


def test_declaration_with_a_wrong_typed_value_is_invalid() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (True,)})
	with pytest.raises(InvalidAnalysisInput) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case("case", {}),
			declaration=declaration,
		)
	assert _RAWLSIAN_TRUST in str(info.value)


def test_declaration_rejects_an_integer_for_a_boolean_leaf() -> None:
	declaration = _declaration({"universalized_result.self_collapse": (1,)})
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("kantian"),
			"case",
			_case("case", {}),
			declaration=declaration,
		)


def test_declaration_rejects_a_wrong_mapping_key_type() -> None:
	declaration = _declaration(
		{_CARE_INDIVIDUAL: ({RelationshipType.PARENT_CHILD: 1},)},
		engine_id="ethics_of_care",
	)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("ethics_of_care"),
			"care",
			_care_case_without_individual_impact(),
			declaration=declaration,
		)


def test_declaration_with_a_float_value_is_invalid() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (1.5,)})
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case("case", {}),
			declaration=declaration,
		)


def test_declaration_rejects_empty_values_and_non_tuple_values() -> None:
	with pytest.raises(InvalidDomainDeclaration):
		FiniteDomainDeclaration({_RAWLSIAN_TRUST: ()})
	with pytest.raises(InvalidDomainDeclaration):
		FiniteDomainDeclaration({_RAWLSIAN_TRUST: [0, 1]})  # type: ignore[dict-item]


def test_declaration_freezes_mutable_nested_values() -> None:
	# A declared list value is frozen into a tuple; mutating the source list
	# after construction cannot change the stored domain or the engine input.
	source = [RelationshipType.NEIGHBOR_NEIGHBOR, RelationshipType.CITIZEN_STATE]
	declaration = _declaration(
		{_CARE_RELATIONSHIPS: (source,)},
		engine_id="ethics_of_care",
	)
	analysis = build_engine_analysis(
		_registration("ethics_of_care"),
		"care",
		_care_case_without_relationships(),
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	stored = analysis.domain.values[_CARE_RELATIONSHIPS][0]
	assert isinstance(stored, tuple)
	assert stored == (
		RelationshipType.NEIGHBOR_NEIGHBOR,
		RelationshipType.CITIZEN_STATE,
	)
	source.append(RelationshipType.STRANGER_STRANGER)
	assert analysis.domain.values[_CARE_RELATIONSHIPS][0] == (
		RelationshipType.NEIGHBOR_NEIGHBOR,
		RelationshipType.CITIZEN_STATE,
	)


def test_declaration_preserves_list_order_and_multiplicity() -> None:
	declaration = _declaration(
		{
			_CARE_RELATIONSHIPS: (
				(
					RelationshipType.PARENT_CHILD,
					RelationshipType.PARENT_CHILD,
				),
			)
		},
		engine_id="ethics_of_care",
	)
	analysis = build_engine_analysis(
		_registration("ethics_of_care"),
		"care",
		_care_case_without_relationships(),
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_CARE_RELATIONSHIPS] == (
		(
			RelationshipType.PARENT_CHILD,
			RelationshipType.PARENT_CHILD,
		),
	)
	assert _CARE_RELATIONSHIPS in analysis.domain.order_sensitive


def test_declaration_preserves_mapping_semantics() -> None:
	first = {ImpactSubject.CHILD: 1}
	second = {ImpactSubject.STRANGER: 1}
	declaration = _declaration(
		{_CARE_INDIVIDUAL: (first, second)},
		engine_id="ethics_of_care",
	)
	analysis = build_engine_analysis(
		_registration("ethics_of_care"),
		"care",
		_care_case_without_individual_impact(),
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	values = analysis.domain.values[_CARE_INDIVIDUAL]
	assert values == (first, second)
	assert values[0] is not first
	assert values[1] is not second


def test_exact_mapping_and_list_values_are_supported() -> None:
	analysis = build_engine_analysis(
		_registration("ethics_of_care"),
		"care",
		_care_case(
			relationships=(RelationshipType.PARENT_CHILD, RelationshipType.PARENT_CHILD),
			individual_impact={ImpactSubject.CHILD: 1},
		),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_CARE_RELATIONSHIPS] == (
		(RelationshipType.PARENT_CHILD, RelationshipType.PARENT_CHILD),
	)
	result = analysis.run_scan()
	assert result.evaluations == 1


class _ExplodingSource:
	"""A finite source that must not be consumed before the completions guard."""

	def __init__(self) -> None:
		self.values_called = 0

	@property
	def engine_id(self) -> Optional[str]:
		return None

	@property
	def strategy(self) -> DomainStrategy:
		return DomainStrategy.EXPLICIT_FINITE

	@property
	def note(self) -> str:
		return "exploding test source"

	@property
	def order_sensitive(self) -> frozenset[str]:
		return frozenset()

	@property
	def leaves(self) -> tuple[str, ...]:
		return (_RAWLSIAN_TRUST,)

	def values_for(self, leaf: str) -> Iterator[object]:
		self.values_called += 1
		raise AssertionError("values_for must not be called before the guard")

	def size_for(self, leaf: str) -> Optional[int]:
		return 100


def test_completions_guard_does_not_consume_the_source() -> None:
	source = _ExplodingSource()
	ledger = BudgetLedger(ResourceBudget(max_completions=10))
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case("case", {}),
			declaration=source,
			ledger=ledger,
		)
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert source.values_called == 0
	assert ledger.terminated


def test_zero_completions_budget_rejects_an_exact_value_before_freezing() -> None:
	case = _case("case", {_RAWLSIAN_TRUST: Assessment.exact(1)})
	ledger = BudgetLedger(ResourceBudget(max_completions=0))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(_registration("rawlsian"), "case", case, ledger=ledger)
	assert ledger.used(BudgetPool.VALIDATIONS) == 0
	assert ledger.terminated


def test_declaration_validation_boundary_is_exact() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (0, 1, 2)})
	ledger = BudgetLedger(ResourceBudget(max_validations=5))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case("case", {}),
			declaration=declaration,
			ledger=ledger,
		)
	# Three source pulls cost 3 and the first two candidate freezes cost 2; the
	# third candidate freeze stops at the exact boundary.
	assert ledger.used(BudgetPool.VALIDATIONS) == 5
	assert ledger.terminated


def test_declaration_build_succeeds_at_the_exact_validation_boundary() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (0, 1, 2)})
	ledger = BudgetLedger(ResourceBudget(max_validations=9))
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		_case("case", {}),
		declaration=declaration,
		ledger=ledger,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	# Three source pulls, three candidate freezes, and three domain freezes.
	assert analysis.budget_usage.validations == 9


class _CountingSource:
	"""A finite source with no known size that counts how many values were pulled."""

	def __init__(self) -> None:
		self.yielded = 0

	@property
	def engine_id(self) -> Optional[str]:
		return None

	@property
	def strategy(self) -> DomainStrategy:
		return DomainStrategy.EXPLICIT_FINITE

	@property
	def note(self) -> str:
		return "counting test source"

	@property
	def order_sensitive(self) -> frozenset[str]:
		return frozenset()

	@property
	def leaves(self) -> tuple[str, ...]:
		return (_RAWLSIAN_TRUST,)

	def values_for(self, leaf: str) -> Iterator[object]:
		for value in range(100):
			self.yielded += 1
			yield value

	def size_for(self, leaf: str) -> Optional[int]:
		return None


def test_constrained_source_stops_at_the_completions_boundary() -> None:
	source = _CountingSource()
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(ValueSet(tuple(range(100))))},
	)
	ledger = BudgetLedger(ResourceBudget(max_completions=10))
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			case,
			declaration=source,
			ledger=ledger,
		)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert source.yielded == 11
	assert ledger.terminated


class _PullCountingIterator:
	def __init__(self, values: tuple[object, ...], owner: "_PullCountingSource") -> None:
		self._values = values
		self._owner = owner
		self._index = 0

	def __iter__(self) -> "_PullCountingIterator":
		return self

	def __next__(self) -> object:
		self._owner.pull_attempts += 1
		if self._index >= len(self._values):
			raise StopIteration
		value = self._values[self._index]
		self._index += 1
		return value


class _PullCountingSource:
	"""An instrumented finite source counting factory calls and iterator pulls."""

	def __init__(self, values: tuple[object, ...], size: Optional[int]) -> None:
		self._values = values
		self._size = size
		self.factory_calls = 0
		self.pull_attempts = 0

	@property
	def engine_id(self) -> Optional[str]:
		return None

	@property
	def strategy(self) -> DomainStrategy:
		return DomainStrategy.EXPLICIT_FINITE

	@property
	def note(self) -> str:
		return "pull-counting test source"

	@property
	def order_sensitive(self) -> frozenset[str]:
		return frozenset()

	@property
	def leaves(self) -> tuple[str, ...]:
		return (_RAWLSIAN_TRUST,)

	def values_for(self, leaf: str) -> Iterator[object]:
		self.factory_calls += 1
		return _PullCountingIterator(self._values, self)

	def size_for(self, leaf: str) -> Optional[int]:
		return self._size


def _rawlsian_absent_case() -> AssessedCase:
	return _case("case", {})


def _rawlsian_exact_case(value: int) -> AssessedCase:
	return _case("case", {_RAWLSIAN_TRUST: Assessment.exact(value)})


def test_known_source_cardinality_is_consumed_exactly() -> None:
	source = _PullCountingSource((0, 1, 2), 3)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		_rawlsian_absent_case(),
		declaration=source,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert source.factory_calls == 1
	assert source.pull_attempts == 3
	# Three source pulls, three candidate freezes, three domain freezes.
	assert analysis.budget_usage.validations == 9


def test_unknown_source_charges_the_end_of_iteration_pull() -> None:
	source = _PullCountingSource((0, 1, 2), None)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		_rawlsian_absent_case(),
		declaration=source,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert source.factory_calls == 1
	assert source.pull_attempts == 4
	# Four pull attempts (including StopIteration), three freezes, three domain
	# freezes.
	assert analysis.budget_usage.validations == 10


def test_known_source_boundary_stops_before_the_next_pull() -> None:
	source = _PullCountingSource((0, 1, 2), 3)
	ledger = BudgetLedger(ResourceBudget(max_validations=4))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
			ledger=ledger,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 2
	assert ledger.used(BudgetPool.VALIDATIONS) == 4
	assert ledger.terminated


def test_unknown_source_boundary_requires_an_end_pull_charge() -> None:
	source = _PullCountingSource((0, 1, 2), None)
	ledger = BudgetLedger(ResourceBudget(max_validations=6))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
			ledger=ledger,
		)
	# All three values were pulled; the fourth charge, for the pull that would
	# observe StopIteration, did not fit.
	assert source.factory_calls == 1
	assert source.pull_attempts == 3
	assert ledger.used(BudgetPool.VALIDATIONS) == 6


def test_unknown_source_end_pull_is_charged_at_the_next_boundary() -> None:
	source = _PullCountingSource((0, 1, 2), None)
	ledger = BudgetLedger(ResourceBudget(max_validations=7))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
			ledger=ledger,
		)
	# The end-of-iteration pull is the fourth pull attempt; the domain build then
	# stops at the boundary.
	assert source.factory_calls == 1
	assert source.pull_attempts == 4
	assert ledger.used(BudgetPool.VALIDATIONS) == 7


def test_terminated_ledger_invokes_no_source() -> None:
	source = _PullCountingSource((0, 1, 2), 3)
	ledger = BudgetLedger(ResourceBudget(max_completions=0))
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.COMPLETIONS)
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
			ledger=ledger,
		)
	assert info.value.terminated is True
	assert source.factory_calls == 0
	assert source.pull_attempts == 0
	assert ledger.used(BudgetPool.VALIDATIONS) == 0


def test_zero_validation_budget_stops_before_the_source_factory() -> None:
	source = _PullCountingSource((0,), 1)
	ledger = BudgetLedger(ResourceBudget(max_validations=0))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
			ledger=ledger,
		)
	assert source.factory_calls == 0
	assert source.pull_attempts == 0
	assert ledger.used(BudgetPool.VALIDATIONS) == 0
	assert ledger.terminated


def test_remaining_completions_are_checked_without_charging() -> None:
	source = _PullCountingSource((0, 1, 2), 3)
	ledger = BudgetLedger(ResourceBudget(max_completions=10, max_validations=1_000))
	ledger.charge(BudgetPool.COMPLETIONS, 8)
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
			ledger=ledger,
		)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert info.value.limit == 10
	assert info.value.used == 8
	assert ledger.used(BudgetPool.COMPLETIONS) == 8
	assert source.factory_calls == 0
	assert source.pull_attempts == 0
	assert ledger.used(BudgetPool.VALIDATIONS) == 0


def test_remaining_completions_after_a_scan_are_not_charged_by_refusal() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=6, max_validations=1_000))
	first = build_engine_analysis(
		_registration("kantian"), "case", _case("case", {}), ledger=ledger
	)
	assert first.status is EngineAnalysisStatus.SUPPORTED
	first_result = first.run_scan()
	assert first_result.budget_usage.completions == 4
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(_registration("kantian"), "case", _case("case", {}), ledger=ledger)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert info.value.limit == 6
	assert info.value.used == 4
	assert ledger.used(BudgetPool.COMPLETIONS) == 4
	assert ledger.terminated


def test_exact_membership_validates_a_malformed_suffix() -> None:
	source = _PullCountingSource((1, "invalid"), 2)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_exact_case(1),
			declaration=source,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 2


def test_exact_membership_rejects_a_duplicate_after_the_match() -> None:
	source = _PullCountingSource((1, 1), 2)
	with pytest.raises(InvalidAnalysisInput) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_exact_case(1),
			declaration=source,
		)
	assert "duplicate value" in str(info.value)
	assert source.factory_calls == 1
	assert source.pull_attempts == 2


def test_exact_membership_rejects_an_empty_known_source() -> None:
	source = _PullCountingSource((), 0)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_exact_case(1),
			declaration=source,
		)
	assert source.factory_calls == 0
	assert source.pull_attempts == 0


def test_exact_membership_rejects_an_empty_unknown_source() -> None:
	source = _PullCountingSource((), None)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_exact_case(1),
			declaration=source,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 1


def test_exact_membership_consumes_and_validates_a_valid_suffix() -> None:
	source = _PullCountingSource((1, 2, 3), 3)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		_rawlsian_exact_case(1),
		declaration=source,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (1,)
	assert source.factory_calls == 1
	assert source.pull_attempts == 3


def test_known_source_yielding_fewer_values_is_invalid() -> None:
	source = _PullCountingSource((0,), 2)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 2


def test_empty_absent_declaration_is_invalid() -> None:
	source = _PullCountingSource((), 0)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_rawlsian_absent_case(),
			declaration=source,
		)
	assert source.factory_calls == 0
	assert source.pull_attempts == 0


def test_empty_constrained_declaration_is_invalid() -> None:
	source = _PullCountingSource((), 0)
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(ValueSet((0,)))},
	)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			case,
			declaration=source,
		)
	assert source.factory_calls == 0
	assert source.pull_attempts == 0


def test_duplicate_assessment_value_set_is_rejected() -> None:
	case = _case(
		"case",
		{_RAWLSIAN_TRUST: Assessment.constrained(ValueSet((0, 0)))},
	)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(_registration("rawlsian"), "case", case)


def test_run_scan_defaults_to_the_construction_ledger() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	result = analysis.run_scan()
	# Scan validation adds four value keys; construction already charged 12.
	assert result.budget_usage.validations == 16
	assert analysis.current_budget_usage == result.budget_usage


def test_terminated_retained_ledger_stops_run_scan() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	with pytest.raises(BudgetExhausted):
		analysis.operation_ledger.charge(BudgetPool.COMPLETIONS, 10**9)
	with pytest.raises(BudgetExhausted) as info:
		analysis.run_scan()
	assert info.value.terminated is True


def test_exact_singleton_is_not_the_background_for_reason_removal() -> None:
	complete = _case(
		"complete",
		{
			"universalized_result.self_collapse": Assessment.exact(True),
			"universalized_result.contradiction_in_will": Assessment.exact(False),
		},
	)
	point = build_engine_analysis(_registration("kantian"), "complete", complete)
	assert point.status is EngineAnalysisStatus.SUPPORTED
	point_result = point.run_scan()
	assert point_result.witnessed == frozenset({"IMPERMISSIBLE"})
	assert point_result.determination is Determination.UNCONDITIONAL

	# The background required for removing both exact constraints is the full
	# Boolean product, not the point domain. It witnesses a different verdict, so
	# an empty reason over the background is not sufficient.
	background = build_engine_analysis(
		_registration("kantian"), "background", _case("background", {})
	)
	assert background.status is EngineAnalysisStatus.SUPPORTED
	background_result = background.run_scan()
	assert background_result.witnessed == frozenset({"IMPERMISSIBLE", "PERMISSIBLE"})
	assert background_result.determination is Determination.NOT_DETERMINED


def test_contract_conflict_is_not_treated_as_unsupported() -> None:
	custom = replace(PREMISE_SELF_COLLAPSE, version="2")
	case = AssessedCase.from_entries(
		"custom",
		{PREMISE_SELF_COLLAPSE.key: Assessment.exact(True)},
		definitions=(custom,),
	)
	with pytest.raises(PremiseContractConflict):
		build_engine_analysis(_registration("kantian"), "custom", case)


def test_contract_without_a_premise_view_is_unsupported() -> None:
	contract = EngineContract(
		engine_id="legacy",
		display_name="Legacy",
		version="1",
		verdict_type=KantianMoralValue,
		premise_type=None,
		bindings=KANTIAN_CONTRACT.bindings,
	)
	registration = EngineRegistration(
		contract=contract,
		implementation_id="tests:Legacy",
		engine_factory=KantianEngine,
		canonical=False,
	)
	analysis = build_engine_analysis(registration, "case", _case("case", {}))
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.remedy is not None and "premise_type" in analysis.remedy
	assert analysis.domain is None


def test_a_restricted_definition_domain_filters_the_contract_domain() -> None:
	restricted_self = replace(PREMISE_SELF_COLLAPSE, domain_constraint=ValueSet((True,)))
	contract = EngineContract(
		engine_id="kantian_restricted",
		display_name="Kantian Restricted",
		version="1",
		verdict_type=KantianMoralValue,
		premise_type=KANTIAN_CONTRACT.premise_type,
		bindings=(
			PremiseBinding(
				restricted_self,
				"self_collapse",
				"Restricted to the true branch.",
			),
			PremiseBinding(
				PREMISE_CONTRADICTION_IN_WILL,
				"contradiction_in_will",
				"The universal contradiction question.",
			),
		),
	)

	class _RestrictedKantian(KantianEngine):
		pass

	_RestrictedKantian.contract = contract

	registration = EngineRegistration(
		contract,
		"tests:RestrictedKantian",
		_RestrictedKantian,
		canonical=False,
	)
	case = AssessedCase.from_entries(
		"restricted",
		{},
		definitions=(restricted_self, PREMISE_CONTRADICTION_IN_WILL),
	)
	analysis = build_engine_analysis(registration, "restricted", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values["universalized_result.self_collapse"] == (True,)
	assert analysis.domain.values["universalized_result.contradiction_in_will"] == (
		False,
		True,
	)
	result = analysis.run_scan()
	assert result.evaluations == 2
	assert result.witnessed == frozenset({"IMPERMISSIBLE"})
	assert result.determination is Determination.UNCONDITIONAL


def test_a_finite_definition_value_set_supplies_the_contract_domain() -> None:
	restricted_trust = replace(PREMISE_SOCIETAL_TRUST_CHANGE, domain_constraint=ValueSet((0, 1)))
	contract = EngineContract(
		engine_id="rawlsian_restricted",
		display_name="Rawlsian Restricted",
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
		"tests:RestrictedRawlsian",
		_RestrictedRawlsian,
		canonical=False,
	)
	case = AssessedCase.from_entries("restricted", {}, definitions=(restricted_trust,))
	analysis = build_engine_analysis(registration, "restricted", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_RAWLSIAN_TRUST] == (0, 1)
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}
	result = analysis.run_scan()
	assert result.evaluations == 2
	assert result.witnessed == frozenset({"JUST"})
	assert result.determination is Determination.UNCONDITIONAL

	constrained_case = AssessedCase.from_entries(
		"restricted",
		{_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(minimum=-1, maximum=1))},
		definitions=(restricted_trust,),
	)
	constrained_analysis = build_engine_analysis(registration, "restricted", constrained_case)
	assert constrained_analysis.status is EngineAnalysisStatus.SUPPORTED
	assert constrained_analysis.domain is not None
	assert constrained_analysis.domain.values[_RAWLSIAN_TRUST] == (0, 1)
	assert constrained_analysis.constraint is not None
	assert constrained_analysis.constraint.allowed[_RAWLSIAN_TRUST] == (0, 1)
	assert constrained_analysis.run_scan().evaluations == 2


def test_duplicate_declared_value_is_rejected_during_resolution() -> None:
	declaration = _declaration({_RAWLSIAN_TRUST: (0, 0)})
	with pytest.raises(InvalidAnalysisInput) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case("case", {}),
			declaration=declaration,
		)
	assert "duplicate value" in str(info.value)


def test_exact_boolean_outside_a_declaration_is_unsupported() -> None:
	declaration = _declaration({"universalized_result.self_collapse": (False,)})
	case = _case(
		"case",
		{"universalized_result.self_collapse": Assessment.exact(True)},
	)
	analysis = build_engine_analysis(
		_registration("kantian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == "universalized_result.self_collapse"


def test_product_guard_across_leaves_stops_before_the_second_leaf() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=3))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("kantian"),
			"case",
			_case("case", {}),
			ledger=ledger,
		)
	# Two source pulls and two candidate freezes for the first Boolean leaf; the
	# second leaf's known size would push the product over the cap, so it is
	# never resolved.
	assert ledger.used(BudgetPool.VALIDATIONS) == 4
	assert ledger.terminated


def test_scan_exhaustion_claims_only_an_empirical_bound() -> None:
	analysis = build_engine_analysis(_registration("kantian"), "case", _case("case", {}))
	result = analysis.run_scan(budget=ResourceBudget(max_evaluations=3))
	assert result.status is ScanStatus.EXHAUSTED
	assert result.evaluations == 3
	assert result.claim_strength is ClaimStrength.EMPIRICAL
	assert result.upper_bound is None
	assert result.determination is Determination.UNKNOWN


@pytest.mark.parametrize("engine_id", DEFAULT_ENGINE_IDS)  # type: ignore[untyped-decorator]
def test_every_research_preset_is_labelled_and_covers_its_contract(
	engine_id: str,
) -> None:
	preset = research_preset(engine_id)
	contract = builtin_engine_contract(engine_id)
	assert preset.engine_id == engine_id
	assert preset.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert preset.note.startswith("Experimental research preset:")
	assert preset.note.endswith("not a claim over the full contract domain.")
	assert preset.leaves == tuple(binding.definition.key for binding in contract.bindings)
	for leaf in preset.leaves:
		size = preset.size_for(leaf)
		assert size is not None and size >= 1


def test_care_preset_sizes_match_its_lazy_generators() -> None:
	preset = research_preset("ethics_of_care")
	assert preset.size_for(_CARE_IMPACT) == 2 ** len(RelationshipImpact)
	assert preset.size_for(_CARE_RELATIONSHIPS) == (
		1 + len(RelationshipType) + len(RelationshipType) ** 2
	)


def test_importing_morals_does_not_load_the_analysis_layer() -> None:
	code = (
		"import sys, morals; "
		"assert 'morals.computation' not in sys.modules; "
		"assert 'morals.adapters.engine_adapter' not in sys.modules; "
		"assert 'morals.adapters.declared_domains' not in sys.modules"
	)
	result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
	assert result.returncode == 0, result.stderr
