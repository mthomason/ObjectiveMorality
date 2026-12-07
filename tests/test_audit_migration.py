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


def _record() -> AuditRecord:
	return AuditRecord.from_json(str(FIXTURE))


def test_the_fixture_is_the_actual_v0_5_0_record() -> None:
	content = FIXTURE.read_bytes()
	assert hashlib.sha256(content).hexdigest() == EXPECTED_SHA256
	assert DOCS_FIXTURE.read_bytes() == content
	document = json.loads(content)
	assert document["engine"]["version"] == "0.5.0"
	assert "schema_version" not in document
	assert "profile" not in document


def test_historical_record_strictly_fails_and_semantically_reproduces() -> None:
	report = replay_audit(_record())
	assert report.verdicts_match
	assert report.decision_match
	assert report.profile_match
	assert report.policy_version_matches
	assert not report.engine_revision_matches
	assert report.semantic_match
	assert report.metadata_drift
	assert not report.strict_match
	assert any("source revision" in difference for difference in report.differences)
	assert not any("Kantian:" in difference for difference in report.differences)
	assert not any("decision:" in difference for difference in report.differences)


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


def test_historical_cli_requires_the_semantic_opt_in(tmp_path: Path) -> None:
	strict = _run(["replay", str(FIXTURE)])
	assert strict.returncode == 1
	assert "Strict match: False" in strict.stdout
	assert "Semantic match: True" in strict.stdout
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
	assert allowed.returncode == 0
	assert "warning: semantic match only" in allowed.stderr
