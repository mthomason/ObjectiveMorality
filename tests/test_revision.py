# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The engine revision must cover every module that can change a verdict."""

from morals.adapters.revision import ENGINE_FILES, PACKAGE_DIR, engine_revision


def test_engine_files_cover_every_philosophy_module() -> None:
	expected = {
		path.relative_to(PACKAGE_DIR).as_posix()
		for path in (PACKAGE_DIR / "philosophy").rglob("*.py")
	}
	expected.add("adapters/assessment.py")
	expected.add("adapters/serialization.py")
	assert set(ENGINE_FILES) == expected
	assert len(ENGINE_FILES) == len(set(ENGINE_FILES))


def test_engine_files_all_exist() -> None:
	missing = [name for name in ENGINE_FILES if not (PACKAGE_DIR / name).is_file()]
	assert not missing, f"Missing engine source files: {missing}"


def test_engine_revision_is_deterministic_hex() -> None:
	revision = engine_revision()
	assert revision == engine_revision()
	assert len(revision) == 64
	assert all(character in "0123456789abcdef" for character in revision)
