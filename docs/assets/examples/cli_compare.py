# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Author a keyed case with ``morals new`` and compare two versions.

This example drives the installed command in a subprocess. It exports a
bundled keyed document, changes one premise in a copy, and compares the two
evaluations. The comparison reports the observed difference; it does not
claim that the premise caused the verdict change.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional


def run_cli(arguments: list[str], cwd: Optional[Path] = None) -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` with the given arguments and capture its output."""
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		cwd=cwd,
		capture_output=True,
		text=True,
		check=False,
	)


def main() -> None:
	"""Export one document, change its unforced premise, and compare."""
	with tempfile.TemporaryDirectory() as temporary_directory:
		directory = Path(temporary_directory)
		coerced = directory / "coerced.json"
		created = run_cli(
			[
				"new",
				"--document-case",
				"contractualist_coerced_agreement",
				"--output",
				str(coerced),
			],
			directory,
		)
		print("Export exit code:", created.returncode)

		document = json.loads(coerced.read_text(encoding="utf-8"))
		# The corrected contract reads the objection's reasonableness. The stored
		# example predates that premise; supply it explicitly in both versions.
		document["premises"]["contractualist.objection_reasonableness"] = {
			"value": ["REASONABLE_BASIS"]
		}
		coerced.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
		document["label"] = "unforced_agreement"
		document["premises"]["contractualist.unforced"] = {"value": True}
		unforced = directory / "unforced.json"
		unforced.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

		text = run_cli(
			["compare", str(coerced), str(unforced), "--engine", "contractualist"],
			directory,
		)
		print("Compare exit code:", text.returncode)
		print("Text header:", text.stdout.splitlines()[0])

		structured = run_cli(
			[
				"compare",
				str(coerced),
				str(unforced),
				"--engine",
				"contractualist",
				"--format",
				"json",
			],
			directory,
		)
		comparison = json.loads(structured.stdout)
		print("Comparison schema:", comparison["schema_version"])
		print("Document family:", comparison["document"])
		print("Left case:", comparison["cases"]["left"]["case"]["label"])
		print("Right case:", comparison["cases"]["right"]["case"]["label"])
		print("Premise differences:", len(comparison["premise_diff"]))
		print("Verdicts changed:", comparison["summary"]["value_changed"])
		row = comparison["verdicts"][0]
		left_value = row["left"].get("value", "not determined")
		right_value = row["right"].get("value", "not determined")
		print(f"{row['engine']}: {left_value} -> {right_value}")


if __name__ == "__main__":
	main()
