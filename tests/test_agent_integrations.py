# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Native agent manifests, launch pins, and the agent guide."""

import importlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "objective-morality"
CODEX_PLUGIN = ROOT / "plugins" / "objective-morality-codex"
SKILLS = ROOT / "integrations" / "workflows" / "skills"


def _json(path: Path) -> dict[str, Any]:
	return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def _version(path: Path) -> str:
	match = re.search(r'^__version__ = "([^"]+)"$', path.read_text(encoding="utf-8"), re.M)
	assert match is not None
	return match.group(1)


def test_generated_agent_files_are_current() -> None:
	completed = subprocess.run(
		[sys.executable, "-m", "scripts.generate_agent_integrations", "--check"],
		cwd=ROOT,
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr
	assert "current" in completed.stdout


def test_one_launch_specification_agrees_with_every_distribution() -> None:
	launch = _json(ROOT / "integrations" / "launch.json")
	server = launch["server"]
	plugin = launch["plugin"]
	assert server["version"] == _version(
		ROOT / "integrations" / "mcp" / "src" / "objective_morality_mcp" / "_version.py"
	)
	assert server["engine_version"] == _version(ROOT / "morals" / "_version.py")
	assert isinstance(plugin["version"], str) and plugin["version"]
	server_pyproject = (ROOT / "integrations" / "mcp" / "pyproject.toml").read_text(
		encoding="utf-8"
	)
	assert f'version = "{server["version"]}"' in server_pyproject
	assert f'"objective-morality=={server["engine_version"]}"' in server_pyproject
	assert '"mcp>=2.3,<3"' in server_pyproject
	assert '"pydantic>=2,<3"' in server_pyproject
	published = launch["launch"]["published"]
	assert published["command"] == "uvx"
	assert published["args"] == [f"objective-morality-mcp=={server['version']}"]


def test_the_plugin_version_is_independent_of_the_server_version() -> None:
	launch = _json(ROOT / "integrations" / "launch.json")
	# A plugin correction must not require a PyPI release. The launcher pins
	# the server version separately in its generated configuration; the two
	# versions are allowed to coincide but are not required to.
	assert launch["plugin"]["version"]
	assert launch["server"]["version"]
	lock = (ROOT / "integrations" / "mcp_launcher" / "requirements.lock").read_text(
		encoding="utf-8"
	)
	assert f"objective-morality-mcp=={launch['server']['version']}" in lock
	assert f"objective-morality=={launch['server']['engine_version']}" in lock


def test_the_claude_marketplace_and_plugin_are_consistent() -> None:
	marketplace = _json(ROOT / ".claude-plugin" / "marketplace.json")
	assert marketplace["name"] == "objective-morality-tools"
	assert marketplace["owner"]["name"]
	entry = marketplace["plugins"][0]
	assert entry["name"] == "objective-morality"
	assert entry["source"] == "./plugins/objective-morality"
	assert (ROOT / entry["source"]).is_dir()
	manifest = _json(PLUGIN / ".claude-plugin" / "plugin.json")
	assert manifest["name"] == entry["name"]
	assert manifest["version"] == "0.2.0"
	assert manifest["license"] == "MIT"
	assert manifest["network"]["hosts"]
	assert manifest["engines"]["claude-code"].startswith(">=2.1.")
	assert manifest["mcpServers"] == "./mcp/objective-morality.mcpb"
	assert not (PLUGIN / ".mcp.json").exists()
	bundle = PLUGIN / manifest["mcpServers"]
	assert bundle.is_file()
	with zipfile.ZipFile(bundle) as archive:
		names = set(archive.namelist())
		assert {
			"LICENSE",
			"manifest.json",
			"launcher/check_python.py",
			"launcher/config.json",
			"launcher/launch.sh",
			"launcher/launch.cmd",
			"launcher/objective_morality_launcher.py",
			"launcher/requirements.lock",
			"launcher/server-spec.txt",
		} == names
		bundle_manifest = json.loads(archive.read("manifest.json"))
		config = json.loads(archive.read("launcher/config.json"))
	assert bundle_manifest["name"] == "objective-morality"
	assert bundle_manifest["version"] == manifest["version"]
	server = bundle_manifest["server"]
	assert server["type"] == "python"
	assert server["mcp_config"]["command"] == "/bin/sh"
	win32 = server["mcp_config"]["platform_overrides"]["win32"]
	assert win32["command"] == "cmd"
	assert win32["args"] == ["/d", "/c", "call", "${__dirname}/launcher/launch.cmd"]
	assert config["server_version"] == "0.1.0"
	assert config["engine_version"] == "0.10.0"
	assert config["minimum_python"] == [3, 11]
	with zipfile.ZipFile(bundle) as archive:
		batch = archive.read("launcher/launch.cmd")
		shell = archive.read("launcher/launch.sh")
		for entry in archive.infolist():
			assert entry.create_system == 3
			assert entry.compress_type == zipfile.ZIP_STORED
	assert b"\r\n" in batch
	assert b"\r" not in shell


def test_the_minimum_python_pin_is_consistent_everywhere() -> None:
	launch = _json(ROOT / "integrations" / "launch.json")
	minimum = launch["launcher"]["minimum_python"]
	rendered = ".".join(str(part) for part in minimum)
	check = (ROOT / "integrations" / "mcp_launcher" / "check_python.py").read_text(encoding="utf-8")
	assert f"MINIMUM = ({minimum[0]}, {minimum[1]})" in check
	for name in ("launch.sh", "launch.cmd"):
		wrapper = (ROOT / "integrations" / "mcp_launcher" / name).read_text(encoding="utf-8")
		assert f"Python {rendered}" in wrapper, name


def test_the_plugin_version_appears_in_every_agent_guide() -> None:
	launch = _json(ROOT / "integrations" / "launch.json")
	plugin_version = launch["plugin"]["version"]
	for path in (
		ROOT / "docs" / "agents.md",
		ROOT / "docs" / "es" / "agents.md",
		ROOT / "docs" / "zh" / "agents.md",
	):
		assert plugin_version in path.read_text(encoding="utf-8"), path


def test_plugin_generation_does_not_derive_the_plugin_version_from_the_server() -> None:
	generator = importlib.import_module("scripts.generate_agent_integrations")
	launch = _json(ROOT / "integrations" / "launch.json")
	mutated = json.loads(json.dumps(launch))
	mutated["server"]["version"] = "9.9.9"
	manifest = generator._plugin_manifest(mutated, codex=False, with_bundle=True)
	config = generator._launcher_config(mutated)
	assert manifest["version"] == launch["plugin"]["version"]
	assert config["server_version"] == "9.9.9"


def test_the_bundle_is_stable_when_sources_are_checked_out_with_crlf() -> None:
	generator = importlib.import_module("scripts.generate_agent_integrations")
	launch = _json(ROOT / "integrations" / "launch.json")
	expected = generator._bundle_bytes(launch)
	with tempfile.TemporaryDirectory() as workspace:
		copy = Path(workspace)
		for source in sorted((ROOT / "integrations" / "mcp_launcher").iterdir()):
			if not source.is_file():
				continue
			text = source.read_text(encoding="utf-8")
			(copy / source.name).write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
		assert generator._bundle_bytes(launch, copy) == expected


def test_the_codex_portable_plugin_uses_root_manifests() -> None:
	manifest = _json(CODEX_PLUGIN / "plugin.json")
	assert manifest["$schema"].startswith("https://agent-plugins.org/")
	assert manifest["name"] == "objective-morality"
	assert manifest["version"] == "0.2.0"
	mcp = _json(CODEX_PLUGIN / "mcp.json")
	assert mcp["$schema"].startswith("https://agent-plugins.org/")
	server = mcp["mcpServers"]["objective-morality"]
	assert server["type"] == "stdio"
	assert server["command"] == "uvx"
	assert server["args"] == ["objective-morality-mcp==0.1.0"]
	readme = (CODEX_PLUGIN / "README.md").read_text(encoding="utf-8")
	assert "Preview" not in readme
	assert "uvx" in readme
	assert "objective-morality-mcp==0.1.0" in readme
	# Codex manifests live in their own tree so a client that reads both
	# manifest families cannot register the server twice.
	assert not (PLUGIN / "plugin.json").exists()
	assert not (PLUGIN / "mcp.json").exists()


def test_vscode_uses_the_legacy_servers_key_and_no_root_mcp_json_duplicates_it() -> None:
	vscode = _json(ROOT / ".vscode" / "mcp.json")
	assert set(vscode) == {"servers"}
	server = vscode["servers"]["objective-morality"]
	assert server["type"] == "stdio"
	assert server["command"] == "uvx"
	assert server["args"] == ["objective-morality-mcp==0.1.0"]
	readme = (ROOT / ".vscode" / "README.md").read_text(encoding="utf-8")
	assert "Preview" not in readme
	assert "published server" in readme
	assert "absolute Python interpreter" in readme
	# A committed root .mcp.json would register the same server for every
	# Claude Code project and duplicate the plugin-provided registration.
	assert not (ROOT / ".mcp.json").exists()


def test_the_shared_skills_are_copied_verbatim() -> None:
	for name in ("demo", "interview", "what-if"):
		source = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
		assert source.startswith("---\n")
		assert f"name: {name}\n" in source
		assert "description:" in source
		for plugin in (PLUGIN, CODEX_PLUGIN):
			target = (plugin / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
			assert source == target


def _words(path: Path) -> str:
	return " ".join(path.read_text(encoding="utf-8").split())


def test_skills_refuse_to_invent_results_and_respect_declined_answers() -> None:
	demo = _words(SKILLS / "demo" / "SKILL.md")
	assert "cannot report its result" in demo
	assert "Do not search the source checkout" in demo
	assert "Do not present a CLI run" in demo
	assert "one-time setup may still be running" in demo
	assert "provision.log" in demo
	interview = _words(SKILLS / "interview" / "SKILL.md")
	assert "selection.engine_ids" in interview
	assert "never `engine_ids`" in interview
	assert "required_by_names" in interview
	assert "needed_by_names" not in interview
	assert '"kind": "integer_range"' in interview
	assert "start a new session" in interview
	assert "--use-case-profile" in interview
	assert "Do not answer a question for the user" in interview
	assert "user-supplied fact" in interview
	assert "interpretive judgment" in interview
	assert "skipped premise stays unknown" in interview
	assert "enforcement mechanism" in interview
	assert "Do not present a CLI run" in interview
	what_if = _words(SKILLS / "what-if" / "SKILL.md")
	assert "Do not average the rows" in what_if
	assert "cannot report the experiment" in what_if
	assert "Do not say the edited premise caused a verdict change" in what_if
	assert "Do not present a CLI run" in what_if


def test_the_agent_guides_map_interview_response_fields_to_request_fields() -> None:
	for path in (
		ROOT / "docs" / "agents.md",
		ROOT / "docs" / "es" / "agents.md",
		ROOT / "docs" / "zh" / "agents.md",
	):
		text = path.read_text(encoding="utf-8")
		assert "selection.engine_ids" in text, path
		assert "skipped_keys" in text, path
		assert "`engines`" in text, path
		assert "engine_ids" in text, path
	english = (ROOT / "docs" / "agents.md").read_text(encoding="utf-8")
	assert "## If the server does not connect" in english
	assert "provision.log" in english
	assert "must not search this repository" in english


def test_the_plugin_readme_describes_private_provisioning() -> None:
	readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
	for phrase in (
		"plugin data directory",
		"hash-pinned",
		"Python 3.11+ or an existing `uv`",
		"never installs into the system Python",
		"provision.log",
	):
		assert phrase in readme, phrase


def test_generated_documents_have_no_prepublication_language() -> None:
	paths = (
		PLUGIN / "README.md",
		CODEX_PLUGIN / "README.md",
		ROOT / ".vscode" / "README.md",
	)
	for path in paths:
		text = path.read_text(encoding="utf-8")
		for phrase in (
			"Preview",
			"prepared for publication",
			"Until the server is published",
			"unpublished preview",
			"candidate wheels",
			"local wheelhouse install",
		):
			assert phrase not in text, (path, phrase)


def test_generated_files_carry_no_machine_specific_paths() -> None:
	files = [
		ROOT / ".claude-plugin" / "marketplace.json",
		ROOT / ".vscode" / "mcp.json",
		ROOT / ".vscode" / "README.md",
		ROOT / "server.json",
		PLUGIN / ".claude-plugin" / "plugin.json",
		PLUGIN / "README.md",
		CODEX_PLUGIN / "plugin.json",
		CODEX_PLUGIN / "mcp.json",
		CODEX_PLUGIN / "README.md",
	]
	for path in files:
		text = path.read_text(encoding="utf-8")
		for marker in ("/Users/", "C:\\\\", "/home/", "michael@", "venv/"):
			assert marker not in text, f"{path} contains {marker!r}"


def test_documented_version_pins_match_the_launch_specification() -> None:
	launch = _json(ROOT / "integrations" / "launch.json")
	server_version = launch["server"]["version"]
	engine_version = launch["server"]["engine_version"]
	for path in (
		ROOT / "docs" / "agents.md",
		ROOT / "docs" / "es" / "agents.md",
		ROOT / "docs" / "zh" / "agents.md",
	):
		text = path.read_text(encoding="utf-8")
		assert f"objective-morality-mcp=={server_version}" in text, path
	server_readme = (ROOT / "integrations" / "mcp" / "README.md").read_text(encoding="utf-8")
	assert f"objective-morality=={engine_version}" in server_readme
	assert "mcp>=2.3,<3" in server_readme
	releasing = (ROOT / "RELEASING.md").read_text(encoding="utf-8")
	assert f"objective-morality=={engine_version}" in releasing
	assert f"server {server_version}" in releasing.lower()
	release_workflow = (ROOT / ".github" / "workflows" / "mcp-release.yml").read_text(
		encoding="utf-8"
	)
	assert f"objective-morality/{engine_version}/json" in release_workflow
	publish_workflow = (ROOT / ".github" / "workflows" / "mcp-publish.yml").read_text(
		encoding="utf-8"
	)
	assert 'version="${TAG#mcp-v}"' in publish_workflow


def test_release_notes_and_agent_guide_record_publication() -> None:
	launch = _json(ROOT / "integrations" / "launch.json")
	core_version = launch["server"]["engine_version"]
	server_version = launch["server"]["version"]
	core_changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
	server_changelog = (ROOT / "integrations" / "mcp" / "CHANGELOG.md").read_text(encoding="utf-8")
	assert f"## {core_version} —" in core_changelog
	assert f"## {server_version} —" in server_changelog
	assert "Unreleased" not in core_changelog
	assert "Unreleased" not in server_changelog
	assert "releases/tag/v0.10.0" in core_changelog
	assert "releases/tag/mcp-v0.1.0" in server_changelog
	assert "659fa9d2b3e0a437a13f334dcccdad641d35edc7706cea5ab93f90096fff4839" in core_changelog
	assert "a9ec48ec8d0a9227bc5a48e28fc30a3aaa5a5038ae7353a1af85cbc3b1dff0de" in server_changelog
	assert "not yet published" not in core_changelog
	assert "not yet published" not in server_changelog

	agent_guide = (ROOT / "docs" / "agents.md").read_text(encoding="utf-8")
	assert "## Install" in agent_guide
	assert "## Install from a local wheelhouse (development)" in agent_guide
	assert "not yet published" not in agent_guide
	server_readme = (ROOT / "integrations" / "mcp" / "README.md").read_text(encoding="utf-8")
	assert "## Install" in server_readme
	assert "## Install from a local wheelhouse (development)" in server_readme
	assert "not yet published" not in server_readme


def test_the_installation_investigation_is_linked_and_present() -> None:
	page = ROOT / "docs" / "research" / "standalone-installation.md"
	assert page.is_file()
	text = page.read_text(encoding="utf-8")
	assert "permalink: /research/standalone-installation/" in text
	for marker in ("PyInstaller", "cold", "warm", "offline", "Recommendation"):
		assert marker.lower() in text.lower()
	assert "om-standalone-entry.py" in text
	assert "pip install objective-morality-mcp==0.1.0" in text
	for guide in (
		ROOT / "docs" / "agents.md",
		ROOT / "docs" / "es" / "agents.md",
		ROOT / "docs" / "zh" / "agents.md",
	):
		assert "/research/standalone-installation/" in guide.read_text(encoding="utf-8")


def test_the_agent_guide_exists_in_three_languages_with_the_same_case_ids() -> None:
	pages = {
		ROOT / "docs" / "agents.md": ("/agents/", None),
		ROOT / "docs" / "es" / "agents.md": ("/es/agents/", "es-419"),
		ROOT / "docs" / "zh" / "agents.md": ("/zh/agents/", "zh-CN"),
	}
	for path, (permalink, language) in pages.items():
		text = path.read_text(encoding="utf-8")
		assert f"permalink: {permalink}" in text
		if language is not None:
			assert f"lang: {language}" in text
			assert "locale: " in text
		for case_name in (
			"trolley_multitradition",
			"trolley_bridge_multitradition",
			"consequences.net_utility",
		):
			assert case_name in text
		assert "objective-morality-mcp" in text
		assert "om_next_question" in text


def test_reference_documents_the_new_public_surface_and_repository_map() -> None:
	for path in (
		ROOT / "docs" / "reference.md",
		ROOT / "docs" / "es" / "reference.md",
		ROOT / "docs" / "zh" / "reference.md",
	):
		text = path.read_text(encoding="utf-8")
		for name in (
			"start_agent_authoring",
			"advance_agent_authoring",
			"AUTHORING_PROTOCOL_VERSION",
			"AgentAuthoringError",
			"STARTER_ENGINE_IDS",
			"load_public_document_case",
			"document_case_kind",
			"parse_premise_constraint",
		):
			assert name in text, (path, name)
		for entry in ("integrations/", "plugins/", "server.json", "agent_authoring.py"):
			assert entry in text, (path, entry)


def test_the_application_readme_documents_the_authoring_modules() -> None:
	text = (ROOT / "morals" / "application" / "README.md").read_text(encoding="utf-8")
	assert "agent_authoring.py" in text
	assert "authoring.py" in text
	assert "guidance.py" in text


def test_readme_leads_with_try_it_in_your_agent() -> None:
	english = (ROOT / "README.md").read_text(encoding="utf-8")
	assert "## Try it in your agent" in english
	assert "https://om.everydayapps.com/agents/" in english
	assert "[Try it in your agent](#try-it-in-your-agent)" in english
	spanish = (ROOT / "translations" / "README.es.md").read_text(encoding="utf-8")
	assert "## Pruébalo en tu agente" in spanish
	assert "https://om.everydayapps.com/es/agents/" in spanish
	chinese = (ROOT / "translations" / "README.zh-CN.md").read_text(encoding="utf-8")
	assert "## 在你的智能体中试用" in chinese
	assert "https://om.everydayapps.com/zh/agents/" in chinese


def test_the_local_test_tree_keeps_production_manifests_separate() -> None:
	# Production uses the generated bundle; the local test tree generated
	# under build/ uses a direct .mcp.json and never rewrites the plugin.
	assert not (PLUGIN / ".mcp.json").exists()
	assert (PLUGIN / "mcp" / "objective-morality.mcpb").is_file()
	assert not (PLUGIN / ".mcp.local.json").exists()
	assert not (ROOT / ".claude-plugin" / "marketplace.local.json").exists()
