# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior checks for the typed moral context and its JSON manager."""

import json
from pathlib import Path

import pytest

from morals.moral_context import Consequences, ImpactSubject, MoralContext
from morals.moral_json import MoralContextManager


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
	context = MoralContext.from_json(str(path))
	assert context.consequences.individual_impact == {}


def test_effective_utility_discounts_by_time_horizon() -> None:
	from morals.moral_context import TimeHorizon

	assert Consequences(net_utility=100, time_horizon=TimeHorizon.SHORT).effective_utility() == 100
	assert Consequences(net_utility=100, time_horizon=TimeHorizon.MEDIUM).effective_utility() == 80
	assert Consequences(net_utility=100, time_horizon=TimeHorizon.LONG).effective_utility() == 60
