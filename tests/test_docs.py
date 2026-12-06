# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The beginner guide must open with the browser exercise and stay complete."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "docs" / "write-a-case.md").read_text(encoding="utf-8")


def test_guide_opens_with_two_worked_cases() -> None:
	assert 'first="library_shift"' in GUIDE
	assert 'second="library_shift_released"' in GUIDE
	assert "<details>" in GUIDE
	assert "Reveal" in GUIDE
	assert "library-shift" in GUIDE.lower() or "library shift" in GUIDE.lower()


def test_guide_explains_the_three_step_change() -> None:
	assert "Which fact changed" in GUIDE
	assert "How you turned it into a premise" in GUIDE
	assert "Why the Rossian verdict changed" in GUIDE


def test_guide_offers_both_paths() -> None:
	assert "Run these cases on your computer" in GUIDE
	assert "Write a case of your own" in GUIDE
	assert "python3 -m morals" in GUIDE
	assert "optional" in GUIDE.lower()


def test_guide_includes_complete_scripts_and_outputs() -> None:
	assert "include_relative assets/examples/study_case.py" in GUIDE
	assert "include_relative assets/examples/released_shift.py" in GUIDE
	assert "generated/study-case-output.md" in GUIDE
	assert "generated/released-shift-output.md" in GUIDE


def test_change_one_premise_runs_the_readers_edited_file() -> None:
	assert "python3 my_first_case.py" in GUIDE
	assert "checked-in reference" in GUIDE.lower()


def test_guide_scopes_the_description_claim_to_rossian() -> None:
	assert "For this Rossian exercise" in GUIDE
	assert "Ethics of Care" in GUIDE
	assert "care-related" in GUIDE.lower()


def test_guide_has_troubleshooting_and_acceptance_question() -> None:
	assert "## Troubleshooting" in GUIDE
	assert "What you should be able to explain" in GUIDE
	assert "which fact changed" in GUIDE
	assert "which premise" in GUIDE
	assert "why the engine returned a different verdict" in GUIDE


def test_guide_links_to_the_deeper_pages() -> None:
	for link in ("/reference/", "/guides/add-a-case/", "/guides/ai-guardrail/", "/roadmap/"):
		assert link in GUIDE
