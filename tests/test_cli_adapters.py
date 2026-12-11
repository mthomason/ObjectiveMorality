# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""CLI selected profiles in the adapters and opt-in semantic audit replay."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

from legacy_cases import load_legacy_case

from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
)

ROOT = Path(__file__).resolve().parents[1]


def _run(
	arguments: list[str],
	cwd: Optional[Path] = None,
) -> subprocess.CompletedProcess[str]:
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		capture_output=True,
		text=True,
		cwd=str(cwd) if cwd is not None else None,
		env=environment,
		check=False,
	)


def _selected_audit(tmp_path: Path) -> Path:
	context = load_legacy_case("report_misaddressed")
	runner = MoralEngineRunner(select=["ethics_of_care"])
	results = runner.run_engines("REQ-CLI", context)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931"
	)
	record = build_audit_record(
		"REQ-CLI",
		"2026-12-07T00:00:00Z",
		context,
		results,
		evidence,
		decide_release(evidence),
		["ethics_of_care"],
	)
	path = tmp_path / "selected-audit.json"
	record.to_json(str(path))
	return path


def _drifted(path: Path, tmp_path: Path) -> Path:
	document: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
	document["engine"]["version"] = "0.0.0"
	drifted = tmp_path / "drifted.json"
	drifted.write_text(json.dumps(document), encoding="utf-8")
	return drifted


def test_compare_sweep_and_batch_accept_a_selected_profile() -> None:
	comparison = _run(
		[
			"compare",
			"--case",
			"trolley_switch",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian,rawlsian",
			"-f",
			"json",
		]
	)
	assert comparison.returncode == 0
	document = json.loads(comparison.stdout)
	assert document["schema_version"] == "4"
	assert document["profile"]["engine_ids"] == ["kantian", "rawlsian"]
	assert [entry["engine"] for entry in document["verdicts"]] == ["Kantian", "Rawlsian"]

	sweep = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"-1",
			"--to",
			"1",
			"--step",
			"1",
			"--engine",
			"utilitarian",
			"-f",
			"json",
		]
	)
	assert sweep.returncode == 0
	document = json.loads(sweep.stdout)
	assert document["schema_version"] == "4"
	assert document["profile"]["engine_ids"] == ["utilitarian"]
	assert all(list(point["verdicts"]) == ["Utilitarian"] for point in document["points"])

	batch = _run(
		[
			"batch",
			"--case",
			"trolley_switch",
			"--case",
			"tell_a_lie",
			"--engine",
			"kantian",
			"-f",
			"json",
		]
	)
	# The canonical keyed cases supply the Kantian premises, and unresolved
	# judgments are valid results rather than batch failures.
	assert batch.returncode == 0
	document = json.loads(batch.stdout)
	assert document["schema_version"] == "4"
	assert document["summary"]["determinate_judgments"] == 2
	assert document["summary"]["undetermined_judgments"] == 0
	assert list(document["groups"][0]["verdict_distributions"]) == ["Kantian"]
	assert all("case" in case for case in document["cases"])


def test_default_adapter_commands_emit_the_keyed_documents() -> None:
	comparison = _run(
		["compare", "--case", "trolley_switch", "--case", "trolley_fat_man", "-f", "json"]
	)
	assert comparison.returncode == 0
	assert json.loads(comparison.stdout)["schema_version"] == "4"
	sweep = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"-1",
			"--to",
			"1",
			"--step",
			"1",
			"-f",
			"json",
		]
	)
	assert sweep.returncode == 0
	assert json.loads(sweep.stdout)["schema_version"] == "4"
	batch = _run(["batch", "--case", "trolley_switch", "-f", "json"])
	assert batch.returncode == 0
	assert json.loads(batch.stdout)["schema_version"] == "4"


def test_selected_adapter_errors_are_reported() -> None:
	for command in (
		["compare", "--case", "trolley_switch", "--case", "trolley_fat_man"],
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--values",
			"0",
		],
		["batch", "--case", "trolley_switch"],
	):
		completed = _run([*command, "--engine", "not_an_engine"])
		assert completed.returncode == 1
		assert "Unknown engine" in completed.stderr


def test_selected_audit_replays_strictly_by_default(tmp_path: Path) -> None:
	path = _selected_audit(tmp_path)
	strict = _run(["replay", str(path)])
	assert strict.returncode == 0
	assert "Profile match: True" in strict.stdout
	assert "Strict match: True" in strict.stdout
	assert "does not authenticate the record" in strict.stdout
	assert "warning:" not in strict.stderr

	markdown = _run(["replay", str(path), "-f", "markdown"])
	assert markdown.returncode == 0
	assert "does not authenticate the record" in markdown.stdout
	json_output = _run(["replay", str(path), "-f", "json"])
	assert json_output.returncode == 0
	assert "does not authenticate the record" not in json_output.stdout
	assert "strict_match" in json.loads(json_output.stdout)


def test_the_shipped_keyed_audit_example_replays_exactly() -> None:
	example = ROOT / "docs" / "assets" / "examples" / "report_audit.json"
	strict = _run(["replay", str(example)])
	assert strict.returncode == 0
	assert "Keyed audit replay (schema version 4)" in strict.stdout
	assert "Semantic match: True" in strict.stdout
	assert "Exact match: True" in strict.stdout
	assert "warning:" not in strict.stderr
