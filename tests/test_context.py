# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior checks for the typed moral context and its JSON manager."""

import json
from pathlib import Path

import pytest

from morals import Consequences, ImpactSubject, MoralContext, MoralContextManager, TimeHorizon
from morals.adapters import context_from_json


def test_list_contexts_is_sorted(tmp_path: Path) -> None:
	for name in ("zulu", "alpha", "mike"):
		(tmp_path / f"{name}.json").write_text("{}", encoding="utf-8")
	manager = MoralContextManager(tmp_path)
	assert manager.list_contexts() == ["alpha", "mike", "zulu"]


def test_consequences_rejects_non_integer_individual_impact() -> None:
	with pytest.raises(TypeError, match="individual_impact"):
		Consequences(individual_impact={ImpactSubject.FRIEND: "bad"})  # type: ignore[dict-item]


def test_consequences_rejects_non_subject_individual_impact_key() -> None:
	with pytest.raises(TypeError, match="individual_impact"):
		Consequences(individual_impact={"FRIEND": 1})  # type: ignore[dict-item]


def test_missing_individual_impact_defaults_to_empty(tmp_path: Path) -> None:
	payload = {
		"action_description": "A test action.",
		"universalized_result": {
			"self_collapse": False,
			"contradiction_in_will": False,
		},
		"consequences": {
			"net_flourishing": 0,
			"net_utility": 0,
			"power_expression": 0,
			"time_horizon": "MEDIUM",
		},
		"cooperative_outcome": {
			"stable": True,
			"societal_trust_change": 0,
		},
		"trust_impact": {
			"breach": False,
			"relationships_affected": [],
			"impact_type": [],
		},
		"agent": {
			"agent_type": "STRANGER",
			"virtues": [],
			"vices": [],
		},
		"duty_assessment": {
			"duties_upheld": [],
			"duties_violated": [],
		},
	}
	path = tmp_path / "case.json"
	path.write_text(json.dumps(payload), encoding="utf-8")
	context = context_from_json(str(path))
	assert context.consequences.individual_impact == {}


def test_effective_utility_discounts_by_time_horizon() -> None:
	assert Consequences(net_utility=100, time_horizon=TimeHorizon.SHORT).effective_utility() == 100
	assert Consequences(net_utility=100, time_horizon=TimeHorizon.MEDIUM).effective_utility() == 80
	assert Consequences(net_utility=100, time_horizon=TimeHorizon.LONG).effective_utility() == 60


def test_manager_rejects_names_that_are_paths(tmp_path: Path) -> None:
	manager = MoralContextManager(tmp_path / "data")
	for name in ("", ".", "..", "../outside", "subdir/case", "/tmp/outside"):
		with pytest.raises(ValueError, match="context name"):
			manager.save_context(MoralContext(), name)
		with pytest.raises(ValueError, match="context name"):
			manager.load_context(name)
		with pytest.raises(ValueError, match="context name"):
			manager.context_exists(name)


def test_manager_rejects_a_symlink_that_escapes_the_data_directory(tmp_path: Path) -> None:
	data = tmp_path / "data"
	data.mkdir()
	outside = tmp_path / "outside.json"
	outside.write_text("{}", encoding="utf-8")
	(data / "escape.json").symlink_to(outside)
	manager = MoralContextManager(data)

	with pytest.raises(ValueError, match="must stay inside"):
		manager.load_context("escape")
	with pytest.raises(ValueError, match="must stay inside"):
		manager.save_context(MoralContext(), "escape")
	with pytest.raises(ValueError, match="must stay inside"):
		manager.context_exists("escape")
	assert manager.list_contexts() == []
	assert outside.read_text(encoding="utf-8") == "{}"


def test_manager_accepts_ordinary_single_component_names(tmp_path: Path) -> None:
	manager = MoralContextManager(tmp_path / "data")
	manager.save_context(MoralContext(), "my case.v1")
	assert manager.context_exists("my case.v1")
	assert manager.list_contexts() == ["my case.v1"]
	assert manager.load_context("my case.v1").action_description


def test_manager_does_not_list_json_directories(tmp_path: Path) -> None:
	(tmp_path / "directory.json").mkdir()
	manager = MoralContextManager(tmp_path)
	assert manager.list_contexts() == []
