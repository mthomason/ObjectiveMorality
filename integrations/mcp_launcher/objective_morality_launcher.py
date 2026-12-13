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

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional

STATE_FILE_NAME = "launcher-state.json"
LOCK_FILE_NAME = ".install.lock"
LOCK_STATUS_FILE_NAME = ".install.lock.json"
LOG_FILE_NAME = "provision.log"
MARKER_PREFIX = "objective-morality: "
PREVIOUS_PREFIX = ".previous-"
PROVISION_PREFIX = ".provision-"
PROBE_TIMEOUT_SECONDS = 20
PROBE_SOURCE = (
	"import json, objective_morality_mcp, morals;"
	" print(json.dumps([objective_morality_mcp.__version__, morals.__version__]))"
)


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


def _lock_file(config: Dict[str, Any]) -> Path:
	"""Return the hash-pinned requirement file shipped beside this launcher."""
	return Path(__file__).resolve().with_name(str(config["lock_file"]))


def _lock_digest(lock_file: Path) -> str:
	"""Return the SHA-256 of the complete dependency lock.

	The digest is part of an environment's identity. A corrected or
	security-updated lock therefore provisions a new environment even when
	the server and engine versions are unchanged.
	"""
	digest = hashlib.sha256()
	try:
		with lock_file.open("rb") as lock:
			for block in iter(lambda: lock.read(1024 * 1024), b""):
				digest.update(block)
	except OSError as error:
		raise LauncherError("The pinned requirement file cannot be read: " + str(error)) from None
	return digest.hexdigest()


def _environment_directory(data: Path, config: Dict[str, Any], lock_sha256: str) -> Path:
	"""Return the environment path for this server and dependency lock."""
	return data / ("venv-" + str(config["server_version"]) + "-" + lock_sha256[:16])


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


def _probe_versions(
	python: Path,
	log_path: Optional[Path],
	timeout_seconds: int,
) -> Optional[List[str]]:
	"""Import the installed server and return the two reported versions.

	The probe is also the integrity check for a reused environment: a
	partial, missing, or incompatible installation fails here instead of
	failing later inside the MCP session. Output goes to the provisioning
	log, never to the caller's standard error.
	"""
	log = None
	if log_path is not None:
		try:
			log = log_path.open("a", encoding="utf-8")
			log.write("$ " + str(python) + " -c " + PROBE_SOURCE + "\n")
			log.flush()
		except OSError:
			log = None
	try:
		completed = subprocess.run(
			[str(python), "-c", PROBE_SOURCE],
			stdin=subprocess.DEVNULL,
			stdout=subprocess.PIPE,
			stderr=log if log is not None else subprocess.DEVNULL,
			env=_installer_environment(),
			timeout=timeout_seconds,
			text=True,
		)
	except (OSError, subprocess.TimeoutExpired):
		return None
	finally:
		if log is not None:
			log.close()
	if completed.returncode != 0:
		return None
	try:
		versions = json.loads(completed.stdout.strip())
	except ValueError:
		return None
	if not isinstance(versions, list) or not all(isinstance(part, str) for part in versions):
		return None
	return versions


def _expected_versions(config: Dict[str, Any]) -> List[str]:
	"""Return the server and engine versions an environment must report."""
	return [str(config["server_version"]), str(config["engine_version"])]


def _environment_is_ready(
	environment: Path,
	config: Dict[str, Any],
	lock_sha256: str,
	log_path: Optional[Path] = None,
) -> bool:
	"""Return whether a complete, matching, and importable environment exists.

	Readiness requires three independent signals: the interpreter exists,
	the recorded state names this server, engine, and dependency lock, and
	the installed packages import and report the pinned versions. A state
	file written by an older launcher has no dependency digest and is
	therefore not reused.
	"""
	python = _venv_python(environment)
	if not python.is_file() or not os.access(str(python), os.X_OK):
		return False
	state = _read_state(environment)
	if state is None:
		return False
	if state.get("server_version") != config["server_version"]:
		return False
	if state.get("engine_version") != config["engine_version"]:
		return False
	if state.get("lock_sha256") != lock_sha256:
		return False
	return _probe_versions(python, log_path, PROBE_TIMEOUT_SECONDS) == _expected_versions(config)


def _verify_data_directory(data: Path) -> None:
	"""Refuse to execute a private environment from an untrusted directory."""
	if os.name == "nt":
		return
	stat = data.stat()
	if stat.st_uid != os.geteuid():
		raise LauncherError(
			"The plugin data directory is not owned by the current user: "
			+ str(data)
			+ ". Set OBJECTIVE_MORALITY_MCP_DATA to a private directory."
		)
	if stat.st_mode & 0o022:
		raise LauncherError(
			"The plugin data directory is writable by other users: "
			+ str(data)
			+ ". Set OBJECTIVE_MORALITY_MCP_DATA to a private directory."
		)


def _prepare_data_directory(
	data: Path,
	config: Dict[str, Any],
	lock_sha256: str,
) -> None:
	"""Create the data directory and remove abandoned temporary installs.

	Environments for older server versions or older dependency locks are kept
	for 30 days so a session that is still running an older plugin version is
	not broken by cleanup. A completed replacement is removed immediately by
	the installer; this age limit covers interrupted replacements.
	"""
	try:
		data.mkdir(parents=True, exist_ok=True, mode=0o700)
	except OSError as error:
		raise LauncherError("The plugin data directory cannot be created: " + str(error)) from None
	_verify_data_directory(data)
	current_name = _environment_directory(data, config, lock_sha256).name
	for entry in data.iterdir():
		is_temporary = entry.name.startswith((PROVISION_PREFIX, PREVIOUS_PREFIX))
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
	versions = _probe_versions(python, log_path, 60)
	if versions is None:
		raise LauncherError("The installed server could not be imported.")
	if versions != _expected_versions(config):
		raise LauncherError(
			"The installed versions are "
			+ repr(versions)
			+ ", expected "
			+ repr(_expected_versions(config))
			+ "."
		)


def _activate_environment(environment: Path, target: Path, data: Path) -> None:
	"""Move a verified environment into place without discarding the old one.

	The previous environment is renamed aside rather than deleted. If the
	final rename fails, it is restored, so a failed replacement never leaves
	the plugin without a working installation.
	"""
	previous: Optional[Path] = None
	if target.exists():
		previous = data / (
			PREVIOUS_PREFIX + target.name + "-" + str(os.getpid()) + "-" + str(int(time.time()))
		)
		try:
			os.replace(str(target), str(previous))
		except OSError as error:
			raise LauncherError(
				"The existing private environment could not be moved aside: " + str(error)
			) from None
	try:
		os.replace(str(environment), str(target))
	except OSError as error:
		if previous is not None:
			try:
				os.replace(str(previous), str(target))
			except OSError:
				pass
		raise LauncherError(
			"The verified private environment could not be activated: " + str(error)
		) from None
	if previous is not None:
		shutil.rmtree(previous, ignore_errors=True)


def _install(
	data: Path,
	config: Dict[str, Any],
	target: Path,
	log_path: Path,
	lock_file: Path,
	lock_sha256: str,
) -> None:
	"""Create one verified environment atomically under the data directory."""
	if not lock_file.is_file():
		raise LauncherError("The pinned requirement file is missing: " + str(lock_file))
	_record_progress(log_path, "Creating a private Python environment.")
	data.mkdir(parents=True, exist_ok=True)
	workspace = Path(tempfile.mkdtemp(prefix=PROVISION_PREFIX, dir=str(data)))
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
			"lock_sha256": lock_sha256,
			# Record the final path: the workspace is renamed into place.
			"python": str(_venv_python(target)),
			"created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
		}
		(environment / STATE_FILE_NAME).write_text(
			json.dumps(state, indent=2, sort_keys=True) + "\n",
			encoding="utf-8",
		)
		_activate_environment(environment, target, data)
	finally:
		shutil.rmtree(workspace, ignore_errors=True)


def _ensure_lock_byte(handle: BinaryIO) -> None:
	"""Give the advisory lock file one byte to lock on Windows."""
	handle.seek(0, os.SEEK_END)
	if handle.tell() == 0:
		handle.write(b"0")
		handle.flush()
	handle.seek(0)


def _acquire_lock(data: Path, wait_seconds: float) -> Optional[BinaryIO]:
	"""Acquire the kernel-backed install lock.

	POSIX uses ``flock``; Windows uses ``msvcrt.locking``. Both release the
	lock when the process exits, so there is no stale-lock heuristic and no
	window in which two installers can both believe they own it. Returns the
	locked handle, or ``None`` when another process still owns it after the
	wait.
	"""
	lock_path = data / LOCK_FILE_NAME
	try:
		handle = lock_path.open("a+b")
		_ensure_lock_byte(handle)
	except OSError as error:
		try:
			handle.close()
		except (OSError, UnboundLocalError):
			pass
		raise LauncherError("The installation lock cannot be opened: " + str(error)) from None
	deadline = time.monotonic() + wait_seconds
	while True:
		try:
			if os.name == "nt":
				import msvcrt

				msvcrt_api: Any = msvcrt
				handle.seek(0)
				msvcrt_api.locking(handle.fileno(), msvcrt_api.LK_NBLCK, 1)
			else:
				import fcntl

				fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
			break
		except OSError:
			if time.monotonic() >= deadline:
				handle.close()
				return None
			time.sleep(0.25)
	try:
		(data / LOCK_STATUS_FILE_NAME).write_text(
			json.dumps({"pid": os.getpid(), "created": time.time()}),
			encoding="utf-8",
		)
	except OSError:
		pass
	return handle


def _release_lock(handle: Optional[BinaryIO]) -> None:
	"""Release the advisory install lock and close its handle."""
	if handle is None:
		return
	status_path = Path(handle.name).with_name(LOCK_STATUS_FILE_NAME)
	try:
		if os.name == "nt":
			import msvcrt

			msvcrt_api: Any = msvcrt
			handle.seek(0)
			msvcrt_api.locking(handle.fileno(), msvcrt_api.LK_UNLCK, 1)
		else:
			import fcntl

			fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
	except OSError:
		pass
	finally:
		handle.close()
	try:
		status_path.unlink()
	except OSError:
		pass


def _recover_previous_environment(data: Path, target: Path) -> None:
	"""Restore an environment left aside by an interrupted replacement.

	The installer renames the old environment aside only after the new one is
	verified, then renames the new one into place. A process killed between
	those two steps leaves the old environment under ``.previous-*``. Restore
	the newest candidate so the next readiness check can reuse it.
	"""
	if target.exists():
		return
	candidates = list(data.glob(PREVIOUS_PREFIX + target.name + "-*"))
	if not candidates:
		return
	try:
		candidates.sort(key=lambda entry: entry.stat().st_mtime, reverse=True)
	except OSError:
		return
	try:
		os.replace(str(candidates[0]), str(target))
	except OSError:
		pass


def _cleanup_abandoned_workspaces(data: Path) -> None:
	"""Remove temporary installs left by an earlier failed attempt.

	This runs only while this process owns the install lock, so every
	``.provision-*`` directory present at this point is abandoned. Moved-aside
	environments are kept: one may be the only working installation after an
	interrupted replacement, and ``_prepare_data_directory`` ages it out.
	"""
	for entry in data.iterdir():
		if entry.name.startswith(PROVISION_PREFIX):
			shutil.rmtree(entry, ignore_errors=True)


def _exec_server(environment: Path) -> None:
	"""Start the installed MCP server with the caller's standard streams."""
	python = _venv_python(environment)
	if not python.is_file():
		raise LauncherError(
			"The private environment is incomplete. Remove " + str(environment) + "."
		)
	if os.name == "nt":
		# Windows exec* starts a new process and exits the caller, which would
		# detach the server from the client's process tree. Keep the launcher
		# as the direct child and wait for the server instead.
		completed = subprocess.run(
			[str(python), "-m", "objective_morality_mcp"],
			env=_installer_environment(),
		)
		raise SystemExit(completed.returncode)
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
	lock_file = _lock_file(config)
	print("objective-morality launcher")
	print("python: " + sys.version.replace("\n", " "))
	print("executable: " + sys.executable)
	print("data directory: " + str(data))
	print("lock file: " + str(lock_file))
	if lock_file.is_file():
		lock_sha256 = _lock_digest(lock_file)
		environment = _environment_directory(data, config, lock_sha256)
		state = _read_state(environment)
		print("lock SHA-256: " + lock_sha256)
		print("environment: " + str(environment))
		print(
			"environment ready: "
			+ ("yes" if _environment_is_ready(environment, config, lock_sha256) else "no")
		)
		if state is None:
			print("state: unavailable")
		else:
			print("state: " + json.dumps(state, sort_keys=True))
	else:
		print("lock SHA-256: unavailable; the pinned requirement file is missing")
	if not data.exists():
		print("install lock: data directory not created")
	else:
		probe = _acquire_lock(data, 0.0)
		if probe is None:
			print("install lock: held")
		else:
			_release_lock(probe)
			print("install lock: available")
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
		lock_file = _lock_file(config)
		if not lock_file.is_file():
			raise LauncherError("The pinned requirement file is missing: " + str(lock_file))
		lock_sha256 = _lock_digest(lock_file)
		_prepare_data_directory(data, config, lock_sha256)
		target = _environment_directory(data, config, lock_sha256)
		log_path = data / LOG_FILE_NAME
		# A successful warm check stays silent and does not grow the log. If it
		# fails, the check repeated under the install lock records the diagnostic.
		if _environment_is_ready(target, config, lock_sha256):
			_exec_server(target)
			return 0
		wait_seconds = float(config["startup_wait_seconds"])
		lock_handle = _acquire_lock(data, wait_seconds)
		if lock_handle is None:
			_log(
				"Another Objective Morality first-time setup is still running. "
				"Start a new session in a moment; the private environment is at "
				+ str(target)
				+ "."
			)
			return 1
		try:
			_recover_previous_environment(data, target)
			if not _environment_is_ready(target, config, lock_sha256, log_path):
				_record_progress(
					log_path,
					"The existing environment is missing, incomplete, or keyed to a "
					"different dependency lock; provisioning a replacement.",
				)
				_cleanup_abandoned_workspaces(data)
				_install(data, config, target, log_path, lock_file, lock_sha256)
		finally:
			_release_lock(lock_handle)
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
	except KeyboardInterrupt:
		_log("Interrupted before the private environment was activated.")
		return 130
	except Exception as error:
		_log("Unexpected launcher failure: " + str(error))
		return 1


if __name__ == "__main__":
	raise SystemExit(main())
