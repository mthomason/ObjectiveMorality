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

# Every philosophy module, including its package initializers, plus the JSON
# adapter that turns stored premises into context objects. Provider policy,
# revision tracking, and the CLI are deliberately excluded: they cannot change
# a verdict. tests/test_revision.py fails if a new philosophy module is missed.
ENGINE_FILES = (
	"adapters/assessment.py",
	"adapters/serialization.py",
	"philosophy/__init__.py",
	"philosophy/assessment.py",
	"philosophy/base.py",
	"philosophy/consistency.py",
	"philosophy/contracts.py",
	"philosophy/engine.py",
	"philosophy/execution.py",
	"philosophy/expanded_registry.py",
	"philosophy/premise_views.py",
	"philosophy/premises.py",
	"philosophy/registry.py",
	"philosophy/runner.py",
	"philosophy/traditions/__init__.py",
	"philosophy/traditions/aristotelian.py",
	"philosophy/traditions/buddhist.py",
	"philosophy/traditions/confucian.py",
	"philosophy/traditions/contractualist.py",
	"philosophy/traditions/ethics_of_care.py",
	"philosophy/traditions/kantian.py",
	"philosophy/traditions/mohist.py",
	"philosophy/traditions/natural_law.py",
	"philosophy/traditions/nietzschean.py",
	"philosophy/traditions/rawlsian.py",
	"philosophy/traditions/rossian.py",
	"philosophy/traditions/stoic.py",
	"philosophy/traditions/ubuntu.py",
	"philosophy/traditions/utilitarian.py",
	"philosophy/values.py",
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
