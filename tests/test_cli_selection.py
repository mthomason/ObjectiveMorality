# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""CLI discovery, selected execution, and keyed evaluation reports."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

from morals import DEFAULT_ENGINE_REGISTRY

ROOT = Path(__file__).resolve().parents[1]

RAWLSIAN_PREMISES = {
	"rawlsian.equal_basic_liberties": {"value": True},
	"rawlsian.fair_value_of_political_liberties": {"value": True},
	"rawlsian.fair_equality_of_opportunity": {"value": True},
	"rawlsian.least_advantaged_position": {"value": 0},
	"rawlsian.best_alternative_least_advantaged_position": {"value": 0},
}
KANTIAN_PREMISES = {
	"kantian.maxim_fails_conception": {"value": False},
	"kantian.maxim_fails_will": {"value": False},
	"kantian.omission_fails_conception": {"value": False},
	"kantian.humanity_used_merely_as_means": {"value": False},
	"kantian.humanity_end_adopted": {"value": True},
	"kantian.motive": {"value": "INCLINATION"},
}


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
		assert row["verdict_enum"] == contract.verdict_type.__name__

	text = _run(["engines"])
	assert text.returncode == 0
	assert "ID" in text.stdout
	assert "premises" in text.stdout


def test_requirements_default_and_selected_profiles() -> None:
	default = _run(["requirements", "-f", "json"])
	assert default.returncode == 0
	document = json.loads(default.stdout)
	assert len(document["engine_ids"]) == 28
	assert len(document["premises"]) > len(document["engine_ids"])
	assert document["consistency_only_premises"] == []

	rawlsian = _run(["requirements", "--engine", "rawlsian", "-f", "json"])
	assert rawlsian.returncode == 0
	document = json.loads(rawlsian.stdout)
	assert document["engine_ids"] == ["rawlsian"]
	assert [premise["key"] for premise in document["premises"]] == [
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	]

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
	assert [premise["key"] for premise in document["consistency_only_premises"]] == []
	assert document["engine_ids"] == ["aristotelian", "ethics_of_care"]

	text = _run(["requirements", "--engine", "rawlsian", "--detail", "standard"])
	assert text.returncode == 0
	assert "(boolean)" in text.stdout
	assert "required by rawlsian" in text.stdout
	assert "logical sufficiency" in text.stdout


def test_run_minimal_single_engine_assessment(tmp_path: Path) -> None:
	path = _write(tmp_path, "partial.json", _assessment(RAWLSIAN_PREMISES))
	completed = _run(["run", str(path), "--engine", "rawlsian", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["document"] == "evaluation-report"
	assert document["case"]["label"] == "mixed"
	assert document["case"]["action"] == "mixed"
	assert document["summary"] == {
		"total": 1,
		"determined": 1,
		"undetermined": 0,
		"engines_with_verdict": 1,
		"engines_without_verdict": 0,
		"determinate_judgments": 1,
		"non_determinate_judgments": 0,
		"judgment_counts": {"determinate": 1},
	}
	engine = document["engines"][0]
	assert engine["engine_id"] == "rawlsian"
	assert engine["status"] == "determined"
	assert engine["verdict"]["member"] == "JUST_BASIC_STRUCTURE"


def test_mixed_determined_and_undetermined_results(tmp_path: Path) -> None:
	path = _write(tmp_path, "mixed.json", _assessment(KANTIAN_PREMISES))
	completed = _run(
		["run", str(path), "--engine", "kantian", "--engine", "rawlsian", "-f", "json"]
	)
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert [engine["engine_id"] for engine in document["engines"]] == [
		"kantian",
		"rawlsian",
	]
	kantian = document["engines"][0]
	rawlsian = document["engines"][1]
	assert kantian["status"] == "determined"
	assert kantian["verdict"]["member"] == "PERMISSIBLE_FROM_INCLINATION"
	assert rawlsian["status"] == "undetermined"
	assert "verdict" not in rawlsian
	assert rawlsian["missing"] == [
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	]

	empty = _write(tmp_path, "empty.json", _assessment({}, label="empty"))
	completed = _run(["run", str(empty), "--engine", "rawlsian", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["engines"][0]["status"] == "undetermined"


def test_constraints_and_inapplicability_reach_the_document(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"constrained.json",
		_assessment(
			{
				"rawlsian.equal_basic_liberties": {"value": True},
				"rawlsian.fair_equality_of_opportunity": {"value": True},
				"rawlsian.least_advantaged_position": {
					"constraint": {
						"kind": "integer_range",
						"minimum": 0,
						"maximum": 10,
					}
				},
				"rawlsian.best_alternative_least_advantaged_position": {"value": 0},
				"trust_impact.impact_type": {"inapplicable": "No relationship impact."},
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
	engines = {engine["engine_id"]: engine for engine in document["engines"]}
	rawlsian = engines["rawlsian"]
	care = engines["ethics_of_care"]
	assert rawlsian["status"] == "undetermined"
	assert rawlsian["constrained"] == ["rawlsian.least_advantaged_position"]
	assert care["inapplicable"] == ["trust_impact.impact_type"]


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
	document = _assessment(RAWLSIAN_PREMISES)
	completed = _run(
		["run", "-", "--engine", "rawlsian", "-f", "json"],
		stdin=json.dumps(document),
	)
	assert completed.returncode == 0
	assert json.loads(completed.stdout)["case"]["label"] == "mixed"

	source = _write(tmp_path, "partial.json", document)
	output = tmp_path / "out.json"
	completed = _run(["run", str(source), "--engine", "rawlsian", "-o", str(output)])
	assert completed.returncode == 0
	assert "Evaluation report" in output.read_text(encoding="utf-8")

	original = source.read_text(encoding="utf-8")
	completed = _run(["run", str(source), "--engine", "rawlsian", "-o", str(source)])
	assert completed.returncode == 1
	assert source.read_text(encoding="utf-8") == original


def test_selection_order_deduplication_and_errors(tmp_path: Path) -> None:
	premises = {**KANTIAN_PREMISES, **RAWLSIAN_PREMISES}
	path = _write(tmp_path, "partial.json", _assessment(premises))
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
	assert [engine["engine_id"] for engine in document["engines"]] == [
		"kantian",
		"rawlsian",
	]

	unknown = _run(["run", str(path), "--engine", "nope"])
	assert unknown.returncode == 1
	assert "Unknown engine" in unknown.stderr

	empty = _run(["run", str(path), "--engine", ""])
	assert empty.returncode == 2


def test_label_override_changes_action_and_case_label(tmp_path: Path) -> None:
	path = _write(tmp_path, "partial.json", _assessment(RAWLSIAN_PREMISES, label="doc"))
	completed = _run(["run", str(path), "--engine", "rawlsian", "--label", "cli", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["case"]["label"] == "cli"
	assert document["case"]["action"] == "cli"


def test_evaluation_report_text_and_markdown_distinguish_undetermined(
	tmp_path: Path,
) -> None:
	path = _write(tmp_path, "partial.json", _assessment(KANTIAN_PREMISES))
	text = _run(
		[
			"run",
			str(path),
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"--detail",
			"standard",
		]
	)
	assert text.returncode == 0
	assert "No verdict (1 engine; not a neutral verdict)" in text.stdout
	assert "Rawlsian: not a verdict" in text.stdout
	assert "Kantian: Permissible From Inclination" in text.stdout
	assert "Divergence notes:" in text.stdout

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
			"--detail",
			"standard",
		]
	)
	assert markdown.returncode == 0
	assert "| Engine | Status | Authoritative verdict | Meaning |" in markdown.stdout
	assert "undetermined" in markdown.stdout
	assert "### Divergence notes" in markdown.stdout
	assert "### Engine reasoning" in markdown.stdout
	assert "_Engine " in markdown.stdout


def test_run_detail_levels_change_only_presentation(tmp_path: Path) -> None:
	path = _write(tmp_path, "partial.json", _assessment(KANTIAN_PREMISES))
	arguments = ["run", str(path), "--engine", "kantian", "--engine", "rawlsian"]

	summary = _run([*arguments, "--detail", "summary"])
	standard = _run([*arguments, "--detail", "standard"])
	verbose = _run([*arguments, "--detail", "verbose"])
	full = _run([*arguments, "--detail", "full"])
	assert summary.returncode == standard.returncode == verbose.returncode == 0
	assert full.returncode == 0
	assert full.stdout == verbose.stdout

	assert "Engine reasoning:" not in summary.stdout
	assert "Divergence notes:" not in summary.stdout
	assert "Engine reasoning:" in standard.stdout
	assert "Divergence notes:" in standard.stdout
	assert "Engine detail:" not in standard.stdout
	assert "Engine detail:" in verbose.stdout
	assert "Diagnostics:" in verbose.stdout
	assert "Report schema: 2" in verbose.stdout
	assert len(summary.stdout) < len(standard.stdout) < len(verbose.stdout)

	json_summary = _run([*arguments, "--detail", "summary", "-f", "json"])
	json_verbose = _run([*arguments, "--detail", "verbose", "-f", "json"])
	assert json_summary.returncode == json_verbose.returncode == 0
	assert json.loads(json_summary.stdout) == json.loads(json_verbose.stdout)


def test_execution_failure_is_not_an_undetermined_result(
	tmp_path: Path,
	monkeypatch: Any,
	capsys: Any,
) -> None:
	from morals import MoralEngineRunner
	from morals.cli import main as cli_main
	from morals.philosophy.engine import EngineVerdictError

	path = _write(tmp_path, "partial.json", _assessment(KANTIAN_PREMISES))

	def fail_run(self: Any, action: str, case: Any) -> Any:
		raise EngineVerdictError(
			"Engine 'Kantian' returned None; expected a KantianMoralValue verdict"
		)

	monkeypatch.setattr(MoralEngineRunner, "run_case", fail_run)
	exit_code = cli_main.main(["run", str(path), "--engine", "kantian"])
	captured = capsys.readouterr()
	assert exit_code == 1
	assert "The evaluation failed" in captured.err
	assert "Kantian" in captured.err
	assert "undetermined" not in captured.err


def test_requirements_markdown_and_text_shapes() -> None:
	markdown = _run(
		["requirements", "--engine", "rawlsian", "-f", "markdown", "--detail", "verbose"]
	)
	assert markdown.returncode == 0
	assert "## Selected engine requirements" in markdown.stdout
	assert "rawlsian.least_advantaged_position" in markdown.stdout

	text = _run(["requirements", "--engine", "rawlsian", "--detail", "standard"])
	assert text.returncode == 0
	assert "Selected profile: 1 engine" in text.stdout
	assert "required by rawlsian" in text.stdout


def test_require_determined_is_an_opt_in_strict_gate(tmp_path: Path) -> None:
	empty = _write(tmp_path, "empty.json", _assessment({}, label="empty"))
	partial = _run(["run", str(empty), "--engine", "rawlsian", "-f", "json"])
	assert partial.returncode == 0
	assert json.loads(partial.stdout)["engines"][0]["status"] == "undetermined"

	strict = _run(["run", str(empty), "--engine", "rawlsian", "--require-determined", "-f", "json"])
	assert strict.returncode == 1
	assert json.loads(strict.stdout)["engines"][0]["status"] == "undetermined"

	complete = _write(tmp_path, "complete.json", _assessment(RAWLSIAN_PREMISES))
	determined = _run(["run", str(complete), "--engine", "rawlsian", "--require-determined"])
	assert determined.returncode == 0


def test_require_determined_rejects_a_non_determinate_judgment() -> None:
	"""A produced verdict is not enough; the judgment itself must be determinate."""
	conflict = _run(
		[
			"run",
			"--document-case",
			"rossian_judgment_required",
			"--engine",
			"rossian",
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert conflict.returncode == 1
	document = json.loads(conflict.stdout)
	assert document["engines"][0]["status"] == "determined"
	assert document["engines"][0]["judgment_status"] == "conflict"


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


def test_text_rendering_does_not_build_the_report_document(monkeypatch: Any) -> None:
	from morals import AssessedCase, Assessment, MoralEngineRunner, builtin_engine_contract
	from morals.cli import reporting

	contract = builtin_engine_contract("rawlsian")
	case = AssessedCase.from_entries(
		"text",
		{"rawlsian.equal_basic_liberties": Assessment.exact(True)},
		contract.may_read,
	)
	result = MoralEngineRunner(select=["rawlsian"]).run_case("text", case)

	def fail(_result: Any) -> Any:
		raise AssertionError("text rendering must not build the report document")

	monkeypatch.setattr(reporting, "build_evaluation_report", fail, raising=False)
	text = reporting.render_profile_result(result, "text")
	assert "Rawlsian: Undetermined (not a verdict)" in text


def test_validate_assessment_and_complete_readiness(tmp_path: Path) -> None:
	path = _write(tmp_path, "partial.json", _assessment(KANTIAN_PREMISES))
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
	assert report["readiness"]["kantian"]["ready"] is True
	assert report["readiness"]["kantian"]["declared_set_complete"] is True
	assert report["readiness"]["rawlsian"]["ready"] is False
	assert report["readiness"]["rawlsian"]["declared_set_complete"] is False

	invalid = _write(tmp_path, "invalid.json", _assessment({"not.a.premise": {"value": 1}}))
	completed = _run(["validate", str(invalid)])
	assert completed.returncode == 1
	assert "invalid" in completed.stdout

	complete = _run(["validate", "--case", "trolley_switch", "--engine", "rawlsian", "-f", "json"])
	assert complete.returncode == 0
	report = json.loads(complete.stdout)
	assert report["document"] == "case-document"
	assert report["readiness"]["rawlsian"]["ready"] is False

	unknown = _run(["validate", "--case", "trolley_switch", "--engine", "nope"])
	assert unknown.returncode == 1


def test_validation_and_execution_agree_on_readiness(tmp_path: Path) -> None:
	path = _write(tmp_path, "partial.json", _assessment(RAWLSIAN_PREMISES))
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
	engines = {engine["engine_id"]: engine for engine in document["engines"]}
	assert readiness["rawlsian"]["ready"] is True
	assert engines["rawlsian"]["status"] == "determined"
	assert readiness["kantian"]["ready"] is False
	assert engines["kantian"]["status"] == "undetermined"


def test_complete_case_default_behavior_is_the_canonical_report() -> None:
	completed = _run(["run", "--case", "trolley_switch", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["document"] == "evaluation-report"
	assert document["summary"]["total"] == 28
	assert len(document["engines"]) == 28

	selected = _run(["run", "--case", "trolley_switch", "--engine", "rawlsian", "-f", "json"])
	assert selected.returncode == 0
	document = json.loads(selected.stdout)
	assert document["document"] == "evaluation-report"
	assert [engine["engine_id"] for engine in document["engines"]] == ["rawlsian"]


def test_help_lists_new_commands_and_options() -> None:
	top = _run(["--help"])
	assert top.returncode == 0
	assert "requirements" in top.stdout


def test_validation_reports_declared_completeness_not_evaluation_impossibility(
	tmp_path: Path,
) -> None:
	path = _write(
		tmp_path,
		"sufficient_partial.json",
		_assessment(
			{"kantian.maxim_fails_conception": {"value": True}},
			label="sufficient partial",
		),
	)
	validated = _run(["validate", str(path), "--engine", "kantian"])
	assert validated.returncode == 0
	assert "1 of 6 exact" in validated.stdout
	assert "may still reach" not in validated.stdout
	assert "not ready" not in validated.stdout
	assert "cannot evaluate" not in validated.stdout
	assert "run the case to see the actual outcome" in " ".join(validated.stdout.split())

	evaluated = _run(
		["run", str(path), "--engine", "kantian", "--require-determined", "-f", "json"]
	)
	assert evaluated.returncode == 0
	document = json.loads(evaluated.stdout)
	engine = document["engines"][0]
	assert engine["status"] == "determined"
	assert engine["partial_basis"] is True
	assert engine["judgment_status"] == "determinate"
	assert engine["verdict"]["member"] == "IMPERMISSIBLE_PERFECT_DUTY"


def test_default_summary_marks_a_partial_basis_judgment(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"partial basis.json",
		_assessment(
			{"kantian.maxim_fails_conception": {"value": True}},
			label="partial basis",
		),
	)
	text = _run(["run", str(path), "--engine", "kantian"])
	assert text.returncode == 0, text.stderr
	assert "Kantian: Impermissible Perfect Duty [partial basis]" in text.stdout
	assert text.stdout.count("Partial basis:") == 1
	assert "although not all declared premises were assessed" in " ".join(text.stdout.split())

	markdown = _run(["run", str(path), "--engine", "kantian", "-f", "markdown"])
	assert markdown.returncode == 0, markdown.stderr
	assert "Impermissible Perfect Duty [partial basis]" in markdown.stdout
	assert markdown.stdout.count("Partial basis:") == 1

	machine = _run(["run", str(path), "--engine", "kantian", "-f", "json"])
	assert machine.returncode == 0, machine.stderr
	assert json.loads(machine.stdout)["engines"][0]["partial_basis"] is True


def test_an_incomplete_assessment_without_a_sufficient_subset_has_no_verdict(
	tmp_path: Path,
) -> None:
	path = _write(
		tmp_path,
		"incomplete without a verdict.json",
		_assessment(
			{"consequences.net_utility": {"constraint": {"kind": "integer_range", "minimum": 0}}},
			label="incomplete without a verdict",
		),
	)
	text = _run(["run", str(path), "--engine", "kantian"])
	assert text.returncode == 0, text.stderr
	assert "No verdict" in text.stdout
	assert "partial basis" not in text.stdout

	machine = _run(["run", str(path), "--engine", "kantian", "-f", "json"])
	assert machine.returncode == 0, machine.stderr
	engine = json.loads(machine.stdout)["engines"][0]
	assert engine["status"] == "undetermined"
	assert "verdict" not in engine

	strict = _run(["run", str(path), "--engine", "kantian", "--require-determined", "-f", "json"])
	assert strict.returncode == 1
	assert json.loads(strict.stderr)["error_type"] == "strict_determination"


def test_an_invalid_assessment_never_produces_a_report(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"invalid assessment.json",
		_assessment(
			{
				"consequences.net_utility": {
					"constraint": {"kind": "integer_range", "minimum": 1, "maximum": 0}
				},
				"not.a.premise": {"value": True},
			},
			label="invalid assessment",
		),
	)
	completed = _run(["run", str(path), "--engine", "kantian", "-f", "json"])
	assert completed.returncode == 1
	assert completed.stdout == ""
	error = json.loads(completed.stderr)
	assert error["error"] == "The assessment document is not valid."
	details = " ".join(error["errors"])
	assert "minimum must not exceed maximum" in details
	assert "not.a.premise" in details


def test_an_invalid_keyed_document_never_produces_a_report(tmp_path: Path) -> None:
	path = _write(
		tmp_path,
		"invalid case document.json",
		{
			"format": "objective-morality-case",
			"version": "1",
			"label": "invalid case document",
			"action": "A person acts.",
			"premises": {
				"consequences.net_utility": {
					"constraint": {"kind": "integer_range", "minimum": 1, "maximum": 0}
				}
			},
		},
	)
	completed = _run(["run", str(path), "--engine", "kantian", "-f", "json"])
	assert completed.returncode == 1
	assert completed.stdout == ""
	error = json.loads(completed.stderr)
	details = " ".join(error.get("errors", [error["error"]]))
	assert "consequences.net_utility" in details
	assert "minimum must not exceed maximum" in details


def test_requirements_explicit_engine_summary_lists_keys_and_types() -> None:
	completed = _run(["requirements", "--engine", "kantian"])
	assert completed.returncode == 0, completed.stderr
	lines = completed.stdout.splitlines()
	assert 9 <= len(lines) <= 15, lines
	assert "Kantian (kantian):" in completed.stdout
	for key in (
		"kantian.maxim_fails_conception",
		"kantian.maxim_fails_will",
		"kantian.omission_fails_conception",
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	):
		assert key in completed.stdout, key
	assert "boolean" in completed.stdout
	assert "enum" in completed.stdout
	assert "A declared requirement is not a claim of logical sufficiency." in completed.stdout
	assert "kantian.maxim_fails_conception  boolean" in completed.stdout


def test_requirements_multiple_explicit_engines_are_grouped() -> None:
	completed = _run(["requirements", "--engine", "kantian,utilitarian"])
	assert completed.returncode == 0, completed.stderr
	kantian_index = completed.stdout.index("Kantian (kantian):")
	utilitarian_index = completed.stdout.index("Utilitarian (utilitarian):")
	assert kantian_index < utilitarian_index
	assert "kantian.motive  enum" in completed.stdout
	assert "consequences.net_utility  integer" in completed.stdout
	assert "utilitarian.aggregation_rule  enum" in completed.stdout
	assert "2 engines, 11 distinct premises" in completed.stdout


def test_requirements_default_summary_and_json_are_unchanged() -> None:
	default = _run(["requirements"])
	assert default.returncode == 0, default.stderr
	assert "Selected profile: 28 engines" in default.stdout
	assert "Kantian" in default.stdout
	assert "kantian.maxim_fails_conception" not in default.stdout

	documents: list[str] = []
	for detail in ("summary", "standard", "verbose"):
		completed = _run(["requirements", "--engine", "kantian", "-f", "json", "--detail", detail])
		assert completed.returncode == 0, completed.stderr
		documents.append(completed.stdout)
	assert documents[0] == documents[1] == documents[2]
