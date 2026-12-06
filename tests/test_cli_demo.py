# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The demo still runs every original case, in order, and leaves the cwd alone."""

from pathlib import Path

import pytest

from morals.cli.demo import main

CASES = (
	"ADULTERY",
	"PORK_MODERN",
	"PORK_PREMODERN",
	"TELL_A_LIE",
	"CHARITABLE_DONATION",
	"MASS_SURVEILLANCE",
	"TROLLEY_SWITCH",
	"TROLLEY_FAT_MAN",
	"SUICIDE",
)


def test_demo_prints_every_case_in_order_without_writing_files(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
	monkeypatch.chdir(tmp_path)
	main()
	output = capsys.readouterr().out
	positions = [output.index(f"MORAL ANALYSIS: {case}") for case in CASES]
	assert positions == sorted(positions)
	# The JSON save/load round-trip happens in a temporary directory, so the demo
	# gives the same verdicts regardless of files in the working directory.
	assert not (tmp_path / "moral_data").exists()
