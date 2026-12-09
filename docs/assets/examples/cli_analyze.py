# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Drive ``morals analyze`` and read the versioned sufficiency document.

The example exercises a representative human-readable report, an explicit
finite domain, a symbolic-only strict determination, and a soft
resource-exhausted result. It runs the real CLI in a subprocess from a
temporary directory.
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
		partial = directory / "partial_kantian.json"
		partial.write_text(
			json.dumps(
				{
					"format": "objective-morality-assessment",
					"version": "1",
					"label": "partial_kantian",
					"premises": {"universalized_result.self_collapse": {"value": True}},
				}
			),
			encoding="utf-8",
		)
		domain = directory / "domain.json"
		domain.write_text(
			json.dumps(
				{
					"format": "objective-morality-domain",
					"version": "1",
					"values": {
						"universalized_result.self_collapse": [False, True],
						"universalized_result.contradiction_in_will": [False, True],
					},
					"note": "explicit test domain",
				}
			),
			encoding="utf-8",
		)
		symbolic = directory / "rawlsian.json"
		symbolic.write_text(
			json.dumps(
				{
					"format": "objective-morality-assessment",
					"version": "1",
					"label": "rawlsian_symbolic",
					"premises": {
						"cooperative_outcome.societal_trust_change": {
							"constraint": {
								"kind": "integer_range",
								"maximum": -1,
							}
						}
					},
				}
			),
			encoding="utf-8",
		)

		text = run_cli(
			[
				"analyze",
				str(partial),
				"--engine",
				"kantian",
				"--domain",
				str(domain),
				"--reason",
			],
			directory,
		)
		print("Text exit code:", text.returncode)
		print("Text header:", text.stdout.splitlines()[0])
		print(
			"Text reports unconditional determination:",
			"Determination: unconditional" in text.stdout,
		)

		structured = run_cli(
			[
				"analyze",
				str(partial),
				"--engine",
				"kantian",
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
				str(symbolic),
				"--engine",
				"rawlsian",
				"--require-determined",
				"--format",
				"json",
			],
			directory,
		)
		strict_document = json.loads(strict.stdout)
		strict_engine = strict_document["engines"][0]
		proof = strict_engine["symbolic"][-1]
		print("Symbolic-only --require-determined exit code:", strict.returncode)
		print("Symbolic-only finite status:", strict_engine["status"])
		print("Symbolic-only proof status:", proof["status"])

		exhausted = run_cli(
			[
				"analyze",
				str(partial),
				"--engine",
				"kantian",
				"--budget",
				"evaluations=0",
				"--format",
				"json",
			],
			directory,
		)
		exhausted_document = json.loads(exhausted.stdout)
		budget = exhausted_document["budget"]
		print("Soft-exhaustion exit code:", exhausted.returncode)
		print("Soft-exhaustion terminated:", budget["terminated"])
		print("Soft-exhaustion kind:", budget["termination_kind"])
		print(
			"Scope: finite claims cover only the declared domain; symbolic claims "
			"cover only the audited fragment; budget counts are operations."
		)


if __name__ == "__main__":
	main()
