# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rendering and freshness checks for the generated documentation fragments."""

from pathlib import Path

import pytest

from morals import (
	AgentType,
	DutyType,
	ImpactSubject,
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


def test_labels_cover_every_model_and_verdict() -> None:
	labels = LABELS["zh-CN"]
	for model in (
		"Kantian",
		"Utilitarian",
		"Aristotelian",
		"Contractualist",
		"Rossian",
		"Nietzschean",
		"Ethics of Care",
		"Rawlsian",
	):
		assert model in labels["models"]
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
	for engine in (
		"Kantian",
		"Utilitarian",
		"Aristotelian",
		"Contractualist",
		"Rossian",
		"Nietzschean",
		"Ethics of Care",
		"Rawlsian",
	):
		assert f"| {engine} |" in inventory
	assert "morals.philosophy.traditions.kantian:KantianEngine" in inventory
	assert "| true |" in inventory


def test_premise_inventory_uses_definitions_and_readers() -> None:
	inventory = render_premise_inventory()
	assert "`cooperative_outcome.societal_trust_change`" in inventory
	assert "shared.societal_trust_change.v1" in inventory
	assert "rawlsian" in inventory
	assert "`action_description`" in inventory
	assert "ethics_of_care" in inventory


def test_trolley_table_has_a_row_per_engine() -> None:
	rows = build_trolley_rows()
	table = render_trolley_table(rows)
	assert "| Model | Pull the lever | Push the person |" in table
	assert len(rows) == 8
	for engine in rows:
		assert f"| {engine} |" in table


def test_trolley_table_localizes_only_the_headers() -> None:
	rows = build_trolley_rows()
	assert set(generate_docs.TROLLEY_HEADERS) == {"en", "zh", "es"}
	for header in generate_docs.TROLLEY_HEADERS.values():
		table = render_trolley_table(rows, header)
		assert f"| {header[0]} | {header[1]} | {header[2]} |" in table
		assert "| Kantian | Permissible | Impermissible |" in table
		assert "| Ethics of Care | Neutral | Uncaring |" in table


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
