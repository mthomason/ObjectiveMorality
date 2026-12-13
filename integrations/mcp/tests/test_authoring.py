# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""om_next_question: guided state, skips, revisions, and errors."""

import json
from typing import Any, Optional

from conftest import call_tool, error_payload


def _answer_for(question: dict[str, Any]) -> dict[str, Any]:
	domain = question["answer_domain"]
	kind = domain["type"]
	key = question["key"]
	if kind == "boolean":
		return {"key": key, "value": True}
	if kind == "enum":
		return {"key": key, "value": domain["values"][0]}
	if kind == "integer":
		minimum = domain.get("minimum")
		return {"key": key, "value": minimum if minimum is not None else 0}
	if kind == "text":
		return {"key": key, "value": "A supplied textual premise."}
	if kind == "list":
		return {"key": key, "value": []}
	if kind == "mapping":
		return {"key": key, "value": {}}
	raise AssertionError(kind)


def _start(engines: Optional[list[str]] = None) -> dict[str, Any]:
	arguments: dict[str, Any] = {
		"action": "Our assistant promised a refund before checking the order.",
	}
	if engines is not None:
		arguments["engines"] = engines
	result = call_tool("om_next_question", arguments)
	assert not result.is_error, result.content
	assert result.structured_content is not None
	assert result.structured_content is not None
	value: dict[str, Any] = result.structured_content
	return value


def test_start_discloses_the_starter_set_and_returns_one_question() -> None:
	payload = _start()
	assert payload["schema_version"] == "1"
	assert payload["selection"]["defaulted_from_starter_set"] is True
	assert payload["selection"]["engine_ids"] == [
		"kantian",
		"utilitarian",
		"rossian",
		"ethics_of_care",
	]
	assert payload["document"]["format"] == "objective-morality-case"
	assert payload["document"]["profile"].startswith("interactive:")
	assert payload["skipped"] == []
	question = payload["question"]
	assert question is not None
	assert question["key"]
	assert question["title"]
	assert question["description"]
	assert question["answer_domain"]["type"] in {
		"boolean",
		"enum",
		"integer",
		"text",
		"list",
		"mapping",
	}
	assert question["required_by"]
	assert question["required_by_names"]
	assert "starter set" in payload["text"]


def test_explicit_engines_override_the_starter_set() -> None:
	result = call_tool(
		"om_next_question",
		{
			"action": "Our assistant promised a refund before checking the order.",
			"label": "refund_promise",
			"engines": ["utilitarian"],
		},
	)
	assert not result.is_error
	payload = result.structured_content
	assert payload is not None
	assert payload["selection"]["engine_ids"] == ["utilitarian"]
	assert payload["selection"]["defaulted_from_starter_set"] is False
	assert payload["document"]["label"] == "refund_promise"
	assert payload["warnings"] == []


def test_exact_answer_is_recorded_and_state_is_portable() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None
	answer = _answer_for(question)
	serialized_document = json.loads(json.dumps(payload["document"]))
	serialized_skipped = json.loads(json.dumps(payload["skipped"]))
	result = call_tool(
		"om_next_question",
		{
			"document": serialized_document,
			"engines": ["utilitarian"],
			"skipped_keys": serialized_skipped,
			"answer": answer,
		},
	)
	assert not result.is_error
	next_payload = result.structured_content
	assert next_payload is not None
	assert next_payload["answered_key"] == question["key"]
	assert next_payload["document"]["premises"][question["key"]] == {"value": answer["value"]}
	assert next_payload["progress"]["answered"] == 1
	assert "Recorded the explicit answer" in next_payload["text"]


def test_skip_is_separate_and_can_be_revisited() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None
	result = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"skipped_keys": payload["skipped"],
			"answer": {"key": question["key"], "skip": True},
		},
	)
	assert not result.is_error
	skipped = result.structured_content
	assert skipped is not None
	assert question["key"] in skipped["skipped"]
	assert question["key"] not in skipped["document"]["premises"]
	assert skipped["question"] is not None
	assert "Recorded the explicit skip" in skipped["text"]

	revisited = call_tool(
		"om_next_question",
		{
			"document": skipped["document"],
			"engines": ["utilitarian"],
			"skipped_keys": skipped["skipped"],
			"answer": _answer_for(question),
		},
	)
	assert not revisited.is_error
	revisited_payload = revisited.structured_content
	assert question["key"] in revisited_payload["document"]["premises"]
	assert question["key"] not in revisited_payload["skipped"]


def test_a_skip_cannot_remove_a_confirmed_answer() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None
	answered = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"skipped_keys": payload["skipped"],
			"answer": _answer_for(question),
		},
	).structured_content
	assert question["key"] in answered["document"]["premises"]

	blocked = call_tool(
		"om_next_question",
		{
			"document": answered["document"],
			"engines": ["utilitarian"],
			"skipped_keys": answered["skipped"],
			"answer": {"key": question["key"], "skip": True},
		},
	)
	blocked_payload = error_payload(blocked)
	assert blocked_payload["error"]["code"] == "skip_conflicts_with_answer"
	assert blocked_payload["error"]["field"] == "answer.key"
	assert blocked_payload["error"]["details"]["actions"] == ["revise", "remove"]

	continued = call_tool(
		"om_next_question",
		{
			"document": answered["document"],
			"engines": ["utilitarian"],
			"skipped_keys": answered["skipped"],
		},
	).structured_content
	assert question["key"] in continued["document"]["premises"]
	assert question["key"] not in continued["skipped"]
	assert continued["progress"]["answered"] == 1


def test_constraint_and_inapplicable_answers_are_recorded() -> None:
	turn = _start(["utilitarian"])
	document = turn["document"]
	constrained = call_tool(
		"om_next_question",
		{
			"document": document,
			"engines": ["utilitarian"],
			"skipped_keys": turn["skipped"],
			"answer": {
				"key": "consequences.net_utility",
				"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10},
			},
		},
	)
	assert not constrained.is_error
	constrained_payload = constrained.structured_content
	assert constrained_payload["document"]["premises"]["consequences.net_utility"] == {
		"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10}
	}
	assert "Recorded the constraint" in constrained_payload["text"]

	inapplicable = call_tool(
		"om_next_question",
		{
			"document": document,
			"engines": ["utilitarian"],
			"skipped_keys": turn["skipped"],
			"answer": {
				"key": "utilitarian.comparison_completeness",
				"inapplicable": "The feasible alternatives are not enumerated in this case.",
			},
		},
	)
	assert not inapplicable.is_error
	inapplicable_payload = inapplicable.structured_content
	assert inapplicable_payload["document"]["premises"]["utilitarian.comparison_completeness"] == {
		"inapplicable": "The feasible alternatives are not enumerated in this case."
	}
	assert "inapplicable" in inapplicable_payload["text"]


def test_only_skipped_questions_offer_revisit_or_finish() -> None:
	payload = _start(["rossian"])
	for _ in range(20):
		question = payload["question"]
		if question is None:
			break
		result = call_tool(
			"om_next_question",
			{
				"document": payload["document"],
				"engines": ["rossian"],
				"skipped_keys": payload["skipped"],
				"answer": {"key": question["key"], "skip": True},
			},
		)
		assert not result.is_error
		payload = result.structured_content
		if payload["stop"] is not None:
			break
	assert payload["question"] is None
	assert payload["stop"]["reason"] == "all_remaining_questions_skipped"
	assert payload["stop"]["actions"] == ["revisit", "finish"]

	finished = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["rossian"],
			"skipped_keys": payload["skipped"],
			"finish": True,
		},
	)
	assert not finished.is_error
	finished_payload = finished.structured_content
	assert finished_payload["stop"]["reason"] == "finished_by_client"
	assert finished_payload["document"] == payload["document"]


def test_revision_removes_and_reasks() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None
	answered = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"skipped_keys": payload["skipped"],
			"answer": _answer_for(question),
		},
	).structured_content
	assert question["key"] in answered["document"]["premises"]
	cleared = call_tool(
		"om_next_question",
		{
			"document": answered["document"],
			"engines": ["utilitarian"],
			"skipped_keys": answered["skipped"],
			"answer": {"key": question["key"], "remove": True},
		},
	)
	assert not cleared.is_error
	cleared_payload = cleared.structured_content
	assert question["key"] not in cleared_payload["document"]["premises"]
	assert cleared_payload["progress"]["answered"] == 0
	assert "Removed the recorded answer" in cleared_payload["text"]


def test_a_complete_guided_case_evaluates_under_the_same_selection() -> None:
	payload = _start(["utilitarian"])
	for _ in range(30):
		if payload["stop"] is not None:
			break
		question = payload["question"]
		assert question is not None
		result = call_tool(
			"om_next_question",
			{
				"document": payload["document"],
				"engines": ["utilitarian"],
				"skipped_keys": payload["skipped"],
				"answer": _answer_for(question),
			},
		)
		assert not result.is_error
		payload = result.structured_content
	assert payload["stop"]["reason"] == "determined"
	assert payload["question"] is None

	evaluated = call_tool(
		"om_evaluate",
		{
			"case": {"document": payload["document"]},
			"engines": ["utilitarian"],
			"detail": "standard",
		},
	)
	assert not evaluated.is_error
	evaluation = evaluated.structured_content
	assert evaluation["summary"]["status"] == "determined"
	assert evaluation["engines"][0]["status"] == "determined"


def test_finished_incomplete_case_is_not_silently_defaulted() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None
	skipped = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"skipped_keys": payload["skipped"],
			"answer": {"key": question["key"], "skip": True},
		},
	).structured_content
	finished = call_tool(
		"om_next_question",
		{
			"document": skipped["document"],
			"engines": ["utilitarian"],
			"skipped_keys": skipped["skipped"],
			"finish": True,
		},
	).structured_content
	evaluated = call_tool(
		"om_evaluate",
		{
			"case": {"document": finished["document"]},
			"engines": ["utilitarian"],
			"detail": "standard",
		},
	)
	assert not evaluated.is_error
	evaluation = evaluated.structured_content
	assert evaluation["summary"]["status"] != "determined"
	assert question["key"] in evaluation["engines"][0]["missing"]


def test_authoring_errors_have_stable_codes_and_fields() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None

	unknown = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"answer": {"key": "not.a.premise", "value": True},
		},
	)
	unknown_payload = error_payload(unknown)
	assert unknown_payload["error"]["code"] == "premise_not_in_selection"
	assert unknown_payload["error"]["field"] == "answer.key"

	ambiguous = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"answer": {
				"key": question["key"],
				"value": 1,
				"skip": True,
			},
		},
	)
	assert error_payload(ambiguous)["error"]["code"] == "ambiguous_answer"

	mismatch = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["kantian"],
		},
	)
	assert error_payload(mismatch)["error"]["code"] == "profile_mismatch"

	without_profile = dict(payload["document"])
	without_profile.pop("profile")
	missing_selection = call_tool(
		"om_next_question",
		{"document": without_profile},
	)
	assert error_payload(missing_selection)["error"]["code"] == "selection_required"

	both = call_tool(
		"om_next_question",
		{
			"action": "A new action.",
			"document": payload["document"],
			"engines": ["utilitarian"],
		},
	)
	assert error_payload(both)["error"]["code"] == "ambiguous_request"

	neither = call_tool("om_next_question", {"engines": ["utilitarian"]})
	assert error_payload(neither)["error"]["code"] == "missing_case"


def test_answer_and_finish_together_are_rejected() -> None:
	payload = _start(["utilitarian"])
	question = payload["question"]
	assert question is not None
	result = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": ["utilitarian"],
			"skipped_keys": payload["skipped"],
			"answer": _answer_for(question),
			"finish": True,
		},
	)
	assert error_payload(result)["error"]["code"] == "ambiguous_request"


def test_reordered_engine_selection_is_accepted_on_continuation() -> None:
	started = call_tool(
		"om_next_question",
		{
			"action": "Our assistant promised a refund before checking the order.",
			"engines": ["utilitarian", "kantian"],
		},
	)
	assert not started.is_error
	state = started.structured_content
	continued = call_tool(
		"om_next_question",
		{
			"document": state["document"],
			"engines": ["utilitarian", "kantian"],
			"skipped_keys": state["skipped"],
		},
	)
	assert not continued.is_error
	assert continued.structured_content["selection"]["engine_ids"] == [
		"kantian",
		"utilitarian",
	]


def test_omitting_skipped_keys_is_disclosed() -> None:
	payload = _start(["utilitarian"])
	result = call_tool(
		"om_next_question",
		{"document": payload["document"], "engines": ["utilitarian"]},
	)
	assert not result.is_error
	assert any(
		"skipped_keys was omitted" in warning for warning in result.structured_content["warnings"]
	)


def test_answers_remain_separate_from_agent_suggestions() -> None:
	payload = _start(["kantian"])
	document = payload["document"]
	question = payload["question"]
	assert question is not None
	# A call with neither an answer nor finish is a read: it records nothing.
	read = call_tool(
		"om_next_question",
		{
			"document": document,
			"engines": ["kantian"],
			"skipped_keys": payload["skipped"],
		},
	)
	assert not read.is_error
	assert read.structured_content["document"] == document
	assert read.structured_content["progress"]["answered"] == 0


def test_a_response_names_the_exact_continuation_fields() -> None:
	# The starter set leaves another engine undetermined, so the response
	# carries a next question rather than only a stop reason.
	payload = _start()
	result = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engines": payload["selection"]["engine_ids"],
			"skipped_keys": payload["skipped"],
			"answer": _answer_for(payload["question"]),
		},
	)
	assert not result.is_error
	payload = result.structured_content
	assert payload["question"] is not None
	text = payload["text"]
	assert "engines (from selection.engine_ids)" in text
	assert "never engine_ids" in text
	assert payload["answered_key"]


def test_engine_ids_is_rejected_with_the_expected_argument_name() -> None:
	payload = _start(["kantian"])
	result = call_tool(
		"om_next_question",
		{
			"document": payload["document"],
			"engine_ids": payload["selection"]["engine_ids"],
			"skipped_keys": payload["skipped"],
		},
	)
	error = error_payload(result)
	assert error["error"]["code"] == "unknown_argument"
	assert "engine_ids" in error["error"]["message"]
	assert "engines" in error["error"]["details"]["allowed"]
	assert error["error"]["details"]["unknown"] == ["engine_ids"]


def test_the_tool_schema_explains_the_continuation_mapping() -> None:
	async def _tools() -> Any:
		from mcp import Client

		from objective_morality_mcp import create_server

		async with Client(create_server()) as client:
			return await client.list_tools()

	import asyncio

	tools = asyncio.run(_tools())
	next_question = next(tool for tool in tools.tools if tool.name == "om_next_question")
	schema = next_question.input_schema
	engines = schema["properties"]["engines"]
	assert "selection.engine_ids" in engines["description"]
	assert "engine_ids is not accepted" in engines["description"]
	assert (
		"document returned by the previous call" in schema["properties"]["document"]["description"]
	)
	assert "skipped array" in schema["properties"]["skipped_keys"]["description"]
