# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Consistency checks run only when their engines and premises are available.

With the canonical 28-engine profile, most checks are skipped for a version-1
complete context because the corrected engines need premises that context does
not carry. The scoped skip records make that visible instead of treating an
unavailable check as a passing one.
"""

from dataclasses import replace
from typing import Any

from legacy_cases import load_legacy_case

from morals import (
	DEFAULT_ENGINE_IDS,
	PREMISE_DEFINITIONS,
	PREMISE_NET_UTILITY,
	ActionMean,
	AssessedCase,
	Assessment,
	CareMoralValue,
	ComplaintReasonableness,
	ComplaintStanding,
	DecisionStatus,
	EngineDecision,
	KantianMoralValue,
	KantianMotive,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	RossianMoralVerdict,
	builtin_engine_contract,
	load_bundled_document_case,
)
from morals.philosophy.consistency import (
	DEFAULT_CONSISTENCY_CHECKS,
	ConsistencyCheck,
	run_consistency_checks,
)

CHECK_IDS = (
	"kantian_contractualist_divergence",
	"utilitarian_rawlsian_tension",
	"virtue_care_divergence",
	"rossian_uncertainty",
)


class CustomGoodEngine(MoralEngine[MoralContext, Any]):
	"""A custom engine added to the profile for scope tests."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


def _complete_case(name: str) -> AssessedCase:
	return AssessedCase.from_context(load_legacy_case(name), label=name)


def _multitradition_case() -> AssessedCase:
	return load_bundled_document_case("trolley_multitradition").case


def _kantian_contractualist_case() -> AssessedCase:
	definitions = (
		builtin_engine_contract("kantian").may_read
		+ builtin_engine_contract("contractualist").may_read
	)
	return AssessedCase.from_entries(
		"promise",
		{
			"kantian.maxim_fails_conception": Assessment.exact(True),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.DUTY),
			"contractualist.principle": Assessment.exact("keep the promise"),
			"contractualist.alternative_principle": Assessment.exact("break the promise"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((0,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
			"contractualist.informed": Assessment.exact(True),
			"contractualist.unforced": Assessment.exact(True),
			"contractualist.general": Assessment.exact(True),
		},
		definitions,
	)


def test_every_consistency_check_names_live_canonical_engines() -> None:
	live = set(DEFAULT_ENGINE_IDS)
	for check in DEFAULT_CONSISTENCY_CHECKS:
		assert set(check.engine_ids) <= live, check.check_id


def test_default_profile_runs_only_checks_with_available_inputs() -> None:
	result = MoralEngineRunner().run_case("trolley_multitradition", _multitradition_case())
	assert result.consistency_scope.checks_run == (
		"kantian_contractualist_divergence",
		"virtue_care_divergence",
		"rossian_uncertainty",
	)
	skipped = {
		item.check_id: (item.reason, item.detail)
		for item in result.consistency_scope.checks_skipped
	}
	assert skipped["utilitarian_rawlsian_tension"] == ("engine_undetermined", "rawlsian")


def test_subset_runs_only_the_checks_it_can() -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	result = runner.run_case("promise", _kantian_contractualist_case())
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


def test_rossian_check_uses_the_selected_profile_without_a_default_gate() -> None:
	# The check observes the selected engines; it no longer requires every
	# canonical default engine to be determined.
	decisions: list[EngineDecision] = []
	for engine_id in DEFAULT_ENGINE_IDS:
		if engine_id == "rawlsian":
			continue
		if engine_id == "rossian":
			value: Any = RossianMoralVerdict.NOT_OVERRIDDEN
		else:
			value = CareMoralValue.NEUTRAL
		decisions.append(_decision(engine_id, engine_id, value))
	check = next(
		item for item in DEFAULT_CONSISTENCY_CHECKS if item.check_id == "rossian_uncertainty"
	)
	notes, scope = run_consistency_checks(
		[check], decisions, AssessedCase.from_entries("seven", {}), "seven", DEFAULT_ENGINE_IDS
	)
	assert notes == ()
	assert scope.checks_run == ("rossian_uncertainty",)
	assert scope.checks_skipped == ()


def test_an_undetermined_engine_skips_its_checks() -> None:
	runner = MoralEngineRunner(select=["utilitarian", "rawlsian"])
	result = runner.run_case("empty", AssessedCase.from_entries("empty", {}))
	skipped = {item.check_id: item for item in result.consistency_scope.checks_skipped}
	assert skipped["utilitarian_rawlsian_tension"].reason == "engine_undetermined"
	assert skipped["utilitarian_rawlsian_tension"].detail == "utilitarian"


def test_an_undetermined_care_engine_skips_its_check() -> None:
	runner = MoralEngineRunner(select=["aristotelian", "ethics_of_care"])
	from morals import DesireAlignment

	aristotelian = builtin_engine_contract("aristotelian")
	case = AssessedCase.from_entries(
		"no_care_premises",
		{
			"aristotelian.action_mean": Assessment.exact(ActionMean.MEAN),
			"aristotelian.knowledge": Assessment.exact(True),
			"aristotelian.coercion": Assessment.exact(False),
			"aristotelian.for_its_own_sake": Assessment.exact(True),
			"aristotelian.stable_disposition": Assessment.exact(True),
			"aristotelian.desire_alignment": Assessment.exact(DesireAlignment.ALIGNED),
		},
		aristotelian.may_read + builtin_engine_contract("ethics_of_care").may_read,
	)
	result = runner.run_case("no_care_premises", case)
	skipped = {item.check_id: item for item in result.consistency_scope.checks_skipped}
	assert skipped["virtue_care_divergence"].reason == "engine_undetermined"
	assert skipped["virtue_care_divergence"].detail == "ethics_of_care"


def _decision(engine_id: str, display_name: str, value: Any) -> EngineDecision:
	return EngineDecision(engine_id, display_name, DecisionStatus.DETERMINED, value)


def test_an_incompatible_check_premise_is_skipped() -> None:
	conflicting = replace(PREMISE_NET_UTILITY, version="2")
	check = ConsistencyCheck(
		"probe_premise",
		("kantian",),
		(PREMISE_NET_UTILITY,),
		False,
		lambda decisions, source, action: None,
	)
	index = {key: PREMISE_DEFINITIONS[key] for key in PREMISE_DEFINITIONS}
	index[PREMISE_NET_UTILITY.key] = conflicting
	case = AssessedCase.from_entries("incompatible", {}, index)
	notes, scope = run_consistency_checks(
		[check],
		[_decision("kantian", "Kantian", KantianMoralValue.PERMISSIBLE)],
		case,
		"incompatible",
		("kantian",),
	)
	assert notes == ()
	assert scope.checks_run == ()
	assert scope.checks_skipped[0].reason == "premise_incompatible"
	assert scope.checks_skipped[0].detail == PREMISE_NET_UTILITY.key


def test_a_compatible_check_premise_definition_is_accepted() -> None:
	compatible = replace(PREMISE_NET_UTILITY, description="A reworded description.")
	index = {key: PREMISE_DEFINITIONS[key] for key in PREMISE_DEFINITIONS}
	index[PREMISE_NET_UTILITY.key] = compatible
	case = AssessedCase.from_entries(
		"compatible", {PREMISE_NET_UTILITY.key: Assessment.exact(1)}, index
	)
	check = ConsistencyCheck(
		"probe_premise",
		("kantian",),
		(PREMISE_NET_UTILITY,),
		False,
		lambda decisions, source, action: None,
	)
	notes, scope = run_consistency_checks(
		[check],
		[_decision("kantian", "Kantian", KantianMoralValue.PERMISSIBLE)],
		case,
		"compatible",
		("kantian",),
	)
	assert notes == ()
	assert scope.checks_run == ("probe_premise",)
	assert scope.checks_skipped == ()


def test_custom_engines_do_not_change_the_default_consensus_count() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Custom", CustomGoodEngine())
	result = runner.run_case("trolley_multitradition", _multitradition_case())
	assert "custom" in result.consistency_scope.selected_engines
	# The Rossian check observes the selected profile, including a custom engine.
	# It is not a default-engine consensus claim.
	assert "rossian_uncertainty" in result.consistency_scope.checks_run
	for note in result.consistency_notes:
		if note.check_id == "rossian_uncertainty":
			assert note.scope == "selected_profile"


def test_the_default_consensus_note_states_its_scope() -> None:
	check = next(
		item for item in DEFAULT_CONSISTENCY_CHECKS if item.check_id == "rossian_uncertainty"
	)
	decisions: list[EngineDecision] = []
	for index, engine_id in enumerate(DEFAULT_ENGINE_IDS):
		if engine_id == "rossian":
			value: Any = RossianMoralVerdict.JUDGMENT_REQUIRED
		elif index < 7:
			value = CareMoralValue.CARING
		else:
			value = CareMoralValue.NEUTRAL
		decisions.append(_decision(engine_id, engine_id, value))
	case = AssessedCase.from_entries("case", {})
	notes, scope = run_consistency_checks([check], decisions, case, "case", DEFAULT_ENGINE_IDS)
	assert scope.checks_run == ("rossian_uncertainty",)
	assert len(notes) == 1
	assert notes[0].scope == "selected_profile"
	assert "observation, not proof" in notes[0].message


def test_consistency_log_is_scoped_to_the_current_run() -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	runner.run_case("promise", _kantian_contractualist_case())
	assert runner.consistency_log
	runner.run_case("quiet", AssessedCase.from_entries("quiet", {}))
	assert runner.consistency_log == []


def test_checks_run_and_skipped_are_disjoint() -> None:
	result = MoralEngineRunner(select=["rawlsian"]).run_case(
		"rawlsian_only", _complete_case("trolley_switch")
	)
	assert result.consistency_scope.checks_run == ()
	assert {item.check_id for item in result.consistency_scope.checks_skipped} == set(CHECK_IDS)
