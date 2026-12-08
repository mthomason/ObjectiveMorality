# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""End-to-end checks for the ``morals batch`` command."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

from morals import __version__, load_bundled_case

ROOT = Path(__file__).resolve().parents[1]
VERSION = __version__


def _run(
	arguments: list[str],
	stdin: Optional[str] = None,
	cwd: Optional[Path] = None,
) -> subprocess.CompletedProcess[str]:
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		input=stdin,
		capture_output=True,
		text=True,
		cwd=str(cwd) if cwd is not None else None,
		env=environment,
		check=False,
	)


def _write_case(directory: Path, name: str, bundled: str) -> Path:
	path = directory / name
	path.write_text(json.dumps(load_bundled_case(bundled).to_dict()), encoding="utf-8")
	return path


def test_batch_bundled_json_excludes_the_private_case() -> None:
	completed = _run(["batch", "--bundled", "--format", "json"])
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["schema_version"] == "1"
	assert document["engine"]["version"] == VERSION
	assert document["summary"]["evaluated"] == 14
	assert document["summary"]["errors"] == 0
	names = [case["name"] for case in document["cases"]]
	assert "suicide" not in names
	assert all(case["status"] == "ok" for case in document["cases"])


def test_batch_case_names_keep_cli_order() -> None:
	completed = _run(
		["batch", "--case", "trolley_fat_man", "--case", "trolley_switch", "--format", "json"]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert [case["name"] for case in document["cases"]] == [
		"trolley_fat_man",
		"trolley_switch",
	]
	assert [case["index"] for case in document["cases"]] == [0, 1]


def test_batch_files_and_standard_input_in_order(tmp_path: Path) -> None:
	first = _write_case(tmp_path, "first.json", "trolley_switch")
	second = _write_case(tmp_path, "second.json", "trolley_fat_man")
	stdin_case = json.dumps(load_bundled_case("charitable_donation").to_dict())
	completed = _run(["batch", str(first), "-", str(second), "--format", "json"], stdin=stdin_case)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert [case["name"] for case in document["cases"]] == ["first", "stdin", "second"]
	assert [case["source"] for case in document["cases"]] == [
		str(first),
		"stdin",
		str(second),
	]


def test_batch_partial_failure_exits_one_and_keeps_errors(tmp_path: Path) -> None:
	good = _write_case(tmp_path, "good.json", "trolley_switch")
	bad = tmp_path / "bad.json"
	bad.write_text(json.dumps({"not": "a case"}), encoding="utf-8")

	completed = _run(["batch", str(good), str(bad), "--format", "json"])
	assert completed.returncode == 1
	assert completed.stderr == ""
	document = json.loads(completed.stdout)
	assert [case["status"] for case in document["cases"]] == ["ok", "error"]
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1
	assert document["cases"][1]["errors"]


def test_batch_unknown_case_is_reported_not_crashed() -> None:
	completed = _run(["batch", "--case", "not_a_case", "--format", "json"])
	assert completed.returncode == 1
	document = json.loads(completed.stdout)
	assert document["cases"][0]["status"] == "error"
	assert any("Unknown public case" in error for error in document["cases"][0]["errors"])
	assert document["summary"]["errors"] == 1


def test_batch_usage_errors() -> None:
	assert _run(["batch"]).returncode == 2
	assert _run(["batch", "-", "-"], stdin="").returncode == 2


def test_batch_markdown_is_self_contained() -> None:
	completed = _run(
		["batch", "--case", "trolley_switch", "--case", "trolley_fat_man", "--format", "markdown"]
	)
	assert completed.returncode == 0, completed.stderr
	for heading in (
		"## Batch evaluation",
		"### Errors",
		"### Verdict distributions",
		"### Core distributions",
		"### Agreement",
		"### Cases",
	):
		assert heading in completed.stdout
	assert "#### [0] trolley_switch" in completed.stdout
	assert "#### [1] trolley_fat_man" in completed.stdout
	assert "Effective premises:" in completed.stdout
	assert "Consistency notes:" in completed.stdout
	assert "They are descriptive counts, not correctness" in completed.stdout
	assert f"Engine version: `{VERSION}`" in completed.stdout


def test_batch_evaluation_failure_keeps_effective_premises(tmp_path: Path) -> None:
	case = load_bundled_case("trolley_switch").to_dict()
	case["consequences"]["net_utility"] = 10**400
	path = tmp_path / "huge.json"
	path.write_text(json.dumps(case), encoding="utf-8")

	completed = _run(["batch", str(path), "--format", "json"])
	assert completed.returncode == 1
	entry = json.loads(completed.stdout)["cases"][0]
	assert entry["status"] == "error"
	assert entry["errors"]
	assert entry["premises"]["consequences"]["net_utility"] == 10**400
	assert "result" not in entry

	markdown = _run(["batch", str(path), "--format", "markdown"])
	assert markdown.returncode == 1
	assert "#### [0] huge" in markdown.stdout
	assert "Effective premises:" in markdown.stdout


def test_batch_protects_inputs_from_output_overwrite(tmp_path: Path) -> None:
	case_path = _write_case(tmp_path, "trolley.json", "trolley_switch")
	original = case_path.read_text(encoding="utf-8")
	completed = _run(["batch", str(case_path), "--output", str(case_path)])
	assert completed.returncode == 1
	assert "Refusing to overwrite" in completed.stderr
	assert case_path.read_text(encoding="utf-8") == original


def test_batch_mixed_forms_use_the_documented_order(tmp_path: Path) -> None:
	path = _write_case(tmp_path, "positional.json", "trolley_switch")
	completed = _run(
		[
			"batch",
			str(path),
			"--case",
			"trolley_fat_man",
			"--case",
			"charitable_donation",
			"--format",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert [case["name"] for case in document["cases"]] == [
		"trolley_fat_man",
		"charitable_donation",
		"positional",
	]
