# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Regression checks for every bundled case and the public gallery."""

import json
from pathlib import Path

from morals import (
	MoralEngineRunner,
	MoralValue,
	bundled_case_names,
	load_bundled_case,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "bundled_verdicts_before.json"


def test_every_bundled_case_is_present_in_the_fixture() -> None:
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	assert set(fixture) == set(bundled_case_names())


def test_every_bundled_verdict_is_preserved() -> None:
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	runner = MoralEngineRunner()
	for name, expected in fixture.items():
		results = runner.run_engines(name, load_bundled_case(name))
		actual = {engine: result["value_str"] for engine, result in results.items()}
		assert actual == expected, name


def test_key_verdicts_are_stable() -> None:
	runner = MoralEngineRunner()
	switch = runner.run_engines("trolley_switch", load_bundled_case("trolley_switch"))
	bridge = runner.run_engines("trolley_fat_man", load_bundled_case("trolley_fat_man"))
	assert switch["Kantian"]["value_str"] == "Permissible"
	assert bridge["Kantian"]["value_str"] == "Impermissible"
	assert switch["Utilitarian"]["value_str"] == "Permissible"
	assert bridge["Utilitarian"]["value_str"] == "Permissible"
	assert switch["Rossian"]["value_str"] == "Permissible"
	assert bridge["Rossian"]["value_str"] == "Impermissible"


def test_charity_is_favorable_to_all_eight_models() -> None:
	runner = MoralEngineRunner()
	results = runner.run_engines("charitable_donation", load_bundled_case("charitable_donation"))
	assert all(entry["core"] == MoralValue.GOOD for entry in results.values())


def test_public_gallery_matches_fresh_engine_runs() -> None:
	runner = MoralEngineRunner()
	gallery = json.loads((ROOT / "docs" / "_data" / "gallery.json").read_text(encoding="utf-8"))
	for name, expected in gallery.items():
		results = runner.run_engines(name, load_bundled_case(name))
		actual = {engine: result["value_str"] for engine, result in results.items()}
		assert actual == expected, name
