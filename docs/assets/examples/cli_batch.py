# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Evaluate a collection of keyed cases with ``morals batch``.

This example drives the installed command in a subprocess. It exports one
bundled document, writes a changed copy, and batches the pair. The counts
describe these two cases only; they are not a measure of correctness.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run_cli(arguments: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
	"""Run ``python -m morals`` with the given arguments and capture its output."""
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		cwd=cwd,
		capture_output=True,
		text=True,
		check=False,
	)


def main() -> None:
	"""Batch-evaluate two versions of one document and summarize the group."""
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
		# example predates that premise; supply it explicitly rather than relying
		# on a default the contract does not have.
		document["premises"]["contractualist.objection_reasonableness"] = {
			"value": ["REASONABLE_BASIS"]
		}
		coerced.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
		document["label"] = "unforced_agreement"
		document["premises"]["contractualist.unforced"] = {"value": True}
		unforced = directory / "unforced.json"
		unforced.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

		completed = run_cli(
			[
				"batch",
				str(coerced),
				str(unforced),
				"--engine",
				"contractualist",
				"--format",
				"json",
			],
			directory,
		)

	print("Batch exit code:", completed.returncode)
	batch = json.loads(completed.stdout)
	print("Batch schema:", batch["schema_version"])
	print("Document family:", batch["document"])
	print("Evaluated cases:", batch["summary"]["evaluated"])
	print("Groups:", batch["summary"]["groups"])
	group = batch["groups"][0]
	print("Determined in group:", group["status_counts"]["determined"])
	print("Contractualist values:", group["verdict_distributions"]["Contractualist"])


if __name__ == "__main__":
	main()
