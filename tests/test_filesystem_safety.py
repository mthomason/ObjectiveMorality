# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Protective filesystem checks fail closed when identity cannot be established."""

import json
import os
from pathlib import Path

import pytest

from morals.cli import interactive as interaction
from morals.cli import main as cli
from morals.cli.file_safety import (
	PathExistence,
	PathRelation,
	path_existence,
	path_relation,
)


def _work_directory(tmp_path: Path) -> Path:
	directory = tmp_path / "case folder with a space"
	directory.mkdir()
	return directory


def _raise_identity_error(*_args: object, **_kwargs: object) -> bool:
	raise OSError("identity unavailable")


def _assessment_document() -> dict[str, object]:
	return {
		"format": "objective-morality-assessment",
		"version": "1",
		"label": "filesystem safety",
		"premises": {"kantian.maxim_fails_conception": {"value": True}},
	}


def test_path_existence_distinguishes_missing_from_unknown(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	assert path_existence(work / "absent.json").state is PathExistence.MISSING

	target = work / "unknown.json"
	real_stat = os.stat

	def failing_stat(
		path: str | os.PathLike[str],
		*,
		dir_fd: int | None = None,
		follow_symlinks: bool = True,
	) -> os.stat_result:
		if Path(path) == target:
			raise PermissionError("permission denied")
		return real_stat(path, dir_fd=dir_fd, follow_symlinks=follow_symlinks)

	monkeypatch.setattr(os, "stat", failing_stat)
	result = path_existence(target)
	assert result.state is PathExistence.UNKNOWN
	assert "permission denied" in result.detail


def test_path_relation_reports_unknown_identity(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	first = work / "first.json"
	second = work / "second.json"
	first.write_text("first", encoding="utf-8")
	second.write_text("second", encoding="utf-8")
	assert path_relation(first, second).relation is PathRelation.DIFFERENT

	monkeypatch.setattr(os.path, "samefile", _raise_identity_error)
	relation = path_relation(first, second)
	assert relation.relation is PathRelation.UNKNOWN
	assert "identity unavailable" in relation.detail

	with pytest.raises(cli.CommandError, match="refusing to write"):
		cli._paths_collide(first, second)


def test_path_relation_reports_unknown_resolution(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	first = work / "first.json"
	second = work / "second.json"
	first.write_text("first", encoding="utf-8")
	second.write_text("second", encoding="utf-8")
	real_resolve = Path.resolve

	def failing_resolve(self: Path, strict: bool = False) -> Path:
		if self == first:
			raise RuntimeError("circular symbolic link")
		return real_resolve(self, strict=strict)

	monkeypatch.setattr(Path, "resolve", failing_resolve)
	relation = path_relation(first, second)
	assert relation.relation is PathRelation.UNKNOWN
	assert "circular symbolic link" in relation.detail

	with pytest.raises(cli.CommandError, match="refusing to write"):
		cli._paths_collide(first, second)


def test_output_write_refuses_when_resolution_raises_runtime_error(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	input_path = work / "input.json"
	input_path.write_text("original input", encoding="utf-8")
	output_path = work / "report.json"
	output_path.write_text("original report", encoding="utf-8")
	real_resolve = Path.resolve

	def failing_resolve(self: Path, strict: bool = False) -> Path:
		if self == output_path:
			raise RuntimeError("circular symbolic link")
		return real_resolve(self, strict=strict)

	monkeypatch.setattr(Path, "resolve", failing_resolve)
	with pytest.raises(cli.CommandError, match="refusing to write"):
		cli._write_output("replacement", str(output_path), (input_path,))

	assert input_path.read_text(encoding="utf-8") == "original input"
	assert output_path.read_text(encoding="utf-8") == "original report"


def test_json_run_refuses_when_resolution_raises_runtime_error(
	monkeypatch: pytest.MonkeyPatch,
	tmp_path: Path,
	capsys: pytest.CaptureFixture[str],
) -> None:
	work = _work_directory(tmp_path)
	input_path = work / "assessment.json"
	input_path.write_text(json.dumps(_assessment_document()), encoding="utf-8")
	output_path = work / "report.json"
	output_path.write_text("original report", encoding="utf-8")
	real_resolve = Path.resolve

	def failing_resolve(self: Path, strict: bool = False) -> Path:
		if self == output_path:
			raise RuntimeError("circular symbolic link")
		return real_resolve(self, strict=strict)

	monkeypatch.setattr(Path, "resolve", failing_resolve)
	exit_code = cli.main(
		[
			"run",
			str(input_path),
			"--engine",
			"kantian",
			"--output",
			str(output_path),
			"-f",
			"json",
		]
	)
	captured = capsys.readouterr()
	assert exit_code == 1
	assert captured.out == ""
	error = json.loads(captured.err)
	assert error["error_type"] == "runtime"
	assert "refusing to write" in error["error"]
	assert output_path.read_text(encoding="utf-8") == "original report"


def test_circular_symlink_is_refused_without_a_traceback(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	first = work / "first link.json"
	second = work / "second link.json"
	try:
		first.symlink_to(second)
		second.symlink_to(first)
	except (OSError, NotImplementedError):
		pytest.skip("symbolic links are not available on this filesystem")

	protected = work / "protected.json"
	protected.write_text("protected", encoding="utf-8")
	with pytest.raises(cli.CommandError, match="refusing to write"):
		cli._write_output("replacement", str(first), (protected,))
	assert protected.read_text(encoding="utf-8") == "protected"

	with pytest.raises(interaction.InteractiveError, match="refusing to write"):
		interaction._write_text(first, "replacement")
	assert protected.read_text(encoding="utf-8") == "protected"


def test_interactive_write_refuses_when_resolution_raises_runtime_error(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	package = work / "package data"
	package.mkdir()
	(package / "case.json").write_text("packaged", encoding="utf-8")
	target = work / "new case.json"
	target.write_text("original", encoding="utf-8")
	real_resolve = Path.resolve

	def failing_resolve(self: Path, strict: bool = False) -> Path:
		if self == target:
			raise RuntimeError("circular symbolic link")
		return real_resolve(self, strict=strict)

	monkeypatch.setattr(interaction, "PACKAGE_CASE_DIRECTORIES", (package,))
	monkeypatch.setattr(Path, "resolve", failing_resolve)
	with pytest.raises(interaction.InteractiveError, match="refusing to write"):
		interaction._write_text(target, "replacement")

	assert target.read_text(encoding="utf-8") == "original"
	assert (package / "case.json").read_text(encoding="utf-8") == "packaged"


def test_output_write_refuses_when_input_identity_is_unknown(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	input_path = work / "input.json"
	input_path.write_text("original input", encoding="utf-8")
	output_path = work / "report.json"
	output_path.write_text("original report", encoding="utf-8")

	monkeypatch.setattr(os.path, "samefile", _raise_identity_error)
	with pytest.raises(cli.CommandError, match="refusing to write"):
		cli._write_output("replacement", str(output_path), (input_path,))

	assert input_path.read_text(encoding="utf-8") == "original input"
	assert output_path.read_text(encoding="utf-8") == "original report"


def test_json_run_refuses_when_input_identity_is_unknown(
	monkeypatch: pytest.MonkeyPatch,
	tmp_path: Path,
	capsys: pytest.CaptureFixture[str],
) -> None:
	work = _work_directory(tmp_path)
	input_path = work / "assessment.json"
	input_path.write_text(json.dumps(_assessment_document()), encoding="utf-8")
	output_path = work / "report.json"
	output_path.write_text("original report", encoding="utf-8")

	monkeypatch.setattr(os.path, "samefile", _raise_identity_error)
	exit_code = cli.main(
		[
			"run",
			str(input_path),
			"--engine",
			"kantian",
			"--output",
			str(output_path),
			"-f",
			"json",
		]
	)
	captured = capsys.readouterr()
	assert exit_code == 1
	assert captured.out == ""
	error = json.loads(captured.err)
	assert error["error_type"] == "runtime"
	assert "refusing to write" in error["error"]
	assert output_path.read_text(encoding="utf-8") == "original report"


def test_packaged_case_check_refuses_unknown_identity(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	package = work / "package data"
	package.mkdir()
	(package / "case.json").write_text("packaged", encoding="utf-8")
	output_path = work / "report.json"
	output_path.write_text("original report", encoding="utf-8")

	monkeypatch.setattr(cli, "BUNDLED_DOCUMENTS_DIRECTORY", package)
	monkeypatch.setattr(os.path, "samefile", _raise_identity_error)
	with pytest.raises(cli.CommandError, match="refusing to write"):
		cli._write_output("replacement", str(output_path), ())

	assert output_path.read_text(encoding="utf-8") == "original report"
	assert (package / "case.json").read_text(encoding="utf-8") == "packaged"


def test_packaged_case_check_refuses_unknown_existence(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	output_path = work / "report.json"
	real_stat = os.stat

	def failing_stat(
		path: str | os.PathLike[str],
		*,
		dir_fd: int | None = None,
		follow_symlinks: bool = True,
	) -> os.stat_result:
		if Path(path) == output_path:
			raise PermissionError("permission denied")
		return real_stat(path, dir_fd=dir_fd, follow_symlinks=follow_symlinks)

	monkeypatch.setattr(os, "stat", failing_stat)
	with pytest.raises(cli.CommandError, match="Could not determine whether"):
		cli._packaged_case_conflict(output_path)


def test_packaged_case_hard_link_is_detected(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	package = work / "package data"
	package.mkdir()
	packaged = package / "case.json"
	packaged.write_text("packaged", encoding="utf-8")
	alias = work / "hard alias.json"
	try:
		os.link(packaged, alias)
	except OSError:
		pytest.skip("hard links are not available on this filesystem")

	monkeypatch.setattr(cli, "BUNDLED_DOCUMENTS_DIRECTORY", package)
	conflict = cli._packaged_case_conflict(alias)
	assert conflict is not None
	assert os.path.samefile(conflict, packaged)

	with pytest.raises(cli.CommandError, match="packaged case"):
		cli._write_output("replacement", str(alias), ())
	assert packaged.read_text(encoding="utf-8") == "packaged"


def test_ordinary_output_creation_still_succeeds(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	output_path = work / "new report.json"
	cli._write_output("report text\n", str(output_path), ())
	assert output_path.read_text(encoding="utf-8") == "report text\n"


def test_interactive_same_path_refuses_unknown_identity(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	first = work / "first.json"
	second = work / "second.json"
	first.write_text("first", encoding="utf-8")
	second.write_text("second", encoding="utf-8")

	monkeypatch.setattr(os.path, "samefile", _raise_identity_error)
	with pytest.raises(interaction.InteractiveError, match="refusing to write"):
		interaction._same_path(first, second)


def test_interactive_write_refuses_unknown_package_identity(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	package = work / "package data"
	package.mkdir()
	(package / "case.json").write_text("packaged", encoding="utf-8")
	target = work / "new case.json"
	target.write_text("original", encoding="utf-8")

	monkeypatch.setattr(interaction, "PACKAGE_CASE_DIRECTORIES", (package,))
	monkeypatch.setattr(os.path, "samefile", _raise_identity_error)
	with pytest.raises(interaction.InteractiveError, match="refusing to write"):
		interaction._write_text(target, "replacement")

	assert target.read_text(encoding="utf-8") == "original"
	assert (package / "case.json").read_text(encoding="utf-8") == "packaged"


def test_interactive_package_hard_link_is_detected(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	work = _work_directory(tmp_path)
	package = work / "package data"
	package.mkdir()
	packaged = package / "case.json"
	packaged.write_text("packaged", encoding="utf-8")
	alias = work / "hard alias.json"
	try:
		os.link(packaged, alias)
	except OSError:
		pytest.skip("hard links are not available on this filesystem")

	monkeypatch.setattr(interaction, "PACKAGE_CASE_DIRECTORIES", (package,))
	assert interaction._is_package_path(alias) is True
	with pytest.raises(interaction.InteractiveError, match="package data"):
		interaction._write_text(alias, "replacement")
	assert packaged.read_text(encoding="utf-8") == "packaged"


def test_interactive_ordinary_write_still_succeeds(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	target = work / "new case.json"
	interaction._write_text(target, "case text\n")
	assert target.read_text(encoding="utf-8") == "case text\n"
