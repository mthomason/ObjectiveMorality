#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Provision the plugin bundle and exercise it over a real stdio session.

This is intentionally not a pytest unit test: it downloads the published,
hash-pinned runtime closure from PyPI, so CI runs it on a clean matrix where
network access is available. It reads the launch command from the bundle's
own manifest, so a Windows path containing spaces is exercised exactly as the
plugin declares it. It never imports the MCP SDK or the engine; the only
client is the JSON-RPC loop below.
"""

import hashlib
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "plugins" / "objective-morality" / "mcp" / "objective-morality.mcpb"
LAUNCH = json.loads((ROOT / "integrations" / "launch.json").read_text(encoding="utf-8"))
SERVER_VERSION = str(LAUNCH["server"]["version"])
ENGINE_VERSION = str(LAUNCH["server"]["engine_version"])
PROTOCOL_VERSION = "2025-11-25"
REQUEST_TIMEOUT_SECONDS = 120


class SmokeError(Exception):
	"""A smoke-test failure."""


class _LineReader:
	"""Read one process pipe on a background thread with a bounded wait."""

	def __init__(self, stream: Any) -> None:
		self._queue: queue.Queue[str] = queue.Queue()
		self._stream = stream
		threading.Thread(target=self._read, daemon=True).start()

	def _read(self) -> None:
		for line in self._stream:
			self._queue.put(line)
		self._queue.put("")

	def read(self, timeout: float) -> str:
		"""Return the next line, or an empty string at end of stream."""
		try:
			return self._queue.get(timeout=timeout)
		except queue.Empty:
			raise SmokeError("The server produced no protocol output in time.") from None


def _launch_command(bundle_directory: Path) -> list[str]:
	"""Return the manifest's launch command for this platform."""
	manifest = json.loads((bundle_directory / "manifest.json").read_text(encoding="utf-8"))
	configuration = manifest["server"]["mcp_config"]
	override = configuration.get("platform_overrides", {}).get(sys.platform)
	if isinstance(override, dict):
		configuration = {**configuration, **override}
	command = str(configuration["command"]).replace("${__dirname}", str(bundle_directory))
	arguments = [
		str(argument).replace("${__dirname}", str(bundle_directory))
		for argument in configuration.get("args", [])
	]
	return [command, *arguments]


def _start(bundle_directory: Path, data: Path) -> tuple[subprocess.Popen[str], _LineReader]:
	"""Start the server from the bundle manifest with a private data directory."""
	environment = dict(os.environ)
	environment["CLAUDE_PLUGIN_DATA"] = str(data)
	# Exercise the wrapper's ordinary discovery path. A developer machine may
	# have the override exported for an unrelated run; do not let it bypass the
	# behavior this smoke test exists to verify.
	environment.pop("OBJECTIVE_MORALITY_PYTHON", None)
	process = subprocess.Popen(
		_launch_command(bundle_directory),
		stdin=subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		env=environment,
		text=True,
		encoding="utf-8",
	)
	assert process.stdout is not None
	return process, _LineReader(process.stdout)


def _stop(process: subprocess.Popen[str]) -> str:
	"""Stop the server and return its collected stderr."""
	if process.poll() is None:
		process.terminate()
	try:
		_, stderr = process.communicate(timeout=15)
	except subprocess.TimeoutExpired:
		process.kill()
		try:
			_, stderr = process.communicate(timeout=10)
		except subprocess.TimeoutExpired:
			stderr = ""
	return stderr or ""


def _send(process: subprocess.Popen[str], message: dict[str, Any]) -> None:
	assert process.stdin is not None
	process.stdin.write(json.dumps(message) + "\n")
	process.stdin.flush()


def _read_response(reader: _LineReader, request_id: int) -> dict[str, Any]:
	"""Read newline-delimited JSON-RPC until the matching response arrives."""
	deadline = time.monotonic() + REQUEST_TIMEOUT_SECONDS
	while time.monotonic() < deadline:
		line = reader.read(max(0.1, deadline - time.monotonic()))
		if not line:
			raise SmokeError("The server closed before responding.")
		try:
			message = json.loads(line)
		except ValueError:
			raise SmokeError("Non-JSON output on protocol stdout: " + repr(line[:200])) from None
		if message.get("id") == request_id:
			return cast(dict[str, Any], message)
	raise SmokeError("The server did not answer request " + str(request_id) + " in time.")


def _call_tool(
	process: subprocess.Popen[str],
	reader: _LineReader,
	request_id: int,
	name: str,
	arguments: dict[str, Any],
) -> dict[str, Any]:
	"""Call one tool and return its structured content."""
	_send(
		process,
		{
			"jsonrpc": "2.0",
			"id": request_id,
			"method": "tools/call",
			"params": {"name": name, "arguments": arguments},
		},
	)
	response = _read_response(reader, request_id)
	result = response.get("result", {})
	if result.get("isError"):
		raise SmokeError(name + " failed: " + json.dumps(result))
	structured = result.get("structuredContent")
	if not isinstance(structured, dict):
		raise SmokeError(name + " returned no structured content.")
	return cast(dict[str, Any], structured)


def _answer_for(question: dict[str, Any]) -> dict[str, Any]:
	"""Choose a valid answer for one returned question."""
	domain = question.get("answer_domain", {})
	kind = domain.get("type")
	key = question["key"]
	if kind == "boolean":
		return {"key": key, "value": True}
	if kind == "enum":
		values = domain.get("values") or ["UNKNOWN"]
		return {"key": key, "value": values[0]}
	if kind == "integer":
		minimum = domain.get("minimum")
		return {"key": key, "value": minimum if minimum is not None else 0}
	if kind == "text":
		return {"key": key, "value": "A fact supplied by the user."}
	if kind == "list":
		return {"key": key, "value": []}
	if kind == "mapping":
		return {"key": key, "value": {}}
	return {"key": key, "skip": True}


def _exercise(bundle_directory: Path, data: Path) -> float:
	"""Start the server and exercise all four tools."""
	start = time.monotonic()
	process, reader = _start(bundle_directory, data)
	try:
		_send(
			process,
			{
				"jsonrpc": "2.0",
				"id": 1,
				"method": "initialize",
				"params": {
					"protocolVersion": PROTOCOL_VERSION,
					"capabilities": {},
					"clientInfo": {"name": "launcher-smoke", "version": "1"},
				},
			},
		)
		initialized = _read_response(reader, 1)
		if "result" not in initialized:
			raise SmokeError("initialize failed: " + json.dumps(initialized))
		_send(process, {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
		_send(process, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
		listed = _read_response(reader, 2)
		names = {tool["name"] for tool in listed["result"]["tools"]}
		if names != {"om_catalog", "om_evaluate", "om_compare", "om_next_question"}:
			raise SmokeError("Unexpected tools: " + repr(sorted(names)))

		catalog = _call_tool(process, reader, 3, "om_catalog", {"section": "index"})
		if catalog.get("tool") != "om_catalog" or not catalog.get("cases", {}).get("names"):
			raise SmokeError("om_catalog returned no public cases.")
		if catalog.get("server", {}).get("engine_version") != ENGINE_VERSION:
			raise SmokeError("om_catalog reported the wrong engine version.")

		evaluated = _call_tool(
			process,
			reader,
			4,
			"om_evaluate",
			{"case": {"name": "trolley_switch"}, "engines": ["kantian"], "detail": "summary"},
		)
		if len(evaluated.get("engines", [])) != 1:
			raise SmokeError("om_evaluate returned the wrong engine count.")

		compared = _call_tool(
			process,
			reader,
			5,
			"om_compare",
			{
				"left": {"name": "trolley_multitradition"},
				"right": {"name": "trolley_bridge_multitradition"},
				"engines": ["kantian", "utilitarian", "rawlsian"],
			},
		)
		if len(compared.get("engines", [])) != 3:
			raise SmokeError("om_compare returned the wrong engine count.")

		started = _call_tool(
			process,
			reader,
			6,
			"om_next_question",
			{"action": "Our assistant promised a refund before checking the order."},
		)
		question = started.get("question")
		if not isinstance(question, dict):
			raise SmokeError("om_next_question returned no first question.")
		answered = _call_tool(
			process,
			reader,
			7,
			"om_next_question",
			{
				"document": started["document"],
				"engines": started["selection"]["engine_ids"],
				"skipped_keys": started["skipped"],
				"answer": _answer_for(question),
			},
		)
		if not answered.get("answered_key"):
			raise SmokeError("om_next_question did not record the answer.")
		finished = _call_tool(
			process,
			reader,
			8,
			"om_next_question",
			{
				"document": answered["document"],
				"engines": answered["selection"]["engine_ids"],
				"skipped_keys": answered["skipped"],
				"finish": True,
			},
		)
		if (finished.get("stop") or {}).get("reason") != "finished_by_client":
			raise SmokeError("om_next_question did not finish the interview.")
		return time.monotonic() - start
	finally:
		stderr = _stop(process)
		if stderr.strip():
			sys.stderr.write("server stderr:\n" + stderr + "\n")


def _concurrent_check(bundle_directory: Path, data: Path) -> None:
	"""Start two servers at once and require both to initialize."""
	started = [_start(bundle_directory, data), _start(bundle_directory, data)]
	try:
		for process, _ in started:
			_send(
				process,
				{
					"jsonrpc": "2.0",
					"id": 1,
					"method": "initialize",
					"params": {
						"protocolVersion": PROTOCOL_VERSION,
						"capabilities": {},
						"clientInfo": {"name": "launcher-concurrent", "version": "1"},
					},
				},
			)
		for _, reader in started:
			response = _read_response(reader, 1)
			if response.get("result", {}).get("serverInfo", {}).get("name") != (
				"objective-morality-mcp"
			):
				raise SmokeError("A concurrent server did not initialize.")
	finally:
		for process, _ in started:
			_stop(process)
	if (data / ".install.lock.json").exists():
		raise SmokeError("The install lock status survived a successful launch.")


def main() -> int:
	"""Run the smoke test twice: cold provisioning, then a warm restart."""
	with tempfile.TemporaryDirectory(prefix="om launcher smoke ") as workspace:
		workspace_path = Path(workspace)
		extracted = workspace_path / "bundled server"
		with zipfile.ZipFile(BUNDLE) as archive:
			archive.extractall(extracted)
		_concurrent_check(extracted, workspace_path / "concurrent data")
		data = workspace_path / "plugin data"
		cold_seconds = _exercise(extracted, data)
		lock_file = extracted / "launcher" / "requirements.lock"
		lock_digest = hashlib.sha256(lock_file.read_bytes()).hexdigest()
		environments = sorted(
			Path(data).resolve().glob("venv-" + SERVER_VERSION + "-" + lock_digest[:16])
		)
		if len(environments) != 1:
			raise SmokeError(
				"The launcher did not create exactly one environment for the shipped lock: "
				+ repr([path.name for path in environments])
			)
		environment = environments[0]
		state = environment / "launcher-state.json"
		if not state.is_file():
			raise SmokeError("The launcher did not record a complete environment.")
		recorded = json.loads(state.read_text(encoding="utf-8"))
		if recorded.get("lock_sha256") != lock_digest:
			raise SmokeError("The launcher recorded the wrong dependency lock digest.")
		expected_python = (
			environment / "Scripts" / "python.exe"
			if os.name == "nt"
			else environment / "bin" / "python"
		)
		if recorded.get("python") != str(expected_python):
			raise SmokeError("The launcher recorded a stale interpreter path.")
		warm_seconds = _exercise(extracted, data)
		print(
			"launcher cold="
			+ format(cold_seconds, ".2f")
			+ "s warm="
			+ format(warm_seconds, ".2f")
			+ "s concurrent=2 tools=4 engine="
			+ ENGINE_VERSION
		)
	return 0


if __name__ == "__main__":
	try:
		raise SystemExit(main())
	except SmokeError as error:
		print("launcher smoke failed: " + str(error), file=sys.stderr)
		raise SystemExit(1) from None
