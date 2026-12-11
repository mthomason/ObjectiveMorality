# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Archived version-1 complete cases for regression and replay coverage.

The bundled complete-case files were retired from the production package in
0.9.0. They remain here, unchanged, as historical test inputs. Production code
no longer reads this directory; a complete-case JSON document supplied by a
caller is still accepted by ``morals run FILE`` and ``morals validate FILE``.
"""

import json
from pathlib import Path
from typing import Any

from morals import MoralContext

LEGACY_CASES_DIR = Path(__file__).resolve().parent / "fixtures" / "legacy_cases"

# The historical public catalog, in its original order. The suicide case was
# always bundled for regression and excluded from public inventories.
LEGACY_PUBLIC_CASES: tuple[str, ...] = (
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
	"tell_a_lie",
	"trolley_fat_man",
	"trolley_switch",
)
LEGACY_ALL_CASES: tuple[str, ...] = (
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


def legacy_case_names() -> list[str]:
	"""Return every archived complete-case stem, sorted alphabetically."""
	return sorted(
		path.stem
		for path in LEGACY_CASES_DIR.iterdir()
		if path.is_file() and path.suffix == ".json"
	)


def load_legacy_case(name: str) -> MoralContext:
	"""Load one archived complete case by catalog name."""
	if name not in LEGACY_ALL_CASES:
		raise ValueError(f"{name!r} is not an archived legacy case name")
	path = LEGACY_CASES_DIR / f"{name}.json"
	data: Any = json.loads(path.read_text(encoding="utf-8"))
	return MoralContext.from_dict(data)


__all__ = [
	"LEGACY_ALL_CASES",
	"LEGACY_CASES_DIR",
	"LEGACY_PUBLIC_CASES",
	"legacy_case_names",
	"load_legacy_case",
]
