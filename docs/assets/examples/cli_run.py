# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Drive the one-shot CLI and read its machine-readable result.

This example runs the real command in a subprocess, twice: once to validate a
bundled case, and once to write the versioned JSON result to a temporary file.
It is the automated-consumer path. A person can run the same commands directly.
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
	"""Validate, run, and summarize a bundled case through the CLI."""
	validated = run_cli(["validate", "--case", "trolley_switch"])
	print("Validate:", validated.stdout.strip())
	print("Validate exit code:", validated.returncode)

	with tempfile.TemporaryDirectory() as temporary_directory:
		output = Path(temporary_directory) / "result.json"
		completed = run_cli(
			["run", "--case", "trolley_switch", "--format", "json", "--output", str(output)]
		)
		print("Run exit code:", completed.returncode)
		document = json.loads(output.read_text(encoding="utf-8"))

	print("Result schema:", document["schema_version"])
	print("Case:", document["case"]["name"])
	print("Engine version:", document["engine"]["version"])
	for engine in ("Kantian", "Utilitarian", "Rossian"):
		print(f"{engine} core:", document["verdicts"][engine]["core"])


if __name__ == "__main__":
	main()
