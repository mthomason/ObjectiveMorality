# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Write a fully specified Kantian case, reload it, and compare the reports.

The document supplies every premise the selected engine reads. Saving and
reloading the keyed document must produce the same evaluation report.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	load_case_document,
	parse_case_document,
	render_text,
	report_document,
	write_case_document,
)

FILENAME = "my_full_case.json"

DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "my_full_case",
	"action": (
		"A pharmacist refused to fill a prescription for a customer who appeared "
		"intoxicated and could not answer safety questions, then arranged a "
		"follow-up call with the prescriber."
	),
	"premises": {
		"kantian.maxim_fails_conception": {"value": False},
		"kantian.maxim_fails_will": {"value": False},
		"kantian.omission_fails_conception": {"value": False},
		"kantian.humanity_used_merely_as_means": {"value": False},
		"kantian.humanity_end_adopted": {"value": True},
		"kantian.motive": {"value": "DUTY"},
	},
}


def main() -> None:
	"""Save the document, reload it, and prove the report is unchanged."""
	runner = MoralEngineRunner(select=["kantian"])
	write_case_document(FILENAME, DOCUMENT)

	first_load = parse_case_document(DOCUMENT, runner.profile)
	first_report = build_evaluation_report(runner.run_case(first_load.action, first_load.case))

	second_load = load_case_document(FILENAME, runner.profile)
	second_report = build_evaluation_report(runner.run_case(second_load.action, second_load.case))

	matches = report_document(first_report) == report_document(second_report)
	print(render_text(first_report, "summary"))
	print("Saved:", FILENAME)
	print("Reloaded report matches:", matches)


if __name__ == "__main__":
	main()
