#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Select only the verified distributions that an index does not already have.

A retried publication must never replace a published file. This script compares
the verified local wheel and source distribution with the files the target
index already reports for the version:

* a local file that is absent from the index is selected for upload;
* a local file whose SHA-256 matches the published digest is skipped;
* a local file whose digest differs, or a published distribution that is not in
  the verified set, is a hard error.

The script only reads the index and writes the selected files to an output
directory. It never uploads anything.
"""

import argparse
import hashlib
import json
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional, Sequence

INDEX_BASE_URLS = {
	"pypi": "https://pypi.org/pypi",
	"testpypi": "https://test.pypi.org/pypi",
}
DISTRIBUTION_SUFFIXES = (".whl", ".tar.gz")
USER_AGENT = "objective-morality-release-check (https://om.everydayapps.com/)"


class SelectionError(Exception):
	"""The published and verified file sets cannot be reconciled safely."""


def published_digests(index: str, project: str, version: str) -> dict[str, str]:
	"""Return the published distribution filenames and SHA-256 digests.

	A 404 means the project or version is not published yet, so nothing is
	present. Any other HTTP or network error is allowed to propagate.
	"""
	url = f"{INDEX_BASE_URLS[index]}/{project}/{version}/json"
	request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
	try:
		with urllib.request.urlopen(request, timeout=30) as response:
			payload = json.load(response)
	except urllib.error.HTTPError as error:
		if error.code == 404:
			return {}
		raise
	published: dict[str, str] = {}
	for entry in payload.get("urls", []):
		filename = entry.get("filename", "")
		if not filename.endswith(DISTRIBUTION_SUFFIXES):
			continue
		digest = entry.get("digests", {}).get("sha256")
		if not digest:
			raise SelectionError(f"The index reports no SHA-256 digest for {filename}.")
		published[filename] = digest.lower()
	return published


def local_digests(assets_dir: Path) -> dict[str, str]:
	"""Return the SHA-256 digest of every distribution file in a directory."""
	digests: dict[str, str] = {}
	for path in sorted(assets_dir.iterdir()):
		if not path.is_file() or not path.name.endswith(DISTRIBUTION_SUFFIXES):
			continue
		digest = hashlib.sha256()
		with path.open("rb") as handle:
			for chunk in iter(lambda: handle.read(1024 * 1024), b""):
				digest.update(chunk)
		digests[path.name] = digest.hexdigest()
	if not digests:
		raise SelectionError(f"No distribution files found in {assets_dir}.")
	return digests


def select_missing(local: dict[str, str], published: dict[str, str]) -> list[str]:
	"""Return the local filenames that are not published with the same digest."""
	unexpected = sorted(set(published) - set(local))
	if unexpected:
		raise SelectionError(
			"The index has distributions that are not in the verified release: "
			+ ", ".join(unexpected)
		)
	selected: list[str] = []
	for filename, digest in sorted(local.items()):
		if filename not in published:
			selected.append(filename)
			continue
		if published[filename] != digest:
			raise SelectionError(
				f"{filename} is already published with a different SHA-256 digest; "
				"refusing to replace it."
			)
	return selected


def main(argv: Optional[Sequence[str]] = None) -> int:
	"""Select missing distributions and return a process exit code."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--index", choices=sorted(INDEX_BASE_URLS), required=True)
	parser.add_argument("--project", required=True)
	parser.add_argument("--version", required=True)
	parser.add_argument("--assets-dir", type=Path, required=True)
	parser.add_argument("--output-dir", type=Path, required=True)
	args = parser.parse_args(argv)

	try:
		local = local_digests(args.assets_dir)
		published = published_digests(args.index, args.project, args.version)
		selected = select_missing(local, published)
	except (SelectionError, OSError, ValueError, urllib.error.URLError) as error:
		print(f"error: {error}", file=sys.stderr)
		return 1

	args.output_dir.mkdir(parents=True, exist_ok=True)
	for filename in selected:
		shutil.copy2(args.assets_dir / filename, args.output_dir / filename)

	if selected:
		print(f"Selected {len(selected)} of {len(local)} files for {args.index}:")
		for filename in selected:
			print(f"  {filename}")
	else:
		print(f"All {len(local)} files are already published on {args.index}; nothing to upload.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
