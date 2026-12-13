# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Input/output budgets and the no-silent-drop rule."""

from typing import Any

from conftest import call_tool, error_payload, result_size, result_text


def _deep_object(depth: int) -> dict[str, Any]:
	value: dict[str, Any] = {"leaf": True}
	for _ in range(depth):
		value = {"next": value}
	return value


def test_an_oversized_request_is_refused_before_evaluation() -> None:
	result = call_tool(
		"om_next_question",
		{"action": "x" * (70 * 1024), "engines": ["utilitarian"]},
	)
	payload = error_payload(result)
	assert payload["error"]["code"] == "input_too_large"
	assert payload["error"]["details"]["bytes"] > 64 * 1024
	assert payload["error"]["details"]["limit_bytes"] == 64 * 1024


def test_an_overly_deep_request_is_refused() -> None:
	result = call_tool(
		"om_evaluate",
		{
			"case": {
				"name": "trolley_switch",
				"deep": _deep_object(40),
			},
			"engines": ["kantian"],
		},
	)
	payload = error_payload(result)
	assert payload["error"]["code"] == "input_too_deep"
	assert payload["error"]["details"]["depth"] > 32


def test_the_summary_keeps_every_engine_row_without_silent_truncation() -> None:
	result = call_tool("om_evaluate", {"case": {"name": "trolley_multitradition"}})
	assert not result.is_error
	payload = result.structured_content
	assert len(payload["engines"]) == 28
	ids = [row["engine_id"] for row in payload["engines"]]
	assert len(ids) == len(set(ids)) == 28
	assert result_size(result) <= 16 * 1024


def test_empty_and_malformed_engine_lists_are_refused() -> None:
	empty = call_tool(
		"om_evaluate",
		{"case": {"name": "trolley_switch"}, "engines": []},
	)
	assert error_payload(empty)["error"]["code"] == "invalid_engines"

	empty_string = call_tool(
		"om_evaluate",
		{"case": {"name": "trolley_switch"}, "engines": [""]},
	)
	assert error_payload(empty_string)["error"]["code"] == "invalid_engines"

	duplicate = call_tool(
		"om_evaluate",
		{"case": {"name": "trolley_switch"}, "engines": ["kantian", "kantian"]},
	)
	assert error_payload(duplicate)["error"]["code"] == "invalid_engines"


def test_every_result_carries_versions_and_a_text_equivalent() -> None:
	calls: list[tuple[str, dict[str, Any]]] = [
		("om_catalog", {}),
		("om_evaluate", {"case": {"name": "trolley_switch"}, "engines": ["kantian"]}),
		(
			"om_compare",
			{
				"left": {"name": "trolley_switch"},
				"right": {"name": "trolley_fat_man"},
				"engines": ["kantian"],
			},
		),
		(
			"om_next_question",
			{"action": "A promised refund.", "engines": ["utilitarian"]},
		),
	]
	for name, arguments in calls:
		result = call_tool(name, arguments)
		assert not result.is_error, name
		payload = result.structured_content
		assert payload["schema_version"] == "1"
		assert payload["server"]["name"] == "objective-morality-mcp"
		assert payload["server"]["version"] == "0.1.0"
		assert payload["server"]["engine_version"]
		assert payload["tool"] == name
		assert isinstance(payload["text"], str) and payload["text"]
		assert result_text(result) == payload["text"]
