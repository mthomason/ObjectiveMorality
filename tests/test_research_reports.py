# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The checked-in representative reports match the current document families.

Regenerating them requires running the CLI; this test is a cheap staleness
gate over the headers and schema versions that changed in 0.8. A full refresh
is ``python3 -m scripts.generate_research_reports``.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs" / "research" / "reports"


def test_every_representative_report_exists() -> None:
	expected = {
		"report_multitradition_summary.txt",
		"report_multitradition_summary.md",
		"report_multitradition_standard.txt",
		"report_multitradition_standard.md",
		"report_multitradition_verbose.txt",
		"report_multitradition_verbose.md",
		"report_multitradition.json",
		"report_incomplete_summary.txt",
		"report_incomplete_standard.txt",
		"report_incomplete.json",
		"report_inapplicable_undetermined_summary.txt",
		"report_inapplicable_determined_standard.txt",
		"report_inapplicable_determined.json",
		"report_conflict_standard.txt",
		"report_conflict.md",
		"report_conflict.json",
		"comparison.txt",
		"comparison.md",
		"comparison.json",
		"sweep.txt",
		"sweep.json",
		"batch.txt",
		"batch.json",
		"analysis.txt",
		"analysis.md",
		"analysis.json",
		"analysis_domain.json",
	}
	missing = sorted(name for name in expected if not (REPORTS / name).is_file())
	assert missing == []


def test_evaluation_reports_use_schema_two() -> None:
	for name in (
		"report_multitradition.json",
		"report_incomplete.json",
		"report_inapplicable_determined.json",
		"report_conflict.json",
	):
		document = json.loads((REPORTS / name).read_text(encoding="utf-8"))
		assert document["schema_version"] == "2", name
		assert document["document"] == "evaluation-report", name
		assert "judgment_status" in document["engines"][0], name


def test_keyed_adapter_reports_use_schema_four() -> None:
	for name, family in (
		("comparison.json", "keyed-comparison"),
		("sweep.json", "keyed-sweep"),
		("batch.json", "keyed-batch"),
	):
		document = json.loads((REPORTS / name).read_text(encoding="utf-8"))
		assert document["schema_version"] == "4", name
		assert document["document"] == family, name
	for name, header in (
		("comparison.txt", "Keyed comparison (schema version 4)"),
		("sweep.txt", "Keyed sweep (schema version 4)"),
		("batch.txt", "Keyed batch (schema version 4)"),
		("comparison.md", "## Keyed comparison (schema version 4)"),
	):
		assert header in (REPORTS / name).read_text(encoding="utf-8"), name


def test_analysis_report_uses_the_sufficiency_document() -> None:
	document = json.loads((REPORTS / "analysis.json").read_text(encoding="utf-8"))
	assert document["document"] == "sufficiency"
	assert document["schema_version"] == "1"
	assert "analysis" in document
