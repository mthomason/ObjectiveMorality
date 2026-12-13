# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""om_compare: side-by-side rows, edits, provenance, and validation."""

import copy
import json
from typing import Any, cast

from conftest import call_tool, error_payload, result_text
from morals import (
	case_document_from_input,
	load_public_document_case,
	normalize_keyed_case,
)

_ENGINES = ["kantian", "utilitarian", "rawlsian"]


def _row(payload: dict[str, Any], engine_id: str) -> dict[str, Any]:
	for row in payload["engines"]:
		if row["engine_id"] == engine_id:
			return cast(dict[str, Any], row)
	raise AssertionError(engine_id)


def test_two_trolley_cases_show_changed_unchanged_and_inapplicable_rows() -> None:
	result = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_multitradition"},
			"right": {"name": "trolley_bridge_multitradition"},
			"engines": _ENGINES,
		},
	)
	assert not result.is_error
	payload = result.structured_content
	assert payload is not None
	assert payload["tool"] == "om_compare"
	kantian = _row(payload, "kantian")
	assert kantian["comparable"] is True
	assert kantian["value_changed"] is True
	assert kantian["left"]["verdict"] == "Permissible From Inclination"
	assert kantian["right"]["verdict"] == "Impermissible Perfect Duty"
	assert "explanation" in kantian["left"]
	assert "explanation" in kantian["right"]
	utilitarian = _row(payload, "utilitarian")
	assert utilitarian["comparable"] is True
	assert utilitarian["value_changed"] is False
	assert "explanation" not in utilitarian["left"]
	rawlsian = _row(payload, "rawlsian")
	assert rawlsian["comparable"] is False
	assert rawlsian["left"]["status"] == "undetermined"
	assert rawlsian["right"]["status"] == "undetermined"
	assert payload["summary"]["engines"] == 3
	assert payload["summary"]["value_changed"] == 1
	assert payload["summary"]["unchanged"] == 1
	assert payload["summary"]["either_undetermined"] == 1
	assert "unchanged" in payload["text"]
	assert "does not claim" in payload["text"] or "not proof" in payload["text"]

	premise_keys = {diff["key"] for diff in payload["premise_diff"]}
	assert "kantian.humanity_used_merely_as_means" in premise_keys
	assert "consequences.net_utility" not in premise_keys


def test_one_premise_edit_changes_the_utilitarian_verdict_and_returns_the_case() -> None:
	result = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_multitradition"},
			"edits": [{"key": "consequences.net_utility", "value": -1}],
			"engines": ["kantian", "utilitarian"],
			"return_edited_case": True,
		},
	)
	assert not result.is_error
	payload = result.structured_content
	assert payload is not None
	assert [edit["key"] for edit in payload["edited_premises"]] == ["consequences.net_utility"]
	edit = payload["edited_premises"][0]
	assert edit["before"] == {"value": 4}
	assert edit["after"] == {"value": -1}
	utilitarian = _row(payload, "utilitarian")
	assert utilitarian["left"]["verdict"] == "Optimal"
	assert utilitarian["right"]["verdict"] == "Suboptimal"
	assert utilitarian["value_changed"] is True
	assert utilitarian["edited_keys_reported_decisive"] == ["consequences.net_utility"]
	assert "net good 0" in utilitarian["right"]["explanation"]
	kantian = _row(payload, "kantian")
	assert kantian["value_changed"] is False
	assert payload["edited_case"]["premises"]["consequences.net_utility"] == {"value": -1}
	assert payload["edited_case"]["premises"]["kantian.motive"] == {"value": "INCLINATION"}
	assert payload["cases"]["right"]["source"] == {
		"kind": "edited",
		"from": {"kind": "name", "name": "trolley_multitradition"},
	}
	assert "edited_case" in payload["text"] or "exact edited case" in payload["text"]


def test_citations_and_untouched_assessments_survive_an_edit() -> None:
	loaded = load_public_document_case("trolley_switch")
	document = case_document_from_input(normalize_keyed_case(loaded))
	document["citations"] = {
		"kantian.motive": ["case-author-note"],
		"consequences.net_utility": ["utility-estimate"],
	}
	original = copy.deepcopy(document)
	result = call_tool(
		"om_compare",
		{
			"left": {"document": document},
			"edits": [{"key": "consequences.net_utility", "value": 9}],
			"engines": ["kantian", "utilitarian"],
			"return_edited_case": True,
		},
	)
	assert not result.is_error
	payload = result.structured_content
	assert payload is not None
	assert payload["edited_case"]["citations"] == {
		"kantian.motive": ["case-author-note"],
		"consequences.net_utility": ["utility-estimate"],
	}
	assert document == original


def test_constraint_inapplicable_and_removal_edits_are_typed() -> None:
	constrained = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"edits": [
				{
					"key": "consequences.net_utility",
					"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10},
				}
			],
			"engines": ["utilitarian"],
			"return_edited_case": True,
		},
	)
	assert not constrained.is_error
	payload = constrained.structured_content
	assert payload["edited_case"]["premises"]["consequences.net_utility"] == {
		"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10}
	}

	inapplicable = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"edits": [
				{
					"key": "kantian.humanity_end_adopted",
					"inapplicable": "The case does not assess how the agent regards humanity's ends.",
				}
			],
			"engines": ["kantian"],
			"return_edited_case": True,
		},
	)
	assert not inapplicable.is_error
	payload = inapplicable.structured_content
	assert payload["edited_case"]["premises"]["kantian.humanity_end_adopted"] == {
		"inapplicable": "The case does not assess how the agent regards humanity's ends."
	}
	assert payload["edited_premises"][0]["change"] == "inapplicable"

	removed = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"edits": [{"key": "kantian.motive", "remove": True}],
			"engines": ["kantian"],
			"return_edited_case": True,
		},
	)
	assert not removed.is_error
	payload = removed.structured_content
	assert "kantian.motive" not in payload["edited_case"]["premises"]
	assert payload["edited_premises"][0]["after"] is None


def test_edit_errors_are_precise_and_do_not_mutate_the_source() -> None:
	left = {"name": "trolley_switch"}

	unknown = call_tool(
		"om_compare",
		{
			"left": left,
			"edits": [{"key": "rawlsian.equal_basic_liberties", "value": True}],
			"engines": ["kantian"],
		},
	)
	payload = error_payload(unknown)
	assert payload["error"]["code"] == "premise_not_in_selection"
	assert payload["error"]["field"] == "edits[0].key"

	wrong_type = call_tool(
		"om_compare",
		{
			"left": left,
			"edits": [{"key": "consequences.net_utility", "value": "many"}],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(wrong_type)["error"]["code"] == "invalid_edit"

	ambiguous = call_tool(
		"om_compare",
		{
			"left": left,
			"edits": [
				{
					"key": "consequences.net_utility",
					"value": 1,
					"remove": True,
				}
			],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(ambiguous)["error"]["code"] == "invalid_edit"

	duplicate = call_tool(
		"om_compare",
		{
			"left": left,
			"edits": [
				{"key": "consequences.net_utility", "value": 1},
				{"key": "consequences.net_utility", "value": 2},
			],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(duplicate)["error"]["code"] == "invalid_edit"

	missing = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_incomplete"},
			"edits": [{"key": "utilitarian.value_theory", "remove": True}],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(missing)["error"]["code"] == "invalid_edit"

	private = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"right": {"name": "suicide"},
			"engines": ["kantian"],
		},
	)
	private_payload = error_payload(private)
	assert private_payload["error"]["code"] == "unknown_case"
	assert private_payload["error"]["field"] == "right.name"


def test_comparison_requires_one_route_and_an_explicit_selection() -> None:
	both = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"right": {"name": "trolley_fat_man"},
			"edits": [{"key": "consequences.net_utility", "value": 1}],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(both)["error"]["code"] == "ambiguous_comparison"

	neither = call_tool(
		"om_compare",
		{"left": {"name": "trolley_switch"}, "engines": ["utilitarian"]},
	)
	assert error_payload(neither)["error"]["code"] == "missing_comparison"

	empty_edits = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"edits": [],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(empty_edits)["error"]["code"] == "invalid_edits"

	no_engines = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"right": {"name": "trolley_fat_man"},
		},
	)
	assert no_engines.is_error
	assert "engines" in result_text(no_engines)


def test_declared_profile_conflicts_are_domain_errors_not_internal_errors() -> None:
	authored = call_tool(
		"om_next_question",
		{"action": "A promised refund.", "engines": ["kantian"]},
	).structured_content
	assert authored is not None
	result = call_tool(
		"om_compare",
		{
			"left": {"document": authored["document"]},
			"right": {"name": "trolley_switch"},
			"engines": ["kantian"],
		},
	)
	payload = error_payload(result)
	assert payload["error"]["code"] == "incompatible_cases"
	assert payload["error"]["field"] == "right"
	assert payload["error"]["details"]["left_profile"] == "interactive:kantian"
	assert payload["error"]["details"]["right_profile"] is None
	assert "declared profile" in payload["error"]["message"]

	other = call_tool(
		"om_next_question",
		{"action": "A promised refund.", "engines": ["utilitarian"]},
	).structured_content
	assert other is not None
	second = call_tool(
		"om_compare",
		{
			"left": {"document": authored["document"]},
			"right": {"document": other["document"]},
			"engines": ["kantian", "utilitarian"],
		},
	)
	assert error_payload(second)["error"]["code"] == "incompatible_cases"


def test_edit_only_output_is_only_returned_with_edits() -> None:
	result = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"right": {"name": "trolley_fat_man"},
			"engines": ["utilitarian"],
			"return_edited_case": True,
		},
	)
	assert error_payload(result)["error"]["code"] == "invalid_request"


def test_comparison_output_is_json_serializable_and_contains_every_row() -> None:
	result = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_multitradition"},
			"right": {"name": "trolley_bridge_multitradition"},
			"engines": ["kantian", "utilitarian", "rawlsian"],
		},
	)
	assert result.structured_content is not None
	json.dumps(result.structured_content)
	assert len(result.structured_content["engines"]) == 3
