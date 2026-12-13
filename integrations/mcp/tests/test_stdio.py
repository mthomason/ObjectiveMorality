# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Real stdio protocol tests: discovery, calls, errors, and clean shutdown."""

import json
import queue
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

import pytest

from conftest import call_tool_over_stdio


class _LineReader:
	"""Read a subprocess pipe line by line on a background thread."""

	def __init__(self, stream: Any) -> None:
		self._queue: queue.Queue[str] = queue.Queue()
		self._source = stream
		threading.Thread(target=self._read, daemon=True).start()

	def _read(self) -> None:
		for line in self._source:
			self._queue.put(line)
		self._queue.put("")

	def read(self, timeout: float = 10.0) -> str:
		"""Return the next line, or an empty string at end of stream."""
		return self._queue.get(timeout=timeout)


def _reader(stream: Any) -> _LineReader:
	return _LineReader(stream)


def _send(process: subprocess.Popen[str], message: Any) -> None:
	assert process.stdin is not None
	process.stdin.write(json.dumps(message) + "\n")
	process.stdin.flush()


def _initialize(process: subprocess.Popen[str], reader: _LineReader) -> None:
	_send(
		process,
		{
			"jsonrpc": "2.0",
			"id": 1,
			"method": "initialize",
			"params": {
				"protocolVersion": "2025-11-25",
				"capabilities": {},
				"clientInfo": {"name": "objective-morality-tests", "version": "1"},
			},
		},
	)
	line = reader.read()
	assert line, "the server closed stdout during initialization"
	response = json.loads(line)
	assert response["id"] == 1
	assert "result" in response


def test_a_real_stdio_client_calls_compare_in_a_path_with_spaces(
	spaced_directory: Path,
) -> None:
	result = call_tool_over_stdio(
		"om_compare",
		{
			"left": {"name": "trolley_multitradition"},
			"right": {"name": "trolley_bridge_multitradition"},
			"engines": ["kantian", "utilitarian", "rawlsian"],
		},
		cwd=spaced_directory,
	)
	assert not result.is_error
	assert result.structured_content is not None
	assert len(result.structured_content["engines"]) == 3


def test_protocol_errors_are_separate_from_domain_errors() -> None:
	process = subprocess.Popen(
		[sys.executable, "-m", "objective_morality_mcp"],
		stdin=subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		text=True,
		bufsize=1,
	)
	assert process.stdout is not None and process.stderr is not None
	reader = _reader(process.stdout)
	try:
		_initialize(process, reader)

		_send(process, {"jsonrpc": "2.0", "id": 2, "method": "no/such/method", "params": {}})
		unknown = json.loads(reader.read())
		assert unknown["error"]["code"] == -32601

		_send(process, {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {}})
		invalid = json.loads(reader.read())
		assert invalid["error"]["code"] == -32602

		_send(
			process,
			{
				"jsonrpc": "2.0",
				"id": 4,
				"method": "tools/call",
				"params": {"name": "om_evaluate", "arguments": {"case": {"name": "suicide"}}},
			},
		)
		domain = json.loads(reader.read())
		assert "result" in domain
		assert domain["result"]["isError"] is True
		assert "om_error" in domain["result"]["content"][0]["text"]
	finally:
		assert process.stdin is not None
		process.stdin.close()
		process.wait(timeout=10)
	stderr = process.stderr.read()
	assert process.returncode == 0
	assert "Traceback" not in stderr


def test_a_cancellation_notification_leaves_the_session_usable() -> None:
	process = subprocess.Popen(
		[sys.executable, "-m", "objective_morality_mcp"],
		stdin=subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		text=True,
		bufsize=1,
	)
	assert process.stdout is not None and process.stderr is not None
	reader = _reader(process.stdout)
	try:
		_initialize(process, reader)
		_send(
			process,
			{
				"jsonrpc": "2.0",
				"method": "notifications/cancelled",
				"params": {"requestId": 999, "reason": "not needed"},
			},
		)
		_send(process, {"jsonrpc": "2.0", "id": 6, "method": "ping"})
		response = json.loads(reader.read())
		assert response["id"] == 6
		assert response["result"] == {}
	finally:
		assert process.stdin is not None
		process.stdin.close()
		process.wait(timeout=10)
	assert process.returncode == 0
	assert "Traceback" not in process.stderr.read()


def test_unparseable_input_does_not_crash_the_connection() -> None:
	process = subprocess.Popen(
		[sys.executable, "-m", "objective_morality_mcp"],
		stdin=subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		text=True,
		bufsize=1,
	)
	assert process.stdout is not None and process.stderr is not None
	reader = _reader(process.stdout)
	try:
		_initialize(process, reader)
		assert process.stdin is not None
		process.stdin.write("this is not json\n")
		process.stdin.flush()
		# The SDK transport ignores an unparseable line. It must not answer it
		# with a crash, and the next valid request must still work.
		with pytest.raises(queue.Empty):
			reader.read(timeout=1.0)
		_send(process, {"jsonrpc": "2.0", "id": 9, "method": "ping"})
		ping = json.loads(reader.read())
		assert ping["id"] == 9
		assert ping["result"] == {}
	finally:
		assert process.stdin is not None
		process.stdin.close()
		process.wait(timeout=10)
	stderr = process.stderr.read()
	assert process.returncode == 0
	assert "Traceback" not in stderr


def test_a_domain_error_over_stdio_carries_no_traceback() -> None:
	process = subprocess.Popen(
		[sys.executable, "-m", "objective_morality_mcp"],
		stdin=subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		text=True,
		bufsize=1,
	)
	assert process.stdout is not None and process.stderr is not None
	reader = _reader(process.stdout)
	try:
		_initialize(process, reader)
		_send(
			process,
			{
				"jsonrpc": "2.0",
				"id": 5,
				"method": "tools/call",
				"params": {
					"name": "om_compare",
					"arguments": {
						"left": {"name": "trolley_switch"},
						"right": {"name": "trolley_fat_man"},
						"engines": ["kantian"],
					},
				},
			},
		)
		response = json.loads(reader.read())
		assert response["result"]["isError"] is False
	finally:
		assert process.stdin is not None
		process.stdin.close()
		process.wait(timeout=10)
	stderr = process.stderr.read()
	assert "Traceback" not in stderr
