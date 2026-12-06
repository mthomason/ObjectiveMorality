# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Refresh the Jekyll data used in the homepage trolley comparison."""

import json
from pathlib import Path

from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager
from scripts.case_catalog import PUBLIC_HOMEPAGE_CASES


def build_trolley_rows(root: Path) -> dict[str, dict[str, str]]:
	"""Return each engine's verdict for the two public trolley cases."""
	contexts = MoralContextManager(root / "moral_data")
	runner = MoralEngineRunner()
	rows: dict[str, dict[str, str]] = {}
	for column, scenario in zip(("lever", "bridge"), PUBLIC_HOMEPAGE_CASES):
		results = runner.run_engines(scenario, contexts.load_context(scenario))
		for framework, result in results.items():
			rows.setdefault(framework, {})[column] = result["value_str"]
	return rows


def write_trolley_rows(root: Path, rows: dict[str, dict[str, str]]) -> None:
	"""Write the homepage comparison data as stable JSON."""
	output = root / "docs/_data/trolley.json"
	output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


def main() -> None:
	root = Path(__file__).resolve().parents[1]
	write_trolley_rows(root, build_trolley_rows(root))


if __name__ == "__main__":
	main()
