# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Version-3 keyed audit records: build, round-trip, and replay."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	AuditRecord,
	MoralEngineRunner,
)
from morals.adapters.case_document import LoadedCase, parse_case_document
from morals.application.guardrail import (
	AUDIT_KEYED_SCHEMA_VERSION,
	KeyedAuditRecord,
	build_keyed_audit_record,
	explanation_identity,
	replay_keyed_audit,
	replay_keyed_audit_file,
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


def _document(
	include_will: bool = True,
	profile: str = "classic",
	citations: Optional[dict[str, list[str]]] = None,
) -> dict[str, Any]:
	document: dict[str, Any] = {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": "audit_case",
		"action": "A person keeps a promise.",
		"profile": profile,
		"premises": _kantian_premises(include_will=include_will),
	}
	if citations is not None:
		document["citations"] = citations
	return document


def _record(
	runner: MoralEngineRunner,
	include_will: bool = True,
) -> tuple[LoadedCase, KeyedAuditRecord]:
	loaded = parse_case_document(
		_document(
			include_will=include_will,
			citations={"kantian.maxim_fails_conception": ["source.example"]},
		),
		runner.profile,
	)
	result = runner.run_case(loaded.action, loaded.case)
	return loaded, build_keyed_audit_record(
		"REQ-KEYED-1",
		"2026-12-09T00:00:00Z",
		loaded,
		result,
	)


def test_keyed_audit_round_trip_and_exact_replay(tmp_path: Path) -> None:
	runner = MoralEngineRunner(select=["kantian"])
	loaded, record = _record(runner)
	document = record.to_dict()
	assert document["schema_version"] == AUDIT_KEYED_SCHEMA_VERSION
	assert document["document"] == "keyed-audit"
	assert document["case"]["format"] == CASE_DOCUMENT_FORMAT
	assert document["case"]["action"] == "A person keeps a promise."
	assert document["case"]["profile"] == "classic"
	assert document["case"]["citations"] == {"kantian.maxim_fails_conception": ["source.example"]}
	assert document["profile"]["engine_ids"] == ["kantian"]
	assert document["verdicts"]["Kantian"]["status"] == "determined"
	assert document["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert document["engine"]["revision_authentication"] is False
	assert document["engine"]["premise_contract_version"] == "1"
	assert document["explanation"]["identity"].startswith("sha256:")
	assert document["explanation"]["basis"] == "case_document+profile+verdicts"

	restored = KeyedAuditRecord.from_dict(document)
	assert restored == record
	path = tmp_path / "keyed audit.json"
	record.to_json(str(path))
	assert KeyedAuditRecord.from_json(str(path)) == record
	report = replay_keyed_audit_file(str(path))
	assert report.status_match
	assert report.verdicts_match
	assert report.case_matches
	assert report.explanation_identity_matches
	assert report.semantic_match
	assert report.exact_match
	assert report.differences == []


def test_keyed_audit_explanation_identity_is_deterministic() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, first = _record(runner)
	_other_loaded, second = _record(runner)
	assert first.explanation["identity"] == second.explanation["identity"]
	assert json.dumps(first.to_dict()) == json.dumps(second.to_dict())


def test_keyed_audit_preserves_an_undetermined_status() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, record = _record(runner, include_will=False)
	assert record.verdicts["Kantian"]["status"] == "undetermined"
	assert record.verdicts["Kantian"]["missing"] == ["kantian.maxim_fails_will"]
	report = replay_keyed_audit(record)
	assert report.status_match
	assert report.verdicts_match
	assert report.exact_match


def test_keyed_audit_never_calls_a_rules_change_an_exact_match() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, record = _record(runner)
	document = record.to_dict()
	document["engine"]["revision"] = "0" * 64
	document["engine"]["version"] = "0.0.0"
	tampered = KeyedAuditRecord.from_dict(document)
	report = replay_keyed_audit(tampered)
	assert report.status_match
	assert report.verdicts_match
	assert report.semantic_match
	assert report.rules_changed
	assert report.metadata_drift
	assert not report.exact_match
	assert not report.strict_match
	assert any("source revision" in difference for difference in report.differences)
	assert any("package version" in difference for difference in report.differences)


def test_keyed_audit_reports_a_recorded_status_mismatch() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, record = _record(runner, include_will=False)
	document = record.to_dict()
	verdict = document["verdicts"]["Kantian"]
	verdict.clear()
	verdict.update(
		{
			"engine_id": "kantian",
			"status": "determined",
			"value": "Permissible_From_Duty",
			"core": "GOOD",
			"quality": "Permitted and done from duty (moral worth)",
		}
	)
	tampered = KeyedAuditRecord.from_dict(document)
	report = replay_keyed_audit(tampered)
	assert not report.status_match
	assert not report.verdicts_match
	assert not report.semantic_match
	assert not report.exact_match
	assert report.recorded_verdicts["Kantian"]["status"] == "determined"
	assert report.reevaluated_verdicts["Kantian"]["status"] == "undetermined"
	assert any("recorded status 'determined'" in difference for difference in report.differences)


def test_keyed_audit_reports_a_recorded_verdict_mismatch() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, record = _record(runner)
	document = record.to_dict()
	document["verdicts"]["Kantian"]["value"] = "Impermissible_Perfect_Duty"
	document["verdicts"]["Kantian"]["core"] = "BAD"
	tampered = KeyedAuditRecord.from_dict(document)
	report = replay_keyed_audit(tampered)
	assert report.status_match
	assert not report.verdicts_match
	assert not report.semantic_match
	assert any("recorded" in difference for difference in report.differences)


def test_keyed_audit_reports_a_tampered_explanation_identity() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, record = _record(runner)
	document = record.to_dict()
	document["explanation"]["identity"] = "sha256:" + "0" * 64
	tampered = KeyedAuditRecord.from_dict(document)
	report = replay_keyed_audit(tampered)
	assert report.status_match
	assert report.verdicts_match
	assert not report.explanation_identity_matches
	assert not report.exact_match
	assert any("explanation identity" in difference for difference in report.differences)


def test_keyed_audit_rejects_a_recorded_custom_implementation() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	_loaded, record = _record(runner)
	document = record.to_dict()
	document["profile"]["engines"][0]["canonical"] = False
	document["profile"]["engines"][0]["revision_covered"] = False
	tampered = KeyedAuditRecord.from_dict(document)
	with pytest.raises(ValueError, match="custom implementation"):
		replay_keyed_audit(tampered)


def test_keyed_audit_replays_an_expanded_tradition() -> None:
	runner = MoralEngineRunner(select=["confucian"])
	loaded = parse_case_document(
		{
			"format": CASE_DOCUMENT_FORMAT,
			"version": CASE_DOCUMENT_VERSION,
			"label": "confucian_case",
			"action": "A person greets an elder.",
			"premises": {
				"confucian.humane_concern": {"value": True},
				"confucian.ritual_fit": {"value": True},
				"confucian.rightness_over_advantage": {"value": True},
				"confucian.filial_conduct": {"value": "HONORED"},
				"confucian.care_order": {"value": "KIN_FIRST"},
				"confucian.public_duty": {"value": "NOT_AT_ISSUE"},
			},
		},
		runner.profile,
	)
	result = runner.run_case(loaded.action, loaded.case)
	record = build_keyed_audit_record(
		"REQ-KEYED-2",
		"2026-12-09T00:00:00Z",
		loaded,
		result,
	)
	report = replay_keyed_audit(record)
	assert record.verdicts["Confucian"]["value"] == "Exemplary"
	assert report.status_match
	assert report.verdicts_match
	assert report.exact_match


def test_keyed_audit_explanation_identity_function_is_stable() -> None:
	case_document: dict[str, Any] = {"format": CASE_DOCUMENT_FORMAT, "label": "x"}
	profile_document: dict[str, Any] = {"engine_ids": ["kantian"]}
	verdicts: dict[str, dict[str, Any]] = {
		"Kantian": {"engine_id": "kantian", "status": "undetermined"}
	}
	first = explanation_identity(case_document, profile_document, verdicts)
	second = explanation_identity(case_document, profile_document, verdicts)
	assert first == second
	assert first.startswith("sha256:")
	assert (
		explanation_identity(
			case_document,
			profile_document,
			{"Kantian": {"engine_id": "kantian", "status": "determined"}},
		)
		!= first
	)


def test_keyed_audit_does_not_change_v2_record_parsing() -> None:
	with pytest.raises(ValueError, match="Unsupported audit schema version"):
		AuditRecord.from_dict({"schema_version": AUDIT_KEYED_SCHEMA_VERSION})
