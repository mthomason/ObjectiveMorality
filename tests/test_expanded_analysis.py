# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Executable evidence that the 0.8 engines use the 0.7 analysis layer.

The first-pass engine tests show that each rule returns its declared verdicts.
This module shows something different: the real rules participate in the finite
analysis, relevance, reason, selected-profile, domain-honesty, and claim-scope
machinery without a handwritten research preset. Every registration used here is
built from the exported contract and engine class, so the evidence does not
depend on which registry currently lists the engine.

The tests deliberately do not add a symbolic manifest for a new engine. An
engine without an audited fragment must be refused honestly, and a finite claim
must stay a finite claim.
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping, Sequence
from typing import Optional

import pytest

from morals import (
	BUDDHIST_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
	ETHICS_OF_CARE_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	STOIC_CONTRACT,
	AssessedCase,
	Assessment,
	BooleanType,
	BuddhistActIntention,
	BuddhistEngine,
	BuddhistIntention,
	BuddhistMentalRoot,
	BuddhistMoralValue,
	BuddhistPreceptRelation,
	CorrectedKantianEngine,
	EngineContract,
	EngineRegistration,
	EnumType,
	EthicsOfCareEngine,
	IntegerType,
	KantianMoralVerdict,
	KantianMotive,
	ListType,
	MappingType,
	MoralEngineRunner,
	MoralValue,
	PremiseDefinition,
	RawlsianJusticeAsFairnessEngine,
	StoicEngine,
	StoicValueJudgment,
	TextType,
	ValueSet,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration, research_preset
from morals.adapters.engine_adapter import (
	EngineAnalysisNotSupported,
	EngineAnalysisStatus,
	build_engine_analysis,
	prove_engine_threshold,
	resolve_symbolic_eligibility,
)
from morals.adapters.profile import (
	ProfileAnalysis,
	ProfileAnalysisStatus,
	build_profile_analysis,
)
from morals.adapters.sufficiency import analyze_sufficiency
from morals.adapters.sufficiency_document import build_sufficiency_document
from morals.adapters.symbolic_manifest import ManifestStatus
from morals.computation import (
	BudgetLedger,
	ClaimStrength,
	Determination,
	DomainStrategy,
	ProfileComponentStatus,
	ProfileStatus,
	ProofStatus,
	RelevanceStatus,
	ResourceBudget,
	ScanStatus,
)

_BUDDHIST_REGISTRATION = EngineRegistration(
	BUDDHIST_CONTRACT,
	"morals.philosophy.traditions.buddhist:BuddhistEngine",
	BuddhistEngine,
)
_STOIC_REGISTRATION = EngineRegistration(
	STOIC_CONTRACT,
	"morals.philosophy.traditions.stoic:StoicEngine",
	StoicEngine,
)
_CORRECTED_KANTIAN_REGISTRATION = EngineRegistration(
	CORRECTED_KANTIAN_CONTRACT,
	"morals.philosophy.traditions.kantian:CorrectedKantianEngine",
	CorrectedKantianEngine,
)
_RAWLSIAN_REGISTRATION = EngineRegistration(
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	"morals.philosophy.traditions.rawlsian:RawlsianJusticeAsFairnessEngine",
	RawlsianJusticeAsFairnessEngine,
)
_CARE_REGISTRATION = EngineRegistration(
	ETHICS_OF_CARE_CONTRACT,
	"morals.philosophy.traditions.ethics_of_care:EthicsOfCareEngine",
	EthicsOfCareEngine,
)


def _definitions_for(
	registrations: Sequence[EngineRegistration],
) -> tuple[PremiseDefinition, ...]:
	"""Return the deduplicated premise definitions of a selected profile."""
	definitions: list[PremiseDefinition] = []
	seen: set[str] = set()
	for registration in registrations:
		for binding in registration.contract.bindings:
			key = binding.definition.key
			if key in seen:
				continue
			seen.add(key)
			definitions.append(binding.definition)
	return tuple(definitions)


def _case_for(
	label: str,
	entries: Mapping[str, Assessment],
	registrations: Sequence[EngineRegistration],
) -> AssessedCase:
	return AssessedCase.from_entries(label, entries, _definitions_for(registrations))


def _exact_value(definition: PremiseDefinition) -> object:
	"""Return one valid exact value for a definition, for test setup only."""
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


def _exact_entries_for(contract: EngineContract) -> dict[str, Assessment]:
	"""Return one valid exact assessment for every premise of a contract."""
	entries: dict[str, Assessment] = {}
	for binding in contract.bindings:
		entries[binding.definition.key] = Assessment.exact(_exact_value(binding.definition))
	return entries


def _entries_before(contract: EngineContract, target_leaf: str) -> dict[str, Assessment]:
	"""Return exact defaults for every binding before ``target_leaf``."""
	entries: dict[str, Assessment] = {}
	for binding in contract.bindings:
		if binding.definition.key == target_leaf:
			return entries
		entries[binding.definition.key] = Assessment.exact(_exact_value(binding.definition))
	raise AssertionError(f"{target_leaf!r} is not bound by {contract.engine_id!r}")


def _definitions_of_type(
	contract: EngineContract, value_type_class: type
) -> tuple[PremiseDefinition, ...]:
	return tuple(
		binding.definition
		for binding in contract.bindings
		if isinstance(binding.definition.value_type, value_type_class)
	)


def _first_definition_of_type(
	contract: EngineContract, value_type_class: type
) -> Optional[PremiseDefinition]:
	definitions = _definitions_of_type(contract, value_type_class)
	if not definitions:
		return None
	return definitions[0]


def _buddhist_exact_entries() -> dict[str, Assessment]:
	return {
		"buddhist.intention": Assessment.exact(BuddhistIntention.NON_HARMFUL),
		"buddhist.act_intention": Assessment.exact(BuddhistActIntention.NO_HARM),
		"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.NONE),
		"buddhist.likely_harm": Assessment.exact(False),
		"buddhist.precept_relation": Assessment.exact(BuddhistPreceptRelation.OBSERVED),
	}


def _kantian_partial_entries() -> dict[str, Assessment]:
	return {
		"kantian.maxim_fails_conception": Assessment.exact(False),
		"kantian.omission_fails_conception": Assessment.exact(False),
		"kantian.humanity_used_merely_as_means": Assessment.exact(False),
		"kantian.humanity_end_adopted": Assessment.exact(True),
	}


def _care_targets() -> tuple[tuple[PremiseDefinition, str], ...]:
	"""Return one Care leaf per non-finite value type, with its type word."""
	targets: list[tuple[PremiseDefinition, str]] = []
	for value_type_class, type_word in (
		(ListType, "list"),
		(MappingType, "mapping"),
	):
		definition = _first_definition_of_type(ETHICS_OF_CARE_CONTRACT, value_type_class)
		if definition is not None:
			targets.append((definition, type_word))
	return tuple(targets)


_CARE_TARGETS = _care_targets()


def _programmatic_document_keys(document: object) -> set[str]:
	"""Collect every dictionary key in a JSON-like document."""
	keys: set[str] = set()
	if isinstance(document, Mapping):
		for key, value in document.items():
			if isinstance(key, str):
				keys.add(key)
			keys.update(_programmatic_document_keys(value))
	elif isinstance(document, list):
		for item in document:
			keys.update(_programmatic_document_keys(item))
	return keys


def test_buddhist_exact_assessment_scans_and_produces_reasons() -> None:
	case = _case_for(
		"buddhist exact",
		_buddhist_exact_entries(),
		(_BUDDHIST_REGISTRATION,),
	)
	analysis = build_engine_analysis(
		_BUDDHIST_REGISTRATION,
		"returned a lost wallet",
		case,
	)
	assert _BUDDHIST_REGISTRATION.canonical is True
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.contract is BUDDHIST_CONTRACT
	assert analysis.domain is not None
	assert analysis.constraint is not None
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN

	scan = analysis.run_scan()
	assert scan.status is ScanStatus.EXHAUSTIVE
	assert scan.total_completions == 1
	assert scan.determination is Determination.UNCONDITIONAL
	assert scan.witnessed == frozenset({BuddhistMoralValue.SKILLFUL.name})

	relevance = analysis.run_relevance()
	assert relevance.complete is True
	assert relevance.unresolved_leaves == ()

	runner = MoralEngineRunner(
		registrations=(_BUDDHIST_REGISTRATION,),
		select=[BUDDHIST_CONTRACT.engine_id],
	)
	result = analyze_sufficiency(
		"returned a lost wallet",
		case,
		runner=runner,
		include_reasons=True,
	)
	record = result.engines[0]
	assert result.strictly_determined is True
	assert record.reason_target == BuddhistMoralValue.SKILLFUL.name
	assert record.reasons
	for family in record.reasons:
		assert family.target == BuddhistMoralValue.SKILLFUL.name


def test_buddhist_absent_boolean_and_enum_domains_enumerate_without_a_preset() -> None:
	case = _case_for(
		"buddhist partial",
		{
			"buddhist.intention": Assessment.exact(BuddhistIntention.NON_HARMFUL),
			"buddhist.act_intention": Assessment.exact(BuddhistActIntention.FORESEEN_SIDE_EFFECT),
			"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.NONE),
		},
		(_BUDDHIST_REGISTRATION,),
	)
	analysis = build_engine_analysis(_BUDDHIST_REGISTRATION, "returned a lost wallet", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	assert "preset" not in analysis.domain.note.lower()
	assert analysis.domain.values["buddhist.likely_harm"] == (False, True)
	assert analysis.domain.values["buddhist.precept_relation"] == tuple(BuddhistPreceptRelation)

	scan = analysis.run_scan()
	assert scan.status is ScanStatus.EXHAUSTIVE
	assert scan.total_completions == 6
	assert scan.determination is Determination.NOT_DETERMINED
	assert scan.witnessed == frozenset(
		{BuddhistMoralValue.SKILLFUL.name, BuddhistMoralValue.MIXED.name}
	)

	relevance = analysis.run_relevance()
	assert relevance.complete is True
	assert relevance.per_leaf["buddhist.likely_harm"].status is RelevanceStatus.RELEVANT
	assert relevance.per_leaf["buddhist.precept_relation"].status is RelevanceStatus.RELEVANT


def test_corrected_kantian_finite_analysis_and_public_projection() -> None:
	case = _case_for(
		"kantian partial",
		_kantian_partial_entries(),
		(_CORRECTED_KANTIAN_REGISTRATION,),
	)
	analysis = build_engine_analysis(
		_CORRECTED_KANTIAN_REGISTRATION,
		"made a promise",
		case,
	)
	assert _CORRECTED_KANTIAN_REGISTRATION.canonical is True
	assert analysis.contract is CORRECTED_KANTIAN_CONTRACT
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	assert analysis.domain.values["kantian.maxim_fails_will"] == (False, True)
	assert analysis.domain.values["kantian.motive"] == tuple(KantianMotive)

	scan = analysis.run_scan()
	assert scan.status is ScanStatus.EXHAUSTIVE
	assert scan.total_completions == 6
	assert scan.determination is Determination.NOT_DETERMINED
	assert scan.witnessed == frozenset(
		{
			"IMPERMISSIBLE_IMPERFECT_DUTY",
			"PERMISSIBLE_FROM_DUTY",
			"PERMISSIBLE_FROM_INCLINATION",
		}
	)

	relevance = analysis.run_relevance()
	assert relevance.complete is True
	assert relevance.per_leaf["kantian.maxim_fails_will"].status is RelevanceStatus.RELEVANT
	assert relevance.per_leaf["kantian.motive"].status is RelevanceStatus.RELEVANT

	runner = MoralEngineRunner(
		registrations=(_CORRECTED_KANTIAN_REGISTRATION,),
		select=[CORRECTED_KANTIAN_CONTRACT.engine_id],
	)
	result = analyze_sufficiency("made a promise", case, runner=runner)
	projection = result.engines[0].finite_analysis
	assert projection.status is EngineAnalysisStatus.SUPPORTED
	assert projection.contract is CORRECTED_KANTIAN_CONTRACT
	assert projection.domain is not None
	assert projection.constraint is not None
	assert analysis.constraint is not None
	assert projection.domain.values == analysis.domain.values
	assert dict(projection.constraint.allowed) == dict(analysis.constraint.allowed)
	assert not hasattr(projection, "classifier")
	assert not hasattr(projection, "run_scan")

	document = build_sufficiency_document(result)
	assert document["engines"][0]["possible_verdicts"]["witnessed"] == [
		"IMPERMISSIBLE_IMPERFECT_DUTY",
		"PERMISSIBLE_FROM_DUTY",
		"PERMISSIBLE_FROM_INCLINATION",
	]
	assert KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION.to_core() is MoralValue.NEUTRAL
	assert KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY.to_core() is MoralValue.BAD


def _mixed_registrations() -> tuple[EngineRegistration, ...]:
	return (_BUDDHIST_REGISTRATION, _STOIC_REGISTRATION, _RAWLSIAN_REGISTRATION)


def _mixed_supported_entries() -> dict[str, Assessment]:
	"""Exact Rawlsian institutional facts plus partial Buddhist and Stoic facts."""
	entries: dict[str, Assessment] = {
		"buddhist.intention": Assessment.exact(BuddhistIntention.NON_HARMFUL),
		"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.NONE),
		"stoic.action_within_control": Assessment.exact(True),
		"stoic.value_judgment": Assessment.exact(StoicValueJudgment.CORRECT),
	}
	rawlsian_entries = _exact_entries_for(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT)
	for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings:
		key = binding.definition.key
		if isinstance(binding.definition.value_type, BooleanType):
			rawlsian_entries[key] = Assessment.exact(True)
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	if integer_definitions:
		rawlsian_entries[integer_definitions[0].key] = Assessment.exact(5)
	if len(integer_definitions) > 1:
		rawlsian_entries[integer_definitions[1].key] = Assessment.exact(3)
	entries.update(rawlsian_entries)
	return entries


def test_mixed_profile_uses_one_common_finite_domain_without_narrowing() -> None:
	registrations = _mixed_registrations()
	case = _case_for("mixed profile", _mixed_supported_entries(), registrations)
	profile_analysis = build_profile_analysis(registrations, "assessed policy", case)
	assert profile_analysis.status is ProfileAnalysisStatus.SUPPORTED
	assert profile_analysis.common_domain is not None
	assert profile_analysis.common_constraint is not None
	assert profile_analysis.common_domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	assert "preset" not in profile_analysis.common_domain.note.lower()
	assert profile_analysis.common_domain.values["buddhist.likely_harm"] == (False, True)
	assert profile_analysis.common_domain.values["stoic.reservation"] == (False, True)

	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert integer_definitions
	for definition in integer_definitions:
		values = profile_analysis.common_domain.values[definition.key]
		assert len(values) == 1
		assert type(values[0]) is int

	for analysis in profile_analysis.analyses:
		assert analysis.status is EngineAnalysisStatus.SUPPORTED

	report = profile_analysis.run()
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert report.common_domain is not None
	assert len(report.distinct_successful_vectors) >= 2
	assert report.unsupported_components == {}
	assert all(
		result.status is ProfileComponentStatus.SUPPORTED for result in report.component_results
	)
	assert "consensus" in report.note


def _profile_domain_vectors(
	profile_analysis: ProfileAnalysis,
) -> tuple[
	set[tuple[tuple[str, str], ...]], dict[tuple[tuple[str, str], ...], Mapping[str, object]]
]:
	"""Enumerate every jointly successful vector in the common finite domain.

	This is an independent oracle: it calls each component classifier directly
	over the common domain rather than reading the profile report's evidence.
	"""
	common_domain = profile_analysis.common_domain
	common_constraint = profile_analysis.common_constraint
	assert common_domain is not None
	assert common_constraint is not None
	allowed = [
		common_constraint.allowed.get(leaf, common_domain.values[leaf])
		for leaf in common_domain.leaves
	]
	vectors: set[tuple[tuple[str, str], ...]] = set()
	witnesses: dict[tuple[tuple[str, str], ...], Mapping[str, object]] = {}
	for combination in itertools.product(*allowed):
		assignment = dict(zip(common_domain.leaves, combination))
		vector: list[tuple[str, str]] = []
		for analysis in profile_analysis.analyses:
			classifier = analysis.classifier
			assert classifier is not None
			result = classifier.evaluate(assignment)
			if not result.ok:
				break
			assert result.value is not None
			vector.append((analysis.engine_id, result.value))
		else:
			frozen_vector = tuple(vector)
			vectors.add(frozen_vector)
			witnesses.setdefault(frozen_vector, assignment)
	return vectors, witnesses


def test_mixed_preset_profile_agrees_with_an_independent_joint_oracle() -> None:
	"""The profile claim is about jointly successful completions of its common domain."""
	registrations = (
		_CORRECTED_KANTIAN_REGISTRATION,
		_BUDDHIST_REGISTRATION,
		_RAWLSIAN_REGISTRATION,
	)
	entries: dict[str, Assessment] = {
		"kantian.maxim_fails_conception": Assessment.exact(False),
		"kantian.motive": Assessment.constrained(
			ValueSet((KantianMotive.DUTY, KantianMotive.INCLINATION))
		),
		"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.NONE),
		"buddhist.likely_harm": Assessment.exact(False),
		"buddhist.precept_relation": Assessment.exact(BuddhistPreceptRelation.OBSERVED),
	}
	case = _case_for("mixed preset profile", entries, registrations)
	declarations = {
		engine_id: research_preset(engine_id) for engine_id in ("kantian", "buddhist", "rawlsian")
	}
	ledger = BudgetLedger(ResourceBudget(max_candidates=10_000))
	profile_analysis = build_profile_analysis(
		registrations,
		"mixed preset profile",
		case,
		declarations=declarations,
		ledger=ledger,
	)
	assert profile_analysis.status is ProfileAnalysisStatus.SUPPORTED
	assert profile_analysis.common_domain is not None
	assert profile_analysis.common_domain.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	for analysis in profile_analysis.analyses:
		assert analysis.status is EngineAnalysisStatus.SUPPORTED
		assert analysis.domain is not None
		assert analysis.domain.strategy is DomainStrategy.EXPERIMENTAL_PRESET

	report = profile_analysis.run()
	oracle_vectors, _oracle_witnesses = _profile_domain_vectors(profile_analysis)
	report_vectors = set(report.distinct_successful_vectors)
	assert report_vectors <= oracle_vectors
	for witness in report.successful_witnesses:
		assert witness.vector in oracle_vectors
		reproduced: list[tuple[str, str]] = []
		for analysis in profile_analysis.analyses:
			classifier = analysis.classifier
			assert classifier is not None
			result = classifier.evaluate(witness.assignment)
			assert result.ok is True
			assert result.value is not None
			reproduced.append((analysis.engine_id, result.value))
		assert tuple(reproduced) == witness.vector

	if report.status is ProfileStatus.DETERMINED:
		assert oracle_vectors == {report.successful_vector}
	elif report.status is ProfileStatus.DETERMINED_CONDITIONAL:
		assert len(oracle_vectors) == 1
		assert oracle_vectors == report_vectors
	elif report.status is ProfileStatus.NOT_DETERMINED:
		assert len(oracle_vectors) >= 2
		assert len(report_vectors) >= 2
	elif report.status is ProfileStatus.NO_JOINT_SUCCESS:
		assert oracle_vectors == set()
	else:
		pytest.fail(f"unexpected profile status over a small exhaustive domain: {report.status}")


def _mixed_case_without_first_integer() -> AssessedCase:
	entries = _mixed_supported_entries()
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert integer_definitions
	del entries[integer_definitions[0].key]
	return _case_for("mixed without integer", entries, _mixed_registrations())


def test_mixed_profile_reports_an_unsupported_integer_leaf_honestly() -> None:
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert integer_definitions
	target = integer_definitions[0]
	profile_analysis = build_profile_analysis(
		_mixed_registrations(),
		"assessed policy",
		_mixed_case_without_first_integer(),
	)
	assert profile_analysis.status is ProfileAnalysisStatus.UNSUPPORTED
	assert profile_analysis.leaf == target.key
	assert profile_analysis.reason is not None
	assert "integer contract domain has no enumerated finite domain" in profile_analysis.reason
	assert profile_analysis.remedy is not None
	assert profile_analysis.common_domain is None
	assert profile_analysis.common_constraint is None

	analyses = {analysis.engine_id: analysis for analysis in profile_analysis.analyses}
	assert analyses[BUDDHIST_CONTRACT.engine_id].status is EngineAnalysisStatus.SUPPORTED
	assert analyses[STOIC_CONTRACT.engine_id].status is EngineAnalysisStatus.SUPPORTED
	rawlsian = analyses[RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.engine_id]
	assert rawlsian.status is EngineAnalysisStatus.UNSUPPORTED
	assert rawlsian.leaf == target.key

	report = profile_analysis.run()
	assert report.status is ProfileStatus.UNKNOWN
	assert "No common finite domain" in report.note
	assert "This is not a determination" in report.note
	assert RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.engine_id in report.unsupported_components
	for result in report.component_results:
		if result.engine_id != RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.engine_id:
			assert result.status is ProfileComponentStatus.NOT_EXAMINED


def _mixed_care_registrations() -> tuple[EngineRegistration, ...]:
	return (_BUDDHIST_REGISTRATION, _STOIC_REGISTRATION, _CARE_REGISTRATION)


def _mixed_care_case(target: PremiseDefinition) -> AssessedCase:
	registrations = _mixed_care_registrations()
	entries = _exact_entries_for(BUDDHIST_CONTRACT)
	entries.update(_exact_entries_for(STOIC_CONTRACT))
	entries.update(_entries_before(ETHICS_OF_CARE_CONTRACT, target.key))
	return _case_for(f"mixed care {target.key}", entries, registrations)


def test_care_contract_exposes_only_list_and_mapping_leaves() -> None:
	assert {word for _, word in _CARE_TARGETS} == {"list", "mapping"}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("definition", "type_word"),
	_CARE_TARGETS,
	ids=[definition.key for definition, _ in _CARE_TARGETS],
)
def test_mixed_profile_reports_unsupported_text_and_list_leaves_honestly(
	definition: PremiseDefinition,
	type_word: str,
) -> None:
	profile_analysis = build_profile_analysis(
		_mixed_care_registrations(),
		"care action",
		_mixed_care_case(definition),
	)
	assert profile_analysis.status is ProfileAnalysisStatus.UNSUPPORTED
	assert profile_analysis.leaf == definition.key
	assert profile_analysis.reason is not None
	assert f"{type_word} contract domain has no enumerated finite domain" in (
		profile_analysis.reason
	)
	assert profile_analysis.remedy is not None
	assert profile_analysis.common_domain is None
	assert profile_analysis.common_constraint is None

	report = profile_analysis.run()
	assert report.status is ProfileStatus.UNKNOWN
	assert ETHICS_OF_CARE_CONTRACT.engine_id in report.unsupported_components


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("definition", "type_word"),
	_CARE_TARGETS,
	ids=[definition.key for definition, _ in _CARE_TARGETS],
)
def test_non_finite_care_leaves_need_a_declaration_not_an_invented_slice(
	definition: PremiseDefinition,
	type_word: str,
) -> None:
	case = _case_for(
		f"care without {definition.key}",
		_entries_before(ETHICS_OF_CARE_CONTRACT, definition.key),
		(_CARE_REGISTRATION,),
	)
	analysis = build_engine_analysis(_CARE_REGISTRATION, "care action", case)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == definition.key
	assert analysis.reason is not None
	assert f"{type_word} contract domain has no enumerated finite domain" in analysis.reason
	assert analysis.remedy is not None
	assert analysis.domain is None
	assert analysis.constraint is None
	with pytest.raises(EngineAnalysisNotSupported):
		analysis.run_scan()
	# No 0.8 research preset is registered: the retired preset described the
	# first-pass keyword rule, not this contract.
	with pytest.raises(KeyError):
		research_preset(ETHICS_OF_CARE_CONTRACT.engine_id)
	assert analysis.domain is None


def test_corrected_rawlsian_integer_leaf_is_unsupported_without_a_declaration() -> None:
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert integer_definitions
	target = integer_definitions[0]
	entries = _exact_entries_for(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT)
	del entries[target.key]
	case = _case_for(
		"rawlsian without integer",
		entries,
		(_RAWLSIAN_REGISTRATION,),
	)
	analysis = build_engine_analysis(_RAWLSIAN_REGISTRATION, "institution", case)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == target.key
	assert "integer contract domain has no enumerated finite domain" in (analysis.reason or "")
	assert analysis.domain is None
	assert analysis.constraint is None


def _rawlsian_declaration() -> FiniteDomainDeclaration:
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert len(integer_definitions) >= 2
	return FiniteDomainDeclaration(
		{
			integer_definitions[0].key: (0, 1, 2),
			integer_definitions[1].key: (0, 1, 2),
		},
		note="test declaration, not a research preset",
		engine_id=RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.engine_id,
	)


def _rawlsian_declared_case(
	*,
	first_integer: Optional[int] = None,
	second_integer: Optional[int] = None,
) -> AssessedCase:
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert len(integer_definitions) >= 2
	entries: dict[str, Assessment] = {}
	for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings:
		if isinstance(binding.definition.value_type, IntegerType):
			continue
		if isinstance(binding.definition.value_type, BooleanType):
			entries[binding.definition.key] = Assessment.exact(True)
		else:
			entries[binding.definition.key] = Assessment.exact(_exact_value(binding.definition))
	if first_integer is not None:
		entries[integer_definitions[0].key] = Assessment.exact(first_integer)
	if second_integer is not None:
		entries[integer_definitions[1].key] = Assessment.exact(second_integer)
	return _case_for(
		"rawlsian declared",
		entries,
		(_RAWLSIAN_REGISTRATION,),
	)


def test_explicit_finite_declaration_works_without_a_research_preset() -> None:
	analysis = build_engine_analysis(
		_RAWLSIAN_REGISTRATION,
		"institution",
		_rawlsian_declared_case(),
		declaration=_rawlsian_declaration(),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE
	assert "Experimental research preset" not in analysis.domain.note

	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	for definition in integer_definitions[:2]:
		assert analysis.domain.values[definition.key] == (0, 1, 2)

	scan = analysis.run_scan()
	assert scan.status is ScanStatus.EXHAUSTIVE
	assert scan.total_completions == 9
	assert len(scan.witnessed) >= 2


def _wide_rawlsian_declaration() -> FiniteDomainDeclaration:
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert len(integer_definitions) >= 2
	return FiniteDomainDeclaration(
		{
			integer_definitions[0].key: (0, 1, 2, 3),
			integer_definitions[1].key: (0, 1, 2),
		},
		note="explicit test declaration",
		engine_id=RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.engine_id,
	)


def test_a_constraint_inside_a_declaration_does_not_narrow_the_declared_domain() -> None:
	integer_definitions = _definitions_of_type(RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT, IntegerType)
	assert len(integer_definitions) >= 2
	entries: dict[str, Assessment] = {}
	for binding in RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.bindings:
		if isinstance(binding.definition.value_type, BooleanType):
			entries[binding.definition.key] = Assessment.exact(True)
	entries[integer_definitions[0].key] = Assessment.constrained(ValueSet((0, 1)))
	case = _case_for(
		"rawlsian constrained",
		entries,
		(_RAWLSIAN_REGISTRATION,),
	)
	analysis = build_engine_analysis(
		_RAWLSIAN_REGISTRATION,
		"institution",
		case,
		declaration=_wide_rawlsian_declaration(),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED
	assert analysis.domain is not None
	assert analysis.constraint is not None
	assert analysis.domain.values[integer_definitions[0].key] == (0, 1, 2, 3)
	assert analysis.domain.values[integer_definitions[1].key] == (0, 1, 2)
	assert analysis.constraint.allowed[integer_definitions[0].key] == (0, 1)
	scan = analysis.run_scan()
	assert scan.total_completions == 6
	assert len(scan.witnessed) >= 2


def test_exact_value_outside_a_declaration_is_refused_not_narrowed() -> None:
	analysis = build_engine_analysis(
		_RAWLSIAN_REGISTRATION,
		"institution",
		_rawlsian_declared_case(first_integer=5),
		declaration=_rawlsian_declaration(),
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.reason is not None
	assert "exact value is outside the declared finite domain" in analysis.reason
	assert analysis.remedy is not None
	assert analysis.domain is None
	assert analysis.constraint is None
	with pytest.raises(EngineAnalysisNotSupported):
		analysis.run_scan()


def test_new_engines_are_refused_honestly_for_symbolic_proofs() -> None:
	for engine_id in (
		BUDDHIST_CONTRACT.engine_id,
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.engine_id,
	):
		resolution = resolve_symbolic_eligibility(engine_id)
		assert resolution.status is ManifestStatus.UNSUPPORTED_ENGINE
		assert resolution.eligible is False
		assert resolution.eligibility is None
		assert resolution.reason is not None
		assert "no audited symbolic fragment" in resolution.reason
		assert resolution.remedy is not None

	proof = prove_engine_threshold(
		BUDDHIST_CONTRACT.engine_id,
		"returned a lost wallet",
		BuddhistMoralValue.SKILLFUL.name,
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.complete is False
	assert proof.eligibility is None
	assert proof.unsupported is not None
	assert proof.remedy is not None
	assert proof.claim_strength is not ClaimStrength.MATHEMATICAL


def test_comparison_projection_is_not_reported_as_the_complete_judgment() -> None:
	entries = _buddhist_exact_entries()
	entries["buddhist.act_intention"] = Assessment.exact(BuddhistActIntention.FORESEEN_SIDE_EFFECT)
	entries["buddhist.likely_harm"] = Assessment.exact(True)
	entries["buddhist.precept_relation"] = Assessment.exact(BuddhistPreceptRelation.BROKEN)
	case = _case_for("buddhist mixed", entries, (_BUDDHIST_REGISTRATION,))
	runner = MoralEngineRunner(
		registrations=(_BUDDHIST_REGISTRATION,),
		select=[BUDDHIST_CONTRACT.engine_id],
	)
	result = analyze_sufficiency(
		"returned a lost wallet",
		case,
		runner=runner,
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.scan is not None
	assert record.scan.witnessed == frozenset({BuddhistMoralValue.MIXED.name})
	assert record.scan.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert BuddhistMoralValue.MIXED.to_core() is MoralValue.NEUTRAL

	document = build_sufficiency_document(result)
	engine_document = document["engines"][0]
	assert engine_document["possible_verdicts"]["witnessed"] == [BuddhistMoralValue.MIXED.name]
	assert "NEUTRAL" not in engine_document["possible_verdicts"]["witnessed"]
	assert engine_document["claim_strength_scope"] == "finite_scan"
	assert engine_document["determination"] == "unconditional"
	assert "core" not in _programmatic_document_keys(document)
	assert document["strict_determination"]["scope"] == "per_engine_determinate_moral_judgment"
	assert (
		document["strict_determination"]["computational_scope"]
		== "per_engine_unconditional_determination"
	)
	assert "selected-profile consensus" in document["strict_determination"]["note"]
	assert any("exact only over the declared finite domain" in note for note in document["notes"])
	assert any(
		"not evidence that a moral verdict is supported" in note for note in document["notes"]
	)
