# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Checks for selecting only distributions a package index does not have."""

import hashlib
from pathlib import Path
from typing import Any

import pytest

from scripts import select_unpublished

WHEEL = "objective_morality-0.5.0-py3-none-any.whl"
SDIST = "objective_morality-0.5.0.tar.gz"


def _digest(text: str) -> str:
	return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _assets(tmp_path: Path, contents: dict[str, str]) -> Path:
	assets = tmp_path / "release-assets"
	assets.mkdir()
	for filename, content in contents.items():
		(assets / filename).write_text(content, encoding="utf-8")
	return assets


def test_nothing_published_selects_everything() -> None:
	local = {WHEEL: _digest("wheel"), SDIST: _digest("sdist")}
	assert select_unpublished.select_missing(local, {}) == [WHEEL, SDIST]


def test_a_matching_published_file_is_skipped() -> None:
	local = {WHEEL: _digest("wheel"), SDIST: _digest("sdist")}
	published = {WHEEL: _digest("wheel")}
	assert select_unpublished.select_missing(local, published) == [SDIST]


def test_all_published_files_matching_selects_nothing() -> None:
	local = {WHEEL: _digest("wheel"), SDIST: _digest("sdist")}
	assert select_unpublished.select_missing(local, dict(local)) == []


def test_a_digest_mismatch_fails_closed() -> None:
	local = {WHEEL: _digest("wheel")}
	published = {WHEEL: _digest("different")}
	with pytest.raises(select_unpublished.SelectionError, match="different SHA-256"):
		select_unpublished.select_missing(local, published)


def test_an_unexpected_published_distribution_fails_closed() -> None:
	local = {WHEEL: _digest("wheel")}
	published = {SDIST: _digest("sdist")}
	with pytest.raises(select_unpublished.SelectionError, match="not in the verified release"):
		select_unpublished.select_missing(local, published)


def test_local_digests_ignores_non_distribution_files(tmp_path: Path) -> None:
	assets = _assets(tmp_path, {WHEEL: "wheel", "SHA256SUMS": "checksums"})
	assert select_unpublished.local_digests(assets) == {WHEEL: _digest("wheel")}


def test_local_digests_requires_a_distribution(tmp_path: Path) -> None:
	assets = _assets(tmp_path, {"SHA256SUMS": "checksums"})
	with pytest.raises(select_unpublished.SelectionError, match="No distribution files"):
		select_unpublished.local_digests(assets)


def _published_nothing(index: str, project: str, version: str) -> dict[str, str]:
	return {}


def test_main_copies_only_the_missing_files(tmp_path: Path, monkeypatch: Any, capsys: Any) -> None:
	assets = _assets(tmp_path, {WHEEL: "wheel", SDIST: "sdist"})
	output = tmp_path / "to-publish"
	monkeypatch.setattr(select_unpublished, "published_digests", _published_nothing)
	code = select_unpublished.main(
		[
			"--index",
			"pypi",
			"--project",
			"objective-morality",
			"--version",
			"0.5.0",
			"--assets-dir",
			str(assets),
			"--output-dir",
			str(output),
		]
	)
	assert code == 0
	assert sorted(path.name for path in output.iterdir()) == [WHEEL, SDIST]
	assert "Selected 2 of 2 files" in capsys.readouterr().out


def _published_mismatch(index: str, project: str, version: str) -> dict[str, str]:
	return {WHEEL: "0" * 64}


def test_main_fails_closed_on_a_digest_mismatch(
	tmp_path: Path, monkeypatch: Any, capsys: Any
) -> None:
	assets = _assets(tmp_path, {WHEEL: "wheel"})
	output = tmp_path / "to-publish"
	monkeypatch.setattr(select_unpublished, "published_digests", _published_mismatch)
	code = select_unpublished.main(
		[
			"--index",
			"pypi",
			"--project",
			"objective-morality",
			"--version",
			"0.5.0",
			"--assets-dir",
			str(assets),
			"--output-dir",
			str(output),
		]
	)
	assert code == 1
	assert "different SHA-256" in capsys.readouterr().err
	assert not output.exists() or not any(output.iterdir())


def _published_all(index: str, project: str, version: str) -> dict[str, str]:
	return {WHEEL: _digest("wheel"), SDIST: _digest("sdist")}


def test_main_reports_nothing_to_upload(tmp_path: Path, monkeypatch: Any, capsys: Any) -> None:
	assets = _assets(tmp_path, {WHEEL: "wheel", SDIST: "sdist"})
	output = tmp_path / "to-publish"
	monkeypatch.setattr(select_unpublished, "published_digests", _published_all)
	code = select_unpublished.main(
		[
			"--index",
			"testpypi",
			"--project",
			"objective-morality",
			"--version",
			"0.5.0",
			"--assets-dir",
			str(assets),
			"--output-dir",
			str(output),
		]
	)
	assert code == 0
	assert "nothing to upload" in capsys.readouterr().out
	assert not any(output.iterdir())
