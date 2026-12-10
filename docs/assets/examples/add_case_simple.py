# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Add a minimal keyed case and read its evaluation report.

The document supplies an action, two upheld duties, and their ordinal
degrees. Every other premise is absent, so engines that need it are
undetermined rather than silently given a default.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
	render_text,
)

DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "returned_wallet",
	"action": "Returned a lost wallet with the cash still inside.",
	"premises": {
		"duty_assessment.duties_upheld": {"value": ["FIDELITY", "BENEFICENCE"]},
		"duty_assessment.duties_violated": {"value": []},
		"rossian.upheld_degrees": {"value": {"FIDELITY": "MODERATE", "BENEFICENCE": "MODERATE"}},
		"rossian.violated_degrees": {"value": {}},
	},
}


def main() -> None:
	"""Evaluate the document with the Rossian engine and render the report."""
	runner = MoralEngineRunner(select=["rossian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)
	print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
