#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Save and load MoralContext premises as JSON.

The domain objects convert themselves to and from plain dictionaries. This
adapter owns the file I/O and the JSON encoding, so the philosophy modules stay
free of serialization details. The JSON field names and file format are
unchanged from earlier releases.
"""

import json
import os
from enum import Enum
from pathlib import Path
from typing import Any, Union

from ..philosophy.premises import MoralContext


class JSONEncoder(json.JSONEncoder):
	"""Encode enums by name and objects that expose ``to_dict``."""

	def default(self, obj: Any) -> Any:
		if isinstance(obj, Enum):
			return obj.name
		if hasattr(obj, "to_dict"):
			return obj.to_dict()
		return super().default(obj)


def context_to_json(context: MoralContext, filepath: Union[str, Path]) -> None:
	"""Write one context to a JSON file."""
	with open(filepath, "w", encoding="utf-8") as f:
		json.dump(context.to_dict(), f, indent=2, cls=JSONEncoder, ensure_ascii=False)


def context_from_json(filepath: Union[str, Path]) -> MoralContext:
	"""Read one context from a JSON file."""
	with open(filepath, "r", encoding="utf-8") as f:
		data = json.load(f)
	return MoralContext.from_dict(data)


class MoralContextManager:
	"""Manage named MoralContext files inside one data directory.

	A context name is a single filename component, not a path. The manager
	rejects an empty name, directory components, absolute paths, traversal,
	and an existing symlink whose target resolves outside the data directory.
	This is a check at each operation, not a defense against another process
	changing the filesystem concurrently.
	"""

	def __init__(self, data_dir: Union[str, Path] = "moral_data") -> None:
		self.data_dir = Path(data_dir)
		self.data_dir.mkdir(parents=True, exist_ok=True)

	def _named_path(self, name: str) -> Path:
		"""Return the path for a valid name, or raise without touching the disk."""
		if not isinstance(name, str):
			raise TypeError("context name must be a string")
		if not name:
			raise ValueError("context name must not be empty")
		if name in (".", ".."):
			raise ValueError(f"context name {name!r} is not a file name")
		if any(character in name for character in ("/", "\\", "\x00")):
			raise ValueError(
				f"context name {name!r} must be one file name without a path separator"
			)
		if os.path.isabs(name) or os.path.splitdrive(name)[0]:
			raise ValueError(f"context name {name!r} must not be an absolute path")
		filepath = self.data_dir / f"{name}.json"
		try:
			root = self.data_dir.resolve()
			resolved = filepath.resolve(strict=False)
			resolved.relative_to(root)
		except (OSError, RuntimeError, ValueError) as error:
			raise ValueError(
				f"context name {name!r} must stay inside the data directory"
			) from error
		return filepath

	def save_context(self, context: MoralContext, name: str) -> str:
		"""Save a MoralContext to a named JSON file."""
		filepath = self._named_path(name)
		context_to_json(context, filepath)
		return str(filepath)

	def load_context(self, name: str) -> MoralContext:
		"""Load a MoralContext from a named JSON file."""
		filepath = self._named_path(name)
		return context_from_json(filepath)

	def list_contexts(self) -> list[str]:
		"""List named context files in a stable order.

		Files that fail the name or containment contract, including symlinks
		whose targets escape the data directory, are omitted.
		"""
		names: list[str] = []
		for file in self.data_dir.glob("*.json"):
			if not file.is_file():
				continue
			try:
				self._named_path(file.stem)
			except ValueError:
				continue
			names.append(file.stem)
		return sorted(names)

	def context_exists(self, name: str) -> bool:
		"""Check whether a valid named context file exists."""
		return self._named_path(name).exists()


__all__ = [
	"JSONEncoder",
	"MoralContextManager",
	"context_from_json",
	"context_to_json",
]
