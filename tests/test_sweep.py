# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Sensitivity analysis: discovery, domains, transitions, and stable runs."""

from __future__ import annotations

import pytest

from morals import (
	SWEEP_KEYED_SCHEMA_VERSION,
	Agent,
	AgentType,
	AssessedCase,
	Assessment,
	ComparisonCompleteness,
	Consequences,
	KantianMotive,
	MoralContext,
	MoralEngineRunner,
	UtilitarianAggregationRule,
	UtilitarianValueTheory,
	Virtue,
	build_keyed_sweep_document,
	builtin_engine_contract,
	sweep_leaf_kind,
	sweepable_leaf_paths,
)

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


def _utilitarian_case(net_utility: int = 0) -> AssessedCase:
	contract = builtin_engine_contract("utilitarian")
	return AssessedCase.from_entries(
		"utilitarian",
		{
			"consequences.net_utility": Assessment.exact(net_utility),
			"utilitarian.alternative_utilities": Assessment.exact((0,)),
			"utilitarian.comparison_completeness": Assessment.exact(
				ComparisonCompleteness.COMPLETE
			),
			"utilitarian.value_theory": Assessment.exact(UtilitarianValueTheory.HEDONISTIC),
			"utilitarian.aggregation_rule": Assessment.exact(UtilitarianAggregationRule.TOTAL),
		},
		contract.may_read,
	)


def _kantian_case() -> AssessedCase:
	contract = builtin_engine_contract("kantian")
	return AssessedCase.from_entries(
		"kantian",
		{
			"kantian.maxim_fails_conception": Assessment.exact(False),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.INCLINATION),
		},
		contract.may_read,
	)


def test_sweep_document_shape_and_effective_premises() -> None:
	base = _utilitarian_case(0)
	runner = MoralEngineRunner(select=["utilitarian"])
	document = build_keyed_sweep_document(base, "consequences.net_utility", [-1, 0, 1], runner)

	assert document["schema_version"] == SWEEP_KEYED_SCHEMA_VERSION
	assert document["document"] == "keyed-sweep"
	assert document["swept"] == {
		"key": "consequences.net_utility",
		"kind": "integer",
		"base_value": 0,
		"base_assessed": True,
	}
	assert [point["value"] for point in document["points"]] == [-1, 0, 1]
	assert document["summary"]["evaluations"] == 3
	assert document["summary"]["engines"] == 1
	assert document["summary"]["stability_scope"] == "tested_values_only"

	for point in document["points"]:
		assert list(point["verdicts"]) == ["Utilitarian"]
		assert point["assessment"]["premises"]["consequences.net_utility"] == {
			"value": point["value"]
		}
		assert base.entries["consequences.net_utility"].value == 0


def test_sweep_does_not_mutate_the_base_case() -> None:
	base = _utilitarian_case(0)
	runner = MoralEngineRunner(select=["utilitarian"])
	build_keyed_sweep_document(base, "consequences.net_utility", [-5, 5], runner)
	assert base.entries["consequences.net_utility"].value == 0
	assert len(base.entries) == 5


def test_boolean_and_enum_domains() -> None:
	boolean_runner = MoralEngineRunner(select=["kantian"])
	boolean_document = build_keyed_sweep_document(
		_kantian_case(),
		"kantian.maxim_fails_conception",
		[False, True],
		boolean_runner,
	)
	assert boolean_document["swept"]["kind"] == "boolean"
	assert [point["value"] for point in boolean_document["points"]] == [False, True]

	enum_runner = MoralEngineRunner(select=["utilitarian"])
	enum_document = build_keyed_sweep_document(
		_utilitarian_case(),
		"utilitarian.comparison_completeness",
		["COMPLETE", "PARTIAL", "UNSPECIFIED"],
		enum_runner,
	)
	assert enum_document["swept"]["kind"] == "enum"
	assert [point["value"] for point in enum_document["points"]] == [
		"COMPLETE",
		"PARTIAL",
		"UNSPECIFIED",
	]


def test_known_transition_records_indices_and_core_change() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	document = build_keyed_sweep_document(
		_utilitarian_case(0), "consequences.net_utility", [-1, 0, 1], runner
	)
	transition = next(
		entry for entry in document["transitions"] if entry["engine"] == "Utilitarian"
	)
	assert transition["from_index"] == 0
	assert transition["to_index"] == 1
	assert transition["from_value"] == -1
	assert transition["to_value"] == 0
	assert transition["from_verdict"] == "Suboptimal"
	assert transition["to_verdict"] == "Tied_Optimal"
	assert transition["from_core"] == "BAD"
	assert transition["to_core"] == "GOOD"
	assert transition["core_changed"] is True


def test_value_only_transition_is_distinguished_from_core_change() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	document = build_keyed_sweep_document(
		_utilitarian_case(0), "consequences.net_utility", [0, 1], runner
	)
	transition = document["transitions"][0]
	assert transition["from_verdict"] == "Tied_Optimal"
	assert transition["to_verdict"] == "Optimal"
	assert transition["core_changed"] is False
	assert document["summary"]["value_only_transitions"] == 1
	assert document["summary"]["core_transitions"] == 0


def test_duplicate_values_remain_distinct_points() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	document = build_keyed_sweep_document(
		_utilitarian_case(0), "consequences.net_utility", [0, 0, 1], runner
	)
	assert [point["value"] for point in document["points"]] == [0, 0, 1]
	assert len(document["points"]) == 3
	transitions = document["transitions"]
	assert transitions
	# The two identical zero points collapse into one run, so the only boundary
	# is between index 1 and index 2, not between index 0 and index 1.
	assert all(entry["from_index"] == 1 and entry["to_index"] == 2 for entry in transitions)


def test_stable_runs_partition_every_engine() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	document = build_keyed_sweep_document(
		_utilitarian_case(0), "consequences.net_utility", [-2, -1, 0, 1], runner
	)
	assert document["summary"]["evaluations"] == 4
	runs = [run for run in document["stable_runs"] if run["engine"] == "Utilitarian"]
	assert sum(run["count"] for run in runs) == 4
	assert runs[0]["start_index"] == 0
	assert runs[-1]["end_index"] == 3
	for previous, current in zip(runs, runs[1:]):
		assert current["start_index"] == previous["end_index"] + 1


def test_single_value_domain_has_no_transitions() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	document = build_keyed_sweep_document(
		_utilitarian_case(0), "consequences.net_utility", [3], runner
	)
	assert document["transitions"] == []
	assert len(document["stable_runs"]) == 1
	assert all(run["count"] == 1 for run in document["stable_runs"])
	assert document["summary"]["stable_engines"] == 1


def test_invalid_candidate_values_are_rejected_before_evaluation() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	for value in (4.0, True, "four"):
		with pytest.raises((TypeError, ValueError)):
			build_keyed_sweep_document(
				_utilitarian_case(0), "consequences.net_utility", [value], runner
			)
	with pytest.raises((TypeError, ValueError)):
		build_keyed_sweep_document(
			_utilitarian_case(0),
			"utilitarian.comparison_completeness",
			["SOMETIME"],
			runner,
		)
