# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Batch evaluation: per-case entries, distributions, and agreement measures."""

from __future__ import annotations

import json

import pytest

from morals import (
	BATCH_SCHEMA_VERSION,
	BatchItem,
	Consequences,
	MoralContext,
	__version__,
	build_batch_document,
	load_bundled_case,
)
from morals.adapters.revision import engine_revision


def _case_item(name: str, source: str = "", label: str = "") -> BatchItem:
	return {
		"label": label or name,
		"source": source or name,
		"context": load_bundled_case(name),
	}


def test_batch_document_shape_and_input_order() -> None:
	document = build_batch_document([_case_item("trolley_switch"), _case_item("trolley_fat_man")])
	assert document["schema_version"] == BATCH_SCHEMA_VERSION
	assert [case["index"] for case in document["cases"]] == [0, 1]
	assert [case["name"] for case in document["cases"]] == [
		"trolley_switch",
		"trolley_fat_man",
	]
	assert all(case["status"] == "ok" for case in document["cases"])
	assert document["summary"]["total_cases"] == 2
	assert document["summary"]["evaluated"] == 2
	assert document["summary"]["errors"] == 0
	assert document["engine"] == {"version": __version__, "revision": engine_revision()}


def test_mixed_ok_and_error_items_keep_every_failure() -> None:
	document = build_batch_document(
		[
			{
				"label": "good",
				"source": "good.json",
				"context": load_bundled_case("trolley_switch"),
			},
			{"label": "bad", "source": "bad.json", "errors": ["missing field"]},
		]
	)
	assert [case["status"] for case in document["cases"]] == ["ok", "error"]
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1
	assert "result" not in document["cases"][1]
	assert document["cases"][1]["errors"] == ["missing field"]
	# An input failure never built a context, so it has no premises.
	assert "premises" not in document["cases"][1]


def test_evaluation_failure_is_recorded_and_others_continue() -> None:
	huge = MoralContext(consequences=Consequences(net_utility=10**400))
	document = build_batch_document(
		[
			{"label": "huge", "source": "huge", "context": huge},
			{"label": "ok", "source": "ok", "context": load_bundled_case("trolley_switch")},
		]
	)
	assert document["cases"][0]["status"] == "error"
	assert "could not evaluate" in document["cases"][0]["errors"][0]
	# The case validated; its effective premises are preserved for investigation.
	assert document["cases"][0]["premises"] == huge.to_dict()
	assert "result" not in document["cases"][0]
	assert document["cases"][1]["status"] == "ok"
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_distribution_invariants() -> None:
	document = build_batch_document([_case_item("trolley_switch"), _case_item("trolley_fat_man")])
	summary = document["summary"]
	evaluated = summary["evaluated"]
	for counts in summary["verdict_distributions"].values():
		assert sum(counts.values()) == evaluated
	for counts in summary["core_distributions"].values():
		assert list(counts) == ["GOOD", "BAD", "NEUTRAL"]
		assert sum(counts.values()) == evaluated
	assert sum(summary["core_totals"].values()) == 8 * evaluated


def test_unanimous_non_unanimous_and_tied_plurality() -> None:
	document = build_batch_document(
		[
			_case_item("charitable_donation"),
			_case_item("trolley_switch"),
			_case_item("report_authorized"),
		]
	)
	summary = document["summary"]
	assert summary["unanimous_count"] == 1
	assert summary["non_unanimous_count"] == 2
	assert [reference["name"] for reference in summary["unanimous_cases"]] == [
		"charitable_donation"
	]
	assert [reference["name"] for reference in summary["non_unanimous_cases"]] == [
		"trolley_switch",
		"report_authorized",
	]
	for reference in summary["unanimous_cases"] + summary["non_unanimous_cases"]:
		assert set(reference) == {"index", "name", "source"}

	# report_authorized splits GOOD 4 / NEUTRAL 4. The document reports both tied
	# cores instead of selecting one as a winner.
	tie = next(
		agreement
		for agreement in document["core_agreement"]
		if agreement["name"] == "report_authorized"
	)
	assert tie["unanimous"] is False
	assert tie["plurality_cores"] == ["GOOD", "NEUTRAL"]
	assert tie["plurality_tied"] is True
	assert set(tie["groups"]) == {"GOOD", "NEUTRAL"}
	assert sum(len(engines) for engines in tie["groups"].values()) == 8
	assert "agreements" not in tie
	assert "disagreements" not in tie


def test_duplicate_labels_stay_unambiguous() -> None:
	document = build_batch_document(
		[
			{"label": "same", "source": "a.json", "context": load_bundled_case("trolley_switch")},
			{"label": "same", "source": "b.json", "context": load_bundled_case("trolley_fat_man")},
		]
	)
	assert [case["index"] for case in document["cases"]] == [0, 1]
	assert [case["source"] for case in document["cases"]] == ["a.json", "b.json"]
	references = document["summary"]["non_unanimous_cases"]
	assert [reference["index"] for reference in references] == [0, 1]
	assert [reference["source"] for reference in references] == ["a.json", "b.json"]
	assert [agreement["source"] for agreement in document["core_agreement"]] == [
		"a.json",
		"b.json",
	]


def test_consistency_is_deduplicated_in_first_seen_order() -> None:
	document = build_batch_document(
		[
			{"label": "same", "source": "a", "context": load_bundled_case("trolley_fat_man")},
			{"label": "same", "source": "b", "context": load_bundled_case("trolley_fat_man")},
		]
	)
	assert len(document["consistency"]) == 1
	assert document["consistency"][0] == document["cases"][0]["result"]["consistency"][0]


def test_batch_is_deterministic() -> None:
	items = [_case_item("trolley_switch"), _case_item("trolley_fat_man")]
	first = json.dumps(build_batch_document(items))
	second = json.dumps(build_batch_document(items))
	assert first == second


def test_empty_batch_is_rejected() -> None:
	with pytest.raises(ValueError):
		build_batch_document([])


def test_zero_evaluated_cases_gives_empty_distributions() -> None:
	document = build_batch_document([{"label": "bad", "source": "bad", "errors": ["x"]}])
	summary = document["summary"]
	assert summary["verdict_distributions"] == {}
	assert summary["core_distributions"] == {}
	assert summary["core_totals"] == {"GOOD": 0, "BAD": 0, "NEUTRAL": 0}
	assert summary["unanimous_cases"] == []
	assert summary["non_unanimous_cases"] == []
	assert document["core_agreement"] == []
