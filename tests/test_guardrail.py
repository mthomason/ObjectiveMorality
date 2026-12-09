# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Authorization policy, audit records, and exact replay verification."""

from pathlib import Path
from typing import Any, Callable

import pytest

from morals import (
	AuditRecord,
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
	load_bundled_case,
	replay_audit,
	replay_audit_file,
)
from morals.adapters import engine_revision
from scripts.replay_audit import main as replay_main

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "assets" / "examples" / "report_audit.json"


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


def test_audit_record_round_trip(tmp_path: Path) -> None:
	context = load_bundled_case("report_misaddressed")
	results = MoralEngineRunner().run_engines("report_misaddressed", context)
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
	"""The 0.6-era fixture is a historical record, not an exact 0.8 match.

	The verdicts are re-evaluated under the recorded profile. The package
	version and engine source revision have moved on, and a corrected rule may
	also change a verdict. The report must say which happened; it must never
	claim that an old record is an exact current reproduction.
	"""
	report = replay_audit_file(str(AUDIT))
	assert report.profile_match
	assert report.decision_match
	assert not report.strict_match
	assert report.metadata_drift or report.semantic_mismatch
	assert report.differences
	assert any(
		"revision" in difference or "version" in difference
		for difference in report.differences
	)


def _mutate_package_version(data: dict[str, Any]) -> None:
	data["engine"]["version"] = "0.0.0"


def _mutate_engine_revision(data: dict[str, Any]) -> None:
	data["engine"]["revision"] = "0" * 64


def _mutate_policy_version(data: dict[str, Any]) -> None:
	data["policy"]["version"] = "999"


def _mutate_verdicts(data: dict[str, Any]) -> None:
	data["premises"]["trust_impact"]["breach"] = False


def _mutate_decision(data: dict[str, Any]) -> None:
	data["authorization"]["status"] = "verified_authorized"


def _variant(tmp_path: Path, mutate: Callable[[dict[str, Any]], None]) -> Path:
	record = AuditRecord.from_json(str(AUDIT))
	data = record.to_dict()
	mutate(data)
	path = tmp_path / "variant.json"
	AuditRecord.from_dict(data).to_json(str(path))
	return path


def _current_record(tmp_path: Path) -> Path:
	"""Build a record under the current package and engine revision."""
	context = load_bundled_case("report_misaddressed")
	results = MoralEngineRunner().run_engines("report_misaddressed", context)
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
