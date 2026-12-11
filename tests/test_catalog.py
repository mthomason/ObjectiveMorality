# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The single canonical case catalog and the historical documentation record."""

import json
from pathlib import Path

from legacy_cases import legacy_case_names

from morals.data.catalog import (
	BUNDLED_CASES,
	HISTORICAL_GALLERY_CASES,
	HISTORICAL_HOMEPAGE_CASES,
	PUBLIC_CASES,
)
from morals.data.document_cases import (
	BUNDLED_DOCUMENT_CASES,
	NONPUBLIC_DOCUMENT_CASES,
	load_bundled_document_case,
)

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_DIR = ROOT / "morals" / "data" / "cases_v2"


def test_the_canonical_catalog_is_the_keyed_document_catalog() -> None:
	assert BUNDLED_CASES == BUNDLED_DOCUMENT_CASES
	assert PUBLIC_CASES == BUNDLED_DOCUMENT_CASES


def test_suicide_is_nonpublic_and_never_selected() -> None:
	assert "suicide" in NONPUBLIC_DOCUMENT_CASES
	assert "suicide" not in BUNDLED_CASES
	assert "suicide" not in PUBLIC_CASES
	assert "suicide" not in HISTORICAL_GALLERY_CASES
	assert "suicide" not in HISTORICAL_HOMEPAGE_CASES


def test_every_public_case_is_a_packaged_keyed_document() -> None:
	for name in PUBLIC_CASES:
		assert name in BUNDLED_CASES
		assert (DOCUMENTS_DIR / f"{name}.json").is_file(), name
		loaded = load_bundled_document_case(name)
		assert loaded.case.label == name


def test_archived_legacy_cases_are_preserved_only_as_fixtures() -> None:
	assert legacy_case_names() == sorted(
		(
			"adultery",
			"charitable_donation",
			"cook_unwarned",
			"cook_warned",
			"library_shift",
			"library_shift_released",
			"mass_surveillance",
			"pork_modern",
			"pork_premodern",
			"report_authorized",
			"report_misaddressed",
			"suicide",
			"tell_a_lie",
			"trolley_fat_man",
			"trolley_switch",
		)
	)
	assert not (ROOT / "morals" / "data" / "cases").exists()


def test_library_shift_pair_is_public() -> None:
	assert "library_shift" in BUNDLED_DOCUMENT_CASES
	assert "library_shift_released" in BUNDLED_DOCUMENT_CASES


def test_gallery_json_matches_the_historical_documentation_record() -> None:
	gallery = json.loads((ROOT / "docs" / "_data" / "gallery.json").read_text(encoding="utf-8"))
	assert tuple(gallery) == HISTORICAL_GALLERY_CASES
