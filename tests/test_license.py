# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""License and copyright-header checks for the whole repository."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRECTORIES = {
	".claude",
	".git",
	".mypy_cache",
	".ruff_cache",
	".superpowers",
	"__pycache__",
	"_site",
	".venv",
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


UNLICENSE_REVISION = "26b824a42cd8cf14f9b54a8595b701c71b0263f0"


def test_license_unlicense_tree_file_is_gone() -> None:
	assert not (ROOT / "LICENSE-UNLICENSE").exists()


def test_unlicense_history_is_preserved_in_documentation() -> None:
	page = (ROOT / "docs" / "license.md").read_text(encoding="utf-8")
	assert UNLICENSE_REVISION in page
	assert "Unlicense" in page
	assert "public domain" in page
	# The historical grant stays reachable at an immutable revision.
	assert (
		"https://github.com/mthomason/ObjectiveMorality/blob/" + UNLICENSE_REVISION + "/LICENSE"
	) in page


def test_every_python_file_has_the_mit_header() -> None:
	missing: list[str] = []
	for path in python_files():
		lines = path.read_text(encoding="utf-8").splitlines()
		header = lines[:3]
		if SPDX_LINE not in header or COPYRIGHT_LINE not in header:
			missing.append(str(path.relative_to(ROOT)))
	assert not missing, "Missing MIT header in: " + ", ".join(missing)


PUBLIC_DOMAIN_CLAIMS = (
	"spdx-license-identifier: unlicense",
	"released into the public domain",
	"dedicated to the public domain",
	"licensed under the unlicense",
)


def test_current_python_files_do_not_claim_public_domain() -> None:
	# A mention of the removed LICENSE-UNLICENSE filename is not a claim; the
	# release checker legitimately looks for that file in built artifacts.
	offenders: list[str] = []
	for path in python_files():
		if (ROOT / "tests") in path.parents:
			continue
		text = path.read_text(encoding="utf-8").lower()
		if any(claim in text for claim in PUBLIC_DOMAIN_CLAIMS):
			offenders.append(str(path.relative_to(ROOT)))
	assert not offenders, "Current code still claims public domain: " + ", ".join(offenders)
