# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Curated public-case selection and catalog integrity."""

import json
from pathlib import Path

from scripts.case_catalog import (
	BUNDLED_CASES,
	PUBLIC_CASES,
	PUBLIC_GALLERY_CASES,
	PUBLIC_HOMEPAGE_CASES,
)

ROOT = Path(__file__).resolve().parents[1]


def test_bundled_cases_match_the_data_directory() -> None:
	files = tuple(sorted(path.stem for path in (ROOT / "moral_data").glob("*.json")))
	assert files == BUNDLED_CASES


def test_suicide_is_bundled_but_never_public() -> None:
	assert "suicide" in BUNDLED_CASES
	assert "suicide" not in PUBLIC_GALLERY_CASES
	assert "suicide" not in PUBLIC_HOMEPAGE_CASES
	assert "suicide" not in PUBLIC_CASES


def test_every_public_case_exists_and_is_bundled() -> None:
	for name in PUBLIC_CASES:
		assert name in BUNDLED_CASES
		assert (ROOT / "moral_data" / f"{name}.json").is_file()


def test_public_cases_are_the_deduplicated_union() -> None:
	expected: list[str] = []
	for name in PUBLIC_GALLERY_CASES + PUBLIC_HOMEPAGE_CASES:
		if name not in expected:
			expected.append(name)
	assert PUBLIC_CASES == tuple(expected)


def test_library_shift_pair_is_public() -> None:
	assert "library_shift" in PUBLIC_GALLERY_CASES
	assert "library_shift_released" in PUBLIC_GALLERY_CASES


def test_gallery_json_matches_the_curated_list() -> None:
	gallery = json.loads((ROOT / "docs" / "_data" / "gallery.json").read_text(encoding="utf-8"))
	assert tuple(gallery) == PUBLIC_GALLERY_CASES
