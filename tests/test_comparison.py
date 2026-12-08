# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The case template, premise differences, and comparison document."""

from __future__ import annotations

import json

from morals import (
	COMPARISON_SCHEMA_VERSION,
	Agent,
	AgentType,
	Consequences,
	EthicsOfCareEngine,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TrustImpact,
	Virtue,
	build_case_template,
	build_comparison_document,
	compare_premises,
	load_bundled_case,
	validate_case,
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


def test_case_template_is_complete_valid_and_json_ready() -> None:
	template = build_case_template()
	assert validate_case(template) == []
	assert set(template) == {
		"action_description",
		"universalized_result",
		"consequences",
		"cooperative_outcome",
		"trust_impact",
		"agent",
		"duty_assessment",
	}
	assert template["consequences"]["individual_impact"] == {}
	# The template must round-trip through JSON like any saved case.
	assert json.loads(json.dumps(template)) == template


def test_identical_cases_have_no_premise_differences() -> None:
	context = load_bundled_case("trolley_switch")
	assert compare_premises(context.to_dict(), context.to_dict()) == []


def test_scalar_and_nested_differences_are_reported_at_leaf_paths() -> None:
	left = load_bundled_case("trolley_switch").to_dict()
	right = load_bundled_case("trolley_switch").to_dict()
	right["consequences"]["net_utility"] = 10
	right["consequences"]["individual_impact"]["AGENT"] = -9

	differences = {entry["path"]: entry for entry in compare_premises(left, right)}
	assert differences["consequences.net_utility"] == {
		"path": "consequences.net_utility",
		"op": "changed",
		"left": 4,
		"right": 10,
	}
	assert differences["consequences.individual_impact.AGENT"] == {
		"path": "consequences.individual_impact.AGENT",
		"op": "changed",
		"left": -2,
		"right": -9,
	}


def test_reordered_lists_are_a_difference_because_order_matters() -> None:
	left = {"agent": {"virtues": ["COURAGE", "JUSTICE"]}}
	right = {"agent": {"virtues": ["JUSTICE", "COURAGE"]}}
	assert compare_premises(left, right) == [
		{
			"path": "agent.virtues",
			"op": "changed",
			"left": ["COURAGE", "JUSTICE"],
			"right": ["JUSTICE", "COURAGE"],
		}
	]
	# The same entries in the same order are identical, including multiplicity.
	assert compare_premises({"v": ["A", "A"]}, {"v": ["A", "A"]}) == []
	assert compare_premises({"v": ["A", "A"]}, {"v": ["A"]}) != []


def test_added_and_removed_keys_are_reported() -> None:
	left = {"a": 1, "b": 2}
	right = {"a": 1, "c": 3}
	assert compare_premises(left, right) == [
		{"path": "b", "op": "removed", "left": 2},
		{"path": "c", "op": "added", "right": 3},
	]


def test_comparison_verdicts_follow_the_runner_registry_order() -> None:
	context = load_bundled_case("trolley_switch")
	document = build_comparison_document("left", context, "right", context)
	assert [entry["engine"] for entry in document["verdicts"]] == REGISTRY_ORDER
	assert document["schema_version"] == COMPARISON_SCHEMA_VERSION


def _nietzschean_context(power_expression: int) -> MoralContext:
	"""Build a context the Nietzschean rule labels MASTER_GOOD or SLAVE_GOOD.

	Both verdicts map to the core value GOOD, so the pair changes the verdict
	while keeping the same core classification.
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


def test_comparison_distinguishes_a_value_change_from_a_core_change() -> None:
	master = build_comparison_document(
		"master", _nietzschean_context(4), "slave", _nietzschean_context(0)
	)
	nietzschean = next(entry for entry in master["verdicts"] if entry["engine"] == "Nietzschean")
	assert nietzschean["left"]["value"] == "Master Good"
	assert nietzschean["right"]["value"] == "Slave Good"
	assert nietzschean["value_changed"] is True
	assert nietzschean["core_changed"] is False
	assert master["summary"]["value_changed_only"] >= 1

	core = build_comparison_document(
		"switch",
		load_bundled_case("trolley_switch"),
		"bridge",
		load_bundled_case("trolley_fat_man"),
	)
	kantian = next(entry for entry in core["verdicts"] if entry["engine"] == "Kantian")
	assert kantian["value_changed"] is True
	assert kantian["core_changed"] is True
	assert core["summary"]["core_changed"] >= 1


def _care_context(relationships: list[RelationshipType]) -> MoralContext:
	return MoralContext(
		action_description="An ordinary action.",
		consequences=Consequences(net_flourishing=0, net_utility=0, power_expression=0),
		trust_impact=TrustImpact(
			breach=False,
			relationships_affected=relationships,
			impact_type=[RelationshipImpact.NURTURES],
		),
	)


def test_relationship_order_changes_the_ethics_of_care_verdict() -> None:
	"""Pin a known numerical limitation of the care engine.

	Both contexts hold the same six relationships (five ``CITIZEN_STATE`` and one
	``COMMUNITY_MEMBER``) with the same impact. Because the engine adds the
	floating-point weights in list order and then truncates the total, one order
	yields 2 and the other yields 1. That is an artifact of the implementation,
	not an intended philosophical property; the algorithm is unchanged. The
	comparison must treat the reorder as a real premise change, and the endpoints
	must see different verdicts.
	"""
	five_citizens = [RelationshipType.CITIZEN_STATE] * 5
	last = _care_context(five_citizens + [RelationshipType.COMMUNITY_MEMBER])
	first = _care_context([RelationshipType.COMMUNITY_MEMBER] + five_citizens)

	engine = EthicsOfCareEngine()
	assert engine.evaluate("last", last).name == "CARING"
	assert engine.evaluate("first", first).name == "NEUTRAL"

	document = build_comparison_document("last", last, "first", first)
	care = next(entry for entry in document["verdicts"] if entry["engine"] == "Ethics of Care")
	assert care["left"]["value"] == "Caring"
	assert care["right"]["value"] == "Neutral"
	assert care["core_changed"] is True
	assert document["premise_diff"] == [
		{
			"path": "trust_impact.relationships_affected",
			"op": "changed",
			"left": [
				relationship.name for relationship in last.trust_impact.relationships_affected
			],
			"right": [
				relationship.name for relationship in first.trust_impact.relationships_affected
			],
		}
	]


def test_comparison_snapshots_each_default_side_consistency_notes() -> None:
	left = load_bundled_case("trolley_switch")
	right = load_bundled_case("trolley_fat_man")
	document = build_comparison_document("left", left, "right", right)
	assert document["consistency"]["left"] == []
	assert any("action 'right'" in note for note in document["consistency"]["right"])

	reversed_document = build_comparison_document("left", right, "right", left)
	assert any("action 'left'" in note for note in reversed_document["consistency"]["left"])
	assert reversed_document["consistency"]["right"] == []


def test_comparison_snapshots_each_selected_side_consistency_notes() -> None:
	left = load_bundled_case("trolley_switch")
	right = load_bundled_case("trolley_fat_man")
	document = build_comparison_document("left", left, "right", right, ["utilitarian", "rawlsian"])
	assert document["consistency"]["left"] == []
	assert any("action 'right'" in note for note in document["consistency"]["right"])

	reversed_document = build_comparison_document(
		"left", right, "right", left, ["utilitarian", "rawlsian"]
	)
	assert any("action 'left'" in note for note in reversed_document["consistency"]["left"])
	assert reversed_document["consistency"]["right"] == []


def test_comparison_keeps_different_notes_on_both_sides() -> None:
	left = load_bundled_case("trolley_fat_man")
	right = load_bundled_case("report_misaddressed")
	for engine_ids in (None, ["kantian", "contractualist", "utilitarian", "rawlsian"]):
		document = build_comparison_document("left", left, "right", right, engine_ids)
		assert any(
			"Utilitarian-Rawlsian tension" in note for note in document["consistency"]["left"]
		)
		assert any(
			"Kantian-Contractualist divergence" in note for note in document["consistency"]["right"]
		)
		assert document["consistency"]["left"] != document["consistency"]["right"]
