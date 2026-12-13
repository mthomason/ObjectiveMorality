# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""om_catalog: discovery sections, scoping, and input validation."""

from conftest import call_tool, error_payload


def test_default_index_is_small_and_lists_the_four_tools() -> None:
	result = call_tool("om_catalog", {})
	assert not result.is_error
	payload = result.structured_content
	assert payload is not None
	assert payload["section"] == "index"
	assert [tool["name"] for tool in payload["tools"]] == [
		"om_catalog",
		"om_evaluate",
		"om_compare",
		"om_next_question",
	]
	assert payload["cases"]["count"] == 35
	assert "suicide" not in payload["cases"]["names"]
	assert payload["engines"]["count"] == 28
	assert payload["engines"]["ids"][0] == "kantian"
	assert "om_catalog" in payload["text"]


def test_cases_section_includes_every_public_case_and_kind() -> None:
	result = call_tool("om_catalog", {"section": "cases"})
	assert not result.is_error
	payload = result.structured_content
	assert payload["count"] == 35
	names = [case["name"] for case in payload["cases"]]
	assert names[0] == "trolley_multitradition"
	assert "trolley_switch" in names
	assert "suicide" not in names
	kinds = {case["kind"] for case in payload["cases"]}
	assert kinds == {"demonstration", "historical reconstruction", "case library"}
	for case in payload["cases"]:
		assert case["description"]
		assert len(case["description"]) <= 160


def test_engines_section_can_be_scoped() -> None:
	result = call_tool("om_catalog", {"section": "engines"})
	assert not result.is_error
	payload = result.structured_content
	assert payload["count"] == 28
	assert payload["engines"][0]["id"] == "kantian"
	assert payload["engines"][0]["question"]

	scoped = call_tool(
		"om_catalog",
		{"section": "engines", "engines": ["rawlsian", "kantian"]},
	)
	assert not scoped.is_error
	payload = scoped.structured_content
	assert [engine["id"] for engine in payload["engines"]] == ["rawlsian", "kantian"]


def test_premise_index_is_compact_until_scoped() -> None:
	index = call_tool("om_catalog", {"section": "premises"})
	assert not index.is_error
	payload = index.structured_content
	assert payload["full"] is False
	assert payload["count"] > 100
	assert "answer_domain" not in payload["premises"][0]
	assert "required_by_count" in payload["premises"][0]
	assert "Pass engines" in payload["text"]

	scoped = call_tool(
		"om_catalog",
		{"section": "premises", "engines": ["kantian"]},
	)
	assert not scoped.is_error
	payload = scoped.structured_content
	assert payload["full"] is True
	assert payload["selected_engine_ids"] == ["kantian"]
	by_key = {premise["key"]: premise for premise in payload["premises"]}
	motive = by_key["kantian.motive"]
	assert motive["title"] == "Motive"
	assert motive["required_by"] == ["kantian"]
	assert motive["answer_domain"]["type"] == "enum"
	assert "DUTY" in motive["answer_domain"]["values"]
	assert motive["interpretations"]["kantian"]

	rawlsian = call_tool(
		"om_catalog",
		{"section": "premises", "engines": ["rawlsian"]},
	)
	assert not rawlsian.is_error
	rawlsian_payload = rawlsian.structured_content
	rawlsian_premises = {premise["key"]: premise for premise in rawlsian_payload["premises"]}
	position = rawlsian_premises["rawlsian.least_advantaged_position"]
	assert position["answer_domain"]["minimum"] == 0
	assert "maximum" not in position["answer_domain"]
	assert "integer >= 0" in rawlsian_payload["text"]
	assert "None" not in rawlsian_payload["text"]


def test_invalid_sections_and_scopes_are_actionable() -> None:
	bad_section = call_tool("om_catalog", {"section": "everything"})
	payload = error_payload(bad_section)
	assert payload["error"]["code"] == "invalid_section"
	assert payload["error"]["field"] == "section"
	assert payload["error"]["details"]["available"]

	index_scope = call_tool(
		"om_catalog",
		{"section": "index", "engines": ["kantian"]},
	)
	assert error_payload(index_scope)["error"]["code"] == "invalid_request"

	cases_scope = call_tool(
		"om_catalog",
		{"section": "cases", "engines": ["kantian"]},
	)
	assert error_payload(cases_scope)["error"]["code"] == "invalid_request"

	bad_engine = call_tool(
		"om_catalog",
		{"section": "premises", "engines": ["not_an_engine"]},
	)
	assert error_payload(bad_engine)["error"]["code"] == "unknown_engine"
