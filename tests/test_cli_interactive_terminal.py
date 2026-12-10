# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The real command in a subprocess: plain fallback, missing extra, and a PTY."""

import json
import os
import pty
import select
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

import pytest

from morals.cli.prompting import questionary_importable

ROOT = Path(__file__).resolve().parents[1]


def _environment(extra_path: Optional[Path] = None) -> dict[str, str]:
	environment = dict(os.environ)
	path_entries = [str(ROOT)]
	if extra_path is not None:
		path_entries.insert(0, str(extra_path))
	existing = environment.get("PYTHONPATH")
	if existing:
		path_entries.append(existing)
	environment["PYTHONPATH"] = os.pathsep.join(path_entries)
	return environment


def _run_cli(
	work: Path,
	arguments: list[str],
	stdin_text: str,
	environment: Optional[dict[str, str]] = None,
) -> subprocess.CompletedProcess[str]:
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		input=stdin_text,
		capture_output=True,
		text=True,
		cwd=work,
		env=environment or _environment(),
		check=False,
	)


def test_plain_cli_session_saves_a_runnable_case(tmp_path: Path) -> None:
	work = tmp_path / "terminal case with spaces"
	work.mkdir()
	case_path = work / "lying_case.json"
	completed = _run_cli(
		work,
		["new", "--interactive", "--plain", "--engine", "kantian", "-o", str(case_path)],
		"A doctor considers lying to a patient to obtain consent.\nlying_case\n1\n1\n2\n",
	)
	assert completed.returncode == 0, completed.stdout + completed.stderr
	assert "Saved case:" in completed.stdout
	document = json.loads(case_path.read_text(encoding="utf-8"))
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": True}
	assert document["profile"] == "interactive:kantian"

	replayed = _run_cli(
		work,
		["run", str(case_path), "--engine", "kantian", "--format", "json"],
		"",
	)
	assert replayed.returncode == 0, replayed.stderr
	report = json.loads(replayed.stdout)
	assert report["document"] == "evaluation-report"
	assert report["engines"][0]["status"] == "determined"
	assert report["engines"][0]["partial_basis"] is True


def test_plain_cli_rejects_invalid_menu_input_without_quitting(tmp_path: Path) -> None:
	work = tmp_path / "terminal case"
	work.mkdir()
	completed = _run_cli(
		work,
		["new", "--interactive", "--plain", "--engine", "utilitarian"],
		"An administrator chooses between two policies.\npolicy_case\n99\n1\n9\n5\n",
	)
	assert completed.returncode == 0, completed.stdout + completed.stderr
	assert "That number is not in the list." in completed.stdout
	assert "No file was written." in completed.stdout


def test_plain_cli_resumes_a_saved_case(tmp_path: Path) -> None:
	work = tmp_path / "terminal case"
	work.mkdir()
	case_path = work / "draft.json"
	case_path.write_text(
		json.dumps(
			{
				"format": "objective-morality-case",
				"version": "1",
				"label": "draft_case",
				"action": "A driver considers running a red light.",
				"premises": {"kantian.maxim_fails_conception": {"value": True}},
				"profile": "interactive:kantian",
			}
		),
		encoding="utf-8",
	)
	completed = _run_cli(
		work,
		["new", "--interactive", "--plain", "--resume", str(case_path)],
		"5\n",
	)
	assert completed.returncode == 0, completed.stdout + completed.stderr
	assert "Resumed 'draft_case': 1 premises already answered." in completed.stdout
	document = json.loads(case_path.read_text(encoding="utf-8"))
	assert document["premises"] == {"kantian.maxim_fails_conception": {"value": True}}


def test_missing_questionary_falls_back_to_the_numbered_menu(tmp_path: Path) -> None:
	work = tmp_path / "terminal case"
	work.mkdir()
	shadow = tmp_path / "shadow"
	shadow.mkdir()
	(shadow / "questionary.py").write_text(
		'raise ImportError("questionary is deliberately unavailable in this test")\n',
		encoding="utf-8",
	)
	case_path = work / "fallback_case.json"
	completed = _run_cli(
		work,
		["new", "--interactive", "--engine", "kantian", "-o", str(case_path)],
		"A neighbour considers breaking a promise.\nfallback_case\n1\n1\n2\n",
		environment=_environment(shadow),
	)
	assert completed.returncode == 0, completed.stdout + completed.stderr
	assert "optional 'interactive' extra" in completed.stderr
	assert "numbered-menu fallback" in completed.stderr
	assert "Choose a number" in completed.stdout
	assert case_path.is_file()


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name != "posix", reason="the PTY test needs a POSIX terminal"
)
@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not questionary_importable(), reason="questionary is not installed"
)
def test_enhanced_questionary_session_runs_in_a_real_terminal(tmp_path: Path) -> None:
	work = tmp_path / "pty case"
	work.mkdir()
	case_path = work / "pty_case.json"
	master, slave = pty.openpty()
	environment = _environment()
	environment["TERM"] = "xterm-256color"
	process = subprocess.Popen(
		[
			sys.executable,
			"-m",
			"morals",
			"new",
			"--interactive",
			"--engine",
			"kantian",
			"-o",
			str(case_path),
		],
		stdin=slave,
		stdout=slave,
		stderr=slave,
		cwd=work,
		env=environment,
		close_fds=True,
	)
	os.close(slave)
	buffer = b""

	def read_until(needle: str, timeout: float = 20.0) -> str:
		nonlocal buffer
		deadline = time.time() + timeout
		while time.time() < deadline:
			readable, _, _ = select.select([master], [], [], 0.2)
			if master in readable:
				try:
					chunk = os.read(master, 65536)
				except OSError:
					chunk = b""
				if not chunk:
					break
				buffer += chunk
				text = buffer.decode("utf-8", "replace")
				if needle in text:
					return text
		raise AssertionError(
			f"timed out waiting for {needle!r}; output tail: "
			f"{buffer.decode('utf-8', 'replace')[-1200:]!r}"
		)

	try:
		read_until("What is the action")
		os.write(master, b"A doctor considers lying to a patient to obtain consent.\r")
		read_until("What should we call this case?")
		os.write(master, b"pty_case\r")
		read_until("Is this true of your case?")
		os.write(master, b"\r")
		read_until("What next?")
		os.write(master, b"\r")
		read_until("Save the evaluation report as well?")
		os.write(master, b"\r")
		read_until("Saved case:", timeout=20.0)
		process.wait(timeout=10)
	except BaseException:
		process.kill()
		process.wait(timeout=5)
		raise
	finally:
		os.close(master)
	assert process.returncode == 0
	assert case_path.is_file()
	document = json.loads(case_path.read_text(encoding="utf-8"))
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": True}
	assert (work / "pty_case.report.md").is_file()
