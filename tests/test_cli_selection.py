# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""CLI discovery, selected execution, and partial assessment documents."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

from morals import DEFAULT_ENGINE_REGISTRY, PREMISE_DEFINITIONS

ROOT = Path(__file__).resolve().parents[1]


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


def _assessment(
	premises: dict[str, Any],
	label: str = "mixed",
	format_name: str = "objective-morality-assessment",
	version: str = "1",
) -> dict[str, Any]:
	return {
		"format": format_name,
		"version": version,
		"label": label,
		"premises": premises,
	}


def _write(directory: Path, name: str, document: Any) -> Path:
	path = directory / name
	path.write_text(json.dumps(document), encoding="utf-8")
	return path


def test_engines_exposes_registry_metadata() -> None:
	completed = _run(["engines", "-f", "json"])
	assert completed.returncode == 0
	rows = json.loads(completed.stdout)["engines"]
	assert [row["id"] for row in rows] == [
		registration.contract.engine_id for registration in DEFAULT_ENGINE_REGISTRY
	]
	for row, registration in zip(rows, DEFAULT_ENGINE_REGISTRY):
		contract = registration.contract
		assert row["name"] == contract.display_name
		assert row["contract_version"] == contract.version
		assert row["premise_count"] == len(contract.bindings)
		assert row["implementation_id"] == registration.implementation_id
		assert row["canonical"] is True
		assert row["description"]

	by_id = {row["id"]: row for row in rows}
	assert "societal trust change" in by_id["rawlsian"]["description"]
	assert "least advantaged" not in by_id["rawlsian"]["description"]
	assert "inequality" not in by_id["rawlsian"]["description"]
	assert "breach" in by_id["contractualist"]["description"]
	assert "veil of ignorance" not in by_id["contractualist"]["description"]
	assert "net utility" in by_id["utilitarian"]["description"]
	assert "power" in by_id["nietzschean"]["description"]

	text = _run(["engines"])
	assert text.returncode == 0
	assert "ID" in text.stdout
	assert "Premises" in text.stdout


def test_requirements_default_and_selected_profiles() -> None:
	default = _run(["requirements", "-f", "json"])
	assert default.returncode == 0
	document = json.loads(default.stdout)
	assert len(document["engine_ids"]) == 8
	assert len(document["premises"]) == len(PREMISE_DEFINITIONS)
	assert document["consistency_only_premises"] == []

	rawlsian = _run(["requirements", "--engine", "rawlsian", "-f", "json"])
	assert rawlsian.returncode == 0
	document = json.loads(rawlsian.stdout)
	assert document["engine_ids"] == ["rawlsian"]
	assert [premise["key"] for premise in document["premises"]] == [
		"cooperative_outcome.societal_trust_change"
	]
	assert document["consistency_only_premises"] == []

	care = _run(
		[
			"requirements",
			"--engine",
			"aristotelian",
			"--engine",
			"ethics_of_care",
			"-f",
			"json",
		]
	)
	assert care.returncode == 0
	document = json.loads(care.stdout)
	assert [premise["key"] for premise in document["consistency_only_premises"]] == [
		"agent.agent_type"
	]
	virtue_care = next(
		check
		for check in document["consistency_checks"]
		if check["check_id"] == "virtue_care_divergence"
	)
	assert virtue_care["available"] is True

	text = _run(["requirements", "--engine", "rawlsian"])
	assert text.returncode == 0
	assert "Type: integer" in text.stdout
	assert "Semantics:" in text.stdout
	assert "Interpretation" not in text.stdout
	assert "rawlsian: A negative change" in text.stdout
	assert "logical sufficiency" in text.stdout


def test_run_minimal_single_engine_assessment(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment({"cooperative_outcome.societal_trust_change": {"value": -1}}),
	)
	completed = _run(["run", str(path), "--engine", "rawlsian", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["document"] == "profile-result"
	assert document["case"]["name"] == "mixed"
	assert document["action"] == "mixed"
	assert document["verdicts"]["Rawlsian"]["status"] == "determined"
	assert document["verdicts"]["Rawlsian"]["value"] == "Unjust"


def test_mixed_determined_and_undetermined_results(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"mixed.json",
		_assessment(
			{
				"universalized_result.self_collapse": {"value": False},
				"universalized_result.contradiction_in_will": {"value": True},
			}
		),
	)
	completed = _run(
		[
			"run",
			str(path),
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert [engine["id"] for engine in document["profile"]["engines"]] == [
		"kantian",
		"rawlsian",
	]
	assert document["verdicts"]["Kantian"]["status"] == "determined"
	assert document["verdicts"]["Rawlsian"]["status"] == "undetermined"
	assert "value" not in document["verdicts"]["Rawlsian"]
	assert document["verdicts"]["Rawlsian"]["missing"] == [
		"cooperative_outcome.societal_trust_change"
	]

	empty = _write(tmp_path, "empty.json", _assessment({}, label="empty"))
	completed = _run(["run", str(empty), "--engine", "rawlsian", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["verdicts"]["Rawlsian"]["status"] == "undetermined"

	neutral = _write(
		tmp_path,
		"neutral.json",
		_assessment(
			{"cooperative_outcome.societal_trust_change": {"value": 0}},
			label="neutral",
		),
	)
	completed = _run(["run", str(neutral), "--engine", "rawlsian", "-f", "json"])
	document = json.loads(completed.stdout)
	assert document["verdicts"]["Rawlsian"]["status"] == "determined"
	assert document["verdicts"]["Rawlsian"]["value"] == "Just"


def test_constraints_and_inapplicability_reach_the_document(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"constrained.json",
		_assessment(
			{
				"cooperative_outcome.societal_trust_change": {
					"constraint": {"kind": "integer_range", "maximum": -1}
				},
				"action_description": {"inapplicable": "No action text."},
			}
		),
	)
	completed = _run(
		[
			"run",
			str(path),
			"--engine",
			"rawlsian",
			"--engine",
			"ethics_of_care",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["verdicts"]["Rawlsian"]["status"] == "undetermined"
	assert document["verdicts"]["Rawlsian"]["constrained"] == [
		"cooperative_outcome.societal_trust_change"
	]
	assert document["verdicts"]["Ethics of Care"]["inapplicable"] == ["action_description"]


def test_malformed_assessment_does_not_fall_back(tmp_path: Path) -> None:
	wrong_format = _write(
		tmp_path,
		"wrong-format.json",
		_assessment({}, format_name="other"),
	)
	completed = _run(["run", str(wrong_format)])
	assert completed.returncode == 1
	assert "unsupported document format" in completed.stderr

	wrong_version = _write(tmp_path, "wrong-version.json", _assessment({}, version="2"))
	completed = _run(["run", str(wrong_version)])
	assert completed.returncode == 1
	assert "unsupported assessment document version" in completed.stderr

	missing_family = _write(tmp_path, "missing-family.json", {"premises": {}})
	completed = _run(["run", str(missing_family)])
	assert completed.returncode == 1
	assert "must declare format" in completed.stderr

	invalid_entry = _write(
		tmp_path,
		"invalid-entry.json",
		_assessment({"consequences.net_utility": {"value": "not an integer"}}),
	)
	completed = _run(["run", str(invalid_entry)])
	assert completed.returncode == 1
	assert "assessment document is not valid" in completed.stderr


def test_stdin_output_file_and_collision_protection(tmp_path: Path) -> None:
	document = _assessment({"cooperative_outcome.societal_trust_change": {"value": 1}})
	completed = _run(
		["run", "-", "--engine", "rawlsian", "-f", "json"],
		stdin=json.dumps(document),
	)
	assert completed.returncode == 0
	assert json.loads(completed.stdout)["case"]["name"] == "mixed"

	source = _write(tmp_path, "partial.json", document)
	output = tmp_path / "out.json"
	completed = _run(["run", str(source), "--engine", "rawlsian", "-o", str(output)])
	assert completed.returncode == 0
	assert "profile-result" in output.read_text(encoding="utf-8")

	original = source.read_text(encoding="utf-8")
	completed = _run(["run", str(source), "--engine", "rawlsian", "-o", str(source)])
	assert completed.returncode == 1
	assert source.read_text(encoding="utf-8") == original


def test_selection_order_deduplication_and_errors(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment(
			{
				"universalized_result.self_collapse": {"value": False},
				"universalized_result.contradiction_in_will": {"value": False},
				"cooperative_outcome.societal_trust_change": {"value": 0},
			}
		),
	)
	completed = _run(
		[
			"run",
			str(path),
			"--engine",
			"rawlsian,kantian",
			"--engine",
			"kantian",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert [engine["id"] for engine in document["profile"]["engines"]] == [
		"kantian",
		"rawlsian",
	]

	unknown = _run(["run", str(path), "--engine", "nope"])
	assert unknown.returncode == 1
	assert "Unknown engine" in unknown.stderr

	empty = _run(["run", str(path), "--engine", ""])
	assert empty.returncode == 2


def test_label_override_changes_action_and_case_label(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment({"cooperative_outcome.societal_trust_change": {"value": 1}}, label="doc"),
	)
	completed = _run(["run", str(path), "--engine", "rawlsian", "--label", "cli", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["case"]["name"] == "cli"
	assert document["action"] == "cli"
	assert document["case"]["assessment"]["label"] == "cli"


def test_profile_result_text_and_markdown_distinguish_undetermined(
	tmp_path: Path,
) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment(
			{
				"universalized_result.self_collapse": {"value": False},
				"universalized_result.contradiction_in_will": {"value": True},
			}
		),
	)
	text = _run(["run", str(path), "--engine", "kantian", "--engine", "rawlsian"])
	assert text.returncode == 0
	assert "Kantian: Impermissible (BAD)" in text.stdout
	assert "Rawlsian: Undetermined (not a verdict)" in text.stdout
	assert "Consistency scope:" in text.stdout

	markdown = _run(
		[
			"run",
			str(path),
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"-f",
			"markdown",
		]
	)
	assert markdown.returncode == 0
	assert "| Engine | Status | Verdict |" in markdown.stdout
	assert "undetermined" in markdown.stdout
	assert "### Selected implementations" in markdown.stdout
	assert "Engine version:" in markdown.stdout
	assert "Engine revision:" in markdown.stdout
	assert (
		"Revision scope: `builtin_engine_sources_only` (authentication: false)" in markdown.stdout
	)
	assert "Premise contract version:" in markdown.stdout
	assert "Revision covered" in markdown.stdout
	assert "not an authentication signature" in markdown.stdout


def test_requirements_markdown_and_text_shapes() -> None:
	markdown = _run(["requirements", "--engine", "rawlsian", "-f", "markdown"])
	assert markdown.returncode == 0
	assert "## Selected engine requirements" in markdown.stdout
	assert "cooperative_outcome.societal_trust_change" in markdown.stdout

	text = _run(["requirements", "--engine", "rawlsian"])
	assert text.returncode == 0
	assert "Profile: 1 engine" in text.stdout
	assert "Required by: rawlsian" in text.stdout


def test_require_determined_is_an_opt_in_strict_gate(tmp_path: Path) -> None:
	path = _write(tmp_path, "empty.json", _assessment({}, label="empty"))
	partial = _run(["run", str(path), "--engine", "rawlsian", "-f", "json"])
	assert partial.returncode == 0
	assert json.loads(partial.stdout)["verdicts"]["Rawlsian"]["status"] == "undetermined"

	strict = _run(["run", str(path), "--engine", "rawlsian", "--require-determined", "-f", "json"])
	assert strict.returncode == 1
	assert json.loads(strict.stdout)["verdicts"]["Rawlsian"]["status"] == "undetermined"

	complete = _run(
		["run", "--case", "trolley_switch", "--engine", "rawlsian", "--require-determined"]
	)
	assert complete.returncode == 0


def test_a_malformed_premises_shape_is_rejected(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"bad-premises.json",
		{
			"format": "objective-morality-assessment",
			"version": "1",
			"premises": [],
		},
	)
	for command in ("run", "validate"):
		completed = _run([command, str(path)])
		assert completed.returncode == 1
		assert "premises" in completed.stderr or "premises" in completed.stdout


def test_text_profile_rendering_does_not_build_the_document(monkeypatch: Any) -> None:
	from morals import AssessedCase, Assessment, MoralEngineRunner
	from morals.cli import reporting

	case = AssessedCase.from_entries(
		"text",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
	)
	result = MoralEngineRunner(select=["rawlsian"]).run_case("text", case)

	def fail(_result: Any) -> Any:
		raise AssertionError("text rendering must not build the profile document")

	monkeypatch.setattr(reporting, "build_profile_result_document", fail)
	text = reporting.render_profile_result(result, "text")
	assert "Rawlsian: Just (GOOD)" in text


def test_validate_assessment_and_complete_readiness(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment(
			{
				"universalized_result.self_collapse": {"value": False},
				"universalized_result.contradiction_in_will": {"value": True},
			}
		),
	)
	completed = _run(
		[
			"validate",
			str(path),
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0
	report = json.loads(completed.stdout)
	assert report["valid"] is True
	assert report["document"] == "assessment"
	assert report["readiness"]["kantian"] == {"ready": True}
	assert report["readiness"]["rawlsian"]["ready"] is False

	invalid = _write(tmp_path, "invalid.json", _assessment({"not.a.premise": {"value": 1}}))
	completed = _run(["validate", str(invalid)])
	assert completed.returncode == 1
	assert "invalid" in completed.stdout

	complete = _run(["validate", "--case", "trolley_switch", "--engine", "rawlsian", "-f", "json"])
	assert complete.returncode == 0
	report = json.loads(complete.stdout)
	assert report["document"] == "complete-case"
	assert report["readiness"]["rawlsian"] == {"ready": True}

	unknown = _run(["validate", "--case", "trolley_switch", "--engine", "nope"])
	assert unknown.returncode == 1


def test_validation_and_execution_agree_on_readiness(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment({"cooperative_outcome.societal_trust_change": {"value": -1}}),
	)
	validation = _run(
		["validate", str(path), "--engine", "rawlsian", "--engine", "kantian", "-f", "json"]
	)
	assert validation.returncode == 0
	readiness = json.loads(validation.stdout)["readiness"]

	execution = _run(
		["run", str(path), "--engine", "rawlsian", "--engine", "kantian", "-f", "json"]
	)
	assert execution.returncode == 0
	document = json.loads(execution.stdout)
	assert readiness["rawlsian"]["ready"] is True
	assert document["verdicts"]["Rawlsian"]["status"] == "determined"
	assert readiness["kantian"]["ready"] is False
	assert document["verdicts"]["Kantian"]["status"] == "undetermined"


def test_complete_case_default_behavior_is_unchanged() -> None:
	completed = _run(["run", "--case", "trolley_switch", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert "document" not in document
	assert len(document["verdicts"]) == 8

	selected = _run(["run", "--case", "trolley_switch", "--engine", "rawlsian", "-f", "json"])
	assert selected.returncode == 0
	document = json.loads(selected.stdout)
	assert document["document"] == "profile-result"
	assert list(document["verdicts"]) == ["Rawlsian"]


def test_help_lists_new_commands_and_options() -> None:
	top = _run(["--help"])
	assert top.returncode == 0
	assert "requirements" in top.stdout

	run_help = _run(["run", "--help"])
	assert run_help.returncode == 0
	assert "--engine" in run_help.stdout
	assert "profile-result" in run_help.stdout

	requirements_help = _run(["requirements", "--help"])
	assert requirements_help.returncode == 0
	assert "--engine" in requirements_help.stdout


def test_profile_markdown_ends_with_a_newline(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial.json",
		_assessment(
			{"universalized_result.self_collapse": {"value": True}},
			label="partial",
		),
	)
	completed = _run(["run", str(path), "--engine", "kantian", "-f", "markdown"])
	assert completed.returncode == 0
	assert completed.stdout.endswith("\n")
	assert "implemented computational rules" in completed.stdout

	output = tmp_path / "result.md"
	exported = _run(["run", str(path), "--engine", "kantian", "-f", "markdown", "-o", str(output)])
	assert exported.returncode == 0
	assert output.read_text(encoding="utf-8").endswith("\n")
