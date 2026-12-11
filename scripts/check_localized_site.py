# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Check the rendered locale of every public documentation page.

Run this after the production Pages build. Pages are discovered from the
Markdown sources' front matter, so a newly added page cannot silently escape
verification. The checks inspect the generated HTML, not the Liquid source:
HTML language, selected menu item, localized header, self-canonical URL,
reciprocal language alternates for actual equivalent pages, Open Graph/X text,
and JSON-LD.
"""

import argparse
import html
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Iterable, Optional

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DEFAULT_SITE = DOCS / "_site"

# Native name, menu lang, and the SEO hreflang code. HTML and internal
# localization keep es-419; Google Search expects es in hreflang annotations.
LANGUAGES: Final[dict[str, tuple[str, str, str]]] = {
	"en-US": ("English", "en", "en"),
	"zh-CN": ("简体中文", "zh-CN", "zh-CN"),
	"es-419": ("Español", "es-419", "es"),
}
LANGUAGE_HOME: Final[dict[str, str]] = {
	"en-US": "/",
	"zh-CN": "/zh/",
	"es-419": "/es/",
}


@dataclass(frozen=True)
class PageSource:
	"""The public URL and front matter for one localized page."""

	url: str
	base_url: str
	lang: str
	title: str
	description: str
	path: Path
	untranslated: bool = False


def _unescape(value: Optional[str]) -> Optional[str]:
	return html.unescape(value) if value is not None else None


def _first(pattern: str, text: str, flags: int = 0) -> Optional[str]:
	match = re.search(pattern, text, flags)
	return _unescape(match.group(1)) if match else None


def _all(pattern: str, text: str, flags: int = 0) -> list[tuple[str, ...]]:
	return [
		tuple(_unescape(group) or "" for group in match.groups())
		for match in re.finditer(pattern, text, flags)
	]


def _normalize_text(value: Optional[str]) -> str:
	"""Normalize typographic quotes and whitespace before comparing text."""
	text = html.unescape(value or "").replace("’", "'").replace("‘", "'")
	text = text.replace("“", '"').replace("”", '"')
	return " ".join(text.split())


def _parse_scalar(value: str) -> str:
	value = value.strip()
	if value.startswith('"') and value.endswith('"'):
		parsed = json.loads(value)
		return parsed if isinstance(parsed, str) else value
	return value


def read_front_matter(path: Path) -> dict[str, str]:
	"""Read the simple scalar front matter used by the docs pages."""
	text = path.read_text(encoding="utf-8")
	if not text.startswith("---\n"):
		raise ValueError(f"Missing front matter: {path}")
	end = text.find("\n---\n", 4)
	if end == -1:
		raise ValueError(f"Unterminated front matter: {path}")
	data: dict[str, str] = {}
	for line in text[4:end].splitlines():
		if not line or line.startswith((" ", "#")) or ":" not in line:
			continue
		key, _, value = line.partition(":")
		data[key.strip()] = _parse_scalar(value)
	return data


def read_ui(docs: Path = DOCS) -> dict[str, dict[str, str]]:
	"""Read the flat locale->key->string ui.yml file."""
	text = (docs / "_data" / "ui.yml").read_text(encoding="utf-8")
	ui: dict[str, dict[str, str]] = {}
	locale: Optional[str] = None
	for raw in text.splitlines():
		if not raw or raw.lstrip().startswith("#"):
			continue
		if not raw.startswith(" ") and raw.endswith(":"):
			locale = raw[:-1]
			ui[locale] = {}
			continue
		if locale and raw.startswith("  ") and not raw.startswith("    "):
			key, sep, value = raw.strip().partition(":")
			if sep:
				ui[locale][key] = _parse_scalar(value)
	return ui


def read_site_url(docs: Path = DOCS) -> str:
	"""Read the absolute site URL from the Jekyll config."""
	text = (docs / "_config.yml").read_text(encoding="utf-8")
	match = re.search(r'^url:\s*"([^"]+)"', text, re.MULTILINE)
	if not match:
		raise ValueError(f"No url found in {docs / '_config.yml'}")
	return match.group(1).rstrip("/")


def _base_url(url: str, lang: str) -> str:
	"""Strip a language prefix to find the page's language-neutral path."""
	if lang == "zh-CN":
		if not url.startswith("/zh/"):
			raise ValueError(f"zh-CN page has a non-zh permalink: {url}")
		return url[3:] or "/"
	if lang == "es-419":
		if not url.startswith("/es/"):
			raise ValueError(f"es-419 page has a non-es permalink: {url}")
		return url[3:] or "/"
	return url


def discover_pages(docs: Path = DOCS) -> dict[str, dict[str, PageSource]]:
	"""Discover every public docs page from its source front matter.

	The key is the language-neutral path. A new English page, a new
	translation, or a new guide is picked up automatically.
	"""
	pages: dict[str, dict[str, PageSource]] = {}
	for path in sorted(docs.rglob("*.md")):
		parts = path.relative_to(docs).parts
		if any(part in {"superpowers", "_includes", "_site", "vendor"} for part in parts):
			continue
		meta = read_front_matter(path)
		url = meta.get("permalink")
		if not url:
			raise ValueError(f"Public docs page has no permalink: {path}")
		lang = meta.get("lang", "en-US")
		if lang not in LANGUAGES:
			raise ValueError(f"Unknown language {lang!r} on {path}")
		base = _base_url(url, lang)
		if base in pages and lang in pages[base]:
			raise ValueError(f"Duplicate {lang} page for {base}")
		pages.setdefault(base, {})[lang] = PageSource(
			url=url,
			base_url=base,
			lang=lang,
			title=meta.get("title", ""),
			description=meta.get("description", ""),
			path=path,
			untranslated=meta.get("untranslated", "").strip().lower() == "true",
		)
	return pages


def untranslated_problems(pages: dict[str, dict[str, PageSource]]) -> list[str]:
	"""Enforce the explicit convention for intentionally English-only pages.

	A page that has no Chinese or Spanish counterpart yet must say so with
	``untranslated: true`` in its front matter. This keeps a missing translation
	a deliberate, declared choice instead of a silent gap, without weakening the
	rendered-page checks: an untranslated page is still verified as an English
	page with homepage language fallbacks. The flag is truthful only while the
	page really has no translation, and it is never valid on a translated page.
	"""
	problems: list[str] = []
	for group in pages.values():
		english = group.get("en-US")
		translations = sorted(locale for locale in group if locale != "en-US")
		for locale, page in group.items():
			if locale != "en-US" and page.untranslated:
				problems.append(
					f"{page.url} [{locale}]: untranslated is only valid on the English page"
				)
		if english is None:
			for locale, page in group.items():
				problems.append(f"{page.url} [{locale}]: no English page for this URL")
			continue
		if english.untranslated:
			if translations:
				problems.append(
					f"{english.url} [en-US]: marked untranslated but translations exist: {translations}"
				)
			continue
		missing = [locale for locale in ("zh-CN", "es-419") if locale not in group]
		if missing:
			problems.append(
				f"{english.url} [en-US]: missing translation(s) {missing}; "
				"add the translation or mark the page 'untranslated: true'"
			)
	return problems


def output_path(site: Path, url: str) -> Path:
	"""Map a clean URL to its generated HTML file."""
	path = site / url.strip("/")
	return path / "index.html" if url.endswith("/") else path


def expected_title(page: PageSource, ui: dict[str, dict[str, str]]) -> str:
	"""Return the browser title, including the localized site name once."""
	if page.base_url == "/":
		return page.title
	return f"{page.title} | {ui[page.lang]['site_name']}"


def expected_alternates(
	group: dict[str, PageSource], site_url: str, canonical_baseurl: str
) -> dict[str, str]:
	"""Return hreflang entries for pages that actually exist.

	The language homepage fallback used by the navigation is deliberately not
	included: it is not an equivalent translation. ``canonical_baseurl`` is the
	prefix the canonical copy lives under, which lets an identical archived
	copy point at the stable root.
	"""
	alternates = {
		LANGUAGES[locale][2]: site_url + canonical_baseurl + page.url
		for locale, page in group.items()
	}
	if "en-US" in group:
		alternates["x-default"] = site_url + canonical_baseurl + group["en-US"].url
	return alternates


def check_page(
	site: Path,
	page: PageSource,
	group: dict[str, PageSource],
	ui: dict[str, dict[str, str]],
	site_url: str,
	baseurl: str,
	canonical_baseurl: str,
	expect_version_menu: bool,
	expect_noindex: bool,
	expect_no_analytics: bool,
) -> list[str]:
	"""Return every rendered-page problem for one page."""
	problems: list[str] = []
	locale = page.lang
	native_name, menu_lang, seo_lang = LANGUAGES[locale]
	tag = f"{page.url} [{locale}]"
	path = output_path(site, page.url)
	if not path.is_file():
		return [f"{tag}: missing built page {path}"]
	raw = path.read_text(encoding="utf-8")
	expected_locale = locale.replace("-", "_")
	expected_browser_title = expected_title(page, ui)
	expected_description = page.description
	expected_canonical = site_url + canonical_baseurl + page.url
	nav_prefix = baseurl + LANGUAGE_HOME[locale].rstrip("/")

	def check(condition: bool, message: str) -> None:
		if not condition:
			problems.append(f"{tag}: {message}")

	check(_first(r'<html lang="([^"]+)"', raw) == locale, "wrong html lang")
	check(
		_first(r'<meta name="content-language" content="([^"]+)"', raw) == locale,
		"wrong content-language",
	)
	check(
		_first(r'<meta property="og:locale" content="([^"]+)"', raw) == expected_locale,
		"wrong og:locale",
	)
	check(_first(r"<title>(.*?)</title>", raw, re.DOTALL) == expected_browser_title, "wrong title")
	check(
		_first(r'<span class="site-title">(.*?)</span>', raw, re.DOTALL) == ui[locale]["site_name"],
		"wrong visible site name",
	)
	check(
		_first(r'<span class="project-tagline">(.*?)</span>', raw, re.DOTALL)
		== ui[locale]["tagline"],
		"wrong visible tagline",
	)
	check(
		_first(r'<span class="lang-current">(.*?)</span>', raw, re.DOTALL) == native_name,
		"wrong selected language label",
	)

	current = _all(
		r'<span aria-current="page" lang="([^"]+)"(?: hreflang="([^"]+)")?>([^<]+)</span>',
		raw,
		re.DOTALL,
	)
	check(bool(current), "no selected language item")
	check(
		all(
			item[0] == menu_lang and item[1] == seo_lang and item[2] == native_name
			for item in current
		),
		"selected language mismatch",
	)

	nav = _first(r'<nav class="site-nav"[^>]*>(.*?)</nav>', raw, re.DOTALL) or ""
	for key, path_part in (
		("cases", "/cases/"),
		("write_a_case", "/write-a-case/"),
		("cli", "/guides/cli/"),
		("reference", "/reference/"),
		("roadmap", "/roadmap/"),
		("research", "/research/"),
	):
		label = ui[locale].get(key)
		if label is None:
			# Older archives predate a nav item; only check what they render.
			continue
		check(f'href="{nav_prefix}{path_part}"' in nav, f"header missing {key} link")
		check(f">{label}</a>" in nav, f"header missing localized {key} label")

	check(
		_first(r'<link rel="canonical" href="([^"]+)"', raw) == expected_canonical,
		"canonical is not self-referential",
	)

	alternates = {
		lang: href
		for lang, href in _all(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', raw)
	}
	expected = expected_alternates(group, site_url, canonical_baseurl)
	check(alternates == expected, f"wrong hreflang map: {alternates!r}")

	if expect_version_menu:
		check('class="version-menu"' in raw, "missing version selector")
	if expect_noindex:
		robots = _first(r'<meta name="robots" content="([^"]*)"', raw) or ""
		check("noindex" in robots and "follow" in robots, "missing noindex,follow robots meta")
	if expect_no_analytics:
		for marker in (
			"googletagmanager",
			"gtag(",
			"G-3CN00BD8NY",
			"analytics-consent",
			"assets/js/consent.js",
			"data-cookie-settings",
		):
			check(marker not in raw, f"development page contains analytics marker {marker}")

	check(
		_first(r'<meta property="og:title" content="([^"]*)"', raw) == page.title,
		"wrong og:title",
	)
	check(
		_first(r'<meta property="twitter:title" content="([^"]*)"', raw) == page.title,
		"wrong twitter:title",
	)
	check(
		_normalize_text(_first(r'<meta property="og:description" content="([^"]*)"', raw))
		== _normalize_text(expected_description),
		"wrong og:description",
	)
	check(
		_normalize_text(_first(r'<meta name="twitter:description" content="([^"]*)"', raw))
		== _normalize_text(expected_description),
		"wrong twitter:description",
	)
	check(
		_first(r'<meta property="og:url" content="([^"]*)"', raw) == expected_canonical,
		"wrong og:url",
	)

	json_ld_raw = _first(
		r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
		raw,
		re.DOTALL,
	)
	if json_ld_raw is None:
		problems.append(f"{tag}: missing JSON-LD")
	else:
		try:
			json_ld = json.loads(json_ld_raw)
		except json.JSONDecodeError as error:
			problems.append(f"{tag}: invalid JSON-LD: {error}")
		else:
			check(json_ld.get("inLanguage") == locale, "wrong JSON-LD inLanguage")
			check(json_ld.get("headline") == page.title, "wrong JSON-LD headline")
			check(
				_normalize_text(json_ld.get("description"))
				== _normalize_text(expected_description),
				"wrong JSON-LD description",
			)
			check(json_ld.get("url") == expected_canonical, "wrong JSON-LD url")

	lang_links = _first(r'<div class="lang-links">(.*?)</div>', raw, re.DOTALL) or ""
	anchor_tags = re.findall(r"<a\b[^>]*>.*?</a>", lang_links, re.DOTALL)
	anchors_by_href = {_first(r'href="([^"]+)"', anchor): anchor for anchor in anchor_tags}
	for other_locale, (_, _, other_hreflang) in LANGUAGES.items():
		if other_locale == locale:
			continue
		if other_locale in group:
			href = baseurl + group[other_locale].url
			anchor = anchors_by_href.get(href)
			check(anchor is not None, f"language menu missing {other_locale} equivalent")
			check(
				anchor is not None and f'hreflang="{other_hreflang}"' in anchor,
				f"language menu missing {other_hreflang} hreflang",
			)
		else:
			fallback = baseurl + LANGUAGE_HOME[other_locale]
			anchor = anchors_by_href.get(fallback)
			check(anchor is not None, f"language menu missing {other_locale} fallback")
			check(
				anchor is not None and "hreflang=" not in anchor,
				f"language menu advertises a fallback as {other_locale}",
			)
	return problems


def check_site(
	site: Path,
	docs: Path = DOCS,
	baseurl: str = "",
	canonical_baseurl: Optional[str] = None,
	expect_version_menu: bool = False,
	expect_noindex: bool = False,
	expect_no_analytics: bool = False,
) -> list[str]:
	"""Check every discovered public page and return all problems."""
	ui = read_ui(docs)
	site_url = read_site_url(docs)
	pages = discover_pages(docs)
	canonical_prefix = baseurl if canonical_baseurl is None else canonical_baseurl
	problems = untranslated_problems(pages)
	for group in pages.values():
		for page in group.values():
			problems.extend(
				check_page(
					site,
					page,
					group,
					ui,
					site_url,
					baseurl,
					canonical_prefix,
					expect_version_menu,
					expect_noindex,
					expect_no_analytics,
				)
			)
	return problems


def _markdown_cell(value: Optional[str]) -> str:
	"""Escape a value for a Markdown table cell."""
	return (value or "").replace("|", "\\|")


def guide_table(site: Path, docs: Path = DOCS) -> str:
	"""Render the student-guide handoff table from the built pages."""
	groups = discover_pages(docs)
	group = groups.get("/write-a-case/")
	if group is None:
		raise ValueError("No student guide found at /write-a-case/")
	rows = [
		"| URL | HTML language | Browser title | Visible tagline | Selected language | Switch destinations |",
		"| --- | --- | --- | --- | --- | --- |",
	]
	for locale in ("en-US", "zh-CN", "es-419"):
		page = group.get(locale)
		if page is None:
			continue
		raw = output_path(site, page.url).read_text(encoding="utf-8")
		destinations = "<br>".join(
			f"{LANGUAGES[other][0]}: `{other_page.url}`"
			for other in ("en-US", "zh-CN", "es-419")
			if (other_page := group.get(other)) is not None
		)
		rows.append(
			"| `{}` | `{}` | {} | {} | {} | {} |".format(
				page.url,
				_first(r'<html lang="([^"]+)"', raw),
				_markdown_cell(_first(r"<title>(.*?)</title>", raw, re.DOTALL)),
				_markdown_cell(
					_first(r'<span class="project-tagline">(.*?)</span>', raw, re.DOTALL)
				),
				LANGUAGES[locale][0],
				destinations,
			)
		)
	return "\n".join(rows)


def main(argv: Optional[Iterable[str]] = None) -> int:
	"""Run the rendered-site checks."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("site", nargs="?", default=str(DEFAULT_SITE), help="Built site directory")
	parser.add_argument(
		"--docs", type=Path, default=DOCS, help="Documentation source directory to inspect"
	)
	parser.add_argument("--baseurl", default="", help="URL prefix of this build (for example /0.6)")
	parser.add_argument(
		"--canonical-baseurl",
		default=None,
		help="Prefix canonical URLs use; defaults to --baseurl",
	)
	parser.add_argument(
		"--expect-version-menu",
		action="store_true",
		help="Require the injected documentation version selector",
	)
	parser.add_argument(
		"--expect-noindex",
		action="store_true",
		help="Require a noindex,follow robots meta tag",
	)
	parser.add_argument(
		"--expect-no-analytics",
		action="store_true",
		help="Require that no analytics, consent, or cookie-settings markup is present",
	)
	parser.add_argument("--table", action="store_true", help="Print the student-guide table")
	args = parser.parse_args(list(argv) if argv is not None else None)
	site = Path(args.site)
	if not site.is_dir():
		parser.error(f"Built site directory not found: {site}")
	try:
		pages = discover_pages(args.docs)
		problems = check_site(
			site,
			args.docs,
			args.baseurl,
			args.canonical_baseurl,
			args.expect_version_menu,
			args.expect_noindex,
			args.expect_no_analytics,
		)
	except ValueError as error:
		print(error)
		return 1
	if args.table:
		print(guide_table(site, args.docs))
	if problems:
		for problem in problems:
			print(problem)
		print(f"{len(problems)} rendered localization problem(s).")
		return 1
	print(
		f"Rendered localization checks passed for {sum(len(group) for group in pages.values())} pages."
	)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
