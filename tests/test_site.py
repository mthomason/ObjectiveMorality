# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Homepage, navigation, footer, metadata, and style contract."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def test_homepage_has_two_prominent_next_steps() -> None:
	text = (DOCS / "index.md").read_text(encoding="utf-8")
	assert "Make an ethics case" in text
	assert "Integrate the engine" in text
	assert 'class="next-steps"' in text
	assert 'class="badge-row"' in text


def test_header_links_every_public_section() -> None:
	header = (DOCS / "_includes" / "header.html").read_text(encoding="utf-8")
	layout = (DOCS / "_layouts" / "default.html").read_text(encoding="utf-8")
	for path in (
		"/cases/",
		"/write-a-case/",
		"/guides/cli/",
		"/reference/",
		"/roadmap/",
		"/research/",
	):
		assert path in layout
	for name in (
		"cases_url",
		"write_a_case_url",
		"cli_url",
		"reference_url",
		"roadmap_url",
		"research_url",
	):
		assert name in header


def test_footer_has_license_copyright_and_authorship() -> None:
	footer = (DOCS / "_includes" / "footer.html").read_text(encoding="utf-8")
	ui = (DOCS / "_data" / "ui.yml").read_text(encoding="utf-8")
	for name in (
		"contributing_url",
		"license_url",
		"reference_url",
		"roadmap_url",
		"research_url",
	):
		assert name in footer
	assert "site.copyright" in footer
	assert "ui.footer_authorship" in footer
	assert "written by hand" in ui.lower()
	assert "AI agents" in ui
	assert "public domain" in ui


def test_config_records_copyright_and_excludes_notes() -> None:
	text = (DOCS / "_config.yml").read_text(encoding="utf-8")
	assert "copyright:" in text
	assert "superpowers" in text
	assert "Michael Thomason" in text


def test_head_has_author_metadata() -> None:
	text = (DOCS / "_includes" / "head.html").read_text(encoding="utf-8")
	assert 'name="author"' in text
	assert "Michael Thomason" in text


def test_docs_build_runs_the_rendered_localization_check() -> None:
	workflow = (ROOT / ".github" / "workflows" / "docs-build.yml").read_text(encoding="utf-8")
	assert "python3 scripts/check_localized_site.py docs/_site" in workflow
	assert "actions/jekyll-build-pages@v1" in workflow


def test_styles_for_new_page_elements() -> None:
	text = (DOCS / "assets" / "css" / "style.scss").read_text(encoding="utf-8")
	for selector in (".next-steps", ".badge-row", ".callout", ".toc", ".footer-meta"):
		assert selector in text
