# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read the bundled case files shipped inside the package.

The files live at ``morals/data/cases`` and travel with an installed wheel. Both
helpers use :mod:`importlib.resources`, so they resolve correctly from a source
checkout and from a wheel, regardless of the current working directory.
"""

import json
from importlib import resources
from typing import Any

from ..philosophy.premises import MoralContext

CASE_SUFFIX = ".json"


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
	"""Load one bundled case by stem (for example ``"trolley_switch"``).

	Raises :class:`FileNotFoundError` with the available names when the case does
	not exist, so callers can show a useful discovery message to a student or agent.
	"""
	case_directory = _case_directory()
	case_file = case_directory.joinpath(f"{name}{CASE_SUFFIX}")
	if not case_file.is_file():
		available = ", ".join(bundled_case_names())
		raise FileNotFoundError(
			f"Bundled case {name!r} was not found. Available cases: {available}"
		)
	data: dict[str, Any] = json.loads(case_file.read_text(encoding="utf-8"))
	return MoralContext.from_dict(data)


__all__ = ["bundled_case_names", "load_bundled_case"]
