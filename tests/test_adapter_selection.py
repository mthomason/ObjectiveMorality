# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Selected profiles in the comparison, sweep, and batch adapters."""

from __future__ import annotations

from typing import Any, Optional

import pytest

from morals import (
	BATCH_SCHEMA_VERSION,
	BATCH_SELECTION_SCHEMA_VERSION,
	COMPARISON_SCHEMA_VERSION,
	COMPARISON_SELECTION_SCHEMA_VERSION,
	SWEEP_SCHEMA_VERSION,
	SWEEP_SELECTION_SCHEMA_VERSION,
	AssessedCase,
	BatchItem,
	Consequences,
	MoralContext,
	build_batch_document,
	build_comparison_document,
	build_sweep_document,
	load_bundled_case,
)
from morals.data.catalog import BUNDLED_CASES


def _item(name: str, source: str = "") -> BatchItem:
	return {
		"label": name,
		"source": source or name,
		"context": load_bundled_case(name),
	}


def test_default_adapter_documents_keep_their_version_one_shape() -> None:
	left = load_bundled_case("trolley_switch")
	right = load_bundled_case("trolley_fat_man")

	comparison = build_comparison_document("left", left, "right", right)
	assert comparison["schema_version"] == COMPARISON_SCHEMA_VERSION
	assert "profile" not in comparison
	assert "consistency_scope" not in comparison
	assert comparison["engine"] == {
		"version": comparison["engine"]["version"],
		"revision": comparison["engine"]["revision"],
	}

	sweep = build_sweep_document("left", left, "consequences.net_utility", [-1, 0, 1])
	assert sweep["schema_version"] == SWEEP_SCHEMA_VERSION
	assert "profile" not in sweep
	assert "consistency_scope" not in sweep
	assert len(sweep["points"][0]["verdicts"]) == 8

	batch = build_batch_document([_item("trolley_switch")])
	assert batch["schema_version"] == BATCH_SCHEMA_VERSION
	assert "profile" not in batch
	assert "undetermined" not in batch["summary"]
	assert "agreement_scope" not in batch["summary"]
	assert len(batch["cases"][0]["result"]["verdicts"]) == 8


def test_each_selected_engine_matches_the_full_profile_on_every_bundled_case() -> None:
	from morals import DEFAULT_ENGINE_IDS

	for name in BUNDLED_CASES:
		context = load_bundled_case(name)
		full = build_comparison_document("left", context, "right", context)
		full_verdicts = {entry["engine"]: entry["left"] for entry in full["verdicts"]}
		for engine_id in DEFAULT_ENGINE_IDS:
			selected = build_comparison_document("left", context, "right", context, [engine_id])
			entry = selected["verdicts"][0]
			assert entry["left"] == full_verdicts[entry["engine"]], (
				name,
				engine_id,
			)


def test_selected_comparison_records_one_profile_for_both_sides() -> None:
	left = load_bundled_case("trolley_switch")
	right = load_bundled_case("trolley_fat_man")
	document = build_comparison_document("left", left, "right", right, ["rawlsian", "kantian"])

	assert document["schema_version"] == COMPARISON_SELECTION_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == ["kantian", "rawlsian"]
	assert [entry["engine"] for entry in document["verdicts"]] == ["Kantian", "Rawlsian"]
	assert document["summary"]["engines"] == 2
	assert set(document["consistency_scope"]) == {"left", "right"}
	scope = document["consistency_scope"]["left"]
	assert scope["selected_engines"] == ["kantian", "rawlsian"]
	assert any(
		skipped["check_id"] == "virtue_care_divergence" for skipped in scope["checks_skipped"]
	)
	for engine in document["profile"]["engines"]:
		assert engine["canonical"] is True
		assert engine["revision_covered"] is True
	assert document["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert document["engine"]["revision_authentication"] is False
	assert document["engine"]["premise_contract_version"]


def test_selected_sweep_evaluates_the_swept_premise_and_records_scope() -> None:
	base = load_bundled_case("trolley_switch")
	document = build_sweep_document(
		"trolley_switch",
		base,
		"agent.agent_type",
		["STRANGER", "FRIEND"],
		["kantian"],
	)

	assert document["schema_version"] == SWEEP_SELECTION_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == ["kantian"]
	assert [point["value"] for point in document["points"]] == ["STRANGER", "FRIEND"]
	assert [point["premises"]["agent"]["agent_type"] for point in document["points"]] == [
		"STRANGER",
		"FRIEND",
	]
	assert all(list(point["verdicts"]) == ["Kantian"] for point in document["points"])
	assert document["summary"]["engines"] == 1
	assert document["consistency_scope"]["selected_engines"] == ["kantian"]
	assert any(
		skipped["reason"] == "engine_not_selected"
		for skipped in document["consistency_scope"]["checks_skipped"]
	)
	# Kantian does not read agent.agent_type. The explicit sweep must still be
	# evaluated and truthfully report that its verdict did not change.
	assert document["transitions"] == []
	assert document["summary"]["stable_engines"] == 1


def test_selected_batch_uses_only_selected_engines_and_keeps_failures() -> None:
	document = build_batch_document(
		[
			_item("trolley_switch"),
			{"label": "bad", "source": "bad", "errors": ["missing field"]},
		],
		["rawlsian", "kantian"],
	)

	assert document["schema_version"] == BATCH_SELECTION_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == ["kantian", "rawlsian"]
	assert document["summary"]["total_cases"] == 2
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1
	assert document["summary"]["undetermined"] == 0
	assert document["summary"]["agreement_scope"] == "selected_profile"
	assert document["summary"]["single_engine"] is False
	assert set(document["summary"]["verdict_distributions"]) == {"Kantian", "Rawlsian"}
	assert document["cases"][0]["result"]["document"] == "profile-result"
	assert set(document["cases"][0]["result"]["verdicts"]) == {"Kantian", "Rawlsian"}
	assert "result" not in document["cases"][1]


def test_a_single_engine_batch_is_marked_as_not_cross_tradition_agreement() -> None:
	document = build_batch_document([_item("trolley_switch")], ["kantian"])
	summary = document["summary"]
	assert summary["single_engine"] is True
	assert summary["cross_tradition_agreement_applicable"] is False
	assert summary["agreement_scope"] == "not_applicable_single_engine"
	assert summary["unanimous_count"] == 0
	assert summary["non_unanimous_count"] == 0
	assert summary["unanimous_cases"] == []
	assert summary["non_unanimous_cases"] == []
	assert document["core_agreement"] == []
	# The individual verdict and core distributions remain meaningful.
	assert summary["verdict_distributions"]["Kantian"] == {"Permissible": 1}
	assert summary["core_distributions"]["Kantian"] == {
		"GOOD": 1,
		"BAD": 0,
		"NEUTRAL": 0,
	}
	assert summary["core_totals"] == {"GOOD": 1, "BAD": 0, "NEUTRAL": 0}


def test_a_multi_engine_batch_marks_cross_tradition_agreement_applicable() -> None:
	document = build_batch_document([_item("trolley_switch")], ["kantian", "rawlsian"])
	summary = document["summary"]
	assert summary["single_engine"] is False
	assert summary["cross_tradition_agreement_applicable"] is True
	assert summary["agreement_scope"] == "selected_profile"
	assert summary["unanimous_count"] + summary["non_unanimous_count"] == 1
	assert len(document["core_agreement"]) == 1


def test_an_undetermined_selected_engine_is_not_counted_as_neutral(
	monkeypatch: Any,
) -> None:
	def partial_from_context(
		cls: type[AssessedCase],
		context: MoralContext,
		label: Optional[str] = None,
	) -> AssessedCase:
		return AssessedCase.from_entries(label or "undetermined", {})

	monkeypatch.setattr(
		AssessedCase,
		"from_context",
		classmethod(partial_from_context),
	)
	document = build_batch_document([_item("trolley_switch")], ["kantian", "rawlsian"])
	case = document["cases"][0]
	assert case["status"] == "undetermined"
	assert case["result"]["document"] == "profile-result"
	assert case["result"]["verdicts"]["Kantian"]["status"] == "undetermined"
	assert document["summary"]["evaluated"] == 0
	assert document["summary"]["errors"] == 0
	assert document["summary"]["undetermined"] == 1
	assert document["summary"]["verdict_distributions"] == {}
	assert document["summary"]["core_totals"] == {"GOOD": 0, "BAD": 0, "NEUTRAL": 0}
	assert document["core_agreement"] == []


def test_an_invalid_selected_case_does_not_discard_valid_results() -> None:
	invalid = load_bundled_case("trolley_switch")
	object.__setattr__(invalid.consequences, "net_utility", "not an integer")
	document = build_batch_document(
		[
			{"label": "invalid", "source": "invalid", "context": invalid},
			_item("tell_a_lie"),
		],
		["kantian"],
	)
	assert [case["status"] for case in document["cases"]] == ["error", "ok"]
	assert "could not prepare the case" in document["cases"][0]["errors"][0]
	assert document["cases"][0]["premises"]["consequences"]["net_utility"] == "not an integer"
	assert document["cases"][1]["result"]["document"] == "profile-result"
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_a_selected_evaluation_failure_does_not_discard_valid_results() -> None:
	huge = MoralContext(consequences=Consequences(net_utility=10**400))
	document = build_batch_document(
		[
			{"label": "huge", "source": "huge", "context": huge},
			_item("trolley_switch"),
		],
		["utilitarian"],
	)
	assert [case["status"] for case in document["cases"]] == ["error", "ok"]
	assert "could not evaluate" in document["cases"][0]["errors"][0]
	assert document["cases"][0]["premises"] == huge.to_dict()
	assert document["cases"][1]["result"]["document"] == "profile-result"
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_an_invalid_default_case_does_not_discard_valid_results() -> None:
	invalid = load_bundled_case("trolley_switch")
	object.__setattr__(invalid.consequences, "net_utility", "not an integer")
	document = build_batch_document(
		[
			{"label": "invalid", "source": "invalid", "context": invalid},
			_item("tell_a_lie"),
		]
	)
	assert [case["status"] for case in document["cases"]] == ["error", "ok"]
	assert "could not evaluate" in document["cases"][0]["errors"][0]
	assert document["cases"][1]["result"]["verdicts"]["Kantian"]["value"] in {
		"Permissible",
		"Impermissible",
	}
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_an_engine_verdict_failure_is_not_swallowed(monkeypatch: Any) -> None:
	from morals import EngineVerdictError, MoralEngineRunner

	def fail(
		self: MoralEngineRunner,
		label: str,
		case: AssessedCase,
	) -> Any:
		raise EngineVerdictError("engine returned a value outside its contract")

	monkeypatch.setattr(MoralEngineRunner, "run_case", fail)
	with pytest.raises(EngineVerdictError, match="outside its contract"):
		build_batch_document([_item("trolley_switch")], ["kantian"])


def test_adapter_selection_errors_are_explicit() -> None:
	context: MoralContext = load_bundled_case("trolley_switch")
	try:
		build_comparison_document("left", context, "right", context, ["not_an_engine"])
	except ValueError as error:
		assert "Unknown engine" in str(error)
	else:
		raise AssertionError("an unknown selected engine must fail")

	try:
		build_sweep_document("left", context, "consequences.net_utility", [0], [])
	except ValueError as error:
		assert "at least one engine" in str(error)
	else:
		raise AssertionError("an empty selected profile must fail")
