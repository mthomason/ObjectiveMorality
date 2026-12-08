# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Check every internal link in an assembled documentation site.

This runs against the merged staging tree, so it sees the version selector,
navigation, images, stylesheets, downloadable examples, manifests, feed, and
representative deep links exactly as they will be deployed. Internal links are
resolved to files; fragments are checked against the target page's ``id`` or
``name`` attributes.

Version containment goes beyond broken links: every root-relative content link
in an archived or development page must stay inside that version. Deliberate
cross-version links are exempt: the version selector, the status notice's
latest-documentation link, and the canonical/hreflang metadata for a duplicate
archive. Version prefixes come from the authoritative manifest in
``scripts/build_versioned_docs.py``, so a future version is picked up
automatically.

Limitations: HTML ``href``/``src``/``srcset`` only, plus web-manifest targets.
CSS ``url(...)``, JavaScript navigation, Open Graph image content, and external
sites are not followed. Query strings do not affect target existence, and
fragments are checked only in HTML targets.
"""

import argparse
import html
import json
import re
from pathlib import Path
from typing import Iterable, Optional, Sequence
from urllib.parse import unquote, urlsplit

from scripts.build_versioned_docs import VERSIONS

LINK_ATTRIBUTES = re.compile(r'(?:href|src)="([^"]*)"')
SRCSET = re.compile(r'srcset="([^"]*)"')
SITE_NAV = re.compile(r'<nav class="site-nav"[^>]*>(.*?)</nav>', re.DOTALL)
FOOTER_NAV = re.compile(r'<nav class="footer-nav"[^>]*>(.*?)</nav>', re.DOTALL)
LANGUAGE_LINKS = re.compile(r'<div class="lang-links">(.*?)</div>', re.DOTALL)
VERSION_LINKS = re.compile(r'<div class="version-links">(.*?)</div>', re.DOTALL)
VERSION_NOTICE = re.compile(r'<div class="version-notice">(.*?)</div>', re.DOTALL)
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]*)"')
ALTERNATE = re.compile(r'<link rel="alternate"[^>]*href="([^"]*)"[^>]*>')
HREF = re.compile(r'href="([^"]*)"')
SITE_HOST = "om.everydayapps.com"


def version_prefixes() -> tuple[str, ...]:
	"""Return version URL prefixes from the authoritative manifest, longest first."""
	paths = (version.path for version in VERSIONS if version.path)
	return tuple(sorted(paths, key=len, reverse=True))


def _is_external(url: str) -> bool:
	"""Return True for links the checker does not follow."""
	parsed = urlsplit(url)
	if parsed.scheme in {"mailto", "tel", "javascript", "data"}:
		return True
	if url.startswith("//"):
		return True
	if parsed.scheme in {"http", "https"}:
		return parsed.netloc != SITE_HOST
	return False


def _internal_path(url: str) -> Optional[str]:
	"""Return the internal path for a link, or None when it is not internal."""
	if not url or url.startswith("#"):
		return None
	if _is_external(url):
		return None
	parsed = urlsplit(url)
	if parsed.scheme in {"http", "https"}:
		return parsed.path
	return parsed.path


def _links(raw: str) -> list[str]:
	"""Collect href, src, and srcset targets from one rendered page."""
	found = [html.unescape(value) for value in LINK_ATTRIBUTES.findall(raw)]
	for srcset in SRCSET.findall(raw):
		for candidate in srcset.split(","):
			parts = candidate.strip().split()
			if parts:
				found.append(html.unescape(parts[0]))
	return found


def _resolve(site: Path, page: Path, path: str) -> Optional[Path]:
	"""Resolve an internal path to a file inside the staging tree."""
	candidate = site / path.lstrip("/") if path.startswith("/") else page.parent / path
	candidate = candidate.resolve()
	try:
		candidate.relative_to(site.resolve())
	except ValueError:
		return None
	if path.endswith("/") or candidate.is_dir():
		candidate = candidate / "index.html"
	return candidate


def _fragment_exists(target: Path, fragment: str) -> bool:
	"""Return True when the fragment names an id or name in its target."""
	if not fragment:
		return True
	if target.suffix != ".html":
		return True
	raw = target.read_text(encoding="utf-8")
	fragment = unquote(fragment)
	patterns = (f'id="{fragment}"', f"id='{fragment}'", f'name="{fragment}"')
	return any(pattern in raw for pattern in patterns)


def _version_prefix(page: Path, site: Path, prefixes: Sequence[str]) -> str:
	"""Return the version prefix of a page, or "" for the stable root."""
	url = "/" + page.relative_to(site).as_posix()
	for prefix in prefixes:
		if url == prefix or url.startswith(prefix + "/"):
			return prefix
	return ""


def _href_paths(block: str) -> set[str]:
	"""Return internal paths named by hrefs in one HTML block."""
	paths: set[str] = set()
	for href in HREF.findall(block):
		path = _internal_path(html.unescape(href))
		if path is not None:
			paths.add(path)
	return paths


def _allowed_cross_version_paths(raw: str) -> set[str]:
	"""Paths a version page may deliberately link to outside its own version."""
	allowed: set[str] = set()
	for pattern in (VERSION_LINKS, VERSION_NOTICE):
		match = pattern.search(raw)
		if match is not None:
			allowed.update(_href_paths(match.group(1)))
	for href in CANONICAL.findall(raw):
		path = _internal_path(html.unescape(href))
		if path is not None:
			allowed.add(path)
	for href in ALTERNATE.findall(raw):
		path = _internal_path(html.unescape(href))
		if path is not None:
			allowed.add(path)
	return allowed


def _structural_paths(raw: str) -> set[str]:
	"""Paths already governed by the navigation and language checks."""
	paths: set[str] = set()
	for pattern in (SITE_NAV, FOOTER_NAV, LANGUAGE_LINKS):
		match = pattern.search(raw)
		if match is not None:
			paths.update(_href_paths(match.group(1)))
	return paths


def _nav_problems(page: Path, site: Path, raw: str, prefixes: Sequence[str]) -> list[str]:
	"""Require navigation, footer, and language links to stay in-version."""
	prefix = _version_prefix(page, site, prefixes)
	if not prefix:
		return []
	problems: list[str] = []
	blocks = {
		"site navigation": SITE_NAV.search(raw),
		"footer navigation": FOOTER_NAV.search(raw),
		"language menu": LANGUAGE_LINKS.search(raw),
	}
	for label, match in blocks.items():
		if match is None:
			continue
		for href in HREF.findall(match.group(1)):
			href = html.unescape(href)
			if not href.startswith("/") or href.startswith("//"):
				continue
			if not href.startswith(prefix + "/"):
				problems.append(f"{page.relative_to(site)}: {label} link escapes {prefix}: {href}")
	return problems


def _cross_version_problems(page: Path, site: Path, raw: str, prefixes: Sequence[str]) -> list[str]:
	"""Flag content links that leave a version without a deliberate reason."""
	prefix = _version_prefix(page, site, prefixes)
	if not prefix:
		return []
	allowed = _allowed_cross_version_paths(raw) | _structural_paths(raw)
	problems: list[str] = []
	for url in _links(raw):
		path = _internal_path(url)
		if path is None or not path.startswith("/"):
			continue
		if path == prefix or path.startswith(prefix + "/"):
			continue
		if path in allowed:
			continue
		problems.append(f"{page.relative_to(site)}: content link escapes {prefix}: {url}")
	return problems


def _manifest_problems(manifest: Path, site: Path) -> list[str]:
	"""Check the manifest's start URL, scope, and icon files."""
	relative = manifest.relative_to(site)
	try:
		data = json.loads(manifest.read_text(encoding="utf-8"))
	except json.JSONDecodeError as error:
		return [f"{relative}: invalid web manifest: {error}"]
	if not isinstance(data, dict):
		return [f"{relative}: invalid web manifest: expected an object"]
	urls = [data.get("start_url", ""), data.get("scope", "")]
	icons = data.get("icons", [])
	if isinstance(icons, list):
		urls.extend(icon.get("src", "") for icon in icons if isinstance(icon, dict))
	problems: list[str] = []
	for url in urls:
		if not isinstance(url, str) or not url.startswith("/"):
			continue
		target = _resolve(site, manifest, url)
		if target is None or not target.is_file():
			problems.append(f"{relative}: broken manifest target: {url}")
	return problems


def check_site_links(site: Path, prefixes: Optional[Sequence[str]] = None) -> list[str]:
	"""Return every broken or out-of-version internal link."""
	problems: list[str] = []
	version_paths = version_prefixes() if prefixes is None else tuple(prefixes)
	for manifest in sorted(site.rglob("site.webmanifest")):
		problems.extend(_manifest_problems(manifest, site))
	for page in sorted(site.rglob("*.html")):
		raw = page.read_text(encoding="utf-8")
		problems.extend(_nav_problems(page, site, raw, version_paths))
		problems.extend(_cross_version_problems(page, site, raw, version_paths))
		for url in _links(raw):
			parsed = urlsplit(url)
			path = _internal_path(url)
			if path is None:
				if not url.startswith("#"):
					continue
				target = page
			elif path == "":
				target = page
			else:
				resolved = _resolve(site, page, path)
				if resolved is None:
					problems.append(f"{page.relative_to(site)}: link escapes the site: {url}")
					continue
				target = resolved
				if not target.is_file():
					problems.append(f"{page.relative_to(site)}: broken link: {url}")
					continue
			if not _fragment_exists(target, parsed.fragment):
				problems.append(f"{page.relative_to(site)}: missing fragment: {url}")
	return problems


def main(argv: Optional[Iterable[str]] = None) -> int:
	"""Run the internal-link checks against an assembled site."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("site", nargs="?", default="build/pages", help="Assembled site directory")
	args = parser.parse_args(list(argv) if argv is not None else None)
	site = Path(args.site)
	if not site.is_dir():
		parser.error(f"Assembled site directory not found: {site}")
	problems = check_site_links(site)
	if problems:
		for problem in problems:
			print(problem)
		print(f"{len(problems)} internal-link problem(s).")
		return 1
	pages = sum(1 for _ in site.rglob("*.html"))
	print(f"Internal-link checks passed for {pages} pages.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
