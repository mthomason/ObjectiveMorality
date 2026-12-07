# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Evaluate a collection of cases with ``morals batch``.

This example drives the installed command in a subprocess and reads the
descriptive aggregate. Agreement and disagreement are counts over these three
cases only; they are not a measure of correctness.
"""

from __future__ import annotations

import json
import subprocess
import sys


def run_cli(arguments: list[str]) -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` with the given arguments and capture its output."""
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		capture_output=True,
		text=True,
		check=False,
	)


def main() -> None:
	"""Batch-evaluate three cases and summarize the core-value spread."""
	completed = run_cli(
		[
			"batch",
			"--case",
			"trolley_switch",
			"--case",
			"trolley_fat_man",
			"--case",
			"charitable_donation",
			"--format",
			"json",
		]
	)
	print("Batch exit code:", completed.returncode)
	document = json.loads(completed.stdout)
	summary = document["summary"]
	print("Evaluated cases:", summary["evaluated"])
	print("Failed cases:", summary["errors"])
	print("Unanimous cases:", summary["unanimous_count"])
	print("Non-unanimous cases:", summary["non_unanimous_count"])

	kantian = summary["core_distributions"]["Kantian"]
	print("Kantian core counts:", kantian["GOOD"], "good,", kantian["BAD"], "bad")


if __name__ == "__main__":
	main()
