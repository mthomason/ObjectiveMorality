# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Packaging and tooling metadata checks."""

import re
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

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


def _archive_names(path: Path) -> list[str]:
	"""Return every member name in an sdist or wheel."""
	if path.suffix == ".whl":
		with zipfile.ZipFile(path) as archive:
			return archive.namelist()
	with tarfile.open(path) as archive:
		return archive.getnames()


def _relative_names(path: Path, names: list[str]) -> list[str]:
	"""Strip the sdist's single top-level directory before checking paths."""
	if path.suffix == ".whl" or not names:
		return names
	prefix = names[0].split("/", 1)[0] + "/"
	return [name[len(prefix) :] if name.startswith(prefix) else name for name in names]


def test_sdist_leak_detection_sees_paths_below_the_top_level() -> None:
	names = [
		"objective_morality-0.10.0/morals/__init__.py",
		"objective_morality-0.10.0/integrations/mcp/pyproject.toml",
	]
	relative = _relative_names(Path("objective_morality-0.10.0.tar.gz"), names)
	assert any(name.startswith("integrations/") for name in relative)


def test_core_distributions_exclude_the_agent_integrations(tmp_path: Path) -> None:
	"""The core wheel and sdist stay independent of the MCP server package."""
	pytest.importorskip("build.__main__")
	completed = subprocess.run(
		[
			sys.executable,
			"-m",
			"build",
			"--sdist",
			"--wheel",
			"--no-isolation",
			"--outdir",
			str(tmp_path),
		],
		cwd=ROOT,
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr
	artifacts = sorted(tmp_path.iterdir())
	sdists = [path for path in artifacts if path.suffix == ".gz"]
	wheels = [path for path in artifacts if path.suffix == ".whl"]
	assert len(sdists) == 1
	assert len(wheels) == 1
	for artifact in (sdists[0], wheels[0]):
		names = _relative_names(artifact, _archive_names(artifact))
		assert not any(name.startswith(("integrations/", "plugins/")) for name in names)
		assert not any(name.endswith("server.json") for name in names)
		assert not any(".claude-plugin" in name or ".vscode" in name for name in names)
		assert any(name.endswith("morals/data/cases_v2/trolley_switch.json") for name in names)
		assert not any(name.startswith(("docs/", "venv/", "build/", "dist/")) for name in names)
