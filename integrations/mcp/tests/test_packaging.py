# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Distribution metadata and the read-only implementation boundary."""

import importlib.metadata as metadata
import json
from pathlib import Path

from packaging.requirements import Requirement

import objective_morality_mcp

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path(objective_morality_mcp.__file__).resolve().parent


def test_the_distribution_metadata_pins_the_tested_engine_and_sdk_range() -> None:
	distribution = metadata.distribution("objective-morality-mcp")
	assert distribution.version == objective_morality_mcp.__version__ == "0.1.0"
	requires = [Requirement(item) for item in (distribution.requires or [])]
	by_name = {requirement.name: requirement for requirement in requires}
	assert str(by_name["objective-morality"].specifier) == "==0.10.0"
	mcp_specifier = by_name["mcp"].specifier
	assert mcp_specifier.contains("2.3.0")
	assert mcp_specifier.contains("2.99.0")
	assert not mcp_specifier.contains("3.0.0")
	pydantic_specifier = by_name["pydantic"].specifier
	assert pydantic_specifier.contains("2.0.0")
	assert not pydantic_specifier.contains("3.0.0")
	entry_points = {
		entry.name: entry.value
		for entry in distribution.entry_points
		if entry.group == "console_scripts"
	}
	assert entry_points["objective-morality-mcp"] == "objective_morality_mcp.__main__:main"
	assert (SOURCE / "py.typed").is_file()


def test_the_core_distribution_has_no_required_runtime_dependency() -> None:
	distribution = metadata.distribution("objective-morality")
	required = [
		requirement
		for requirement in (distribution.requires or [])
		if "extra ==" not in requirement
	]
	assert required == []


def test_server_json_matches_the_distribution_and_registry_namespace() -> None:
	document = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
	assert document["name"] == "io.github.mthomason/objective-morality"
	assert document["version"] == objective_morality_mcp.__version__
	package = document["packages"][0]
	assert package["registryType"] == "pypi"
	assert package["identifier"] == "objective-morality-mcp"
	assert package["version"] == objective_morality_mcp.__version__
	assert package["transport"] == {"type": "stdio"}
	assert len(document["description"]) <= 100
	readme = (ROOT / "integrations" / "mcp" / "README.md").read_text(encoding="utf-8")
	assert "mcp-name: io.github.mthomason/objective-morality" in readme


def test_the_server_source_contains_no_file_network_or_process_access() -> None:
	for path in sorted(SOURCE.glob("*.py")):
		text = path.read_text(encoding="utf-8")
		for forbidden in (
			"import socket",
			"import subprocess",
			"import requests",
			"import urllib",
			"open(",
			"Path(",
			".write_text(",
			".write_bytes(",
			"os.system",
		):
			assert forbidden not in text, f"{path.name} contains {forbidden!r}"
