# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The README must stand alone and point each audience somewhere useful."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_readme_links_the_translations() -> None:
	assert "[简体中文](translations/README.zh-CN.md)" in README
	assert "[Español](translations/README.es.md)" in README


def test_readme_has_generated_blocks() -> None:
	assert "<!-- BEGIN GENERATED: trolley -->" in README
	assert "<!-- END GENERATED: trolley -->" in README
	assert "<!-- BEGIN GENERATED: first-case-code -->" in README
	assert "<!-- END GENERATED: first-case-code -->" in README
	assert "<!-- BEGIN GENERATED: first-case-output -->" in README
	assert "<!-- END GENERATED: first-case-output -->" in README


def test_readme_has_two_prominent_starting_points() -> None:
	assert "Make an ethics case" in README
	assert "Integrate the engine" in README


def test_readme_is_useful_on_its_own() -> None:
	assert "python3 -m morals" in README
	assert "from morals import (" in README
	assert "MoralEngineRunner" in README
	assert "run_case(" in README
	assert "parse_case_document(" in README
	assert "build_evaluation_report(" in README
	assert "Rossian: Prima Facie Overridden" in README


def test_readme_links_to_the_deeper_guides() -> None:
	for link in (
		"https://om.everydayapps.com/write-a-case/",
		"https://om.everydayapps.com/guides/add-a-case/",
		"https://om.everydayapps.com/guides/ai-guardrail/",
		"https://om.everydayapps.com/reference/",
		"https://om.everydayapps.com/roadmap/",
		"https://om.everydayapps.com/contributing/",
	):
		assert link in README


def test_readme_states_authorship_and_license_history() -> None:
	assert "written by hand" in README.lower()
	assert "AI coding agents" in README
	assert "MIT" in README
	assert "26b824a42cd8cf14f9b54a8595b701c71b0263f0" in README
	assert "Earlier revisions" in README
	assert "public domain" in README
	assert "LICENSE-UNLICENSE" not in README


def test_readme_has_badges() -> None:
	assert "img.shields.io/badge/license-MIT" in README
	assert "img.shields.io/badge/python-3.11" in README
	assert "actions/workflows/docs-build.yml/badge.svg" in README
	assert "actions/workflows/tests.yml/badge.svg" in README
