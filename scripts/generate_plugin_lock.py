#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Regenerate the plugin launcher's hash-pinned runtime closure.

The plugin launcher installs the published MCP server into a private
environment with ``pip --require-hashes``. This script resolves the exact
runtime versions from ``integrations/mcp/constraints-runtime-ci.txt`` plus the
server and engine releases named in ``integrations/launch.json``, asks PyPI for
every wheel published at those versions, and writes the lock. Listing every
platform's wheel lets pip verify whichever file it selects on macOS, Windows,
or Linux.

This script needs network access and is not part of ``scripts.check``. Run it
after an intentional server, engine, or SDK dependency update:

	python3 -m scripts.generate_plugin_lock

Use ``--check`` to fetch the same data and fail if the checked-in lock is
stale.
"""

import argparse
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
LAUNCH_PATH = ROOT / "integrations" / "launch.json"
CONSTRAINTS_PATH = ROOT / "integrations" / "mcp" / "constraints-runtime-ci.txt"
LOCK_PATH = ROOT / "integrations" / "mcp_launcher" / "requirements.lock"

# mcp declares pywin32 on Windows. CI constraints do not list Windows-only
# packages, so the plugin lock supplies a tested pin for it.
WINDOWS_ONLY_PINS: tuple[tuple[str, str, str], ...] = (
	("pywin32", "312", "sys_platform == 'win32'"),
)

HEADER = (
	"# Hash-pinned runtime closure for the plugin launcher.\n"
	"# Generated from PyPI; every wheel for every platform is listed so pip\n"
	"# can verify whichever file it selects. Regenerate when a pin changes.\n"
	"\n"
)


def _json(url: str) -> dict[str, Any]:
	request = urllib.request.Request(url, headers={"Accept": "application/json"})
	with urllib.request.urlopen(request, timeout=60) as response:
		document = json.load(response)
	if not isinstance(document, dict):
		raise SystemExit(f"PyPI returned a non-object document for {url}")
	return document


def _constraints() -> list[tuple[str, str, Optional[str]]]:
	"""Return the exact runtime constraints as name, version, marker."""
	pins: list[tuple[str, str, Optional[str]]] = []
	for line in CONSTRAINTS_PATH.read_text(encoding="utf-8").splitlines():
		stripped = line.strip()
		if not stripped or stripped.startswith("#"):
			continue
		if "==" not in stripped:
			raise SystemExit(f"Constraint is not an exact pin: {stripped}")
		name, version = stripped.split("==", 1)
		pins.append((name.strip(), version.strip(), None))
	return pins


def _pins() -> list[tuple[str, str, Optional[str]]]:
	"""Return the full ordered pin list for the plugin closure."""
	launch = json.loads(LAUNCH_PATH.read_text(encoding="utf-8"))
	server = launch["server"]
	pins = _constraints()
	pins.extend(
		[
			(server["distribution"], server["version"], None),
			(server["engine_distribution"], server["engine_version"], None),
		]
	)
	pins.extend(WINDOWS_ONLY_PINS)
	return pins


def _lock_text() -> str:
	"""Return the complete generated lock text."""
	lines = [HEADER]
	for name, version, marker in _pins():
		document = _json(f"https://pypi.org/pypi/{name}/{version}/json")
		canonical = str(document["info"]["name"])
		files = [
			(file["digests"]["sha256"], file["filename"])
			for file in document["urls"]
			if file["packagetype"] == "bdist_wheel"
		]
		if not files:
			raise SystemExit(f"PyPI publishes no wheel for {name}=={version}")
		specification = f"{canonical}=={version}"
		if marker is not None:
			specification += f" ; {marker}"
		lines.append(specification + " \\\n")
		for index, (digest, _) in enumerate(sorted(files)):
			suffix = " \\\n" if index < len(files) - 1 else "\n"
			lines.append(f"    --hash=sha256:{digest}{suffix}")
		lines.append("\n")
	return "".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
	"""Write or check the generated lock."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument(
		"--check",
		action="store_true",
		help="Fail if the checked-in lock differs from PyPI's current file hashes.",
	)
	args = parser.parse_args(argv)
	expected = _lock_text()
	if args.check:
		if not LOCK_PATH.is_file() or LOCK_PATH.read_text(encoding="utf-8") != expected:
			print(
				f"{LOCK_PATH.relative_to(ROOT)} is stale. Run "
				"python3 -m scripts.generate_plugin_lock.",
				file=sys.stderr,
			)
			return 1
		print("The plugin launcher lock is current.")
		return 0
	LOCK_PATH.write_text(expected, encoding="utf-8")
	print(f"Wrote {LOCK_PATH.relative_to(ROOT)}.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
