# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Keyed-premise sweeps: exact scalar domains, statuses, and transitions."""

from __future__ import annotations

import json
from typing import Any

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	MoralEngineRunner,
)
from morals.adapters.case_document import LoadedCase, parse_case_document
from morals.adapters.sweep import (
	SWEEP_KEYED_SCHEMA_VERSION,
	build_keyed_sweep_document,
	keyed_sweep_premise_kind,
	keyed_sweep_support,
)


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


def _document(premises: dict[str, dict[str, Any]]) -> dict[str, Any]:
	return {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": "sweep_case",
		"action": "A person keeps a promise.",
		"premises": premises,
	}


def _loaded(
	runner: MoralEngineRunner,
	premises: dict[str, dict[str, Any]],
) -> LoadedCase:
	return parse_case_document(_document(premises), runner.profile)


def test_keyed_sweep_reports_points_transitions_and_stable_runs() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	base = _loaded(runner, _kantian_premises())
	document = build_keyed_sweep_document(
		base,
		"kantian.maxim_fails_conception",
		[False, True],
		runner,
	)
	assert document["schema_version"] == SWEEP_KEYED_SCHEMA_VERSION
	assert document["document"] == "keyed-sweep"
	assert document["swept"] == {
		"key": "kantian.maxim_fails_conception",
		"kind": "boolean",
		"base_value": False,
		"base_assessed": True,
	}
	assert document["case"]["name"] == "sweep_case"
	assert document["case"]["document"]["format"] == CASE_DOCUMENT_FORMAT
	assert [point["value"] for point in document["points"]] == [False, True]
	assert all(point["status"] == "determined" for point in document["points"])
	assert [point["verdicts"]["Kantian"]["status"] for point in document["points"]] == [
		"determined",
		"determined",
	]
	left_verdict = document["points"][0]["verdicts"]["Kantian"]
	right_verdict = document["points"][1]["verdicts"]["Kantian"]
	assert left_verdict["value"] == "Permissible_From_Duty"
	assert right_verdict["value"] == "Impermissible_Perfect_Duty"
	assert right_verdict["core"] == "BAD"
	assert left_verdict["core"] != right_verdict["core"]
	assert document["transitions"] == [
		{
			"engine": "Kantian",
			"from_index": 0,
			"to_index": 1,
			"from_value": False,
			"to_value": True,
			"from_status": "determined",
			"to_status": "determined",
			"from_judgment_status": "determinate",
			"to_judgment_status": "determinate",
			"execution_status_changed": False,
			"judgment_status_changed": False,
			"from_verdict": left_verdict["value"],
			"to_verdict": right_verdict["value"],
			"from_reported_verdict": left_verdict["value"],
			"to_reported_verdict": right_verdict["value"],
			"from_core": left_verdict["core"],
			"to_core": right_verdict["core"],
			"status_changed": False,
			"value_changed": True,
			"core_changed": True,
		}
	]
	assert document["stable_runs"] == [
		{
			"engine": "Kantian",
			"start_index": 0,
			"end_index": 0,
			"start_value": False,
			"end_value": False,
			"count": 1,
			"status": "determined",
			"outcome": "determined",
			"judgment_status": "determinate",
			"judgment_determinate": True,
			"reported_verdict": left_verdict["value"],
			"verdict": left_verdict["value"],
			"core": left_verdict["core"],
		},
		{
			"engine": "Kantian",
			"start_index": 1,
			"end_index": 1,
			"start_value": True,
			"end_value": True,
			"count": 1,
			"status": "determined",
			"outcome": "determined",
			"judgment_status": "determinate",
			"judgment_determinate": True,
			"reported_verdict": right_verdict["value"],
			"verdict": right_verdict["value"],
			"core": right_verdict["core"],
		},
	]
	assert document["summary"]["evaluations"] == 2
	assert document["summary"]["engines"] == 1
	assert document["summary"]["value_transitions"] == 1
	assert document["summary"]["core_transitions"] == 1
	assert document["summary"]["stability_scope"] == "tested_values_only"
	assert document["summary"]["value_scope"] == "exact_scalar_or_enum_only"
	assert json.dumps(document) == json.dumps(
		build_keyed_sweep_document(
			base,
			"kantian.maxim_fails_conception",
			[False, True],
			runner,
		)
	)


def test_keyed_sweep_reports_partial_basis_and_undetermined_points() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	base = _loaded(runner, _kantian_premises(include_will=False))
	document = build_keyed_sweep_document(
		base,
		"kantian.maxim_fails_conception",
		[False, True],
		runner,
	)
	assert [point["status"] for point in document["points"]] == [
		"undetermined",
		"determined",
	]
	undetermined = document["points"][0]["verdicts"]["Kantian"]
	assert undetermined["status"] == "undetermined"
	assert undetermined["missing"] == ["kantian.maxim_fails_will"]
	assert "value" not in undetermined

	# A true perfect-duty failure is decisive without the missing maxim fact;
	# the sweep reports the partial basis instead of inventing a full assessment.
	partial = document["points"][1]["verdicts"]["Kantian"]
	assert partial["status"] == "determined"
	assert partial["partial_basis"] is True
	assert partial["value"] == "Impermissible_Perfect_Duty"
	assert partial["decisive_premises"] == ["kantian.maxim_fails_conception"]
	assert partial["missing"] == ["kantian.maxim_fails_will"]

	assert len(document["transitions"]) == 1
	assert document["transitions"][0]["status_changed"] is True
	assert document["transitions"][0]["from_status"] == "undetermined"
	assert document["transitions"][0]["to_status"] == "determined"
	assert document["summary"]["points_with_undetermined_engines"] == 1


def test_keyed_sweep_does_not_mutate_the_base_case() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	base = _loaded(runner, _kantian_premises())
	before = json.loads(json.dumps(base.case.to_document()))
	build_keyed_sweep_document(
		base,
		"kantian.maxim_fails_conception",
		[False, True],
		runner,
	)
	assert base.case.to_document() == before


def test_keyed_sweep_reports_non_scalar_premises_as_unsupported() -> None:
	text_runner = MoralEngineRunner(select=["contractualist"])
	text_support = {entry["key"]: entry for entry in keyed_sweep_support(text_runner.profile)}
	text = text_support["contractualist.principle"]
	assert text["supported"] is False
	assert text["kind"] is None
	assert "text" in (text["reason"] or "")
	text_base = _loaded(text_runner, {})
	with pytest.raises(ValueError, match="text premise"):
		build_keyed_sweep_document(
			text_base,
			"contractualist.principle",
			["a principle"],
			text_runner,
		)

	list_runner = MoralEngineRunner(select=["utilitarian"])
	list_support = {entry["key"]: entry for entry in keyed_sweep_support(list_runner.profile)}
	list_entry = list_support["utilitarian.alternative_utilities"]
	assert list_entry["supported"] is False
	assert "list" in (list_entry["reason"] or "")
	list_base = _loaded(list_runner, {})
	with pytest.raises(ValueError, match="list premise"):
		build_keyed_sweep_document(
			list_base,
			"utilitarian.alternative_utilities",
			[[1, 2]],
			list_runner,
		)


def test_keyed_sweep_rejects_constrained_entries_and_bad_values() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	constrained = _kantian_premises()
	constrained["kantian.maxim_fails_conception"] = {
		"constraint": {"kind": "value_set", "values": [False, True]}
	}
	base = parse_case_document(_document(constrained), runner.profile)
	with pytest.raises(ValueError, match="constrained"):
		build_keyed_sweep_document(
			base,
			"kantian.maxim_fails_conception",
			[False, True],
			runner,
		)

	exact = _loaded(runner, _kantian_premises())
	with pytest.raises(ValueError, match="not a valid boolean value"):
		build_keyed_sweep_document(
			exact,
			"kantian.maxim_fails_conception",
			["maybe"],
			runner,
		)
	with pytest.raises(ValueError, match="at least one tested value"):
		build_keyed_sweep_document(exact, "kantian.maxim_fails_conception", [], runner)


def test_keyed_sweep_kind_uses_the_definition_value_type() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	definitions = {
		premise.definition.key: premise.definition for premise in runner.profile.premises
	}
	assert keyed_sweep_premise_kind(definitions["kantian.maxim_fails_conception"]) == "boolean"
	contractualist = MoralEngineRunner(select=["contractualist"])
	contractualist_definitions = {
		premise.definition.key: premise.definition for premise in contractualist.profile.premises
	}
	assert keyed_sweep_premise_kind(contractualist_definitions["contractualist.principle"]) is None
