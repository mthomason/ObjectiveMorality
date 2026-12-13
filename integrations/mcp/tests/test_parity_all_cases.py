# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Semantic parity across every public keyed case and canonical engine.

The Python API, the CLI's JSON document, and the MCP server must report the
same status, native verdict, projection, and unresolved-premise counts under
the same selection. Three engines are compared as complete canonical reports;
the 28-engine selection is compared row by row in the compact summary.
"""

import io
import json
from contextlib import redirect_stdout
from typing import Any, Optional, cast

from mcp.types import CallToolResult

import morals
from conftest import call_tools
from morals import (
	BUNDLED_DOCUMENT_CASES,
	MoralEngineRunner,
	build_evaluation_report,
	build_keyed_comparison_document,
	load_public_document_case,
	report_document,
)
from morals.cli.main import main as cli_main

_PARITY_ENGINES = ["kantian", "utilitarian", "rawlsian"]


def _python_report(case_name: str, engine_ids: Optional[list[str]]) -> dict[str, Any]:
	loaded = load_public_document_case(case_name)
	runner = MoralEngineRunner() if engine_ids is None else MoralEngineRunner(select=engine_ids)
	result = runner.run_case(loaded.action, loaded.case)
	return report_document(build_evaluation_report(result))


def _cli_report(case_name: str, engine_ids: Optional[list[str]]) -> dict[str, Any]:
	arguments = ["run", "--case", case_name, "-f", "json"]
	if engine_ids is not None:
		for engine_id in engine_ids:
			arguments.extend(["--engine", engine_id])
	buffer = io.StringIO()
	with redirect_stdout(buffer):
		status = cli_main(arguments)
	assert status == 0
	return cast(dict[str, Any], json.loads(buffer.getvalue()))


def _python_comparison(left_name: str, right_name: str, engine_ids: list[str]) -> dict[str, Any]:
	left = load_public_document_case(left_name)
	right = load_public_document_case(right_name)
	runner = MoralEngineRunner(select=engine_ids)
	return build_keyed_comparison_document(left, right, runner)


def _cli_comparison(left_name: str, right_name: str, engine_ids: list[str]) -> dict[str, Any]:
	arguments = [
		"compare",
		"--case",
		left_name,
		"--case",
		right_name,
		"-f",
		"json",
	]
	for engine_id in engine_ids:
		arguments.extend(["--engine", engine_id])
	buffer = io.StringIO()
	with redirect_stdout(buffer):
		status = cli_main(arguments)
	assert status == 0
	return cast(dict[str, Any], json.loads(buffer.getvalue()))


def _summary_rows(result: CallToolResult) -> dict[str, dict[str, Any]]:
	payload = result.structured_content
	assert payload is not None
	return {cast(str, row["engine_id"]): cast(dict[str, Any], row) for row in payload["engines"]}


def test_every_public_case_matches_python_and_cli_in_the_28_engine_summary() -> None:
	calls: list[tuple[str, dict[str, Any]]] = [
		("om_evaluate", {"case": {"name": name}, "detail": "summary"})
		for name in BUNDLED_DOCUMENT_CASES
	]
	results = call_tools(calls)
	assert len(results) == len(BUNDLED_DOCUMENT_CASES)
	for name, result in zip(BUNDLED_DOCUMENT_CASES, results):
		assert not result.is_error, (name, result.content)
		expected = _python_report(name, None)
		assert _cli_report(name, None) == expected, name
		rows = _summary_rows(result)
		assert len(rows) == len(expected["engines"]) == 28, name
		for engine in expected["engines"]:
			row = rows[engine["engine_id"]]
			assert row["status"] == engine["status"], (name, engine["engine_id"])
			assert row["judgment_status"] == engine["judgment_status"], (
				name,
				engine["engine_id"],
			)
			assert row["partial_basis"] == engine["partial_basis"], (
				name,
				engine["engine_id"],
			)
			assert row["missing_count"] == len(engine["missing"]), (name, engine["engine_id"])
			assert row["constrained_count"] == len(engine["constrained"]), (
				name,
				engine["engine_id"],
			)
			assert row["inapplicable_count"] == len(engine["inapplicable"]), (
				name,
				engine["engine_id"],
			)
			if engine["status"] == "determined":
				assert row["native_verdict"] == engine["verdict"]["label"], (
					name,
					engine["engine_id"],
				)
				assert row["core_projection"] == engine["core_projection"], (
					name,
					engine["engine_id"],
				)


def test_every_public_case_matches_the_complete_cli_report_for_three_engines() -> None:
	calls: list[tuple[str, dict[str, Any]]] = [
		(
			"om_evaluate",
			{
				"case": {"name": name},
				"engines": _PARITY_ENGINES,
				"detail": "full",
			},
		)
		for name in BUNDLED_DOCUMENT_CASES
	]
	results = call_tools(calls)
	for name, result in zip(BUNDLED_DOCUMENT_CASES, results):
		assert not result.is_error, (name, result.content)
		payload = result.structured_content
		assert payload is not None
		expected = _python_report(name, _PARITY_ENGINES)
		assert payload["report"] == expected, name
		assert _cli_report(name, _PARITY_ENGINES) == expected, name
		assert payload["server"]["engine_version"] == morals.__version__


def test_standard_detail_keeps_every_engine_reason() -> None:
	case_names = ("trolley_multitradition", "rossian_judgment_required")
	results = call_tools(
		[("om_evaluate", {"case": {"name": name}, "detail": "standard"}) for name in case_names]
	)
	for name, result in zip(case_names, results):
		assert not result.is_error, (name, result.content)
		payload = result.structured_content
		assert payload is not None
		expected = _python_report(name, None)
		rows = {row["engine_id"]: row for row in payload["engines"]}
		assert len(rows) == 28
		for engine in expected["engines"]:
			row = rows[engine["engine_id"]]
			assert row["missing"] == engine["missing"], (name, engine["engine_id"])
			assert row["constrained"] == engine["constrained"], (name, engine["engine_id"])
			assert row["inapplicable"] == engine["inapplicable"], (name, engine["engine_id"])
			assert row["decisive_premises"] == engine["decisive_premises"], (
				name,
				engine["engine_id"],
			)
			explanation = engine["explanation"]
			if explanation is None:
				assert row["explanation"] is None, (name, engine["engine_id"])
			else:
				compact = " ".join(explanation.split())
				expected_text = compact if len(compact) <= 400 else compact[:397].rstrip() + "..."
				assert row["explanation"] == expected_text, (name, engine["engine_id"])


def test_every_public_case_compares_like_the_python_and_cli_surfaces() -> None:
	right_name = "trolley_multitradition"
	calls: list[tuple[str, dict[str, Any]]] = [
		(
			"om_compare",
			{
				"left": {"name": name},
				"right": {"name": right_name},
				"engines": _PARITY_ENGINES,
			},
		)
		for name in BUNDLED_DOCUMENT_CASES
	]
	results = call_tools(calls)
	for name, result in zip(BUNDLED_DOCUMENT_CASES, results):
		assert not result.is_error, (name, result.content)
		payload = result.structured_content
		assert payload is not None
		expected = _python_comparison(name, right_name, _PARITY_ENGINES)
		assert _cli_comparison(name, right_name, _PARITY_ENGINES) == expected, name
		assert payload["premise_diff"] == expected["premise_diff"], name
		rows = {row["engine_id"]: row for row in payload["engines"]}
		expected_rows = {row["engine_id"]: row for row in expected["verdicts"]}
		assert set(rows) == set(expected_rows), name
		for engine_id, row in rows.items():
			expected_row = expected_rows[engine_id]
			assert row["status_changed"] == expected_row["status_changed"], (name, engine_id)
			assert row["comparable"] == expected_row["comparable"], (name, engine_id)
			assert row["value_changed"] == expected_row["value_changed"], (name, engine_id)
			assert row["core_changed"] == expected_row["core_changed"], (name, engine_id)
			for side in ("left", "right"):
				assert row[side]["status"] == expected_row[side]["status"], (name, engine_id)
				assert row[side]["judgment_status"] == expected_row[side]["judgment_status"], (
					name,
					engine_id,
				)
				assert row[side]["missing_count"] == len(expected_row[side].get("missing", ())), (
					name,
					engine_id,
				)
				assert row[side]["constrained_count"] == len(
					expected_row[side].get("constrained", ())
				), (name, engine_id)
				assert row[side]["inapplicable_count"] == len(
					expected_row[side].get("inapplicable", ())
				), (name, engine_id)
				if expected_row[side]["status"] == "determined":
					assert row[side]["verdict_value"] == expected_row[side]["value"], (
						name,
						engine_id,
					)
