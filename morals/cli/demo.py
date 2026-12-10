#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The 0.8 demonstration: compare traditions on the trolley pair.

The retired nine-case demo was built from the version-1 complete context. The
canonical engines do not bind that context, so running it would report almost
every engine undetermined rather than demonstrate the corrected rules. This
demo instead loads two bundled keyed case documents that assess the same
premises for the same traditions, then prints one authoritative evaluation
report for each. The difference between the reports is a difference in the
cases, not a difference in what was assessed.
"""

from ..application.evaluation_report import build_evaluation_report, render_text
from ..data.document_cases import load_bundled_document_case
from ..philosophy.runner import MoralEngineRunner

DEMO_ENGINE_IDS = (
	"kantian",
	"utilitarian",
	"aristotelian",
	"contractualist",
	"rossian",
	"ethics_of_care",
	"rawlsian",
	"buddhist",
	"confucian",
	"mohist",
	"natural_law",
	"stoic",
	"ubuntu",
)

DEMO_DOCUMENTS = (
	"trolley_multitradition",
	"trolley_bridge_multitradition",
)


def main() -> None:
	"""Print the summary report for each bundled demonstration case."""
	runner = MoralEngineRunner(select=list(DEMO_ENGINE_IDS))
	print("Objective Morality 0.8 demo")
	print(f"Profile: {len(DEMO_ENGINE_IDS)} canonical engines")
	print()
	for document_name in DEMO_DOCUMENTS:
		loaded = load_bundled_document_case(document_name)
		result = runner.run_case(loaded.action, loaded.case)
		report = build_evaluation_report(result)
		print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
