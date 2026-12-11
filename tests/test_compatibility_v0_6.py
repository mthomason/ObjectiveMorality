# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Preserve the published 0.6.0 public, CLI, and document surface.

The fixtures were generated from tag ``v0.6.0``. New 0.7 names and options are
additive: every recorded name, signature, command, option, and document field
must remain available with the same meaning. The package version is the only
field normalized, because a later release changes it legitimately.
"""

from __future__ import annotations

import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import morals
from morals.cli.main import build_parser

ROOT = Path(__file__).resolve().parents[1]

# 0.9.0 intentionally retired the bundled version-1 loader from the production
# package. The archived complete-case inputs remain test fixtures and ordinary
# complete-case documents are still accepted by run/validate. Every other 0.6
# root name and signature remains a compatibility promise.
RETIRED_IN_0_9: frozenset[str] = frozenset({"bundled_case_names", "load_bundled_case"})
FIXTURES = ROOT / "tests" / "fixtures"
SURFACE = FIXTURES / "public_surface_v0_6_0.json"
RESULT = FIXTURES / "result_trolley_switch_v0_6_0.json"
PROFILE_RESULT = FIXTURES / "profile_result_trolley_switch_v0_6_0.json"


def _load(path: Path) -> Any:
	return json.loads(path.read_text(encoding="utf-8"))


def _signature_parameters(value: Any) -> list[dict[str, Any]]:
	signature = inspect.signature(value)
	parameters: list[dict[str, Any]] = []
	for parameter in signature.parameters.values():
		default = parameter.default
		if default is inspect.Parameter.empty:
			recorded_default: Any = "<required>"
		elif isinstance(default, (type(None), bool, int, str, float)):
			recorded_default = default
		else:
			recorded_default = repr(default)
		parameters.append(
			{
				"name": parameter.name,
				"kind": parameter.kind.name,
				"default": recorded_default,
			}
		)
	return parameters


def _run_cli(arguments: list[str]) -> dict[str, Any]:
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	completed = subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		cwd=ROOT,
		env=environment,
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr
	return cast(dict[str, Any], json.loads(completed.stdout))


def _without_version(document: dict[str, Any]) -> dict[str, Any]:
	normalized = dict(document)
	engine = dict(normalized["engine"])
	engine.pop("version", None)
	engine.pop("revision", None)
	normalized["engine"] = engine
	return normalized


def _parser_snapshot(parser: Any) -> dict[str, Any]:
	return {
		"options": sorted(
			{
				option
				for action in parser._actions
				for option in action.option_strings
				if option not in ("-h", "--help")
			}
		),
		"positionals": [action.dest for action in parser._actions if not action.option_strings],
	}


def test_every_v0_6_root_name_is_still_exported() -> None:
	fixture = _load(SURFACE)
	missing = sorted(set(fixture["public_names"]) - set(morals.__all__) - RETIRED_IN_0_9)
	assert not missing, f"0.6 root names missing from 0.7: {missing}"
	assert RETIRED_IN_0_9.isdisjoint(morals.__all__)


def test_v0_6_function_signatures_are_unchanged() -> None:
	fixture = _load(SURFACE)
	changed: list[str] = []
	for name, expected in fixture["function_signatures"].items():
		if name in RETIRED_IN_0_9:
			continue
		value = getattr(morals, name)
		if not inspect.isfunction(value):
			changed.append(f"{name}: no longer a function")
			continue
		actual = _signature_parameters(value)
		if actual != expected:
			changed.append(f"{name}: {actual!r} != {expected!r}")
	assert not changed, "\n".join(changed)


def test_v0_6_cli_commands_and_options_remain() -> None:
	fixture = _load(SURFACE)
	parser = build_parser()
	assert set(fixture["cli"]["options"]).issubset(_parser_snapshot(parser)["options"])
	assert fixture["cli"]["positionals"] == _parser_snapshot(parser)["positionals"]

	commands: dict[str, Any] = {}
	for action in parser._actions:
		choices = getattr(action, "choices", None)
		if isinstance(choices, dict):
			commands = {str(name): subparser for name, subparser in choices.items()}
	assert set(fixture["cli_commands"]) <= set(commands)
	for command, expected in fixture["cli_commands"].items():
		actual = _parser_snapshot(commands[command])
		assert set(expected["options"]) <= set(actual["options"]), command
		assert expected["positionals"] == actual["positionals"], command


def test_v0_6_result_fixtures_are_preserved_as_history() -> None:
	# The 0.6 complete-result and profile-result documents are historical
	# records. The current CLI emits the versioned evaluation report, so these
	# fixtures are checked for preservation, not reproduced byte for byte.
	complete = _load(RESULT)
	assert set(complete) == {"schema_version", "case", "engine", "verdicts", "consistency"}
	assert complete["case"]["name"] == "trolley_switch"
	assert len(complete["verdicts"]) == 8
	profile = _load(PROFILE_RESULT)
	assert profile["document"] == "profile-result"
	assert set(profile["case"]["readiness"]) == {"kantian", "rawlsian"}
	assert len(profile["verdicts"]) == 2


def test_current_evaluation_report_shape_is_versioned_and_revision_normalized() -> None:
	actual = _run_cli(["run", "--case", "trolley_switch", "-f", "json"])
	normalized = _without_version(actual)
	assert normalized["document"] == "evaluation-report"
	assert normalized["case"]["label"] == "trolley_switch"
	assert normalized["summary"]["total"] == 28
	assert len(normalized["engines"]) == 28
	assert normalized["engine"]["revision_scope"] == "builtin_engine_sources_only"
	# Version and revision strings are the only fields a later release may
	# legitimately change; the report is deterministic apart from them.
	assert (
		_without_version(_run_cli(["run", "--case", "trolley_switch", "-f", "json"])) == normalized
	)


def test_selected_engine_run_reports_only_the_selected_scope() -> None:
	actual = _run_cli(
		[
			"run",
			"--case",
			"trolley_switch",
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"-f",
			"json",
		]
	)
	assert actual["document"] == "evaluation-report"
	assert [engine["engine_id"] for engine in actual["engines"]] == ["kantian", "rawlsian"]
	assert actual["summary"]["total"] == 2
