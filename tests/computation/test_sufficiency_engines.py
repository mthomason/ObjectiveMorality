# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Differential tests: finite analysis agrees with the canonical 0.8 engines.

The canonical 0.8 contracts read typed premise views, not the retired v1
``MoralContext``. These tests therefore never build a context: they construct an
``AssessedCase`` from explicit entries, resolve a finite ``EngineAnalysis``, and
compare every completion the scan evaluates with a direct ``evaluate_case`` call
on the authoritative engine.

The canonical contracts with genuinely finite domains are the Kantian booleans
and motive enum, the Aristotelian booleans and enums, the Nietzschean
indicators, and the Buddhist enums and boolean. The Rawlsian contract has two
booleans and two integers; its integer leaves are finite only through an
explicit declaration, and an absent integer premise is reported UNSUPPORTED
rather than silently sliced. Synthetic minimal engines cover a mixed
finite/non-finite contract and the partial-function failures that the canonical
engines do not raise.

Every exhaustive scan here checks the exact witnessed and upper-bound sets, the
successful and failure counts, and the determination status. A failure is never
counted as a verdict, and a unique verdict accompanied by failures is reported
as conditional on success only.
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping
from dataclasses import dataclass
from enum import auto
from types import MappingProxyType
from typing import Any, cast

import pytest

from morals import (
	AssessedCase,
	Assessment,
	BooleanType,
	BuddhistMentalRoot,
	BuddhistMoralValue,
	CapabilitiesMoralValue,
	CapabilityStatus,
	CareMoralValue,
	CentralCapability,
	DecisionStatus,
	EngineContract,
	EngineDecision,
	EngineRegistration,
	FiniteDomainDeclaration,
	ImpactSubject,
	IntegerType,
	KantianMoralVerdict,
	KantianMotive,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
	RawlsianInstitutionalVerdict,
	RelationshipImpact,
	RelationshipType,
	TextType,
	ValueSet,
	default_engine_registrations,
	research_preset,
)
from morals.adapters.declared_domains import RESEARCH_PRESET_VERSION
from morals.adapters.engine_adapter import (
	EngineAnalysis,
	EngineAnalysisStatus,
	build_engine_analysis,
)
from morals.adapters.sufficiency import EngineSufficiency, analyze_sufficiency
from morals.computation import (
	BudgetLedger,
	ClaimStrength,
	Determination,
	DomainStrategy,
	EvaluationStatus,
	Relevance,
	RelevanceStatus,
	ResourceBudget,
	Scan,
	ScanStatus,
	SufficiencyKind,
	Verdict,
	value_key,
)

_RAWLSIAN_LEAST = "rawlsian.least_advantaged_position"
_RAWLSIAN_BEST = "rawlsian.best_alternative_least_advantaged_position"

_KANTIAN_VERDICTS = frozenset(
	{
		"IMPERMISSIBLE_PERFECT_DUTY",
		"IMPERMISSIBLE_IMPERFECT_DUTY",
		"OBLIGATORY_FROM_DUTY",
		"OBLIGATORY_WITHOUT_MORAL_WORTH",
		"PERMISSIBLE_FROM_DUTY",
		"PERMISSIBLE_FROM_INCLINATION",
	}
)
_ARISTOTELIAN_VERDICTS = frozenset(
	{"VIRTUOUS", "CONTINENT", "INCONTINENT", "VICIOUS", "NOT_ASSESSED"}
)
_NIETZSCHEAN_VERDICTS = frozenset(
	{"NOBLE_VALUATION", "SLAVE_VALUATION", "MIXED_VALUATION", "UNDIAGNOSED"}
)
_BUDDHIST_VERDICTS = frozenset({"SKILLFUL", "MIXED", "UNSKILLFUL", "UNDETERMINED"})
_RAWLSIAN_VERDICTS = frozenset(
	{
		"JUST_BASIC_STRUCTURE",
		"VIOLATES_EQUAL_BASIC_LIBERTIES",
		"VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES",
		"VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY",
		"VIOLATES_DIFFERENCE_PRINCIPLE",
	}
)


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _empty_case(registration: EngineRegistration, label: str) -> AssessedCase:
	"""Return a case that supplies no exact values for the contract's premises."""
	return AssessedCase.from_entries(label, {}, registration.contract.may_read)


def _premise_view(contract: EngineContract, assignment: Mapping[str, object]) -> object:
	"""Build the contract's typed premise view in binding order."""
	fields: dict[str, object] = {}
	for binding in contract.bindings:
		fields[binding.field_name] = assignment[binding.definition.key]
	premise_type = contract.premise_type
	assert premise_type is not None
	return premise_type(**fields)


def _direct_verdict(
	contract: EngineContract,
	engine: MoralEngine[Any, Any],
	action: str,
	assignment: Mapping[str, object],
) -> PhilosophicalMoralValue:
	"""Call the authoritative engine with the typed view, not a context."""
	return cast(
		PhilosophicalMoralValue,
		engine.evaluate_case(action, _premise_view(contract, assignment)),
	)


def _scan_leaves(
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


def _assert_exhaustive_agreement(
	analysis: EngineAnalysis,
	engine: MoralEngine[Any, Any],
	expected_witnessed: frozenset[str],
) -> Scan:
	"""Check the differential property and the scan's exact record."""
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.classifier is not None
	leaves, per_leaf = _scan_leaves(analysis)

	total = 1
	for values in per_leaf:
		total *= len(values)

	classifier = analysis.classifier
	direct_verdicts: set[str] = set()
	for combination in itertools.product(*per_leaf):
		assignment = MappingProxyType(dict(zip(leaves, combination)))
		direct = _direct_verdict(analysis.contract, engine, analysis.action, assignment)
		assert classifier.evaluate(assignment) == Verdict.verdict(direct.name)
		direct_verdicts.add(direct.name)

	result = analysis.run_scan()
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert result.total_completions == total
	assert result.evaluations == total
	assert result.successful == total
	assert result.failures == {}
	assert result.witnessed == frozenset(direct_verdicts)
	assert result.upper_bound == frozenset(direct_verdicts)
	assert frozenset(direct_verdicts) == expected_witnessed
	expected_determination = (
		Determination.UNCONDITIONAL
		if len(expected_witnessed) == 1
		else Determination.NOT_DETERMINED
	)
	assert result.determination is expected_determination
	return result


def _rawlsian_declaration() -> FiniteDomainDeclaration:
	return FiniteDomainDeclaration(
		{_RAWLSIAN_LEAST: (0, 1, 2), _RAWLSIAN_BEST: (0, 1, 2)},
		note="a finite institutional index slice declared by this test",
	)


def _domain_leaf_value_count(analysis: EngineAnalysis) -> int:
	assert analysis.domain is not None
	return sum(len(values) for values in analysis.domain.values.values())


def _domain_product(analysis: EngineAnalysis) -> int:
	assert analysis.domain is not None
	total = 1
	for values in analysis.domain.values.values():
		total *= len(values)
	return total


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("engine_id", "expected_total", "expected_witnessed"),
	(
		("kantian", 96, _KANTIAN_VERDICTS),
		("aristotelian", 240, _ARISTOTELIAN_VERDICTS),
		("nietzschean", 2916, _NIETZSCHEAN_VERDICTS),
		("buddhist", 576, _BUDDHIST_VERDICTS),
	),
)
def test_full_contract_domain_matches_direct_engine(
	engine_id: str,
	expected_total: int,
	expected_witnessed: frozenset[str],
) -> None:
	registration = _registration(engine_id)
	analysis = build_engine_analysis(
		registration,
		f"{engine_id}_domain",
		_empty_case(registration, f"{engine_id}_domain"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN

	result = _assert_exhaustive_agreement(
		analysis, registration.engine_factory(), expected_witnessed
	)
	assert result.total_completions == expected_total
	assert result.evaluations == expected_total
	assert result.successful == expected_total
	assert result.failures == {}


def test_rawlsian_declared_integer_domain_matches_direct() -> None:
	registration = _registration("rawlsian")
	analysis = build_engine_analysis(
		registration,
		"rawlsian_domain",
		_empty_case(registration, "rawlsian_domain"),
		declaration=_rawlsian_declaration(),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE
	assert analysis.domain.values["rawlsian.equal_basic_liberties"] == (False, True)
	assert analysis.domain.values[_RAWLSIAN_LEAST] == (0, 1, 2)
	assert analysis.domain.values[_RAWLSIAN_BEST] == (0, 1, 2)

	result = _assert_exhaustive_agreement(
		analysis, registration.engine_factory(), _RAWLSIAN_VERDICTS
	)
	assert result.total_completions == 72
	assert result.evaluations == 72
	assert result.successful == 72
	assert result.failures == {}


def test_rawlsian_declared_domain_can_be_unconditionally_determined() -> None:
	registration = _registration("rawlsian")
	case = AssessedCase.from_entries(
		"rawlsian_unconditional",
		{"rawlsian.equal_basic_liberties": Assessment.exact(False)},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(
		registration,
		"rawlsian_unconditional",
		case,
		declaration=_rawlsian_declaration(),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason

	result = _assert_exhaustive_agreement(
		analysis,
		registration.engine_factory(),
		frozenset({"VIOLATES_EQUAL_BASIC_LIBERTIES"}),
	)
	assert result.total_completions == 36
	assert result.evaluations == 36
	assert result.successful == 36
	assert result.failures == {}
	assert result.determination is Determination.UNCONDITIONAL
	assert result.sufficiency("VIOLATES_EQUAL_BASIC_LIBERTIES") is SufficiencyKind.UNCONDITIONAL


def test_absent_non_finite_leaf_is_unsupported_without_an_invented_slice() -> None:
	registration = _registration("rawlsian")
	analysis = build_engine_analysis(
		registration,
		"rawlsian_absent",
		_empty_case(registration, "rawlsian_absent"),
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _RAWLSIAN_LEAST
	assert analysis.domain is None
	assert analysis.constraint is None
	assert analysis.classifier is None
	assert analysis.reason is not None
	assert analysis.remedy is not None
	assert "integer contract domain has no enumerated finite domain" in analysis.reason
	assert "declare a finite integer domain" in analysis.remedy


def test_exact_value_outside_a_declaration_is_refused_not_narrowed() -> None:
	registration = _registration("rawlsian")
	case = AssessedCase.from_entries(
		"rawlsian_exact_outside",
		{_RAWLSIAN_LEAST: Assessment.exact(7)},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(
		registration,
		"rawlsian_exact_outside",
		case,
		declaration=_rawlsian_declaration(),
	)
	assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
	assert analysis.leaf == _RAWLSIAN_LEAST
	assert analysis.domain is None
	assert analysis.reason is not None
	assert "outside the declared finite domain" in analysis.reason


def test_an_exact_assessment_is_a_singleton_in_the_scan_domain() -> None:
	registration = _registration("kantian")
	case = AssessedCase.from_entries(
		"kantian_exact",
		{"kantian.motive": Assessment.exact(KantianMotive.DUTY)},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(registration, "kantian_exact", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["kantian.motive"] == (KantianMotive.DUTY,)

	expected_witnessed = frozenset(
		{
			"IMPERMISSIBLE_PERFECT_DUTY",
			"IMPERMISSIBLE_IMPERFECT_DUTY",
			"OBLIGATORY_FROM_DUTY",
			"PERMISSIBLE_FROM_DUTY",
		}
	)
	result = _assert_exhaustive_agreement(
		analysis, registration.engine_factory(), expected_witnessed
	)
	assert result.total_completions == 32
	assert result.evaluations == 32
	assert result.successful == 32
	assert result.failures == {}


class _MixedVerdict(PhilosophicalMoralValue):
	"""A two-valued verdict used only by the mixed-domain test."""

	ALPHA = auto()
	BETA = auto()

	def to_core(self) -> MoralValue:
		if self is _MixedVerdict.ALPHA:
			return MoralValue.GOOD
		return MoralValue.BAD

	def moral_quality(self) -> str:
		if self is _MixedVerdict.ALPHA:
			return "The synthetic rule selected alpha."
		return "The synthetic rule selected beta."


_MIXED_FLAG = PremiseDefinition(
	key="synthetic_mixed.flag",
	title="Synthetic flag",
	description="A finite boolean leaf used by the mixed-domain test.",
	semantics="True when the synthetic flag is set; the test does not interpret it.",
	semantics_id="synthetic_mixed.flag.v1",
	owner="synthetic_mixed",
	value_type=BooleanType(),
	domain_note="True or false.",
)

_MIXED_NOTE = PremiseDefinition(
	key="synthetic_mixed.note",
	title="Synthetic note",
	description="A text leaf with no production finite domain.",
	semantics="Any text; the test declares a finite slice explicitly.",
	semantics_id="synthetic_mixed.note.v1",
	owner="synthetic_mixed",
	value_type=TextType(),
	domain_note="Any text.",
)


@dataclass(frozen=True)
class _MixedPremises:
	"""The typed view the synthetic mixed-domain engine reads."""

	flag: bool
	note: str


_MIXED_CONTRACT = EngineContract(
	engine_id="synthetic_mixed",
	display_name="Synthetic Mixed",
	version="1",
	verdict_type=_MixedVerdict,
	premise_type=_MixedPremises,
	bindings=(
		PremiseBinding(_MIXED_FLAG, "flag", "The synthetic boolean flag."),
		PremiseBinding(_MIXED_NOTE, "note", "The synthetic text note."),
	),
)


class _MixedEngine(MoralEngine[_MixedPremises, _MixedVerdict]):
	"""A minimal engine whose contract mixes a finite and a non-finite leaf."""

	contract = _MIXED_CONTRACT

	def evaluate_case(self, action: str, premises: _MixedPremises) -> _MixedVerdict:
		if premises.flag and premises.note == "alpha":
			return _MixedVerdict.ALPHA
		return _MixedVerdict.BETA


def _mixed_registration() -> EngineRegistration:
	return EngineRegistration(
		_MIXED_CONTRACT,
		f"{__name__}:_MixedEngine",
		_MixedEngine,
	)


def test_mixed_contract_needs_a_declaration_for_the_non_finite_leaf() -> None:
	registration = _mixed_registration()
	absent = build_engine_analysis(
		registration,
		"mixed_absent",
		_empty_case(registration, "mixed_absent"),
	)
	assert absent.status is EngineAnalysisStatus.UNSUPPORTED
	assert absent.leaf == "synthetic_mixed.note"
	assert absent.domain is None
	assert absent.reason is not None
	assert "text contract domain has no enumerated finite domain" in absent.reason

	declaration = FiniteDomainDeclaration(
		{"synthetic_mixed.note": ("alpha", "beta")},
		note="a finite text slice declared by this test",
	)
	analysis = build_engine_analysis(
		registration,
		"mixed_declared",
		_empty_case(registration, "mixed_declared"),
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.EXPLICIT_FINITE
	# The boolean leaf keeps its contract domain; only the text leaf is declared.
	assert analysis.domain.values["synthetic_mixed.flag"] == (False, True)
	assert analysis.domain.values["synthetic_mixed.note"] == ("alpha", "beta")

	result = _assert_exhaustive_agreement(
		analysis,
		registration.engine_factory(),
		frozenset({"ALPHA", "BETA"}),
	)
	assert result.total_completions == 4
	assert result.evaluations == 4
	assert result.successful == 4
	assert result.failures == {}


class _FailureVerdict(PhilosophicalMoralValue):
	"""A verdict for the synthetic evaluation that completes normally."""

	COMPLETED = auto()

	def to_core(self) -> MoralValue:
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		return "The synthetic evaluation completed without an arithmetic failure."


_FAILURE_EXPONENT = PremiseDefinition(
	key="synthetic_failure.exponent",
	title="Synthetic exponent",
	description="An exponent whose declared values straddle the float overflow boundary.",
	semantics="Two is safe; four hundred overflows the synthetic float power.",
	semantics_id="synthetic_failure.exponent.v1",
	owner="synthetic_failure",
	value_type=IntegerType(),
	domain_note="The declared value set {2, 400}.",
	domain_constraint=ValueSet((2, 400)),
)

_FAILURE_EXPLODE = PremiseDefinition(
	key="synthetic_failure.explode",
	title="Synthetic failure switch",
	description="A boolean that makes the synthetic engine raise a recorded error.",
	semantics="True raises a ValueError inside the synthetic rule; false evaluates it.",
	semantics_id="synthetic_failure.explode.v1",
	owner="synthetic_failure",
	value_type=BooleanType(),
	domain_note="True or false.",
)


@dataclass(frozen=True)
class _FailurePremises:
	"""The typed view the synthetic partial-function engine reads."""

	exponent: int
	explode: bool


_FAILURE_CONTRACT = EngineContract(
	engine_id="synthetic_failure",
	display_name="Synthetic Failure",
	version="1",
	verdict_type=_FailureVerdict,
	premise_type=_FailurePremises,
	bindings=(
		PremiseBinding(_FAILURE_EXPONENT, "exponent", "The synthetic float exponent."),
		PremiseBinding(_FAILURE_EXPLODE, "explode", "The synthetic failure switch."),
	),
)


class _FailureEngine(MoralEngine[_FailurePremises, _FailureVerdict]):
	"""A minimal engine that raises on part of its otherwise finite domain."""

	contract = _FAILURE_CONTRACT

	def evaluate_case(self, action: str, premises: _FailurePremises) -> _FailureVerdict:
		if premises.explode:
			raise ValueError("the synthetic failure switch is set")
		power = 10.0**premises.exponent
		if power <= 0:
			raise ValueError("the synthetic power must be positive")
		return _FailureVerdict.COMPLETED


def _failure_registration() -> EngineRegistration:
	return EngineRegistration(
		_FAILURE_CONTRACT,
		f"{__name__}:_FailureEngine",
		_FailureEngine,
	)


def test_synthetic_failures_are_recorded_separately_from_verdicts() -> None:
	registration = _failure_registration()
	analysis = build_engine_analysis(
		registration,
		"failure_domain",
		_empty_case(registration, "failure_domain"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["synthetic_failure.exponent"] == (2, 400)
	assert analysis.domain.values["synthetic_failure.explode"] == (False, True)
	classifier = analysis.classifier
	assert classifier is not None

	safe = MappingProxyType({"synthetic_failure.exponent": 2, "synthetic_failure.explode": False})
	overflowing = MappingProxyType(
		{"synthetic_failure.exponent": 400, "synthetic_failure.explode": False}
	)
	exploding = MappingProxyType(
		{"synthetic_failure.exponent": 2, "synthetic_failure.explode": True}
	)
	assert classifier.evaluate(safe) == Verdict.verdict("COMPLETED")

	overflow = classifier.evaluate(overflowing)
	assert overflow.status is EvaluationStatus.FAILURE
	assert overflow.failure_kind == "overflow"
	assert overflow.value is None

	error = classifier.evaluate(exploding)
	assert error.status is EvaluationStatus.FAILURE
	assert error.failure_kind == "error"
	assert error.value is None

	engine = registration.engine_factory()
	with pytest.raises(OverflowError):
		_direct_verdict(analysis.contract, engine, analysis.action, overflowing)
	with pytest.raises(ValueError):
		_direct_verdict(analysis.contract, engine, analysis.action, exploding)

	result = analysis.run_scan()
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert result.total_completions == 4
	assert result.evaluations == 4
	assert result.successful == 1
	# The exploding branch raises before the power is computed, so both
	# exponent values record an error when the switch is set.
	assert result.failures == {"overflow": 1, "error": 2}
	assert result.witnessed == frozenset({"COMPLETED"})
	assert result.upper_bound == frozenset({"COMPLETED"})
	assert result.determination is Determination.CONDITIONAL_ON_SUCCESS
	assert result.sufficiency("COMPLETED") is SufficiencyKind.CONDITIONAL_ONLY
	assert result.sufficient_for("COMPLETED", require_unconditional=True) is False
	assert result.sufficient_for("COMPLETED", require_unconditional=False) is True


def test_a_domain_with_only_failures_is_not_determined() -> None:
	registration = _failure_registration()
	case = AssessedCase.from_entries(
		"failure_only",
		{
			"synthetic_failure.exponent": Assessment.exact(400),
			"synthetic_failure.explode": Assessment.exact(False),
		},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(registration, "failure_only", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason

	result = analysis.run_scan()
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.total_completions == 1
	assert result.evaluations == 1
	assert result.successful == 0
	assert result.failures == {"overflow": 1}
	assert result.witnessed == frozenset()
	assert result.upper_bound == frozenset()
	assert result.determination is Determination.NOT_DETERMINED
	assert result.sufficiency("COMPLETED") is SufficiencyKind.NOT_SUFFICIENT


def test_construction_and_scan_share_one_cumulative_ledger() -> None:
	registration = _registration("kantian")
	ledger = BudgetLedger()
	analysis = build_engine_analysis(
		registration,
		"kantian_ledger",
		_empty_case(registration, "kantian_ledger"),
		ledger=ledger,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	leaf_value_count = _domain_leaf_value_count(analysis)
	product = _domain_product(analysis)

	# Construction pulls each contract value, freezes the candidate, and freezes
	# the built domain: three validation units per scalar leaf value.
	assert analysis.budget_usage.validations == 3 * leaf_value_count
	assert analysis.budget_usage.completions == 0
	assert analysis.budget_usage.evaluations == 0

	result = analysis.run_scan()
	# The scan re-keys every domain value once, then evaluates every completion.
	assert result.budget_usage.validations == 4 * leaf_value_count
	assert result.budget_usage.completions == product
	assert result.budget_usage.evaluations == product
	assert ledger.usage() == result.budget_usage
	assert analysis.current_budget_usage == result.budget_usage


def test_an_explicit_budget_starts_a_separate_scan_operation() -> None:
	registration = _registration("kantian")
	analysis = build_engine_analysis(
		registration,
		"kantian_separate",
		_empty_case(registration, "kantian_separate"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	leaf_value_count = _domain_leaf_value_count(analysis)
	product = _domain_product(analysis)
	construction_usage = analysis.budget_usage
	assert construction_usage.validations == 3 * leaf_value_count

	result = analysis.run_scan(budget=ResourceBudget())
	# A fresh ledger deliberately excludes construction charges.
	assert result.budget_usage.validations == leaf_value_count
	assert result.budget_usage.completions == product
	assert result.budget_usage.evaluations == product
	assert analysis.current_budget_usage == construction_usage


_PRESET_SIZES = {
	"kantian": 96,
	"aristotelian": 240,
	"buddhist": 576,
	"nietzschean": 2916,
	"rawlsian": 72,
}


def _preset_analysis(engine_id: str) -> EngineAnalysis:
	registration = _registration(engine_id)
	return build_engine_analysis(
		registration,
		f"{engine_id}_research_preset",
		_empty_case(registration, f"{engine_id}_research_preset"),
		declaration=research_preset(engine_id),
	)


def _direct_witnessed(analysis: EngineAnalysis, engine: MoralEngine[Any, Any]) -> frozenset[str]:
	"""Return the verdicts direct execution witnesses over the scan domain."""
	assert analysis.classifier is not None
	leaves, per_leaf = _scan_leaves(analysis)
	verdicts: set[str] = set()
	for combination in itertools.product(*per_leaf):
		assignment = MappingProxyType(dict(zip(leaves, combination)))
		direct = _direct_verdict(analysis.contract, engine, analysis.action, assignment)
		verdicts.add(direct.name)
	return frozenset(verdicts)


def _assert_relevance_witness(
	record: object,
	analysis: EngineAnalysis,
) -> None:
	"""Check one reported relevance witness against the classifier itself."""
	assert isinstance(record, Relevance)
	assert record.witness is not None
	first, second = record.witness
	assert analysis.classifier is not None
	for leaf in analysis.classifier.leaves:
		if leaf == record.leaf:
			assert first[leaf] != second[leaf]
		else:
			assert first[leaf] == second[leaf]
	first_result = analysis.classifier.evaluate(first)
	second_result = analysis.classifier.evaluate(second)
	assert first_result.ok is True
	assert second_result.ok is True
	assert first_result.value is not None
	assert second_result.value is not None
	assert first_result.value != second_result.value
	assert record.verdicts == (first_result.value, second_result.value)


def _relevance_oracle_statuses(analysis: EngineAnalysis) -> dict[str, str]:
	"""Return exhaustive relevance statuses for the analysis's effective domain."""
	classifier = analysis.classifier
	constraint = analysis.constraint
	domain = analysis.domain
	assert classifier is not None
	assert constraint is not None
	assert domain is not None
	leaves = classifier.leaves
	allowed = {leaf: constraint.allowed.get(leaf, domain.values[leaf]) for leaf in leaves}
	fixed = {leaf: allowed[leaf][0] for leaf in leaves if len(allowed[leaf]) == 1}
	statuses: dict[str, str] = {}
	for target in leaves:
		if len(allowed[target]) == 1:
			continue
		others = tuple(leaf for leaf in leaves if leaf != target and len(allowed[leaf]) > 1)
		relevant = False
		for combination in itertools.product(*(allowed[leaf] for leaf in others)):
			base = dict(fixed)
			base.update(dict(zip(others, combination)))
			verdicts: set[str] = set()
			for value in allowed[target]:
				assignment = MappingProxyType({**base, target: value})
				result = classifier.evaluate(assignment)
				if result.ok:
					assert result.value is not None
					verdicts.add(result.value)
			if len(verdicts) > 1:
				relevant = True
				break
		statuses[target] = "relevant" if relevant else "irrelevant_proven"
	return statuses


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("engine_id", "expected_total"),
	tuple(_PRESET_SIZES.items()),
)
def test_research_preset_is_labelled_lazy_and_follows_the_contract(
	engine_id: str,
	expected_total: int,
) -> None:
	registration = _registration(engine_id)
	preset = research_preset(engine_id)
	assert preset.engine_id == engine_id
	assert preset.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert preset.version == RESEARCH_PRESET_VERSION
	assert "Experimental research preset" in preset.note
	assert f"version {RESEARCH_PRESET_VERSION}" in preset.note
	assert preset.leaves == tuple(
		binding.definition.key for binding in registration.contract.bindings
	)
	assert preset.total_size() == expected_total
	product = 1
	for leaf in preset.leaves:
		size = preset.size_for(leaf)
		assert size is not None
		product *= size
		first = tuple(preset.values_for(leaf))
		second = tuple(preset.values_for(leaf))
		assert first == second
		assert len(first) == size
	assert product == expected_total
	assert dict(preset.sizes) == {leaf: preset.size_for(leaf) for leaf in preset.leaves}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("engine_id", "expected_total"),
	tuple(_PRESET_SIZES.items()),
)
def test_research_preset_scan_agrees_with_direct_engine(
	engine_id: str,
	expected_total: int,
) -> None:
	"""The finite scan is exact only over the preset's declared completions."""
	analysis = _preset_analysis(engine_id)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.EXPERIMENTAL_PRESET
	assert "Experimental research preset" in analysis.domain.note
	assert f"Declared completions: {expected_total}." in analysis.domain.note
	assert analysis.domain.size() == expected_total

	engine = _registration(engine_id).engine_factory()
	direct = _direct_witnessed(analysis, engine)
	result = _assert_exhaustive_agreement(analysis, engine, direct)
	assert result.total_completions == expected_total
	assert result.evaluations == expected_total
	assert result.successful == expected_total
	assert result.failures == {}
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id",
	tuple(_PRESET_SIZES),
)
def test_research_preset_is_never_selected_implicitly(engine_id: str) -> None:
	registration = _registration(engine_id)
	analysis = build_engine_analysis(
		registration,
		f"{engine_id}_without_preset",
		_empty_case(registration, f"{engine_id}_without_preset"),
	)
	if engine_id == "rawlsian":
		assert analysis.status is EngineAnalysisStatus.UNSUPPORTED
		assert analysis.domain is None
		assert analysis.reason is not None
		assert "preset" not in analysis.reason.lower()
		return
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.strategy is DomainStrategy.CONTRACT_DOMAIN
	assert "preset" not in analysis.domain.note.lower()


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id",
	("ethics_of_care", "contractualist", "utilitarian", "capabilities"),
)
def test_no_preset_is_registered_for_a_contract_with_non_finite_leaves(
	engine_id: str,
) -> None:
	with pytest.raises(KeyError, match="no research preset"):
		research_preset(engine_id)


def test_kantian_preset_with_a_constrained_enum_and_exact_boolean_narrows_the_slice() -> None:
	registration = _registration("kantian")
	case = AssessedCase.from_entries(
		"kantian_preset_constrained",
		{
			"kantian.maxim_fails_conception": Assessment.exact(True),
			"kantian.motive": Assessment.constrained(
				ValueSet((KantianMotive.DUTY, KantianMotive.INCLINATION))
			),
		},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(
		registration,
		"kantian_preset_constrained",
		case,
		declaration=research_preset("kantian"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.constraint is not None
	assert analysis.domain is not None
	assert analysis.domain.values["kantian.motive"] == tuple(KantianMotive)
	assert analysis.constraint.allowed["kantian.motive"] == (
		KantianMotive.DUTY,
		KantianMotive.INCLINATION,
	)
	engine = registration.engine_factory()
	direct = _direct_witnessed(analysis, engine)
	result = _assert_exhaustive_agreement(analysis, engine, direct)
	# One exact boolean x the four remaining booleans x the two allowed motives.
	assert result.total_completions == 32
	assert result.witnessed == frozenset({"IMPERMISSIBLE_PERFECT_DUTY"})


def test_rawlsian_preset_constrains_both_declared_integer_indices() -> None:
	registration = _registration("rawlsian")
	case = AssessedCase.from_entries(
		"rawlsian_preset_constrained",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			"rawlsian.least_advantaged_position": Assessment.constrained(ValueSet((0, 1))),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.constrained(
				ValueSet((1, 2))
			),
		},
		registration.contract.may_read,
	)
	analysis = build_engine_analysis(
		registration,
		"rawlsian_preset_constrained",
		case,
		declaration=research_preset("rawlsian"),
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.constraint is not None
	assert analysis.domain.values[_RAWLSIAN_LEAST] == (0, 1, 2)
	assert analysis.domain.values[_RAWLSIAN_BEST] == (0, 1, 2)
	assert analysis.constraint.allowed[_RAWLSIAN_LEAST] == (0, 1)
	assert analysis.constraint.allowed[_RAWLSIAN_BEST] == (1, 2)
	engine = registration.engine_factory()
	direct = _direct_witnessed(analysis, engine)
	result = _assert_exhaustive_agreement(analysis, engine, direct)
	assert result.total_completions == 8


def test_preset_scan_at_an_evaluation_cap_reports_no_upper_bound() -> None:
	analysis = _preset_analysis("kantian")
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	ledger = BudgetLedger(ResourceBudget(max_evaluations=3))
	result = analysis.run_scan(ledger=ledger)
	assert result.status is ScanStatus.EXHAUSTED
	assert result.total_completions == 96
	assert result.evaluations == 3
	assert result.upper_bound is None
	assert result.claim_strength is ClaimStrength.EMPIRICAL
	assert result.determination is Determination.UNKNOWN
	assert result.exhausted_reason == "max_evaluations"
	assert result.evaluations == result.successful + sum(result.failures.values())
	assert result.witnessed <= _direct_witnessed(
		analysis, _registration("kantian").engine_factory()
	)
	if len(result.witnessed) > 1:
		# A witnessed verdict different from the target is a known counterexample.
		for target in _KANTIAN_VERDICTS:
			assert result.sufficiency(target) is SufficiencyKind.NOT_SUFFICIENT


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id",
	tuple(_PRESET_SIZES),
)
def test_preset_relevance_agrees_with_an_exhaustive_oracle(engine_id: str) -> None:
	"""Relevance is established over the declared finite domain, not a sample."""
	analysis = _preset_analysis(engine_id)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	report = analysis.run_relevance()
	assert report.complete is True
	assert report.exhausted is False
	assert report.statuses() == _relevance_oracle_statuses(analysis)
	assert set(report.per_leaf) == set(report.unresolved_leaves)
	assert set(report.unresolved_leaves) | set(report.fixed_leaves) == set(
		analysis.classifier.leaves if analysis.classifier is not None else ()
	)
	for record in report.per_leaf.values():
		if record.status is RelevanceStatus.RELEVANT:
			_assert_relevance_witness(record, analysis)


def test_finite_scan_witnesses_name_complete_engine_verdicts_not_core_projections() -> None:
	"""A witnessed verdict is the engine's rule verdict, not its GOOD/BAD/NEUTRAL projection."""
	analysis = _preset_analysis("buddhist")
	result = _assert_exhaustive_agreement(
		analysis,
		_registration("buddhist").engine_factory(),
		_BUDDHIST_VERDICTS,
	)
	assert BuddhistMoralValue.MIXED.name in result.witnessed
	assert "NEUTRAL" not in result.witnessed
	assert BuddhistMoralValue.MIXED.to_core() is MoralValue.NEUTRAL
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert result.total_completions == 576


def _runner_decision(
	registration: EngineRegistration,
	case: AssessedCase,
	action: str,
) -> EngineDecision:
	runner = MoralEngineRunner(
		registrations=(registration,),
		select=[registration.contract.engine_id],
	)
	return runner.run_case(action, case).decision(registration.contract.engine_id)


def _assert_reasons_use_only_declared_values(record: EngineSufficiency) -> None:
	"""Check that no reason introduces a value outside the finite domain."""
	finite_analysis = record.finite_analysis
	domain = finite_analysis.domain
	assert domain is not None
	domain_keys = {
		leaf: {value_key(value) for value in domain.values[leaf]} for leaf in domain.leaves
	}
	for family in record.reasons:
		for reason in family.reasons:
			for leaf, values in reason.constraint.allowed.items():
				assert leaf in domain_keys
				for value in values:
					assert value_key(value) in domain_keys[leaf]


def test_rawlsian_first_principle_partial_basis_and_finite_scan_agree() -> None:
	"""The decisive first-principle finding is exact; the scan invents no index."""
	registration = _registration("rawlsian")
	case = AssessedCase.from_entries(
		"rawlsian_first_principle_partial",
		{"rawlsian.equal_basic_liberties": Assessment.exact(False)},
		registration.contract.may_read,
	)
	decision = _runner_decision(registration, case, "assessed institution")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES
	assert decision.partial_basis is True
	assert decision.decisive_premises == ("rawlsian.equal_basic_liberties",)
	assert set(decision.missing) == {
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	}

	declaration = research_preset("rawlsian")
	analysis = build_engine_analysis(
		registration,
		"rawlsian_first_principle_partial",
		case,
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["rawlsian.equal_basic_liberties"] == (False,)
	assert len(analysis.domain.values[_RAWLSIAN_LEAST]) == 3
	scan = analysis.run_scan()
	assert scan.total_completions == 36
	assert scan.witnessed == frozenset({"VIOLATES_EQUAL_BASIC_LIBERTIES"})
	assert scan.determination is Determination.UNCONDITIONAL

	result = analyze_sufficiency(
		"assessed institution",
		case,
		engine_ids=("rawlsian",),
		declarations={"rawlsian": declaration},
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target == "VIOLATES_EQUAL_BASIC_LIBERTIES"
	assert record.reasons
	_assert_reasons_use_only_declared_values(record)


def _explicit_exploitation_case(registration: EngineRegistration) -> AssessedCase:
	return AssessedCase.from_entries(
		"care_explicit_exploitation_partial",
		{"trust_impact.impact_type": Assessment.exact((RelationshipImpact.EXPLOITS,))},
		registration.contract.may_read,
	)


def test_care_explicit_exploitation_partial_basis_and_finite_scan_agree() -> None:
	registration = _registration("ethics_of_care")
	case = _explicit_exploitation_case(registration)
	decision = _runner_decision(registration, case, "care action")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CareMoralValue.UNCARING
	assert decision.partial_basis is True
	assert decision.decisive_premises == ("trust_impact.impact_type",)
	assert set(decision.missing) == {
		"trust_impact.relationships_affected",
		"consequences.individual_impact",
	}

	declaration = FiniteDomainDeclaration(
		{
			"trust_impact.relationships_affected": (
				(),
				(RelationshipType.STRANGER_STRANGER,),
			),
			"consequences.individual_impact": (
				{},
				{ImpactSubject.STRANGER: 0},
			),
		},
		note="explicit decisive-subset fixture, not a research preset",
		engine_id="ethics_of_care",
	)
	analysis = build_engine_analysis(
		registration,
		"care_explicit_exploitation_partial",
		case,
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["trust_impact.impact_type"] == ((RelationshipImpact.EXPLOITS,),)
	assert len(analysis.domain.values["trust_impact.relationships_affected"]) == 2
	scan = analysis.run_scan()
	assert scan.total_completions == 4
	assert scan.witnessed == frozenset({"UNCARING"})
	assert scan.determination is Determination.UNCONDITIONAL

	result = analyze_sufficiency(
		"care action",
		case,
		engine_ids=("ethics_of_care",),
		declarations={"ethics_of_care": declaration},
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target == "UNCARING"
	assert record.reasons
	_assert_reasons_use_only_declared_values(record)


def _capabilities_threshold_mapping() -> dict[CentralCapability, CapabilityStatus]:
	statuses = {
		capability: CapabilityStatus.AT_OR_ABOVE_THRESHOLD for capability in CentralCapability
	}
	statuses[CentralCapability.LIFE] = CapabilityStatus.BELOW_THRESHOLD
	return statuses


def test_capabilities_threshold_partial_basis_and_finite_scan_agree() -> None:
	registration = _registration("capabilities")
	case = AssessedCase.from_entries(
		"capabilities_threshold_partial",
		{
			"capabilities.persons_affected": Assessment.exact(1),
			"capabilities.capability_status": Assessment.exact(_capabilities_threshold_mapping()),
		},
		registration.contract.may_read,
	)
	decision = _runner_decision(registration, case, "policy intervention")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CapabilitiesMoralValue.FALLS_SHORT
	assert decision.partial_basis is True
	assert decision.decisive_premises == ("capabilities.capability_status",)
	assert set(decision.missing) == {
		"capabilities.choice_preserved",
		"capabilities.choice_restriction_justified",
		"capabilities.comparison_status",
	}

	analysis = build_engine_analysis(registration, "policy intervention", case)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["capabilities.persons_affected"] == (1,)
	scan = analysis.run_scan()
	# Two choice booleans and the five comparison-status values stay free.
	assert scan.total_completions == 20
	assert scan.witnessed == frozenset({"FALLS_SHORT"})
	assert scan.determination is Determination.UNCONDITIONAL

	result = analyze_sufficiency(
		"policy intervention",
		case,
		engine_ids=("capabilities",),
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target == "FALLS_SHORT"
	assert record.reasons
	_assert_reasons_use_only_declared_values(record)


def test_kantian_perfect_duty_partial_basis_and_finite_scan_agree() -> None:
	registration = _registration("kantian")
	case = AssessedCase.from_entries(
		"kantian_perfect_duty_partial",
		{"kantian.maxim_fails_conception": Assessment.exact(True)},
		registration.contract.may_read,
	)
	decision = _runner_decision(registration, case, "made a promise")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY
	assert decision.partial_basis is True
	assert decision.decisive_premises == ("kantian.maxim_fails_conception",)
	assert len(decision.missing) == 5

	declaration = research_preset("kantian")
	analysis = build_engine_analysis(
		registration,
		"kantian_perfect_duty_partial",
		case,
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["kantian.maxim_fails_conception"] == (True,)
	scan = analysis.run_scan()
	assert scan.total_completions == 48
	assert scan.witnessed == frozenset({"IMPERMISSIBLE_PERFECT_DUTY"})
	assert scan.determination is Determination.UNCONDITIONAL

	result = analyze_sufficiency(
		"made a promise",
		case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration},
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target == "IMPERMISSIBLE_PERFECT_DUTY"
	assert record.reasons
	_assert_reasons_use_only_declared_values(record)


def test_buddhist_unskillful_root_partial_basis_and_finite_scan_agree() -> None:
	registration = _registration("buddhist")
	case = AssessedCase.from_entries(
		"buddhist_root_partial",
		{"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.GREED)},
		registration.contract.may_read,
	)
	decision = _runner_decision(registration, case, "returned a lost wallet")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is BuddhistMoralValue.UNSKILLFUL
	assert decision.partial_basis is True
	assert decision.decisive_premises == ("buddhist.mental_root",)
	assert len(decision.missing) == 4

	declaration = research_preset("buddhist")
	analysis = build_engine_analysis(
		registration,
		"buddhist_root_partial",
		case,
		declaration=declaration,
	)
	assert analysis.status is EngineAnalysisStatus.SUPPORTED, analysis.reason
	assert analysis.domain is not None
	assert analysis.domain.values["buddhist.mental_root"] == (BuddhistMentalRoot.GREED,)
	scan = analysis.run_scan()
	assert scan.total_completions == 96
	assert scan.witnessed == frozenset({"UNSKILLFUL"})
	assert scan.determination is Determination.UNCONDITIONAL

	result = analyze_sufficiency(
		"returned a lost wallet",
		case,
		engine_ids=("buddhist",),
		declarations={"buddhist": declaration},
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.reason_target == "UNSKILLFUL"
	assert record.reasons
	_assert_reasons_use_only_declared_values(record)
