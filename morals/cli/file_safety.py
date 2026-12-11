# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Fail-closed filesystem identity checks for CLI writes.

These helpers answer three questions about a path: whether it exists, whether
it resolves to the same file as another path, and whether that identity can be
established at all. A check that cannot be completed returns ``UNKNOWN`` rather
than claiming the paths are different, so a caller can refuse a write instead
of treating missing evidence as permission.
"""

import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class FileSafetyError(OSError):
	"""A filesystem safety check could not be completed."""


class PathExistence(Enum):
	"""The observed existence of one path."""

	EXISTS = "exists"
	MISSING = "missing"
	UNKNOWN = "unknown"


class PathRelation(Enum):
	"""The observed identity relation between two paths."""

	SAME = "same"
	DIFFERENT = "different"
	UNKNOWN = "unknown"


@dataclass(frozen=True)
class ExistenceResult:
	"""An existence answer, with detail when it is unknown."""

	state: PathExistence
	detail: str = ""


@dataclass(frozen=True)
class RelationResult:
	"""An identity answer, with detail when it is unknown."""

	relation: PathRelation
	detail: str = ""


def path_existence(path: Path) -> ExistenceResult:
	"""Return whether a path exists without hiding an unexpected OS error.

	``Path.exists()`` reports ``False`` for every ``OSError``. That is correct
	for a genuinely missing file, but it turns a permission or filesystem
	failure into apparent absence. This check keeps the two apart.
	"""
	try:
		os.stat(path)
	except FileNotFoundError:
		return ExistenceResult(PathExistence.MISSING)
	except OSError as error:
		return ExistenceResult(PathExistence.UNKNOWN, f"could not inspect {path}: {error}")
	return ExistenceResult(PathExistence.EXISTS)


def path_relation(first: Path, second: Path) -> RelationResult:
	"""Return whether two paths name the same file, or that it is unknown.

	Resolution plus ``os.path.samefile`` catches symbolic links, hard links,
	and relative-path aliases. An unexpected ``OSError`` or ``RuntimeError``
	while establishing that identity produces ``UNKNOWN``; callers must treat
	that as unsafe rather than as two different files. Python 3.11 and 3.12
	report a circular symbolic link during resolution as ``RuntimeError``.
	"""
	try:
		first_resolved = first.resolve()
	except (OSError, RuntimeError) as error:
		return RelationResult(PathRelation.UNKNOWN, f"could not resolve {first}: {error}")
	try:
		second_resolved = second.resolve()
	except (OSError, RuntimeError) as error:
		return RelationResult(PathRelation.UNKNOWN, f"could not resolve {second}: {error}")
	if first_resolved == second_resolved:
		return RelationResult(PathRelation.SAME)
	first_existence = path_existence(first)
	if first_existence.state is PathExistence.UNKNOWN:
		return RelationResult(PathRelation.UNKNOWN, first_existence.detail)
	second_existence = path_existence(second)
	if second_existence.state is PathExistence.UNKNOWN:
		return RelationResult(PathRelation.UNKNOWN, second_existence.detail)
	if (
		first_existence.state is PathExistence.MISSING
		or second_existence.state is PathExistence.MISSING
	):
		# Distinct resolved paths cannot name the same existing file when one
		# path is genuinely absent.
		return RelationResult(PathRelation.DIFFERENT)
	try:
		same = os.path.samefile(first, second)
	except OSError as error:
		return RelationResult(
			PathRelation.UNKNOWN, f"could not compare {first} and {second}: {error}"
		)
	if same:
		return RelationResult(PathRelation.SAME)
	return RelationResult(PathRelation.DIFFERENT)


def packaged_json_files(directory: Path) -> tuple[Path, ...]:
	"""Return the JSON case files in one packaged case directory.

	A missing directory has no packaged cases to protect. Any other listing
	failure is a safety error: the caller must not assume there are none.
	"""
	try:
		entries = tuple(directory.iterdir())
	except FileNotFoundError:
		return ()
	except OSError as error:
		raise FileSafetyError(f"could not list {directory}: {error}") from error
	return tuple(
		sorted(
			(entry for entry in entries if entry.suffix == ".json"),
			key=lambda entry: entry.name,
		)
	)


__all__ = [
	"ExistenceResult",
	"FileSafetyError",
	"PathExistence",
	"PathRelation",
	"RelationResult",
	"packaged_json_files",
	"path_existence",
	"path_relation",
]
