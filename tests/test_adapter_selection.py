# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Selected profiles in the keyed comparison, sweep, and batch adapters.

The version-1 complete-context documents cannot represent the corrected 0.8
contracts, so these tests use the bundled keyed-premise documents and the
canonical engine registry.
"""

from __future__ import annotations

from typing import Any

import pytest

from morals import (
	BATCH_KEYED_SCHEMA_VERSION,
	COMPARISON_KEYED_SCHEMA_VERSION,
	SWEEP_KEYED_SCHEMA_VERSION,
	EngineSelectionError,
	MoralEngineRunner,
	UnknownEngineError,
	build_keyed_batch_document,
	build_keyed_comparison_document,
	build_keyed_sweep_document,
	load_bundled_document_case,
)
from morals.data.document_cases import BUNDLED_DOCUMENT_CASES

_KEYED_ENGINE_SET = ("kantian", "utilitarian", "ethics_of_care", "rossian")
_SELECTED_ENGINES = ("kantian", "utilitarian")


def _comparison_verdict_map(document: dict[str, Any]) -> dict[str, Any]:
	return {entry["engine"]: entry for entry in document["verdicts"]}


def test_keyed_adapter_documents_keep_their_version_three_shape() -> None:
	left = load_bundled_document_case("trolley_multitradition")
	right = load_bundled_document_case("trolley_bridge_multitradition")
	runner = MoralEngineRunner(select=list(_SELECTED_ENGINES))

	comparison = build_keyed_comparison_document(left, right, runner)
	assert comparison["schema_version"] == COMPARISON_KEYED_SCHEMA_VERSION
	assert comparison["document"] == "keyed-comparison"
	assert comparison["comparison_group"]["selected_engine_ids"] == list(_SELECTED_ENGINES)
	assert comparison["profile"]["engine_ids"] == list(_SELECTED_ENGINES)
	assert comparison["summary"]["comparison_scope"] == "selected_profile_only"

	sweep_runner = MoralEngineRunner(select=["kantian"])
	sweep = build_keyed_sweep_document(
		left, "kantian.motive", ["DUTY", "INCLINATION"], sweep_runner
	)
	assert sweep["schema_version"] == SWEEP_KEYED_SCHEMA_VERSION
	assert sweep["document"] == "keyed-sweep"
	assert sweep["summary"]["stability_scope"] == "tested_values_only"
	assert sweep["summary"]["value_scope"] == "exact_scalar_or_enum_only"

	batch = build_keyed_batch_document([left], runner)
	assert batch["schema_version"] == BATCH_KEYED_SCHEMA_VERSION
	assert batch["document"] == "keyed-batch"
	assert batch["summary"]["verdict_distributions_scope"] == "grouped_not_pooled"
	assert batch["groups"][0]["aggregation_scope"] == ("same_declared_profile_and_evaluand_only")


def test_each_selected_engine_matches_the_full_profile_on_every_keyed_case() -> None:
	full_runner = MoralEngineRunner()
	for name in BUNDLED_DOCUMENT_CASES:
		loaded = load_bundled_document_case(name)
		full = build_keyed_comparison_document(loaded, loaded, full_runner)
		full_verdicts = _comparison_verdict_map(full)
		for engine_id in _KEYED_ENGINE_SET:
			selected_runner = MoralEngineRunner(select=[engine_id])
			selected = build_keyed_comparison_document(loaded, loaded, selected_runner)
			entry = selected["verdicts"][0]
			assert entry["engine_id"] == engine_id
			assert entry["left"] == full_verdicts[entry["engine"]]["left"], (
				name,
				engine_id,
			)


def test_selected_comparison_records_one_profile_for_both_sides() -> None:
	left = load_bundled_document_case("trolley_multitradition")
	right = load_bundled_document_case("trolley_bridge_multitradition")
	runner = MoralEngineRunner(select=["rawlsian", "kantian"])
	document = build_keyed_comparison_document(left, right, runner)

	assert document["schema_version"] == COMPARISON_KEYED_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == ["kantian", "rawlsian"]
	assert [entry["engine"] for entry in document["verdicts"]] == ["Kantian", "Rawlsian"]
	assert document["summary"]["engines"] == 2
	assert document["comparison_group"]["grouping_scope"] == (
		"one_declared_profile_and_one_selected_runner"
	)
	for engine in document["profile"]["engines"]:
		assert engine["canonical"] is True
		assert engine["revision_covered"] is True
	assert document["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert document["engine"]["revision_authentication"] is False
	assert document["engine"]["premise_contract_version"]

	# Rawlsian is undetermined for these cases, so its row reports a status,
	# not a fabricated verdict.
	rawlsian = next(entry for entry in document["verdicts"] if entry["engine_id"] == "rawlsian")
	assert rawlsian["left"]["status"] == "undetermined"
	assert rawlsian["comparable"] is False


def test_selected_sweep_evaluates_the_swept_premise_and_records_scope() -> None:
	base = load_bundled_document_case("trolley_multitradition")
	runner = MoralEngineRunner(select=["kantian"])
	document = build_keyed_sweep_document(
		base,
		"kantian.motive",
		["DUTY", "INCLINATION"],
		runner,
	)

	assert document["schema_version"] == SWEEP_KEYED_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == ["kantian"]
	assert [point["value"] for point in document["points"]] == ["DUTY", "INCLINATION"]
	assert all(list(point["verdicts"]) == ["Kantian"] for point in document["points"])
	assert document["summary"]["engines"] == 1
	assert document["summary"]["value_transitions"] == 1
	assert document["summary"]["stable_engines"] == 0
	transition = document["transitions"][0]
	assert transition["from_verdict"] == "Permissible_From_Duty"
	assert transition["to_verdict"] == "Permissible_From_Inclination"
	assert transition["value_changed"] is True


def test_selected_batch_uses_only_selected_engines_and_keeps_failures() -> None:
	document = build_keyed_batch_document(
		[
			load_bundled_document_case("trolley_multitradition"),
			{"label": "bad", "source": "bad", "errors": ["missing field"]},
			load_bundled_document_case("trolley_incomplete"),
		],
		MoralEngineRunner(select=list(_SELECTED_ENGINES)),
	)

	assert document["schema_version"] == BATCH_KEYED_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == list(_SELECTED_ENGINES)
	assert document["summary"]["total_cases"] == 3
	assert document["summary"]["evaluated"] == 2
	assert document["summary"]["errors"] == 1
	assert document["summary"]["determined"] == 1
	assert document["summary"]["undetermined"] == 1
	assert [case["status"] for case in document["cases"]] == [
		"determined",
		"error",
		"undetermined",
	]
	assert set(document["cases"][0]["verdicts"]) == {"Kantian", "Utilitarian"}
	assert "result" not in document["cases"][1]
	assert document["cases"][2]["verdicts"]["Kantian"]["status"] == "undetermined"


def test_a_single_engine_batch_keeps_the_individual_distributions() -> None:
	document = build_keyed_batch_document(
		[load_bundled_document_case("trolley_multitradition")],
		MoralEngineRunner(select=["kantian"]),
	)
	group = document["groups"][0]
	assert group["status_counts"]["determined"] == 1
	assert group["verdict_distributions"]["Kantian"] == {"Permissible_From_Inclination": 1}
	assert group["core_distributions"]["Kantian"] == {
		"GOOD": 0,
		"BAD": 0,
		"NEUTRAL": 1,
	}


def test_a_multi_engine_batch_marks_the_grouped_profile_scope() -> None:
	document = build_keyed_batch_document(
		[load_bundled_document_case("trolley_multitradition")],
		MoralEngineRunner(select=list(_SELECTED_ENGINES)),
	)
	group = document["groups"][0]
	for engine_name in ("Kantian", "Utilitarian"):
		status = group["engine_status"][engine_name]
		assert status["determined"] == 1
		assert status["undetermined"] == 0
	assert document["summary"]["groups"] == 1
	assert document["summary"]["aggregation_scope"] == ("same_declared_profile_and_evaluand_only")


def test_an_undetermined_selected_engine_is_not_counted_as_neutral() -> None:
	document = build_keyed_batch_document(
		[load_bundled_document_case("trolley_incomplete")],
		MoralEngineRunner(select=["kantian"]),
	)
	case = document["cases"][0]
	assert case["status"] == "undetermined"
	assert case["verdicts"]["Kantian"]["status"] == "undetermined"
	assert case["verdicts"]["Kantian"]["missing"]
	group = document["groups"][0]
	assert group["verdict_distributions"]["Kantian"] == {}
	assert group["core_distributions"]["Kantian"] == {
		"GOOD": 0,
		"BAD": 0,
		"NEUTRAL": 0,
	}
	assert document["summary"]["determined"] == 0
	assert document["summary"]["undetermined"] == 1


def test_a_batch_failure_does_not_discard_valid_results() -> None:
	document = build_keyed_batch_document(
		[
			{"label": "invalid", "source": "invalid", "errors": ["missing field"]},
			load_bundled_document_case("trolley_multitradition"),
		],
		MoralEngineRunner(select=["kantian"]),
	)
	assert [case["status"] for case in document["cases"]] == ["error", "determined"]
	assert document["cases"][0]["errors"] == ["missing field"]
	assert document["cases"][1]["verdicts"]["Kantian"]["status"] == "determined"
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_adapter_selection_errors_are_explicit() -> None:
	with pytest.raises(UnknownEngineError, match="Unknown engine"):
		MoralEngineRunner(select=["not_an_engine"])
	with pytest.raises(EngineSelectionError, match="at least one"):
		MoralEngineRunner(select=[])
