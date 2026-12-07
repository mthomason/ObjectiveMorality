# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Sweep one premise with ``morals sweep`` and read the versioned document.

This example drives the installed command in a subprocess and varies the trolley
switch's net utility from -2 to 4. It prints where a verdict flips and which
engine stays steady across the tested values. Stability here means stability
across these values only, not a claim about the whole number line.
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
	"""Sweep net utility and summarize the transitions and stable runs."""
	completed = run_cli(
		[
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"-2",
			"--to",
			"4",
			"--step",
			"1",
			"--format",
			"json",
		]
	)
	print("Sweep exit code:", completed.returncode)
	document = json.loads(completed.stdout)
	print("Swept premise:", document["swept"]["path"])
	print("Tested values:", len(document["points"]))
	print("Verdict transitions:", document["summary"]["value_transitions"])
	print("Core transitions:", document["summary"]["core_transitions"])

	flip = next(entry for entry in document["transitions"] if entry["engine"] == "Utilitarian")
	print("Utilitarian flip:", flip["from_verdict"], "->", flip["to_verdict"])

	kantian = next(run for run in document["stable_runs"] if run["engine"] == "Kantian")
	print("Kantian stable across:", kantian["count"], "values")


if __name__ == "__main__":
	main()
