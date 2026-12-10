# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Chinese and Spanish mirrors must stay structurally identical to English."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

# (English source, English permalink, translated source, translated permalink)
PAGE_PAIRS: tuple[tuple[str, str, str, str], ...] = (
	("index.md", "/", "index.md", "/%s/"),
	("cases.md", "/cases/", "cases.md", "/%s/cases/"),
	("reference.md", "/reference/", "reference.md", "/%s/reference/"),
	("write-a-case.md", "/write-a-case/", "write-a-case.md", "/%s/write-a-case/"),
	("cli.md", "/guides/cli/", "cli.md", "/%s/guides/cli/"),
	("interactive.md", "/guides/interactive/", "interactive.md", "/%s/guides/interactive/"),
	("analyze.md", "/guides/analyze/", "analyze.md", "/%s/guides/analyze/"),
	("roadmap.md", "/roadmap/", "roadmap.md", "/%s/roadmap/"),
	("contributing.md", "/contributing/", "contributing.md", "/%s/contributing/"),
	("license.md", "/license/", "license.md", "/%s/license/"),
	(
		"ai-guardrail.md",
		"/guides/ai-guardrail/",
		"ai-guardrail.md",
		"/%s/guides/ai-guardrail/",
	),
	("add-a-case.md", "/guides/add-a-case/", "add-a-case.md", "/%s/guides/add-a-case/"),
	(
		"getting-started.md",
		"/guides/getting-started/",
		"getting-started.md",
		"/%s/guides/getting-started/",
	),
	(
		"add-a-framework.md",
		"/guides/add-a-framework/",
		"add-a-framework.md",
		"/%s/guides/add-a-framework/",
	),
)

LOCALES: tuple[tuple[str, str], ...] = (("zh", "zh-CN"), ("es", "es-419"))

INCLUDE_RELATIVE_RE = re.compile(r"\{%\s*include_relative assets/examples/([\w.]+)\s*%\}")
INCLUDE_GENERATED_RE = re.compile(r"\{%\s*include generated/[^%]+%\}")


def _read(relative: str) -> str:
	return (DOCS / relative).read_text(encoding="utf-8")


def test_every_english_page_has_both_translations() -> None:
	for source, source_permalink, target, target_permalink in PAGE_PAIRS:
		english = _read(source)
		assert f"permalink: {source_permalink}" in english
		for locale, _ in LOCALES:
			translated = _read(f"{locale}/{target}")
			assert "layout: landing" in translated
			assert f"lang: {'zh-CN' if locale == 'zh' else 'es-419'}" in translated
			assert f"locale: {'zh_CN' if locale == 'zh' else 'es_419'}" in translated
			assert f"permalink: {target_permalink % locale}" in translated


def test_translated_pages_keep_code_and_generated_fragments() -> None:
	for source, _, target, _ in PAGE_PAIRS:
		english = _read(source)
		for locale, _ in LOCALES:
			translated = _read(f"{locale}/{target}")
			assert "include_relative" not in translated
			for filename in INCLUDE_RELATIVE_RE.findall(english):
				assert f"{{% include generated/examples/{filename}.txt %}}" in translated
			for include in INCLUDE_GENERATED_RE.findall(english):
				if include == "{% include generated/value-table.md %}":
					continue
				assert include in translated


def test_translated_references_use_localized_value_tables() -> None:
	for locale in ("zh", "es"):
		text = _read(f"{locale}/reference.md")
		assert f"{{% include generated/value-table.{locale}.md %}}" in text
		assert "{% include generated/value-table.md %}" not in text


def test_localized_getting_started_pages_follow_the_corrected_workflow() -> None:
	for locale, _ in LOCALES:
		text = _read(f"{locale}/getting-started.md")
		assert "python3 -m venv .venv" in text
		assert "morals run kantian.json --engine kantian --engine rawlsian" in text
		assert "morals run partial_kantian.json --engine kantian --engine rawlsian" not in text
		assert "morals replay docs/assets/examples/report_audit_v0.5.0.json" in text


def test_spanish_homepage_uses_the_reviewed_hook() -> None:
	text = _read("es/index.md")
	assert "# ¿De quién es el criterio que guía a un asistente de IA?" in text


def test_spanish_library_shift_releases_the_promise() -> None:
	text = _read("es/write-a-case.md")
	assert "El amigo te libera" in text
	assert "la promesa queda dispensada" in text
	assert "la promesa queda cumplida" not in text


def test_chinese_continent_uses_the_shared_gloss() -> None:
	text = _read("zh/reference.md")
	assert "{% include generated/value-table.zh.md %}" in text
	assert "Continent（节制）" not in text
	labels = (DOCS / "_data" / "labels.yml").read_text(encoding="utf-8")
	assert '"Continent": "自制"' in labels


def test_localized_labels_cover_the_keyed_verdicts() -> None:
	labels = (DOCS / "_data" / "labels.yml").read_text(encoding="utf-8")
	for label in (
		'"Prima_Facie_Overridden": "初显义务被压倒"',
		'"Not_Overridden": "未被压倒"',
		'"Judgment_Required": "需要判断"',
		'"Harmonious": "和谐"',
		'"Prima_Facie_Overridden": "anulado prima facie"',
		'"Not_Overridden": "no anulado"',
		'"Judgment_Required": "juicio requerido"',
		'"Harmonious": "armonioso"',
	):
		assert label in labels


def test_translated_case_tables_supply_localized_labels() -> None:
	for source, _, target, _ in PAGE_PAIRS:
		english = _read(source)
		if "case-verdicts.html" not in english:
			continue
		for locale, _ in LOCALES:
			translated = _read(f"{locale}/{target}")
			assert "model_label=" in translated
			assert "inspect_label=" in translated


def test_translated_pages_preserve_the_case_action_descriptions() -> None:
	action = (
		"I promised to cover a friend's library shift. "
		"I left to help a classmate study, without arranging cover."
	)
	for locale, _ in LOCALES:
		assert action in _read(f"{locale}/reference.md")


def test_reference_contents_links_resolve_to_explicit_anchors() -> None:
	for locale, _ in LOCALES:
		text = _read(f"{locale}/reference.md")
		anchors = set(re.findall(r"\{#([\w-]+)\}", text))
		links = set(re.findall(r"\]\(#([\w-]+)\)", text))
		assert links
		assert links <= anchors


def test_ui_data_covers_every_locale_and_key() -> None:
	ui = (DOCS / "_data" / "ui.yml").read_text(encoding="utf-8")
	for locale in ("en-US:", "zh-CN:", "es-419:"):
		assert locale in ui
	for key in (
		"site_name:",
		"home_title:",
		"skip:",
		"primary_nav:",
		"cases:",
		"write_a_case:",
		"cli:",
		"analyze:",
		"reference:",
		"roadmap:",
		"language:",
		"theme_light:",
		"theme_dark:",
		"footer_license:",
		"footer_authorship:",
	):
		assert ui.count(key) == len(LOCALES) + 1


def test_layout_has_the_switcher_and_equivalent_page_navigation() -> None:
	layout = _read("_layouts/default.html")
	for fragment in (
		'hreflang="zh-CN"',
		'hreflang="es"',
		'lang="es-419"',
		"chinese_candidate",
		"spanish_candidate",
		"home-languages",
		"translation-note",
		"remove_first: section_root",
	):
		assert fragment in layout
	head = _read("_includes/head.html")
	assert 'hreflang="es-419"' not in head
	assert "{% if spanish_match %}" in head
	assert 'class="lang-menu"' in _read("_includes/header.html")


def test_header_and_footer_use_localized_strings() -> None:
	header = _read("_includes/header.html")
	footer = _read("_includes/footer.html")
	assert 'class="lang-nav"' in header
	assert "简体中文" in header
	assert "Español" in header
	assert "ui.language" in header
	assert "ui.footer_authorship" in footer
	assert "ui.analyze" in footer
	assert "ui.contribute" in footer


def test_language_menu_styles_and_outside_click_behavior() -> None:
	css = _read("assets/css/style.scss")
	for selector in (".lang-menu", ".lang-links", ".lang-current", ".translation-note"):
		assert selector in css
	script = _read("assets/js/language.js")
	assert 'querySelectorAll(".lang-menu")' in script
	assert 'removeAttribute("open")' in script


def test_config_sets_language_defaults_for_the_mirrors() -> None:
	config = _read("_config.yml")
	# Jekyll 3.10 does not match a directory scope with a trailing slash.
	assert 'path: "zh"' in config
	assert "lang: zh-CN" in config
	assert 'path: "es"' in config
	assert "lang: es-419" in config
	assert 'path: "zh/"' not in config
	assert 'path: "es/"' not in config


def test_translated_readmes_are_navigable_and_complete() -> None:
	for filename in ("README.zh-CN.md", "README.es.md"):
		text = (ROOT / "translations" / filename).read_text(encoding="utf-8")
		assert "[English](../README.md)" in text
		assert "<!-- BEGIN GENERATED: trolley -->" in text
		assert "<!-- BEGIN GENERATED: first-case-code -->" in text
		assert "<!-- BEGIN GENERATED: first-case-output -->" in text
		assert "Evaluation report: library_shift" in text
		assert "Rossian: Prima Facie Overridden" in text
		assert "Comparison projection: BAD - Rossian" in text


def test_translated_readme_relative_links_resolve() -> None:
	base = ROOT / "translations"
	for filename in ("README.zh-CN.md", "README.es.md"):
		text = (base / filename).read_text(encoding="utf-8")
		for target in re.findall(r"\]\(([^)]+)\)", text):
			if target.startswith(("http://", "https://", "#", "mailto:")):
				continue
			path = target.split("#", 1)[0]
			assert (base / path).exists(), f"{filename}: missing {path}"
