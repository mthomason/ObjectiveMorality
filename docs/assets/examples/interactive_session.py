# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Author a case by answering generated questions.

This example runs the real ``morals new --interactive`` command in a
subprocess with scripted answers. ``--plain`` forces the numbered-menu
fallback so the session is reproducible without a terminal. The questions
themselves are generated from the selected engine's premise contract, and the
saved file is the canonical keyed case document that ``morals run`` reads.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def run_cli(arguments: list[str], input_text: str = "") -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` with the given arguments and capture its output."""
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		input=input_text,
		capture_output=True,
		text=True,
		check=False,
	)


def selected_lines(output: str) -> list[str]:
	"""Keep the stable transcript lines that show the authoring flow."""
	interesting = (
		"Question:",
		"Recorded ",
		"Evaluation report:",
		"Kantian:",
		"Comparison projection:",
		"Saved case:",
		"Saved report:",
	)
	lines: list[str] = []
	for line in output.splitlines():
		stripped = line.strip()
		if "Recorded " in stripped:
			stripped = stripped[stripped.index("Recorded ") :]
			lines.append(stripped)
			continue
		if stripped.startswith(interesting):
			lines.append(stripped)
	return lines


def main() -> None:
	"""Answer two questions, save the case and report, then evaluate it again."""
	# Keep the example repeatable in a folder where it already ran once.
	for filename in ("interactive_case.json", "interactive_case.report.md"):
		Path(filename).unlink(missing_ok=True)
	# The input answers are: the action, the case name, "Yes" to the first
	# question, and "Save the case and report" on the finish menu. The first
	# decisive answer lets the Kantian partial judgment conclude, so the
	# remaining maxim questions are not asked.
	session = run_cli(
		[
			"new",
			"--interactive",
			"--plain",
			"--engine",
			"kantian",
			"-o",
			"interactive_case.json",
			"--report",
			"interactive_case.report.md",
		],
		"A doctor considers lying to a patient to obtain consent for a procedure.\n"
		"lying_case\n"
		"1\n"
		"1\n",
	)
	print("Interactive exit code:", session.returncode)
	for line in selected_lines(session.stdout):
		print(line)

	document = json.loads(Path("interactive_case.json").read_text(encoding="utf-8"))
	print("Saved profile:", document["profile"])
	print("Recorded premises:", len(document["premises"]))

	replayed = run_cli(
		["run", "interactive_case.json", "--engine", "kantian", "--detail", "summary"]
	)
	print("Run exit code:", replayed.returncode)
	for line in replayed.stdout.splitlines():
		stripped = line.strip()
		if stripped.startswith(("Verdicts:", "Kantian:", "Comparison projection:")):
			print(stripped)


if __name__ == "__main__":
	main()
