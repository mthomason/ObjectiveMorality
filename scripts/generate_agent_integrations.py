#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generate the native agent manifests from one launch specification.

The committed Claude Code marketplace and plugin, the OpenAI Codex portable
plugin, the VS Code fallback configuration, and the MCP Registry metadata all
come from ``integrations/launch.json`` and the shared skills in
``integrations/workflows/skills``. Editing a generated file by hand is a
mistake: change the launch specification or the shared skill, then run this
script.

``--check`` fails when a generated file is stale. ``--local-python`` writes a
separate, git-ignored test tree under ``build/agent-integrations`` that points
at an absolute local interpreter, so a pre-publication client test never
rewrites the production manifests.
"""

import argparse
import io
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
LAUNCH_PATH = ROOT / "integrations" / "launch.json"
SKILLS_SOURCE_DIR = ROOT / "integrations" / "workflows" / "skills"
LAUNCHER_SOURCE_DIR = ROOT / "integrations" / "mcp_launcher"
PLUGIN_DIR = ROOT / "plugins" / "objective-morality"
CODEX_PLUGIN_DIR = ROOT / "plugins" / "objective-morality-codex"
LOCAL_BUILD_DIR = ROOT / "build" / "agent-integrations"
LOCAL_MARKER = ".objective-morality-generated"
BUNDLE_DIRECTORY = PLUGIN_DIR / "mcp"

SKILL_NAMES: tuple[str, ...] = ("demo", "interview", "what-if")

REPOSITORY_URL = "https://github.com/mthomason/ObjectiveMorality"
GUIDE_URL = "https://om.everydayapps.com/agents/"
SERVER_README_MARKER = "mcp-name: io.github.mthomason/objective-morality"
PLUGIN_ICON_SOURCE = ROOT / "docs" / "assets" / "images" / "logo.png"


def _json_text(value: Any) -> str:
	"""Return deterministic, readable JSON with a trailing newline."""
	return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def _read_version(path: Path) -> str:
	"""Read one version assignment without importing the package."""
	match = re.search(r'^__version__ = "([^"]+)"$', path.read_text(encoding="utf-8"), re.M)
	if match is None:
		raise SystemExit(f"Cannot find __version__ in {path}")
	return match.group(1)


def _read_pyproject_version(path: Path) -> str:
	"""Read the project version from a pyproject.toml file."""
	text = path.read_text(encoding="utf-8")
	match = re.search(r'^version = "([^"]+)"$', text, re.M)
	if match is None:
		raise SystemExit(f"Cannot find project version in {path}")
	return match.group(1)


def _read_core_dependency(path: Path) -> str:
	"""Read the exact objective-morality pin from the server pyproject."""
	text = path.read_text(encoding="utf-8")
	match = re.search(r'"objective-morality==([^"]+)"', text)
	if match is None:
		raise SystemExit(f"Server package does not pin an exact engine version in {path}")
	return match.group(1)


def _load_launch() -> dict[str, Any]:
	"""Load and validate the one launch specification."""
	launch = json.loads(LAUNCH_PATH.read_text(encoding="utf-8"))
	if not isinstance(launch, dict):
		raise SystemExit("integrations/launch.json must contain a JSON object")
	return launch


def _validate_versions(launch: dict[str, Any]) -> None:
	"""Fail when a version or pin disagrees with the launch specification."""
	server = launch["server"]
	plugin = launch["plugin"]
	server_version = _read_version(
		ROOT / "integrations" / "mcp" / "src" / "objective_morality_mcp" / "_version.py"
	)
	server_pyproject_version = _read_pyproject_version(
		ROOT / "integrations" / "mcp" / "pyproject.toml"
	)
	engine_version = _read_version(ROOT / "morals" / "_version.py")
	engine_pyproject_version = _read_pyproject_version(ROOT / "pyproject.toml")
	pinned_engine = _read_core_dependency(ROOT / "integrations" / "mcp" / "pyproject.toml")
	problems: list[str] = []
	if server_version != server["version"]:
		problems.append(
			f"server _version.py is {server_version}, launch.json says {server['version']}"
		)
	if server_pyproject_version != server["version"]:
		problems.append(
			f"server pyproject is {server_pyproject_version}, launch.json says {server['version']}"
		)
	if not isinstance(plugin.get("version"), str) or not plugin["version"]:
		problems.append("plugin version must be a non-empty string")
	if engine_version != server["engine_version"]:
		problems.append(
			f"core _version.py is {engine_version}, launch.json says {server['engine_version']}"
		)
	if engine_pyproject_version != engine_version:
		problems.append(
			f"core pyproject is {engine_pyproject_version}, core _version.py is {engine_version}"
		)
	if pinned_engine != engine_version:
		problems.append(
			f"server pins objective-morality=={pinned_engine}, core version is {engine_version}"
		)
	readme = (ROOT / "integrations" / "mcp" / "README.md").read_text(encoding="utf-8")
	if SERVER_README_MARKER not in readme:
		problems.append(
			f"integrations/mcp/README.md must contain the registry marker "
			f"{SERVER_README_MARKER!r} for PyPI ownership verification"
		)
	launcher = launch.get("launcher", {})
	if not isinstance(launcher.get("minimum_python"), list):
		problems.append("launcher.minimum_python must be a list")
	if not isinstance(launcher.get("startup_wait_seconds"), int):
		problems.append("launcher.startup_wait_seconds must be an integer")
	bundle_name = launcher.get("bundle_name")
	if not isinstance(bundle_name, str) or not bundle_name.endswith(".mcpb"):
		problems.append("launcher.bundle_name must end with .mcpb")
	for name in (
		"check_python.py",
		"objective_morality_launcher.py",
		"launch.sh",
		"launch.cmd",
		"requirements.lock",
	):
		if not (LAUNCHER_SOURCE_DIR / name).is_file():
			problems.append(f"launcher source is missing: integrations/mcp_launcher/{name}")
	lock_pins = _read_lock_pins(LAUNCHER_SOURCE_DIR / "requirements.lock")
	for name, expected_version in (
		("objective-morality-mcp", server["version"]),
		("objective-morality", engine_version),
	):
		if lock_pins.get(name) != expected_version:
			problems.append(
				f"launcher lock pins {name}=={lock_pins.get(name)}, expected {expected_version}"
			)
	constraint_pins = _read_lock_pins(ROOT / "integrations" / "mcp" / "constraints-runtime-ci.txt")
	for name, constrained_version in sorted(constraint_pins.items()):
		locked_version = lock_pins.get(name)
		if locked_version is None:
			problems.append(f"launcher lock is missing the CI-constrained {name}")
		elif locked_version != constrained_version:
			problems.append(
				f"launcher lock has {name}=={locked_version}, "
				f"CI constraints say {constrained_version}"
			)
	if problems:
		raise SystemExit("Version mismatch:\n- " + "\n- ".join(problems))


def _read_lock_pins(path: Path) -> dict[str, str]:
	"""Return the exact pins in a requirements or constraints file."""
	pins: dict[str, str] = {}
	if not path.is_file():
		return pins
	for line in path.read_text(encoding="utf-8").splitlines():
		stripped = line.strip()
		if not stripped or stripped.startswith("#"):
			continue
		match = re.match(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)", stripped)
		if match is None:
			continue
		pins[match.group(1).lower().replace("_", "-")] = match.group(2)
	return pins


def _launch_command(launch: dict[str, Any], local_python: Optional[Path]) -> dict[str, Any]:
	"""Return the stdio launch command for production or a local test."""
	if local_python is None:
		return dict(launch["launch"]["published"])
	return {"command": str(local_python), "args": ["-m", "objective_morality_mcp"]}


def _claude_mcp_document(launch: dict[str, Any], local_python: Optional[Path]) -> dict[str, Any]:
	"""Return a Claude plugin ``.mcp.json`` document."""
	return {
		"mcpServers": {
			launch["server"]["name"]: _launch_command(launch, local_python),
		}
	}


def _codex_mcp_document(launch: dict[str, Any], local_python: Optional[Path]) -> dict[str, Any]:
	"""Return a Codex portable plugin ``mcp.json`` document."""
	command = _launch_command(launch, local_python)
	return {
		"$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
		"mcpServers": {
			launch["server"]["name"]: {
				"type": "stdio",
				"command": command["command"],
				"args": command["args"],
			}
		},
	}


def _vscode_mcp_document(launch: dict[str, Any], local_python: Optional[Path]) -> dict[str, Any]:
	"""Return the legacy VS Code workspace MCP configuration."""
	command = _launch_command(launch, local_python)
	return {
		"servers": {
			launch["server"]["name"]: {
				"type": "stdio",
				"command": command["command"],
				"args": command["args"],
			}
		}
	}


def _plugin_manifest(
	launch: dict[str, Any],
	*,
	codex: bool,
	with_bundle: bool = False,
) -> dict[str, Any]:
	"""Return the Claude or Codex plugin identity manifest."""
	plugin = launch["plugin"]
	manifest: dict[str, Any] = {}
	if codex:
		manifest["$schema"] = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
	manifest.update(
		{
			"name": plugin["name"],
			"version": plugin["version"],
			"description": plugin["description"],
			"author": {"name": "Michael Thomason"},
			"homepage": GUIDE_URL,
			"repository": REPOSITORY_URL,
			"license": "MIT",
			"keywords": ["ethics", "philosophy", "mcp", "moral-reasoning", "guardrail"],
		}
	)
	if not codex:
		# Claude Code reads displayName, network, engines, and mcpServers;
		# Codex's portable schema does not.
		manifest = {
			"name": manifest["name"],
			"displayName": plugin["display_name"],
			**{key: value for key, value in manifest.items() if key != "name"},
			"engines": {"claude-code": ">=2.1.328"},
			"network": {
				"hosts": [
					"pypi.org",
					"files.pythonhosted.org",
					"github.com",
					"objects.githubusercontent.com",
					"release-assets.githubusercontent.com",
				]
			},
		}
		if with_bundle:
			manifest["mcpServers"] = "./mcp/" + launch["launcher"]["bundle_name"]
	return manifest


def _bundle_manifest(launch: dict[str, Any]) -> dict[str, Any]:
	"""Return the MCPB manifest for the Claude Code plugin bundle."""
	plugin = launch["plugin"]
	return {
		"$schema": (
			"https://raw.githubusercontent.com/modelcontextprotocol/mcpb/main/"
			"schemas/mcpb-manifest-v0.4.schema.json"
		),
		"manifest_version": "0.4",
		"name": launch["server"]["name"],
		"display_name": plugin["display_name"],
		"version": plugin["version"],
		"description": launch["registry"]["description"],
		"author": {"name": "Michael Thomason"},
		"homepage": GUIDE_URL,
		"repository": {"type": "git", "url": REPOSITORY_URL},
		"license": "MIT",
		"server": {
			# MCPB's type is informational: the launch always comes from
			# mcp_config. Claude Code 2.1.346 rejects the MCPB 0.4 "uv" type,
			# so the bundle supplies a platform wrapper instead.
			"type": "python",
			"entry_point": "launcher/objective_morality_launcher.py",
			"mcp_config": {
				"command": "/bin/sh",
				"args": ["${__dirname}/launcher/launch.sh"],
				"platform_overrides": {
					"win32": {
						"command": "cmd",
						# /s strips the outer quotes that the host adds around a
						# path containing spaces. Keep /c and prefix call so cmd
						# resolves the quoted batch path itself.
						"args": ["/d", "/c", "call", "${__dirname}/launcher/launch.cmd"],
					}
				},
			},
		},
		"compatibility": {"platforms": ["darwin", "win32", "linux"]},
	}


def _launcher_config(launch: dict[str, Any]) -> dict[str, Any]:
	"""Return the configuration read by the provisioning launcher."""
	server = launch["server"]
	launcher = launch["launcher"]
	return {
		"server_distribution": server["distribution"],
		"server_version": server["version"],
		"engine_distribution": server["engine_distribution"],
		"engine_version": server["engine_version"],
		"lock_file": "requirements.lock",
		"minimum_python": launcher["minimum_python"],
		"startup_wait_seconds": launcher["startup_wait_seconds"],
	}


def _zip_bytes(files: dict[str, bytes]) -> bytes:
	"""Return a platform-independent zip archive for the named files.

	Stored entries avoid zlib implementation differences between platforms,
	and a fixed Unix creator system avoids the ``create_system`` byte that
	``ZipInfo`` otherwise derives from the running platform. The archive is
	only about 35 KiB larger and remains a valid MCP bundle.
	"""
	buffer = io.BytesIO()
	with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
		for name in sorted(files):
			entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
			entry.compress_type = zipfile.ZIP_STORED
			entry.create_system = 3
			entry.external_attr = 0o644 << 16
			archive.writestr(entry, files[name])
	return buffer.getvalue()


def _canonical_text(path: Path, *, crlf: bool = False) -> bytes:
	"""Return text encoded with one platform-independent line ending.

	Git may check out a text file with CRLF on Windows. The bundle must not
	depend on the checkout's line endings, and a Windows batch file must ship
	with CRLF because cmd.exe is unreliable with LF-only batch files.
	"""
	text = path.read_text(encoding="utf-8")
	if crlf:
		return text.replace("\n", "\r\n").encode("utf-8")
	return text.encode("utf-8")


def _bundle_bytes(
	launch: dict[str, Any],
	launcher_source_dir: Optional[Path] = None,
) -> bytes:
	"""Return the complete MCP bundle for the Claude Code plugin."""
	source_dir = launcher_source_dir or LAUNCHER_SOURCE_DIR
	files: dict[str, bytes] = {
		"manifest.json": _json_text(_bundle_manifest(launch)).encode("utf-8"),
		"LICENSE": _canonical_text(ROOT / "LICENSE"),
		"launcher/config.json": _json_text(_launcher_config(launch)).encode("utf-8"),
		"launcher/server-spec.txt": (
			f"{launch['server']['distribution']}=={launch['server']['version']}\n"
		).encode("utf-8"),
	}
	for name in (
		"check_python.py",
		"objective_morality_launcher.py",
		"launch.sh",
		"requirements.lock",
	):
		files["launcher/" + name] = _canonical_text(source_dir / name)
	files["launcher/launch.cmd"] = _canonical_text(source_dir / "launch.cmd", crlf=True)
	return _zip_bytes(files)


def _marketplace_document(
	launch: dict[str, Any],
	*,
	marketplace_name: Optional[str] = None,
) -> dict[str, Any]:
	"""Return the Claude marketplace index (also Codex's legacy-compatible file)."""
	plugin = launch["plugin"]
	return {
		"name": marketplace_name or plugin["marketplace_name"],
		"description": "Agent integrations for the Objective Morality ethics engine.",
		"owner": {"name": "Michael Thomason"},
		"plugins": [
			{
				"name": plugin["name"],
				"source": f"./plugins/{plugin['name']}",
				"description": plugin["description"],
			}
		],
	}


def _vscode_readme(launch: dict[str, Any], local_python: Optional[Path]) -> str:
	"""Return the note beside the VS Code workspace MCP configuration."""
	local = local_python is not None
	command = _launch_command(launch, local_python)
	if local:
		requirements = "This tree points at the local interpreter used to generate it.\n\n"
	else:
		requirements = (
			"The published server is `"
			+ launch["server"]["distribution"]
			+ "=="
			+ launch["server"]["version"]
			+ "`. This configuration launches it with `uvx`, so VS Code needs `uv` on its `PATH`; "
			"uv can provide a compatible Python if none is installed. If `uv` is unavailable, "
			"replace `command` and `args` with an absolute Python interpreter that has "
			"`objective-morality-mcp` installed. No account, API key, or Objective Morality service "
			"is used.\n\n"
		)
	return (
		"# VS Code MCP configuration\n\n"
		"This directory is generated by `python3 -m scripts.generate_agent_integrations`. "
		"Do not edit `mcp.json` by hand.\n\n"
		f"{requirements}"
		"The file uses the legacy workspace `servers` key. The Copilot-native workspace format "
		"uses a workspace-root `.mcp.json` with `mcpServers`.\n\n"
		"```json\n"
		f"{_json_text({'servers': {launch['server']['name']: {'type': 'stdio', 'command': command['command'], 'args': command['args']}}})}"
		"```\n"
	)


def _codex_plugin_readme(launch: dict[str, Any], local: bool) -> str:
	"""Return the generated Codex plugin README."""
	plugin = launch["plugin"]
	server = launch["server"]
	local_note = ""
	if local:
		local_note = "This tree points at the local interpreter used to generate it.\n\n"
	return (
		f"# {plugin['display_name']} Codex plugin\n\n"
		"This directory is generated by `python3 -m scripts.generate_agent_integrations`. "
		"Do not edit it by hand.\n\n"
		f"{local_note}"
		"## Requirements\n\n"
		f"The published server is `{server['distribution']}=={server['version']}`. The portable "
		"launch uses `uvx`, so Codex needs `uv` on its `PATH`; uv can provide a compatible Python "
		"if none is installed. The plugin does not install uv. Alternatively, install the server "
		"into a Python environment and register that interpreter directly.\n\n"
		"## Direct stdio registration (validated)\n\n"
		"```sh\n"
		f"python3 -m pip install {server['distribution']}=={server['version']}\n"
		f"codex mcp add {plugin['name']} -- /absolute/path/to/python -m objective_morality_mcp\n"
		"```\n\n"
		"## Portable plugin layout (validated)\n\n"
		"`plugin.json`, `mcp.json`, and `skills/` follow the official local plugin layout. Codex CLI "
		"0.177.4 installed, listed, and removed this tree from a local marketplace. A direct "
		"registration with the same name shadows the plugin-provided server while it exists; "
		"remove one of the two rather than running both.\n\n"
		"## Versions\n\n"
		f"Plugin {plugin['version']}; server {server['version']}; engine {server['engine_version']}.\n\n"
		"## License\n\n"
		"MIT. Copyright (c) 2025-2026 Michael Thomason.\n"
	)


def _plugin_readme(launch: dict[str, Any], local: bool) -> str:
	"""Return the generated plugin README."""
	plugin = launch["plugin"]
	server = launch["server"]
	launcher = launch["launcher"]
	if local:
		install = (
			"claude plugin marketplace add ./build/agent-integrations\n"
			f"claude plugin install {plugin['name']}@objective-morality-tools-local"
		)
		setup = (
			"This test tree points at the local interpreter used to generate it. It does not "
			"use the published bundle launcher.\n\n"
		)
	else:
		install = (
			"claude plugin marketplace add mthomason/ObjectiveMorality\n"
			f"claude plugin install {plugin['name']}@{plugin['marketplace_name']}"
		)
		setup = (
			"Claude Code 2.1.328 or later is required. The plugin bundles a local MCP launcher, so "
			"a separate `uv` installation is optional. On first launch the launcher looks for Python "
			+ ".".join(str(part) for part in launcher["minimum_python"])
			+ "+ or an existing `uv`/`uvx`. With Python it creates a private environment under "
			"Claude Code's plugin data directory and installs the hash-pinned `"
			+ server["distribution"]
			+ "=="
			+ server["version"]
			+ "` from PyPI. With uv it uses uv's isolated environment; uv may provision its own "
			"managed Python under the plugin data directory. It never installs into the system "
			"Python, uses administrator rights, or edits a shell profile. After the first launch "
			"the server works offline. An updated plugin whose pinned dependencies changed "
			"provisions a new private environment on its next launch; an existing session keeps "
			"using the environment it started with.\n\n"
			"If neither Python 3.11+ nor uv is available, the server cannot start. Install Python "
			"from <https://www.python.org/downloads/> or uv from "
			"<https://docs.astral.sh/uv/>, then start a new session.\n\n"
			"## If the server does not connect\n\n"
			"Run `/mcp` and read the `objective-morality` entry. Common causes are a first launch "
			"that has not finished (wait a few seconds and reconnect), no Python 3.11+ or uv, or "
			"a blocked network connection to `pypi.org`, `files.pythonhosted.org`, or GitHub's release "
			"hosts (when uv provides Python). The launcher "
			"writes diagnostics to `provision.log` under `~/.claude/plugins/data/<plugin-id>/` "
			"(`%USERPROFILE%\\.claude\\plugins\\data\\<plugin-id>\\` on Windows). The skills tell "
			"the agent to stop rather than reconstruct a verdict when the tools are missing.\n\n"
		)
	return (
		f"# {plugin['display_name']} agent plugin\n\n"
		"This directory is generated by `python3 -m scripts.generate_agent_integrations`. "
		"Do not edit it by hand.\n\n"
		"## Install (Claude Code)\n\n"
		"```sh\n"
		f"{install}\n"
		"```\n\n"
		"## First use\n\n"
		f"{setup}"
		"## Tools\n\n"
		"`om_catalog`, `om_evaluate`, `om_compare`, and `om_next_question`, served over "
		"stdio by the read-only Objective Morality MCP server. The plugin skills are "
		"`demo`, `interview`, and `what-if`.\n\n"
		"## Versions\n\n"
		f"Plugin {plugin['version']}; server {server['version']}; engine {server['engine_version']}.\n\n"
		"## License\n\n"
		"MIT. Copyright (c) 2025-2026 Michael Thomason.\n"
	)


def _server_json(launch: dict[str, Any]) -> dict[str, Any]:
	"""Return the MCP Registry server metadata."""
	registry = launch["registry"]
	server = launch["server"]
	return {
		"$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
		"name": registry["namespace"],
		"title": registry["title"],
		"description": registry["description"],
		"repository": {"url": REPOSITORY_URL, "source": "github"},
		"version": server["version"],
		"packages": [
			{
				"registryType": "pypi",
				"identifier": server["distribution"],
				"version": server["version"],
				"transport": {"type": "stdio"},
			}
		],
	}


def _skill_texts() -> dict[str, str]:
	"""Return every shared skill keyed by skill name."""
	skills: dict[str, str] = {}
	for name in SKILL_NAMES:
		path = SKILLS_SOURCE_DIR / name / "SKILL.md"
		if not path.is_file():
			raise SystemExit(f"Missing shared skill {path}")
		skills[name] = path.read_text(encoding="utf-8")
	return skills


def _production_outputs(launch: dict[str, Any]) -> dict[Path, str]:
	"""Return every generated production path and its exact text."""
	outputs: dict[Path, str] = {
		ROOT / ".claude-plugin" / "marketplace.json": _json_text(_marketplace_document(launch)),
		PLUGIN_DIR / ".claude-plugin" / "plugin.json": _json_text(
			_plugin_manifest(launch, codex=False, with_bundle=True)
		),
		PLUGIN_DIR / "README.md": _plugin_readme(launch, local=False),
		CODEX_PLUGIN_DIR / "plugin.json": _json_text(_plugin_manifest(launch, codex=True)),
		CODEX_PLUGIN_DIR / "mcp.json": _json_text(_codex_mcp_document(launch, None)),
		CODEX_PLUGIN_DIR / "README.md": _codex_plugin_readme(launch, local=False),
		ROOT / ".vscode" / "mcp.json": _json_text(_vscode_mcp_document(launch, None)),
		ROOT / ".vscode" / "README.md": _vscode_readme(launch, None),
		ROOT / "server.json": _json_text(_server_json(launch)),
	}
	for name, text in _skill_texts().items():
		outputs[PLUGIN_DIR / "skills" / name / "SKILL.md"] = text
		outputs[CODEX_PLUGIN_DIR / "skills" / name / "SKILL.md"] = text
	return outputs


def _production_binaries(launch: dict[str, Any]) -> dict[Path, bytes]:
	"""Return every generated production binary file."""
	return {
		BUNDLE_DIRECTORY / launch["launcher"]["bundle_name"]: _bundle_bytes(launch),
	}


def _icon_outputs(root: Path) -> dict[Path, Path]:
	"""Return copied binary files as destination-to-source pairs."""
	return {root / ".claude-plugin" / "icon.png": PLUGIN_ICON_SOURCE}


def _write(path: Path, text: str) -> None:
	"""Write one generated file, creating parents as needed."""
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_text(text, encoding="utf-8")


def _write_bytes(path: Path, data: bytes) -> None:
	"""Write one generated binary file, creating parents as needed."""
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_bytes(data)


def _check(launch: dict[str, Any]) -> int:
	"""Report stale or missing generated files."""
	stale: list[str] = []
	for path, expected in sorted(_production_outputs(launch).items()):
		if not path.is_file():
			stale.append(f"missing: {path.relative_to(ROOT)}")
			continue
		actual = path.read_text(encoding="utf-8")
		if actual != expected:
			stale.append(f"stale: {path.relative_to(ROOT)}")
	for destination, expected_bytes in sorted(_production_binaries(launch).items()):
		if not destination.is_file() or destination.read_bytes() != expected_bytes:
			stale.append(f"stale: {destination.relative_to(ROOT)}")
	for destination, source in _icon_outputs(PLUGIN_DIR).items():
		if not destination.is_file() or destination.read_bytes() != source.read_bytes():
			stale.append(f"stale: {destination.relative_to(ROOT)}")
	# The pre-bundle production plugin used a uvx .mcp.json. A leftover copy
	# would register a second server beside the bundle.
	if (PLUGIN_DIR / ".mcp.json").exists():
		stale.append("unexpected: plugins/objective-morality/.mcp.json")
	expected_skills = {
		(directory / "skills" / name / "SKILL.md").relative_to(ROOT)
		for directory in (PLUGIN_DIR, CODEX_PLUGIN_DIR)
		for name in SKILL_NAMES
	}
	for directory in (PLUGIN_DIR, CODEX_PLUGIN_DIR):
		actual_skills = {
			path.relative_to(ROOT) for path in (directory / "skills").glob("*/SKILL.md")
		}
		for extra in sorted(actual_skills - expected_skills):
			stale.append(f"unexpected: {extra}")
	if stale:
		print("Generated agent integration files are not current:", file=sys.stderr)
		for item in stale:
			print(f"- {item}", file=sys.stderr)
		print(
			"Run python3 -m scripts.generate_agent_integrations to refresh them.",
			file=sys.stderr,
		)
		return 1
	print("Generated agent integration files are current.")
	return 0


def _write_production(launch: dict[str, Any]) -> None:
	"""Write every production manifest and shared skill."""
	for path, text in _production_outputs(launch).items():
		_write(path, text)
	for path, data in _production_binaries(launch).items():
		_write_bytes(path, data)
	for destination, source in _icon_outputs(PLUGIN_DIR).items():
		destination.parent.mkdir(parents=True, exist_ok=True)
		shutil.copyfile(source, destination)
	legacy_mcp = PLUGIN_DIR / ".mcp.json"
	if legacy_mcp.exists():
		legacy_mcp.unlink()
	print("Generated agent integration files are current.")


def _prepare_local_root() -> None:
	"""Create a clean local test tree without deleting unrelated build output."""
	if LOCAL_BUILD_DIR.exists():
		marker = LOCAL_BUILD_DIR / LOCAL_MARKER
		if not marker.is_file() and any(LOCAL_BUILD_DIR.iterdir()):
			raise SystemExit(
				f"{LOCAL_BUILD_DIR} exists without the generated marker; refusing to replace it."
			)
		shutil.rmtree(LOCAL_BUILD_DIR)
	LOCAL_BUILD_DIR.mkdir(parents=True)
	(LOCAL_BUILD_DIR / LOCAL_MARKER).write_text(
		"Generated by scripts.generate_agent_integrations --local-python. Safe to remove.\n",
		encoding="utf-8",
	)


def _write_local(launch: dict[str, Any], local_python: Path) -> None:
	"""Write the production manifests with a local interpreter under build/."""
	if not local_python.is_absolute():
		raise SystemExit("--local-python must be an absolute path")
	if not local_python.is_file():
		raise SystemExit(f"Local Python does not exist: {local_python}")
	_prepare_local_root()
	plugin_root = LOCAL_BUILD_DIR / "plugins" / launch["plugin"]["name"]
	outputs: dict[Path, str] = {
		LOCAL_BUILD_DIR / ".claude-plugin" / "marketplace.json": _json_text(
			_marketplace_document(launch, marketplace_name="objective-morality-tools-local")
		),
		plugin_root / ".claude-plugin" / "plugin.json": _json_text(
			_plugin_manifest(launch, codex=False)
		),
		plugin_root / ".mcp.json": _json_text(_claude_mcp_document(launch, local_python)),
		plugin_root / "README.md": _plugin_readme(launch, local=True),
		LOCAL_BUILD_DIR / "plugins" / "objective-morality-codex" / "plugin.json": _json_text(
			_plugin_manifest(launch, codex=True)
		),
		LOCAL_BUILD_DIR / "plugins" / "objective-morality-codex" / "mcp.json": _json_text(
			_codex_mcp_document(launch, local_python)
		),
		LOCAL_BUILD_DIR / "plugins" / "objective-morality-codex" / "README.md": (
			_codex_plugin_readme(launch, local=True)
		),
		LOCAL_BUILD_DIR / ".vscode" / "mcp.json": _json_text(
			_vscode_mcp_document(launch, local_python)
		),
		LOCAL_BUILD_DIR / ".vscode" / "README.md": _vscode_readme(launch, local_python),
	}
	for name, text in _skill_texts().items():
		outputs[plugin_root / "skills" / name / "SKILL.md"] = text
		outputs[
			LOCAL_BUILD_DIR / "plugins" / "objective-morality-codex" / "skills" / name / "SKILL.md"
		] = text
	binary_outputs = _icon_outputs(plugin_root)
	outputs[LOCAL_BUILD_DIR / "README.txt"] = (
		"Local Objective Morality agent integration test tree.\n\n"
		"Claude Code:\n"
		f"  claude plugin marketplace add {LOCAL_BUILD_DIR}\n"
		f"  claude plugin install objective-morality@objective-morality-tools-local\n\n"
		"VS Code standalone fallback: use "
		f"{LOCAL_BUILD_DIR / '.vscode' / 'mcp.json'}\n\n"
		f"Server interpreter: {local_python}\n"
		"Remove the plugin and marketplace when finished:\n"
		"  claude plugin uninstall objective-morality@objective-morality-tools-local\n"
		"  claude plugin marketplace remove objective-morality-tools-local\n"
	)
	for path, text in outputs.items():
		_write(path, text)
	for destination, source in binary_outputs.items():
		destination.parent.mkdir(parents=True, exist_ok=True)
		shutil.copyfile(source, destination)
	print(f"Wrote local agent integration test tree to {LOCAL_BUILD_DIR}")


def main(argv: Optional[list[str]] = None) -> int:
	"""Generate or check the native agent manifests."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument(
		"--check",
		action="store_true",
		help="Fail if a generated file is missing or stale.",
	)
	parser.add_argument(
		"--local-python",
		metavar="PATH",
		help="Write a git-ignored local test tree using this absolute interpreter.",
	)
	args = parser.parse_args(argv)
	if args.check and args.local_python:
		parser.error("--check and --local-python are separate operations")
	launch = _load_launch()
	_validate_versions(launch)
	if args.local_python:
		_write_local(launch, Path(args.local_python))
		return 0
	if args.check:
		return _check(launch)
	_write_production(launch)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
