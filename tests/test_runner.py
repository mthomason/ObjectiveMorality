# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Runner state, extension, and consistency-check behavior."""

from pathlib import Path

import pytest

from morals.moral_context import (
	Agent,
	AgentType,
	Consequences,
	CooperativeOutcome,
	DutyAssessment,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	TrustImpact,
	UniversalizedResult,
	Virtue,
)
from morals.moral_engine import MoralEngine, MoralEngineRunner
from morals.moral_json import MoralContextManager
from morals.moral_value import (
	AristotelianMoralValue,
	CareMoralValue,
	KantianMoralValue,
	MoralValue,
	PhilosophicalMoralValue,
)

DEFAULT_ENGINES = [
	"Kantian",
	"Utilitarian",
	"Aristotelian",
	"Contractualist",
	"Rossian",
	"Nietzschean",
	"Ethics of Care",
	"Rawlsian",
]


class AlwaysPermissibleEngine(MoralEngine):
	"""A tiny custom engine used to test registration."""

	def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue:
		return KantianMoralValue.PERMISSIBLE


def virtue_care_context(agent_type: AgentType) -> MoralContext:
	"""Build a context where Aristotle says VIRTUOUS and Care says UNCARING."""
	return MoralContext(
		action_description="Exploited a close relationship while appearing virtuous.",
		universalized_result=UniversalizedResult(),
		consequences=Consequences(
			net_flourishing=10,
			net_utility=10,
			time_horizon=TimeHorizon.MEDIUM,
		),
		cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=0),
		trust_impact=TrustImpact(
			breach=True,
			relationships_affected=[RelationshipType.FRIEND_FRIEND],
			impact_type=[RelationshipImpact.EXPLOITS],
		),
		agent=Agent(agent_type=agent_type, virtues=[Virtue.LOYALTY], vices=[]),
		duty_assessment=DutyAssessment(),
	)


def test_default_engine_order_is_stable() -> None:
	assert list(MoralEngineRunner().engines) == DEFAULT_ENGINES


def test_runner_instances_have_separate_consistency_logs() -> None:
	context = MoralContext(
		action_description="Took a private benefit while eroding public trust.",
		consequences=Consequences(net_flourishing=10, net_utility=10),
		cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=-1),
	)
	first = MoralEngineRunner()
	first.run_engines("private_benefit", context)
	assert first.consistency_log, "expected the Utilitarian-Rawlsian check to fire"

	second = MoralEngineRunner()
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
	context = virtue_care_context(AgentType.FRIEND)
	runner = MoralEngineRunner()
	results = runner.run_engines("exploit_friend", context)

	assert results["Aristotelian"]["value_obj"] == AristotelianMoralValue.VIRTUOUS
	assert results["Ethics of Care"]["value_obj"] == CareMoralValue.UNCARING
	assert any("Virtue-Care divergence" in entry for entry in runner.consistency_log)


def test_virtue_care_check_ignores_strangers() -> None:
	context = virtue_care_context(AgentType.STRANGER)
	runner = MoralEngineRunner()
	results = runner.run_engines("exploit_stranger", context)

	assert results["Aristotelian"]["value_obj"] == AristotelianMoralValue.VIRTUOUS
	assert results["Ethics of Care"]["value_obj"] == CareMoralValue.UNCARING
	assert not any("Virtue-Care divergence" in entry for entry in runner.consistency_log)


def test_result_entries_have_the_public_shape() -> None:
	runner = MoralEngineRunner()
	results = runner.run_engines("trolley_switch", _load("trolley_switch"))
	assert list(results) == DEFAULT_ENGINES
	for entry in results.values():
		assert set(entry) == {"value_obj", "value_str", "quality", "core"}
		assert isinstance(entry["value_obj"], PhilosophicalMoralValue)
		assert isinstance(entry["value_str"], str)
		assert isinstance(entry["quality"], str)
		assert isinstance(entry["core"], MoralValue)


def _load(name: str) -> MoralContext:
	root = Path(__file__).resolve().parents[1]
	return MoralContextManager(root / "moral_data").load_context(name)
