# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Unit checks for the versioned documentation builder."""

import json
from pathlib import Path

import pytest

from scripts import build_versioned_docs as builder


def test_manifest_is_an_explicit_release_allowlist() -> None:
	refs = {version.ref for version in builder.VERSIONS}
	assert refs == {"main", "v0.5.0", "v0.6.0"}
	for version in builder.VERSIONS:
		assert not version.ref.startswith(("publish-workflow", "milestone"))
	keys = [version.key for version in builder.VERSIONS]
	assert len(keys) == len(set(keys))
	root = builder.VERSIONS[0]
	assert root.path == ""
	assert root.ref == "v0.6.0"


def test_duplicate_archive_is_noindexed_by_canonical_policy() -> None:
	archived = {version.path: version for version in builder.VERSIONS if version.archived}
	assert archived["/0.6"].canonical_root is True
	assert archived["/0.5"].canonical_root is False


def test_development_build_is_noindex_and_analytics_free() -> None:
	development = next(version for version in builder.VERSIONS if version.unreleased)
	assert development.noindex is True
	assert development.disable_analytics is True
	assert development.path == "/dev"


def test_archived_overlay_sets_baseurl_menu_and_exclusions() -> None:
	version = next(version for version in builder.VERSIONS if version.path == "/0.6")
	text = builder.overlay_yaml(version, builder.VERSIONS)
	assert 'baseurl: "/0.6"' in text
	assert 'canonical_version_path: "/0.6"' in text
	assert '  - "superpowers"' in text
	assert '  - "404.html"' in text
	assert "versions_menu:" in text
	assert text.count("  - label:") == len(builder.VERSIONS)
	assert text.count("    path:") == len(builder.VERSIONS)


def test_root_overlay_keeps_the_base_config_exclusions() -> None:
	text = builder.overlay_yaml(builder.VERSIONS[0], builder.VERSIONS)
	assert "exclude:" not in text
	assert "noindex" not in text
	assert "canonical_version_path" not in text


def test_research_link_rewrite_is_idempotent(tmp_path: Path) -> None:
	page = tmp_path / "research" / "page.md"
	page.parent.mkdir()
	page.write_text("[b](/research/bibliography/)\n", encoding="utf-8")
	assert builder.rewrite_research_links(tmp_path) == 1
	assert page.read_text(encoding="utf-8") == (
		'[b]({{ "/research/bibliography/" | relative_url }})\n'
	)
	assert builder.rewrite_research_links(tmp_path) == 0


def test_page_urls_are_read_from_front_matter(tmp_path: Path) -> None:
	(tmp_path / "a.md").write_text("---\npermalink: /a/\n---\n", encoding="utf-8")
	zh = tmp_path / "zh"
	zh.mkdir()
	(zh / "a.md").write_text("---\npermalink: /zh/a/\n---\n", encoding="utf-8")
	assert builder.discover_page_urls(tmp_path) == ["/a/", "/zh/a/"]


def test_vendored_markdown_is_ignored(tmp_path: Path) -> None:
	(tmp_path / "a.md").write_text("---\npermalink: /a/\n---\n", encoding="utf-8")
	vendor = tmp_path / "vendor" / "bundle" / "gem"
	vendor.mkdir(parents=True)
	(vendor / "README.md").write_text("no front matter\n", encoding="utf-8")
	assert builder.discover_page_urls(tmp_path) == ["/a/"]


def test_version_page_map_is_written_for_the_selector(tmp_path: Path) -> None:
	builder.write_version_pages(tmp_path, {"/0.5": ["/"], "": ["/", "/cases/"]})
	data = json.loads((tmp_path / "_data" / "version_pages.json").read_text(encoding="utf-8"))
	assert data == {"/0.5": ["/"], "": ["/", "/cases/"]}


def test_publication_overlay_replaces_status_prose(tmp_path: Path) -> None:
	entries = builder.PUBLICATION_OVERLAYS["v0.6.0"]
	by_file: dict[str, list[tuple[str, str]]] = {}
	for relative_path, old, new in entries:
		by_file.setdefault(relative_path, []).append((old, new))
	for relative_path, pairs in by_file.items():
		path = tmp_path / relative_path
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_text("\n\n".join(old for old, _ in pairs), encoding="utf-8")
	builder.apply_publication_overlay(tmp_path, "v0.6.0")
	for relative_path, pairs in by_file.items():
		text = (tmp_path / relative_path).read_text(encoding="utf-8")
		for old, new in pairs:
			assert old not in text
			assert new in text


def test_publication_overlay_fails_loudly_when_the_tag_changes(tmp_path: Path) -> None:
	(tmp_path / "0.6-acceptance.md").write_text("changed text", encoding="utf-8")
	with pytest.raises(RuntimeError):
		builder.apply_publication_overlay(tmp_path, "v0.6.0")


def test_sitemap_excludes_development_and_duplicate_archive(tmp_path: Path) -> None:
	pages = {
		"": ["/", "/cases/"],
		"/dev": ["/"],
		"/0.6": ["/"],
		"/0.5": ["/", "/cases/"],
	}
	builder.write_sitemap(tmp_path, "https://example.test", builder.VERSIONS, pages)
	text = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
	assert "https://example.test/" in text
	assert "https://example.test/0.5/cases/" in text
	assert "/dev/" not in text
	assert "/0.6/" not in text


def test_robots_allows_crawlers_and_points_at_the_sitemap(tmp_path: Path) -> None:
	builder.write_robots(tmp_path, "https://example.test")
	text = (tmp_path / "robots.txt").read_text(encoding="utf-8")
	assert "Disallow" not in text
	assert "Allow: /" in text
	assert "Sitemap: https://example.test/sitemap.xml" in text
