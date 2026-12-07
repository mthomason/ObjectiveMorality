# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Every nonempty subset of the eight canonical engines."""

from itertools import combinations

from morals import (
	DEFAULT_ENGINE_REGISTRY,
	EngineResult,
	MoralEngineRunner,
	bundled_case_names,
	load_bundled_case,
)

ENGINE_IDS = tuple(item.contract.engine_id for item in DEFAULT_ENGINE_REGISTRY)
ENGINE_NAMES = tuple(item.contract.display_name for item in DEFAULT_ENGINE_REGISTRY)
CASES = tuple(bundled_case_names())


def _subsets() -> list[tuple[str, ...]]:
	return [
		subset
		for size in range(1, len(ENGINE_IDS) + 1)
		for subset in combinations(ENGINE_IDS, size)
	]


def test_all_255_subsets_match_the_full_profile_on_every_bundled_case() -> None:
	subsets = _subsets()
	assert len(subsets) == 255

	full_runner = MoralEngineRunner()
	full: dict[str, dict[str, EngineResult]] = {}
	for name in CASES:
		full[name] = full_runner.run_engines(name, load_bundled_case(name))

	for subset in subsets:
		runner = MoralEngineRunner(select=list(subset))
		assert runner.selected_engine_ids == subset
		expected_names = [
			name for engine_id, name in zip(ENGINE_IDS, ENGINE_NAMES) if engine_id in subset
		]
		for name in CASES:
			results = runner.run_engines(name, load_bundled_case(name))
			assert list(results) == expected_names
			for display_name in expected_names:
				assert results[display_name] == full[name][display_name], (
					subset,
					name,
					display_name,
				)
