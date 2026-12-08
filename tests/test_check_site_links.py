# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Unit checks for the assembled-site internal-link verifier."""

from pathlib import Path

from scripts.check_site_links import check_site_links


def _write(path: Path, text: str) -> None:
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_text(text, encoding="utf-8")


def test_existing_links_pass_and_external_links_are_ignored(tmp_path: Path) -> None:
	_write(
		tmp_path / "index.html",
		'<a href="/ok/">ok</a>'
		'<a href="https://github.com/mthomason/ObjectiveMorality">repo</a>'
		'<a href="mailto:someone@example.test">mail</a>',
	)
	_write(tmp_path / "ok" / "index.html", "<p>ok</p>")
	assert check_site_links(tmp_path) == []


def test_a_broken_internal_link_is_reported(tmp_path: Path) -> None:
	_write(tmp_path / "index.html", '<a href="/missing/">missing</a>')
	problems = check_site_links(tmp_path)
	assert len(problems) == 1
	assert "broken link: /missing/" in problems[0]


def test_fragments_are_checked_against_the_target_page(tmp_path: Path) -> None:
	_write(tmp_path / "index.html", '<a href="/ok/#present">ok</a><a href="/ok/#absent">no</a>')
	_write(tmp_path / "ok" / "index.html", '<h2 id="present">here</h2>')
	problems = check_site_links(tmp_path)
	assert len(problems) == 1
	assert "missing fragment: /ok/#absent" in problems[0]


def test_a_same_page_fragment_is_checked(tmp_path: Path) -> None:
	_write(
		tmp_path / "index.html", '<h1 id="top">t</h1><a href="#top">ok</a><a href="#nope">no</a>'
	)
	problems = check_site_links(tmp_path)
	assert len(problems) == 1
	assert "missing fragment: #nope" in problems[0]


def test_srcset_images_are_checked(tmp_path: Path) -> None:
	_write(tmp_path / "index.html", '<img srcset="/img/missing.png 1x">')
	problems = check_site_links(tmp_path)
	assert len(problems) == 1
	assert "broken link: /img/missing.png" in problems[0]


def test_archived_navigation_must_stay_inside_the_version(tmp_path: Path) -> None:
	_write(
		tmp_path / "0.6" / "index.html",
		'<nav class="site-nav"><a href="/0.5/">wrong version</a></nav>',
	)
	_write(tmp_path / "0.5" / "index.html", "<p>archive</p>")
	problems = check_site_links(tmp_path)
	assert any("site navigation link escapes /0.6: /0.5/" in problem for problem in problems)


def test_version_scoped_navigation_passes(tmp_path: Path) -> None:
	_write(
		tmp_path / "0.6" / "index.html",
		'<nav class="site-nav"><a href="/0.6/cases/">cases</a></nav>',
	)
	_write(tmp_path / "0.6" / "cases" / "index.html", "<p>cases</p>")
	assert check_site_links(tmp_path) == []


def test_manifest_targets_are_checked(tmp_path: Path) -> None:
	_write(tmp_path / "index.html", "<p>home</p>")
	_write(tmp_path / "0.6" / "index.html", "<p>archive</p>")
	_write(
		tmp_path / "0.6" / "site.webmanifest",
		'{"start_url": "/0.6/", "scope": "/0.6/", "icons": [{"src": "/0.6/assets/missing.svg"}]}',
	)
	problems = check_site_links(tmp_path)
	assert len(problems) == 1
	assert "broken manifest target: /0.6/assets/missing.svg" in problems[0]


def test_content_links_must_stay_inside_a_version(tmp_path: Path) -> None:
	_write(tmp_path / "0.6" / "index.html", '<a href="/guides/">root guide</a>')
	_write(tmp_path / "guides" / "index.html", "<p>root guide</p>")
	problems = check_site_links(tmp_path)
	assert any("content link escapes /0.6: /guides/" in problem for problem in problems)


def test_root_relative_assets_must_stay_inside_a_version(tmp_path: Path) -> None:
	_write(tmp_path / "0.6" / "index.html", '<img src="/assets/logo.png" alt="logo">')
	_write(tmp_path / "assets" / "logo.png", "png")
	problems = check_site_links(tmp_path)
	assert any("content link escapes /0.6: /assets/logo.png" in problem for problem in problems)


def test_deliberate_cross_version_links_are_allowed(tmp_path: Path) -> None:
	_write(
		tmp_path / "0.6" / "index.html",
		'<link rel="canonical" href="https://om.everydayapps.com/">'
		'<link rel="alternate" hreflang="en" href="https://om.everydayapps.com/">'
		'<div class="version-notice"><p>Archived <a href="/zh/">latest</a></p></div>'
		'<div class="version-links"><a href="/0.5/">0.5</a></div>',
	)
	_write(tmp_path / "index.html", "<p>root</p>")
	_write(tmp_path / "zh" / "index.html", "<p>zh</p>")
	_write(tmp_path / "0.5" / "index.html", "<p>0.5</p>")
	assert check_site_links(tmp_path) == []


def test_a_synthetic_future_version_is_contained(tmp_path: Path) -> None:
	_write(
		tmp_path / "0.7" / "index.html",
		'<nav class="site-nav"><a href="/0.6/">wrong version</a></nav>',
	)
	_write(tmp_path / "0.6" / "index.html", "<p>archive</p>")
	problems = check_site_links(tmp_path, prefixes=("/0.7", "/0.6", "/0.5", "/dev"))
	assert any("site navigation link escapes /0.7: /0.6/" in problem for problem in problems)
