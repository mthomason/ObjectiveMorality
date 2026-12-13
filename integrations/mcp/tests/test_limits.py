# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Input/output budgets and the no-silent-drop rule."""

from typing import Any

from conftest import call_tool, error_payload, result_size, result_text
from morals import (
	case_document_from_input,
	load_public_document_case,
	normalize_keyed_case,
)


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


def test_a_huge_unknown_case_name_does_not_bloat_the_error() -> None:
	result = call_tool("om_evaluate", {"case": {"name": "x" * (60 * 1024)}})
	payload = error_payload(result)
	assert payload["error"]["code"] == "unknown_case"
	assert len(result_text(result).encode("utf-8")) < 4096
	assert len(payload["error"]["message"]) <= 160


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


def test_long_actions_fit_the_compact_budgets() -> None:
	base = case_document_from_input(
		normalize_keyed_case(load_public_document_case("trolley_switch"))
	)
	evaluate_document = dict(base)
	evaluate_document["action"] = "A long action. " * 1100
	evaluate_document["label"] = "A long label. " * 1500
	evaluated = call_tool(
		"om_evaluate",
		{"case": {"document": evaluate_document}, "engines": ["kantian"]},
	)
	assert not evaluated.is_error
	assert result_size(evaluated) <= 16 * 1024
	assert evaluated.structured_content["case"]["action_truncated"] is True
	assert evaluated.structured_content["case"]["label_truncated"] is True
	assert len(evaluated.structured_content["case"]["action"]) <= 400
	assert len(evaluated.structured_content["case"]["label"]) <= 200

	edited_left = dict(base)
	edited_right = dict(base)
	edited_left["action"] = "A long left action. " * 900
	edited_right["action"] = "A long right action. " * 900
	compared = call_tool(
		"om_compare",
		{
			"left": {"document": edited_left},
			"right": {"document": edited_right},
			"engines": ["kantian"],
		},
	)
	assert not compared.is_error
	assert result_size(compared) <= 64 * 1024
	assert compared.structured_content["cases"]["left"]["action_truncated"] is True
	assert compared.structured_content["cases"]["right"]["action_truncated"] is True

	long_action = "A promised refund. " * 1800
	started = call_tool(
		"om_next_question",
		{"action": long_action, "engines": ["utilitarian"]},
	)
	assert not started.is_error
	assert result_size(started) <= 64 * 1024
	assert len(started.structured_content["document"]["label"]) <= 120
	assert started.structured_content["document"]["action"] == long_action


def test_unknown_top_level_arguments_are_rejected() -> None:
	cases: list[tuple[str, dict[str, Any]]] = [
		("om_catalog", {"sections": "cases"}),
		("om_evaluate", {"case": {"name": "trolley_switch"}, "engine": ["kantian"]}),
		(
			"om_compare",
			{
				"left": {"name": "trolley_switch"},
				"right": {"name": "trolley_fat_man"},
				"engines": ["kantian"],
				"edit": [],
			},
		),
		(
			"om_next_question",
			{"action": "A promised refund.", "engines": ["utilitarian"], "answers": {}},
		),
	]
	for tool, arguments in cases:
		result = call_tool(tool, arguments)
		payload = error_payload(result)
		assert payload["error"]["code"] == "unknown_argument", tool
		assert payload["error"]["field"].startswith("arguments."), tool
		assert payload["error"]["details"]["allowed"], tool


def test_a_builder_defect_is_an_internal_error_not_a_domain_error(
	monkeypatch: Any,
) -> None:
	import objective_morality_mcp.comparison as comparison_module

	def boom(*args: Any, **kwargs: Any) -> Any:
		raise ValueError("defect in engine: invariant violated")

	monkeypatch.setattr(comparison_module, "build_keyed_comparison_document", boom)
	result = call_tool(
		"om_compare",
		{
			"left": {"name": "trolley_switch"},
			"right": {"name": "trolley_fat_man"},
			"engines": ["kantian"],
		},
	)
	payload = error_payload(result)
	assert payload["error"]["code"] == "internal_error"
	assert "defect in engine" not in result_text(result)


def test_unexpected_failures_become_internal_errors_without_leaking(
	monkeypatch: Any,
) -> None:
	import objective_morality_mcp.server as server_module

	def boom(*args: Any, **kwargs: Any) -> Any:
		raise RuntimeError("private case body must not reach the client")

	monkeypatch.setattr(server_module, "evaluate_document", boom)
	result = call_tool(
		"om_evaluate",
		{"case": {"name": "trolley_switch"}, "engines": ["kantian"]},
	)
	payload = error_payload(result)
	assert payload["error"]["code"] == "internal_error"
	text = result_text(result)
	assert "Traceback" not in text
	assert "private case body" not in text
	assert text.count("om_error:") == 1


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
