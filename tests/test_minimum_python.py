# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Ensure every project Python file parses with the supported Python 3.11 syntax."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRECTORIES = {
	".git",
	".mypy_cache",
	".ruff_cache",
	".superpowers",
	"__pycache__",
	"_site",
	"venv",
}


def test_every_python_file_parses_as_python_311() -> None:
	failures: list[str] = []
	for path in sorted(ROOT.rglob("*.py")):
		if any(part in EXCLUDED_DIRECTORIES for part in path.parts):
			continue
		try:
			ast.parse(path.read_text(encoding="utf-8"), filename=str(path), feature_version=(3, 11))
		except SyntaxError as error:
			failures.append(f"{path.relative_to(ROOT)}: {error}")
	assert not failures, "\n".join(failures)
