# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Unit checks for the rendered-site localization verifier."""

from pathlib import Path
from typing import Any, cast

import yaml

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


def test_pages_are_discovered_from_front_matter() -> None:
	groups = checker.discover_pages()
	assert sum(len(group) for group in groups.values()) >= 30
	assert set(groups["/write-a-case/"]) == {"en-US", "zh-CN", "es-419"}
	assert groups["/write-a-case/"]["zh-CN"].url == "/zh/write-a-case/"


def test_version_selector_strings_exist_in_every_language() -> None:
	path = ROOT / "docs" / "_data" / "version_ui.yml"
	data = cast(
		dict[str, dict[str, Any]],
		yaml.safe_load(path.read_text(encoding="utf-8")),
	)
	keys = (
		"version_nav",
		"version_status_latest",
		"version_status_unreleased",
		"version_status_archived",
		"version_latest_link",
		"version_notice_unreleased",
		"version_notice_archived",
	)
	for locale in checker.LANGUAGES:
		for key in keys:
			assert data[locale].get(key), f"{locale} is missing {key}"


def test_expected_titles_include_the_localized_site_name_once() -> None:
	ui = checker.read_ui()
	groups = checker.discover_pages()
	assert checker.expected_title(groups["/"]["zh-CN"], ui) == ui["zh-CN"]["home_title"]
	assert checker.expected_title(groups["/write-a-case/"]["zh-CN"], ui) == (
		"编写你的第一个伦理案例 | 客观道德（Objective Morality）"
	)
	assert checker.expected_title(groups["/write-a-case/"]["es-419"], ui) == (
		"Escribe tu primer caso ético | Moralidad objetiva (Objective Morality)"
	)


def test_alternates_use_actual_pages_and_es_for_spanish() -> None:
	groups = checker.discover_pages()
	alternates = checker.expected_alternates(
		groups["/guides/add-a-case/"], "https://om.everydayapps.com", ""
	)
	assert alternates["en"] == "https://om.everydayapps.com/guides/add-a-case/"
	assert alternates["zh-CN"] == "https://om.everydayapps.com/zh/guides/add-a-case/"
	assert alternates["es"] == "https://om.everydayapps.com/es/guides/add-a-case/"
	assert "es-419" not in alternates
	assert alternates["x-default"] == alternates["en"]


def test_alternates_omit_missing_translations() -> None:
	page = checker.discover_pages()["/"]["en-US"]
	alternates = checker.expected_alternates({"en-US": page}, "https://om.everydayapps.com", "")
	assert alternates == {
		"en": "https://om.everydayapps.com/",
		"x-default": "https://om.everydayapps.com/",
	}


def test_alternates_accept_a_future_version_baseurl() -> None:
	page = checker.discover_pages()["/"]["en-US"]
	alternates = checker.expected_alternates({"en-US": page}, "https://example.test", "/0.7")
	assert alternates["en"] == "https://example.test/0.7/"
	assert alternates["x-default"] == "https://example.test/0.7/"


def test_markdown_cell_escapes_pipes() -> None:
	assert checker._markdown_cell("Write a case | Objective Morality") == (
		"Write a case \\| Objective Morality"
	)


def _page(url: str, lang: str, untranslated: bool = False) -> checker.PageSource:
	"""Build a minimal page source for the convention tests."""
	return checker.PageSource(
		url=url,
		base_url=url,
		lang=lang,
		title="",
		description="",
		path=Path("unused.md"),
		untranslated=untranslated,
	)


def test_research_pages_declare_untranslated() -> None:
	groups = checker.discover_pages()
	index = groups["/research/"]
	assert set(index) == {"en-US", "zh-CN", "es-419"}
	assert index["en-US"].untranslated is False
	bibliography = groups["/research/bibliography/"]["en-US"]
	assert bibliography.untranslated is True


def test_untranslated_convention_accepts_a_declared_english_only_page() -> None:
	pages = {"/research/bibliography/": {"en-US": _page("/research/bibliography/", "en-US", True)}}
	assert checker.untranslated_problems(pages) == []


def test_untranslated_convention_accepts_a_fully_translated_page() -> None:
	pages = {
		"/cases/": {
			"en-US": _page("/cases/", "en-US"),
			"zh-CN": _page("/zh/cases/", "zh-CN"),
			"es-419": _page("/es/cases/", "es-419"),
		}
	}
	assert checker.untranslated_problems(pages) == []


def test_untranslated_convention_flags_a_silent_missing_translation() -> None:
	pages = {"/cases/": {"en-US": _page("/cases/", "en-US")}}
	problems = checker.untranslated_problems(pages)
	assert len(problems) == 1
	assert "missing translation" in problems[0]


def test_untranslated_convention_flags_a_stale_flag() -> None:
	pages = {
		"/cases/": {
			"en-US": _page("/cases/", "en-US", True),
			"zh-CN": _page("/zh/cases/", "zh-CN"),
		}
	}
	problems = checker.untranslated_problems(pages)
	assert len(problems) == 1
	assert "translations exist" in problems[0]


def test_untranslated_convention_rejects_the_flag_on_a_translation() -> None:
	pages = {
		"/cases/": {
			"en-US": _page("/cases/", "en-US"),
			"zh-CN": _page("/zh/cases/", "zh-CN", True),
			"es-419": _page("/es/cases/", "es-419"),
		}
	}
	problems = checker.untranslated_problems(pages)
	assert len(problems) == 1
	assert "only valid on the English page" in problems[0]
