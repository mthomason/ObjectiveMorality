# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The real-engine adapter: assessment mapping, declarations, and statuses.

The registrations are the canonical 0.8 engines. Every case is built from the
engine's own typed premise definitions, so a premise key here is the key the
corrected rule actually reads. The audited symbolic manifest set is empty, so
every symbolic request must be refused honestly.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, replace
from typing import Optional

import pytest

from morals import (
	DEFAULT_ENGINE_IDS,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	AssessedCase,
	Assessment,
	BooleanType,
	CorrectedKantianEngine,
	EngineContract,
	EngineRegistration,
	EnumType,
	ImpactSubject,
	IntegerRange,
	IntegerType,
	KantianMoralVerdict,
	KantianMotive,
	ListType,
	MappingType,
	MoralEngine,
	PremiseBinding,
	PremiseContractConflict,
	PremiseDefinition,
	RawlsianInstitutionalVerdict,
	RawlsianJusticeAsFairnessEngine,
	RelationshipImpact,
	RelationshipType,
	TextType,
	ValueSet,
	default_engine_registrations,
)
from morals.adapters.declared_domains import (
	FiniteDomainDeclaration,
	InvalidDomainDeclaration,
	research_preset,
)
from morals.adapters.engine_adapter import (
	EngineAnalysisNotSupported,
	EngineAnalysisStatus,
	InvalidAnalysisInput,
	build_engine_analysis,
	prove_engine_threshold,
	resolve_symbolic_eligibility,
)
from morals.adapters.explanations import BackgroundStatus, resolve_background_domain
from morals.adapters.symbolic_manifest import ManifestStatus
from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	ClaimStrength,
	Determination,
	DomainStrategy,
	ProofStatus,
	ResourceBudget,
	ScanStatus,
)

# Canonical premise keys, taken from the corrected contracts.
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

_U_UTILITY = "consequences.net_utility"

_C_PRINCIPLE = "contractualist.principle"
_C_ALTERNATIVE = "contractualist.alternative_principle"
_C_OBJECTION_BURDENS = "contractualist.objection_burdens"
_C_ALTERNATIVE_BURDENS = "contractualist.alternative_burdens"
_C_STANDING = "contractualist.standing"
_C_INFORMED = "contractualist.informed"
_C_UNFORCED = "contractualist.unforced"
_C_GENERAL = "contractualist.general"


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _contract(engine_id: str) -> EngineContract:
	return _registration(engine_id).contract


def _case(
	contract: EngineContract,
	label: str,
	entries: Mapping[str, Assessment],
) -> AssessedCase:
	return AssessedCase.from_entries(label, entries, contract.may_read)


def _exact_value(definition: PremiseDefinition) -> object:
	"""Return one valid exact value for test setup only."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return False
	if isinstance(value_type, EnumType):
		return next(iter(value_type.enum_type))
	if isinstance(value_type, IntegerType):
		return 0
	if isinstance(value_type, TextType):
		return "text"
	if isinstance(value_type, ListType):
		return ()
	if isinstance(value_type, MappingType):
		return {}
	raise AssertionError(f"no test value for {type(value_type).__name__}")


def _exact_entries(
	contract: EngineContract,
	overrides: Optional[Mapping[str, Assessment]] = None,
) -> dict[str, Assessment]:
	"""Return one exact assessment per binding, with optional overrides."""
	entries = {
		binding.definition.key: Assessment.exact(_exact_value(binding.definition))
		for binding in contract.bindings
	}
	if overrides is not None:
		entries.update(overrides)
	return entries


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


def _rawlsian_case(
	position: Assessment,
	best_alternative: Assessment,
	*,
	label: str = "rawlsian",
	liberties: bool = True,
	fair_value: bool = True,
	opportunity: bool = True,
) -> AssessedCase:
	contract = _contract("rawlsian")
	return _case(
		contract,
		label,
		{
			_R_LIBERTIES: Assessment.exact(liberties),
			_R_FAIR_VALUE: Assessment.exact(fair_value),
			_R_OPPORTUNITY: Assessment.exact(opportunity),
			_R_POSITION: position,
			_R_BEST_ALTERNATIVE: best_alternative,
		},
	)


def _care_case(
	*,
	impact_type: tuple[RelationshipImpact, ...] = (RelationshipImpact.NURTURES,),
	relationships: tuple[RelationshipType, ...] = (),
	individual_impact: Optional[Mapping[object, int]] = None,
) -> AssessedCase:
	contract = _contract("ethics_of_care")
	return _case(
		contract,
		"care",
		{
			_CARE_IMPACT: Assessment.exact(impact_type),
			_CARE_RELATIONSHIPS: Assessment.exact(relationships),
			_CARE_INDIVIDUAL: Assessment.exact(
				{} if individual_impact is None else individual_impact
			),
		},
	)


def _care_case_without_individual_impact() -> AssessedCase:
	contract = _contract("ethics_of_care")
	return _case(
		contract,
		"care",
		{
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_RELATIONSHIPS: Assessment.exact(()),
		},
	)


def _care_case_without_relationships() -> AssessedCase:
	contract = _contract("ethics_of_care")
	return _case(
		contract,
		"care",
		{
			_CARE_IMPACT: Assessment.exact((RelationshipImpact.NURTURES,)),
			_CARE_INDIVIDUAL: Assessment.exact({}),
		},
	)


def test_absent_boolean_contract_domain_is_supported() -> None:
	# Kantian has five Boolean leaves and one enum leaf, all finite.
	analysis = build_engine_analysis(
		_registration("kantian"), "case", _case(_contract("kantian"), "case", {})
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	for leaf in (
		_K_MAXIM_CONCEPTION,
		_K_MAXIM_WILL,
		_K_OMISSION_CONCEPTION,
		_K_HUMANITY_MEANS,
		_K_HUMANITY_ENDS,
	):
		assert analysis.domain.values[leaf] == (False, True)
	assert analysis.domain.values[_K_MOTIVE] == tuple(KantianMotive)
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}
	result = analysis.run_scan()
	assert result.evaluations == 2**5 * len(KantianMotive)
	assert KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name in result.witnessed


def test_absent_integer_leaf_is_unsupported_without_a_declaration() -> None:
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", _case(_contract("rawlsian"), "case", {})
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _R_POSITION
	assert analysis.domain is None
	assert analysis.reason is not None
	assert "no enumerated finite domain in M2" in analysis.reason
	assert "integer" in analysis.reason
	assert analysis.remedy is not None and "finite integer domain" in analysis.remedy
	with pytest.raises(EngineAnalysisNotSupported):
		analysis.run_scan()


def test_exact_singleton_is_supported_for_an_integer_leaf() -> None:
	case = _rawlsian_case(Assessment.exact(1), Assessment.exact(1))
	analysis = build_engine_analysis(_registration("rawlsian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_R_POSITION] == (1,)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_R_POSITION] == (1,)
	result = analysis.run_scan()
	assert result.evaluations == 1
	assert result.witnessed == frozenset({RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE.name})
	assert result.determination is Determination.UNCONDITIONAL


def test_exact_value_outside_a_declaration_is_unsupported() -> None:
	declaration = _declaration({_R_POSITION: (0, 1)})
	case = _rawlsian_case(Assessment.exact(2), Assessment.exact(0))
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _R_POSITION
	assert analysis.reason is not None and "outside the declared" in analysis.reason
	assert analysis.remedy is not None and "include the exact value" in analysis.remedy


def test_exact_value_inside_a_declaration_is_a_singleton() -> None:
	declaration = _declaration({_R_POSITION: (0, 1)})
	case = _rawlsian_case(Assessment.exact(1), Assessment.exact(0))
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_R_POSITION] == (1,)


def test_constrained_boolean_keeps_the_contract_domain_and_constraint() -> None:
	case = _case(
		_contract("kantian"),
		"case",
		{_K_MAXIM_CONCEPTION: Assessment.constrained(ValueSet((True,)))},
	)
	analysis = build_engine_analysis(_registration("kantian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_K_MAXIM_CONCEPTION] == (False, True)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_K_MAXIM_CONCEPTION] == (True,)
	result = analysis.run_scan()
	assert result.evaluations == 2**4 * len(KantianMotive)
	assert result.witnessed == frozenset({KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name})
	assert result.determination is Determination.UNCONDITIONAL


def test_constrained_enum_keeps_the_contract_domain_and_constraint() -> None:
	contract = _contract("kantian")
	case = _case(
		contract,
		"kantian",
		_exact_entries(
			contract,
			{
				_K_OMISSION_CONCEPTION: Assessment.exact(True),
				_K_MOTIVE: Assessment.constrained(ValueSet((KantianMotive.DUTY,))),
			},
		),
	)
	analysis = build_engine_analysis(_registration("kantian"), "kantian", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_K_MOTIVE] == tuple(KantianMotive)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_K_MOTIVE] == (KantianMotive.DUTY,)
	result = analysis.run_scan()
	assert result.evaluations == 1
	assert result.witnessed == frozenset({KantianMoralVerdict.OBLIGATORY_FROM_DUTY.name})


def test_constrained_integer_value_set_is_supported_without_a_declaration() -> None:
	case = _rawlsian_case(
		Assessment.constrained(ValueSet((0, 1, 2))),
		Assessment.exact(1),
	)
	analysis = build_engine_analysis(_registration("rawlsian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_R_POSITION] == (0, 1, 2)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_R_POSITION] == (0, 1, 2)
	result = analysis.run_scan()
	assert result.evaluations == 3
	assert result.witnessed == frozenset(
		{
			RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE.name,
			RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE.name,
		}
	)


def test_constrained_integer_range_without_a_declaration_is_unsupported() -> None:
	case = _rawlsian_case(Assessment.constrained(IntegerRange(minimum=0)), Assessment.exact(1))
	analysis = build_engine_analysis(_registration("rawlsian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _R_POSITION
	assert analysis.reason is not None and "no enumerated finite domain in M2" in analysis.reason
	assert analysis.remedy is not None and "M6" in analysis.remedy


def test_constrained_integer_range_with_a_declaration_is_supported() -> None:
	declaration = _declaration({_R_POSITION: (0, 1, 2)})
	case = _rawlsian_case(Assessment.constrained(IntegerRange(minimum=0)), Assessment.exact(1))
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_R_POSITION] == (0, 1, 2)
	assert analysis.constraint is not None
	assert analysis.constraint.allowed[_R_POSITION] == (0, 1, 2)
	assert analysis.run_scan().evaluations == 3


def test_empty_constraint_intersection_is_inconsistent_not_invalid() -> None:
	declaration = _declaration({_R_POSITION: (0, 1)})
	case = _rawlsian_case(Assessment.constrained(ValueSet((2,))), Assessment.exact(0))
	analysis = build_engine_analysis(
		_registration("rawlsian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.INCONSISTENT
	assert analysis.leaf == _R_POSITION
	assert analysis.domain is None
	assert analysis.reason is not None and "admits no value" in analysis.reason


def test_inapplicable_is_unsupported_and_never_substituted() -> None:
	case = _case(
		_contract("kantian"),
		"case",
		{_K_MAXIM_CONCEPTION: Assessment.inapplicable("no universalization question applies")},
	)
	analysis = build_engine_analysis(_registration("kantian"), "case", case)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _K_MAXIM_CONCEPTION
	assert analysis.domain is None
	assert analysis.reason is not None
	assert "no universalization question applies" in analysis.reason
	assert "INAPPLICABLE" in analysis.reason
	assert analysis.remedy is not None and "do not substitute" in analysis.remedy


def test_declaration_for_boolean_and_enum_leaves_is_supported() -> None:
	kantian = build_engine_analysis(
		_registration("kantian"),
		"case",
		_case(_contract("kantian"), "case", {}),
		declaration=_declaration(
			{
				_K_MAXIM_CONCEPTION: (True,),
				_K_MOTIVE: (KantianMotive.DUTY, KantianMotive.INCLINATION),
			},
			engine_id="kantian",
		),
	)
	assert kantian.status is EngineAnalysisStatus.SUPPORTED
	assert kantian.domain is not None
	assert kantian.domain.values[_K_MAXIM_CONCEPTION] == (True,)
	assert kantian.domain.values[_K_MOTIVE] == (
		KantianMotive.DUTY,
		KantianMotive.INCLINATION,
	)
	assert kantian.constraint is not None
	assert dict(kantian.constraint.allowed) == {}


def test_declaration_for_a_text_leaf_is_supported() -> None:
	contract = _contract("contractualist")
	declaration = _declaration(
		{_C_PRINCIPLE: ("a routine administrative filing", "an action that shows care")},
		engine_id="contractualist",
	)
	case = _case(
		contract,
		"contract",
		{key: value for key, value in _exact_entries(contract).items() if key != _C_PRINCIPLE},
	)
	analysis = build_engine_analysis(
		_registration("contractualist"), "contract", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_C_PRINCIPLE] == (
		"a routine administrative filing",
		"an action that shows care",
	)
	assert analysis.run_scan().evaluations == 2


def test_declaration_can_cover_a_subset_of_the_engine_leaves() -> None:
	case = _case(_contract("rawlsian"), "rawlsian", {})
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"rawlsian",
		case,
		declaration=_declaration(
			{
				_R_POSITION: (0, 1),
				_R_BEST_ALTERNATIVE: (0, 1),
			},
			engine_id="rawlsian",
		),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.values[_R_POSITION] == (0, 1)
	assert analysis.domain.values[_R_BEST_ALTERNATIVE] == (0, 1)
	assert analysis.domain.values[_R_LIBERTIES] == (False, True)
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}
	assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE


def test_research_presets_cover_the_finite_canonical_contracts() -> None:
	preset_engine_ids = {"kantian", "aristotelian", "buddhist", "nietzschean", "rawlsian"}
	for engine_id in DEFAULT_ENGINE_IDS:
		if engine_id in preset_engine_ids:
			preset = research_preset(engine_id)
			assert preset.engine_id == engine_id
			assert preset.strategy.value == "experimental_preset"
		else:
			with pytest.raises(KeyError, match="no research preset"):
				research_preset(engine_id)


def test_declaration_for_the_wrong_engine_is_invalid() -> None:
	declaration = _declaration({_R_POSITION: (0,)}, engine_id="rawlsian")
	with pytest.raises(InvalidAnalysisInput, match="rawlsian"):
		build_engine_analysis(
			_registration("kantian"),
			"case",
			_case(_contract("kantian"), "case", {}),
			declaration=declaration,
		)


def test_declaration_with_an_unknown_leaf_is_invalid() -> None:
	declaration = _declaration({"not.a.bound.leaf": (0,)})
	with pytest.raises(InvalidAnalysisInput, match="does not bind"):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case(_contract("rawlsian"), "case", {}),
			declaration=declaration,
		)


def test_declaration_with_a_wrong_typed_value_is_invalid() -> None:
	declaration = _declaration({_R_POSITION: (True,)})
	with pytest.raises(InvalidAnalysisInput) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case(_contract("rawlsian"), "case", {}),
			declaration=declaration,
		)
	assert _R_POSITION in str(info.value)


def test_declaration_rejects_an_integer_for_a_boolean_leaf() -> None:
	declaration = _declaration({_K_MAXIM_CONCEPTION: (1,)})
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("kantian"),
			"case",
			_case(_contract("kantian"), "case", {}),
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
	declaration = _declaration({_R_POSITION: (1.5,)})
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case(_contract("rawlsian"), "case", {}),
			declaration=declaration,
		)


def test_declaration_rejects_empty_values_and_non_tuple_values() -> None:
	with pytest.raises(InvalidDomainDeclaration):
		FiniteDomainDeclaration({_R_POSITION: ()})
	with pytest.raises(InvalidDomainDeclaration):
		FiniteDomainDeclaration({_R_POSITION: [0, 1]})  # type: ignore[dict-item]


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


def test_care_silence_about_a_cared_for_person_is_insufficient_information() -> None:
	# An affected relationship with no recorded impact for its cared-for person
	# is unknown, not a zero. The corrected Care verdict says so explicitly.
	case = _care_case(
		relationships=(RelationshipType.PARENT_CHILD,),
		individual_impact={},
	)
	analysis = build_engine_analysis(_registration("ethics_of_care"), "care", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	result = analysis.run_scan()
	assert result.witnessed == frozenset({"INSUFFICIENT_INFORMATION"})
	assert result.determination is Determination.UNCONDITIONAL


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


def test_engine_classifier_projects_the_canonical_verdict_name() -> None:
	# The adapter's public projection is the engine's own verdict member, not
	# the lossy GOOD/BAD/NEUTRAL core comparison.
	analysis = build_engine_analysis(
		_registration("kantian"),
		"case",
		_case(
			_contract("kantian"),
			"case",
			_exact_entries(
				_contract("kantian"),
				{_K_HUMANITY_MEANS: Assessment.exact(True)},
			),
		),
	)
	assert analysis.classifier is not None
	verdict = analysis.classifier.evaluate(
		{
			_K_MAXIM_CONCEPTION: False,
			_K_MAXIM_WILL: False,
			_K_OMISSION_CONCEPTION: False,
			_K_HUMANITY_MEANS: True,
			_K_HUMANITY_ENDS: True,
			_K_MOTIVE: KantianMotive.DUTY,
		}
	)
	assert verdict.ok is True
	assert verdict.value == KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name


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
		return (_U_UTILITY,)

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
			_registration("utilitarian"),
			"case",
			_case(_contract("utilitarian"), "case", {}),
			declaration=source,
			ledger=ledger,
		)
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert source.values_called == 0
	assert ledger.terminated


def test_zero_completions_budget_rejects_an_exact_value_before_freezing() -> None:
	case = _case(
		_contract("kantian"),
		"case",
		{_K_MAXIM_CONCEPTION: Assessment.exact(True)},
	)
	ledger = BudgetLedger(ResourceBudget(max_completions=0))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(_registration("kantian"), "case", case, ledger=ledger)
	assert ledger.used(BudgetPool.VALIDATIONS) == 0
	assert ledger.terminated


def test_declaration_validation_boundary_is_exact() -> None:
	# Measure the construction cost on a generous ledger, then check that the
	# last affordable validation succeeds and one fewer fails. The cost is
	# derived from the declaration and contract, not hard-coded.
	declaration = _declaration(
		{_R_POSITION: (0, 1, 2), _R_BEST_ALTERNATIVE: (0, 1, 2)},
		engine_id="rawlsian",
	)
	case = _rawlsian_case(Assessment.exact(0), Assessment.exact(0))
	measured = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		case,
		declaration=declaration,
	)
	assert measured.status is EngineAnalysisStatus.SUPPORTED
	required = measured.budget_usage.validations
	assert required > 0

	at_boundary = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		case,
		declaration=declaration,
		ledger=BudgetLedger(ResourceBudget(max_validations=required)),
	)
	assert at_boundary.status is EngineAnalysisStatus.SUPPORTED
	assert at_boundary.budget_usage.validations == required

	below_boundary = BudgetLedger(ResourceBudget(max_validations=required - 1))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			case,
			declaration=declaration,
			ledger=below_boundary,
		)
	assert below_boundary.terminated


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
		return (_R_POSITION,)

	def values_for(self, leaf: str) -> Iterator[object]:
		for value in range(100):
			self.yielded += 1
			yield value

	def size_for(self, leaf: str) -> Optional[int]:
		return None


def test_constrained_source_stops_at_the_completions_boundary() -> None:
	source = _CountingSource()
	case = _rawlsian_case(
		Assessment.constrained(ValueSet(tuple(range(100)))),
		Assessment.exact(0),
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
		return (_R_POSITION,)

	def values_for(self, leaf: str) -> Iterator[object]:
		self.factory_calls += 1
		return _PullCountingIterator(self._values, self)

	def size_for(self, leaf: str) -> Optional[int]:
		return self._size


def _rawlsian_without_position() -> AssessedCase:
	"""Boolean leaves exact and best alternative exact; position unresolved."""
	return _case(
		_contract("rawlsian"),
		"case",
		{
			_R_LIBERTIES: Assessment.exact(True),
			_R_OPPORTUNITY: Assessment.exact(True),
			_R_BEST_ALTERNATIVE: Assessment.exact(0),
		},
	)


def _rawlsian_absent_case() -> AssessedCase:
	"""Both integer leaves unresolved."""
	return _case(_contract("rawlsian"), "case", {})


def _rawlsian_position_case(position: Assessment) -> AssessedCase:
	"""Only the least-advantaged position is unresolved."""
	return _rawlsian_case(position, Assessment.exact(0))


def _rawlsian_exact_case(value: int) -> AssessedCase:
	return _rawlsian_case(Assessment.exact(value), Assessment.exact(0))


def _base_validation_charges(case: AssessedCase) -> int:
	"""Measure construction charges that precede a zero-value declaration.

	A zero-size declaration is invalid, but it is rejected after the other
	leaves resolve, so the retained usage is the pre-source charge.
	"""
	ledger = BudgetLedger(ResourceBudget(max_validations=10**6))
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			case,
			declaration=_PullCountingSource((), 0),
			ledger=ledger,
		)
	return ledger.used(BudgetPool.VALIDATIONS)


_UNRESOLVED_POSITION_BASE = _base_validation_charges(_rawlsian_without_position())


def test_known_source_cardinality_is_consumed_exactly() -> None:
	source = _PullCountingSource((0, 1, 2), 3)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		_rawlsian_without_position(),
		declaration=source,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert source.factory_calls == 1
	assert source.pull_attempts == 3


def test_unknown_source_charges_the_end_of_iteration_pull() -> None:
	source = _PullCountingSource((0, 1, 2), None)
	analysis = build_engine_analysis(
		_registration("rawlsian"),
		"case",
		_rawlsian_without_position(),
		declaration=source,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert source.factory_calls == 1
	assert source.pull_attempts == 4


def test_known_source_boundary_stops_before_the_next_pull() -> None:
	source = _PullCountingSource((0, 1, 2), 3)
	ledger = BudgetLedger(ResourceBudget(max_validations=_UNRESOLVED_POSITION_BASE + 4))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			registration=_registration("rawlsian"),
			action="case",
			case=_rawlsian_without_position(),
			declaration=source,
			ledger=ledger,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 2
	assert ledger.used(BudgetPool.VALIDATIONS) == _UNRESOLVED_POSITION_BASE + 4
	assert ledger.terminated


def test_unknown_source_boundary_requires_an_end_pull_charge() -> None:
	source = _PullCountingSource((0, 1, 2), None)
	ledger = BudgetLedger(ResourceBudget(max_validations=_UNRESOLVED_POSITION_BASE + 6))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			registration=_registration("rawlsian"),
			action="case",
			case=_rawlsian_without_position(),
			declaration=source,
			ledger=ledger,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 3
	assert ledger.used(BudgetPool.VALIDATIONS) == _UNRESOLVED_POSITION_BASE + 6


def test_unknown_source_end_pull_is_charged_at_the_next_boundary() -> None:
	source = _PullCountingSource((0, 1, 2), None)
	ledger = BudgetLedger(ResourceBudget(max_validations=_UNRESOLVED_POSITION_BASE + 7))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			registration=_registration("rawlsian"),
			action="case",
			case=_rawlsian_without_position(),
			declaration=source,
			ledger=ledger,
		)
	assert source.factory_calls == 1
	assert source.pull_attempts == 4
	assert ledger.used(BudgetPool.VALIDATIONS) == _UNRESOLVED_POSITION_BASE + 7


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
	source = _ExplodingSource()
	ledger = BudgetLedger(ResourceBudget(max_completions=10, max_validations=1_000))
	ledger.charge(BudgetPool.COMPLETIONS, 8)
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(
			registration=_registration("utilitarian"),
			action="case",
			case=_case(_contract("utilitarian"), "case", {}),
			declaration=source,
			ledger=ledger,
		)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert info.value.limit == 10
	assert info.value.used == 8
	assert ledger.used(BudgetPool.COMPLETIONS) == 8
	assert source.values_called == 0
	assert ledger.used(BudgetPool.VALIDATIONS) == 0


def test_remaining_completions_after_a_scan_are_not_charged_by_refusal() -> None:
	# The corrected Kantian contract has 96 finite completions. Analyzing it,
	# then attempting a second analysis with one fewer completion available,
	# refuses without charging the refused amount.
	finite_completions = 2**5 * len(KantianMotive)
	ledger = BudgetLedger(
		ResourceBudget(max_completions=finite_completions * 2 - 1, max_validations=1_000)
	)
	first = build_engine_analysis(
		_registration("kantian"), "case", _case(_contract("kantian"), "case", {}), ledger=ledger
	)
	assert first.status is EngineAnalysisStatus.SUPPORTED
	first_result = first.run_scan()
	assert first_result.budget_usage.completions == finite_completions
	with pytest.raises(BudgetExhausted) as info:
		build_engine_analysis(
			registration=_registration("kantian"),
			action="case",
			case=_case(_contract("kantian"), "case", {}),
			ledger=ledger,
		)
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert ledger.used(BudgetPool.COMPLETIONS) == finite_completions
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
	assert analysis.domain.values[_R_POSITION] == (1,)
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
	case = _rawlsian_case(Assessment.constrained(ValueSet((0,))), Assessment.exact(0))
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
	case = _rawlsian_case(
		Assessment.constrained(ValueSet((0, 0))),
		Assessment.exact(0),
	)
	with pytest.raises(InvalidAnalysisInput):
		build_engine_analysis(_registration("rawlsian"), "case", case)


def test_run_scan_defaults_to_the_construction_ledger() -> None:
	analysis = build_engine_analysis(
		_registration("kantian"), "case", _case(_contract("kantian"), "case", {})
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	before = analysis.current_budget_usage
	result = analysis.run_scan()
	assert result.budget_usage.validations > before.validations
	assert analysis.current_budget_usage == result.budget_usage


def test_terminated_retained_ledger_stops_run_scan() -> None:
	analysis = build_engine_analysis(
		_registration("kantian"), "case", _case(_contract("kantian"), "case", {})
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	with pytest.raises(BudgetExhausted):
		analysis.operation_ledger.charge(BudgetPool.COMPLETIONS, 10**9)
	with pytest.raises(BudgetExhausted) as info:
		analysis.run_scan()
	assert info.value.terminated is True


def test_exact_singleton_is_not_the_background_for_reason_removal() -> None:
	contract = _contract("kantian")
	complete = _case(
		contract,
		"complete",
		_exact_entries(
			contract,
			{
				_K_MAXIM_CONCEPTION: Assessment.exact(True),
				_K_HUMANITY_MEANS: Assessment.exact(False),
			},
		),
	)
	point = build_engine_analysis(
		_registration("kantian"), "complete", complete, bind_explanations=True
	)
	assert point.status is EngineAnalysisStatus.SUPPORTED
	point_result = point.run_scan()
	assert point_result.witnessed == frozenset(
		{KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.name}
	)
	assert point_result.determination is Determination.UNCONDITIONAL

	background = build_engine_analysis(
		_registration("kantian"), "background", _case(contract, "background", {})
	)
	assert background.status is EngineAnalysisStatus.SUPPORTED
	background_result = background.run_scan()
	assert background_result.witnessed != point_result.witnessed
	assert background_result.determination is Determination.NOT_DETERMINED
	# The background resolution keeps the full Boolean/enum domain, not the
	# exact point that constructed the analysis.
	resolution = resolve_background_domain(point, complete)
	assert resolution.status is BackgroundStatus.SUPPORTED
	assert resolution.domain is not None
	assert resolution.restricted_leaves == frozenset()
	assert resolution.domain.values[_K_MAXIM_CONCEPTION] == (False, True)


def test_contract_conflict_is_not_treated_as_unsupported() -> None:
	custom = replace(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings[0].definition, version="2")
	case = AssessedCase.from_entries(
		"custom",
		{RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings[0].definition.key: Assessment.exact(True)},
		definitions=(custom,),
	)
	with pytest.raises(PremiseContractConflict):
		build_engine_analysis(_registration("rawlsian"), "custom", case)


def test_contract_without_a_premise_view_is_unsupported() -> None:
	canonical = _contract("kantian")
	contract = EngineContract(
		engine_id="legacy_kantian_analysis",
		display_name="Legacy Kantian Analysis",
		version="1",
		verdict_type=KantianMoralVerdict,
		premise_type=None,
		bindings=canonical.bindings,
	)
	registration = EngineRegistration(
		contract=contract,
		implementation_id="tests:LegacyKantianAnalysis",
		engine_factory=CorrectedKantianEngine,
		canonical=False,
	)
	analysis = build_engine_analysis(registration, "case", _case(_contract("kantian"), "case", {}))
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.remedy is not None and "premise_type" in analysis.remedy
	assert analysis.domain is None


def test_a_finite_definition_value_set_supplies_the_contract_domain() -> None:
	# Replace both integer domains with explicit finite definition value sets.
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
		engine_id="rawlsian_restricted_analysis",
		display_name="Rawlsian Restricted Analysis",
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
		"tests:RestrictedRawlsianAnalysis",
		_RestrictedRawlsian,
		canonical=False,
	)
	case = AssessedCase.from_entries(
		"restricted",
		{},
		definitions=tuple(binding.definition for binding in contract.bindings),
	)
	analysis = build_engine_analysis(registration, "restricted", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	for definition in restricted:
		assert analysis.domain.values[definition.key] == (0, 1)
	assert analysis.constraint is not None
	assert dict(analysis.constraint.allowed) == {}
	result = analysis.run_scan()
	assert result.evaluations == 2**5
	assert result.witnessed == frozenset(
		{
			RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE.name,
			RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES.name,
			RawlsianInstitutionalVerdict.VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES.name,
			RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY.name,
			RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE.name,
		}
	)
	assert result.determination is Determination.NOT_DETERMINED


def test_duplicate_declared_value_is_rejected_during_resolution() -> None:
	declaration = _declaration({_R_POSITION: (0, 0)})
	with pytest.raises(InvalidAnalysisInput) as info:
		build_engine_analysis(
			_registration("rawlsian"),
			"case",
			_case(_contract("rawlsian"), "case", {}),
			declaration=declaration,
		)
	assert "duplicate value" in str(info.value)


def test_exact_boolean_outside_a_declaration_is_unsupported() -> None:
	declaration = _declaration({_K_MAXIM_CONCEPTION: (False,)})
	case = _case(
		_contract("kantian"),
		"case",
		{_K_MAXIM_CONCEPTION: Assessment.exact(True)},
	)
	analysis = build_engine_analysis(
		_registration("kantian"), "case", case, declaration=declaration
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _K_MAXIM_CONCEPTION


def test_product_guard_across_leaves_stops_before_the_second_leaf() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=3))
	with pytest.raises(BudgetExhausted):
		build_engine_analysis(
			_registration("kantian"),
			"case",
			_case(_contract("kantian"), "case", {}),
			ledger=ledger,
		)
	# The first Boolean leaf costs two pulls and two candidate freezes; the
	# second leaf's known size would push the product over the cap.
	assert ledger.used(BudgetPool.VALIDATIONS) == 4
	assert ledger.terminated


@dataclass(frozen=True)
class _FailingPremises:
	flag: bool


_FAILING_DEFINITION = PremiseDefinition(
	key="test.failure",
	title="Test failure trigger",
	description="A test-only premise.",
	semantics="A test-only premise whose engine always raises.",
	semantics_id="test.failure.v1",
	owner="test",
	value_type=BooleanType(),
	domain_note="True or false.",
)
_FAILING_CONTRACT = EngineContract(
	engine_id="failing_analysis_test",
	display_name="Failing Analysis Test",
	version="1",
	verdict_type=KantianMoralVerdict,
	premise_type=_FailingPremises,
	bindings=(PremiseBinding(_FAILING_DEFINITION, "flag", "The test-only trigger."),),
)


class _FailingEngine(MoralEngine[_FailingPremises, KantianMoralVerdict]):
	contract = _FAILING_CONTRACT

	def evaluate_case(self, action: str, premises: _FailingPremises) -> KantianMoralVerdict:
		raise RuntimeError("deliberate test failure")


def test_engine_failure_is_recorded_and_never_counted_as_a_verdict() -> None:
	registration = EngineRegistration(
		_FAILING_CONTRACT,
		"tests:FailingAnalysisEngine",
		_FailingEngine,
		canonical=False,
	)
	case = AssessedCase.from_entries(
		"failure",
		{_FAILING_DEFINITION.key: Assessment.exact(True)},
		definitions=(_FAILING_DEFINITION,),
	)
	analysis = build_engine_analysis(registration, "failure", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	result = analysis.run_scan()
	assert result.witnessed == frozenset()
	assert result.failures.get("error") == 1
	assert result.successful == 0
	# The scan covered the declared domain, but a failure is not a verdict and
	# the determination is not claimed.
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert result.determination is Determination.NOT_DETERMINED
	assert result.upper_bound == frozenset()


def test_scan_exhaustion_claims_only_an_empirical_bound() -> None:
	analysis = build_engine_analysis(
		_registration("kantian"), "case", _case(_contract("kantian"), "case", {})
	)
	result = analysis.run_scan(budget=ResourceBudget(max_evaluations=3))
	assert result.status is ScanStatus.EXHAUSTED
	assert result.evaluations == 3
	assert result.claim_strength is ClaimStrength.EMPIRICAL
	assert result.upper_bound is None
	assert result.determination is Determination.UNKNOWN


def test_the_audited_symbolic_manifest_set_is_empty() -> None:
	# No canonical engine may acquire symbolic eligibility after the 0.8
	# corrections merely because a first-pass fragment once existed.
	for registration in default_engine_registrations():
		resolution = resolve_symbolic_eligibility(registration.contract.engine_id)
		assert resolution.status is ManifestStatus.UNSUPPORTED_ENGINE
		assert resolution.eligible is False
		assert resolution.eligibility is None
		assert resolution.manifest is None
		assert resolution.reason is not None
		assert "no audited symbolic fragment" in resolution.reason


def test_symbolic_proof_is_refused_without_an_audited_fragment() -> None:
	proof = prove_engine_threshold(
		"rawlsian",
		"institution",
		RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE.name,
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.proved is False
	assert proof.claim_strength is None
	assert proof.eligibility is None
	assert proof.unsupported is not None
	assert "no audited symbolic fragment" in proof.unsupported


def test_importing_morals_does_not_load_the_analysis_layer() -> None:
	code = (
		"import sys, morals; "
		"assert 'morals.computation' not in sys.modules; "
		"assert 'morals.adapters.engine_adapter' not in sys.modules; "
		"assert 'morals.adapters.declared_domains' not in sys.modules"
	)
	result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
	assert result.returncode == 0, result.stderr
