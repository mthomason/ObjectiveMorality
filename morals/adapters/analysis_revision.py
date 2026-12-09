#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A deterministic revision identifier for the analysis algorithms.

``engine_revision()`` identifies the philosophical rule source. This separate
digest identifies the computation algorithms, the analysis adapter bridge, the
sufficiency orchestration, and the symbolic manifest that together produce a
sufficiency result. It is not a signature or authentication: it identifies file
contents, and it assumes a trusted installation whose source does not change
during the process.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parents[1]

ANALYSIS_REVISION_SCOPE = "analysis_sources_and_symbolic_manifest"

# Fixed, reviewable order. This list is deliberately separate from ENGINE_FILES:
# philosophy source is covered by ``engine_revision()``. It includes this file so
# a change to the list or digest convention changes the analysis identity.
ANALYSIS_FILES = (
	"adapters/analysis_revision.py",
	"adapters/declared_domains.py",
	"adapters/engine_adapter.py",
	"adapters/explanations.py",
	"adapters/profile.py",
	"adapters/sufficiency.py",
	"adapters/symbolic_manifest.py",
	"computation/__init__.py",
	"computation/acquisition.py",
	"computation/budget.py",
	"computation/classifier.py",
	"computation/domain.py",
	"computation/profile.py",
	"computation/proofs.py",
	"computation/reasons.py",
	"computation/relevance.py",
	"computation/space.py",
	"computation/types.py",
	"computation/validation.py",
	"computation/values.py",
)


@lru_cache(maxsize=1)
def analysis_revision() -> str:
	"""Return a SHA-256 digest over the analysis source files in fixed order.

	The digest is cached for the process because package source does not change
	while the process runs. Call ``analysis_revision.cache_clear()`` in a tool
	that deliberately edits source in place.
	"""
	digest = hashlib.sha256()
	for name in ANALYSIS_FILES:
		digest.update(name.encode("utf-8"))
		digest.update(b"\0")
		digest.update((PACKAGE_DIR / name).read_bytes())
		digest.update(b"\0")
	return digest.hexdigest()


__all__ = [
	"ANALYSIS_FILES",
	"ANALYSIS_REVISION_SCOPE",
	"PACKAGE_DIR",
	"analysis_revision",
]
