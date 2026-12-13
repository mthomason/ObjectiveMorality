# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The plugin launcher: pins, reuse, locking, and failure messages."""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER_SOURCE = ROOT / "integrations" / "mcp_launcher" / "objective_morality_launcher.py"
LAUNCH_SOURCE = ROOT / "integrations" / "mcp_launcher" / "launch.sh"
BUNDLE = ROOT / "plugins" / "objective-morality" / "mcp" / "objective-morality.mcpb"
LOCK = ROOT / "integrations" / "mcp_launcher" / "requirements.lock"


def _launcher_module() -> ModuleType:
	spec = importlib.util.spec_from_file_location("objective_morality_launcher", LAUNCHER_SOURCE)
	assert spec is not None and spec.loader is not None
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


def _pins(path: Path) -> dict[str, str]:
	pins: dict[str, str] = {}
	for line in path.read_text(encoding="utf-8").splitlines():
		stripped = line.strip()
		if not stripped or stripped.startswith("#"):
			continue
		match = re.match(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)", stripped)
		if match:
			pins[match.group(1).lower().replace("_", "-")] = match.group(2)
	return pins


def _extract_bundle(destination: Path) -> Path:
	with zipfile.ZipFile(BUNDLE) as archive:
		archive.extractall(destination)
	return destination / "launcher"


def _site_packages(environment: Path) -> Path:
	if os.name == "nt":
		return environment / "Lib" / "site-packages"
	version = "python%d.%d" % sys.version_info[:2]
	return environment / "lib" / version / "site-packages"


def _ready_environment(
	module: ModuleType,
	data: Path,
	config: dict[str, Any],
	lock_sha256: str,
) -> Path:
	"""Create a small importable stand-in for a provisioned environment.

	The caller supplies the digest of the lock file the launcher under test
	actually reads. Source checkouts and the bundle may be checked out with
	different line endings, so recomputing it from the other tree is wrong.
	"""
	digest = lock_sha256
	environment = Path(module._environment_directory(data, config, digest))
	python = module._venv_python(environment)
	python.parent.mkdir(parents=True, exist_ok=True)
	(environment / "pyvenv.cfg").write_text(
		"home = " + str(Path(sys.executable).parent) + "\ninclude-system-site-packages = false\n",
		encoding="utf-8",
	)
	if os.name == "nt":
		shutil.copyfile(sys.executable, python)
	else:
		python.symlink_to(Path(sys.executable))
	site_packages = _site_packages(environment)
	for name, version in (
		("objective_morality_mcp", config["server_version"]),
		("morals", config["engine_version"]),
	):
		package = site_packages / name
		package.mkdir(parents=True, exist_ok=True)
		(package / "__init__.py").write_text(
			"__version__ = " + repr(version) + "\n",
			encoding="utf-8",
		)
	state = {
		"server_version": config["server_version"],
		"engine_version": config["engine_version"],
		"lock_sha256": digest,
		"python": str(python),
		"created": "2026-12-13T00:00:00Z",
	}
	(environment / "launcher-state.json").write_text(json.dumps(state), encoding="utf-8")
	return environment


def test_the_hash_lock_covers_the_pinned_server_and_engine() -> None:
	pins = _pins(LOCK)
	assert pins["objective-morality-mcp"] == "0.1.0"
	assert pins["objective-morality"] == "0.10.0"
	assert pins["mcp"] == "2.3.0"
	assert pins["mcp-types"] == "2.3.0"
	assert pins["pydantic"] == "2.14.4"
	assert pins["pydantic-core"] == "2.50.5"
	assert pins["pywin32"] == "312"
	text = LOCK.read_text(encoding="utf-8")
	assert "pywin32==312 ; sys_platform == 'win32'" in text
	# Every requirement block carries at least one SHA-256 hash. pip refuses
	# an unpinned or unhashed requirement under --require-hashes.
	for block in text.split("\n\n"):
		if not block.strip() or block.lstrip().startswith("#"):
			continue
		assert "==" in block
		assert "--hash=sha256:" in block


def test_the_lock_agrees_with_the_ci_runtime_constraints() -> None:
	lock_pins = _pins(LOCK)
	constraints = _pins(ROOT / "integrations" / "mcp" / "constraints-runtime-ci.txt")
	for name, version in constraints.items():
		assert lock_pins.get(name) == version, name


def test_a_ready_private_environment_is_reused(tmp_path: Path) -> None:
	module = _launcher_module()
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	config = json.loads((launcher_dir / "config.json").read_text(encoding="utf-8"))
	data = tmp_path / "plugin data"
	digest = module._lock_digest(launcher_dir / str(config["lock_file"]))
	environment = _ready_environment(module, data, config, digest)
	assert module._environment_is_ready(environment, config, digest)
	completed = subprocess.run(
		[sys.executable, str(launcher_dir / "objective_morality_launcher.py"), "--doctor"],
		env={**os.environ, "OBJECTIVE_MORALITY_MCP_DATA": str(data)},
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr
	assert "environment ready: yes" in completed.stdout
	assert "lock SHA-256: " + digest in completed.stdout
	assert str(data) in completed.stdout
	assert "uvx:" in completed.stdout


def test_a_missing_environment_is_reported_by_the_doctor(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	data = tmp_path / "no environment"
	completed = subprocess.run(
		[sys.executable, str(launcher_dir / "objective_morality_launcher.py"), "--doctor"],
		env={**os.environ, "OBJECTIVE_MORALITY_MCP_DATA": str(data)},
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0
	assert "environment ready: no" in completed.stdout


def test_the_state_records_the_shipped_dependency_lock_digest(tmp_path: Path) -> None:
	module = _launcher_module()
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	config = json.loads((launcher_dir / "config.json").read_text(encoding="utf-8"))
	digest = module._lock_digest(launcher_dir / str(config["lock_file"]))
	environment = _ready_environment(module, tmp_path / "data", config, digest)
	state = json.loads((environment / "launcher-state.json").read_text(encoding="utf-8"))
	assert state["lock_sha256"] == digest
	assert len(digest) == 64


def test_a_changed_dependency_lock_selects_a_new_environment(tmp_path: Path) -> None:
	module = _launcher_module()
	config = {"server_version": "0.1.0", "engine_version": "0.10.0"}
	data = tmp_path / "data"
	first = "1" * 64
	second = "2" * 64
	environment = _ready_environment(module, data, config, first)
	assert module._environment_is_ready(environment, config, first)
	assert not module._environment_is_ready(environment, config, second)
	assert module._environment_directory(data, config, first) != module._environment_directory(
		data, config, second
	)


def test_a_legacy_state_without_a_dependency_digest_is_not_reused(tmp_path: Path) -> None:
	module = _launcher_module()
	config = {"server_version": "0.1.0", "engine_version": "0.10.0"}
	digest = "3" * 64
	environment = _ready_environment(module, tmp_path / "data", config, digest)
	state_path = environment / "launcher-state.json"
	state = json.loads(state_path.read_text(encoding="utf-8"))
	del state["lock_sha256"]
	state_path.write_text(json.dumps(state), encoding="utf-8")
	assert not module._environment_is_ready(environment, config, digest)


def test_a_damaged_environment_is_not_reused(tmp_path: Path) -> None:
	module = _launcher_module()
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	config = json.loads((launcher_dir / "config.json").read_text(encoding="utf-8"))
	data = tmp_path / "data"
	digest = module._lock_digest(launcher_dir / str(config["lock_file"]))
	environment = _ready_environment(module, data, config, digest)
	shutil.rmtree(_site_packages(environment) / "morals")
	assert not module._environment_is_ready(environment, config, digest)
	completed = subprocess.run(
		[sys.executable, str(launcher_dir / "objective_morality_launcher.py"), "--doctor"],
		env={**os.environ, "OBJECTIVE_MORALITY_MCP_DATA": str(data)},
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, completed.stderr
	assert "environment ready: no" in completed.stdout


def test_a_missing_interpreter_is_not_ready(tmp_path: Path) -> None:
	module = _launcher_module()
	config = {"server_version": "0.1.0", "engine_version": "0.10.0"}
	digest = "4" * 64
	environment = _ready_environment(module, tmp_path / "data", config, digest)
	module._venv_python(environment).unlink()
	assert not module._environment_is_ready(environment, config, digest)


def test_an_interrupted_replacement_is_recovered(tmp_path: Path) -> None:
	module = _launcher_module()
	config = {"server_version": "0.1.0", "engine_version": "0.10.0"}
	digest = "5" * 64
	data = tmp_path / "data"
	environment = _ready_environment(module, data, config, digest)
	target = Path(module._environment_directory(data, config, digest))
	previous = data / (module.PREVIOUS_PREFIX + target.name + "-123")
	environment.rename(previous)
	assert not target.exists()
	module._recover_previous_environment(data, target)
	assert target.is_dir()
	assert module._environment_is_ready(target, config, digest)


def test_activation_replaces_the_environment_non_destructively(tmp_path: Path) -> None:
	module = _launcher_module()
	data = tmp_path / "data"
	target = data / "venv-new"
	target.mkdir(parents=True)
	(target / "old").write_text("old", encoding="utf-8")
	staging = data / (module.PROVISION_PREFIX + "test") / "venv"
	staging.mkdir(parents=True)
	(staging / "new").write_text("new", encoding="utf-8")
	module._activate_environment(staging, target, data)
	assert (target / "new").is_file()
	assert not (target / "old").exists()
	assert not list(data.glob(module.PREVIOUS_PREFIX + "*"))


def test_a_failed_activation_restores_the_previous_environment(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
	module = _launcher_module()
	data = tmp_path / "data"
	target = data / "venv-new"
	target.mkdir(parents=True)
	(target / "old").write_text("old", encoding="utf-8")
	staging = data / (module.PROVISION_PREFIX + "test") / "venv"
	staging.mkdir(parents=True)
	(staging / "new").write_text("new", encoding="utf-8")
	real_replace = os.replace
	calls = {"count": 0}

	def fail_second_replace(source: str, destination: str) -> None:
		calls["count"] += 1
		if calls["count"] == 2:
			raise OSError("simulated rename failure")
		real_replace(source, destination)

	monkeypatch.setattr(module.os, "replace", fail_second_replace)
	with pytest.raises(module.LauncherError):
		module._activate_environment(staging, target, data)
	assert (target / "old").is_file()


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt",
	reason="Windows byte-range locks are process-scoped; the cross-process smoke test covers this",
)
def test_the_install_lock_excludes_a_second_launcher(tmp_path: Path) -> None:
	module = _launcher_module()
	data = tmp_path / "data"
	data.mkdir()
	first = module._acquire_lock(data, 0.0)
	assert first is not None
	assert module._acquire_lock(data, 0.2) is None
	module._release_lock(first)
	second = module._acquire_lock(data, 0.0)
	assert second is not None
	module._release_lock(second)


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt", reason="Windows data-directory ACLs are not checked here"
)
def test_the_private_data_directory_must_not_be_writable_by_others(tmp_path: Path) -> None:
	module = _launcher_module()
	private = tmp_path / "private"
	private.mkdir(mode=0o700)
	module._verify_data_directory(private)
	shared = tmp_path / "shared"
	shared.mkdir()
	os.chmod(shared, 0o777)
	with pytest.raises(module.LauncherError):
		module._verify_data_directory(shared)


def test_abandoned_workspaces_are_removed(tmp_path: Path) -> None:
	module = _launcher_module()
	data = tmp_path / "data"
	data.mkdir()
	abandoned = data / ".provision-abandoned"
	abandoned.mkdir()
	(abandoned / "partial").write_text("x", encoding="utf-8")
	keep = data / "venv-0.1.0"
	keep.mkdir()
	module._cleanup_abandoned_workspaces(data)
	assert not abandoned.exists()
	assert keep.is_dir()


def test_old_environments_age_out_but_the_current_one_stays(tmp_path: Path) -> None:
	module = _launcher_module()
	config = {"server_version": "0.1.0"}
	digest = "6" * 64
	data = tmp_path / "data"
	data.mkdir()
	current = Path(module._environment_directory(data, config, digest))
	current.mkdir(parents=True)
	old = data / "venv-0.0.9"
	old.mkdir()
	stale_previous = data / (module.PREVIOUS_PREFIX + "venv-0.0.8-1")
	stale_previous.mkdir()
	old_time = time.time() - 31 * 24 * 60 * 60
	os.utime(old, (old_time, old_time))
	os.utime(stale_previous, (old_time, old_time))
	module._prepare_data_directory(data, config, digest)
	assert current.is_dir()
	assert not old.exists()
	assert not stale_previous.exists()


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt", reason="The POSIX wrapper is not used on Windows"
)
def test_the_posix_wrapper_fails_clearly_without_python_or_uv(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	bin_dir = tmp_path / "bin"
	bin_dir.mkdir()
	for name in ("sed", "mkdir", "dirname"):
		source = shutil.which(name)
		assert source is not None, name
		(bin_dir / name).symlink_to(source)
	completed = subprocess.run(
		["/bin/sh", str(launcher_dir / "launch.sh")],
		env={
			"PATH": str(bin_dir),
			"HOME": str(tmp_path / "home"),
			"CLAUDE_PLUGIN_DATA": str(tmp_path / "data"),
		},
		capture_output=True,
		text=True,
		check=False,
		timeout=30,
	)
	assert completed.returncode == 1
	assert "no Python 3.11+ or uv installation was found" in completed.stderr
	assert "python.org" in completed.stderr
	assert "docs.astral.sh/uv" in completed.stderr
	assert completed.stdout == ""


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt", reason="The POSIX wrapper is not used on Windows"
)
def test_the_posix_wrapper_honors_an_explicit_python(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	true_command = shutil.which("true")
	assert true_command is not None
	completed = subprocess.run(
		["/bin/sh", str(launcher_dir / "launch.sh")],
		env={
			**os.environ,
			"OBJECTIVE_MORALITY_PYTHON": true_command,
		},
		capture_output=True,
		text=True,
		check=False,
		timeout=30,
	)
	assert completed.returncode == 0
	assert completed.stdout == ""


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt", reason="The POSIX wrapper is not used on Windows"
)
def test_the_posix_wrapper_rejects_an_unsupported_explicit_python(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	completed = subprocess.run(
		["/bin/sh", str(launcher_dir / "launch.sh")],
		env={
			**os.environ,
			"OBJECTIVE_MORALITY_PYTHON": "/bin/false",
		},
		capture_output=True,
		text=True,
		check=False,
		timeout=30,
	)
	assert completed.returncode == 1
	assert "OBJECTIVE_MORALITY_PYTHON is not Python 3.11 or later" in completed.stderr


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt", reason="The POSIX wrapper is not used on Windows"
)
def test_the_posix_wrapper_finds_python_without_xcode_select(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	bin_dir = tmp_path / "bin"
	bin_dir.mkdir()
	dirname = shutil.which("dirname")
	assert dirname is not None
	(bin_dir / "dirname").symlink_to(dirname)
	marker = tmp_path / "python-args.txt"
	python = bin_dir / "python3"
	python.write_text(
		"#!/bin/sh\nprintf '%s\\n' \"$@\" > " + str(marker) + "\nexit 0\n",
		encoding="utf-8",
	)
	python.chmod(0o755)
	completed = subprocess.run(
		["/bin/sh", str(launcher_dir / "launch.sh")],
		env={"PATH": str(bin_dir), "HOME": str(tmp_path / "home")},
		capture_output=True,
		text=True,
		check=False,
		timeout=30,
	)
	assert completed.returncode == 0, completed.stderr
	assert "objective_morality_launcher.py" in marker.read_text(encoding="utf-8")


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name == "nt", reason="The POSIX wrapper is not used on Windows"
)
def test_the_posix_wrapper_uses_uvx_when_python_is_missing(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	bin_dir = tmp_path / "bin"
	bin_dir.mkdir()
	for name in ("sed", "mkdir", "dirname"):
		source = shutil.which(name)
		assert source is not None, name
		(bin_dir / name).symlink_to(source)
	marker = tmp_path / "uvx-args.txt"
	uvx = bin_dir / "uvx"
	uvx.write_text(
		"#!/bin/sh\nprintf '%s\\n' \"$@\" > " + str(marker) + "\n",
		encoding="utf-8",
	)
	uvx.chmod(0o755)
	completed = subprocess.run(
		["/bin/sh", str(launcher_dir / "launch.sh")],
		env={
			"PATH": str(bin_dir),
			"HOME": str(tmp_path / "home"),
			"CLAUDE_PLUGIN_DATA": str(tmp_path / "data"),
		},
		capture_output=True,
		text=True,
		check=False,
		timeout=30,
	)
	assert completed.returncode == 0, completed.stderr
	assert "objective-morality-mcp==0.1.0" in marker.read_text(encoding="utf-8")
	assert "UV_CACHE_DIR" not in completed.stderr


def test_an_install_failure_is_actionable_and_releases_the_lock(tmp_path: Path) -> None:
	launcher_dir = _extract_bundle(tmp_path / "bundle")
	data = tmp_path / "plugin data"
	completed = subprocess.run(
		[sys.executable, str(launcher_dir / "objective_morality_launcher.py")],
		env={
			**os.environ,
			"OBJECTIVE_MORALITY_MCP_DATA": str(data),
			"PIP_INDEX_URL": "http://127.0.0.1:9/simple",
			"PIP_RETRIES": "0",
			"PIP_TIMEOUT": "1",
		},
		stdin=subprocess.DEVNULL,
		capture_output=True,
		text=True,
		check=False,
		timeout=120,
	)
	assert completed.returncode == 1
	assert "could not finish its one-time local setup" in completed.stderr
	assert "provision.log" in completed.stderr
	assert completed.stdout == ""
	# The advisory lock file persists, but its status marker and any partial
	# workspace are gone, and the lock can be acquired again.
	assert not (data / ".install.lock.json").exists()
	assert not list(data.glob(".provision-*"))
	assert (data / "provision.log").is_file()
	module = _launcher_module()
	handle = module._acquire_lock(data, 0.0)
	assert handle is not None
	module._release_lock(handle)
