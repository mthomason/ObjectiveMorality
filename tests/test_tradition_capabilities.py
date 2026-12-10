# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Capabilities (Nussbaum) engine.

The test keeps the engine on its own runner. The constructor resolves the
coordinator's canonical registration when it exists and otherwise creates a
local one, so the test exercises the public runner API either way.
"""

from typing import Any, Optional

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.capabilities import (
	CAPABILITIES_CONTRACT,
	CAPABILITIES_PREMISE_DEFINITIONS,
	CAPABILITY_STATUS,
	CHOICE_PRESERVED,
	CHOICE_RESTRICTION_JUSTIFIED,
	COMPARISON_STATUS,
	CONVERSION_OBSTACLE,
	PERSONS_AFFECTED,
	CapabilitiesEngine,
	CapabilitiesMoralValue,
	CapabilitySetChange,
	CapabilityStatus,
	CentralCapability,
	ConversionObstacle,
)


def make_runner() -> MoralEngineRunner:
	"""Run the engine on its own runner and select only it."""
	return MoralEngineRunner(
		engines={"Capabilities (Nussbaum)": CapabilitiesEngine()},
		select=["capabilities"],
	)


def all_at_threshold() -> dict[CentralCapability, CapabilityStatus]:
	"""Return a complete per-capability map with every status at threshold."""
	return {capability: CapabilityStatus.AT_OR_ABOVE_THRESHOLD for capability in CentralCapability}


def statuses_with(
	**changes: CapabilityStatus,
) -> dict[CentralCapability, CapabilityStatus]:
	"""Return a complete status map with named capability overrides.

	The keyword names are CentralCapability member names, which keeps the test
	cases readable at the call site.
	"""
	statuses = all_at_threshold()
	for name, status in changes.items():
		statuses[CentralCapability[name]] = status
	return statuses


def baseline_entries() -> dict[str, Assessment]:
	"""Build a complete meeting-threshold baseline."""
	values: dict[str, object] = {
		PERSONS_AFFECTED.key: 100,
		CAPABILITY_STATUS.key: all_at_threshold(),
		CHOICE_PRESERVED.key: True,
		CHOICE_RESTRICTION_JUSTIFIED.key: False,
		COMPARISON_STATUS.key: CapabilitySetChange.UNCHANGED,
	}
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(
	label: str = "capabilities_case",
	overrides: Optional[dict[str, Any]] = None,
) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	entries = baseline_entries()
	if overrides:
		for key, value in overrides.items():
			entries[key] = Assessment.exact(value)
	return AssessedCase.from_entries(
		label,
		entries,
		CAPABILITIES_PREMISE_DEFINITIONS,
	)


def decide(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str = "the intervention under test",
) -> CapabilitiesMoralValue:
	"""Run one case and return the determined capability verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("capabilities")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, CapabilitiesMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert CAPABILITIES_CONTRACT.engine_id == "capabilities"
	assert CAPABILITIES_CONTRACT.display_name == "Capabilities (Nussbaum)"
	assert CAPABILITIES_CONTRACT.version == "2"
	assert tuple(binding.field_name for binding in CAPABILITIES_CONTRACT.bindings) == (
		"persons_affected",
		"capability_status",
		"choice_preserved",
		"choice_restriction_justified",
		"comparison_status",
	)


def test_the_ten_central_capabilities_are_the_declared_list() -> None:
	assert tuple(capability.name for capability in CentralCapability) == (
		"LIFE",
		"BODILY_HEALTH",
		"BODILY_INTEGRITY",
		"SENSES_IMAGINATION_AND_THOUGHT",
		"EMOTIONS",
		"PRACTICAL_REASON",
		"AFFILIATION",
		"OTHER_SPECIES",
		"PLAY",
		"CONTROL_OVER_ONES_ENVIRONMENT",
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, CapabilitiesMoralValue.MEETS_THRESHOLD),
		(
			{CAPABILITY_STATUS.key: statuses_with(LIFE=CapabilityStatus.BELOW_THRESHOLD)},
			CapabilitiesMoralValue.FALLS_SHORT,
		),
		(
			{CAPABILITY_STATUS.key: statuses_with(AFFILIATION=CapabilityStatus.THREATENED)},
			CapabilitiesMoralValue.PARTIALLY_MEETS,
		),
		({PERSONS_AFFECTED.key: 0}, CapabilitiesMoralValue.NOT_APPLICABLE),
		(
			{
				CAPABILITY_STATUS.key: {
					capability: CapabilityStatus.AT_OR_ABOVE_THRESHOLD
					for capability in CentralCapability
					if capability is not CentralCapability.EMOTIONS
				}
			},
			CapabilitiesMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"meets_threshold",
		"falls_short",
		"partially_meets",
		"not_applicable",
		"undetermined_missing_capability",
	],
)
def test_every_verdict_member(
	overrides: dict[str, Any],
	expected: CapabilitiesMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(overrides=overrides))
	assert verdict is expected


def test_no_compensation_across_central_capabilities() -> None:
	"""A gain elsewhere does not cancel a threshold failure on one capability."""
	runner = make_runner()
	one_failure_and_a_gain = statuses_with(BODILY_HEALTH=CapabilityStatus.BELOW_THRESHOLD)
	verdict = decide(
		runner,
		make_case(
			overrides={
				CAPABILITY_STATUS.key: one_failure_and_a_gain,
				COMPARISON_STATUS.key: CapabilitySetChange.EXPANDED,
			}
		),
	)
	assert verdict is CapabilitiesMoralValue.FALLS_SHORT


def test_fasting_and_starving_contrast_turns_on_the_capability_set() -> None:
	"""Nussbaum 1997, p. 289: fasting and starving are not the same capability."""
	runner = make_runner()
	fasting = make_case(
		label="fasting",
		overrides={CAPABILITY_STATUS.key: statuses_with()},
	)
	starving = make_case(
		label="starving",
		overrides={
			CAPABILITY_STATUS.key: statuses_with(BODILY_HEALTH=CapabilityStatus.BELOW_THRESHOLD),
			COMPARISON_STATUS.key: CapabilitySetChange.CONTRACTED,
		},
	)

	assert decide(runner, fasting, "the person does not eat") is (
		CapabilitiesMoralValue.MEETS_THRESHOLD
	)
	assert decide(runner, starving, "the person does not eat") is (
		CapabilitiesMoralValue.FALLS_SHORT
	)


def test_equal_resource_unequal_conversion_contrast() -> None:
	"""Sen 1980: equal goods need not produce equal capabilities."""
	runner = make_runner()
	able_bodied = make_case(
		label="able_bodied",
		overrides={
			CAPABILITY_STATUS.key: statuses_with(
				CONTROL_OVER_ONES_ENVIRONMENT=CapabilityStatus.AT_OR_ABOVE_THRESHOLD
			),
			COMPARISON_STATUS.key: CapabilitySetChange.EXPANDED,
		},
	)
	wheelchair_user = make_case(
		label="wheelchair_user",
		overrides={
			CAPABILITY_STATUS.key: statuses_with(
				CONTROL_OVER_ONES_ENVIRONMENT=CapabilityStatus.BELOW_THRESHOLD
			),
			COMPARISON_STATUS.key: CapabilitySetChange.INCOMPARABLE,
		},
	)

	assert decide(runner, able_bodied, "a free bus pass") is (
		CapabilitiesMoralValue.MEETS_THRESHOLD
	)
	assert decide(runner, wheelchair_user, "a free bus pass") is (
		CapabilitiesMoralValue.FALLS_SHORT
	)


def test_offer_force_and_justified_force_contrast() -> None:
	"""Capability, not functioning, is the political goal."""
	runner = make_runner()
	offer = make_case(
		label="offer",
		overrides={
			CAPABILITY_STATUS.key: statuses_with(
				BODILY_HEALTH=CapabilityStatus.AT_OR_ABOVE_THRESHOLD
			),
			CHOICE_PRESERVED.key: True,
			COMPARISON_STATUS.key: CapabilitySetChange.EXPANDED,
		},
	)
	force = make_case(
		label="force",
		overrides={
			CAPABILITY_STATUS.key: statuses_with(
				BODILY_HEALTH=CapabilityStatus.AT_OR_ABOVE_THRESHOLD
			),
			CHOICE_PRESERVED.key: False,
			CHOICE_RESTRICTION_JUSTIFIED.key: False,
			COMPARISON_STATUS.key: CapabilitySetChange.EXPANDED,
		},
	)
	justified_force = make_case(
		label="justified_force",
		overrides={
			CAPABILITY_STATUS.key: statuses_with(
				BODILY_HEALTH=CapabilityStatus.AT_OR_ABOVE_THRESHOLD
			),
			CHOICE_PRESERVED.key: False,
			CHOICE_RESTRICTION_JUSTIFIED.key: True,
			COMPARISON_STATUS.key: CapabilitySetChange.EXPANDED,
		},
	)

	assert decide(runner, offer, "a meal is offered") is (CapabilitiesMoralValue.MEETS_THRESHOLD)
	assert decide(runner, force, "a meal is forced") is (CapabilitiesMoralValue.FALLS_SHORT)
	assert decide(runner, justified_force, "a meal is forced to save life") is (
		CapabilitiesMoralValue.PARTIALLY_MEETS
	)


def test_threshold_and_comparison_are_distinct_judgments() -> None:
	"""Both policies meet the threshold; only the comparative field differs."""
	runner = make_runner()
	expanding = make_case(
		label="expanding",
		overrides={COMPARISON_STATUS.key: CapabilitySetChange.EXPANDED},
	)
	contracting = make_case(
		label="contracting",
		overrides={COMPARISON_STATUS.key: CapabilitySetChange.CONTRACTED},
	)

	assert decide(runner, expanding) is CapabilitiesMoralValue.MEETS_THRESHOLD
	assert decide(runner, contracting) is CapabilitiesMoralValue.PARTIALLY_MEETS


def test_incomparable_comparison_downgrades_a_threshold_meeting() -> None:
	runner = make_runner()
	case = make_case(overrides={COMPARISON_STATUS.key: CapabilitySetChange.INCOMPARABLE})
	assert decide(runner, case) is CapabilitiesMoralValue.PARTIALLY_MEETS


def test_a_justified_choice_restriction_leaves_residue() -> None:
	runner = make_runner()
	case = make_case(
		overrides={
			CHOICE_PRESERVED.key: False,
			CHOICE_RESTRICTION_JUSTIFIED.key: True,
		}
	)
	assert decide(runner, case) is CapabilitiesMoralValue.PARTIALLY_MEETS


def test_not_assessed_status_is_engine_level_undetermined() -> None:
	runner = make_runner()
	statuses = statuses_with(PLAY=CapabilityStatus.NOT_ASSESSED)
	case = make_case(overrides={CAPABILITY_STATUS.key: statuses})
	result = runner.run_case("the intervention", case)
	decision = result.decision("capabilities")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CapabilitiesMoralValue.UNDETERMINED


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	runner = make_runner()
	entries = baseline_entries()
	del entries[CHOICE_PRESERVED.key]
	case = AssessedCase.from_entries(
		"missing_choice",
		entries,
		CAPABILITIES_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the intervention", case)
	decision = result.decision("capabilities")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert CHOICE_PRESERVED.key in decision.missing


def test_the_verdict_inert_conversion_obstacle_is_not_bound() -> None:
	"""The obstacle explains the case; the contract no longer declares a dead input."""
	assert CONVERSION_OBSTACLE.key == "capabilities.conversion_obstacle"
	assert CONVERSION_OBSTACLE.version == "2"
	assert ConversionObstacle.MULTIPLE.name == "MULTIPLE"
	assert CONVERSION_OBSTACLE.key not in {
		binding.definition.key for binding in CAPABILITIES_CONTRACT.bindings
	}


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("A city opens a clinic.", first).decision("capabilities")
	second_decision = runner.run_case("An unrelated sentence.", second).decision("capabilities")
	assert first_decision == second_decision
	assert first_decision.value is CapabilitiesMoralValue.MEETS_THRESHOLD


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(CapabilitiesMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: CapabilitiesMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
