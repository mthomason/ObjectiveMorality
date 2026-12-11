# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Explicit selection of the bundled keyed cases.

The canonical public case inventory lives in
:data:`morals.data.document_cases.BUNDLED_DOCUMENT_CASES`. This module gives
the historical ``BUNDLED_CASES`` and ``PUBLIC_CASES`` names the same canonical
keyed inventory so every command, generator, and test resolves a case name to
one assessment.

The legacy complete-case files were retired from the package in 0.9.0. They
remain available as archived fixtures under ``tests/fixtures/legacy_cases`` and
as ordinary complete-case input documents, but they are no longer a bundled
public inventory. The checked-in 0.7-era gallery names are kept separately as a
historical documentation record; they are never used for command selection.
"""

from typing import Final

from .document_cases import BUNDLED_DOCUMENT_CASES

# Every public bundled case is a keyed case document. The suicide reconstruction
# is catalogued separately in ``document_cases`` and stays out of this tuple.
BUNDLED_CASES: Final[tuple[str, ...]] = BUNDLED_DOCUMENT_CASES

# The single public selection inventory. ``--case NAME`` resolves here in every
# command; ``--document-case`` is retained only as a deprecated alias.
PUBLIC_CASES: Final[tuple[str, ...]] = BUNDLED_DOCUMENT_CASES

# The 0.7-era gallery and homepage selections are historical documentation
# records. They do not select current input; the gallery verdicts were produced
# by the retired eight-engine rules and stay checked in unchanged.
HISTORICAL_GALLERY_CASES: Final[tuple[str, ...]] = (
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

HISTORICAL_HOMEPAGE_CASES: Final[tuple[str, ...]] = (
	"trolley_switch",
	"trolley_fat_man",
)


__all__ = [
	"BUNDLED_CASES",
	"HISTORICAL_GALLERY_CASES",
	"HISTORICAL_HOMEPAGE_CASES",
	"PUBLIC_CASES",
]
