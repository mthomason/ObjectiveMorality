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
	EngineDecision,
	JudgmentStatus,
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
	decision = decide_decision(runner, case, action)
	value = decision.value
	assert isinstance(value, CapabilitiesMoralValue)
	return value


def decide_decision(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str = "the intervention under test",
) -> EngineDecision:
	"""Run one case and return the determined engine decision."""
	result = runner.run_case(action, case)
	decision = result.decision("capabilities")
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, CapabilitiesMoralValue)
	return decision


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
		(
			{COMPARISON_STATUS.key: CapabilitySetChange.INCOMPARABLE},
			CapabilitiesMoralValue.INCOMPARABLE,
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
		"incomparable",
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


def test_incomparable_comparison_is_reported_separately() -> None:
	"""Incomparability is an epistemic limit, not partial compliance."""
	runner = make_runner()
	case = make_case(overrides={COMPARISON_STATUS.key: CapabilitySetChange.INCOMPARABLE})
	decision = decide_decision(runner, case)

	assert decision.value is CapabilitiesMoralValue.INCOMPARABLE
	assert decision.branch_id == "capability_sets_incomparable"
	assert decision.explanation is not None
	assert "epistemic" in decision.explanation
	assert decision.value.to_core() is MoralValue.NEUTRAL
	assert decision.value.judgment_status() is JudgmentStatus.INSUFFICIENT_INFORMATION


def test_contract_declares_public_metadata() -> None:
	assert CAPABILITIES_CONTRACT.evaluand
	assert CAPABILITIES_CONTRACT.question
	assert CAPABILITIES_CONTRACT.interpretation_id
	assert CAPABILITIES_CONTRACT.maturity == "defensible-with-limitations"
	assert len(CAPABILITIES_CONTRACT.public_sources) >= 3


def test_capability_status_is_a_per_capability_worst_off_map() -> None:
	"""Different capabilities may have different worst-off affected persons."""
	title = CAPABILITY_STATUS.title.lower()
	assert "per-capability worst-off" in title
	expression = CAPABILITY_STATUS.semantics
	assert "different capabilities may have different worst-off persons" in expression
	assert CAPABILITY_STATUS.semantics_id.endswith(".v2")


def test_assess_case_reports_branch_and_decisive_premises() -> None:
	runner = make_runner()
	decision = decide_decision(runner, make_case())

	assert decision.branch_id == "threshold_met"
	assert decision.explanation
	assert CAPABILITY_STATUS.key in decision.decisive_premises
	assert decision.considered_premises
	assert decision.sources
	assert decision.limitations


def test_partial_threshold_failure_is_decisive_without_other_premises() -> None:
	"""A below-threshold status is decisive even when other capabilities are unassessed."""
	runner = make_runner()
	statuses = statuses_with(LIFE=CapabilityStatus.BELOW_THRESHOLD)
	entries = {
		PERSONS_AFFECTED.key: Assessment.exact(10),
		CAPABILITY_STATUS.key: Assessment.exact(statuses),
	}
	case = AssessedCase.from_entries(
		"partial_threshold_failure",
		entries,
		CAPABILITIES_PREMISE_DEFINITIONS,
	)

	decision = runner.run_case("the intervention", case).decision("capabilities")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CapabilitiesMoralValue.FALLS_SHORT
	assert decision.partial_basis is True
	assert decision.branch_id == "capability_below_threshold_sufficient_subset"
	assert CAPABILITY_STATUS.key in decision.decisive_premises
	assert "not supplied" in decision.limitations[0]


def test_partial_unjustified_restriction_is_decisive() -> None:
	runner = make_runner()
	entries = {
		PERSONS_AFFECTED.key: Assessment.exact(10),
		CHOICE_PRESERVED.key: Assessment.exact(False),
		CHOICE_RESTRICTION_JUSTIFIED.key: Assessment.exact(False),
	}
	case = AssessedCase.from_entries(
		"partial_unjustified_restriction",
		entries,
		CAPABILITIES_PREMISE_DEFINITIONS,
	)

	decision = runner.run_case("the intervention", case).decision("capabilities")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CapabilitiesMoralValue.FALLS_SHORT
	assert decision.partial_basis is True
	assert decision.branch_id == "unjustified_choice_restriction_sufficient_subset"
	assert CHOICE_PRESERVED.key in decision.decisive_premises


def test_partial_no_affected_population_is_decisive() -> None:
	runner = make_runner()
	entries = {PERSONS_AFFECTED.key: Assessment.exact(0)}
	case = AssessedCase.from_entries(
		"partial_no_affected_population",
		entries,
		CAPABILITIES_PREMISE_DEFINITIONS,
	)

	decision = runner.run_case("the intervention", case).decision("capabilities")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is CapabilitiesMoralValue.NOT_APPLICABLE
	assert decision.partial_basis is True
	assert decision.branch_id == "no_affected_population_sufficient_subset"


def test_partial_threatened_status_alone_is_not_decisive() -> None:
	"""A threatened capability does not settle the verdict without the other premises."""
	runner = make_runner()
	statuses = statuses_with(PLAY=CapabilityStatus.THREATENED)
	entries = {CAPABILITY_STATUS.key: Assessment.exact(statuses)}
	case = AssessedCase.from_entries(
		"partial_threatened",
		entries,
		CAPABILITIES_PREMISE_DEFINITIONS,
	)

	decision = runner.run_case("the intervention", case).decision("capabilities")

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.partial_basis is False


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


def _run_partial(entries: dict[str, Any]) -> EngineDecision:
	return (
		make_runner()
		.run_case(
			"partial",
			AssessedCase.from_entries(
				"partial",
				{key: Assessment.exact(value) for key, value in entries.items()},
				CAPABILITIES_PREMISE_DEFINITIONS,
			),
		)
		.decision("capabilities")
	)


def test_every_partial_result_matches_its_full_completions() -> None:
	"""A threshold or choice failure is decisive on every typed completion."""
	status_maps = [
		all_at_threshold(),
		{capability: CapabilityStatus.AT_OR_ABOVE_THRESHOLD for capability in CentralCapability}
		| {
			CentralCapability.EMOTIONS: CapabilityStatus.BELOW_THRESHOLD,
			CentralCapability.PRACTICAL_REASON: CapabilityStatus.NOT_ASSESSED,
		},
		{CentralCapability.EMOTIONS: CapabilityStatus.BELOW_THRESHOLD},
		{CentralCapability.EMOTIONS: CapabilityStatus.NOT_ASSESSED},
	]
	completions: dict[str, list[Any]] = {
		PERSONS_AFFECTED.key: [0, 10],
		CAPABILITY_STATUS.key: status_maps,
		CHOICE_PRESERVED.key: [True, False],
		CHOICE_RESTRICTION_JUSTIFIED.key: [True, False],
		COMPARISON_STATUS.key: list(CapabilitySetChange),
	}

	partial_inputs: list[dict[str, Any]] = [
		{PERSONS_AFFECTED.key: 0},
		{
			PERSONS_AFFECTED.key: 10,
			CAPABILITY_STATUS.key: {CentralCapability.EMOTIONS: CapabilityStatus.BELOW_THRESHOLD},
		},
		{
			PERSONS_AFFECTED.key: 10,
			CHOICE_PRESERVED.key: False,
			CHOICE_RESTRICTION_JUSTIFIED.key: False,
		},
	]
	for supplied in partial_inputs:
		partial = _run_partial(supplied)
		assert partial.status is DecisionStatus.DETERMINED
		assert partial.partial_basis is True, supplied
		missing = [key for key in completions if key not in supplied]
		for combination in _product([completions[key] for key in missing]):
			entries = dict(supplied)
			entries.update(dict(zip(missing, combination)))
			full = (
				make_runner()
				.run_case(
					"full",
					AssessedCase.from_entries(
						"full",
						{key: Assessment.exact(value) for key, value in entries.items()},
						CAPABILITIES_PREMISE_DEFINITIONS,
					),
				)
				.decision("capabilities")
			)
			assert full.status is DecisionStatus.DETERMINED, (supplied, combination)
			assert full.value is partial.value, (supplied, combination)


def _product(sequences: list[list[Any]]) -> list[tuple[Any, ...]]:
	"""Return the Cartesian product without importing itertools at module scope."""
	import itertools

	return list(itertools.product(*sequences))


def test_a_missing_population_count_blocks_a_choice_finding() -> None:
	"""An unknown population could be zero, which would make the rule not apply."""
	decision = _run_partial(
		{
			CHOICE_PRESERVED.key: False,
			CHOICE_RESTRICTION_JUSTIFIED.key: False,
		}
	)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.partial_basis is False
	assert PERSONS_AFFECTED.key in decision.missing
