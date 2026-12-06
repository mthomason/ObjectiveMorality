# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generate verdicts for cases selected for the public gallery."""

import json
from pathlib import Path

from morals import MoralEngineRunner, load_bundled_case
from scripts.case_catalog import PUBLIC_GALLERY_CASES


def build_gallery() -> dict[str, dict[str, str]]:
	"""Return each public gallery case's verdicts."""
	runner = MoralEngineRunner()
	gallery: dict[str, dict[str, str]] = {}
	for name in PUBLIC_GALLERY_CASES:
		results = runner.run_engines(name, load_bundled_case(name))
		gallery[name] = {model: result["value_str"] for model, result in results.items()}
	return gallery


def write_gallery(root: Path, gallery: dict[str, dict[str, str]]) -> None:
	"""Write the public gallery data as stable JSON."""
	(root / "docs/_data/gallery.json").write_text(
		json.dumps(gallery, indent=2) + "\n", encoding="utf-8"
	)


def main() -> None:
	root = Path(__file__).resolve().parents[1]
	write_gallery(root, build_gallery())


if __name__ == "__main__":
	main()
