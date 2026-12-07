# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Consistency checks run only when their engines and premises are available."""

from dataclasses import replace
from typing import Any

from morals import (
	PREMISE_AGENT_TYPE,
	PREMISE_DEFINITIONS,
	AgentType,
	AssessedCase,
	Assessment,
	KantianMoralValue,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	TimeHorizon,
	load_bundled_case,
)

CHECK_IDS = (
	"kantian_contractualist_divergence",
	"utilitarian_rawlsian_tension",
	"virtue_care_divergence",
	"rossian_uncertainty",
)


class CustomGoodEngine(MoralEngine[MoralContext, Any]):
	"""A custom ninth engine with a non-neutral verdict."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


def _complete_case(name: str) -> AssessedCase:
	return AssessedCase.from_context(load_bundled_case(name), label=name)


def test_default_profile_runs_every_check() -> None:
	result = MoralEngineRunner().run_case("trolley_switch", _complete_case("trolley_switch"))
	assert result.consistency_scope.checks_run == CHECK_IDS
	assert result.consistency_scope.checks_skipped == ()


def test_subset_runs_only_the_checks_it_can() -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	result = runner.run_case("subset", _complete_case("report_misaddressed"))
	assert result.consistency_scope.checks_run == ("kantian_contractualist_divergence",)
	skipped = {
		item.check_id: (item.reason, item.detail)
		for item in result.consistency_scope.checks_skipped
	}
	assert skipped == {
		"utilitarian_rawlsian_tension": ("engine_not_selected", "utilitarian"),
		"virtue_care_divergence": ("engine_not_selected", "aristotelian"),
		"rossian_uncertainty": ("engine_not_selected", "rossian"),
	}
	assert any(
		note.check_id == "kantian_contractualist_divergence" for note in result.consistency_notes
	)


def test_a_missing_default_engine_is_recorded() -> None:
	runner = MoralEngineRunner(
		select=[
			"kantian",
			"utilitarian",
			"aristotelian",
			"contractualist",
			"rossian",
			"nietzschean",
			"ethics_of_care",
		]
	)
	result = runner.run_case("seven", _complete_case("trolley_switch"))
	skipped = {item.check_id: item for item in result.consistency_scope.checks_skipped}
	assert skipped["rossian_uncertainty"].reason == "default_engines_not_selected"
	assert skipped["rossian_uncertainty"].detail == "rawlsian"
	assert "rossian_uncertainty" not in result.consistency_scope.checks_run


def test_an_undetermined_engine_skips_its_checks() -> None:
	runner = MoralEngineRunner(select=["utilitarian", "rawlsian"])
	result = runner.run_case("empty", AssessedCase.from_entries("empty", {}))
	skipped = {item.check_id: item for item in result.consistency_scope.checks_skipped}
	assert skipped["utilitarian_rawlsian_tension"].reason == "engine_undetermined"
	assert skipped["utilitarian_rawlsian_tension"].detail == "utilitarian"


def test_a_missing_extra_premise_skips_its_check() -> None:
	runner = MoralEngineRunner(select=["aristotelian", "ethics_of_care"])
	case = AssessedCase.from_entries(
		"no_agent_type",
		{
			"consequences.net_flourishing": Assessment.exact(0),
			"consequences.net_utility": Assessment.exact(0),
			"consequences.time_horizon": Assessment.exact(TimeHorizon.MEDIUM),
			"cooperative_outcome.stable": Assessment.exact(True),
			"agent.virtues": Assessment.exact(()),
			"agent.vices": Assessment.exact(()),
			"action_description": Assessment.exact("walk"),
			"trust_impact.impact_type": Assessment.exact(()),
			"trust_impact.relationships_affected": Assessment.exact(()),
			"consequences.individual_impact": Assessment.exact({}),
		},
	)
	result = runner.run_case("no_agent_type", case)
	skipped = {item.check_id: item for item in result.consistency_scope.checks_skipped}
	assert skipped["virtue_care_divergence"].reason == "premise_not_exact"
	assert skipped["virtue_care_divergence"].detail == "agent.agent_type"


def _care_entries(agent_type: AgentType) -> dict[str, Assessment]:
	return {
		"consequences.net_flourishing": Assessment.exact(0),
		"consequences.net_utility": Assessment.exact(0),
		"consequences.time_horizon": Assessment.exact(TimeHorizon.MEDIUM),
		"cooperative_outcome.stable": Assessment.exact(True),
		"agent.virtues": Assessment.exact(()),
		"agent.vices": Assessment.exact(()),
		"agent.agent_type": Assessment.exact(agent_type),
		"action_description": Assessment.exact("walk"),
		"trust_impact.impact_type": Assessment.exact(()),
		"trust_impact.relationships_affected": Assessment.exact(()),
		"consequences.individual_impact": Assessment.exact({}),
	}


def test_an_incompatible_check_premise_is_skipped() -> None:
	conflicting = replace(PREMISE_AGENT_TYPE, version="2")
	definitions = {**PREMISE_DEFINITIONS, "agent.agent_type": conflicting}
	case = AssessedCase.from_entries(
		"incompatible",
		_care_entries(AgentType.FRIEND),
		definitions,
	)
	result = MoralEngineRunner(select=["aristotelian", "ethics_of_care"]).run_case(
		"incompatible", case
	)
	skipped = {item.check_id: item for item in result.consistency_scope.checks_skipped}
	assert skipped["virtue_care_divergence"].reason == "premise_incompatible"
	assert skipped["virtue_care_divergence"].detail == "agent.agent_type"


def test_a_compatible_check_premise_definition_is_accepted() -> None:
	compatible = replace(PREMISE_AGENT_TYPE, description="A reworded description.")
	definitions = {**PREMISE_DEFINITIONS, "agent.agent_type": compatible}
	case = AssessedCase.from_entries(
		"compatible",
		_care_entries(AgentType.FRIEND),
		definitions,
	)
	result = MoralEngineRunner(select=["aristotelian", "ethics_of_care"]).run_case(
		"compatible", case
	)
	assert "virtue_care_divergence" in result.consistency_scope.checks_run
	assert "virtue_care_divergence" not in {
		item.check_id for item in result.consistency_scope.checks_skipped
	}


def test_custom_engines_do_not_change_the_default_consensus_count() -> None:
	# report_authorized has four non-neutral canonical verdicts and a
	# CONFLICTING Rossian verdict. A ninth non-neutral engine would push the
	# old "every result" count to five; the scoped count must ignore it.
	runner = MoralEngineRunner()
	runner.register_engine("Custom", CustomGoodEngine())
	result = runner.run_case("report_authorized", _complete_case("report_authorized"))
	assert "custom" in result.consistency_scope.selected_engines
	assert "rossian_uncertainty" in result.consistency_scope.checks_run
	assert not any(note.check_id == "rossian_uncertainty" for note in result.consistency_notes)


def test_the_default_consensus_note_states_its_scope() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Custom", CustomGoodEngine())
	result = runner.run_case("cook_warned", _complete_case("cook_warned"))
	note = next(note for note in result.consistency_notes if note.check_id == "rossian_uncertainty")
	assert note.scope == "default_engines"
	assert "observation, not proof" in note.message


def test_consistency_log_is_scoped_to_the_current_run() -> None:
	runner = MoralEngineRunner()
	runner.run_engines("tell_a_lie", load_bundled_case("tell_a_lie"))
	assert runner.consistency_log
	runner.run_engines("trolley_switch", load_bundled_case("trolley_switch"))
	assert runner.consistency_log == []


def test_checks_run_and_skipped_are_disjoint() -> None:
	result = MoralEngineRunner(select=["rawlsian"]).run_case(
		"rawlsian_only", _complete_case("trolley_switch")
	)
	assert result.consistency_scope.checks_run == ()
	assert {item.check_id for item in result.consistency_scope.checks_skipped} == set(CHECK_IDS)
