# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Keyed-premise batches: statuses, grouping, and isolated errors."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import Any, Optional

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	MoralEngineRunner,
)
from morals.adapters.batch import BATCH_KEYED_SCHEMA_VERSION, build_keyed_batch_document
from morals.adapters.case_document import LoadedCase, parse_case_document
from morals.philosophy.assessment import AssessedCase, Assessment
from morals.philosophy.contracts import PremiseDefinition


def _kantian_premises(
	maxim_fails_conception: bool = False,
	include_will: bool = True,
) -> dict[str, dict[str, Any]]:
	premises: dict[str, dict[str, Any]] = {
		"kantian.maxim_fails_conception": {"value": maxim_fails_conception},
		"kantian.omission_fails_conception": {"value": False},
		"kantian.humanity_used_merely_as_means": {"value": False},
		"kantian.humanity_end_adopted": {"value": True},
		"kantian.motive": {"value": "DUTY"},
	}
	if include_will:
		premises["kantian.maxim_fails_will"] = {"value": False}
	return premises


def _document(
	label: str,
	maxim_fails_conception: bool = False,
	include_will: bool = True,
	action: str = "A person keeps a promise.",
	profile: Optional[str] = None,
) -> dict[str, Any]:
	document: dict[str, Any] = {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": label,
		"action": action,
		"premises": _kantian_premises(maxim_fails_conception, include_will),
	}
	if profile is not None:
		document["profile"] = profile
	return document


def _loaded(
	runner: MoralEngineRunner,
	label: str,
	maxim_fails_conception: bool = False,
	include_will: bool = True,
	action: str = "A person keeps a promise.",
	profile: Optional[str] = None,
) -> LoadedCase:
	return parse_case_document(
		_document(
			label,
			maxim_fails_conception=maxim_fails_conception,
			include_will=include_will,
			action=action,
			profile=profile,
		),
		runner.profile,
	)


def test_keyed_batch_groups_by_profile_and_evaluand_without_pooling() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	items = [
		_loaded(runner, "a", maxim_fails_conception=False),
		_loaded(runner, "b", maxim_fails_conception=True),
		_loaded(runner, "c", include_will=False),
		_loaded(runner, "d", action="A different action."),
	]
	document = build_keyed_batch_document(
		items,
		runner,
		sources=["a.json", "b.json", "c.json", "d.json"],
	)
	assert document["schema_version"] == BATCH_KEYED_SCHEMA_VERSION
	assert document["document"] == "keyed-batch"
	assert [entry["status"] for entry in document["cases"]] == [
		"determined",
		"determined",
		"undetermined",
		"determined",
	]
	assert [entry["group"] for entry in document["cases"]] == [0, 0, 0, 1]
	assert [entry["source"] for entry in document["cases"]] == [
		"a.json",
		"b.json",
		"c.json",
		"d.json",
	]
	assert document["groups"][0]["case_indices"] == [0, 1, 2]
	assert document["groups"][0]["profile"] is None
	assert document["groups"][0]["evaluand"] == "A person keeps a promise."
	assert document["groups"][0]["status_counts"] == {
		"determined": 2,
		"partial": 0,
		"undetermined": 1,
		"inapplicable": 0,
		"constrained": 0,
		"error": 0,
	}
	assert document["groups"][0]["engine_status"]["Kantian"] == {
		"determined": 2,
		"undetermined": 1,
		"non_determinate": 0,
		"missing": 1,
		"constrained": 0,
		"inapplicable": 0,
	}
	assert document["groups"][0]["verdict_distributions"]["Kantian"] == {
		"Permissible_From_Duty": 1,
		"Impermissible_Perfect_Duty": 1,
	}
	core_counts = document["groups"][0]["core_distributions"]["Kantian"]
	assert sum(core_counts.values()) == 2
	assert core_counts["BAD"] == 1
	assert core_counts["GOOD"] + core_counts["NEUTRAL"] == 1
	assert document["groups"][1]["case_indices"] == [3]
	assert document["summary"] == {
		"total_cases": 4,
		"evaluated": 4,
		"errors": 0,
		"determined": 3,
		"partial": 0,
		"undetermined": 1,
		"inapplicable": 0,
		"constrained": 0,
		"evaluated_judgments": 4,
		"determinate_judgments": 3,
		"non_determinate_judgments": 0,
		"undetermined_judgments": 1,
		"groups": 2,
		"aggregation_scope": "same_declared_profile_and_evaluand_only",
		"verdict_distributions_scope": "grouped_not_pooled",
	}
	# Distributions live only in groups; unrelated evaluands are never pooled.
	assert "verdict_distributions" not in document["summary"]
	assert json.dumps(document) == json.dumps(
		build_keyed_batch_document(
			items,
			runner,
			sources=["a.json", "b.json", "c.json", "d.json"],
		)
	)


def test_keyed_batch_keeps_declared_profile_groups_separate() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	items = [
		_loaded(runner, "a", profile="classic"),
		_loaded(runner, "b", profile="rich-0.8"),
	]
	document = build_keyed_batch_document(items, runner)
	assert [entry["group"] for entry in document["cases"]] == [0, 1]
	assert [group["profile"] for group in document["groups"]] == [
		"classic",
		"rich-0.8",
	]


def test_keyed_batch_isolates_a_contract_conflict_and_continues() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	definitions = {
		premise.definition.key: premise.definition for premise in runner.profile.premises
	}
	definition: PremiseDefinition = definitions["kantian.maxim_fails_conception"]
	incompatible = replace(definition, version="999")
	bad_case = AssessedCase.from_entries(
		"bad",
		{"kantian.maxim_fails_conception": Assessment.exact(False)},
		{definition.key: incompatible},
	)
	document = build_keyed_batch_document(
		[
			bad_case,
			_loaded(runner, "good"),
		],
		runner,
	)
	assert document["cases"][0]["status"] == "error"
	assert "could not evaluate" in document["cases"][0]["errors"][0]
	assert document["cases"][0]["case"]["label"] == "bad"
	assert document["cases"][1]["status"] == "determined"
	assert document["summary"]["errors"] == 1
	assert document["summary"]["evaluated"] == 1
	assert document["groups"][0]["status_counts"]["error"] == 1


def test_keyed_batch_records_an_input_failure_without_a_group() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	document = build_keyed_batch_document(
		[
			{"label": "bad", "source": "bad.json", "errors": ["invalid JSON"]},
			_loaded(runner, "good"),
		],
		runner,
		sources=["bad.json", "good.json"],
	)
	bad = document["cases"][0]
	assert bad["status"] == "error"
	assert bad["errors"] == ["invalid JSON"]
	assert "group" not in bad
	assert document["cases"][1]["group"] == 0
	assert document["groups"][0]["case_indices"] == [1]
	assert document["summary"]["total_cases"] == 2
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_keyed_batch_requires_sources_to_match_items() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	with pytest.raises(ValueError, match="one label per batch item"):
		build_keyed_batch_document([_loaded(runner, "a")], runner, sources=["a", "b"])
	with pytest.raises(ValueError, match="at least one case"):
		build_keyed_batch_document([], runner)
	with pytest.raises(TypeError, match="MoralEngineRunner"):
		build_keyed_batch_document([_loaded(runner, "a")], object())  # type: ignore[arg-type]
