#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A runner can load an explicit registration tuple.

The 0.8 expansion needs to assemble a profile from engines that are not in
``DEFAULT_ENGINE_REGISTRY`` without turning every one of them into a custom
per-runner engine. This test pins the small extension that makes that possible.
"""

from dataclasses import dataclass
from enum import auto

import pytest

from morals import (
	AssessedCase,
	Assessment,
	BooleanType,
	EngineContract,
	EngineRegistration,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
)


class ExampleValue(PhilosophicalMoralValue):
	"""A two-valued verdict used only by this test."""

	SUPPORTED = auto()
	OPPOSED = auto()

	def to_core(self) -> MoralValue:
		if self is ExampleValue.SUPPORTED:
			return MoralValue.GOOD
		return MoralValue.BAD

	def moral_quality(self) -> str:
		if self is ExampleValue.SUPPORTED:
			return "The example premise is true"
		return "The example premise is false"


EXAMPLE_PREMISE = PremiseDefinition(
	key="example.flag",
	title="Example flag",
	description="A boolean premise used only by this test.",
	semantics="True when the example flag is set.",
	semantics_id="example.flag.v1",
	owner="example",
	value_type=BooleanType(),
	domain_note="A boolean.",
)


@dataclass(frozen=True)
class ExamplePremises:
	"""The one premise the example engine reads."""

	flag: bool


EXAMPLE_CONTRACT = EngineContract(
	engine_id="example",
	display_name="Example",
	version="1",
	verdict_type=ExampleValue,
	premise_type=ExamplePremises,
	bindings=(PremiseBinding(EXAMPLE_PREMISE, "flag", "The example flag."),),
)


class ExampleEngine(MoralEngine[ExamplePremises, ExampleValue]):
	"""A minimal canonical engine for the registration test."""

	contract = EXAMPLE_CONTRACT

	def evaluate_case(self, action: str, premises: ExamplePremises) -> ExampleValue:
		if premises.flag:
			return ExampleValue.SUPPORTED
		return ExampleValue.OPPOSED


def _registration() -> EngineRegistration:
	return EngineRegistration(
		EXAMPLE_CONTRACT,
		"tests.test_runner_registrations:ExampleEngine",
		ExampleEngine,
	)


def _case(flag: bool) -> AssessedCase:
	return AssessedCase.from_entries(
		"example_case",
		{"example.flag": Assessment.exact(flag)},
		[EXAMPLE_PREMISE],
	)


def test_runner_accepts_an_explicit_registration() -> None:
	"""The explicit registration path evaluates a non-default canonical engine."""
	runner = MoralEngineRunner(registrations=[_registration()])
	result = runner.run_case("example action", _case(True))
	decision = result.decision("example")
	assert decision.value is ExampleValue.SUPPORTED


def test_runner_accepts_the_opposite_example_value() -> None:
	"""The same registration produces the other branch."""
	runner = MoralEngineRunner(registrations=[_registration()])
	result = runner.run_case("example action", _case(False))
	decision = result.decision("example")
	assert decision.value is ExampleValue.OPPOSED


def test_runner_rejects_engines_and_registrations_together() -> None:
	"""A runner cannot be asked for two different sources of identity."""
	with pytest.raises(ValueError):
		MoralEngineRunner(engines={}, registrations=[_registration()])
