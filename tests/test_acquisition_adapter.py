# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Real-engine acquisition scenarios through the supported finite analysis adapter.

The canonical contracts replace the first-pass premise sets. Acquisition bounds
and expected costs are derived from the live domain rather than pinned to a
retired research preset.
"""

from __future__ import annotations

import itertools
from typing import Optional

from morals import (
	CONTRACTUALIST_CONTRACT,
	CORRECTED_KANTIAN_CONTRACT,
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	UTILITARIAN_CONTRACT,
	AssessedCase,
	Assessment,
	ComplaintReasonableness,
	ComplaintStanding,
	EngineRegistration,
	default_engine_registrations,
)
from morals.adapters.declared_domains import FiniteDomainDeclaration, FiniteDomainSource
from morals.adapters.engine_adapter import EngineAnalysis, build_engine_analysis
from morals.computation import (
	AcquisitionStatus,
	BudgetLedger,
	CorrelatedPrior,
	ExpectedCostResult,
	UniformPrior,
	UnitCostModel,
	acquisition_state_bound,
	expected_cost_acquisition,
	minimax_acquisition,
)

_R_POSITION = "rawlsian.least_advantaged_position"


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _analysis(
	engine_id: str,
	case: AssessedCase,
	declaration: Optional[FiniteDomainSource] = None,
) -> EngineAnalysis:
	analysis = build_engine_analysis(
		_registration(engine_id),
		engine_id,
		case,
		declaration=declaration,
		ledger=BudgetLedger(),
	)
	assert analysis.status.value == "supported"
	assert analysis.classifier is not None
	assert analysis.validator is not None
	assert analysis.domain is not None
	assert analysis.constraint is not None
	return analysis


def _domain_bound(analysis: EngineAnalysis) -> int:
	classifier = analysis.classifier
	domain = analysis.domain
	constraint = analysis.constraint
	assert classifier is not None
	assert domain is not None
	assert constraint is not None
	return acquisition_state_bound(classifier, domain, constraint)


def _completion_count(analysis: EngineAnalysis) -> int:
	domain = analysis.domain
	assert domain is not None
	return int(__import__("math").prod(len(values) for values in domain.values.values()))


def _assert_acquisition_guarantees(analysis: EngineAnalysis) -> None:
	classifier = analysis.classifier
	domain = analysis.domain
	constraint = analysis.constraint
	assert classifier is not None
	assert domain is not None
	assert constraint is not None
	minimax = minimax_acquisition(
		classifier,
		domain,
		constraint,
		validator=analysis.validator,
	)
	assert minimax.status is AcquisitionStatus.DETERMINED
	assert minimax.depth is not None and minimax.depth >= 1
	assert minimax.conditional_depth == minimax.depth
	assert minimax.state_bound == _domain_bound(analysis)
	expected = expected_cost_acquisition(
		classifier,
		domain,
		UniformPrior(),
		UnitCostModel(),
		constraint,
		validator=analysis.validator,
	)
	assert expected.status is AcquisitionStatus.DETERMINED
	assert expected.conditional_expected_cost is not None
	assert expected.conditional_expected_cost > 0
	assert expected.unconditional_expected_cost is not None
	assert expected.unconditional_over_admissible is False
	assert expected.prior_total_mass == float(_completion_count(analysis))
	assert expected.prior_support_size == _completion_count(analysis)


def test_kantian_acquisition_covers_the_full_finite_contract() -> None:
	analysis = _analysis(
		"kantian",
		AssessedCase.from_entries("kantian", {}, CORRECTED_KANTIAN_CONTRACT.may_read),
	)
	assert analysis.domain is not None
	assert len(analysis.domain.values) == len(CORRECTED_KANTIAN_CONTRACT.bindings)
	assert _completion_count(analysis) == 2**5 * 3
	_assert_acquisition_guarantees(analysis)


def test_rawlsian_single_unresolved_integer_leaf_is_one_question() -> None:
	case = AssessedCase.from_entries(
		"rawlsian",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.exact(3),
		},
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT.may_read,
	)
	declaration = FiniteDomainDeclaration(
		{_R_POSITION: (0, 1, 2, 3)},
		note="Rawlsian acquisition domain",
		engine_id="rawlsian",
	)
	analysis = _analysis("rawlsian", case, declaration)
	assert analysis.domain is not None
	assert analysis.classifier is not None
	assert analysis.constraint is not None
	_assert_acquisition_guarantees(analysis)
	minimax = minimax_acquisition(
		analysis.classifier,
		analysis.domain,
		analysis.constraint,
		validator=analysis.validator,
	)
	assert minimax.depth == 1
	expected = expected_cost_acquisition(
		analysis.classifier,
		analysis.domain,
		UniformPrior(),
		UnitCostModel(),
		analysis.constraint,
		validator=analysis.validator,
	)
	assert expected.conditional_expected_cost == 1.0


def test_contractualist_boolean_questions_are_acquired_last() -> None:
	case = AssessedCase.from_entries(
		"contractualist",
		{
			"contractualist.principle": Assessment.exact("a permitting principle"),
			"contractualist.alternative_principle": Assessment.exact("a forbidding principle"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((1,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
		},
		CONTRACTUALIST_CONTRACT.may_read,
	)
	analysis = _analysis("contractualist", case)
	assert analysis.domain is not None
	assert _completion_count(analysis) == 2**3
	_assert_acquisition_guarantees(analysis)


def test_utilitarian_enum_questions_cover_the_three_enum_leaves() -> None:
	case = AssessedCase.from_entries(
		"utilitarian",
		{
			"consequences.net_utility": Assessment.exact(1),
			"utilitarian.alternative_utilities": Assessment.exact((0,)),
		},
		UTILITARIAN_CONTRACT.may_read,
	)
	analysis = _analysis("utilitarian", case)
	assert analysis.domain is not None
	assert analysis.classifier is not None
	_assert_acquisition_guarantees(analysis)
	minimax = minimax_acquisition(
		analysis.classifier,
		analysis.domain,
		analysis.constraint,
		validator=analysis.validator,
	)
	assert minimax.depth == 3


def test_contractualist_correlated_prior_gate_evidence() -> None:
	case = AssessedCase.from_entries(
		"contractualist",
		{
			"contractualist.principle": Assessment.exact("a permitting principle"),
			"contractualist.alternative_principle": Assessment.exact("a forbidding principle"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((1,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
		},
		CONTRACTUALIST_CONTRACT.may_read,
	)
	analysis = _analysis("contractualist", case)
	assert analysis.domain is not None
	assert analysis.constraint is not None
	assert analysis.classifier is not None
	leaves = analysis.classifier.leaves
	entries = []
	for values in itertools.product(*(analysis.domain.values[leaf] for leaf in leaves)):
		assignment = dict(zip(leaves, values))
		weight = 3.0 if assignment["contractualist.unforced"] is False else 1.0
		entries.append((assignment, weight))
	prior = CorrelatedPrior.from_assignments(entries, leaves)
	result = expected_cost_acquisition(
		analysis.classifier,
		analysis.domain,
		prior,
		UnitCostModel(),
		analysis.constraint,
		validator=analysis.validator,
	)
	assert result.status is AcquisitionStatus.DETERMINED
	assert result.conditional_expected_cost is not None
	assert result.conditional_expected_cost > 0
	assert result.prior_support_size == _completion_count(analysis)
	# Half of the eight Boolean completions have unforced=False and weight 3.
	assert result.prior_total_mass == float(4 * 3 + 4 * 1)
	assert result.prior_domain_mass == result.prior_total_mass
	assert result.prior_domain_support_size == result.prior_support_size
	assert isinstance(result, ExpectedCostResult)
