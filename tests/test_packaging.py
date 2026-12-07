# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Packaging and tooling metadata checks."""

import re
from pathlib import Path

import morals

ROOT = Path(__file__).resolve().parents[1]


def _declared_version() -> str:
	text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
	match = re.search(r'^version = "([^"]+)"$', text, re.MULTILINE)
	assert match is not None, "pyproject.toml has no version line"
	return match.group(1)


def test_project_metadata_is_declared() -> None:
	text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
	assert 'name = "objective-morality"' in text
	assert 'requires-python = ">=3.11"' in text
	assert 'license = "MIT"' in text
	assert 'license-files = ["LICENSE"]' in text
	assert 'morals = "morals.cli.main:main"' in text


def test_tabs_are_configured_for_python() -> None:
	pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
	editorconfig = (ROOT / ".editorconfig").read_text(encoding="utf-8")
	assert 'indent-style = "tab"' in pyproject
	assert "[*.py]" in editorconfig
	assert "indent_style = tab" in editorconfig


def test_py_typed_marker_exists() -> None:
	assert (ROOT / "morals" / "py.typed").is_file()


def test_version_is_exported_and_matches_pyproject() -> None:
	assert morals.__version__ == _declared_version()
