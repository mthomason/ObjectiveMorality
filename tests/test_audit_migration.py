# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Historical migration tests against the actual v0.5.0 audit fixture.

The fixture is the audit record shipped at tag ``v0.5.0`` and is preserved
unchanged. It was not regenerated from the current implementation.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from morals import AuditRecord, replay_audit

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "report_audit_v0.5.0.json"
DOCS_FIXTURE = ROOT / "docs" / "assets" / "examples" / "report_audit_v0.5.0.json"
EXPECTED_SHA256 = "5e41712d290bf46edadb21870d465aab0d81ee2d6adbecac05651645c48b4ba5"
FIXTURE_V060 = ROOT / "tests" / "fixtures" / "report_audit_v0.6.0.json"
DOCS_FIXTURE_V060 = ROOT / "docs" / "assets" / "examples" / "report_audit_v0.6.0.json"
EXPECTED_SHA256_V060 = "0704c873262e21c9ffe8b27c26e23d896ba387794f50d4ed9071fbf0cd58d472"


def _record() -> AuditRecord:
	return AuditRecord.from_json(str(FIXTURE))


def _record_v060() -> AuditRecord:
	return AuditRecord.from_json(str(FIXTURE_V060))


def test_the_fixture_is_the_actual_v0_5_0_record() -> None:
	content = FIXTURE.read_bytes()
	assert hashlib.sha256(content).hexdigest() == EXPECTED_SHA256
	assert DOCS_FIXTURE.read_bytes() == content
	document = json.loads(content)
	assert document["engine"]["version"] == "0.5.0"
	assert "schema_version" not in document
	assert "profile" not in document


def test_the_v0_6_fixture_is_the_actual_prepared_record() -> None:
	content = FIXTURE_V060.read_bytes()
	assert hashlib.sha256(content).hexdigest() == EXPECTED_SHA256_V060
	assert DOCS_FIXTURE_V060.read_bytes() == content
	document = json.loads(content)
	assert document["engine"]["version"] == "0.6.0"
	assert document["engine"]["revision"] == (
		"3ac8c3b7a2662b11f338caecf6fc223b3333f814bc75326e50c38149876fd1ba"
	)


def test_v0_6_record_is_historical_and_does_not_semantically_reproduce() -> None:
	# The v0.6 record predates the canonical premise set. Replay identifies it
	# as historical, preserves its decision comparison, and refuses to claim a
	# semantic or strict reproduction.
	report = replay_audit(_record_v060())
	assert report.evaluation_era == "historical"
	assert not report.verdicts_match
	assert report.decision_match
	assert report.profile_match
	assert report.policy_version_matches
	assert not report.engine_revision_matches
	assert not report.semantic_match
	assert not report.metadata_drift
	assert not report.strict_match
	assert any("engine package version" in difference for difference in report.differences)
	assert any("source revision" in difference for difference in report.differences)


def test_v0_6_cli_never_accepts_the_historical_record() -> None:
	strict = _run(["replay", str(FIXTURE_V060)])
	assert strict.returncode == 1
	assert "Evaluation era: historical" in strict.stdout
	assert "Strict match: False" in strict.stdout
	assert "Semantic match: False" in strict.stdout
	allowed = _run(["replay", str(FIXTURE_V060), "--allow-semantic-match"])
	assert allowed.returncode == 1
	assert "warning: semantic match only" not in allowed.stderr


def test_historical_record_is_recognized_but_not_semantically_reproduced() -> None:
	report = replay_audit(_record())
	assert report.evaluation_era == "historical"
	assert not report.verdicts_match
	assert report.decision_match
	assert report.profile_match
	assert report.policy_version_matches
	assert not report.engine_revision_matches
	assert not report.semantic_match
	assert not report.metadata_drift
	assert not report.strict_match
	assert any("source revision" in difference for difference in report.differences)


def test_historical_semantic_mismatches_fail_in_both_modes(tmp_path: Path) -> None:
	document: dict[str, Any] = _record().to_dict()
	document["verdicts"]["Kantian"]["value"] = "Impermissible"
	mismatch = tmp_path / "verdict-mismatch.json"
	mismatch.write_text(json.dumps(document), encoding="utf-8")
	report = replay_audit(AuditRecord.from_json(str(mismatch)))
	assert not report.verdicts_match
	assert not report.semantic_match
	assert not report.strict_match

	document = _record().to_dict()
	document["authorization"]["status"] = "verified_authorized"
	decision_mismatch = tmp_path / "decision-mismatch.json"
	decision_mismatch.write_text(json.dumps(document), encoding="utf-8")
	report = replay_audit(AuditRecord.from_json(str(decision_mismatch)))
	assert not report.decision_match
	assert not report.semantic_match
	assert not report.strict_match


def _run(arguments: list[str]) -> subprocess.CompletedProcess[str]:
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		capture_output=True,
		text=True,
		env=environment,
		check=False,
	)


def test_historical_cli_never_accepts_the_record(tmp_path: Path) -> None:
	strict = _run(["replay", str(FIXTURE)])
	assert strict.returncode == 1
	assert "Evaluation era: historical" in strict.stdout
	assert "Strict match: False" in strict.stdout
	assert "Semantic match: False" in strict.stdout
	assert "warning:" not in strict.stderr

	document = json.loads(FIXTURE.read_text(encoding="utf-8"))
	document["verdicts"]["Kantian"]["value"] = "Impermissible"
	mismatch = tmp_path / "mismatch.json"
	mismatch.write_text(json.dumps(document), encoding="utf-8")
	failed_default = _run(["replay", str(mismatch)])
	assert failed_default.returncode == 1
	assert "Semantic match: False" in failed_default.stdout

	failed = _run(["replay", str(mismatch), "--allow-semantic-match"])
	assert failed.returncode == 1
	assert "Semantic match: False" in failed.stdout
	assert "warning:" not in failed.stderr

	allowed = _run(["replay", str(FIXTURE), "--allow-semantic-match"])
	assert allowed.returncode == 1
	assert "warning: semantic match only" not in allowed.stderr
