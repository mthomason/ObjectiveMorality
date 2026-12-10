# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The hand-written documentation must agree with the live engine profile."""

import re
from pathlib import Path

from morals.adapters.declared_domains import research_preset
from morals.philosophy.canonical import CANONICAL_ENGINE_REGISTRY

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

REFERENCE_PAGES = (
	DOCS / "reference.md",
	DOCS / "zh" / "reference.md",
	DOCS / "es" / "reference.md",
)

ENGINE_TABLE_ROW = re.compile(
	r"^\| \d+ \| `([a-z_]+)` \| [^|]+ \| ([^|]+) \| (\d+) \|$", re.MULTILINE
)
FRAMEWORK_TABLE_ROW = re.compile(r"^\| ([^|]+) \| [^|]+ \| ([^|]+) \|$", re.MULTILINE)


def _read(path: Path) -> str:
	return path.read_text(encoding="utf-8")


def test_reference_engine_tables_match_the_live_contracts() -> None:
	"""Every reference locale lists all 28 engines with live counts and verdicts."""
	counts = {
		registration.contract.engine_id: len(registration.contract.bindings)
		for registration in CANONICAL_ENGINE_REGISTRY
	}
	verdicts = {
		registration.contract.engine_id: {
			member.replace("_", " ").casefold()
			for member in registration.contract.verdict_type.__members__
		}
		for registration in CANONICAL_ENGINE_REGISTRY
	}
	assert len(counts) == 28
	for path in REFERENCE_PAGES:
		observed_counts: dict[str, int] = {}
		observed_verdicts: dict[str, set[str]] = {}
		for engine_id, vocabulary, count in ENGINE_TABLE_ROW.findall(_read(path)):
			observed_counts[engine_id] = int(count)
			observed_verdicts[engine_id] = {
				label.strip().casefold() for label in vocabulary.split(",") if label.strip()
			}
		assert observed_counts == counts, f"{path} premise counts disagree with the engines"
		assert observed_verdicts == verdicts, (
			f"{path} verdict vocabulary disagrees with the engines"
		)


def _base_display_name(value: str) -> str:
	"""Drop a trailing English or full-width parenthetical from a display name."""
	return re.sub(r"\s*(?:\([^)]*\)|（[^）]*）)", "", value).strip()


def test_readme_framework_tables_list_every_verdict_member() -> None:
	"""The README vocabulary columns mirror each contract's verdict enum."""
	expected = {
		_base_display_name(registration.contract.display_name): {
			member.replace("_", " ").casefold()
			for member in registration.contract.verdict_type.__members__
		}
		for registration in CANONICAL_ENGINE_REGISTRY
	}
	for path in (
		ROOT / "README.md",
		ROOT / "translations" / "README.zh-CN.md",
		ROOT / "translations" / "README.es.md",
	):
		observed = {
			_base_display_name(name): {
				label.strip().casefold() for label in vocabulary.split(",") if label.strip()
			}
			for name, vocabulary in FRAMEWORK_TABLE_ROW.findall(_read(path))
			if _base_display_name(name) in expected
		}
		assert set(observed) == set(expected), path
		for name, labels in observed.items():
			assert labels == expected[name], f"{path}: {name}"


def test_analysis_guides_state_the_current_rawlsian_preset_size() -> None:
	"""The guides must not repeat the superseded 36-completion Rawlsian preset."""
	total = research_preset("rawlsian").total_size()
	assert total == 72
	for path in (DOCS / "analyze.md", DOCS / "zh" / "analyze.md", DOCS / "es" / "analyze.md"):
		text = _read(path)
		assert f"Rawlsian ({total}" in text or f"Rawlsian（{total}" in text, path
		assert "Rawlsian (36" not in text, path
		assert "Rawlsian（36" not in text, path
	design = _read(DOCS / "design" / "0.8-second-pass.md")
	assert f"Rawlsian ({total}" in design


def test_audit_documentation_states_the_current_keyed_schema() -> None:
	"""The keyed audit record is schema 4; a version-3 record is rejected."""
	for path in (
		DOCS / "ai-guardrail.md",
		DOCS / "zh" / "ai-guardrail.md",
		DOCS / "es" / "ai-guardrail.md",
	):
		text = _read(path)
		assert '"4"' in text and "keyed-audit" in text, path
	assert "version-3 keyed record" not in _read(DOCS / "ai-guardrail.md")
	cli_text = _read(DOCS / "cli.md")
	assert "keyed form is schema version 4" in cli_text
	assert "keyed JSON form is schema version 4" in cli_text


def test_cases_pages_list_the_refinement_examples_and_exclude_suicide() -> None:
	"""The public catalogue includes the new keyed examples and never suicide."""
	for path in (DOCS / "cases.md", DOCS / "zh" / "cases.md", DOCS / "es" / "cases.md"):
		text = _read(path)
		assert "rawlsian_fair_value_failure" in text, path
		assert "discourse_fair_compromise" in text, path
		assert "suicide" in text  # the exclusion is stated, not hidden
		assert "--case suicide" not in text
		assert "run --case suicide" not in text


def test_traditions_readme_lists_every_canonical_engine() -> None:
	"""The directory README is a current inventory, not the pre-0.8 eight."""
	text = _read(ROOT / "morals" / "philosophy" / "traditions" / "README.md")
	for registration in CANONICAL_ENGINE_REGISTRY:
		module, class_name = registration.implementation_id.split(":")
		filename = module.rsplit(".", 1)[-1] + ".py"
		assert f"]({filename})" in text, filename
		assert f"`{class_name}`" in text, class_name
	assert "All twenty-eight" in text
	assert "all eight" not in text.casefold()


def test_localized_core_guides_do_not_carry_retired_version_notices() -> None:
	"""The core localized journey is current, not a pointer to the English page."""
	pages = (
		"index.md",
		"getting-started.md",
		"cli.md",
		"write-a-case.md",
		"cases.md",
		"analyze.md",
		"ai-guardrail.md",
		"reference.md",
		"roadmap.md",
	)
	for language in ("zh", "es"):
		for page in pages:
			text = _read(DOCS / language / page)
			assert "版本提示（0.8.0）" not in text, (language, page)
			assert "Aviso de versión (0.8.0)" not in text, (language, page)
			assert "本页是 0.7 文档的翻译" not in text, (language, page)
			assert "traducción de la documentación 0.7" not in text, (language, page)
			assert len(text) > 500, (language, page)
