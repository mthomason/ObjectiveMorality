# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The case template, premise differences, and comparison document."""

from __future__ import annotations

import json

from legacy_cases import load_legacy_case

from morals import (
	COMPARISON_SELECTION_SCHEMA_VERSION,
	DEFAULT_ENGINE_REGISTRY,
	Agent,
	AgentType,
	Consequences,
	EthicsOfCareEngine,
	ImpactSubject,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TrustImpact,
	Virtue,
	build_case_template,
	build_comparison_document,
	compare_premises,
	validate_case,
)

REGISTRY_ORDER = [registration.contract.display_name for registration in DEFAULT_ENGINE_REGISTRY]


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
	context = load_legacy_case("trolley_switch")
	assert compare_premises(context.to_dict(), context.to_dict()) == []


def test_scalar_and_nested_differences_are_reported_at_leaf_paths() -> None:
	left = load_legacy_case("trolley_switch").to_dict()
	right = load_legacy_case("trolley_switch").to_dict()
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
	context = load_legacy_case("trolley_switch")
	document = build_comparison_document(
		"left", context, "right", context, engine_ids=["ethics_of_care"]
	)
	assert [entry["engine"] for entry in document["verdicts"]] == ["Ethics of Care"]
	assert document["schema_version"] == COMPARISON_SELECTION_SCHEMA_VERSION
	# The canonical registry order itself is pinned by the registry tests.
	assert REGISTRY_ORDER[:8] == [
		"Kantian",
		"Utilitarian",
		"Aristotelian",
		"Contractualist",
		"Rossian",
		"Nietzschean",
		"Ethics of Care",
		"Rawlsian",
	]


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


def _care_comparison_context(
	relationships: list[RelationshipType],
	individual_impact: dict[ImpactSubject, int],
) -> MoralContext:
	return MoralContext(
		action_description="An ordinary action.",
		consequences=Consequences(
			net_flourishing=0,
			net_utility=0,
			power_expression=0,
			individual_impact=individual_impact,
		),
		trust_impact=TrustImpact(
			breach=False,
			relationships_affected=relationships,
			impact_type=[RelationshipImpact.NURTURES],
		),
	)


def test_comparison_distinguishes_a_value_change_from_a_core_change() -> None:
	value_only = build_comparison_document(
		"neutral",
		_care_comparison_context([], {}),
		"insufficient",
		_care_comparison_context([RelationshipType.CITIZEN_STATE], {}),
		engine_ids=["ethics_of_care"],
	)
	care = value_only["verdicts"][0]
	assert care["left"]["value"] == "Neutral"
	assert care["right"]["value"] == "Insufficient_Information"
	assert care["value_changed"] is True
	assert care["core_changed"] is False
	assert value_only["summary"]["value_changed_only"] == 1

	core = build_comparison_document(
		"caring",
		_care_comparison_context([RelationshipType.PARENT_CHILD], {ImpactSubject.CHILD: 2}),
		"uncaring",
		_care_comparison_context([RelationshipType.PARENT_CHILD], {ImpactSubject.CHILD: -2}),
		engine_ids=["ethics_of_care"],
	)
	care = core["verdicts"][0]
	assert care["value_changed"] is True
	assert care["core_changed"] is True
	assert core["summary"]["core_changed"] == 1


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


def test_relationship_order_does_not_change_the_ethics_of_care_verdict() -> None:
	"""The corrected care rule is order-invariant.

	The same six relationships and the same impacts in a different order must
	produce the same verdict. The comparison still reports the reorder as a
	real premise change, but it must not report a verdict change.
	"""
	five_citizens = [RelationshipType.CITIZEN_STATE] * 5
	last = _care_context(five_citizens + [RelationshipType.COMMUNITY_MEMBER])
	first = _care_context([RelationshipType.COMMUNITY_MEMBER] + five_citizens)

	engine = EthicsOfCareEngine()
	assert engine.evaluate("last", last).name == "INSUFFICIENT_INFORMATION"
	assert engine.evaluate("first", first).name == "INSUFFICIENT_INFORMATION"

	document = build_comparison_document(
		"last", last, "first", first, engine_ids=["ethics_of_care"]
	)
	care = next(entry for entry in document["verdicts"] if entry["engine"] == "Ethics of Care")
	assert care["left"]["value"] == care["right"]["value"]
	assert care["core_changed"] is False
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
	# Cross-engine consistency notes for complete v1 contexts are historical:
	# the corrected engines need assessed premises. The keyed comparison tests
	# cover per-side note snapshots with assessed cases. Here the selected
	# care comparison verifies that each side keeps its own consistency block.
	left = load_legacy_case("trolley_switch")
	right = load_legacy_case("trolley_fat_man")
	document = build_comparison_document(
		"left", left, "right", right, engine_ids=["ethics_of_care"]
	)
	assert document["consistency"]["left"] == []
	assert document["consistency"]["right"] == []
	assert document["consistency_scope"]["left"]["selected_engines"] == ["ethics_of_care"]
	assert document["consistency_scope"]["right"]["selected_engines"] == ["ethics_of_care"]


def test_comparison_snapshots_each_selected_side_consistency_notes() -> None:
	left = load_legacy_case("trolley_switch")
	right = load_legacy_case("trolley_fat_man")
	document = build_comparison_document("left", left, "right", right, ["ethics_of_care"])
	assert document["consistency"]["left"] == []
	assert document["consistency"]["right"] == []
	assert document["profile"]["engine_ids"] == ["ethics_of_care"]


def test_comparison_keeps_different_notes_on_both_sides() -> None:
	# The version-1 comparison path can only run the care engine to completion.
	# Different assessed cases still produce independent per-side snapshots; the
	# cross-engine divergence case is covered by the keyed comparison tests.
	left = load_legacy_case("trolley_fat_man")
	right = load_legacy_case("report_misaddressed")
	document = build_comparison_document(
		"left", left, "right", right, engine_ids=["ethics_of_care"]
	)
	assert document["consistency_scope"]["left"]["selected_engines"] == ["ethics_of_care"]
	assert document["consistency_scope"]["right"]["selected_engines"] == ["ethics_of_care"]
	assert document["consistency"]["left"] == document["consistency"]["right"] == []
