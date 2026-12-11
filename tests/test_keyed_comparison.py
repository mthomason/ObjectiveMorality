# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Keyed-premise comparison: statuses, verdicts, and profile grouping."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import Any, Optional

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	MoralEngineRunner,
	load_bundled_document_case,
)
from morals.adapters.case_document import LoadedCase, parse_case_document
from morals.adapters.comparison import (
	COMPARISON_KEYED_SCHEMA_VERSION,
	build_keyed_comparison_document,
	compare_keyed_assessments,
)
from morals.cli import reporting
from morals.philosophy.assessment import AssessedCase, Assessment
from morals.philosophy.contracts import PremiseDefinition


def _kantian_premises(maxim_fails_conception: bool) -> dict[str, dict[str, Any]]:
	return {
		"kantian.maxim_fails_conception": {"value": maxim_fails_conception},
		"kantian.maxim_fails_will": {"value": False},
		"kantian.omission_fails_conception": {"value": False},
		"kantian.humanity_used_merely_as_means": {"value": False},
		"kantian.humanity_end_adopted": {"value": True},
		"kantian.motive": {"value": "DUTY"},
	}


def _document(
	label: str,
	premises: dict[str, dict[str, Any]],
	action: str = "A person keeps a promise.",
	profile: Optional[str] = None,
) -> dict[str, Any]:
	document: dict[str, Any] = {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": label,
		"action": action,
		"premises": premises,
	}
	if profile is not None:
		document["profile"] = profile
	return document


def _loaded(
	runner: MoralEngineRunner,
	label: str,
	maxim_fails_conception: bool,
) -> LoadedCase:
	return parse_case_document(
		_document(label, _kantian_premises(maxim_fails_conception)),
		runner.profile,
	)


def test_keyed_comparison_reports_status_verdict_and_core() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	document = build_keyed_comparison_document(
		_loaded(runner, "left", False),
		_loaded(runner, "right", True),
		runner,
	)
	assert document["schema_version"] == COMPARISON_KEYED_SCHEMA_VERSION
	assert document["document"] == "keyed-comparison"
	assert document["comparison_group"]["declared_profile"] is None
	assert document["comparison_group"]["selected_engine_ids"] == ["kantian"]
	assert document["cases"]["left"]["status"] == "determined"
	assert document["cases"]["left"]["case"]["action"] == "A person keeps a promise."
	assert document["cases"]["left"]["case"]["format"] == CASE_DOCUMENT_FORMAT
	assert document["premise_diff"] == [
		{
			"key": "kantian.maxim_fails_conception",
			"op": "changed",
			"left": {"value": False},
			"right": {"value": True},
		}
	]
	row = document["verdicts"][0]
	assert row["engine"] == "Kantian"
	assert row["comparable"] is True
	assert row["left"]["status"] == "determined"
	assert row["right"]["status"] == "determined"
	assert row["left"]["core"] in {"GOOD", "NEUTRAL"}
	assert row["right"]["core"] == "BAD"
	assert row["value_changed"] is True
	assert row["core_changed"] is True
	assert row["status_changed"] is False
	assert document["summary"]["both_determined"] == 1
	assert document["summary"]["value_changed"] == 1
	assert document["summary"]["comparison_scope"] == "selected_profile_only"
	# The document is stable JSON output.
	assert json.dumps(document) == json.dumps(
		build_keyed_comparison_document(
			_loaded(runner, "left", False),
			_loaded(runner, "right", True),
			runner,
		)
	)


def test_a_partial_basis_is_named_in_a_keyed_comparison() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	partial_premises = {"kantian.maxim_fails_conception": {"value": True}}
	left = parse_case_document(_document("left", partial_premises), runner.profile)
	right = parse_case_document(_document("right", partial_premises), runner.profile)
	document = build_keyed_comparison_document(left, right, runner)
	assert document["cases"]["left"]["verdicts"]["Kantian"]["partial_basis"] is True

	text = reporting.render_compare(document, "text", detail="standard")
	assert "Impermissible Perfect Duty [BAD] [partial basis]" in text
	assert text.count("Partial basis:") == 1


def test_keyed_comparison_never_invents_a_verdict_for_an_undetermined_side() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	incomplete = _kantian_premises(False)
	del incomplete["kantian.maxim_fails_will"]
	right = parse_case_document(_document("right", incomplete), runner.profile)
	document = build_keyed_comparison_document(
		_loaded(runner, "left", False),
		right,
		runner,
	)
	row = document["verdicts"][0]
	assert row["right"]["status"] == "undetermined"
	assert row["right"]["missing"] == ["kantian.maxim_fails_will"]
	assert "value" not in row["right"]
	assert row["comparable"] is False
	assert row["status_changed"] is True
	assert row["value_changed"] is None
	assert row["core_changed"] is None
	assert document["cases"]["right"]["readiness"]["kantian"] == {
		"ready": False,
		"missing": ["kantian.maxim_fails_will"],
		"constrained": [],
		"inapplicable": [],
	}
	assert document["summary"]["both_determined"] == 0
	assert document["summary"]["either_undetermined"] == 1
	assert document["summary"]["status_changed"] == 1
	assert document["summary"]["value_changed"] == 0


def test_keyed_comparison_rejects_different_declared_profiles() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	left = parse_case_document(
		_document("left", _kantian_premises(False), profile="classic"),
		runner.profile,
	)
	right = parse_case_document(
		_document("right", _kantian_premises(True), profile="rich-0.8"),
		runner.profile,
	)
	with pytest.raises(ValueError, match="different declared profiles"):
		build_keyed_comparison_document(left, right, runner)

	undeclared = parse_case_document(
		_document("undeclared", _kantian_premises(True)),
		runner.profile,
	)
	with pytest.raises(ValueError, match="no declared profile"):
		build_keyed_comparison_document(left, undeclared, runner)


def _definition(runner: MoralEngineRunner, key: str) -> PremiseDefinition:
	for premise in runner.profile.premises:
		if premise.definition.key == key:
			return premise.definition
	raise AssertionError(f"missing definition {key}")


def test_keyed_comparison_rejects_incompatible_shared_definitions() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	definition = _definition(runner, "kantian.maxim_fails_conception")
	incompatible = replace(definition, semantics_id="test.incompatible.v1")
	left = AssessedCase.from_entries(
		"left",
		{"kantian.maxim_fails_conception": Assessment.exact(False)},
		{definition.key: definition},
	)
	right = AssessedCase.from_entries(
		"right",
		{"kantian.maxim_fails_conception": Assessment.exact(False)},
		{definition.key: incompatible},
	)
	with pytest.raises(ValueError, match="incompatible definitions"):
		compare_keyed_assessments(left, right)
	with pytest.raises(ValueError, match="incompatible definitions"):
		build_keyed_comparison_document(left, right, runner)


def test_keyed_comparison_detects_added_and_removed_unknown_entries() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	definitions = {
		premise.definition.key: premise.definition for premise in runner.profile.premises
	}
	left = AssessedCase.from_entries(
		"left",
		{"kantian.maxim_fails_conception": Assessment.exact(False)},
		definitions,
	)
	right = AssessedCase.from_entries(
		"right",
		{"kantian.maxim_fails_will": Assessment.exact(True)},
		definitions,
	)
	assert compare_keyed_assessments(left, right) == [
		{"key": "kantian.maxim_fails_conception", "op": "removed", "left": {"value": False}},
		{"key": "kantian.maxim_fails_will", "op": "added", "right": {"value": True}},
	]
	assert compare_keyed_assessments(left, left) == []


def test_keyed_comparison_uses_first_pass_tradition_premises() -> None:
	runner = MoralEngineRunner(select=["confucian"])
	base: dict[str, dict[str, Any]] = {
		"confucian.humane_concern": {"value": True},
		"confucian.rightness_over_advantage": {"value": True},
		"confucian.filial_conduct": {"value": "NOT_AT_ISSUE"},
		"confucian.care_order": {"value": "KIN_FIRST"},
		"confucian.public_duty": {"value": "NOT_AT_ISSUE"},
	}
	without_form = dict(base)
	without_form["confucian.ritual_fit"] = {"value": False}
	with_form = dict(base)
	with_form["confucian.ritual_fit"] = {"value": True}
	document = build_keyed_comparison_document(
		parse_case_document(_document("without", without_form), runner.profile),
		parse_case_document(_document("with", with_form), runner.profile),
		runner,
	)
	row = document["verdicts"][0]
	assert row["engine"] == "Confucian"
	assert row["left"]["value"] == "Unrefined"
	assert row["right"]["value"] == "Exemplary"
	assert row["left"]["core"] == "NEUTRAL"
	assert row["right"]["core"] == "GOOD"


def test_a_determined_conflict_is_not_a_comparable_value_change() -> None:
	"""A Rossian conflict is a determined finding, not a moral verdict to compare.

	Both bundled Rossian documents are evaluation-determined: one reports
	JUDGMENT_REQUIRED (a conflict) and the other INSUFFICIENT_INFORMATION. The
	comparison must not call that a comparable value change or treat either
	side's NEUTRAL core as a moral conclusion.
	"""
	runner = MoralEngineRunner(select=["rossian"])
	left = load_bundled_document_case("rossian_judgment_required", runner.profile)
	right = load_bundled_document_case("rossian_insufficient_information", runner.profile)
	document = build_keyed_comparison_document(left, right, runner)
	row = document["verdicts"][0]
	assert row["left"]["status"] == "determined"
	assert row["right"]["status"] == "determined"
	assert row["left"]["judgment_status"] == "conflict"
	assert row["right"]["judgment_status"] == "insufficient_information"
	assert row["comparable"] is False
	assert row["value_changed"] is None
	assert row["core_changed"] is None
	assert row["status_changed"] is True
	assert document["summary"]["both_determined"] == 0
	assert document["summary"]["non_determinate"] == 1
	assert document["summary"]["value_changed"] == 0
	assert document["summary"]["core_changed"] == 0
