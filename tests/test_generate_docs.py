# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rendering and freshness checks for the generated documentation fragments."""

from pathlib import Path

import pytest

from morals import (
	DEFAULT_ENGINE_REGISTRY,
	AgentType,
	DutyType,
	ImpactSubject,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	Vice,
	Virtue,
)
from scripts import generate_docs
from scripts.generate_comparison import build_trolley_rows
from scripts.generate_docs import (
	render_case_inventory,
	render_engine_inventory,
	render_enum_inventory,
	render_labels_yaml,
	render_premise_inventory,
	render_trolley_table,
	render_value_table,
	replace_marked_block,
)
from scripts.localized_labels import LABELS, MEANINGS

ROOT = Path(__file__).resolve().parents[1]


def test_replace_marked_block_replaces_only_the_marked_region() -> None:
	text = "before\n<!-- BEGIN GENERATED: demo -->\nold\n<!-- END GENERATED: demo -->\nafter\n"
	result = replace_marked_block(text, "demo", "new")
	assert "new" in result
	assert "old" not in result
	assert result.startswith("before")
	assert result.endswith("after\n")


def test_enum_inventory_lists_every_member() -> None:
	inventory = render_enum_inventory()
	for enum_class in (
		MoralValue,
		AgentType,
		Virtue,
		Vice,
		DutyType,
		RelationshipType,
		RelationshipImpact,
		ImpactSubject,
		TimeHorizon,
	):
		assert f"### {enum_class.__name__}" in inventory
		for member in enum_class:
			assert member.name in inventory


def test_value_table_lists_every_philosophical_value() -> None:
	table = render_value_table()
	for value_type in PhilosophicalMoralValue.__subclasses__():
		if not value_type.__module__.startswith("morals."):
			continue
		for member in value_type:
			assert str(member) in table
			assert member.to_core().name in table


def test_localized_value_tables_gloss_and_translate_meanings() -> None:
	english = render_value_table()
	zh = render_value_table("zh-CN")
	es = render_value_table("es-419")
	assert "| 类型 | 判断 | 核心 | 含义 |" in zh
	assert "| Tipo | Veredicto | Núcleo | Significado |" in es
	assert "Continent（自制）" in zh
	assert "Virtuous (virtuoso)" in es
	assert "GOOD（善）" in zh
	assert "GOOD (bueno)" in es
	for line in english.splitlines()[2:]:
		meaning = line.rsplit("|", 2)[1].strip()
		assert meaning in MEANINGS["zh-CN"]
		assert meaning in MEANINGS["es-419"]


def test_value_tables_match_the_checked_in_generated_files() -> None:
	generated = ROOT / "docs" / "_includes" / "generated"
	for locale, filename in (
		("en-US", "value-table.md"),
		("zh-CN", "value-table.zh.md"),
		("es-419", "value-table.es.md"),
	):
		assert render_value_table(locale) == (generated / filename).read_text(encoding="utf-8")


def test_labels_match_the_checked_in_generated_file() -> None:
	labels_file = ROOT / "docs" / "_data" / "labels.yml"
	assert render_labels_yaml() == labels_file.read_text(encoding="utf-8")


def test_labels_cover_every_model_and_verdict() -> None:
	labels = LABELS["zh-CN"]
	for registration in DEFAULT_ENGINE_REGISTRY:
		assert registration.contract.display_name in labels["models"]
	for verdict in (
		"Permissible",
		"Impermissible",
		"Virtuous",
		"Vicious",
		"Continent",
		"Incontinent",
		"Caring",
		"Uncaring",
		"Neutral",
		"Just",
		"Unjust",
		"Conflicting",
		"Master Good",
		"Master Bad",
		"Slave Good",
		"Slave Bad",
		"Prima_Facie_Overridden",
		"Not_Overridden",
		"Judgment_Required",
		"Not_Applicable",
		"Just_Basic_Structure",
		"Harmonious",
	):
		assert verdict in labels["verdicts"]
	assert '"Continent": "自制"' in render_labels_yaml()


def test_case_inventory_uses_public_cases_and_excludes_suicide() -> None:
	inventory = render_case_inventory()
	assert "library_shift" in inventory
	assert "trolley_switch" in inventory
	assert "suicide" not in inventory


def test_engine_inventory_uses_registry_identity() -> None:
	inventory = render_engine_inventory()
	registrations = list(DEFAULT_ENGINE_REGISTRY)
	assert len(registrations) == 28
	for registration in registrations:
		assert f"| {registration.contract.display_name} |" in inventory
		assert f"`{registration.implementation_id}`" in inventory
	assert "morals.philosophy.traditions.kantian:CorrectedKantianEngine" in inventory
	assert "| true |" in inventory


def test_premise_inventory_lists_the_canonical_profile() -> None:
	inventory = render_premise_inventory()
	premise_rows = [line for line in inventory.splitlines() if line.startswith("| `")]
	canonical_premise_count = len(MoralEngineRunner().profile.premises)
	assert len(premise_rows) == canonical_premise_count
	assert canonical_premise_count > 0
	assert "`rawlsian.equal_basic_liberties`" in inventory
	assert "rawlsian.equal_basic_liberties.v1" in inventory
	assert "`duty_assessment.duties_upheld`" in inventory
	assert "ethics_of_care" in inventory


def test_trolley_table_has_a_row_per_engine() -> None:
	rows = build_trolley_rows()
	table = render_trolley_table(rows)
	assert "| Model | Pull the lever | Push the fat man |" in table
	assert len(rows) == 13
	for engine in rows:
		assert f"| {engine} |" in table
	assert "| Kantian | Permissible From Inclination | Impermissible Perfect Duty |" in table
	assert "| Rawlsian | Not applicable | Not applicable |" in table


def test_trolley_table_localizes_only_the_headers() -> None:
	rows = build_trolley_rows()
	assert set(generate_docs.TROLLEY_HEADERS) == {"en", "zh", "es"}
	for header in generate_docs.TROLLEY_HEADERS.values():
		table = render_trolley_table(rows, header)
		assert f"| {header[0]} | {header[1]} | {header[2]} |" in table
		assert len(table.splitlines()) == 15
		assert "| Kantian | Permissible From Inclination | Impermissible Perfect Duty |" in table
		assert "| Ethics of Care | Uncaring | Uncaring |" in table
		assert "| Rawlsian | Not applicable | Not applicable |" in table


def test_generated_example_includes_match_the_runnable_sources() -> None:
	examples = ROOT / "docs" / "assets" / "examples"
	includes = ROOT / "docs" / "_includes" / "generated" / "examples"
	for source in sorted(examples.iterdir()):
		if not source.is_file():
			continue
		include = includes / f"{source.name}.txt"
		assert include.is_file(), f"Missing generated include for {source.name}"
		assert include.read_text(encoding="utf-8") == (
			"{% raw %}" + source.read_text(encoding="utf-8") + "{% endraw %}\n"
		)


def test_keyed_example_includes_exist() -> None:
	includes = ROOT / "docs" / "_includes" / "generated" / "examples"
	for stem in (
		"study_case",
		"released_shift",
		"report_demo",
		"premise_contract",
		"engine_premise_view",
		"cli_run",
		"cli_compare",
		"cli_sweep",
		"cli_batch",
		"cli_analyze",
	):
		assert (includes / f"{stem}.py.txt").is_file(), stem


def test_check_mode_passes_on_current_files() -> None:
	assert generate_docs.main(["--check"]) == 0


def test_check_mode_reports_a_stale_generated_file(
	capsys: pytest.CaptureFixture[str],
) -> None:
	target = ROOT / "docs" / "_includes" / "generated" / "enum-inventory.md"
	original = target.read_text(encoding="utf-8")
	try:
		target.write_text(original + "\nstale\n", encoding="utf-8")
		assert generate_docs.main(["--check"]) == 1
		assert "enum-inventory.md" in capsys.readouterr().out
	finally:
		target.write_text(original, encoding="utf-8")
