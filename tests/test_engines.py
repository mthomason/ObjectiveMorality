# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Regression checks for every bundled case and the public gallery."""

import json
from pathlib import Path

from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager
from morals.moral_value import MoralValue

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "bundled_verdicts_before.json"


def _runner_and_manager() -> tuple[MoralEngineRunner, MoralContextManager]:
	return MoralEngineRunner(), MoralContextManager(ROOT / "moral_data")


def test_every_bundled_case_is_present_in_the_fixture() -> None:
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	bundled = {path.stem for path in (ROOT / "moral_data").glob("*.json")}
	assert set(fixture) == bundled


def test_every_bundled_verdict_is_preserved() -> None:
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	runner, manager = _runner_and_manager()
	for name, expected in fixture.items():
		results = runner.run_engines(name, manager.load_context(name))
		actual = {engine: result["value_str"] for engine, result in results.items()}
		assert actual == expected, name


def test_key_verdicts_are_stable() -> None:
	runner, manager = _runner_and_manager()
	switch = runner.run_engines("trolley_switch", manager.load_context("trolley_switch"))
	bridge = runner.run_engines("trolley_fat_man", manager.load_context("trolley_fat_man"))
	assert switch["Kantian"]["value_str"] == "Permissible"
	assert bridge["Kantian"]["value_str"] == "Impermissible"
	assert switch["Utilitarian"]["value_str"] == "Permissible"
	assert bridge["Utilitarian"]["value_str"] == "Permissible"
	assert switch["Rossian"]["value_str"] == "Permissible"
	assert bridge["Rossian"]["value_str"] == "Impermissible"


def test_charity_is_favorable_to_all_eight_models() -> None:
	runner, manager = _runner_and_manager()
	results = runner.run_engines("charitable_donation", manager.load_context("charitable_donation"))
	assert all(entry["core"] == MoralValue.GOOD for entry in results.values())


def test_public_gallery_matches_fresh_engine_runs() -> None:
	runner, manager = _runner_and_manager()
	gallery = json.loads((ROOT / "docs" / "_data" / "gallery.json").read_text(encoding="utf-8"))
	for name, expected in gallery.items():
		results = runner.run_engines(name, manager.load_context(name))
		actual = {engine: result["value_str"] for engine, result in results.items()}
		assert actual == expected, name
