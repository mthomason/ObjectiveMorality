# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Authorization policy, audit records, and replay verification."""

from pathlib import Path

from morals.guardrail import (
	AuditRecord,
	AuthorizationEvidence,
	AuthorizationStatus,
	build_audit_record,
	decide_release,
	replay_audit,
	replay_audit_file,
)
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager
from morals.revision import engine_revision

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
	context = MoralContextManager(ROOT / "moral_data").load_context("report_misaddressed")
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


def test_saved_audit_replays_to_the_same_verdicts_and_decision() -> None:
	report = replay_audit_file(str(AUDIT))
	assert report.verdicts_match
	assert report.decision_match
	assert report.revision_matches
	assert report.differences == []


def test_tampered_premises_fail_replay() -> None:
	record = AuditRecord.from_json(str(AUDIT))
	data = record.to_dict()
	data["premises"]["trust_impact"]["breach"] = False
	report = replay_audit(AuditRecord.from_dict(data))
	assert not report.verdicts_match


def test_tampered_authorization_fails_replay() -> None:
	record = AuditRecord.from_json(str(AUDIT))
	data = record.to_dict()
	data["authorization"]["status"] = "verified_authorized"
	report = replay_audit(AuditRecord.from_dict(data))
	assert not report.decision_match


def test_engine_revision_is_a_sha256_digest() -> None:
	revision = engine_revision()
	assert len(revision) == 64
	assert all(character in "0123456789abcdef" for character in revision)
