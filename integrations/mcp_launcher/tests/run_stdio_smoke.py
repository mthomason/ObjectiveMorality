#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Provision the plugin bundle and exercise it over a real stdio session.

This is intentionally not a pytest unit test: it downloads the published,
hash-pinned runtime closure from PyPI, so CI runs it on a clean matrix where
network access is available. It never imports the MCP SDK or the engine; the
only client is the JSON-RPC loop below.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "plugins" / "objective-morality" / "mcp" / "objective-morality.mcpb"
PROTOCOL_VERSION = "2025-11-25"
REQUEST_TIMEOUT_SECONDS = 60


class SmokeError(Exception):
	"""A smoke-test failure."""


def _read_response(process: subprocess.Popen[str], request_id: int) -> dict[str, Any]:
	"""Read newline-delimited JSON-RPC until the matching response arrives."""
	deadline = time.monotonic() + REQUEST_TIMEOUT_SECONDS
	while time.monotonic() < deadline:
		line = process.stdout.readline() if process.stdout is not None else ""
		if not line:
			stderr = process.stderr.read() if process.stderr is not None else ""
			raise SmokeError("The server closed before responding.\n" + stderr[-2000:])
		try:
			message = json.loads(line)
		except ValueError:
			raise SmokeError("Non-JSON output on protocol stdout: " + repr(line[:200])) from None
		if message.get("id") == request_id:
			return cast(dict[str, Any], message)
	raise SmokeError("The server did not answer request " + str(request_id) + " in time.")


def _send(process: subprocess.Popen[str], message: dict[str, Any]) -> None:
	assert process.stdin is not None
	process.stdin.write(json.dumps(message) + "\n")
	process.stdin.flush()


def _start(launcher_dir: Path, data: Path) -> subprocess.Popen[str]:
	environment = dict(os.environ)
	environment["CLAUDE_PLUGIN_DATA"] = str(data)
	if os.name == "nt":
		script = launcher_dir / "launch.cmd"
		command = ["cmd", "/d", "/s", "/c", '"' + str(script) + '"']
	else:
		command = ["/bin/sh", str(launcher_dir / "launch.sh")]
	return subprocess.Popen(
		command,
		stdin=subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		env=environment,
		text=True,
		encoding="utf-8",
	)


def _stop(process: subprocess.Popen[str]) -> str:
	"""Stop the server and return its collected stderr."""
	if process.poll() is None:
		process.terminate()
	try:
		_, stderr = process.communicate(timeout=15)
	except subprocess.TimeoutExpired:
		process.kill()
		_, stderr = process.communicate()
	return stderr or ""


def _exercise(launcher_dir: Path, data: Path) -> float:
	"""Start the server, list tools, evaluate a case, and stop it."""
	start = time.monotonic()
	process = _start(launcher_dir, data)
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
		initialized = _read_response(process, 1)
		if "result" not in initialized:
			raise SmokeError("initialize failed: " + json.dumps(initialized))
		_send(process, {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
		_send(process, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
		listed = _read_response(process, 2)
		names = {tool["name"] for tool in listed["result"]["tools"]}
		if names != {"om_catalog", "om_evaluate", "om_compare", "om_next_question"}:
			raise SmokeError("Unexpected tools: " + repr(sorted(names)))
		_send(
			process,
			{
				"jsonrpc": "2.0",
				"id": 3,
				"method": "tools/call",
				"params": {
					"name": "om_evaluate",
					"arguments": {
						"case": {"name": "trolley_switch"},
						"engines": ["kantian"],
						"detail": "summary",
					},
				},
			},
		)
		called = _read_response(process, 3)
		result = called["result"]
		if result.get("isError"):
			raise SmokeError("om_evaluate failed: " + json.dumps(result))
		structured = result.get("structuredContent", {})
		if structured.get("server", {}).get("engine_version") != "0.10.0":
			raise SmokeError("Engine version missing from the result.")
		if len(structured.get("engines", [])) != 1:
			raise SmokeError("Expected one engine row.")
		return time.monotonic() - start
	finally:
		stderr = _stop(process)
		if stderr.strip():
			sys.stderr.write("server stderr:\n" + stderr + "\n")


def _concurrent_check(launcher_dir: Path, data: Path) -> None:
	"""Start two servers at once and require both to initialize."""
	processes = [_start(launcher_dir, data), _start(launcher_dir, data)]
	try:
		for process in processes:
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
		for process in processes:
			response = _read_response(process, 1)
			if response.get("result", {}).get("serverInfo", {}).get("name") != (
				"objective-morality-mcp"
			):
				raise SmokeError("A concurrent server did not initialize.")
	finally:
		for process in processes:
			_stop(process)
	if (data / ".install.lock").exists():
		raise SmokeError("The install lock survived a successful launch.")


def main() -> int:
	"""Run the smoke test twice: cold provisioning, then a warm restart."""
	with tempfile.TemporaryDirectory(prefix="om launcher smoke ") as workspace:
		workspace_path = Path(workspace)
		extracted = workspace_path / "bundled server"
		with zipfile.ZipFile(BUNDLE) as archive:
			archive.extractall(extracted)
		launcher_dir = extracted / "launcher"
		data = workspace_path / "plugin data"
		cold_seconds = _exercise(launcher_dir, data)
		state = data / "venv-0.1.0" / "launcher-state.json"
		if not state.is_file():
			raise SmokeError("The launcher did not record a complete environment.")
		warm_seconds = _exercise(launcher_dir, data)
		_concurrent_check(launcher_dir, data)
		print(
			"launcher cold="
			+ format(cold_seconds, ".2f")
			+ "s warm="
			+ format(warm_seconds, ".2f")
			+ "s concurrent=2 tools=4 engine=0.10.0"
		)
	return 0


if __name__ == "__main__":
	try:
		raise SystemExit(main())
	except SmokeError as error:
		print("launcher smoke failed: " + str(error), file=sys.stderr)
		raise SystemExit(1) from None
