# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Author a case with ``morals new`` and compare two evaluations.

This example drives the installed command in a subprocess. It compares two
bundled trolley cases, writes a copy of one case to a temporary file, and then
compares that copy with itself. It is the automated-consumer path; a person can
run the same commands directly.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run_cli(arguments: list[str]) -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` with the given arguments and capture its output."""
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		capture_output=True,
		text=True,
		check=False,
	)


def main() -> None:
	"""Compare bundled cases, export one, and compare the exported file."""
	completed = run_cli(
		[
			"compare",
			"--case",
			"trolley_switch",
			"--case",
			"trolley_fat_man",
			"--format",
			"json",
		]
	)
	print("Compare exit code:", completed.returncode)
	document = json.loads(completed.stdout)
	print("Left case:", document["cases"][0]["name"])
	print("Right case:", document["cases"][1]["name"])
	print("Premise differences:", len(document["premise_diff"]))
	print("Verdicts changed:", document["summary"]["value_changed"])
	print("Core values changed:", document["summary"]["core_changed"])

	with tempfile.TemporaryDirectory() as temporary_directory:
		exported = Path(temporary_directory) / "trolley_switch.json"
		created = run_cli(["new", "--case", "trolley_switch", "--output", str(exported)])
		print("Export exit code:", created.returncode)

		same = run_cli(["compare", str(exported), str(exported), "--format", "json"])
		identical = json.loads(same.stdout)
		print("Identical premise differences:", len(identical["premise_diff"]))
		print("Identical verdicts unchanged:", identical["summary"]["unchanged"])


if __name__ == "__main__":
	main()
