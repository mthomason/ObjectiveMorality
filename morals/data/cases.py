# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read the bundled case files shipped inside the package.

The files live at ``morals/data/cases`` and travel with an installed wheel. Both
helpers use :mod:`importlib.resources`, so they resolve correctly from a source
checkout and from a wheel, regardless of the current working directory.

:func:`load_bundled_case` accepts a bundled *name*, never a filesystem path. Names
are checked against the explicit catalog and a strict stem pattern before any
resource is opened, so a caller cannot use the accessor to read an arbitrary file
or traverse out of the package.
"""

import json
import re
from importlib import resources
from typing import Any

from ..philosophy.premises import MoralContext
from .catalog import BUNDLED_CASES

CASE_SUFFIX = ".json"

# A bundled name is a lowercase snake-case stem. This rejects path separators,
# dots, absolute paths, and traversal before the name is used to build a path.
CASE_NAME_PATTERN = re.compile(r"\A[a-z][a-z0-9_]*\Z")


def _case_directory() -> Any:
	"""Return the bundled case directory as an importlib resource path."""
	return resources.files("morals").joinpath("data").joinpath("cases")


def bundled_case_names() -> list[str]:
	"""Return the stem of every bundled case file, sorted alphabetically."""
	case_directory = _case_directory()
	names: list[str] = []
	for entry in case_directory.iterdir():
		if entry.name.endswith(CASE_SUFFIX):
			names.append(entry.name[: -len(CASE_SUFFIX)])
	return sorted(names)


def load_bundled_case(name: str) -> MoralContext:
	"""Load one bundled case by name (for example ``"trolley_switch"``).

	Only names in the explicit catalog are accepted. A path, a name with a path
	separator or ``..``, and any name outside the catalog raise :class:`ValueError`.
	This check is independent of the CLI's public-case filtering: it protects every
	caller of the public API, not only ``morals run --case``.

	If a catalogued case is missing from the installed package, that is a packaging
	error and raises :class:`FileNotFoundError`.
	"""
	if not isinstance(name, str) or not CASE_NAME_PATTERN.match(name) or name not in BUNDLED_CASES:
		available = ", ".join(BUNDLED_CASES)
		raise ValueError(f"{name!r} is not a bundled case name. Available cases: {available}")
	case_file = _case_directory().joinpath(f"{name}{CASE_SUFFIX}")
	if not case_file.is_file():
		raise FileNotFoundError(
			f"Bundled case {name!r} is in the catalog but missing from the package."
		)
	data: dict[str, Any] = json.loads(case_file.read_text(encoding="utf-8"))
	return MoralContext.from_dict(data)


__all__ = ["CASE_NAME_PATTERN", "bundled_case_names", "load_bundled_case"]
