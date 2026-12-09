# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The computation layer is standard-library-only and independent of the app layers."""

from __future__ import annotations

import ast
import os
import subprocess
import sys
from pathlib import Path

import morals
import morals.computation

PACKAGE = Path(morals.computation.__file__).resolve().parent
ROOT = Path(morals.__file__).resolve().parents[1]
FORBIDDEN_PREFIXES = (
	"morals.philosophy",
	"morals.adapters",
	"morals.application",
	"morals.cli",
)


def _imported_modules(path: Path) -> set[str]:
	tree = ast.parse(path.read_text(encoding="utf-8"))
	modules: set[str] = set()
	for node in ast.walk(tree):
		if isinstance(node, ast.Import):
			for alias in node.names:
				modules.add(alias.name)
		elif isinstance(node, ast.ImportFrom):
			if node.level:
				continue  # relative import inside the package
			if node.module is not None:
				modules.add(node.module)
	return modules


def test_computation_imports_no_application_layers() -> None:
	for path in sorted(PACKAGE.glob("*.py")):
		for module in _imported_modules(path):
			for forbidden in FORBIDDEN_PREFIXES:
				assert not module.startswith(forbidden), f"{path.name} imports {module}"


def test_computation_imports_only_the_standard_library() -> None:
	standard_library = sys.stdlib_module_names
	for path in sorted(PACKAGE.glob("*.py")):
		for module in _imported_modules(path):
			root = module.split(".")[0]
			assert root in standard_library, f"{path.name} imports non-stdlib {module}"
			if module.startswith("morals."):
				assert module == "morals.computation" or module.startswith("morals.computation."), (
					f"{path.name} imports {module}"
				)


def test_package_root_defers_the_analysis_graph() -> None:
	code = "\n".join(
		[
			"import sys, morals",
			"assert 'analyze_sufficiency' in morals.__all__",
			"assert 'morals.computation' not in sys.modules",
			"assert 'morals.adapters.engine_adapter' not in sys.modules",
			"assert 'morals.adapters.sufficiency' not in sys.modules",
			"assert 'morals.adapters.declared_domains' not in sys.modules",
		]
	)
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	completed = subprocess.run(
		[sys.executable, "-c", code],
		env=environment,
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr


def test_importing_morals_does_not_load_computation() -> None:
	code = "import sys, morals; assert 'morals.computation' not in sys.modules"
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	completed = subprocess.run(
		[sys.executable, "-c", code],
		env=environment,
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr


def test_public_exports_exist_and_are_unique() -> None:
	missing = [name for name in morals.computation.__all__ if not hasattr(morals.computation, name)]
	assert not missing, f"missing exports: {missing}"
	assert len(morals.computation.__all__) == len(set(morals.computation.__all__))
