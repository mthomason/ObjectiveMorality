# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The real command in a subprocess: plain fallback, missing extra, and PTYs."""

import json
import os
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
	assert document["label"] == "lying_case"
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


class _PtySession:
	"""Drive one enhanced interactive session through a real pseudo-terminal."""

	READ_TIMEOUT = 20.0

	def __init__(self, work: Path, arguments: list[str]) -> None:
		pty = pytest.importorskip("pty")
		self._master, slave = pty.openpty()
		environment = _environment()
		environment["TERM"] = "xterm-256color"
		self.process: subprocess.Popen[bytes] = subprocess.Popen(
			[sys.executable, "-m", "morals", *arguments],
			stdin=slave,
			stdout=slave,
			stderr=slave,
			cwd=work,
			env=environment,
			close_fds=True,
		)
		os.close(slave)
		self.buffer = b""
		self.position = 0

	def read_until(self, needle: str, timeout: Optional[float] = None) -> str:
		deadline = time.time() + (self.READ_TIMEOUT if timeout is None else timeout)
		while time.time() < deadline:
			text = self.buffer.decode("utf-8", "replace")
			index = text.find(needle, self.position)
			if index >= 0:
				self.position = index + len(needle)
				return text
			readable, _, _ = select.select([self._master], [], [], 0.2)
			if self._master in readable:
				try:
					chunk = os.read(self._master, 65536)
				except OSError:
					chunk = b""
				if not chunk:
					break
				self.buffer += chunk
		raise AssertionError(
			f"timed out waiting for {needle!r}; output tail: "
			f"{self.buffer.decode('utf-8', 'replace')[-2000:]!r}"
		)

	def send(self, data: bytes) -> None:
		os.write(self._master, data)

	def enter(self) -> None:
		self.send(b"\r")

	def up(self, count: int = 1) -> None:
		self.send(b"\x1b[A" * count)

	def down(self, count: int = 1) -> None:
		self.send(b"\x1b[B" * count)

	def space(self) -> None:
		self.send(b" ")

	def clear_line(self) -> None:
		"""Discard the prefilled default in a text prompt."""
		self.send(b"\x15")

	def finish(self) -> None:
		self.process.wait(timeout=10)

	def close(self) -> None:
		try:
			os.close(self._master)
		except OSError:
			pass

	def kill(self) -> None:
		if self.process.poll() is None:
			self.process.kill()
			self.process.wait(timeout=5)


def _written_text(session: _PtySession) -> str:
	return session.buffer.decode("utf-8", "replace")


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name != "posix", reason="the PTY test needs a POSIX terminal"
)
@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not questionary_importable(), reason="questionary is not installed"
)
def test_enhanced_kantian_session_runs_in_a_real_terminal(tmp_path: Path) -> None:
	work = tmp_path / "pty case"
	work.mkdir()
	case_path = work / "pty_case.json"
	session = _PtySession(
		work,
		["new", "--interactive", "--engine", "kantian", "-o", str(case_path)],
	)
	try:
		session.read_until("What is the action")
		session.send(b"A doctor considers lying to a patient to obtain consent.\r")
		session.read_until("What should we call this case?")
		session.clear_line()
		session.send(b"pty_case\r")
		session.read_until("Is this true of your case?")
		# The unanswered default is Skip; move up twice to Yes.
		session.up(2)
		session.enter()
		session.read_until("What next?")
		session.enter()
		session.read_until("Save the evaluation report as well?")
		session.enter()
		session.read_until("Saved case:")
		session.finish()
	except BaseException:
		session.kill()
		raise
	finally:
		session.close()
	assert session.process.returncode == 0
	assert case_path.is_file()
	document = json.loads(case_path.read_text(encoding="utf-8"))
	assert document["label"] == "pty_case"
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": True}
	assert (work / "pty_case.report.md").is_file()


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name != "posix", reason="the PTY test needs a POSIX terminal"
)
@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not questionary_importable(), reason="questionary is not installed"
)
def test_enhanced_rossian_session_selects_maps_revises_and_saves(
	tmp_path: Path,
) -> None:
	work = tmp_path / "rossian pty case"
	work.mkdir()
	case_path = work / "rossian_pty.json"
	session = _PtySession(
		work,
		["new", "--interactive", "--engine", "rossian", "-o", str(case_path)],
	)
	try:
		session.read_until("What is the action")
		session.send(b"A friend asks for help while a promise is due.\r")
		session.read_until("What should we call this case?")
		session.clear_line()
		session.send(b"rossian_pty\r")

		# duties_upheld: Choose, then select Fidelity.
		session.read_until("How would you like to answer?")
		session.up(2)
		session.enter()
		session.read_until("Which ones apply?")
		session.space()
		session.enter()

		# duties_violated: Choose, then select Beneficence.
		session.read_until("How would you like to answer?")
		session.up(2)
		session.enter()
		session.read_until("Which ones apply?")
		session.down(4)
		session.space()
		session.enter()

		# uphed_degrees: Add Fidelity: Moderate, then finish the mapping.
		session.read_until("Current entries: none")
		session.up(2)
		session.enter()
		session.read_until("Which entry?")
		session.enter()
		session.read_until("Which value?")
		session.down(1)
		session.enter()
		session.read_until("Fidelity: Moderate")
		session.enter()

		# violated_degrees: Add Beneficence: Moderate, then finish.
		session.read_until("Current entries: none")
		session.up(2)
		session.enter()
		session.read_until("Which entry?")
		session.down(4)
		session.enter()
		session.read_until("Which value?")
		session.down(1)
		session.enter()
		session.read_until("Beneficence: Moderate")
		session.enter()

		# The case is determined. Open the finish menu and revise the upheld degree.
		session.read_until("Evaluation report:")
		session.read_until("What next?")
		session.down(3)
		session.enter()
		session.read_until("Which answer do you want to revise?")
		session.down(2)
		session.enter()
		session.read_until("Fidelity: Moderate")
		session.up(2)
		session.enter()
		session.read_until("Which entry?")
		session.enter()
		session.read_until("Which value?")
		session.down(1)
		session.enter()
		session.read_until("Fidelity: Serious")
		session.enter()

		# Save the revised case and the report.
		session.read_until("What next?")
		session.enter()
		session.read_until("Save the evaluation report as well?")
		session.enter()
		session.read_until("Saved case:")
		session.read_until("Saved report:")
		session.finish()
	except BaseException:
		session.kill()
		raise
	finally:
		session.close()
	assert session.process.returncode == 0
	document = json.loads(case_path.read_text(encoding="utf-8"))
	assert document["label"] == "rossian_pty"
	assert document["profile"] == "interactive:rossian"
	assert document["premises"]["duty_assessment.duties_upheld"] == {"value": ["FIDELITY"]}
	assert document["premises"]["duty_assessment.duties_violated"] == {"value": ["BENEFICENCE"]}
	assert document["premises"]["rossian.upheld_degrees"] == {"value": {"FIDELITY": "SERIOUS"}}
	assert document["premises"]["rossian.violated_degrees"] == {
		"value": {"BENEFICENCE": "MODERATE"}
	}
	assert (work / "rossian_pty.report.md").is_file()
	transcript = _written_text(session)
	assert "Keeping promises and honoring commitments." in transcript
	assert "This duty has moderate stringency in this situation." in transcript
	assert "Fidelity: Serious" in transcript
