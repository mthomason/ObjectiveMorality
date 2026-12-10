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
	EngineContract,
	EngineRegistration,
	FiniteDomainDeclaration,
	IntegerType,
	KantianMotive,
	MoralEngine,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
	TextType,
	ValueSet,
	default_engine_registrations,
	research_preset,
)
from morals.adapters.engine_adapter import (
	EngineAnalysis,
	EngineAnalysisStatus,
	build_engine_analysis,
)
from morals.computation import (
	BudgetLedger,
	ClaimStrength,
	Determination,
	DomainStrategy,
	EvaluationStatus,
	ResourceBudget,
	Scan,
	ScanStatus,
	SufficiencyKind,
	Verdict,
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
		("buddhist", 144, _BUDDHIST_VERDICTS),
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
	assert result.total_completions == 36
	assert result.evaluations == 36
	assert result.successful == 36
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
	assert result.total_completions == 18
	assert result.evaluations == 18
	assert result.successful == 18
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


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id",
	("kantian", "rawlsian", "utilitarian", "buddhist"),
)
def test_no_research_preset_is_registered(engine_id: str) -> None:
	with pytest.raises(KeyError, match="no research preset"):
		research_preset(engine_id)
