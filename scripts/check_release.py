#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Validate a release version and the built distribution artifacts.

This is a small, dependency-free guard used locally and by the release
workflow. It never builds, publishes, or tags anything; it only reads.

Two modes:

``python3 -m scripts.check_release --version 0.5.0``
	Checks that the requested version, ``morals.__version__``, and the
	``version`` in ``pyproject.toml`` all agree.

``python3 -m scripts.check_release --check-dist WHEEL SDIST``
	Checks the built wheel and source distribution: name, version, Python
	compatibility, MIT metadata and license file, no mandatory runtime
	dependencies, every first-party Python module, both bundled case
	directories (the legacy complete cases and the keyed 0.8 case documents),
	the typing marker, and the absence of local-only files. Each
	``Requires-Dist`` marker is evaluated for every supported Python version
	and platform, so an optional dev/build extra is accepted while any
	dependency required by a default install is rejected.
"""

import argparse
import email.message
import email.parser
import re
import tarfile
import zipfile
from pathlib import Path
from typing import Optional, Sequence

from packaging.markers import UndefinedEnvironmentName, default_environment
from packaging.requirements import InvalidRequirement, Requirement

from morals import __version__
from morals.data.document_cases import BUNDLED_DOCUMENT_CASES, NONPUBLIC_DOCUMENT_CASES

ROOT = Path(__file__).resolve().parents[1]
DISTRIBUTION_NAME = "objective-morality"
EXPECTED_REQUIRES_PYTHON = ">=3.11"
EXPECTED_LICENSE = "MIT"
SUPPORTED_PYTHON_VERSIONS = ("3.11", "3.12", "3.13", "3.14", "3.15")
DOCUMENT_CASE_DIRECTORY = "morals/data/cases_v2"

# The suicide reconstruction ships as package data for regression, but it is
# catalogued separately and is never a public case. The release check expects
# it so a wheel with a complete, deliberate document set passes; an unexpected
# extra JSON file still fails.
PACKAGED_DOCUMENT_CASES = BUNDLED_DOCUMENT_CASES + NONPUBLIC_DOCUMENT_CASES

FORBIDDEN_PATH_PARTS = {
	".claude-plugin",
	".mypy_cache",
	".obsidian",
	".pytest_cache",
	".ruff_cache",
	".superpowers",
	".vscode",
	"__pycache__",
	"build",
	"dist",
	"integrations",
	"plugins",
	"venv",
}
FORBIDDEN_PATH_TEXT = ("docs/superpowers", "server.json")
FORBIDDEN_SUFFIXES = (".pyc", ".pyo", ".pyd")


def _declared_version() -> Optional[str]:
	"""Return the version declared in pyproject.toml, if it can be read."""
	text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
	match = re.search(r'^version = "([^"]+)"$', text, re.MULTILINE)
	if match is None:
		return None
	return match.group(1)


def packaged_python_modules() -> tuple[str, ...]:
	"""Return every first-party module path a distribution must carry.

	The expected set is read from the source tree rather than hard-coded, so a
	new engine, adapter, or analysis module is covered as soon as it is added.
	"""
	modules: list[str] = []
	for path in sorted((ROOT / "morals").rglob("*.py")):
		if "__pycache__" in path.parts:
			continue
		modules.append(path.relative_to(ROOT).as_posix())
	return tuple(modules)


def _format_items(items: Sequence[str], limit: int = 8) -> str:
	"""Format a list for a failure message without dumping an unbounded set."""
	shown = ", ".join(items[:limit])
	if len(items) > limit:
		shown += f", and {len(items) - limit} more"
	return shown


def _module_problems(packaged: set[str], label: str) -> list[str]:
	"""Report every first-party module missing from the artifact."""
	missing = sorted(set(packaged_python_modules()) - packaged)
	if not missing:
		return []
	return [f"{label}: missing Python modules: {_format_items(missing)}."]


def _case_problems(
	packaged: set[str],
	expected_names: tuple[str, ...],
	directory: str,
	label: str,
	description: str,
	reject_extra: bool,
) -> list[str]:
	"""Report missing or unexpected bundled case files in one directory."""
	expected = {f"{directory}/{name}.json" for name in expected_names}
	found = {
		name for name in packaged if name.startswith(f"{directory}/") and name.endswith(".json")
	}
	problems: list[str] = []
	missing = sorted(expected - found)
	if missing:
		problems.append(f"{label}: missing bundled {description}: {_format_items(missing)}.")
	if reject_extra:
		extra = sorted(found - expected)
		if extra:
			problems.append(f"{label}: unexpected case files: {_format_items(extra)}.")
	return problems


def check_version(expected: str) -> list[str]:
	"""Return every disagreement between the requested, runtime, and declared versions."""
	problems: list[str] = []
	if __version__ != expected:
		problems.append(f"morals.__version__ is {__version__!r}, expected {expected!r}.")
	declared = _declared_version()
	if declared is None:
		problems.append("pyproject.toml has no version line.")
	elif declared != expected:
		problems.append(f"pyproject.toml version is {declared!r}, expected {expected!r}.")
	return problems


def _read_metadata(archive: zipfile.ZipFile) -> Optional[email.message.Message]:
	"""Return the parsed wheel METADATA, or None if it is missing."""
	members = [
		name for name in archive.namelist() if re.match(r"^[^/]+\.dist-info/METADATA$", name)
	]
	if not members:
		return None
	text = archive.read(members[0]).decode("utf-8")
	return email.parser.Parser().parsestr(text)


SUPPORTED_PLATFORMS = (
	("linux", "posix", "Linux"),
	("darwin", "posix", "Darwin"),
	("win32", "nt", "Windows"),
)


def _applies_to_default_install(
	requirement: Requirement, version: str, platform: tuple[str, str, str]
) -> bool:
	"""Return whether the requirement applies without any optional extra.

	A marker such as ``extra == "dev"`` is optional, but ``extra == "dev" or
	python_version >= "3.11"`` is not: the second alternative holds in a default
	install. Evaluate the actual marker for every supported Python version and
	platform rather than guessing from its text.
	"""
	if requirement.marker is None:
		return True
	sys_platform, os_name, platform_system = platform
	environment = default_environment()
	environment["extra"] = ""
	environment["python_version"] = version
	environment["python_full_version"] = f"{version}.0"
	environment["sys_platform"] = sys_platform
	environment["os_name"] = os_name
	environment["platform_system"] = platform_system
	return bool(requirement.marker.evaluate(environment))


def _dependency_problems(metadata: email.message.Message, label: str) -> list[str]:
	"""Report invalid requirements and any dependency required by default."""
	problems: list[str] = []
	for value in metadata.get_all("Requires-Dist", []):
		try:
			requirement = Requirement(value)
		except InvalidRequirement as error:
			problems.append(f"{label}: invalid Requires-Dist {value!r}: {error}.")
			continue
		try:
			required_by_default = any(
				_applies_to_default_install(requirement, version, platform)
				for version in SUPPORTED_PYTHON_VERSIONS
				for platform in SUPPORTED_PLATFORMS
			)
		except (UndefinedEnvironmentName, ValueError) as error:
			problems.append(f"{label}: cannot evaluate the marker in {value!r}: {error}.")
			continue
		if required_by_default:
			problems.append(f"{label}: runtime dependency required by default: {value!r}.")
	return problems


def _check_common_metadata(metadata: email.message.Message, version: str, label: str) -> list[str]:
	"""Check the metadata every distribution must carry."""
	problems: list[str] = []
	name = metadata.get("Name")
	if name != DISTRIBUTION_NAME:
		problems.append(f"{label}: Name is {name!r}, expected {DISTRIBUTION_NAME!r}.")
	found_version = metadata.get("Version")
	if found_version != version:
		problems.append(f"{label}: Version is {found_version!r}, expected {version!r}.")
	requires_python = metadata.get("Requires-Python")
	if requires_python != EXPECTED_REQUIRES_PYTHON:
		problems.append(
			f"{label}: Requires-Python is {requires_python!r}, "
			f"expected {EXPECTED_REQUIRES_PYTHON!r}."
		)
	license_expression = metadata.get("License-Expression") or metadata.get("License")
	if license_expression != EXPECTED_LICENSE:
		problems.append(
			f"{label}: license metadata is {license_expression!r}, expected {EXPECTED_LICENSE!r}."
		)
	problems.extend(_dependency_problems(metadata, label))
	return problems


def check_wheel(path: Path, version: str) -> list[str]:
	"""Return every problem found in a built wheel."""
	problems: list[str] = []
	expected_suffix = f"-{version}-py3-none-any.whl"
	if not path.name.endswith(expected_suffix):
		problems.append(
			f"{path.name}: expected a pure-Python wheel ending with {expected_suffix!r}."
		)
	with zipfile.ZipFile(path) as archive:
		metadata = _read_metadata(archive)
		if metadata is None:
			return problems + [f"{path.name}: no *.dist-info/METADATA file."]
		problems.extend(_check_common_metadata(metadata, version, path.name))

		names = archive.namelist()
		packaged = set(names)
		license_files = [name for name in names if name.endswith("/LICENSE")]
		if not license_files:
			problems.append(f"{path.name}: no LICENSE file is packaged.")
		if any(name.endswith("/LICENSE-UNLICENSE") for name in names):
			problems.append(f"{path.name}: the removed LICENSE-UNLICENSE file is still packaged.")
		if "morals/py.typed" not in packaged:
			problems.append(f"{path.name}: morals/py.typed is missing.")

		problems.extend(_module_problems(packaged, path.name))
		if any(
			name.startswith("morals/data/cases/") or name == "morals/data/cases.py"
			for name in packaged
		):
			problems.append(f"{path.name}: the retired legacy bundled cases are still packaged.")
		problems.extend(
			_case_problems(
				packaged,
				PACKAGED_DOCUMENT_CASES,
				DOCUMENT_CASE_DIRECTORY,
				path.name,
				"document cases",
				reject_extra=True,
			)
		)
	return problems


def _sdist_members(path: Path) -> tuple[str, list[str]]:
	"""Return the sdist's top-level directory and its member paths."""
	with tarfile.open(path) as archive:
		names = archive.getnames()
	if not names:
		return "", []
	top_level = names[0].split("/", 1)[0]
	return top_level, names


def check_sdist(path: Path, version: str) -> list[str]:
	"""Return every problem found in a built source distribution."""
	problems: list[str] = []
	expected_name = f"{DISTRIBUTION_NAME.replace('-', '_')}-{version}.tar.gz"
	if path.name != expected_name:
		problems.append(f"{path.name}: expected the sdist name {expected_name!r}.")
	top_level, names = _sdist_members(path)
	if not top_level:
		return problems + [f"{path.name}: the sdist is empty."]

	relative = [name.split("/", 1)[1] for name in names if "/" in name]
	required = [
		"README.md",
		"LICENSE",
		"pyproject.toml",
		"morals/__init__.py",
		"morals/py.typed",
		"morals/_version.py",
	]
	for required_path in required:
		if required_path not in relative:
			problems.append(f"{path.name}: missing {required_path}.")

	if any(part == "LICENSE-UNLICENSE" for part in (item.split("/")[-1] for item in relative)):
		problems.append(f"{path.name}: the removed LICENSE-UNLICENSE file is still packaged.")

	packaged = set(relative)
	problems.extend(_module_problems(packaged, path.name))
	if any(
		name.startswith("morals/data/cases/") or name == "morals/data/cases.py" for name in packaged
	):
		problems.append(f"{path.name}: the retired legacy bundled cases are still packaged.")
	problems.extend(
		_case_problems(
			packaged,
			PACKAGED_DOCUMENT_CASES,
			DOCUMENT_CASE_DIRECTORY,
			path.name,
			"document cases",
			reject_extra=False,
		)
	)

	for item in relative:
		parts = item.split("/")
		if FORBIDDEN_PATH_PARTS.intersection(parts):
			problems.append(f"{path.name}: includes local-only path {item}.")
		if any(text in item for text in FORBIDDEN_PATH_TEXT):
			problems.append(f"{path.name}: includes local-only path {item}.")
		if item.endswith(FORBIDDEN_SUFFIXES):
			problems.append(f"{path.name}: includes a compiled artifact {item}.")

	# The source distribution's own metadata sits in an .egg-info directory
	# generated by setuptools. It is legitimate and is not flagged.
	metadata_path = f"{top_level}/{DISTRIBUTION_NAME.replace('-', '_')}.egg-info/PKG-INFO"
	if metadata_path not in names:
		problems.append(f"{path.name}: no PKG-INFO metadata.")
	else:
		with tarfile.open(path) as archive:
			member = archive.extractfile(metadata_path)
			if member is None:
				problems.append(f"{path.name}: PKG-INFO cannot be read.")
			else:
				metadata = email.parser.Parser().parsestr(member.read().decode("utf-8"))
				problems.extend(_check_common_metadata(metadata, version, path.name))
	return problems


def _build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(
		description="Validate a release version or built distribution artifacts."
	)
	group = parser.add_mutually_exclusive_group(required=True)
	group.add_argument(
		"--version",
		metavar="VERSION",
		help="Check that VERSION matches morals.__version__ and pyproject.toml.",
	)
	group.add_argument(
		"--check-dist",
		nargs=2,
		metavar=("WHEEL", "SDIST"),
		help="Check the built wheel and source distribution.",
	)
	return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
	"""Run the requested check and return a process exit code."""
	args = _build_parser().parse_args(argv)

	if args.version is not None:
		problems = check_version(args.version)
		label = f"Version {args.version}"
	else:
		wheel = Path(args.check_dist[0])
		sdist = Path(args.check_dist[1])
		problems = []
		for path in (wheel, sdist):
			if not path.is_file():
				problems.append(f"Artifact not found: {path}")
		if not problems:
			problems = check_wheel(wheel, __version__) + check_sdist(sdist, __version__)
		label = f"Distribution artifacts ({wheel.name}, {sdist.name})"

	if problems:
		print(f"{label} failed:")
		for problem in problems:
			print(f"  {problem}")
		return 1
	print(f"{label}: passed all checks.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
