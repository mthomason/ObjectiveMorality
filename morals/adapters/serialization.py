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
	"""Manages saving and loading MoralContext instances to/from JSON files"""

	def __init__(self, data_dir: Union[str, Path] = "moral_data") -> None:
		self.data_dir = Path(data_dir)
		self.data_dir.mkdir(parents=True, exist_ok=True)

	def save_context(self, context: MoralContext, name: str) -> str:
		"""Save a MoralContext to JSON file."""
		filename = f"{name}.json"
		filepath = self.data_dir / filename
		context_to_json(context, filepath)
		return str(filepath)

	def load_context(self, name: str) -> MoralContext:
		"""Load a MoralContext from JSON file."""
		filename = f"{name}.json"
		filepath = self.data_dir / filename
		return context_from_json(filepath)

	def list_contexts(self) -> list[str]:
		"""List all available MoralContext files in a stable order."""
		return sorted(file.stem for file in self.data_dir.glob("*.json"))

	def context_exists(self, name: str) -> bool:
		"""Check if a MoralContext file exists."""
		return (self.data_dir / f"{name}.json").exists()


__all__ = [
	"JSONEncoder",
	"MoralContextManager",
	"context_from_json",
	"context_to_json",
]
