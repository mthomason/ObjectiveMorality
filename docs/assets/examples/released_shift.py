# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Change one premise of a keyed case and compare the two reports.

Both documents describe the same promise. In the second document the friend
releases the promise, so the violated-duty list and its degree mapping are
empty. The changed fact enters a structured premise, not the English prose.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
	render_text,
)

PROMISE_KEPT = {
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

PROMISE_RELEASED = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "library_shift_released",
	"action": (
		"I promised to cover a friend's library shift. "
		"My friend released me from the promise, so I left to help a classmate study."
	),
	"premises": {
		"duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
		"duty_assessment.duties_violated": {"value": []},
		"rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
		"rossian.violated_degrees": {"value": {}},
	},
}


def main() -> None:
	"""Evaluate both documents with one engine and print both reports."""
	runner = MoralEngineRunner(select=["rossian"])
	for document in (PROMISE_KEPT, PROMISE_RELEASED):
		loaded = parse_case_document(document, runner.profile)
		result = runner.run_case(loaded.action, loaded.case)
		report = build_evaluation_report(result)
		print(f"=== {report.case.label} ===")
		print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
