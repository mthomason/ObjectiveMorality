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
		"## The canonical engine profile",
		"## The case document",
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
	assert "generated/engine-inventory.md" in text
	assert "generated/premise-inventory.md" in text


def test_interactive_guide_covers_the_authoring_flow() -> None:
	text = _read("interactive.md")
	assert "permalink: /guides/interactive/" in text
	for fragment in (
		"morals new --interactive",
		"--resume my_case.json",
		"--plain",
		"Questionary",
		"Question: Motive",
		"include_relative assets/examples/interactive_session.py",
		"include generated/interactive-session-output.md",
		"An empty collection is an answer",
		"finite minimax",
	):
		assert fragment in text
	for locale, permalink in (
		("zh", "/zh/guides/interactive/"),
		("es", "/es/guides/interactive/"),
	):
		translated = _read(f"{locale}/interactive.md")
		assert f"permalink: {permalink}" in translated
		assert "{% include generated/examples/interactive_session.py.txt %}" in translated
		assert "{% include generated/interactive-session-output.md %}" in translated


def test_cli_guide_covers_the_keyed_workflow() -> None:
	text = _read("cli.md")
	assert "permalink: /guides/cli/" in text
	assert "twenty-eight engines" in text
	assert "13 selected traditions" in text
	assert '"format": "objective-morality-case"' in text
	assert "evaluation-report" in text
	for command in (
		"morals demo",
		"morals run",
		"morals analyze",
		"morals validate",
		"morals schema",
		"morals cases",
		"morals new",
		"morals compare",
		"morals sweep",
		"morals batch",
		"morals replay",
		"morals engines",
		"morals requirements",
	):
		assert command in text
	for fragment in (
		"morals run --document-case trolley_multitradition --detail summary",
		"morals run --document-case trolley_multitradition --format json",
		"morals validate --document-case rawlsian_out_of_scope --engine rawlsian",
		"morals compare library_shift.json library_shift_released.json --engine rossian",
		"morals sweep --document-case contractualist_coerced_agreement "
		"--premise contractualist.unforced --values false,true",
		"morals batch --bundled --format markdown",
		"morals new --document-case trolley_multitradition -o my_case.json",
	):
		assert fragment in text
	assert "not a neutral verdict" in text.lower()


def test_analyze_guide_uses_the_analysis_examples() -> None:
	text = _read("analyze.md")
	assert "permalink: /guides/analyze/" in text
	for include in (
		"assets/examples/analysis_partial.py",
		"assets/examples/analysis_reasons.py",
		"assets/examples/analysis_acquisition.py",
		"assets/examples/analysis_symbolic.py",
		"assets/examples/analysis_profile.py",
	):
		assert include in text
	for output in (
		"generated/analysis-partial-output.md",
		"generated/analysis-reasons-output.md",
		"generated/analysis-acquisition-output.md",
		"generated/analysis-symbolic-output.md",
		"generated/analysis-profile-output.md",
	):
		assert output in text
	for command in ("morals analyze", "--require-determined", "--domain", "--preset"):
		assert command in text
	assert "not a consensus" in text.lower()
	assert "unsupported" in text.lower()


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
	assert "PremiseDefinition" in text
	assert "EngineContract" in text
	assert "evaluate_case" in text
	assert "register_engine" in text
	assert "__all__" in text
	assert "revision_covered" in text
	assert "DutyType" in text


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
	assert "0.7" in text
	assert "0.8" in text
	assert "sufficiency" in text.lower()


def test_getting_started_guide_is_complete_and_executable() -> None:
	text = _read("getting-started.md")
	assert "permalink: /guides/getting-started/" in text
	assert "canonical 0.8 architecture" in text
	assert "28 canonical IDs" in text
	assert "--document-case trolley_multitradition" in text
	assert "library_shift_released.json" in text
	assert "evaluation-report" in text
	assert "neutral verdict" in text.lower()
	assert "0.8.1 was published on 2026-12-10" in text
	assert "0.8.0, 0.7.0," in text
	assert "and 0.6.0 releases remain available" in text
	assert "0.5.0" in text
	assert "objective-morality-assessment" in text
	assert "universalized_result.self_collapse" in text
	assert "cooperative_outcome.societal_trust_change" in text
	assert "assets/examples/getting_started.py" in text
	assert "assets/examples/research_adapters.py" in text
	assert "assets/examples/audit_replay.py" in text
	assert "generated/getting-started-output.md" in text
	assert "generated/research-adapters-output.md" in text
	assert "generated/audit-replay-output.md" in text
	assert "Readiness" in text and "sufficiency" in text
	assert "python3 -m venv .venv" in text
	assert "morals run kantian.json --engine kantian --engine rawlsian" in text
	assert "morals replay docs/assets/examples/report_audit_v0.5.0.json" in text
	assert "record_audit" not in text


def test_acceptance_checklist_covers_release_gates() -> None:
	text = _read("0.6-acceptance.md")
	assert "permalink: /design/0.6-acceptance/" in text
	assert "untranslated: true" in text
	for term in (
		"python3 -m scripts.check",
		"getting_started.py",
		"research_adapters.py",
		"add_framework.py",
		"report_audit_v0.5.0.json",
		"--allow-semantic-match",
		"rawlsian_zero.json",
		"python3 docs/assets/examples/getting_started.py",
		"performance review",
	):
		assert term in text


def test_0_7_acceptance_checklist_covers_release_gates() -> None:
	text = _read("0.7-acceptance.md")
	assert "permalink: /design/0.7-acceptance/" in text
	assert "untranslated: true" in text
	assert "0.6.0 is the previous published release" in text
	assert "tagged and published on 2026-12-09" in text
	for term in (
		"python3 -m scripts.check",
		"python3 -m scripts.generate_docs --check",
		".[dev,build]",
		"strict_determination",
		"report_audit_v0.6.0.json",
		"python3 -m scripts.build_versioned_docs",
		"python3 -m scripts.check_site_links",
		"analysis_partial.py",
		"analysis_symbolic.py",
		"analysis_acquisition.py",
		"analysis_permissive.py",
		"analysis_profile.py",
		"morals analyze partial_kantian.json --engine kantian --reason",
		"--require-determined",
		"outside_domain.json",
		"intersect",
		"emptily",
		"evaluations=0",
		"4,000,000",
		"Correlated priors",
		"deferred to 0.8",
		"engine_revision()",
		"No Homebrew",
		"Publication verification record",
		"48385128612",
		"dbe66d5795d1d9c4028784ab0cc78c30ea3093cf52ea784d5eb5c640741d4d1c",
		"0.7.0` is printed",
	):
		assert term in text, term


def test_0_8_acceptance_record_covers_release_and_publication() -> None:
	text = _read("0.8-acceptance.md")
	assert "permalink: /design/0.8-acceptance/" in text
	assert "untranslated: true" in text
	assert "Status: published 2026-12-10" in text
	assert "2,526 pytest tests" in text
	for term in (
		"python3 -m scripts.check",
		"python3 -m scripts.generate_docs --check",
		"tests/test_partial_completion_equivalence.py",
		"37 partial-hook scenarios",
		"Would you pull the lever? Would you push the fat man?",
		"packaging/homebrew/objective-morality.rb",
		"028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53",
		"no canonical engine has an audited fragment",
		"Maintainer sign-off",
		"Sign-off: accepted and published 2026-12-10",
	):
		assert term in text, term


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
	assert "Objective Morality 0.6" in text
	assert "premise architecture" in text.lower()
	footer = _read("_includes/footer.html")
	assert "design_url" in footer
	ui = _read("_data/ui.yml")
	assert "design:" in ui


def test_second_pass_design_page_is_tracked_and_linked() -> None:
	text = _read("design/0.8-second-pass.md")
	assert "permalink: /design/0.8-second-pass/" in text
	assert "layout: landing" in text
	assert "/design/0.8-second-pass/" in _read("reference.md")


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


def test_maturity_page_is_linked_and_publishes_the_generated_inventory() -> None:
	"""The maturity page explains scope, includes the live inventory, and is linked."""
	text = _read("maturity.md")
	assert "permalink: /maturity/" in text
	assert "untranslated: true" in text
	assert "generated/maturity-inventory.md" in text
	assert "not external academic peer review" in text
	research_index = _read("research/index.md")
	assert "'/maturity/' | relative_url" in research_index


def test_migration_guide_covers_the_schema_and_case_changes() -> None:
	text = _read("design/0.8-migration.md")
	assert "permalink: /design/0.8-migration/" in text
	assert "untranslated: true" in text
	for fragment in (
		"28 canonical engines",
		"objective-morality-case",
		"--detail standard",
		"schema **2**",
		"schema **4**",
		"`--require-determined` now fails",
		"judgment status",
		"historical",
	):
		assert fragment in text
	reference = _read("reference.md")
	assert "/design/0.8-migration/" in reference
