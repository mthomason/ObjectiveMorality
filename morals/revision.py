# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A deterministic revision identifier for the engine source.

The package version changes on releases. The revision changes whenever any
engine source file changes, which lets an audit record name the exact code
that produced its verdicts even between releases.
"""

import hashlib
from pathlib import Path

ENGINE_FILES = (
	"abc_enum.py",
	"moral_context.py",
	"moral_engine.py",
	"moral_json.py",
	"moral_value.py",
)


def engine_revision() -> str:
	"""Return a SHA-256 digest over the engine source files in a fixed order."""
	package_dir = Path(__file__).resolve().parent
	digest = hashlib.sha256()
	for name in ENGINE_FILES:
		digest.update(name.encode("utf-8"))
		digest.update(b"\0")
		digest.update((package_dir / name).read_bytes())
		digest.update(b"\0")
	return digest.hexdigest()


__all__ = ["ENGINE_FILES", "engine_revision"]
