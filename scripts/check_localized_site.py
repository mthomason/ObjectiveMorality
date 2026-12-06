# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Check the rendered locale of every translated documentation page.

Run this after the production Pages build. It inspects the generated HTML, not
the Liquid source: the HTML language, selected menu item, localized header,
self-canonical URL, reciprocal language alternates, Open Graph/X text, and
JSON-LD. A working HTTP link is not enough; the destinations must be the actual
equivalent pages.
"""

import argparse
import html
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Iterable, Optional
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DEFAULT_SITE = DOCS / "_site"

LANGUAGES: Final[dict[str, tuple[str, str]]] = {
	"en-US": ("English", "en"),
	"zh-CN": ("简体中文", "zh-CN"),
	"es-419": ("Español", "es-419"),
}


@dataclass(frozen=True)
class PageSpec:
	"""One public page and its three equivalent URLs."""

	source: str
	en_url: str
	zh_url: str
	es_url: str


PAGES: Final[tuple[PageSpec, ...]] = (
	PageSpec("index.md", "/", "/zh/", "/es/"),
	PageSpec("cases.md", "/cases/", "/zh/cases/", "/es/cases/"),
	PageSpec("reference.md", "/reference/", "/zh/reference/", "/es/reference/"),
	PageSpec(
		"write-a-case.md",
		"/write-a-case/",
		"/zh/write-a-case/",
		"/es/write-a-case/",
	),
	PageSpec("roadmap.md", "/roadmap/", "/zh/roadmap/", "/es/roadmap/"),
	PageSpec(
		"contributing.md",
		"/contributing/",
		"/zh/contributing/",
		"/es/contributing/",
	),
	PageSpec("license.md", "/license/", "/zh/license/", "/es/license/"),
	PageSpec(
		"ai-guardrail.md",
		"/guides/ai-guardrail/",
		"/zh/guides/ai-guardrail/",
		"/es/guides/ai-guardrail/",
	),
	PageSpec(
		"add-a-case.md",
		"/guides/add-a-case/",
		"/zh/guides/add-a-case/",
		"/es/guides/add-a-case/",
	),
	PageSpec(
		"add-a-framework.md",
		"/guides/add-a-framework/",
		"/zh/guides/add-a-framework/",
		"/es/guides/add-a-framework/",
	),
)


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
	text = (value or "").replace("’", "'").replace("‘", "'")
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


def read_ui() -> dict[str, dict[str, str]]:
	"""Read the flat locale->key->string ui.yml file."""
	text = (DOCS / "_data" / "ui.yml").read_text(encoding="utf-8")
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


def read_site_url() -> str:
	"""Read the absolute site URL from the Jekyll config."""
	text = (DOCS / "_config.yml").read_text(encoding="utf-8")
	match = re.search(r'^url:\s*"([^"]+)"', text, re.MULTILINE)
	if not match:
		raise ValueError("No url found in docs/_config.yml")
	return match.group(1).rstrip("/")


def source_path(spec: PageSpec, locale: str) -> Path:
	"""Return the Markdown source for one locale."""
	if locale == "en-US":
		return DOCS / spec.source
	return DOCS / ("zh" if locale == "zh-CN" else "es") / spec.source


def page_url(spec: PageSpec, locale: str) -> str:
	"""Return the public URL for one locale."""
	if locale == "en-US":
		return spec.en_url
	return spec.zh_url if locale == "zh-CN" else spec.es_url


def output_path(site: Path, url: str) -> Path:
	"""Map a clean URL to its generated HTML file."""
	path = site / url.strip("/")
	return path / "index.html" if url.endswith("/") else path


def expected_title(spec: PageSpec, locale: str, ui: dict[str, dict[str, str]]) -> str:
	"""Return the browser title, including the localized site name once."""
	title = read_front_matter(source_path(spec, locale))["title"]
	if spec.source == "index.md":
		return title
	return f"{title} | {ui[locale]['site_name']}"


def expected_alternates(spec: PageSpec, site_url: str) -> dict[str, str]:
	"""Return the exact reciprocal hreflang map for a page."""
	return {
		"en": site_url + spec.en_url,
		"zh-CN": site_url + spec.zh_url,
		"es-419": site_url + spec.es_url,
		"es": site_url + spec.es_url,
		"x-default": site_url + spec.en_url,
	}


def check_page(
	site: Path,
	spec: PageSpec,
	locale: str,
	ui: dict[str, dict[str, str]],
	site_url: str,
) -> list[str]:
	"""Return every rendered-page problem for one locale."""
	problems: list[str] = []
	tag = f"{page_url(spec, locale)} [{locale}]"
	path = output_path(site, page_url(spec, locale))
	if not path.is_file():
		return [f"{tag}: missing built page {path}"]
	raw = path.read_text(encoding="utf-8")
	meta = read_front_matter(source_path(spec, locale))
	expected_lang = locale
	expected_locale = locale.replace("-", "_")
	expected_browser_title = expected_title(spec, locale, ui)
	expected_short_title = meta["title"]
	expected_description = meta["description"]
	expected_canonical = site_url + page_url(spec, locale)
	native_name, _ = LANGUAGES[locale]
	prefix = "" if locale == "en-US" else page_url(spec, locale).split("/")[1]
	nav_prefix = f"/{prefix}" if prefix else ""

	def check(condition: bool, message: str) -> None:
		if not condition:
			problems.append(f"{tag}: {message}")

	check(_first(r'<html lang="([^"]+)"', raw) == expected_lang, "wrong html lang")
	check(
		_first(r'<meta name="content-language" content="([^"]+)"', raw) == expected_lang,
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
		r'<span aria-current="page" lang="([^"]+)" hreflang="([^"]+)">([^<]+)</span>', raw
	)
	menu_lang = LANGUAGES[locale][1]
	check(bool(current), "no selected language item")
	check(
		all(item[0] == menu_lang and item[1] == menu_lang for item in current),
		"selected language mismatch",
	)
	check(all(item[2] == native_name for item in current), "selected language text mismatch")

	nav = _first(r'<nav class="site-nav"[^>]*>(.*?)</nav>', raw, re.DOTALL) or ""
	for label, key, path_part in (
		(ui[locale]["cases"], "cases", "/cases/"),
		(ui[locale]["write_a_case"], "write_a_case", "/write-a-case/"),
		(ui[locale]["reference"], "reference", "/reference/"),
		(ui[locale]["roadmap"], "roadmap", "/roadmap/"),
	):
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
	expected = expected_alternates(spec, site_url)
	check(alternates == expected, f"wrong hreflang map: {alternates!r}")
	for lang, href in expected.items():
		check(href in alternates.values(), f"missing {lang} alternate")

	check(
		_first(r'<meta property="og:title" content="([^"]*)"', raw) == expected_short_title,
		"wrong og:title",
	)
	check(
		_first(r'<meta property="twitter:title" content="([^"]*)"', raw) == expected_short_title,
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
			check(json_ld.get("inLanguage") == expected_lang, "wrong JSON-LD inLanguage")
			check(json_ld.get("headline") == expected_short_title, "wrong JSON-LD headline")
			check(
				_normalize_text(json_ld.get("description"))
				== _normalize_text(expected_description),
				"wrong JSON-LD description",
			)
			check(json_ld.get("url") == expected_canonical, "wrong JSON-LD url")

	lang_links = _first(r'<div class="lang-links">(.*?)</div>', raw, re.DOTALL) or ""
	for other_locale, (_, other_lang) in LANGUAGES.items():
		if other_locale == locale:
			continue
		destination = site_url + page_url(spec, other_locale)
		check(
			f'href="{urlparse(destination).path}"' in lang_links,
			f"language menu missing {other_locale} equivalent",
		)
	return problems


def check_site(site: Path) -> list[str]:
	"""Check every translated content page and return all problems."""
	ui = read_ui()
	site_url = read_site_url()
	problems: list[str] = []
	for spec in PAGES:
		for locale in ("en-US", "zh-CN", "es-419"):
			problems.extend(check_page(site, spec, locale, ui, site_url))
	return problems


def _markdown_cell(value: Optional[str]) -> str:
	"""Escape a value for a Markdown table cell."""
	return (value or "").replace("|", "\\|")


def guide_table(site: Path) -> str:
	"""Render the student-guide handoff table from the built pages."""
	spec = next(page for page in PAGES if page.source == "write-a-case.md")
	rows = [
		"| URL | HTML language | Browser title | Visible tagline | Selected language | Switch destinations |",
		"| --- | --- | --- | --- | --- | --- |",
	]
	for locale in ("en-US", "zh-CN", "es-419"):
		raw = output_path(site, page_url(spec, locale)).read_text(encoding="utf-8")
		language, _ = LANGUAGES[locale]
		destinations = "<br>".join(
			f"{LANGUAGES[other][0]}: `{page_url(spec, other)}`"
			for other in ("en-US", "zh-CN", "es-419")
		)
		rows.append(
			"| `{}` | `{}` | {} | {} | {} | {} |".format(
				page_url(spec, locale),
				_first(r'<html lang="([^"]+)"', raw),
				_markdown_cell(_first(r"<title>(.*?)</title>", raw, re.DOTALL)),
				_markdown_cell(
					_first(r'<span class="project-tagline">(.*?)</span>', raw, re.DOTALL)
				),
				language,
				destinations,
			)
		)
	return "\n".join(rows)


def main(argv: Optional[Iterable[str]] = None) -> int:
	"""Run the rendered-site checks."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("site", nargs="?", default=str(DEFAULT_SITE), help="Built site directory")
	parser.add_argument("--table", action="store_true", help="Print the student-guide table")
	args = parser.parse_args(list(argv) if argv is not None else None)
	site = Path(args.site)
	if not site.is_dir():
		parser.error(f"Built site directory not found: {site}")
	problems = check_site(site)
	if args.table:
		print(guide_table(site))
	if problems:
		for problem in problems:
			print(problem)
		print(f"{len(problems)} rendered localization problem(s).")
		return 1
	print(f"Rendered localization checks passed for {len(PAGES) * 3} pages.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
