# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Regression checks for the injected documentation version chrome."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "docs" / "_plugins" / "version_chrome.rb"


def test_version_menu_resets_content_disclosure_layout() -> None:
	"""The version menu must not inherit the content-details card styling."""
	text = PLUGIN.read_text(encoding="utf-8")
	assert ".version-menu{position:relative;margin:0;padding:0;border:0" in text
	assert "border-radius:0;background:transparent}" in text
	assert ".version-menu[open]>summary{margin-bottom:0}" in text


def test_version_selector_is_injected_in_the_footer_not_the_header() -> None:
	"""Version selection stays at the bottom of the page."""
	text = PLUGIN.read_text(encoding="utf-8")
	assert "next unless page.output.include?('<p class=\"footer-meta\">')" in text
	assert "output.sub('<p class=\"footer-meta\">')" in text
	assert "output.sub('<nav class=\"lang-nav\"')" not in text


def test_version_menu_is_styled_as_a_footer_link() -> None:
	"""The footer menu does not look like a header control."""
	text = PLUGIN.read_text(encoding="utf-8")
	assert ".version-nav{display:block;flex-basis:100%;margin:0}" in text
	assert ".version-menu summary{list-style:none;cursor:pointer;display:inline-flex" in text
	assert "flex-wrap:wrap;align-items:center" in text
	assert "border:0;background:transparent;color:var(--ink-muted)" in text
	assert "bottom:calc(100% + 6px)" in text


def test_versioned_header_stacks_before_it_squeezes() -> None:
	"""The desktop header must not squeeze the brand between 901 and 1199 px."""
	text = PLUGIN.read_text(encoding="utf-8")
	assert "@media (min-width: 901px) and (max-width: 1199px)" in text
	assert ".site-nav{order:3;width:100%;margin-left:-.7rem;overflow-x:auto}" in text


def test_version_chrome_preserves_links_and_leaves_analytics_alone() -> None:
	"""The layout correction preserves the injected controls and metadata."""
	text = PLUGIN.read_text(encoding="utf-8")
	assert '<span class="version-label">' in text
	assert "href = escape(target_for(site, path, page_url))" in text
	assert 'class="version-notice"' in text
	assert "google_analytics" not in text
