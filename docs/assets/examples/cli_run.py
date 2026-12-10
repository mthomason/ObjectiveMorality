# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Drive the one-shot CLI and read its machine-readable evaluation report.

This example runs the real command in a subprocess against a bundled keyed
case document. It is the automated-consumer path; a person can run the same
commands directly.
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
	"""Validate, run, and summarize one keyed document case through the CLI."""
	validated = run_cli(
		[
			"validate",
			"--document-case",
			"contractualist_coerced_agreement",
			"--engine",
			"contractualist",
		]
	)
	print("Validate:", validated.stdout.splitlines()[0])
	print("Validate exit code:", validated.returncode)

	with tempfile.TemporaryDirectory() as temporary_directory:
		output = Path(temporary_directory) / "report.json"
		completed = run_cli(
			[
				"run",
				"--document-case",
				"contractualist_coerced_agreement",
				"--engine",
				"contractualist",
				"--format",
				"json",
				"--output",
				str(output),
			]
		)
		document = json.loads(output.read_text(encoding="utf-8"))

	print("Run exit code:", completed.returncode)
	print("Report schema:", document["schema_version"])
	print("Document family:", document["document"])
	print("Case:", document["case"]["label"])
	print(
		"Summary:",
		document["summary"]["determined"],
		"determined,",
		document["summary"]["undetermined"],
		"undetermined",
	)
	for engine in document["engines"]:
		verdict = engine.get("verdict")
		label = "not a verdict" if verdict is None else verdict["label"]
		print(f"{engine['display_name']}: {engine['status']} ({label})")


if __name__ == "__main__":
	main()
