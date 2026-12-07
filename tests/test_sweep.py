# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Sensitivity analysis: discovery, domains, transitions, and stable runs."""

from __future__ import annotations

import json

import pytest

from morals import (
	SWEEP_SCHEMA_VERSION,
	Agent,
	AgentType,
	Consequences,
	MoralContext,
	Virtue,
	__version__,
	build_sweep_document,
	compare_premises,
	load_bundled_case,
	sweep_leaf_kind,
	sweepable_leaf_paths,
)
from morals.adapters.revision import engine_revision
from morals.adapters.sweep import integer_sweep_values

REGISTRY_ORDER = [
	"Kantian",
	"Utilitarian",
	"Aristotelian",
	"Contractualist",
	"Rossian",
	"Nietzschean",
	"Ethics of Care",
	"Rawlsian",
]

SWEEPABLE_PATHS = [
	"universalized_result.self_collapse",
	"universalized_result.contradiction_in_will",
	"consequences.net_flourishing",
	"consequences.net_utility",
	"consequences.power_expression",
	"consequences.time_horizon",
	"cooperative_outcome.stable",
	"cooperative_outcome.societal_trust_change",
	"trust_impact.breach",
	"agent.agent_type",
]


def _nietzschean_context(power_expression: int) -> MoralContext:
	"""Build a context the Nietzschean rule labels MASTER_GOOD or SLAVE_GOOD.

	Both verdicts map to the core value GOOD, so a sweep across them changes the
	verdict while keeping the same core classification.
	"""
	return MoralContext(
		action_description="An ordinary action.",
		consequences=Consequences(
			net_flourishing=1,
			net_utility=1,
			power_expression=power_expression,
		),
		agent=Agent(agent_type=AgentType.STRANGER, virtues=[Virtue.COURAGE], vices=[]),
	)


def test_sweepable_leaf_paths_are_the_scalar_premises() -> None:
	assert sweepable_leaf_paths() == SWEEPABLE_PATHS


def test_sweep_leaf_kind_reports_each_kind() -> None:
	assert sweep_leaf_kind("consequences.net_utility") == "integer"
	assert sweep_leaf_kind("universalized_result.self_collapse") == "boolean"
	assert sweep_leaf_kind("agent.agent_type") == "enum"
	assert sweep_leaf_kind("consequences.time_horizon") == "enum"


def test_sweep_leaf_kind_rejects_unknown_and_unsupported_paths() -> None:
	with pytest.raises(ValueError, match="Unknown premise path"):
		sweep_leaf_kind("nope")
	with pytest.raises(ValueError, match="Unknown premise path"):
		sweep_leaf_kind("consequences.net_utility.extra")
	for path in ("action_description", "agent.virtues", "consequences.individual_impact"):
		with pytest.raises(ValueError, match="Cannot sweep"):
			sweep_leaf_kind(path)


def test_sweep_document_shape_and_effective_premises() -> None:
	base = load_bundled_case("trolley_switch")
	document = build_sweep_document("trolley_switch", base, "consequences.net_utility", [-1, 0, 1])

	assert document["schema_version"] == SWEEP_SCHEMA_VERSION
	assert document["swept"] == {
		"path": "consequences.net_utility",
		"kind": "integer",
		"base_value": 4,
	}
	assert document["case"]["premises"] == base.to_dict()
	assert [point["value"] for point in document["points"]] == [-1, 0, 1]
	assert document["summary"]["evaluations"] == 3
	assert document["summary"]["engines"] == 8
	assert document["summary"]["stability_scope"] == "tested_values_only"
	assert document["engine"] == {"version": __version__, "revision": engine_revision()}

	for point in document["points"]:
		assert list(point["verdicts"]) == REGISTRY_ORDER
		assert point["premises"]["consequences"]["net_utility"] == point["value"]
		assert compare_premises(base.to_dict(), point["premises"]) == [
			{
				"path": "consequences.net_utility",
				"op": "changed",
				"left": 4,
				"right": point["value"],
			}
		]


def test_sweep_does_not_mutate_the_base_context() -> None:
	base = load_bundled_case("trolley_switch")
	before = json.loads(json.dumps(base.to_dict()))
	build_sweep_document("trolley_switch", base, "consequences.net_utility", [-5, 5])
	assert base.to_dict() == before


def test_boolean_and_enum_domains() -> None:
	base = load_bundled_case("trolley_switch")

	boolean_document = build_sweep_document(
		"boolean", base, "cooperative_outcome.stable", [False, True]
	)
	assert boolean_document["swept"]["kind"] == "boolean"
	assert [point["value"] for point in boolean_document["points"]] == [False, True]

	enum_document = build_sweep_document(
		"enum", base, "consequences.time_horizon", ["SHORT", "MEDIUM", "LONG"]
	)
	assert enum_document["swept"]["kind"] == "enum"
	assert [point["value"] for point in enum_document["points"]] == [
		"SHORT",
		"MEDIUM",
		"LONG",
	]


def test_known_transition_records_indices_and_core_change() -> None:
	document = build_sweep_document(
		"trolley_switch",
		load_bundled_case("trolley_switch"),
		"consequences.net_utility",
		[-2, -1, 0],
	)
	transition = next(
		entry for entry in document["transitions"] if entry["engine"] == "Utilitarian"
	)
	assert transition["from_index"] == 0
	assert transition["to_index"] == 1
	assert transition["from_value"] == -2
	assert transition["to_value"] == -1
	assert transition["from_verdict"] == "Impermissible"
	assert transition["to_verdict"] == "Permissible"
	assert transition["from_core"] == "BAD"
	assert transition["to_core"] == "GOOD"
	assert transition["core_changed"] is True


def test_value_only_transition_is_distinguished_from_core_change() -> None:
	document = build_sweep_document(
		"nietzschean",
		_nietzschean_context(0),
		"consequences.power_expression",
		[0, 4],
	)
	transition = next(
		entry for entry in document["transitions"] if entry["engine"] == "Nietzschean"
	)
	assert transition["from_verdict"] == "Slave Good"
	assert transition["to_verdict"] == "Master Good"
	assert transition["core_changed"] is False
	assert document["summary"]["value_only_transitions"] >= 1
	assert document["summary"]["core_transitions"] == 0


def test_duplicate_values_remain_distinct_points() -> None:
	document = build_sweep_document(
		"duplicate",
		load_bundled_case("trolley_switch"),
		"consequences.net_utility",
		[-2, -2, -1],
	)
	assert [point["value"] for point in document["points"]] == [-2, -2, -1]
	assert len(document["points"]) == 3
	transitions = [entry for entry in document["transitions"] if entry["engine"] == "Utilitarian"]
	assert transitions
	# The two identical -2 points collapse into one run, so the only boundary is
	# between index 1 and index 2, not between index 0 and index 1.
	assert all(entry["from_index"] == 1 and entry["to_index"] == 2 for entry in transitions)


def test_stable_runs_partition_every_engine() -> None:
	document = build_sweep_document(
		"runs",
		load_bundled_case("trolley_switch"),
		"consequences.net_utility",
		[-2, -1, 0, 1],
	)
	assert document["summary"]["evaluations"] == 4
	for engine_name in REGISTRY_ORDER:
		runs = [run for run in document["stable_runs"] if run["engine"] == engine_name]
		assert sum(run["count"] for run in runs) == 4
		assert runs[0]["start_index"] == 0
		assert runs[-1]["end_index"] == 3
		for previous, current in zip(runs, runs[1:]):
			assert current["start_index"] == previous["end_index"] + 1


def test_single_value_domain_has_no_transitions() -> None:
	document = build_sweep_document(
		"single",
		load_bundled_case("trolley_switch"),
		"consequences.net_utility",
		[3],
	)
	assert document["transitions"] == []
	assert len(document["stable_runs"]) == 8
	assert all(run["count"] == 1 for run in document["stable_runs"])
	assert document["summary"]["stable_engines"] == 8


def test_invalid_candidate_values_are_rejected_before_evaluation() -> None:
	base = load_bundled_case("trolley_switch")
	for value in (4.0, True, "four"):
		with pytest.raises(ValueError):
			build_sweep_document("bad", base, "consequences.net_utility", [value])
	with pytest.raises(ValueError):
		build_sweep_document("bad", base, "consequences.time_horizon", ["SOMETIME"])


def test_empty_and_oversized_domains_are_rejected() -> None:
	base = load_bundled_case("trolley_switch")
	with pytest.raises(ValueError):
		build_sweep_document("empty", base, "consequences.net_utility", [])
	with pytest.raises(ValueError):
		build_sweep_document("huge", base, "consequences.net_utility", [0] * 5001)


def test_an_oversized_lazy_range_is_rejected_before_materializing() -> None:
	base = load_bundled_case("trolley_switch")
	# ``len(range(0, 10**30))`` raises OverflowError. The adapter must reject it
	# from the length alone; building the list would exhaust memory.
	with pytest.raises(ValueError):
		build_sweep_document("huge", base, "consequences.net_utility", range(0, 10**30))


def test_integer_sweep_values_enforces_the_hard_ceiling() -> None:
	with pytest.raises(ValueError):
		integer_sweep_values(0, 10**30, 1)
	assert integer_sweep_values(0, 2, 1) == [0, 1, 2]
