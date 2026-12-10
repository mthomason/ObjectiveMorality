# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Load a keyed case document written by another program.

The script writes the JSON with the standard library, then loads and
validates it through the public case-document loader. A document supplies
only assessed premises; the loader never fills an absent key with a default.
"""

import json
from pathlib import Path

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	load_case_document,
	render_text,
)

FILENAME = Path("my_case.json")

DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "just_institution",
	"action": "A basic institution distributes primary goods to its least advantaged group.",
	"premises": {
		"rawlsian.equal_basic_liberties": {"value": True},
		"rawlsian.fair_value_of_political_liberties": {"value": True},
		"rawlsian.fair_equality_of_opportunity": {"value": True},
		"rawlsian.least_advantaged_position": {"value": 10},
		"rawlsian.best_alternative_least_advantaged_position": {"value": 8},
	},
}


def main() -> None:
	"""Write, load, and evaluate one keyed JSON document."""
	FILENAME.write_text(json.dumps(DOCUMENT, indent=2) + "\n", encoding="utf-8")

	runner = MoralEngineRunner(select=["rawlsian"])
	loaded = load_case_document(str(FILENAME), runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)

	print("Loaded:", FILENAME)
	print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
