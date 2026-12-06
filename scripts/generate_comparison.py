# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Refresh the Jekyll data used in the homepage trolley comparison."""
import json
from pathlib import Path

from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager


def main():
    root = Path(__file__).resolve().parents[1]
    contexts = MoralContextManager(root / "moral_data")
    runner = MoralEngineRunner()
    rows = {}
    for column, scenario in (("lever", "trolley_switch"), ("bridge", "trolley_fat_man")):
        results = runner.run_engines(scenario, contexts.load_context(scenario))
        for framework, result in results.items():
            rows.setdefault(framework, {})[column] = result["value_str"]

    output = root / "docs/_data/trolley.json"
    output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
