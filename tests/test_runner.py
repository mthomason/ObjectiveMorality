# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Runner state, extension, and consistency-check behavior.

The default runner now evaluates the canonical 28-engine profile. A version-1
``MoralContext`` is only complete for engines that still bind classic premises,
so the consistency and selection tests use assessed cases built from the live
engine contracts.
"""

from typing import Any

import pytest

from morals import (
	DEFAULT_ENGINE_REGISTRY,
	ActionMean,
	AristotelianCharacterState,
	AssessedCase,
	Assessment,
	CareMoralValue,
	ComplaintReasonableness,
	ComplaintStanding,
	DesireAlignment,
	ImpactSubject,
	KantianMoralVerdict,
	KantianMotive,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	RelationshipImpact,
	RelationshipType,
	builtin_engine_contract,
)

DEFAULT_ENGINES = [registration.contract.display_name for registration in DEFAULT_ENGINE_REGISTRY]


class AlwaysPermissibleEngine(MoralEngine[MoralContext, PhilosophicalMoralValue]):
	"""A tiny custom legacy engine used to test registration."""

	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		return KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION


def _definitions(*engine_ids: str) -> tuple[Any, ...]:
	definitions: list[Any] = []
	for engine_id in engine_ids:
		definitions.extend(builtin_engine_contract(engine_id).may_read)
	return tuple(definitions)


def _kantian_contractualist_case() -> AssessedCase:
	"""Build a case where Kantian says BAD and Contractualist says GOOD."""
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
		_definitions("kantian", "contractualist"),
	)


def _virtue_care_case() -> AssessedCase:
	"""Build a case where the corrected Aristotelian says VIRTUOUS and care says UNCARING."""
	return AssessedCase.from_entries(
		"exploit_friend",
		{
			"aristotelian.action_mean": Assessment.exact(ActionMean.MEAN),
			"aristotelian.knowledge": Assessment.exact(True),
			"aristotelian.coercion": Assessment.exact(False),
			"aristotelian.for_its_own_sake": Assessment.exact(True),
			"aristotelian.stable_disposition": Assessment.exact(True),
			"aristotelian.desire_alignment": Assessment.exact(DesireAlignment.ALIGNED),
			"trust_impact.impact_type": Assessment.exact((RelationshipImpact.EXPLOITS,)),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.FRIEND_FRIEND,)
			),
			"consequences.individual_impact": Assessment.exact({ImpactSubject.FRIEND: -2}),
		},
		_definitions("aristotelian", "ethics_of_care"),
	)


def test_default_engine_order_is_stable() -> None:
	assert list(MoralEngineRunner().engines) == DEFAULT_ENGINES


def test_runner_instances_have_separate_consistency_logs() -> None:
	case = _kantian_contractualist_case()
	first = MoralEngineRunner(select=["kantian", "contractualist"])
	first.run_case("promise", case)
	assert first.consistency_log, "expected the Kantian-Contractualist check to fire"

	second = MoralEngineRunner(select=["kantian", "contractualist"])
	assert second.consistency_log == []


def test_register_engine_only_changes_one_runner() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Custom", AlwaysPermissibleEngine())
	assert "Custom" in runner.engines
	assert "Custom" not in MoralEngineRunner().engines
	assert "Custom" not in MoralEngineRunner.engines


def test_register_engine_rejects_duplicate_names() -> None:
	runner = MoralEngineRunner()
	with pytest.raises(ValueError, match="already registered"):
		runner.register_engine("Kantian", AlwaysPermissibleEngine())


def test_virtue_care_check_fires_for_a_close_relationship() -> None:
	case = _virtue_care_case()
	runner = MoralEngineRunner(select=["aristotelian", "ethics_of_care"])
	result = runner.run_case("exploit_friend", case)

	assert result.decision("aristotelian").value is AristotelianCharacterState.VIRTUOUS
	assert result.decision("ethics_of_care").value is CareMoralValue.UNCARING
	assert any("Virtue-Care divergence" in entry for entry in runner.consistency_log)


def test_virtue_care_check_is_skipped_when_care_is_not_selected() -> None:
	case = _virtue_care_case()
	runner = MoralEngineRunner(select=["aristotelian"])
	result = runner.run_case("exploit_friend", case)

	assert result.decision("aristotelian").value is AristotelianCharacterState.VIRTUOUS
	assert not any("Virtue-Care divergence" in entry for entry in runner.consistency_log)
	assert "virtue_care_divergence" not in result.consistency_scope.checks_run


def test_result_entries_have_the_public_shape() -> None:
	runner = MoralEngineRunner({"Custom": AlwaysPermissibleEngine()})
	results = runner.run_engines("trolley_switch", MoralContext())
	assert list(results) == ["Custom"]
	for entry in results.values():
		assert set(entry) == {"value_obj", "value_str", "quality", "core"}
		assert isinstance(entry["value_obj"], PhilosophicalMoralValue)
		assert isinstance(entry["value_str"], str)
		assert isinstance(entry["quality"], str)
		assert isinstance(entry["core"], MoralValue)
