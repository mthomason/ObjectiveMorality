# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Drive ``morals analyze`` and read the versioned sufficiency document.

The example exercises a representative human-readable report, an explicit
finite domain, a refused symbolic request, and a soft resource-exhausted
result. It runs the real CLI in a subprocess from a temporary directory.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run_cli(arguments: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` with the given arguments."""
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		cwd=cwd,
		capture_output=True,
		text=True,
		check=False,
	)


def main() -> None:
	"""Run four analysis calls and print selected evidence."""
	with tempfile.TemporaryDirectory() as temporary_directory:
		directory = Path(temporary_directory)
		domain = directory / "domain.json"
		domain.write_text(
			json.dumps(
				{
					"format": "objective-morality-domain",
					"version": "1",
					"values": {
						"kantian.maxim_fails_conception": [False, True],
						"kantian.maxim_fails_will": [False, True],
						"kantian.omission_fails_conception": [False, True],
						"kantian.humanity_used_merely_as_means": [False, True],
						"kantian.humanity_end_adopted": [False, True],
						"kantian.motive": ["DUTY", "INCLINATION", "SELF_INTEREST"],
					},
					"note": "explicit Kantian finite domain for the example",
				}
			),
			encoding="utf-8",
		)
		case_arguments = [
			"analyze",
			"--case",
			"trolley_switch",
			"--engine",
			"kantian",
		]

		text = run_cli(
			[*case_arguments, "--domain", str(domain), "--reason", "--detail", "standard"],
			directory,
		)
		print("Text exit code:", text.returncode)
		print("Text header starts:", text.stdout.startswith("Moral sufficiency analysis:"))
		print(
			"Text reports unconditional determination:",
			"Determination: unconditional" in text.stdout,
		)

		structured = run_cli(
			[
				*case_arguments,
				"--domain",
				str(domain),
				"--reason",
				"--format",
				"json",
			],
			directory,
		)
		document = json.loads(structured.stdout)
		engine = document["engines"][0]
		print("JSON exit code:", structured.returncode)
		print("Document family:", document["document"])
		print("Document schema:", document["schema_version"])
		print("Engine determination:", engine["determination"])
		print("Reason families:", len(engine["sufficient_reasons"]))

		strict = run_cli(
			[
				"analyze",
				"--case",
				"trolley_switch",
				"--engine",
				"kantian",
				"--require-determined",
				"--format",
				"json",
			],
			directory,
		)
		strict_document = json.loads(strict.stdout)
		strict_engine = strict_document["engines"][0]
		proof = strict_engine["symbolic"][-1]
		print("Strict --require-determined exit code:", strict.returncode)
		print("Symbolic proof status:", proof["status"])
		print("Symbolic unsupported reason:", proof["unsupported"])

		exhausted = run_cli(
			[*case_arguments, "--budget", "evaluations=0", "--format", "json"],
			directory,
		)
		exhausted_document = json.loads(exhausted.stdout)
		budget = exhausted_document["budget"]
		print("Soft-exhaustion exit code:", exhausted.returncode)
		print("Soft-exhaustion terminated:", budget["terminated"])
		print("Soft-exhaustion kind:", budget["termination_kind"])
		print(
			"Scope: finite claims cover only the declared domain; symbolic claims "
			"cover only an audited fragment; budget counts are operations."
		)


if __name__ == "__main__":
	main()
