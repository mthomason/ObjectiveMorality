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

from legacy_cases import load_legacy_case

from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	__version__,
	build_audit_record,
	case_document_from_input,
	decide_release,
	load_bundled_document_case,
	normalize_keyed_case,
)

ROOT = Path(__file__).resolve().parents[1]
VERSION = __version__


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
	path.write_text(json.dumps(load_legacy_case("trolley_switch").to_dict()), encoding="utf-8")
	return path


def test_help_and_version_exit_zero() -> None:
	bare = _run([])
	assert bare.returncode == 0
	assert "Objective Morality" in bare.stdout
	assert "morals demo" in bare.stdout
	assert "morals run --case" in bare.stdout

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
	assert "Trolley switch (trolley_switch) vs footbridge (trolley_fat_man)" in completed.stdout
	assert "Kantian" in completed.stdout
	assert "Rawlsian" in completed.stdout
	assert not (tmp_path / "moral_data").exists()


def test_run_accepts_file_stdin_and_case(tmp_path: Path) -> None:
	case_path = _write_trolley(tmp_path)

	from_file = _run(["run", str(case_path)])
	assert from_file.returncode == 0
	assert "Evaluation report: trolley_switch" in from_file.stdout

	from_stdin = _run(["run", "-"], stdin=case_path.read_text(encoding="utf-8"))
	assert from_stdin.returncode == 0
	assert "Evaluation report: stdin" in from_stdin.stdout

	from_case = _run(["run", "--case", "trolley_switch"])
	assert from_case.returncode == 0
	assert "Evaluation report: trolley_switch" in from_case.stdout


def test_run_json_markdown_and_output_file(tmp_path: Path) -> None:
	json_result = _run(["run", "--case", "trolley_switch", "--format", "json"])
	assert json_result.returncode == 0
	document = json.loads(json_result.stdout)
	assert document["schema_version"] == "2"
	assert document["document"] == "evaluation-report"
	assert document["case"]["label"] == "trolley_switch"
	assert document["engine"]["version"] == VERSION
	assert len(document["engines"]) == 28
	assert document["summary"]["total"] == 28
	assert set(document["consistency"]) == {"checks_run", "checks_skipped", "notes"}

	markdown = _run(
		["run", "--case", "trolley_switch", "--format", "markdown", "--detail", "standard"]
	)
	assert markdown.returncode == 0
	assert "| Engine | Status | Authoritative verdict | Meaning |" in markdown.stdout
	assert f"_Engine {VERSION}._" in markdown.stdout
	assert "### Verdicts" in markdown.stdout
	assert "### Engine reasoning" in markdown.stdout
	assert "undetermined" in markdown.stdout

	output = tmp_path / "result.json"
	exported = _run(
		["run", "--case", "trolley_switch", "--format", "json", "--output", str(output)]
	)
	assert exported.returncode == 0
	assert exported.stdout == ""
	assert json.loads(output.read_text(encoding="utf-8"))["case"]["label"] == "trolley_switch"


def test_unfavorable_verdict_is_not_a_failure() -> None:
	completed = _run(["run", "--case", "mass_surveillance", "--format", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert any(engine.get("core_projection") == "BAD" for engine in document["engines"])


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
	case = load_legacy_case("trolley_switch").to_dict()
	case["consequences"]["net_utility"] = float("nan")
	completed = _run(["run", "-", "--format", "json"], stdin=json.dumps(case))
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert "The case is not valid." == error["error"]
	assert any("expected an integer" in item for item in error["errors"])


def test_a_large_unread_integer_does_not_crash_the_report() -> None:
	# The canonical rules that read net utility need additional premises that
	# this version-1 case does not carry, so the value is preserved and reported
	# without inventing a verdict or an arithmetic failure.
	case = load_legacy_case("trolley_switch").to_dict()
	case["consequences"]["net_utility"] = 10**400
	completed = _run(["run", "-", "--format", "json"], stdin=json.dumps(case))
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["case"]["label"] == "stdin"
	assert document["summary"]["total"] == 28


def test_invalid_case_reports_every_error(tmp_path: Path) -> None:
	invalid = {"action_description": "Missing everything else."}
	case_path = tmp_path / "invalid.json"
	case_path.write_text(json.dumps(invalid), encoding="utf-8")

	completed = _run(["run", str(case_path), "--format", "json"])
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert error["error"] == "The case is not valid."
	assert any("required field is missing" in item for item in error["errors"])

	unexpected = load_legacy_case("trolley_switch").to_dict()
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
	assert "trolley_switch: structurally valid" in valid.stdout

	invalid = tmp_path / "invalid.json"
	invalid.write_text("{}", encoding="utf-8")
	completed = _run(["validate", str(invalid)])
	assert completed.returncode == 1
	assert "invalid" in completed.stdout


def test_validate_with_a_narrow_engine_selection_accepts_a_full_document(
	tmp_path: Path,
) -> None:
	"""A selected engine controls readiness, not which premise keys are valid."""
	source = load_bundled_document_case("trolley_multitradition")
	document = case_document_from_input(normalize_keyed_case(source))
	path = tmp_path / "trolley.json"
	path.write_text(json.dumps(document), encoding="utf-8")
	completed = _run(["validate", str(path), "--engine", "rawlsian", "--format", "json"])
	assert completed.returncode == 0
	report = json.loads(completed.stdout)
	assert report["valid"] is True
	assert set(report["readiness"]) == {"rawlsian"}


def test_schema_is_a_valid_draft7_document() -> None:
	import jsonschema

	completed = _run(["schema"])
	assert completed.returncode == 0
	schema = json.loads(completed.stdout)
	assert schema["$schema"] == "http://json-schema.org/draft-07/schema#"
	assert schema["$id"].endswith("case-document-v1.json")
	assert schema["properties"]["format"]["const"] == "objective-morality-case"
	jsonschema.Draft7Validator.check_schema(schema)

	complete = _run(["schema", "--document-format", "complete"])
	assert complete.returncode == 0
	complete_schema = json.loads(complete.stdout)
	assert complete_schema["$schema"] == "https://json-schema.org/draft-07/schema#"
	assert complete_schema["$id"].endswith("case-input-v1.json")
	assert "definitions" in complete_schema
	jsonschema.Draft7Validator.check_schema(complete_schema)


def test_replay_reports_a_matching_record(tmp_path: Path) -> None:
	context = load_legacy_case("report_misaddressed")
	results = MoralEngineRunner(select=["ethics_of_care"]).run_engines(
		"report_misaddressed", context
	)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931"
	)
	decision = decide_release(evidence)
	record = build_audit_record(
		"REQ-1",
		"2026-12-06T00:00:00Z",
		context,
		results,
		evidence,
		decision,
		["ethics_of_care"],
	)
	audit_path = tmp_path / "audit.json"
	record.to_json(str(audit_path))

	completed = _run(["replay", str(audit_path), "--format", "json"])
	assert completed.returncode == 0
	report = json.loads(completed.stdout)
	assert report["all_match"] is True

	tampered = json.loads(audit_path.read_text(encoding="utf-8"))
	tampered["verdicts"]["Ethics of Care"]["value"] = "Tampered"
	audit_path.write_text(json.dumps(tampered), encoding="utf-8")
	completed = _run(["replay", str(audit_path)])
	assert completed.returncode == 1
	assert "Verdicts match: False" in completed.stdout


def test_engines_and_cases_lists() -> None:
	engines = _run(["engines", "--format", "json"])
	assert engines.returncode == 0
	from morals import DEFAULT_ENGINE_REGISTRY

	rows = json.loads(engines.stdout)["engines"]
	assert [row["name"] for row in rows] == [
		registration.contract.display_name for registration in DEFAULT_ENGINE_REGISTRY
	]
	for row, registration in zip(rows, DEFAULT_ENGINE_REGISTRY):
		assert row["verdict_enum"] == registration.contract.verdict_type.__name__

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


def test_new_writes_a_valid_template_and_exports_a_case(tmp_path: Path) -> None:
	default = _run(["new"])
	assert default.returncode == 0
	template = json.loads(default.stdout)
	assert template["format"] == "objective-morality-case"
	assert template["premises"] == {}
	assert template["label"] == "case_label"

	validated = _run(["validate", "-"], stdin=default.stdout)
	assert validated.returncode == 0
	assert "case_label: structurally valid" in validated.stdout

	target = tmp_path / "my_case.json"
	created = _run(["new", "--case", "trolley_switch", "--output", str(target)])
	assert created.returncode == 0
	assert created.stdout == ""
	exported = json.loads(target.read_text(encoding="utf-8"))
	assert exported["format"] == "objective-morality-case"
	assert exported["label"] == "trolley_switch"
	assert len(exported["premises"]) == 135

	from_run = _run(["run", str(target), "--format", "json"])
	from_case = _run(["run", "--case", "trolley_switch", "--format", "json"])
	assert from_run.returncode == 0 and from_case.returncode == 0
	assert json.loads(from_run.stdout)["engines"] == json.loads(from_case.stdout)["engines"]


def test_new_refuses_to_overwrite_without_force(tmp_path: Path) -> None:
	target = tmp_path / "my_case.json"
	target.write_text("keep me", encoding="utf-8")

	refused = _run(["new", "-o", str(target)])
	assert refused.returncode == 1
	assert "use --force" in refused.stderr
	assert target.read_text(encoding="utf-8") == "keep me"

	replaced = _run(["new", "-o", str(target), "--force"])
	assert replaced.returncode == 0
	document = json.loads(target.read_text(encoding="utf-8"))
	assert document["label"] == "case_label"


def test_new_never_overwrites_a_packaged_case() -> None:
	packaged = ROOT / "morals" / "data" / "cases_v2" / "trolley_switch.json"
	original = packaged.read_text(encoding="utf-8")
	completed = _run(["new", "--case", "trolley_switch", "--output", str(packaged), "--force"])
	assert completed.returncode == 1
	assert "packaged case" in completed.stderr
	assert packaged.read_text(encoding="utf-8") == original


def test_output_commands_refuse_to_overwrite_a_packaged_case(tmp_path: Path) -> None:
	packaged = ROOT / "morals" / "data" / "cases_v2" / "trolley_switch.json"
	original = packaged.read_text(encoding="utf-8")
	try:
		through_run = _run(["run", "--case", "trolley_switch", "--output", str(packaged)])
		assert through_run.returncode == 1
		assert "packaged case" in through_run.stderr

		through_compare = _run(
			[
				"compare",
				"--case",
				"trolley_switch",
				"--case",
				"trolley_fat_man",
				"--output",
				str(packaged),
			]
		)
		assert through_compare.returncode == 1
		assert "packaged case" in through_compare.stderr

		symlink_alias_path = tmp_path / "alias.json"
		symlink_alias: Optional[Path] = symlink_alias_path
		try:
			symlink_alias_path.symlink_to(packaged)
		except (OSError, NotImplementedError):
			symlink_alias = None
		if symlink_alias is not None:
			through_symlink = _run(
				["run", "--case", "trolley_switch", "--output", str(symlink_alias)]
			)
			assert through_symlink.returncode == 1
			assert "packaged case" in through_symlink.stderr

		hard_alias_path = tmp_path / "hard.json"
		hard_alias: Optional[Path] = hard_alias_path
		try:
			os.link(packaged, hard_alias_path)
		except OSError:
			hard_alias = None
		if hard_alias is not None:
			through_hard_link = _run(
				["run", "--case", "trolley_switch", "--output", str(hard_alias)]
			)
			assert through_hard_link.returncode == 1
			assert "packaged case" in through_hard_link.stderr
	finally:
		# Restore the packaged file if a regressed guard let a write through.
		packaged.write_text(original, encoding="utf-8")
	assert packaged.read_text(encoding="utf-8") == original


def test_new_rejects_a_private_or_unknown_case(tmp_path: Path) -> None:
	completed = _run(["new", "--case", "suicide", "-o", str(tmp_path / "nope.json")])
	assert completed.returncode == 1
	assert "Unknown case" in completed.stderr


def test_compare_bundled_cases_json(tmp_path: Path) -> None:
	completed = _run(
		["compare", "--case", "trolley_switch", "--case", "trolley_fat_man", "--format", "json"]
	)
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["schema_version"] == "4"
	assert document["document"] == "keyed-comparison"
	assert document["cases"]["left"]["case"]["label"] == "trolley_switch"
	assert document["cases"]["right"]["case"]["label"] == "trolley_fat_man"
	assert len(document["verdicts"]) == 28
	assert document["engine"]["version"] == VERSION
	assert document["summary"]["engines"] == 28
	care = next(entry for entry in document["verdicts"] if entry["engine"] == "Ethics of Care")
	assert care["left"]["core"] == "BAD"
	assert care["right"]["core"] == "BAD"
	assert care["core_changed"] is False
	kantian = next(entry for entry in document["verdicts"] if entry["engine"] == "Kantian")
	assert kantian["left"]["core"] == "NEUTRAL"
	assert kantian["right"]["core"] == "BAD"
	assert kantian["core_changed"] is True
	assert any(
		difference["key"] == "contractualist.principle" for difference in document["premise_diff"]
	)


def test_compare_files_labels_and_markdown(tmp_path: Path) -> None:
	left = tmp_path / "original.json"
	right = tmp_path / "modified.json"
	left.write_text(json.dumps(load_legacy_case("trolley_switch").to_dict()), encoding="utf-8")
	modified = load_legacy_case("trolley_switch").to_dict()
	modified["consequences"]["net_utility"] = 10
	right.write_text(json.dumps(modified), encoding="utf-8")

	completed = _run(
		["compare", str(left), str(right), "--label", "before", "--label", "after", "-f", "json"]
	)
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["cases"]["left"]["case"]["label"] == "before"
	assert document["cases"]["right"]["case"]["label"] == "after"
	assert any(
		difference["key"] == "consequences.net_utility" for difference in document["premise_diff"]
	)

	default_labels = _run(["compare", str(left), str(right), "-f", "json"])
	document = json.loads(default_labels.stdout)
	assert document["cases"]["left"]["case"]["label"] == "original"
	assert document["cases"]["right"]["case"]["label"] == "modified"

	markdown = _run(["compare", str(left), str(right), "-f", "markdown", "--detail", "verbose"])
	assert markdown.returncode == 0
	for heading in (
		"### Premise differences",
		"### All engines",
		"### Consistency notes: left",
		"### Consistency notes: right",
	):
		assert heading in markdown.stdout
	assert "consequences.net_utility: changed" in markdown.stdout
	assert f"Engine version: {VERSION}" in markdown.stdout

	text = _run(["compare", str(left), str(right), "--detail", "verbose"])
	assert text.returncode == 0
	assert f"Engine version: {VERSION}; revision:" in text.stdout
	assert "lossy comparison projection" in text.stdout

	output = tmp_path / "comparison.md"
	exported = _run(
		[
			"compare",
			str(left),
			str(right),
			"-f",
			"markdown",
			"--detail",
			"standard",
			"-o",
			str(output),
		]
	)
	assert exported.returncode == 0
	assert exported.stdout == ""
	assert "### Premise differences" in output.read_text(encoding="utf-8")


def test_compare_protects_either_input_from_output_overwrite(tmp_path: Path) -> None:
	left = tmp_path / "left.json"
	right = tmp_path / "right.json"
	case = json.dumps(load_legacy_case("trolley_switch").to_dict())
	left.write_text(case, encoding="utf-8")
	right.write_text(case, encoding="utf-8")

	overwrite_left = _run(["compare", str(left), str(right), "-o", str(left)])
	assert overwrite_left.returncode == 1
	assert "Refusing to overwrite" in overwrite_left.stderr
	overwrite_right = _run(["compare", str(left), str(right), "-o", str(right)])
	assert overwrite_right.returncode == 1
	assert "Refusing to overwrite" in overwrite_right.stderr
	assert left.read_text(encoding="utf-8") == case
	assert right.read_text(encoding="utf-8") == case


def test_compare_rejects_mixed_or_wrong_input_counts(tmp_path: Path) -> None:
	case_path = _write_trolley(tmp_path)
	mixed = _run(["compare", str(case_path), "--case", "trolley_fat_man"])
	assert mixed.returncode == 2
	assert "not a mixture" in mixed.stderr

	single = _run(["compare", "--case", "trolley_switch"])
	assert single.returncode == 2

	two_stdin = _run(["compare", "-", "-"], stdin="")
	assert two_stdin.returncode == 2


def test_compare_reports_an_absent_keyed_premise_as_unknown(tmp_path: Path) -> None:
	template = json.loads(_run(["new"]).stdout)
	with_field = tmp_path / "with.json"
	without_field = tmp_path / "without.json"
	with_field.write_text(json.dumps(template), encoding="utf-8")
	trimmed = json.loads(json.dumps(template))
	trimmed["premises"]["rawlsian.equal_basic_liberties"] = {"value": True}
	without_field.write_text(json.dumps(trimmed), encoding="utf-8")

	completed = _run(["compare", str(without_field), str(with_field), "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	# The keyed form has no optional-field defaults: an absent premise is
	# unknown, and the comparison reports the presence difference.
	assert [(difference["key"], difference["op"]) for difference in document["premise_diff"]] == [
		("rawlsian.equal_basic_liberties", "removed")
	]


def test_an_integer_literal_too_large_is_a_parse_error() -> None:
	digits = "9" * 5000
	completed = _run(["run", "-", "--format", "json"], stdin='{"consequences": ' + digits + "}")
	assert completed.returncode == 1
	assert "Traceback" not in completed.stderr
	error = json.loads(completed.stderr)
	if hasattr(sys, "get_int_max_str_digits"):
		assert "number is too large" in error["error"]
	else:
		# Python parses arbitrarily large integers, so validation rejects the
		# value when it cannot be evaluated.
		assert error["error"] == "The case is not valid."


def _write_keyed_compare_cases(tmp_path: Path) -> tuple[Path, Path]:
	definitions = (
		"kantian.maxim_fails_conception",
		"kantian.maxim_fails_will",
		"kantian.omission_fails_conception",
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	)
	left_premises = {
		"kantian.maxim_fails_conception": {"value": True},
		"kantian.maxim_fails_will": {"value": False},
		"kantian.omission_fails_conception": {"value": False},
		"kantian.humanity_used_merely_as_means": {"value": False},
		"kantian.humanity_end_adopted": {"value": True},
		"kantian.motive": {"value": "DUTY"},
		"contractualist.principle": {"value": "keep the promise"},
		"contractualist.alternative_principle": {"value": "break the promise"},
		"contractualist.objection_burdens": {"value": [0]},
		"contractualist.alternative_burdens": {"value": [0]},
		"contractualist.standing": {"value": ["PERSONAL_COMPLAINT"]},
		"contractualist.objection_reasonableness": {"value": ["REASONABLE_BASIS"]},
		"contractualist.informed": {"value": True},
		"contractualist.unforced": {"value": True},
		"contractualist.general": {"value": True},
	}
	left = tmp_path / "left.json"
	left.write_text(
		json.dumps(
			{
				"format": "objective-morality-case",
				"version": "1",
				"label": "left",
				"action": "left action",
				"premises": left_premises,
			}
		),
		encoding="utf-8",
	)
	right_premises = {key: left_premises[key] for key in definitions}
	right = tmp_path / "right.json"
	right.write_text(
		json.dumps(
			{
				"format": "objective-morality-case",
				"version": "1",
				"label": "right",
				"action": "right action",
				"premises": right_premises,
			}
		),
		encoding="utf-8",
	)
	return left, right


def test_compare_renders_asymmetric_consistency_notes_in_every_format(
	tmp_path: Path,
) -> None:
	left_path, right_path = _write_keyed_compare_cases(tmp_path)
	json_result = _run(["compare", str(left_path), str(right_path), "--format", "json"])
	assert json_result.returncode == 0
	document = json.loads(json_result.stdout)
	left_notes = document["consistency"]["left"]
	right_notes = document["consistency"]["right"]
	assert any("Kantian-Contractualist divergence" in note for note in left_notes)
	assert not any("Kantian-Contractualist divergence" in note for note in right_notes)

	markdown = _run(
		["compare", str(left_path), str(right_path), "--format", "markdown", "--detail", "verbose"]
	)
	assert markdown.returncode == 0
	sections = markdown.stdout.split("### Consistency notes: ")
	assert len(sections) == 3
	assert "Kantian-Contractualist divergence" in sections[1]
	assert "None." in sections[2]

	text = _run(["compare", str(left_path), str(right_path), "--detail", "verbose"])
	assert text.returncode == 0
	assert text.stdout.count("Kantian-Contractualist divergence") == 1


def test_human_readable_run_output_states_the_rule_scope() -> None:
	text = _run(["run", "--case", "trolley_switch"])
	assert text.returncode == 0
	assert "Evaluation report: trolley_switch" in text.stdout
	assert "lossy comparison projection" in text.stdout

	markdown = _run(["run", "--case", "trolley_switch", "--format", "markdown"])
	assert markdown.returncode == 0
	assert "lossy comparison projection" in markdown.stdout


def test_output_commands_replace_an_existing_non_input_file(tmp_path: Path) -> None:
	output = tmp_path / "existing.txt"
	output.write_text("old report", encoding="utf-8")
	completed = _run(["run", "--case", "trolley_switch", "-o", str(output)])
	assert completed.returncode == 0
	assert completed.stdout == ""
	assert "old report" not in output.read_text(encoding="utf-8")
