# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Sweep one keyed premise with ``morals sweep``.

This example drives the installed command in a subprocess. It varies the
Contractualist "unforced" premise from false to true. A transition is an
observed difference between consecutive tested values, not a causal claim.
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
	"""Sweep one boolean premise and summarize the observed transition."""
	completed = run_cli(
		[
			"sweep",
			"--document-case",
			"contractualist_coerced_agreement",
			"--engine",
			"contractualist",
			"--premise",
			"contractualist.unforced",
			"--values",
			"false,true",
			"--format",
			"json",
		]
	)
	print("Sweep exit code:", completed.returncode)
	document = json.loads(completed.stdout)
	print("Sweep schema:", document["schema_version"])
	print("Document family:", document["document"])
	print("Swept premise:", document["swept"]["key"])
	print("Tested values:", len(document["points"]))
	print("Verdict transitions:", document["summary"]["value_transitions"])
	print("Core transitions:", document["summary"]["core_transitions"])

	transition = document["transitions"][0]
	print("Unforced false:", transition["from_verdict"])
	print("Unforced true:", transition["to_verdict"])
	print("Stable runs:", len(document["stable_runs"]))


if __name__ == "__main__":
	main()
