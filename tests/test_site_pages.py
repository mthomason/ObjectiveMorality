# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The reference, guides, roadmap, contributing, and license pages exist and link."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def _read(relative: str) -> str:
	return (DOCS / relative).read_text(encoding="utf-8")


def test_reference_covers_every_part() -> None:
	text = _read("reference.md")
	assert "permalink: /reference/" in text
	for heading in (
		"## The data model",
		"## Enums",
		"## The eight engines",
		"## The runner",
		"## JSON format",
		"## CLI",
		"## Scripts and generated docs",
		"## Packaging and Python API",
		"## Extension points",
		"## Limitations and non-goals",
		"## Audit-trail recipe",
		"## Glossary",
	):
		assert heading in text
	assert "generated/enum-inventory.md" in text
	assert "generated/value-table.md" in text
	assert "generated/case-inventory.md" in text


def test_cli_guide_uses_every_example() -> None:
	text = _read("cli.md")
	assert "permalink: /guides/cli/" in text
	assert "assets/examples/cli_run.py" in text
	assert "generated/cli-run-output.md" in text
	assert "assets/examples/cli_compare.py" in text
	assert "generated/cli-compare-output.md" in text
	assert "assets/examples/cli_sweep.py" in text
	assert "generated/cli-sweep-output.md" in text
	assert "assets/examples/cli_batch.py" in text
	assert "generated/cli-batch-output.md" in text
	for command in (
		"morals run",
		"morals validate",
		"morals schema",
		"morals cases",
		"morals new",
		"morals compare",
		"morals sweep",
		"morals batch",
	):
		assert command in text


def test_add_a_case_guide_uses_every_example() -> None:
	text = _read("add-a-case.md")
	assert "permalink: /guides/add-a-case/" in text
	for include in (
		"assets/examples/add_case_simple.py",
		"assets/examples/add_case_full.py",
		"assets/examples/add_case_json.py",
		"assets/examples/full_case.json",
	):
		assert include in text
	assert "generated/add-case-simple-output.md" in text
	assert "generated/add-case-full-output.md" in text
	assert "generated/add-case-json-output.md" in text


def test_add_a_framework_guide_explains_registration() -> None:
	text = _read("add-a-framework.md")
	assert "permalink: /guides/add-a-framework/" in text
	assert "assets/examples/add_framework.py" in text
	assert "generated/add-framework-output.md" in text
	assert "register_engine" in text
	assert "DutyType" in text
	assert "__all__" in text


def test_guardrail_guide_uses_the_confidential_report_cases() -> None:
	text = _read("ai-guardrail.md")
	assert "permalink: /guides/ai-guardrail/" in text
	assert 'first="report_authorized"' in text
	assert 'second="report_misaddressed"' in text
	assert "assets/examples/guardrail.py" in text
	assert "generated/guardrail-output.md" in text
	assert "assets/examples/report_audit.json" in text
	assert "cp docs/assets/examples/guardrail.py" in text
	assert "python3 guardrail.py" in text
	assert "python3 -m scripts.replay_audit" in text
	assert "outbox" in text.lower()
	assert "verified" in text.lower()
	assert "unknown" in text.lower()


def test_roadmap_has_status_sections() -> None:
	text = _read("roadmap.md")
	assert "permalink: /roadmap/" in text
	assert "## Done" in text
	assert "## Next" in text
	assert "## Later / research" in text
	assert "## Non-goals" in text
	assert "post-overhaul" in text.lower()


def test_contributing_and_license_pages() -> None:
	contributing = _read("contributing.md")
	assert "permalink: /contributing/" in contributing
	assert "AGENTS.md" in contributing
	assert "pip install -e" in contributing
	assert "written by hand" in contributing.lower()

	license_page = _read("license.md")
	assert "permalink: /license/" in license_page
	assert "MIT" in license_page
	assert "Unlicense" in license_page
	assert "public domain" in license_page


def test_design_page_is_tracked_and_linked() -> None:
	text = _read("design/premise-architecture.md")
	assert "permalink: /design/premise-architecture/" in text
	assert "layout: landing" in text
	assert "untranslated: true" in text
	assert "Objective Morality 0.6" in text
	assert "premise architecture" in text.lower()
	footer = _read("_includes/footer.html")
	assert "design_url" in footer
	ui = _read("_data/ui.yml")
	assert "design:" in ui


def test_premise_contracts_guide_uses_the_example() -> None:
	text = _read("premise-contracts.md")
	assert "permalink: /design/premise-contracts/" in text
	assert "assets/examples/premise_contract.py" in text
	assert "generated/premise-contract-output.md" in text
	assert "PREMISE_DEFINITIONS" in text
	assert "Assessment" in text
	assert "does not by" in text


def test_todo_points_at_the_roadmap() -> None:
	text = (ROOT / "TODO.md").read_text(encoding="utf-8")
	assert "/roadmap/" in text
