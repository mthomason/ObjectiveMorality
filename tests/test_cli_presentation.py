# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Terminal width, color, broken pipes, structured errors, and exit status."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

import pytest

_pty: Any
try:
	import pty as _pty
except ImportError:  # pragma: no cover - Windows collection
	_pty = None

ROOT = Path(__file__).resolve().parents[1]
PTY_AVAILABLE = _pty is not None and sys.platform != "win32"
BASH = shutil.which("bash")
_ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*m")


def _visible(text: str) -> str:
	"""Return text without ANSI styling for width assertions."""
	return _ANSI_PATTERN.sub("", text)


def _environment(**overrides: str) -> dict[str, str]:
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	environment.pop("NO_COLOR", None)
	for name, value in overrides.items():
		environment[name] = value
	return environment


def _run(
	arguments: list[str],
	*,
	columns: Optional[int] = None,
	stdin: Optional[str] = None,
	no_color_environment: bool = False,
) -> subprocess.CompletedProcess[str]:
	overrides: dict[str, str] = {}
	if columns is not None:
		overrides["COLUMNS"] = str(columns)
	if no_color_environment:
		overrides["NO_COLOR"] = "1"
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		cwd=ROOT,
		env=_environment(**overrides),
		input=stdin,
		capture_output=True,
		text=True,
		check=False,
	)


def _maximum_visible_line_length(text: str) -> int:
	return max((len(_visible(line)) for line in text.splitlines()), default=0)


def test_width_changes_human_readable_wrapping() -> None:
	narrow = _run(["cases"], columns=40)
	wide = _run(["cases"], columns=160)
	assert narrow.returncode == wide.returncode == 0
	assert narrow.stdout != wide.stdout
	assert len(narrow.stdout.splitlines()) > len(wide.stdout.splitlines())

	narrow_engines = _run(["engines"], columns=40)
	wide_engines = _run(["engines"], columns=160)
	assert narrow_engines.returncode == wide_engines.returncode == 0
	assert narrow_engines.stdout != wide_engines.stdout

	narrow_run = _run(["run", "--case", "trolley_fat_man"], columns=40)
	wide_run = _run(["run", "--case", "trolley_fat_man"], columns=160)
	assert narrow_run.returncode == wide_run.returncode == 0
	assert narrow_run.stdout != wide_run.stdout
	# Without an unbreakable long token, the run summary respects the width.
	for line in wide_run.stdout.splitlines():
		assert len(line) <= 160
	assert len(narrow_run.stdout.splitlines()) > len(wide_run.stdout.splitlines())


def test_redirected_output_never_contains_escape_sequences() -> None:
	completed = _run(["run", "--case", "trolley_fat_man"])
	assert completed.returncode == 0
	assert "\x1b[" not in completed.stdout
	assert "\x1b[" not in completed.stderr


def _run_in_pty(arguments: list[str], environment: dict[str, str]) -> tuple[int, str]:
	if _pty is None:  # pragma: no cover - guarded by the test skip
		raise pytest.skip("POSIX pseudo-terminal only")
	master, slave = _pty.openpty()
	process = subprocess.Popen(
		[sys.executable, "-m", "morals", *arguments],
		cwd=ROOT,
		env=environment,
		stdin=subprocess.DEVNULL,
		stdout=slave,
		stderr=slave,
		close_fds=True,
	)
	os.close(slave)
	chunks: list[bytes] = []
	while True:
		try:
			data = os.read(master, 4096)
		except OSError:
			break
		if not data:
			break
		chunks.append(data)
	os.close(master)
	return process.wait(), b"".join(chunks).decode("utf-8", errors="replace")


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not PTY_AVAILABLE, reason="POSIX pseudo-terminal only"
)
def test_color_requires_a_terminal_and_is_suppressed_explicitly() -> None:
	colored_environment = _environment(TERM="xterm-256color")
	status, colored = _run_in_pty(
		["run", "--case", "trolley_fat_man", "--engine", "kantian"],
		colored_environment,
	)
	assert status == 0
	assert "\x1b[" in colored

	status, plain = _run_in_pty(
		["run", "--case", "trolley_fat_man", "--engine", "kantian", "--no-color"],
		colored_environment,
	)
	assert status == 0
	assert "\x1b[" not in plain

	no_color_environment = _environment(TERM="xterm-256color", NO_COLOR="1")
	status, no_color = _run_in_pty(
		["run", "--case", "trolley_fat_man", "--engine", "kantian"],
		no_color_environment,
	)
	assert status == 0
	assert "\x1b[" not in no_color

	dumb_environment = _environment(TERM="dumb")
	status, dumb = _run_in_pty(
		["run", "--case", "trolley_fat_man", "--engine", "kantian"],
		dumb_environment,
	)
	assert status == 0
	assert "\x1b[" not in dumb


def test_a_closed_downstream_pipe_is_quiet_and_exits_141() -> None:
	if BASH is None:  # pragma: no cover - guarded by the test skip
		raise pytest.skip("requires a POSIX shell")
	command = f"set -o pipefail; {sys.executable} -m morals schema | head -n 5"
	completed = subprocess.run(
		[BASH, "-c", command],
		cwd=ROOT,
		env=_environment(),
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 141
	assert "Traceback" not in completed.stderr
	assert "BrokenPipeError" not in completed.stderr
	assert completed.stdout.startswith("{")


def test_machine_readable_errors_cover_usage_and_runtime_failures() -> None:
	missing_input = _run(["run", "-f", "json"])
	assert missing_input.returncode == 2
	usage_error = json.loads(missing_input.stderr)
	assert usage_error["error_type"] == "usage"
	assert "case input is required" in usage_error["error"]

	unknown_case = _run(["run", "--case", "trolly_switch", "-f", "json"])
	assert unknown_case.returncode == 1
	runtime_error = json.loads(unknown_case.stderr)
	assert runtime_error["error_type"] == "runtime"
	assert "trolley_switch" in runtime_error["error"]
	assert "morals cases" in runtime_error["error"]
	assert "suicide" not in runtime_error["error"]

	unknown_engine = _run(["run", "--case", "trolley_switch", "--engine", "care", "-f", "json"])
	assert unknown_engine.returncode == 1
	engine_error = json.loads(unknown_engine.stderr)
	assert "ethics_of_care" in engine_error["error"]
	assert "morals engines" in engine_error["error"]


def test_deprecation_warning_does_not_corrupt_stdout_json() -> None:
	completed = _run(["run", "--document-case", "trolley_switch", "-f", "json"])
	assert completed.returncode == 0
	document = json.loads(completed.stdout)
	assert document["document"] == "evaluation-report"
	assert "--document-case is deprecated" in completed.stderr
	assert "warning" in completed.stderr


def test_batch_exit_status_separates_evaluation_from_strict_determination() -> None:
	default = _run(["batch", "--case", "trolley_fat_man", "-f", "json"])
	assert default.returncode == 0
	document = json.loads(default.stdout)
	assert document["summary"]["errors"] == 0
	assert document["summary"]["determinate_judgments"] < document["summary"]["evaluated_judgments"]

	strict = _run(["batch", "--case", "trolley_fat_man", "--require-determined", "-f", "json"])
	assert strict.returncode == 1
	error = json.loads(strict.stderr)
	assert error["error_type"] == "strict_determination"
	assert json.loads(strict.stdout)["summary"]["errors"] == 0


def test_use_case_profile_selects_the_declared_interactive_engines(tmp_path: Path) -> None:
	case = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "saved",
		"action": "A saved interactive case.",
		"profile": "interactive:kantian,rawlsian",
		"premises": {"kantian.maxim_fails_conception": {"value": True}},
	}
	path = tmp_path / "saved.json"
	path.write_text(json.dumps(case), encoding="utf-8")

	with_profile = _run(["run", str(path), "--use-case-profile", "-f", "json"])
	assert with_profile.returncode == 0
	document = json.loads(with_profile.stdout)
	assert document["profile"]["engine_ids"] == ["kantian", "rawlsian"]

	combined = _run(["run", str(path), "--use-case-profile", "--engine", "kantian", "-f", "json"])
	assert combined.returncode == 2
	assert json.loads(combined.stderr)["error_type"] == "usage"


def test_deprecated_alias_warnings_are_structured_in_json_mode() -> None:
	success = _run(["run", "--document-case", "trolley_switch", "-f", "json"])
	assert success.returncode == 0
	assert json.loads(success.stdout)["document"] == "evaluation-report"
	warning_document = json.loads(success.stderr)
	assert warning_document["warning_type"] == "deprecation"
	assert any("--document-case is deprecated" in item for item in warning_document["warnings"])

	failure = _run(["run", "--document-case", "no_such_case", "-f", "json"])
	assert failure.returncode == 1
	error_document = json.loads(failure.stderr)
	assert error_document["error_type"] == "runtime"
	assert any("--document-case is deprecated" in item for item in error_document["warnings"])

	validate = _run(
		[
			"validate",
			"--document-case",
			"trolley_switch",
			"--engine",
			"nonexistent",
			"-f",
			"json",
		]
	)
	assert validate.returncode == 1
	validate_document = json.loads(validate.stderr)
	assert validate_document["error_type"] == "runtime"
	assert any("--document-case is deprecated" in item for item in validate_document["warnings"])

	strict = _run(
		[
			"run",
			"--document-case",
			"trolley_fat_man",
			"--engine",
			"aristotelian",
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert strict.returncode == 1
	strict_document = json.loads(strict.stderr)
	assert strict_document["error_type"] == "strict_determination"
	assert any("--document-case is deprecated" in item for item in strict_document["warnings"])
	assert json.loads(strict.stdout)["document"] == "evaluation-report"


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not PTY_AVAILABLE, reason="POSIX pseudo-terminal only"
)
def test_output_files_never_receive_terminal_styling(tmp_path: Path) -> None:
	output = tmp_path / "styled.txt"
	status, terminal_text = _run_in_pty(
		[
			"run",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian",
			"--output",
			str(output),
		],
		_environment(TERM="xterm-256color"),
	)
	assert status == 0
	assert terminal_text.strip() == ""
	assert output.is_file()
	assert "\x1b[" not in output.read_text(encoding="utf-8")


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not PTY_AVAILABLE, reason="POSIX pseudo-terminal only"
)
def test_colored_and_plain_output_have_the_same_visible_layout() -> None:
	colored_environment = _environment(TERM="xterm-256color", COLUMNS="80")
	plain_environment = _environment(TERM="xterm-256color", COLUMNS="80")
	status, colored = _run_in_pty(
		["run", "--case", "trolley_fat_man", "--engine", "kantian"],
		colored_environment,
	)
	assert status == 0
	status, plain = _run_in_pty(
		["run", "--case", "trolley_fat_man", "--engine", "kantian", "--no-color"],
		plain_environment,
	)
	assert status == 0
	assert "\x1b[" in colored
	assert "\x1b[" not in plain
	assert _visible(colored) == plain
	assert _maximum_visible_line_length(colored) <= 80


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not PTY_AVAILABLE, reason="POSIX pseudo-terminal only"
)
def test_pty_visible_widths_and_table_alignment_at_40_80_160() -> None:
	for columns in (40, 80, 160):
		environment = _environment(TERM="xterm-256color", COLUMNS=str(columns))
		status, demo = _run_in_pty(["demo"], environment)
		assert status == 0
		visible_demo = _visible(demo)
		assert _maximum_visible_line_length(visible_demo) <= max(columns, 45)
		status, detailed_demo = _run_in_pty(
			["demo", "--detail", "standard"],
			environment,
		)
		assert status == 0
		assert _maximum_visible_line_length(_visible(detailed_demo)) <= max(columns, 45)
		if columns >= 80:
			separator_rows = [
				line
				for line in visible_demo.splitlines()
				if " | " in line and not line.startswith("Engine:")
			]
			assert separator_rows
			separator_positions = {
				tuple(index for index, character in enumerate(line) if character == "|")
				for line in separator_rows
			}
			assert len(separator_positions) == 1

		status, report = _run_in_pty(
			["run", "--case", "trolley_fat_man", "--engine", "kantian"],
			environment,
		)
		assert status == 0
		assert _maximum_visible_line_length(_visible(report)) <= max(columns, 45)


def test_demo_standard_detail_keeps_every_wrapped_action_line() -> None:
	completed = _run(["demo", "--detail", "standard"], columns=40)
	assert completed.returncode == 0
	flat = " ".join(completed.stdout.split())
	assert "Switch: Historical reconstruction" in flat
	assert "saving the five people below" in flat
	assert "Footbridge: Historical reconstruction" in flat
