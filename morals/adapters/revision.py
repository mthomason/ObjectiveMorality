#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A deterministic revision identifier for the engine source.

The package version changes on releases. The revision changes whenever any
engine source file changes, which lets an audit record name the exact code
that produced its verdicts even between releases.
"""

import hashlib
from functools import lru_cache
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parents[1]

# Every philosophy module, including the canonical registry and all tradition
# modules, plus the two adapters that turn stored premises into the objects an
# engine reads. Provider policy, revision tracking, and the CLI are deliberately
# excluded: they cannot change a verdict. Discovery is sorted so the digest is
# deterministic on every filesystem, and a new philosophy module is covered
# without a second central list to forget.
_PHILOSOPHY_FILES = tuple(
	sorted(
		path.relative_to(PACKAGE_DIR).as_posix()
		for path in (PACKAGE_DIR / "philosophy").rglob("*.py")
	)
)
ENGINE_FILES = (
	"adapters/assessment.py",
	"adapters/serialization.py",
	*_PHILOSOPHY_FILES,
)


@lru_cache(maxsize=1)
def engine_revision() -> str:
	"""Return a SHA-256 digest over the engine source files in a fixed order.

	The digest is cached for the process because package source does not
	change while the process runs. Call ``engine_revision.cache_clear()`` in
	a tool that deliberately edits source in place.
	"""
	digest = hashlib.sha256()
	for name in ENGINE_FILES:
		digest.update(name.encode("utf-8"))
		digest.update(b"\0")
		digest.update((PACKAGE_DIR / name).read_bytes())
		digest.update(b"\0")
	return digest.hexdigest()


__all__ = ["ENGINE_FILES", "PACKAGE_DIR", "engine_revision"]
