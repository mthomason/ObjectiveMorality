# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the local quality gates: lint, format, types, tests, and generated docs."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMANDS: tuple[tuple[str, tuple[str, ...]], ...] = (
	("ruff check", (sys.executable, "-m", "ruff", "check", ".")),
	("ruff format", (sys.executable, "-m", "ruff", "format", "--check", ".")),
	(
		"mypy",
		(
			sys.executable,
			"-m",
			"mypy",
			"morals",
			"scripts",
			"tests",
			"docs/assets/examples",
			"integrations/mcp_launcher",
		),
	),
	("pytest", (sys.executable, "-m", "pytest")),
	(
		"generated docs",
		(sys.executable, "-m", "scripts.generate_docs", "--check"),
	),
	(
		"agent integrations",
		(sys.executable, "-m", "scripts.generate_agent_integrations", "--check"),
	),
)


def main() -> int:
	"""Run each gate in order and stop at the first failure."""
	for label, command in COMMANDS:
		print(f"\n== {label} ==", flush=True)
		completed = subprocess.run(command, cwd=ROOT, check=False)
		if completed.returncode != 0:
			print(f"\n{label} failed with exit code {completed.returncode}.")
			return completed.returncode
	print("\nAll checks passed.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
