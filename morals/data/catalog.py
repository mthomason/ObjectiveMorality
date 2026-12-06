# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Explicit case selection for tests, the CLI, the gallery, and the homepage.

`BUNDLED_CASES` is every case shipped in ``morals/data/cases``. Public surfaces use
the curated tuples below instead of globbing the directory, so adding a case is a
deliberate editorial decision. The suicide case remains bundled for regression
testing and the demo but is intentionally never featured in a public gallery,
inventory, or the CLI's ``cases`` command.

Every tuple is ordered deliberately; tests compare order as well as content.
"""

from typing import Final

BUNDLED_CASES: Final[tuple[str, ...]] = (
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

PUBLIC_GALLERY_CASES: Final[tuple[str, ...]] = (
	"pork_premodern",
	"pork_modern",
	"tell_a_lie",
	"charitable_donation",
	"cook_unwarned",
	"cook_warned",
	"report_authorized",
	"report_misaddressed",
	"mass_surveillance",
	"adultery",
	"library_shift",
	"library_shift_released",
)

PUBLIC_HOMEPAGE_CASES: Final[tuple[str, ...]] = (
	"trolley_switch",
	"trolley_fat_man",
)

PUBLIC_CASES: Final[tuple[str, ...]] = PUBLIC_GALLERY_CASES + PUBLIC_HOMEPAGE_CASES
