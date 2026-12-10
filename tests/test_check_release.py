# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Checks for the release-verification script."""

import io
import tarfile
import zipfile
from pathlib import Path

import morals
from morals.data.catalog import BUNDLED_CASES
from morals.data.document_cases import BUNDLED_DOCUMENT_CASES, NONPUBLIC_DOCUMENT_CASES
from scripts import check_release

ROOT = Path(__file__).resolve().parents[1]
VERSION = morals.__version__
WHEEL_NAME = f"objective_morality-{VERSION}-py3-none-any.whl"
SDIST_NAME = f"objective_morality-{VERSION}.tar.gz"
DIST_INFO = f"objective_morality-{VERSION}.dist-info"


def _module_paths() -> tuple[str, ...]:
	"""Return every first-party Python module the artifacts must contain."""
	return tuple(
		path.relative_to(ROOT).as_posix()
		for path in sorted((ROOT / "morals").rglob("*.py"))
		if "__pycache__" not in path.parts
	)


def _metadata(requires_dist: tuple[str, ...] = ()) -> str:
	lines = [
		"Metadata-Version: 2.4",
		"Name: objective-morality",
		f"Version: {VERSION}",
		"Requires-Python: >=3.11",
		"License-Expression: MIT",
	]
	for requirement in requires_dist:
		lines.append(f"Requires-Dist: {requirement}")
	return "\n".join(lines) + "\n"


def _write_wheel(
	tmp_path: Path,
	*,
	requires_dist: tuple[str, ...] = (),
	include_py_typed: bool = True,
	include_license: bool = True,
	cases: tuple[str, ...] = BUNDLED_CASES,
	document_cases: tuple[str, ...] = BUNDLED_DOCUMENT_CASES + NONPUBLIC_DOCUMENT_CASES,
	modules: tuple[str, ...] = (),
) -> Path:
	path = tmp_path / WHEEL_NAME
	if not modules:
		modules = _module_paths()
	with zipfile.ZipFile(path, "w") as archive:
		archive.writestr(f"{DIST_INFO}/METADATA", _metadata(requires_dist))
		if include_py_typed:
			archive.writestr("morals/py.typed", "")
		if include_license:
			archive.writestr(f"{DIST_INFO}/licenses/LICENSE", "MIT License\n")
		for module in modules:
			archive.writestr(module, "")
		for case in cases:
			archive.writestr(f"morals/data/cases/{case}.json", "{}")
		for case in document_cases:
			archive.writestr(f"morals/data/cases_v2/{case}.json", "{}")
	return path


def _write_sdist(
	tmp_path: Path,
	*,
	extra_members: tuple[str, ...] = (),
	document_cases: tuple[str, ...] = BUNDLED_DOCUMENT_CASES + NONPUBLIC_DOCUMENT_CASES,
	modules: tuple[str, ...] = (),
) -> Path:
	path = tmp_path / SDIST_NAME
	top = f"objective_morality-{VERSION}"
	if not modules:
		modules = _module_paths()
	members = {
		f"{top}/README.md": "# Objective Morality\n",
		f"{top}/LICENSE": "MIT License\n",
		f"{top}/pyproject.toml": '[project]\nname = "objective-morality"\n',
		f"{top}/morals/__init__.py": "",
		f"{top}/morals/py.typed": "",
		f"{top}/morals/_version.py": f'__version__ = "{VERSION}"\n',
		f"{top}/objective_morality.egg-info/PKG-INFO": _metadata(
			('pytest>=7; extra == "dev"', 'build>=1.2; extra == "build"')
		),
	}
	for module in modules:
		members[f"{top}/{module}"] = ""
	for case in BUNDLED_CASES:
		members[f"{top}/morals/data/cases/{case}.json"] = "{}"
	for case in document_cases:
		members[f"{top}/morals/data/cases_v2/{case}.json"] = "{}"
	for extra in extra_members:
		members[f"{top}/{extra}"] = "local\n"
	with tarfile.open(path, "w:gz") as archive:
		for name, content in members.items():
			data = content.encode("utf-8")
			info = tarfile.TarInfo(name)
			info.size = len(data)
			archive.addfile(info, io.BytesIO(data))
	return path


def test_current_version_matches_the_tree() -> None:
	assert check_release.check_version(VERSION) == []


def test_a_wrong_version_is_reported() -> None:
	problems = check_release.check_version("0.0.0")
	assert problems


def test_a_clean_wheel_passes(tmp_path: Path) -> None:
	problems = check_release.check_wheel(_write_wheel(tmp_path), VERSION)
	assert problems == []


def test_dev_extras_are_not_mandatory_dependencies(tmp_path: Path) -> None:
	wheel = _write_wheel(tmp_path, requires_dist=('pytest>=7; extra == "dev"',))
	assert check_release.check_wheel(wheel, VERSION) == []


def test_a_mandatory_dependency_fails(tmp_path: Path) -> None:
	wheel = _write_wheel(tmp_path, requires_dist=("requests>=2",))
	assert any(
		"runtime dependency required by default" in problem
		for problem in check_release.check_wheel(wheel, VERSION)
	)


def test_an_extra_or_an_independently_satisfied_marker_is_mandatory(tmp_path: Path) -> None:
	# The second alternative holds in a default install even without the extra.
	wheel = _write_wheel(
		tmp_path,
		requires_dist=('demo-dep>=1; extra == "dev" or python_version >= "3.11"',),
	)
	assert any(
		"runtime dependency required by default" in problem
		for problem in check_release.check_wheel(wheel, VERSION)
	)


def test_an_extra_and_a_python_version_marker_is_optional(tmp_path: Path) -> None:
	wheel = _write_wheel(
		tmp_path,
		requires_dist=('demo-dep>=1; extra == "dev" and python_version >= "3.11"',),
	)
	assert check_release.check_wheel(wheel, VERSION) == []


def test_two_extra_alternatives_are_optional(tmp_path: Path) -> None:
	wheel = _write_wheel(
		tmp_path,
		requires_dist=('demo-dep>=1; extra == "dev" or extra == "build"',),
	)
	assert check_release.check_wheel(wheel, VERSION) == []


def test_a_python_version_marker_on_an_older_supported_version_is_mandatory(
	tmp_path: Path,
) -> None:
	# The check evaluates markers for every supported Python version, not only
	# the interpreter running the check.
	wheel = _write_wheel(
		tmp_path,
		requires_dist=('demo-dep>=1; python_version < "3.12"',),
	)
	assert any(
		"runtime dependency required by default" in problem
		for problem in check_release.check_wheel(wheel, VERSION)
	)


def test_a_platform_specific_marker_is_mandatory(tmp_path: Path) -> None:
	# The check evaluates the supported platforms, not only the one running it.
	wheel = _write_wheel(
		tmp_path,
		requires_dist=('demo-dep>=1; sys_platform == "win32"',),
	)
	assert any(
		"runtime dependency required by default" in problem
		for problem in check_release.check_wheel(wheel, VERSION)
	)


def test_a_platform_marker_guarded_by_an_extra_is_optional(tmp_path: Path) -> None:
	wheel = _write_wheel(
		tmp_path,
		requires_dist=('demo-dep>=1; extra == "dev" and sys_platform == "win32"',),
	)
	assert check_release.check_wheel(wheel, VERSION) == []


def test_an_invalid_requirement_fails(tmp_path: Path) -> None:
	wheel = _write_wheel(tmp_path, requires_dist=("not a valid requirement ???",))
	assert any(
		"invalid Requires-Dist" in problem for problem in check_release.check_wheel(wheel, VERSION)
	)


def test_a_wheel_missing_the_typing_marker_fails(tmp_path: Path) -> None:
	wheel = _write_wheel(tmp_path, include_py_typed=False)
	assert any("py.typed" in problem for problem in check_release.check_wheel(wheel, VERSION))


def test_a_wheel_missing_its_license_fails(tmp_path: Path) -> None:
	wheel = _write_wheel(tmp_path, include_license=False)
	assert any("LICENSE" in problem for problem in check_release.check_wheel(wheel, VERSION))


def test_a_wheel_missing_a_case_fails(tmp_path: Path) -> None:
	partial = tuple(name for name in BUNDLED_CASES if name != "trolley_switch")
	wheel = _write_wheel(tmp_path, cases=partial)
	problems = check_release.check_wheel(wheel, VERSION)
	assert any("missing bundled cases" in problem for problem in problems)


def test_a_wheel_missing_a_document_case_fails(tmp_path: Path) -> None:
	partial = tuple(name for name in BUNDLED_DOCUMENT_CASES if name != "trolley_multitradition")
	wheel = _write_wheel(tmp_path, document_cases=partial)
	problems = check_release.check_wheel(wheel, VERSION)
	assert any(
		"missing bundled document cases" in problem and "trolley_multitradition" in problem
		for problem in problems
	)


def test_a_wheel_with_an_unexpected_document_case_fails(tmp_path: Path) -> None:
	extra = BUNDLED_DOCUMENT_CASES + ("retired_document",)
	wheel = _write_wheel(tmp_path, document_cases=extra)
	problems = check_release.check_wheel(wheel, VERSION)
	assert any(
		"unexpected case files" in problem and "retired_document" in problem for problem in problems
	)


def test_a_wheel_missing_a_philosophy_module_fails(tmp_path: Path) -> None:
	modules = tuple(path for path in _module_paths() if path != "morals/philosophy/canonical.py")
	wheel = _write_wheel(tmp_path, modules=modules)
	problems = check_release.check_wheel(wheel, VERSION)
	assert any(
		"missing Python modules" in problem and "morals/philosophy/canonical.py" in problem
		for problem in problems
	)


def test_a_clean_sdist_passes(tmp_path: Path) -> None:
	problems = check_release.check_sdist(_write_sdist(tmp_path), VERSION)
	assert problems == []


def test_an_sdist_missing_a_document_case_fails(tmp_path: Path) -> None:
	partial = tuple(name for name in BUNDLED_DOCUMENT_CASES if name != "rossian_judgment_required")
	sdist = _write_sdist(tmp_path, document_cases=partial)
	problems = check_release.check_sdist(sdist, VERSION)
	assert any(
		"missing bundled document cases" in problem and "rossian_judgment_required" in problem
		for problem in problems
	)


def test_an_sdist_missing_a_philosophy_module_fails(tmp_path: Path) -> None:
	modules = tuple(
		path for path in _module_paths() if path != "morals/philosophy/traditions/jain.py"
	)
	sdist = _write_sdist(tmp_path, modules=modules)
	problems = check_release.check_sdist(sdist, VERSION)
	assert any(
		"missing Python modules" in problem and "morals/philosophy/traditions/jain.py" in problem
		for problem in problems
	)


def test_an_sdist_with_local_files_fails(tmp_path: Path) -> None:
	sdist = _write_sdist(tmp_path, extra_members=("morals/__pycache__/x.pyc",))
	problems = check_release.check_sdist(sdist, VERSION)
	assert any("compiled artifact" in problem for problem in problems)


def test_an_sdist_with_the_removed_license_fails(tmp_path: Path) -> None:
	sdist = _write_sdist(tmp_path, extra_members=("LICENSE-UNLICENSE",))
	problems = check_release.check_sdist(sdist, VERSION)
	assert any("LICENSE-UNLICENSE" in problem for problem in problems)


def test_main_version_mode_and_exit_codes() -> None:
	assert check_release.main(["--version", VERSION]) == 0
	assert check_release.main(["--version", "0.0.0"]) == 1


def test_main_dist_mode_accepts_built_artifacts(tmp_path: Path) -> None:
	arguments = ["--check-dist", str(_write_wheel(tmp_path)), str(_write_sdist(tmp_path))]
	assert check_release.main(arguments) == 0


def test_the_nonpublic_suicide_reconstruction_is_an_expected_package_file() -> None:
	"""The package ships suicide for regression, not as a public case.

	The wheel check expects the complete packaged set, including the nonpublic
	document, while still rejecting any other unexpected JSON file.
	"""
	from scripts.check_release import PACKAGED_DOCUMENT_CASES

	assert "suicide" in PACKAGED_DOCUMENT_CASES
	assert "suicide" not in BUNDLED_DOCUMENT_CASES
