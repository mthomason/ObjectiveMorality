# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The research pages exist, declare their locale correctly, and are linked."""

import re
from pathlib import Path

from morals import builtin_engine_contracts

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

PRIOR_ART_PAGES = (
	"research/prior-art/her.md",
	"research/prior-art/logikey.md",
	"research/prior-art/automated-kantian-ethics.md",
	"research/prior-art/ethics-benchmark.md",
	"research/prior-art/switchyard.md",
	"research/prior-art/deliberatio.md",
	"research/prior-art/her-execution.md",
	"research/prior-art/isabelle-execution.md",
	"research/prior-art/reproduction.md",
)

TRADITION_PAGES = (
	"research/traditions/kantian.md",
	"research/traditions/utilitarian.md",
	"research/traditions/aristotelian.md",
	"research/traditions/contractualist.md",
	"research/traditions/rossian.md",
	"research/traditions/nietzschean.md",
	"research/traditions/ethics-of-care.md",
	"research/traditions/rawlsian.md",
	"research/traditions/buddhist.md",
	"research/traditions/confucian.md",
	"research/traditions/mohist.md",
	"research/traditions/natural-law.md",
	"research/traditions/stoic.md",
	"research/traditions/ubuntu.md",
	"research/traditions/divine-command.md",
	"research/traditions/existentialist.md",
	"research/traditions/islamic-ethics.md",
	"research/traditions/jewish-ethics.md",
	"research/traditions/bhagavad-gita.md",
	"research/traditions/jain.md",
	"research/traditions/daoist.md",
	"research/traditions/pragmatist.md",
	"research/traditions/capabilities.md",
	"research/traditions/rights-based.md",
	"research/traditions/discourse-ethics.md",
	"research/traditions/moral-sentimentalism.md",
	"research/traditions/environmental-ethics.md",
	"research/traditions/epicurean.md",
)

ENGLISH_ONLY_PAGES = (
	(
		"research/bibliography.md",
		"research/prior-art.md",
		"research/experiments.md",
		"research/reproduce.md",
		"research/premise-sufficiency.md",
		"research/analysis-semantics.md",
		"research/agents-mcp.md",
		"research/methodology.md",
		"research/limitations.md",
		"research/next-steps.md",
		"research/traditions/index.md",
	)
	+ PRIOR_ART_PAGES
	+ TRADITION_PAGES
)


def _read(relative: str) -> str:
	return (DOCS / relative).read_text(encoding="utf-8")


def test_research_index_is_localized_and_links_every_section() -> None:
	text = _read("research/index.md")
	assert "layout: landing" in text
	assert "permalink: /research/" in text
	assert "untranslated" not in text
	for target in (
		"/research/bibliography/",
		"/research/prior-art/",
		"/research/traditions/",
		"/research/experiments/",
		"/research/reproduce/",
		"/research/premise-sufficiency/",
		"/research/analysis-semantics/",
		"/research/agents-mcp/",
		"/research/methodology/",
		"/research/limitations/",
		"/research/next-steps/",
	):
		assert target in text


def test_research_subpages_are_english_only_and_declared() -> None:
	for page in ENGLISH_ONLY_PAGES:
		text = _read(page)
		assert "layout: landing" in text, page
		assert "permalink: /research/" in text, page
		assert "untranslated: true" in text, page
		assert "Not yet written" not in text, page


def test_every_canonical_engine_has_a_research_tradition_page() -> None:
	slugs = {
		page.removeprefix("research/traditions/").removesuffix(".md") for page in TRADITION_PAGES
	}
	engine_slugs = {contract.engine_id.replace("_", "-") for contract in builtin_engine_contracts()}
	assert len(engine_slugs) == 28
	assert slugs == engine_slugs


def test_prior_art_and_traditions_indexes_link_every_detail_page() -> None:
	overview = _read("research/prior-art.md")
	for page in PRIOR_ART_PAGES:
		slug = page.removeprefix("research/prior-art/").removesuffix(".md")
		assert f"/research/prior-art/{slug}/" in overview, page
	traditions = _read("research/traditions/index.md")
	for page in TRADITION_PAGES:
		slug = page.removeprefix("research/traditions/").removesuffix(".md")
		assert f"/research/traditions/{slug}/" in traditions, page


def test_research_is_summarized_in_chinese_and_spanish() -> None:
	zh = _read("zh/research.md")
	es = _read("es/research.md")
	assert "lang: zh-CN" in zh
	assert "locale: zh_CN" in zh
	assert "permalink: /zh/research/" in zh
	assert "lang: es-419" in es
	assert "locale: es_419" in es
	assert "permalink: /es/research/" in es
	assert "/research/" in zh
	assert "/research/" in es


def test_premise_sufficiency_inventory_matches_engine_contracts() -> None:
	text = _read("research/premise-sufficiency.md")
	section = text.split("## What each engine declares", 1)[1].split("## Reproduce it", 1)[0]
	rows = {
		line.split("|")[1].strip(): line.split("|")[2]
		for line in section.splitlines()
		if line.startswith("| ") and not line.startswith("| Engine ") and "---" not in line
	}
	contracts = builtin_engine_contracts()
	assert set(rows) == {contract.display_name for contract in contracts}
	for contract in contracts:
		declared = [binding.definition.key for binding in contract.bindings]
		assert re.findall(r"`([^`]+)`", rows[contract.display_name]) == declared
	assert "not independent proof that the declared read set is minimal or complete" in section
	assert "not a claim of logical sufficiency" in section
	assert "Method calls expand" not in text
