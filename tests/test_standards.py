# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The repository's agent and contributor standards are present and complete."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
CLAUDE = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")


def test_agents_covers_the_non_negotiables() -> None:
	for phrase in (
		"tabs",
		"type",
		"public API",
		"verdict",
		"generated",
		"no lint in CI",
		"MIT",
		"Unlicense",
		"suicide",
	):
		assert phrase.lower() in AGENTS.lower(), phrase


def test_agents_records_authorship_and_the_acceptance_question() -> None:
	assert "written by hand" in AGENTS.lower()
	assert "AI" in AGENTS
	assert "which fact changed" in AGENTS
	assert "which premise" in AGENTS
	assert "why the engine returned a different verdict" in AGENTS


def test_agents_has_the_working_sections() -> None:
	for heading in (
		"## Non-negotiables",
		"## Python style",
		"## Documentation",
		"## Testing",
		"## Git",
		"## Definition of done",
	):
		assert heading in AGENTS


def test_claude_imports_agents() -> None:
	assert "@AGENTS.md" in CLAUDE
