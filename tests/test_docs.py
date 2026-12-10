# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The beginner guide must open with the browser exercise and stay complete."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "docs" / "write-a-case.md").read_text(encoding="utf-8")


def test_guide_opens_with_two_worked_cases() -> None:
	assert "library_shift.json" in GUIDE
	assert "library_shift_released.json" in GUIDE
	assert "<details>" in GUIDE
	assert "Reveal" in GUIDE
	assert "library shift" in GUIDE.lower()
	assert "Prima Facie Overridden" in GUIDE
	assert "Not Overridden" in GUIDE


def test_guide_explains_the_three_step_change() -> None:
	assert "Which fact changed" in GUIDE
	assert "How you turned it into a premise" in GUIDE
	assert "Why the Rossian verdict changed" in GUIDE


def test_guide_offers_both_paths() -> None:
	assert "Run these cases on your computer" in GUIDE
	assert "Write a case of your own" in GUIDE
	assert "python3 -m morals" in GUIDE
	assert "optional" in GUIDE.lower()


def test_guide_includes_the_complete_keyed_walkthrough() -> None:
	assert '"format": "objective-morality-case"' in GUIDE
	assert '"version": "1"' in GUIDE
	assert "python3 -m morals run library_shift.json --engine rossian --detail verbose" in GUIDE
	assert (
		"python3 -m morals run library_shift_released.json --engine rossian --detail verbose"
		in GUIDE
	)
	assert "python3 -m morals run library_shift.json --engine rossian --format json" in GUIDE
	assert "evaluation-report" in GUIDE
	assert "Rossian: Prima Facie Overridden" in GUIDE
	assert "Rossian: Not Overridden" in GUIDE


def test_change_one_premise_runs_the_readers_edited_file() -> None:
	assert "python3 -m morals validate my_first_case.json --engine rossian" in GUIDE
	assert "python3 -m morals run my_first_case.json --engine rossian" in GUIDE
	assert "checked-in reference" in GUIDE.lower()
	assert "duty_assessment.duties_violated" in GUIDE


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
