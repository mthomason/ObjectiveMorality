#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Provision and launch the Objective Morality MCP server.

The plugin ships this launcher inside an MCP bundle. The bundle's manifest
starts the platform wrapper (``launch.sh`` or ``launch.cmd``), which finds a
Python 3.11+ interpreter or, when no suitable Python exists, an existing
``uv``/``uvx``. This module handles the Python path: it reuses a verified
private environment, or creates one under the plugin's persistent data
directory and installs the hash-pinned runtime closure from PyPI.

Nothing here installs into the system Python, a user site directory, or a
shell profile. Standard output is reserved for the MCP protocol; every
diagnostic goes to standard error or to ``provision.log`` in the plugin data
directory.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

STATE_FILE_NAME = "launcher-state.json"
LOCK_FILE_NAME = ".install.lock"
LOG_FILE_NAME = "provision.log"
MARKER_PREFIX = "objective-morality: "


class LauncherError(Exception):
	"""A failure the user can act on."""


def _log(message: str) -> None:
	"""Write one failure diagnostic line to standard error."""
	print(MARKER_PREFIX + message, file=sys.stderr, flush=True)


def _record_progress(log_path: Path, message: str) -> None:
	"""Append one progress line to the provisioning log.

	Routine progress stays out of standard error: Claude Code reports any
	server stderr as an error, even when the server is healthy.
	"""
	try:
		with log_path.open("a", encoding="utf-8") as log:
			log.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + message + "\n")
	except OSError:
		pass


def _load_config() -> Dict[str, Any]:
	"""Read and validate the launcher configuration beside this file."""
	path = Path(__file__).resolve().with_name("config.json")
	try:
		document = json.loads(path.read_text(encoding="utf-8"))
	except FileNotFoundError:
		raise LauncherError("The launcher configuration is missing: " + str(path)) from None
	except (OSError, ValueError) as error:
		raise LauncherError("The launcher configuration cannot be read: " + str(error)) from None
	if not isinstance(document, dict):
		raise LauncherError("The launcher configuration must be a JSON object.")
	for key in (
		"server_distribution",
		"server_version",
		"engine_distribution",
		"engine_version",
		"lock_file",
		"minimum_python",
		"startup_wait_seconds",
	):
		if key not in document:
			raise LauncherError("The launcher configuration is missing " + repr(key) + ".")
	minimum = document["minimum_python"]
	if (
		not isinstance(minimum, list)
		or len(minimum) != 2
		or not all(isinstance(part, int) for part in minimum)
	):
		raise LauncherError("minimum_python must be a two-integer list.")
	return document


def _data_directory() -> Path:
	"""Return the plugin-private directory that holds the environment."""
	override = os.environ.get("OBJECTIVE_MORALITY_MCP_DATA")
	if override:
		return Path(override).expanduser().resolve()
	plugin_data = os.environ.get("CLAUDE_PLUGIN_DATA")
	if plugin_data:
		return Path(plugin_data).expanduser().resolve()
	return _user_data_directory()


def _user_data_directory() -> Path:
	"""Return a scoped fallback data directory for non-plugin launches."""
	if os.name == "nt":
		base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
		if base:
			return Path(base) / "ObjectiveMorality" / "mcp"
		return Path.home() / "AppData" / "Local" / "ObjectiveMorality" / "mcp"
	if sys.platform == "darwin":
		return Path.home() / "Library" / "Application Support" / "ObjectiveMorality" / "mcp"
	base = os.environ.get("XDG_DATA_HOME")
	if base:
		return Path(base) / "objective-morality" / "mcp"
	return Path.home() / ".local" / "share" / "objective-morality" / "mcp"


def _venv_python(venv_directory: Path) -> Path:
	"""Return the interpreter path inside one virtual environment."""
	if os.name == "nt":
		return venv_directory / "Scripts" / "python.exe"
	return venv_directory / "bin" / "python"


def _environment_directory(data: Path, config: Dict[str, Any]) -> Path:
	"""Return the versioned environment path for the pinned server."""
	return data / ("venv-" + str(config["server_version"]))


def _read_state(environment: Path) -> Optional[Dict[str, Any]]:
	"""Return the recorded install state, or None when it is unusable."""
	state_path = environment / STATE_FILE_NAME
	try:
		document = json.loads(state_path.read_text(encoding="utf-8"))
	except (OSError, ValueError):
		return None
	if not isinstance(document, dict):
		return None
	return document


def _environment_is_ready(environment: Path, config: Dict[str, Any]) -> bool:
	"""Return whether a complete, version-matching environment exists."""
	python = _venv_python(environment)
	if not python.is_file() or not os.access(str(python), os.X_OK):
		return False
	state = _read_state(environment)
	if state is None:
		return False
	return bool(
		state.get("server_version") == config["server_version"]
		and state.get("engine_version") == config["engine_version"]
	)


def _prepare_data_directory(data: Path, config: Dict[str, Any]) -> None:
	"""Create the data directory and remove abandoned temporary installs.

	Environments for older server versions are kept for 30 days so a session
	that is still running an older plugin version is not broken by cleanup.
	"""
	data.mkdir(parents=True, exist_ok=True)
	current_name = _environment_directory(data, config).name
	for entry in data.iterdir():
		is_temporary = entry.name.startswith(".provision-")
		is_old_environment = entry.name.startswith("venv-") and entry.name != current_name
		if not is_temporary and not is_old_environment:
			continue
		max_age_seconds = 24 * 60 * 60 if is_temporary else 30 * 24 * 60 * 60
		try:
			if entry.stat().st_mtime < time.time() - max_age_seconds:
				shutil.rmtree(entry, ignore_errors=True)
		except OSError:
			continue


def _installer_environment() -> Dict[str, str]:
	"""Return an environment that cannot leak user Python configuration.

	The installer must not import modules from the working directory, a user
	site directory, or a caller-supplied ``PYTHONPATH``. A user's pip
	configuration is ignored as well, while ``PIP_INDEX_URL`` and other
	explicit environment overrides continue to work for corporate mirrors.
	"""
	environment = dict(os.environ)
	environment["PYTHONNOUSERSITE"] = "1"
	environment["PYTHONSAFEPATH"] = "1"
	environment["PYTHONUTF8"] = "1"
	environment["PIP_CONFIG_FILE"] = os.devnull
	environment["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
	environment["PIP_NO_INPUT"] = "1"
	for name in (
		"PYTHONHOME",
		"PYTHONPATH",
		"PIP_REQUIRE_VIRTUALENV",
		"PIP_USER",
	):
		environment.pop(name, None)
	return environment


def _run_installer(
	command: List[str],
	log_path: Path,
	timeout_seconds: int,
	description: str,
) -> None:
	"""Run one provisioning command with output captured in the log."""
	with log_path.open("a", encoding="utf-8") as log:
		log.write("$ " + " ".join(command) + "\n")
		log.flush()
		try:
			completed = subprocess.run(
				command,
				stdin=subprocess.DEVNULL,
				stdout=log,
				stderr=subprocess.STDOUT,
				env=_installer_environment(),
				timeout=timeout_seconds,
			)
		except subprocess.TimeoutExpired:
			raise LauncherError(
				description + " did not finish within " + str(timeout_seconds) + " seconds."
			) from None
		except OSError as error:
			raise LauncherError(description + " could not start: " + str(error)) from None
	if completed.returncode != 0:
		raise LauncherError(
			description + " failed with exit code " + str(completed.returncode) + "."
		)


def _verify_environment(
	python: Path,
	config: Dict[str, Any],
	log_path: Path,
) -> None:
	"""Import the installed packages and confirm both pinned versions."""
	probe = (
		"import json, objective_morality_mcp, morals;"
		" print(json.dumps([objective_morality_mcp.__version__, morals.__version__]))"
	)
	with log_path.open("a", encoding="utf-8") as log:
		log.write("$ " + str(python) + " -c " + probe + "\n")
		log.flush()
		try:
			completed = subprocess.run(
				[str(python), "-c", probe],
				stdin=subprocess.DEVNULL,
				stdout=subprocess.PIPE,
				stderr=log,
				env=_installer_environment(),
				timeout=60,
				text=True,
			)
		except (OSError, subprocess.TimeoutExpired) as error:
			raise LauncherError(
				"The installed server could not be verified: " + str(error)
			) from None
	if completed.returncode != 0:
		raise LauncherError("The installed server could not be imported.")
	try:
		versions = json.loads(completed.stdout.strip())
	except ValueError:
		raise LauncherError("The installed server did not report its version.") from None
	if versions != [config["server_version"], config["engine_version"]]:
		raise LauncherError(
			"The installed versions are "
			+ repr(versions)
			+ ", expected "
			+ repr([config["server_version"], config["engine_version"]])
			+ "."
		)


def _install(
	data: Path,
	config: Dict[str, Any],
	target: Path,
	log_path: Path,
) -> None:
	"""Create one verified environment atomically under the data directory."""
	lock_file = Path(__file__).resolve().with_name(str(config["lock_file"]))
	if not lock_file.is_file():
		raise LauncherError("The pinned requirement file is missing: " + str(lock_file))
	_record_progress(log_path, "First launch: creating a private Python environment.")
	data.mkdir(parents=True, exist_ok=True)
	workspace = Path(tempfile.mkdtemp(prefix=".provision-", dir=str(data)))
	environment = workspace / "venv"
	try:
		_run_installer(
			[sys.executable, "-m", "venv", str(environment)],
			log_path,
			120,
			"Creating the private Python environment",
		)
		python = _venv_python(environment)
		_run_installer(
			[
				str(python),
				"-m",
				"pip",
				"install",
				"--require-hashes",
				"--only-binary=:all:",
				"--disable-pip-version-check",
				"--no-input",
				"--no-cache-dir",
				"--requirement",
				str(lock_file),
			],
			log_path,
			300,
			"Installing the pinned server packages",
		)
		_verify_environment(python, config, log_path)
		state = {
			"server_version": config["server_version"],
			"engine_version": config["engine_version"],
			"python": str(python),
			"created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
		}
		(environment / STATE_FILE_NAME).write_text(
			json.dumps(state, indent=2, sort_keys=True) + "\n",
			encoding="utf-8",
		)
		if target.exists():
			shutil.rmtree(target, ignore_errors=True)
		os.replace(str(environment), str(target))
	finally:
		shutil.rmtree(workspace, ignore_errors=True)


def _windows_process_is_alive(pid: int) -> bool:
	"""Use the Win32 process API to check one process id."""
	import ctypes

	process_query_limited_information = 0x1000
	still_active = 259
	kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
	handle = kernel32.OpenProcess(process_query_limited_information, False, pid)
	if not handle:
		return False
	try:
		exit_code = ctypes.c_ulong()
		if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
			return False
		return exit_code.value == still_active
	finally:
		kernel32.CloseHandle(handle)


def _process_is_alive(pid: int) -> bool:
	"""Return whether a recorded installer process still exists."""
	if pid <= 0:
		return False
	if os.name == "nt":
		try:
			return _windows_process_is_alive(pid)
		except (AttributeError, OSError):
			return True
	try:
		os.kill(pid, 0)
	except ProcessLookupError:
		return False
	except PermissionError:
		return True
	return True


def _lock_is_stale(lock_path: Path) -> bool:
	"""Return whether an existing install lock can be removed safely."""
	try:
		document = json.loads(lock_path.read_text(encoding="utf-8"))
	except (OSError, ValueError):
		document = {}
	try:
		age = time.time() - lock_path.stat().st_mtime
	except OSError:
		return True
	if age > 30 * 60:
		return True
	pid = document.get("pid")
	if not isinstance(pid, int):
		# A partially written lock cannot identify a live installer.
		return age > 5 * 60
	return not _process_is_alive(pid)


def _acquire_lock(data: Path, wait_seconds: float) -> Optional[Path]:
	"""Acquire the install lock, or wait for the holder to finish.

	Returns the lock path when this process owns it. Returns ``None`` when
	another process still owns it after the wait.
	"""
	lock_path = data / LOCK_FILE_NAME
	deadline = time.monotonic() + wait_seconds
	while True:
		try:
			descriptor = os.open(
				str(lock_path),
				os.O_CREAT | os.O_EXCL | os.O_WRONLY,
				0o600,
			)
			payload = json.dumps({"pid": os.getpid(), "created": time.time()})
			os.write(descriptor, payload.encode("utf-8"))
			os.close(descriptor)
			return lock_path
		except FileExistsError:
			if _lock_is_stale(lock_path):
				try:
					lock_path.unlink()
				except FileNotFoundError:
					pass
				except OSError:
					pass
				continue
			if time.monotonic() >= deadline:
				return None
			time.sleep(0.25)
		except OSError as error:
			raise LauncherError("The installation lock cannot be created: " + str(error)) from None


def _release_lock(lock_path: Optional[Path]) -> None:
	"""Remove the install lock if this process created it."""
	if lock_path is None:
		return
	try:
		lock_path.unlink()
	except FileNotFoundError:
		pass
	except OSError:
		pass


def _cleanup_abandoned_workspaces(data: Path) -> None:
	"""Remove temporary installs left by an earlier failed attempt.

	This runs only while this process owns the install lock, so every
	``.provision-*`` directory present at this point is abandoned.
	"""
	for entry in data.iterdir():
		if entry.name.startswith(".provision-"):
			shutil.rmtree(entry, ignore_errors=True)


def _exec_server(environment: Path) -> None:
	"""Replace this process with the installed MCP server."""
	python = _venv_python(environment)
	if not python.is_file():
		raise LauncherError(
			"The private environment is incomplete. Remove " + str(environment) + "."
		)
	os.execve(
		str(python),
		[str(python), "-m", "objective_morality_mcp"],
		_installer_environment(),
	)


def _failure_help(data: Path) -> str:
	"""Return the common, actionable tail of a provisioning failure."""
	return (
		"The plugin could not finish its one-time local setup. It installs "
		"objective-morality-mcp into a private environment at "
		+ str(data)
		+ "; it never changes the system Python or a shell profile. "
		+ "Check the network connection and the log at "
		+ str(data / LOG_FILE_NAME)
		+ ", then reconnect the server with /mcp or start a new session. "
		+ "Python 3.11+ or an existing uv installation is required. On Debian or Ubuntu, the "
		+ "python3-venv package provides the venv module."
	)


def _doctor(config: Dict[str, Any]) -> int:
	"""Print the launcher state for an explicit troubleshooting request."""
	data = _data_directory()
	environment = _environment_directory(data, config)
	state = _read_state(environment)
	print("objective-morality launcher")
	print("python: " + sys.version.replace("\n", " "))
	print("executable: " + sys.executable)
	print("data directory: " + str(data))
	print("environment: " + str(environment))
	print("environment ready: " + ("yes" if _environment_is_ready(environment, config) else "no"))
	if state is None:
		print("state: unavailable")
	else:
		print("state: " + json.dumps(state, sort_keys=True))
	lock_path = data / LOCK_FILE_NAME
	print("install lock: " + ("present" if lock_path.exists() else "absent"))
	log_path = data / LOG_FILE_NAME
	print("log: " + (str(log_path) if log_path.exists() else "not created"))
	for name in ("uv", "uvx"):
		found = shutil.which(name)
		print(name + ": " + (found if found else "not found"))
	return 0


def main(argv: Optional[List[str]] = None) -> int:
	"""Provision the environment when needed, then run the server."""
	arguments = list(sys.argv[1:] if argv is None else argv)
	try:
		config = _load_config()
		if arguments == ["--doctor"]:
			return _doctor(config)
		if arguments:
			raise LauncherError("The launcher accepts only --doctor; received " + repr(arguments))
		minimum = tuple(config["minimum_python"])
		if sys.version_info[:2] < minimum:
			raise LauncherError(
				"Python "
				+ ".".join(str(part) for part in minimum)
				+ "+ is required; this interpreter is "
				+ sys.version.split()[0]
				+ "."
			)
		data = _data_directory()
		_prepare_data_directory(data, config)
		target = _environment_directory(data, config)
		if _environment_is_ready(target, config):
			_exec_server(target)
			return 0
		log_path = data / LOG_FILE_NAME
		wait_seconds = float(config["startup_wait_seconds"])
		lock_path = _acquire_lock(data, wait_seconds)
		if lock_path is None:
			_log(
				"Another Objective Morality first-time setup is still running. "
				"Start a new session in a moment; the private environment is at "
				+ str(target)
				+ "."
			)
			return 1
		try:
			if not _environment_is_ready(target, config):
				_cleanup_abandoned_workspaces(data)
				_install(data, config, target, log_path)
		finally:
			_release_lock(lock_path)
		# Exec only after the lock is released: os.execve replaces this process,
		# so a finally block around it would never run.
		_exec_server(target)
		return 0
	except LauncherError as error:
		_log(str(error))
		try:
			_log(_failure_help(_data_directory()))
		except Exception:
			pass
		return 1
	except Exception as error:
		_log("Unexpected launcher failure: " + str(error))
		return 1


if __name__ == "__main__":
	raise SystemExit(main())
