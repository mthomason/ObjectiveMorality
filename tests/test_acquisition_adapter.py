# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Real-engine acquisition scenarios through the supported finite analysis adapter."""

from __future__ import annotations

import itertools
from typing import Optional

from morals import AssessedCase, EngineRegistration, default_engine_registrations
from morals.adapters.declared_domains import FiniteDomainDeclaration, FiniteDomainSource
from morals.adapters.engine_adapter import EngineAnalysis, build_engine_analysis
from morals.computation import (
	AcquisitionStatus,
	CorrelatedPrior,
	ExpectedCostResult,
	UniformPrior,
	UnitCostModel,
	expected_cost_acquisition,
	minimax_acquisition,
)


def _registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _analysis(engine_id: str, declaration: Optional[FiniteDomainSource] = None) -> EngineAnalysis:
	case = AssessedCase.from_entries(engine_id, {})
	analysis = build_engine_analysis(
		_registration(engine_id), engine_id, case, declaration=declaration
	)
	assert analysis.status.value == "supported"
	assert analysis.classifier is not None
	assert analysis.validator is not None
	assert analysis.domain is not None
	assert analysis.constraint is not None
	return analysis


def _assert_research_fixture(
	analysis: EngineAnalysis,
	*,
	depth: int,
	expected_cost: float,
) -> None:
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
	assert minimax.depth == depth
	assert minimax.conditional_depth == depth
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
	assert abs(expected.conditional_expected_cost - expected_cost) < 1e-9
	assert expected.unconditional_expected_cost is not None
	assert expected.unconditional_over_admissible is False


def test_kantian_acquisition_matches_research() -> None:
	analysis = _analysis("kantian")
	_assert_research_fixture(analysis, depth=2, expected_cost=1.5)
	assert analysis.domain is not None
	assert len(analysis.domain.values) == 2


def test_rawlsian_acquisition_matches_research() -> None:
	leaf = "cooperative_outcome.societal_trust_change"
	declaration = FiniteDomainDeclaration(
		{leaf: tuple(range(-3, 4))},
		note="Rawlsian acquisition domain",
		engine_id="rawlsian",
	)
	analysis = _analysis("rawlsian", declaration)
	_assert_research_fixture(analysis, depth=1, expected_cost=1.0)


def test_contractualist_acquisition_matches_research() -> None:
	leaf = "cooperative_outcome.societal_trust_change"
	declaration = FiniteDomainDeclaration(
		{leaf: tuple(range(-3, 4))},
		note="Contractualist acquisition domain",
		engine_id="contractualist",
	)
	analysis = _analysis("contractualist", declaration)
	_assert_research_fixture(analysis, depth=2, expected_cost=1.5)


def test_utilitarian_acquisition_matches_research() -> None:
	utility = "consequences.net_utility"
	flourishing = "consequences.net_flourishing"
	declaration = FiniteDomainDeclaration(
		{
			utility: tuple(range(-6, 7)),
			flourishing: tuple(range(-3, 4)),
		},
		note="Utilitarian truncation band",
		engine_id="utilitarian",
	)
	analysis = _analysis("utilitarian", declaration)
	_assert_research_fixture(analysis, depth=3, expected_cost=1.3186813186813187)


def test_contractualist_correlated_prior_gate_evidence() -> None:
	trust = "cooperative_outcome.societal_trust_change"
	breach = "trust_impact.breach"
	declaration = FiniteDomainDeclaration(
		{trust: tuple(range(-3, 4))},
		note="Contractualist correlated-prior domain",
		engine_id="contractualist",
	)
	analysis = _analysis("contractualist", declaration)
	assert analysis.domain is not None
	assert analysis.constraint is not None
	assert analysis.classifier is not None
	leaves = analysis.classifier.leaves
	entries = []
	for values in itertools.product(*(analysis.domain.values[leaf] for leaf in leaves)):
		assignment = dict(zip(leaves, values))
		weight = 3.0 if assignment[breach] is False else 1.0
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
	assert abs(result.conditional_expected_cost - 1.5714285714285712) < 1e-9
	assert result.prior_total_mass == 28.0
	assert result.prior_support_size == 14
	assert result.prior_domain_mass == 28.0
	assert result.prior_domain_support_size == 14
	assert isinstance(result, ExpectedCostResult)
