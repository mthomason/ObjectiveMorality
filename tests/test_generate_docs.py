# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rendering checks for the generated documentation fragments."""

from pathlib import Path

from morals.moral_context import (
	AgentType,
	DutyType,
	ImpactSubject,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	Vice,
	Virtue,
)
from morals.moral_value import MoralValue, PhilosophicalMoralValue
from scripts.generate_comparison import build_trolley_rows
from scripts.generate_docs import (
	render_case_inventory,
	render_enum_inventory,
	render_trolley_table,
	render_value_table,
	replace_marked_block,
)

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
		for member in value_type:
			assert str(member) in table
			assert member.to_core().name in table


def test_case_inventory_uses_public_cases_and_excludes_suicide() -> None:
	inventory = render_case_inventory()
	assert "library_shift" in inventory
	assert "trolley_switch" in inventory
	assert "suicide" not in inventory


def test_trolley_table_has_a_row_per_engine() -> None:
	rows = build_trolley_rows(ROOT)
	table = render_trolley_table(rows)
	assert "| Model | Pull the lever | Push the person |" in table
	assert len(rows) == 8
	for engine in rows:
		assert f"| {engine} |" in table
