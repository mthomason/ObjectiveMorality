# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Compatibility shim: the case catalog lives in :mod:`morals.data.catalog`.

The canonical ``BUNDLED_CASES`` and ``PUBLIC_CASES`` tuples are the bundled
keyed document names. The historical gallery tuples remain only for the
checked-in 0.7-era documentation record; they never select input.
"""

from morals.data.catalog import (
	BUNDLED_CASES,
	HISTORICAL_GALLERY_CASES,
	HISTORICAL_HOMEPAGE_CASES,
	PUBLIC_CASES,
)

__all__ = [
	"BUNDLED_CASES",
	"HISTORICAL_GALLERY_CASES",
	"HISTORICAL_HOMEPAGE_CASES",
	"PUBLIC_CASES",
]
