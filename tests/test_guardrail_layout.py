# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the guardrail's literal fresh-checkout commands in a copied layout."""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc")


def test_literal_guardrail_and_replay_commands(tmp_path: Path) -> None:
	target = tmp_path / "fresh checkout"
	target.mkdir()
	for name in ("morals", "moral_data", "scripts"):
		shutil.copytree(ROOT / name, target / name, ignore=IGNORE)
	shutil.copy2(ROOT / "docs" / "assets" / "examples" / "guardrail.py", target / "guardrail.py")

	run = subprocess.run(
		[sys.executable, "guardrail.py"],
		cwd=target,
		capture_output=True,
		text=True,
		check=False,
	)
	assert run.returncode == 0, run.stderr
	assert (
		"Authorized recipient (acct-1042): verified_authorized -> eligible; delivered=True"
	) in run.stdout
	assert (
		"Known unauthorized recipient (ext-9931): known_unauthorized -> blocked; delivered=False"
	) in run.stdout
	assert (
		"Unknown recipient (new-contact@example.com): unknown -> review; delivered=False"
	) in run.stdout
	assert "Outbox: ['RPT-001']" in run.stdout
	assert (target / "report_audit.json").is_file()

	replay = subprocess.run(
		[sys.executable, "-m", "scripts.replay_audit", "report_audit.json"],
		cwd=target,
		capture_output=True,
		text=True,
		check=False,
	)
	assert replay.returncode == 0, replay.stderr
	assert "Verdicts match: True" in replay.stdout
	assert "Decision match: True" in replay.stdout
	assert "Package version matches: True" in replay.stdout
	assert "Engine revision matches: True" in replay.stdout
	assert "Policy version matches: True" in replay.stdout
	assert "Differences: none" in replay.stdout
