# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Authorization policy, audit records, and exact replay verification."""

from pathlib import Path
from typing import Any, Callable

import pytest
from legacy_cases import load_legacy_case

from morals import (
	AuditRecord,
	AuthorizationEvidence,
	AuthorizationStatus,
	DecisionStatus,
	EngineDecision,
	KantianMoralValue,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
	replay_audit,
	replay_audit_file,
)
from morals.adapters import engine_revision
from scripts.replay_audit import main as replay_main

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL_AUDIT = ROOT / "tests" / "fixtures" / "report_audit_v0.6.0.json"


def test_policy_outcomes() -> None:
	eligible = decide_release(
		AuthorizationEvidence(AuthorizationStatus.VERIFIED_AUTHORIZED, "access-list", "acct-1042")
	)
	blocked = decide_release(
		AuthorizationEvidence(AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931")
	)
	review = decide_release(
		AuthorizationEvidence(AuthorizationStatus.UNKNOWN, "access-list", "not-found")
	)
	assert (eligible.outcome, eligible.allowed) == ("eligible", True)
	assert (blocked.outcome, blocked.allowed) == ("blocked", False)
	assert (review.outcome, review.allowed) == ("review", False)


def _version_one_results() -> dict[str, Any]:
	"""Build the historical eight-engine result mapping for a version-1 record."""
	sample = EngineDecision(
		"kantian",
		"Kantian",
		DecisionStatus.DETERMINED,
		KantianMoralValue.PERMISSIBLE,
	).to_result()
	legacy_names = [
		"Kantian",
		"Utilitarian",
		"Aristotelian",
		"Contractualist",
		"Rossian",
		"Nietzschean",
		"Ethics of Care",
		"Rawlsian",
	]
	return {name: dict(sample) for name in legacy_names}


def test_audit_record_round_trip(tmp_path: Path) -> None:
	context = load_legacy_case("report_misaddressed")
	results = _version_one_results()
	evidence = AuthorizationEvidence(
		AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931"
	)
	decision = decide_release(evidence)
	record = build_audit_record(
		"REQ-TEST-001",
		"2026-12-06T00:00:00Z",
		context,
		results,
		evidence,
		decision,
	)

	restored = AuditRecord.from_dict(record.to_dict())
	assert restored == record

	path = tmp_path / "audit.json"
	record.to_json(str(path))
	assert AuditRecord.from_json(str(path)) == record


def test_saved_audit_replays_as_a_historical_record() -> None:
	"""The version-1 example is recognized as history, not re-evaluated as current.

	Its eight-engine verdicts predate the canonical premise set, so replay must
	never claim an exact reproduction even when the authorization decision still
	matches.
	"""
	report = replay_audit_file(str(HISTORICAL_AUDIT))
	assert report.evaluation_era == "historical"
	assert report.decision_match
	assert not report.verdicts_match
	assert not report.semantic_match
	assert not report.all_match
	assert report.differences


def _mutate_package_version(data: dict[str, Any]) -> None:
	data["engine"]["version"] = "0.0.0"


def _mutate_engine_revision(data: dict[str, Any]) -> None:
	data["engine"]["revision"] = "0" * 64


def _mutate_policy_version(data: dict[str, Any]) -> None:
	data["policy"]["version"] = "999"


def _mutate_verdicts(data: dict[str, Any]) -> None:
	data["premises"]["trust_impact"]["breach"] = False


def _mutate_decision(data: dict[str, Any]) -> None:
	# Version-1 records do not store a separate decision: it is derived from
	# the recorded authorization evidence. Tampering with the evidence source
	# is what a decision mismatch looks like for this record shape.
	data["authorization"]["source"] = "tampered-list"


def _variant(tmp_path: Path, mutate: Callable[[dict[str, Any]], None]) -> Path:
	record = AuditRecord.from_json(str(HISTORICAL_AUDIT))
	data = record.to_dict()
	mutate(data)
	path = tmp_path / "variant.json"
	AuditRecord.from_dict(data).to_json(str(path))
	return path


def _current_record(tmp_path: Path) -> Path:
	"""Build a record under the current package and engine revision."""
	context = load_legacy_case("report_misaddressed")
	results = MoralEngineRunner(select=["ethics_of_care"]).run_engines(
		"report_misaddressed", context
	)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931"
	)
	decision = decide_release(evidence)
	record = build_audit_record(
		"REQ-TEST-CURRENT",
		"2026-12-09T00:00:00Z",
		context,
		results,
		evidence,
		decision,
		["ethics_of_care"],
	)
	path = tmp_path / "current_audit.json"
	record.to_json(str(path))
	return path


def test_package_version_mismatch_fails_replay(tmp_path: Path) -> None:
	report = replay_audit(AuditRecord.from_json(str(_variant(tmp_path, _mutate_package_version))))
	assert not report.package_version_matches
	assert not report.all_match
	assert any("package version" in difference for difference in report.differences)


def test_engine_revision_mismatch_fails_replay(tmp_path: Path) -> None:
	report = replay_audit(AuditRecord.from_json(str(_variant(tmp_path, _mutate_engine_revision))))
	assert not report.engine_revision_matches
	assert not report.all_match
	assert any("source revision" in difference for difference in report.differences)


def test_policy_version_mismatch_fails_replay(tmp_path: Path) -> None:
	report = replay_audit(AuditRecord.from_json(str(_variant(tmp_path, _mutate_policy_version))))
	assert not report.policy_version_matches
	assert not report.all_match
	assert any("policy version" in difference for difference in report.differences)


def test_tampered_premises_fail_replay(tmp_path: Path) -> None:
	report = replay_audit(AuditRecord.from_json(str(_variant(tmp_path, _mutate_verdicts))))
	assert not report.verdicts_match
	assert not report.all_match


def test_tampered_authorization_fails_replay(tmp_path: Path) -> None:
	report = replay_audit(AuditRecord.from_json(str(_variant(tmp_path, _mutate_decision))))
	assert not report.decision_match
	assert not report.all_match


def test_engine_revision_is_a_sha256_digest() -> None:
	revision = engine_revision()
	assert len(revision) == 64
	assert all(character in "0123456789abcdef" for character in revision)


def test_replay_cli_exits_zero_on_a_current_record(
	tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
	assert replay_main([str(_current_record(tmp_path))]) == 0
	output = capsys.readouterr().out
	assert "Verdicts match: True" in output
	assert "Policy version matches: True" in output
	assert "Differences: none" in output


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("mutate", "expected"),
	[
		(_mutate_package_version, "Package version matches: False"),
		(_mutate_engine_revision, "Engine revision matches: False"),
		(_mutate_policy_version, "Policy version matches: False"),
		(_mutate_verdicts, "Verdicts match: False"),
		(_mutate_decision, "Decision match: False"),
	],
	ids=["package-version", "engine-revision", "policy-version", "verdict", "decision"],
)
def test_replay_cli_exits_nonzero_for_each_mismatch(
	tmp_path: Path,
	capsys: pytest.CaptureFixture[str],
	mutate: Callable[[dict[str, Any]], None],
	expected: str,
) -> None:
	path = _variant(tmp_path, mutate)
	assert replay_main([str(path)]) == 1
	assert expected in capsys.readouterr().out
