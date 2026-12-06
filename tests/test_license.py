# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""License and copyright-header checks for the whole repository."""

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
SPDX_LINE = "# SPDX-License-Identifier: MIT"
COPYRIGHT_LINE = "# Copyright (c) 2025-2026 Michael Thomason"


def python_files() -> list[Path]:
	"""Return every project Python file, excluding generated and vendor trees."""
	return sorted(
		path
		for path in ROOT.rglob("*.py")
		if not any(part in EXCLUDED_DIRECTORIES for part in path.parts)
	)


def test_license_is_mit() -> None:
	text = (ROOT / "LICENSE").read_text(encoding="utf-8")
	assert text.startswith("MIT License")
	assert "Copyright (c) 2025-2026 Michael Thomason" in text


def test_unlicense_history_is_preserved() -> None:
	text = (ROOT / "LICENSE-UNLICENSE").read_text(encoding="utf-8")
	assert "This is free and unencumbered software released into the public domain." in text


def test_every_python_file_has_the_mit_header() -> None:
	missing: list[str] = []
	for path in python_files():
		lines = path.read_text(encoding="utf-8").splitlines()
		header = lines[:3]
		if SPDX_LINE not in header or COPYRIGHT_LINE not in header:
			missing.append(str(path.relative_to(ROOT)))
	assert not missing, "Missing MIT header in: " + ", ".join(missing)


def test_current_python_files_do_not_claim_public_domain() -> None:
	offenders: list[str] = []
	for path in python_files():
		if (ROOT / "tests") in path.parents:
			continue
		text = path.read_text(encoding="utf-8").lower()
		if "public domain" in text or "unlicense" in text:
			offenders.append(str(path.relative_to(ROOT)))
	assert not offenders, "Current code still claims public domain: " + ", ".join(offenders)
