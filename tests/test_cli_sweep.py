# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""End-to-end checks for the ``morals sweep`` command."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

from legacy_cases import load_legacy_case

from morals import __version__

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


def _write_trolley(directory: Path) -> Path:
	path = directory / "trolley_switch.json"
	path.write_text(json.dumps(load_legacy_case("trolley_switch").to_dict()), encoding="utf-8")
	return path


def test_sweep_json_contract() -> None:
	completed = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"-2",
			"--to",
			"2",
			"--step",
			"1",
			"--format",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["schema_version"] == "4"
	assert document["document"] == "keyed-sweep"
	assert document["engine"]["version"] == VERSION
	assert document["swept"] == {
		"key": "consequences.net_utility",
		"kind": "integer",
		"base_value": 4,
		"base_assessed": True,
	}
	assert [point["value"] for point in document["points"]] == [-2, -1, 0, 1, 2]
	assert document["summary"]["evaluations"] == 5
	assert document["summary"]["engines"] == 28
	assert document["summary"]["stability_scope"] == "tested_values_only"
	# The canonical keyed reconstruction supplies the Utilitarian premises, so
	# the elementary sensitivity transition is observed.
	assert [entry["engine"] for entry in document["transitions"]] == [
		"Utilitarian",
		"Utilitarian",
	]
	assert [entry["from_verdict"] for entry in document["transitions"]] == [
		"Suboptimal",
		"Tied_Optimal",
	]
	assert [entry["to_verdict"] for entry in document["transitions"]] == [
		"Tied_Optimal",
		"Optimal",
	]


def test_sweep_text_and_markdown_state_observed_stability() -> None:
	text = _run(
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
			"--detail",
			"verbose",
		]
	)
	assert text.returncode == 0
	assert "tested values only; exact scalar or enum premises only" in text.stdout
	assert f"Engine version: {VERSION}; revision:" in text.stdout
	assert "Stable-run detail:" in text.stdout

	markdown = _run(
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
			"--format",
			"markdown",
			"--detail",
			"verbose",
		]
	)
	assert markdown.returncode == 0
	for heading in (
		"## Sweep: trolley_switch",
		"### Point 0: -1",
		"### Transitions",
		"### Stable runs",
	):
		assert heading in markdown.stdout
	assert "stable on a determinate verdict" in markdown.stdout
	assert f"Engine version: {VERSION}" in markdown.stdout


def test_sweep_boolean_and_enum_values() -> None:
	boolean = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"kantian.maxim_fails_conception",
			"--values",
			"false,true",
			"--format",
			"json",
		]
	)
	assert boolean.returncode == 0, boolean.stderr
	assert [point["value"] for point in json.loads(boolean.stdout)["points"]] == [False, True]

	enum = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"utilitarian.comparison_completeness",
			"--values",
			"COMPLETE,PARTIAL,UNSPECIFIED",
			"--format",
			"json",
		]
	)
	assert enum.returncode == 0, enum.stderr
	assert [point["value"] for point in json.loads(enum.stdout)["points"]] == [
		"COMPLETE",
		"PARTIAL",
		"UNSPECIFIED",
	]


def test_sweep_requires_exactly_one_domain_form() -> None:
	both = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--values",
			"0,1",
			"--from",
			"0",
			"--to",
			"1",
			"--step",
			"1",
		]
	)
	assert both.returncode == 2

	partial = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"0",
		]
	)
	assert partial.returncode == 2

	zero_step = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"0",
			"--to",
			"2",
			"--step",
			"0",
		]
	)
	assert zero_step.returncode == 2

	boolean_without_values = _run(
		["sweep", "--case", "trolley_switch", "--premise", "kantian.maxim_fails_conception"]
	)
	assert boolean_without_values.returncode == 2


def test_sweep_caps_the_evaluation_count() -> None:
	too_many = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"1",
			"--to",
			"10000",
			"--step",
			"1",
		]
	)
	assert too_many.returncode == 2
	assert "cap is 500" in too_many.stderr

	assert (
		_run(
			[
				"sweep",
				"--case",
				"trolley_switch",
				"--premise",
				"consequences.net_utility",
				"--from",
				"0",
				"--to",
				"1",
				"--step",
				"1",
				"--max",
				"0",
			]
		).returncode
		== 2
	)
	assert (
		_run(
			[
				"sweep",
				"--case",
				"trolley_switch",
				"--premise",
				"consequences.net_utility",
				"--from",
				"0",
				"--to",
				"1",
				"--step",
				"1",
				"--max",
				"5001",
			]
		).returncode
		== 2
	)


def test_sweep_rejects_unknown_or_unsupported_premise() -> None:
	unknown = _run(["sweep", "--case", "trolley_switch", "--premise", "nope", "--values", "0,1"])
	assert unknown.returncode == 1
	assert "Unknown premise key" in unknown.stderr

	unsupported = _run(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.individual_impact",
			"--values",
			"x",
		]
	)
	assert unsupported.returncode == 1
	assert "Cannot sweep" in unsupported.stderr


def test_sweep_protects_inputs_and_reads_standard_input(tmp_path: Path) -> None:
	case_path = _write_trolley(tmp_path)
	original = case_path.read_text(encoding="utf-8")
	overwrite = _run(
		[
			"sweep",
			str(case_path),
			"--premise",
			"consequences.net_utility",
			"--from",
			"0",
			"--to",
			"1",
			"--step",
			"1",
			"--output",
			str(case_path),
		]
	)
	assert overwrite.returncode == 1
	assert "Refusing to overwrite" in overwrite.stderr
	assert case_path.read_text(encoding="utf-8") == original

	from_stdin = _run(
		[
			"sweep",
			"-",
			"--premise",
			"consequences.net_utility",
			"--from",
			"0",
			"--to",
			"1",
			"--step",
			"1",
			"--format",
			"json",
		],
		stdin=original,
	)
	assert from_stdin.returncode == 0, from_stdin.stderr
	assert json.loads(from_stdin.stdout)["case"]["name"] == "stdin"


def test_sweep_rejects_a_private_case() -> None:
	completed = _run(
		["sweep", "--case", "suicide", "--premise", "consequences.net_utility", "--values", "0,1"]
	)
	assert completed.returncode == 1
	assert "Unknown case" in completed.stderr


def test_sweep_separates_a_stable_non_determinate_outcome_from_a_verdict() -> None:
	completed = _run(
		[
			"sweep",
			"--case",
			"trolley_bridge_multitradition",
			"--engine",
			"aristotelian",
			"--premise",
			"aristotelian.desire_alignment",
			"--values",
			"ALIGNED,OPPOSED,UNSPECIFIED",
			"--format",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	run = document["stable_runs"][0]
	assert run["judgment_determinate"] is False
	assert run["reported_verdict"] == "Not_Assessed"
	assert run["verdict"] is None
	assert document["summary"]["stable_determinate_engines"] == 0
	assert document["summary"]["stable_non_determinate_engines"] == 1

	text = _run(
		[
			"sweep",
			"--case",
			"trolley_bridge_multitradition",
			"--engine",
			"aristotelian",
			"--premise",
			"aristotelian.desire_alignment",
			"--values",
			"ALIGNED,OPPOSED,UNSPECIFIED",
		]
	)
	assert text.returncode == 0
	assert "Stable non-determinate outcomes (1)" in text.stdout
	assert "Not Assessed [insufficient information]" in text.stdout
	assert "stable on a determinate verdict" in text.stdout
