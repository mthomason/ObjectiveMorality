# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""End-to-end checks for the one-shot command-line interface."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
	load_bundled_case,
)

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.3.0"


def _run(
	arguments: list[str],
	stdin: Optional[str] = None,
	cwd: Optional[Path] = None,
) -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` against this checkout and capture the result."""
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


def _write_trolley(directory: Path) -> Path:
	path = directory / "trolley_switch.json"
	path.write_text(json.dumps(load_bundled_case("trolley_switch").to_dict()), encoding="utf-8")
	return path


def test_help_and_version_exit_zero() -> None:
	bare = _run([])
	assert bare.returncode == 0
	assert "usage: morals" in bare.stdout
	assert "demo" in bare.stdout

	for argument in ("--help", "-h"):
		completed = _run([argument])
		assert completed.returncode == 0
		assert "usage: morals" in completed.stdout

	version = _run(["--version"])
	assert version.returncode == 0
	assert version.stdout.strip() == VERSION


def test_demo_runs_without_writing_to_the_working_directory(tmp_path: Path) -> None:
	completed = _run(["demo"], cwd=tmp_path)
	assert completed.returncode == 0
	assert "MORAL ANALYSIS: ADULTERY" in completed.stdout
	assert "MORAL ANALYSIS: SUICIDE" in completed.stdout
	assert not (tmp_path / "moral_data").exists()


def test_run_accepts_file_stdin_and_case(tmp_path: Path) -> None:
	case_path = _write_trolley(tmp_path)

	from_file = _run(["run", str(case_path)])
	assert from_file.returncode == 0
	assert "MORAL ANALYSIS: TROLLEY_SWITCH" in from_file.stdout

	from_stdin = _run(["run", "-"], stdin=case_path.read_text(encoding="utf-8"))
	assert from_stdin.returncode == 0
	assert "MORAL ANALYSIS: STDIN" in from_stdin.stdout

	from_case = _run(["run", "--case", "trolley_switch"])
	assert from_case.returncode == 0
	assert "MORAL ANALYSIS: TROLLEY_SWITCH" in from_case.stdout


def test_run_json_markdown_and_output_file(tmp_path: Path) -> None:
	json_result = _run(["run", "--case", "trolley_switch", "--format", "json"])
	assert json_result.returncode == 0
	document = json.loads(json_result.stdout)
	assert document["schema_version"] == "1"
	assert document["case"]["name"] == "trolley_switch"
	assert document["engine"]["version"] == VERSION
	assert set(document["verdicts"]) == {
		"Kantian",
		"Utilitarian",
		"Aristotelian",
		"Contractualist",
		"Rossian",
		"Nietzschean",
		"Ethics of Care",
		"Rawlsian",
	}
	assert set(document["verdicts"]["Kantian"]) == {"value", "core", "quality"}
	assert isinstance(document["consistency"], list)

	markdown = _run(["run", "--case", "trolley_switch", "--format", "markdown"])
	assert markdown.returncode == 0
	assert "| Engine | Verdict | Core | Meaning |" in markdown.stdout
	assert "Engine version: `0.3.0`" in markdown.stdout
	assert "Engine revision: `" in markdown.stdout
	assert "### Effective premises" in markdown.stdout
	assert '"action_description": "Pulled a lever' in markdown.stdout
	assert "### Verdicts" in markdown.stdout

	output = tmp_path / "result.json"
	exported = _run(
		["run", "--case", "trolley_switch", "--format", "json", "--output", str(output)]
	)
	assert exported.returncode == 0
	assert exported.stdout == ""
	assert json.loads(output.read_text(encoding="utf-8"))["case"]["name"] == "trolley_switch"


def test_unfavorable_verdict_is_not_a_failure() -> None:
	completed = _run(["run", "--case", "mass_surveillance", "--format", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert "BAD" in {verdict["core"] for verdict in document["verdicts"].values()}


def test_missing_file_and_bad_json_are_runtime_errors(tmp_path: Path) -> None:
	missing = _run(["run", str(tmp_path / "absent.json")])
	assert missing.returncode == 1
	assert "not found" in missing.stderr.lower()

	bad_json = _run(["run", "-", "--format", "json"], stdin="{not json")
	assert bad_json.returncode == 1
	error = json.loads(bad_json.stderr)
	assert "invalid JSON" in error["error"]

	too_deep = _run(["run", "-"], stdin="[" * 5000 + "]" * 5000)
	assert too_deep.returncode == 1
	assert too_deep.stderr.strip() != ""


def test_invalid_utf8_is_a_runtime_error(tmp_path: Path) -> None:
	invalid = tmp_path / "invalid.json"
	invalid.write_bytes(b"\xff\xfe\x00{")

	completed = _run(["run", str(invalid), "--format", "json"])
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert "not valid UTF-8" in error["error"]

	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	through_stdin = subprocess.run(
		[sys.executable, "-m", "morals", "run", "-", "--format", "json"],
		input=b"\xff\xfe\x00",
		capture_output=True,
		env=environment,
		check=False,
	)
	assert through_stdin.returncode == 1
	assert "not valid UTF-8" in through_stdin.stderr.decode("utf-8")


def test_non_finite_numbers_are_rejected(tmp_path: Path) -> None:
	case = load_bundled_case("trolley_switch").to_dict()
	case["consequences"]["net_utility"] = float("nan")
	completed = _run(["run", "-", "--format", "json"], stdin=json.dumps(case))
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert "The case is not valid." == error["error"]
	assert any("expected an integer" in item for item in error["errors"])


def test_a_number_too_large_to_evaluate_is_a_runtime_error() -> None:
	case = load_bundled_case("trolley_switch").to_dict()
	case["consequences"]["net_utility"] = 10**400
	completed = _run(["run", "-", "--format", "json"], stdin=json.dumps(case))
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert "could not be evaluated" in error["error"]


def test_invalid_case_reports_every_error(tmp_path: Path) -> None:
	invalid = {"action_description": "Missing everything else."}
	case_path = tmp_path / "invalid.json"
	case_path.write_text(json.dumps(invalid), encoding="utf-8")

	completed = _run(["run", str(case_path), "--format", "json"])
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert error["error"] == "The case is not valid."
	assert any("required field is missing" in item for item in error["errors"])

	unexpected = load_bundled_case("trolley_switch").to_dict()
	unexpected["extra"] = True
	case_path.write_text(json.dumps(unexpected), encoding="utf-8")
	completed = _run(["validate", str(case_path), "--format", "json"])
	assert completed.returncode == 1
	report = json.loads(completed.stdout)
	assert report["valid"] is False
	assert any("unexpected field" in item for item in report["errors"])


def test_usage_errors_exit_two(tmp_path: Path) -> None:
	missing_input = _run(["run"])
	assert missing_input.returncode == 2

	both_inputs = _run(["run", str(_write_trolley(tmp_path)), "--case", "trolley_switch"])
	assert both_inputs.returncode == 2

	unknown_flag = _run(["run", "--nonsense"])
	assert unknown_flag.returncode == 2


def test_validate_valid_and_invalid(tmp_path: Path) -> None:
	valid = _run(["validate", "--case", "trolley_switch"])
	assert valid.returncode == 0
	assert "trolley_switch: valid" in valid.stdout

	invalid = tmp_path / "invalid.json"
	invalid.write_text("{}", encoding="utf-8")
	completed = _run(["validate", str(invalid)])
	assert completed.returncode == 1
	assert "invalid" in completed.stdout


def test_schema_is_a_valid_draft7_document() -> None:
	import jsonschema

	completed = _run(["schema"])
	assert completed.returncode == 0
	schema = json.loads(completed.stdout)
	assert schema["$schema"] == "https://json-schema.org/draft-07/schema#"
	assert schema["$id"].endswith("case-input-v1.json")
	assert "definitions" in schema
	jsonschema.Draft7Validator.check_schema(schema)


def test_replay_reports_a_matching_record(tmp_path: Path) -> None:
	context = load_bundled_case("report_misaddressed")
	results = MoralEngineRunner().run_engines("report_misaddressed", context)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931"
	)
	decision = decide_release(evidence)
	record = build_audit_record(
		"REQ-1", "2026-12-06T00:00:00Z", context, results, evidence, decision
	)
	audit_path = tmp_path / "audit.json"
	record.to_json(str(audit_path))

	completed = _run(["replay", str(audit_path), "--format", "json"])
	assert completed.returncode == 0
	report = json.loads(completed.stdout)
	assert report["all_match"] is True

	tampered = json.loads(audit_path.read_text(encoding="utf-8"))
	tampered["verdicts"]["Kantian"]["value"] = "Tampered"
	audit_path.write_text(json.dumps(tampered), encoding="utf-8")
	completed = _run(["replay", str(audit_path)])
	assert completed.returncode == 1
	assert "Verdicts match: False" in completed.stdout


def test_engines_and_cases_lists() -> None:
	engines = _run(["engines", "--format", "json"])
	assert engines.returncode == 0
	rows = json.loads(engines.stdout)["engines"]
	assert [row["name"] for row in rows] == [
		"Kantian",
		"Utilitarian",
		"Aristotelian",
		"Contractualist",
		"Rossian",
		"Nietzschean",
		"Ethics of Care",
		"Rawlsian",
	]

	results = MoralEngineRunner().run_engines("trolley_switch", load_bundled_case("trolley_switch"))
	for row in rows:
		assert row["verdict_enum"] == type(results[row["name"]]["value_obj"]).__name__

	cases = _run(["cases", "--format", "json"])
	assert cases.returncode == 0
	names = [row["name"] for row in json.loads(cases.stdout)["cases"]]
	assert "trolley_switch" in names
	assert "suicide" not in names


def test_output_cannot_overwrite_the_input(tmp_path: Path) -> None:
	case_path = _write_trolley(tmp_path)
	original = case_path.read_text(encoding="utf-8")

	direct = _run(["run", str(case_path), "--output", str(case_path)])
	assert direct.returncode == 1
	assert case_path.read_text(encoding="utf-8") == original

	subdirectory = tmp_path / "sub"
	subdirectory.mkdir()
	alias = subdirectory / ".." / "trolley_switch.json"
	through_alias = _run(["run", str(case_path), "--output", str(alias)])
	assert through_alias.returncode == 1
	assert case_path.read_text(encoding="utf-8") == original

	symlink = tmp_path / "linked.json"
	symlink_created = True
	try:
		symlink.symlink_to(case_path)
	except (OSError, NotImplementedError):
		symlink_created = False
	if symlink_created:
		through_symlink = _run(["run", str(case_path), "--output", str(symlink)])
		assert through_symlink.returncode == 1
		assert case_path.read_text(encoding="utf-8") == original


def test_output_write_failure_is_a_runtime_error(tmp_path: Path) -> None:
	completed = _run(
		["run", "--case", "trolley_switch", "--output", str(tmp_path / "missing" / "out.json")]
	)
	assert completed.returncode == 1
	assert "Could not write" in completed.stderr
