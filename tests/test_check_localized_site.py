# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Unit checks for the rendered-site localization verifier."""

from pathlib import Path

from scripts import check_localized_site as checker

ROOT = Path(__file__).resolve().parents[1]


def test_front_matter_reads_language_and_title() -> None:
	zh = checker.read_front_matter(ROOT / "docs" / "zh" / "index.md")
	es = checker.read_front_matter(ROOT / "docs" / "es" / "write-a-case.md")
	assert zh["lang"] == "zh-CN"
	assert zh["locale"] == "zh_CN"
	assert zh["title"].startswith("客观道德")
	assert es["lang"] == "es-419"
	assert es["locale"] == "es_419"
	assert es["title"] == "Escribe tu primer caso ético"


def test_expected_titles_include_the_localized_site_name_once() -> None:
	ui = checker.read_ui()
	home = checker.PAGES[0]
	guide = next(page for page in checker.PAGES if page.source == "write-a-case.md")
	assert checker.expected_title(home, "zh-CN", ui) == ui["zh-CN"]["home_title"]
	assert checker.expected_title(guide, "zh-CN", ui) == (
		"编写你的第一个伦理案例 | 客观道德（Objective Morality）"
	)
	assert checker.expected_title(guide, "es-419", ui) == (
		"Escribe tu primer caso ético | Moralidad objetiva (Objective Morality)"
	)


def test_alternates_are_self_and_reciprocal() -> None:
	spec = next(page for page in checker.PAGES if page.source == "add-a-case.md")
	alternates = checker.expected_alternates(spec, "https://om.everydayapps.com")
	assert alternates["en"] == "https://om.everydayapps.com/guides/add-a-case/"
	assert alternates["zh-CN"] == "https://om.everydayapps.com/zh/guides/add-a-case/"
	assert alternates["es-419"] == "https://om.everydayapps.com/es/guides/add-a-case/"
	assert alternates["x-default"] == alternates["en"]


def test_markdown_cell_escapes_pipes() -> None:
	assert checker._markdown_cell("Write a case | Objective Morality") == (
		"Write a case \\| Objective Morality"
	)
