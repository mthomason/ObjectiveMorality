# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Compatibility shim: the case catalog now lives in :mod:`morals.data.catalog`.

The canonical tuples moved into the package so that bundled cases and the public
case selection travel with an installed wheel. This module re-exports them so the
existing ``from scripts.case_catalog import ...`` imports keep working.
"""

from morals.data.catalog import (
	BUNDLED_CASES,
	PUBLIC_CASES,
	PUBLIC_GALLERY_CASES,
	PUBLIC_HOMEPAGE_CASES,
)

__all__ = [
	"BUNDLED_CASES",
	"PUBLIC_CASES",
	"PUBLIC_GALLERY_CASES",
	"PUBLIC_HOMEPAGE_CASES",
]
