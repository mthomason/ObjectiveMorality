# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Input/output budgets and the no-silent-drop rule."""

import json
from typing import Any

from conftest import call_tool, error_payload, result_size, result_text
from morals import (
	case_document_from_input,
	load_public_document_case,
	normalize_keyed_case,
)
from objective_morality_mcp.error_response import MAX_ERROR_RESPONSE_BYTES, bounded_error_text
from objective_morality_mcp.errors import DomainError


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


def _oversized_document_with_unknown_entry() -> dict[str, Any]:
	"""Return a valid keyed document whose entry reflects many unknown fields."""
	document = case_document_from_input(
		normalize_keyed_case(load_public_document_case("trolley_switch"))
	)
	premises = dict(document["premises"])
	key = next(iter(premises))
	entry = dict(premises[key])
	for index in range(1500):
		entry[f"unknown_field_{index:04d}"] = "reflected"
	premises[key] = entry
	document["premises"] = premises
	return document


def test_error_serialization_is_bounded_for_every_tool() -> None:
	oversized_unknown_arguments = {f"unknown_argument_{index:04d}": "x" for index in range(1500)}
	oversized_document = _oversized_document_with_unknown_entry()

	calls: list[tuple[str, dict[str, Any], str]] = [
		("om_catalog", oversized_unknown_arguments, "unknown_argument"),
		(
			"om_evaluate",
			{"case": {"document": oversized_document}, "engines": ["kantian"]},
			"invalid_document",
		),
		(
			"om_compare",
			{
				"left": {"document": oversized_document},
				"right": {"name": "trolley_fat_man"},
				"engines": ["kantian"],
			},
			"invalid_document",
		),
		(
			"om_next_question",
			{"document": oversized_document, "engines": ["utilitarian"]},
			"invalid_document",
		),
	]
	for tool, arguments, expected_code in calls:
		request_size = len(
			json.dumps(arguments, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
		)
		assert request_size <= 64 * 1024, (tool, request_size)
		result = call_tool(tool, arguments)
		payload = error_payload(result)
		text = result_text(result)
		envelope_text = text[text.index("om_error: ") + len("om_error: ") :]
		assert payload["error"]["code"] == expected_code, tool
		assert len(envelope_text.encode("utf-8")) <= MAX_ERROR_RESPONSE_BYTES, tool
		assert "reflected" not in text or len(text) < 4096, tool
		if expected_code == "invalid_document":
			assert payload["error"]["truncated"] is True, tool
			assert "message" in payload["error"]["truncation"], tool
		if expected_code == "unknown_argument":
			assert payload["error"]["details"]["truncated"] is True, tool
			assert payload["error"]["details"]["unknown_count"] == 1500, tool


def test_a_malformed_case_source_cannot_expand_the_error_budget() -> None:
	keys = {f"malformed_key_{index:04d}": "reflected" for index in range(1400)}
	arguments = {"case": keys}
	request_size = len(
		json.dumps(arguments, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
	)
	assert 30_000 < request_size <= 64 * 1024
	result = call_tool("om_evaluate", arguments)
	payload = error_payload(result)
	text = result_text(result)
	envelope_text = text[text.index("om_error: ") + len("om_error: ") :]
	assert payload["error"]["code"] == "ambiguous_case_source"
	assert len(envelope_text.encode("utf-8")) <= MAX_ERROR_RESPONSE_BYTES
	assert "malformed_key_1399" not in text
	assert payload["error"]["details"]["key_count"] == len(keys)
	assert payload["error"]["details"]["truncated"] is True


def test_sdk_argument_validation_errors_are_bounded() -> None:
	invalid_engines = [None] * 12500
	calls: list[tuple[str, dict[str, Any]]] = [
		("om_catalog", {"section": "engines", "engines": invalid_engines}),
		(
			"om_evaluate",
			{"case": {"name": "trolley_switch"}, "engines": invalid_engines},
		),
		(
			"om_compare",
			{
				"left": {"name": "trolley_switch"},
				"right": {"name": "trolley_fat_man"},
				"engines": invalid_engines,
			},
		),
		(
			"om_next_question",
			{"action": "A promised refund.", "skipped_keys": invalid_engines},
		),
	]
	for tool, arguments in calls:
		request_size = len(
			json.dumps(arguments, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
		)
		assert 50_000 < request_size <= 64 * 1024, (tool, request_size)
		result = call_tool(tool, arguments)
		payload = error_payload(result)
		text = result_text(result)
		envelope_text = text[text.index("om_error: ") + len("om_error: ") :]
		assert payload["error"]["code"] == "invalid_arguments", tool
		assert payload["error"]["field"].startswith("arguments."), tool
		assert payload["error"]["details"]["error_count"] == 12500, tool
		assert payload["error"]["details"]["truncated"] is True, tool
		assert "input_value" not in text, tool
		assert len(envelope_text.encode("utf-8")) <= MAX_ERROR_RESPONSE_BYTES, tool


def test_sdk_marker_text_cannot_bypass_the_error_budget() -> None:
	marked_value = {"x": "om_error:"}
	invalid_engines = [marked_value] + [None] * 500
	calls: list[tuple[str, dict[str, Any]]] = [
		("om_catalog", {"section": "engines", "engines": invalid_engines}),
		(
			"om_evaluate",
			{"case": {"name": "trolley_switch"}, "engines": invalid_engines},
		),
		(
			"om_compare",
			{
				"left": {"name": "trolley_switch"},
				"right": {"name": "trolley_fat_man"},
				"engines": invalid_engines,
			},
		),
		(
			"om_next_question",
			{"action": "A promised refund.", "skipped_keys": invalid_engines},
		),
	]
	for tool, arguments in calls:
		result = call_tool(tool, arguments)
		payload = error_payload(result)
		text = result_text(result)
		envelope_text = text[text.index("om_error: ") + len("om_error: ") :]
		assert payload["error"]["code"] == "invalid_arguments", tool
		assert "input_value" not in text, tool
		assert len(envelope_text.encode("utf-8")) <= MAX_ERROR_RESPONSE_BYTES, tool


def test_error_serializer_preserves_code_and_marks_reflected_truncation() -> None:
	error = DomainError(
		"response_too_large",
		"diagnostic " + ("x" * (80 * 1024)),
		"field." + ("y" * 10_000),
		{
			"echo": "z" * (80 * 1024),
			"suggestions": [f"suggestion {index} " + ("w" * 2000) for index in range(50)],
		},
	)
	text = bounded_error_text("om_evaluate", error, {}, "1")
	assert text.startswith("om_error: ")
	assert len(text.encode("utf-8")) <= MAX_ERROR_RESPONSE_BYTES + len("om_error: ")
	payload = json.loads(text[len("om_error: ") :])
	bounded = payload["error"]
	assert bounded["code"] == "response_too_large"
	assert bounded["truncated"] is True
	assert "message" in bounded["truncation"]
	assert len(bounded["message"]) <= 1200
	assert bounded["truncation_note"]
	assert "x" * 1201 not in text
	assert "z" * 1201 not in text


def test_a_lone_surrogate_does_not_break_error_serialization() -> None:
	error = DomainError("invalid_text", "bad value: \ud800", "field", {"echo": "\ud800"})
	text = bounded_error_text("om_evaluate", error, {}, "1")
	payload = json.loads(text[len("om_error: ") :])
	assert payload["error"]["code"] == "invalid_text"
	assert "\ud800" not in text


def test_small_error_serialization_is_not_marked_truncated() -> None:
	error = DomainError("unknown_engine", "Unknown engine 'nope'.", "engines", {"n": 1})
	text = bounded_error_text("om_catalog", error, {}, "1")
	payload = json.loads(text[len("om_error: ") :])
	assert payload["error"] == {
		"code": "unknown_engine",
		"message": "Unknown engine 'nope'.",
		"field": "engines",
		"details": {"n": 1},
	}
	assert "truncated" not in payload["error"]
