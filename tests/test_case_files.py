# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Bundled cases are packaged, discoverable, and identical from a wheel."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Optional

import pytest

from morals import bundled_case_names, load_bundled_case

ROOT = Path(__file__).resolve().parents[1]
CASE_COUNT = 15

# Keep throwaway directories alive for the whole session; TemporaryDirectory
# removes them when it is garbage-collected at process exit.
_TEMPORARY_DIRECTORIES: list[tempfile.TemporaryDirectory[str]] = []
_BUILT_WHEEL: Optional[Path] = None
_INSTALLED_VENV: Optional[Path] = None


def test_bundled_cases_are_listed_and_loaded_from_any_directory(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
	names = bundled_case_names()
	assert len(names) == CASE_COUNT
	assert "trolley_switch" in names
	assert "suicide" in names

	monkeypatch.chdir(tmp_path)
	context = load_bundled_case("trolley_switch")
	assert context.action_description.startswith("Pulled a lever")


def test_unknown_bundled_case_names_the_available_cases() -> None:
	with pytest.raises(ValueError) as error:
		load_bundled_case("not_a_case")
	assert "Available cases" in str(error.value)
	assert "trolley_switch" in str(error.value)


def test_bundled_case_lookup_rejects_paths_and_traversal() -> None:
	for name in (
		"../trolley_switch",
		"../../etc/passwd",
		"/etc/passwd",
		"morals/data/cases/trolley_switch",
		"trolley_switch.json",
		"TrolleySwitch",
		"",
		"..",
		"subdir/../../trolley_switch",
		"trolley_switch\x00",
	):
		with pytest.raises(ValueError):
			load_bundled_case(name)


def _new_temporary_directory(prefix: str) -> Path:
	temporary = tempfile.TemporaryDirectory(prefix=prefix)
	_TEMPORARY_DIRECTORIES.append(temporary)
	return Path(temporary.name)


def _built_wheel() -> Path:
	"""Build the project wheel once and return its path."""
	global _BUILT_WHEEL
	if _BUILT_WHEEL is not None:
		return _BUILT_WHEEL
	wheel_directory = _new_temporary_directory("om wheel ")
	completed = subprocess.run(
		[
			sys.executable,
			"-m",
			"pip",
			"wheel",
			"--no-deps",
			"--wheel-dir",
			str(wheel_directory),
			str(ROOT),
		],
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stdout + completed.stderr
	wheels = sorted(wheel_directory.glob("*.whl"))
	assert wheels, "pip wheel produced no wheel"
	_BUILT_WHEEL = wheels[0]
	return _BUILT_WHEEL


def _venv_python(venv_directory: Path) -> str:
	if os.name == "nt":
		return str(venv_directory / "Scripts" / "python.exe")
	return str(venv_directory / "bin" / "python")


def _venv_script(venv_directory: Path, name: str) -> str:
	if os.name == "nt":
		return str(venv_directory / "Scripts" / name)
	return str(venv_directory / "bin" / name)


def _installed_venv() -> Path:
	"""Create one virtual environment and install the wheel into it."""
	global _INSTALLED_VENV
	if _INSTALLED_VENV is not None:
		return _INSTALLED_VENV
	venv_directory = _new_temporary_directory("om installed ")
	subprocess.run(
		[sys.executable, "-m", "venv", str(venv_directory)],
		capture_output=True,
		text=True,
		check=True,
	)
	completed = subprocess.run(
		[
			_venv_python(venv_directory),
			"-m",
			"pip",
			"install",
			"--no-deps",
			"--quiet",
			str(_built_wheel()),
		],
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stdout + completed.stderr
	_INSTALLED_VENV = venv_directory
	return _INSTALLED_VENV


def _clean_environment() -> dict[str, str]:
	environment = dict(os.environ)
	environment.pop("PYTHONPATH", None)
	return environment


def _run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
	return subprocess.run(
		command,
		cwd=str(cwd),
		env=_clean_environment(),
		capture_output=True,
		text=True,
		check=False,
	)


def test_wheel_contains_every_bundled_case() -> None:
	with zipfile.ZipFile(_built_wheel()) as archive:
		names = archive.namelist()
	case_files = [name for name in names if name.startswith("morals/data/cases/")]
	assert len(case_files) == CASE_COUNT
	assert "morals/data/cases/trolley_switch.json" in case_files
	assert "morals/py.typed" in names


def test_installed_console_script_and_module_behave_identically(tmp_path: Path) -> None:
	venv_directory = _installed_venv()
	venv_python = _venv_python(venv_directory)
	console_script = _venv_script(venv_directory, "morals")
	working_directory = tmp_path / "not the repository"
	working_directory.mkdir()

	commands: tuple[tuple[str, ...], ...] = (
		("--version",),
		("cases", "--format", "json"),
		("run", "--case", "trolley_switch", "--format", "json"),
		("run", "--case", "not_a_case"),
		("run",),
		("new",),
		("compare", "--case", "trolley_switch", "--case", "trolley_fat_man", "--format", "json"),
		(
			"sweep",
			"--case",
			"trolley_switch",
			"--premise",
			"consequences.net_utility",
			"--from",
			"3",
			"--to",
			"5",
			"--step",
			"1",
			"--format",
			"json",
		),
		("sweep", "--case", "trolley_switch", "--premise", "nope", "--values", "0,1"),
		("batch", "--case", "trolley_switch", "--case", "trolley_fat_man", "--format", "json"),
		("batch", "--case", "not_a_case", "--format", "json"),
	)
	for arguments in commands:
		through_script = _run([console_script, *arguments], working_directory)
		through_module = _run([venv_python, "-m", "morals", *arguments], working_directory)
		assert through_script.returncode == through_module.returncode, arguments
		assert through_script.stdout == through_module.stdout, arguments
		assert through_script.stderr == through_module.stderr, arguments


def test_installed_case_runs_outside_the_repository(tmp_path: Path) -> None:
	venv_python = _venv_python(_installed_venv())
	working_directory = tmp_path / "elsewhere"
	working_directory.mkdir()
	completed = _run(
		[venv_python, "-m", "morals", "run", "--case", "trolley_switch", "--format", "json"],
		working_directory,
	)
	assert completed.returncode == 0, completed.stderr
	document: dict[str, Any] = json.loads(completed.stdout)
	assert document["document"] == "evaluation-report"
	assert document["case"]["label"] == "trolley_switch"
	assert document["summary"]["total"] == 28
	kantian = next(engine for engine in document["engines"] if engine["engine_id"] == "kantian")
	assert kantian["status"] == "undetermined"


def test_installed_new_and_compare_work_outside_the_repository(tmp_path: Path) -> None:
	venv_directory = _installed_venv()
	venv_python = _venv_python(venv_directory)
	console_script = _venv_script(venv_directory, "morals")
	working_directory = tmp_path / "outside the checkout"
	working_directory.mkdir()

	template_path = working_directory / "my_case.json"
	created = _run(
		[
			console_script,
			"new",
			"--case",
			"trolley_switch",
			"--document-format",
			"complete",
			"--output",
			str(template_path),
		],
		working_directory,
	)
	assert created.returncode == 0, created.stderr
	assert template_path.is_file()

	validated = _run(
		[venv_python, "-m", "morals", "validate", str(template_path)], working_directory
	)
	assert validated.returncode == 0, validated.stderr

	compared = _run(
		[console_script, "compare", str(template_path), str(template_path), "--format", "json"],
		working_directory,
	)
	assert compared.returncode == 0, compared.stderr
	comparison: dict[str, Any] = json.loads(compared.stdout)
	assert comparison["summary"]["unchanged"] == 1
	assert comparison["summary"]["engines"] == 28
	assert comparison["premise_diff"] == []

	swept = _run(
		[
			console_script,
			"sweep",
			str(template_path),
			"--premise",
			"consequences.net_utility",
			"--from",
			"3",
			"--to",
			"5",
			"--step",
			"1",
			"--format",
			"json",
		],
		working_directory,
	)
	assert swept.returncode == 0, swept.stderr
	sweep_document: dict[str, Any] = json.loads(swept.stdout)
	assert sweep_document["swept"]["key"] == "consequences.net_utility"
	assert sweep_document["summary"]["evaluations"] == 3

	batched = _run(
		[console_script, "batch", str(template_path), "--format", "json"], working_directory
	)
	# The version-1 complete case is partial under the canonical profile, so the
	# batch command reports success of evaluation but exits 1 for unresolved
	# cases.
	assert batched.returncode == 1, batched.stderr
	batch_document: dict[str, Any] = json.loads(batched.stdout)
	assert batch_document["summary"]["evaluated"] == 1
	assert batch_document["summary"]["errors"] == 0
	assert batch_document["summary"]["determined"] == 0
	assert batch_document["summary"]["partial"] == 1

	refused = _run([console_script, "new", "--output", str(template_path)], working_directory)
	assert refused.returncode == 1
	assert "use --force" in refused.stderr
