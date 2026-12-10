# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the keyed library-shift case and print its evaluation report.

The document supplies only the Rossian premises the case assessed. A premise
that is absent is unknown: the report keeps that fact visible instead of
substituting a default.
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
	"label": "library_shift",
	"action": (
		"I promised to cover a friend's library shift. "
		"I left to help a classmate study, without arranging cover."
	),
	"premises": {
		"duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
		"duty_assessment.duties_violated": {"value": ["FIDELITY"]},
		"rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
		"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}},
	},
}


def main() -> None:
	"""Evaluate the case with the Rossian engine and render the report."""
	runner = MoralEngineRunner(select=["rossian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)
	print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
