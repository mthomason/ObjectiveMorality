#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Regenerate the representative reports checked in under ``docs/research/reports``.

The pages are real command output, not hand-written samples. This script runs
the installed CLI in a temporary directory and replaces each page's body while
preserving its Jekyll front matter. Run it after a change that alters engine
rules, report presentation, or adapter document schemas, then review the diff.

The reports cover the three presentation levels; determined, incomplete,
inapplicable, and conflict outcomes; a keyed comparison, sweep, and batch; and
one finite sufficiency analysis. They are documentation evidence for the
current rules, not regression fixtures; the pytest suite remains the gate.
"""

import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs" / "research" / "reports"


def _run(arguments: list[str], work: Path, allowed: tuple[int, ...] = (0,)) -> str:
	"""Run one ``morals`` command and return its standard output.

	``batch`` exits 1 when the selected profile is not fully determined; that
	is a valid descriptive result, so the caller may allow it.
	"""
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	completed = subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		cwd=str(work),
		env=environment,
		capture_output=True,
		text=True,
	)
	if completed.returncode not in allowed:
		raise SystemExit(f"morals {' '.join(arguments)} failed:\n{completed.stderr}")
	return completed.stdout


def _write(path: Path, content: str) -> None:
	"""Write one report body exactly as the command produced it."""
	path.write_text(content, encoding="utf-8")
	print(f"wrote {path.relative_to(ROOT)}")


def _front_matter(path: Path) -> str:
	"""Return the Jekyll front matter, including both ``---`` fences."""
	text = path.read_text(encoding="utf-8")
	if not text.startswith("---\n"):
		raise SystemExit(f"{path} has no Jekyll front matter")
	closing = text.index("\n---\n", 4)
	return text[: closing + len("\n---\n")]


def _write_markdown(path: Path, body: str) -> None:
	"""Preserve the page's front matter and replace only its rendered body."""
	_write(path, _front_matter(path) + "\n" + body)


def _export_document(name: str, path: Path, work: Path) -> None:
	"""Export one bundled keyed document to a temporary path."""
	_run(["new", "--document-case", name, "-o", str(path)], work)


def _export_complete_case(name: str, path: Path, work: Path) -> None:
	"""Export one bundled complete case to a temporary path."""
	_run(["new", "--case", name, "--document-format", "complete", "-o", str(path)], work)


def _multitradition(work: Path) -> None:
	"""Write the three presentation levels and the complete JSON document."""
	for level in ("summary", "standard", "verbose"):
		text = _run(
			["run", "--document-case", "trolley_multitradition", "--detail", level],
			work,
		)
		_write(REPORTS / f"report_multitradition_{level}.txt", text)
		markdown = _run(
			[
				"run",
				"--document-case",
				"trolley_multitradition",
				"--format",
				"markdown",
				"--detail",
				level,
			],
			work,
		)
		_write_markdown(REPORTS / f"report_multitradition_{level}.md", markdown)
	document = _run(
		["run", "--document-case", "trolley_multitradition", "--format", "json"],
		work,
	)
	_write(REPORTS / "report_multitradition.json", document)


def _status_reports(work: Path) -> None:
	"""Write the incomplete, inapplicable, and conflict examples."""
	for level in ("summary", "standard"):
		text = _run(
			["run", "--document-case", "trolley_incomplete", "--detail", level],
			work,
		)
		_write(REPORTS / f"report_incomplete_{level}.txt", text)
	document = _run(["run", "--document-case", "trolley_incomplete", "--format", "json"], work)
	_write(REPORTS / "report_incomplete.json", document)

	summary = _run(
		["run", "--document-case", "rawlsian_out_of_scope", "--detail", "summary"],
		work,
	)
	_write(REPORTS / "report_inapplicable_undetermined_summary.txt", summary)

	standard = _run(
		[
			"run",
			"--document-case",
			"contractualist_coerced_agreement",
			"--detail",
			"standard",
		],
		work,
	)
	_write(REPORTS / "report_inapplicable_determined_standard.txt", standard)
	document = _run(
		[
			"run",
			"--document-case",
			"contractualist_coerced_agreement",
			"--format",
			"json",
		],
		work,
	)
	_write(REPORTS / "report_inapplicable_determined.json", document)

	conflict_text = _run(
		["run", "--document-case", "rossian_judgment_required", "--detail", "standard"],
		work,
	)
	_write(REPORTS / "report_conflict_standard.txt", conflict_text)
	conflict_markdown = _run(
		[
			"run",
			"--document-case",
			"rossian_judgment_required",
			"--format",
			"markdown",
			"--detail",
			"standard",
		],
		work,
	)
	_write_markdown(REPORTS / "report_conflict.md", conflict_markdown)
	conflict_json = _run(
		["run", "--document-case", "rossian_judgment_required", "--format", "json"],
		work,
	)
	_write(REPORTS / "report_conflict.json", conflict_json)


def _comparison(work: Path) -> None:
	"""Write a one-premise keyed comparison."""
	left_path = work / "trolley_multitradition.json"
	_export_document("trolley_multitradition", left_path, work)
	left = json.loads(left_path.read_text(encoding="utf-8"))
	right = copy.deepcopy(left)
	right["label"] = "trolley_multitradition_lower_utility"
	right["premises"]["consequences.net_utility"] = {"value": -2}
	right_path = work / "trolley_multitradition_lower_utility.json"
	right_path.write_text(json.dumps(right, indent=2) + "\n", encoding="utf-8")

	text = _run(["compare", str(left_path), str(right_path)], work)
	_write(REPORTS / "comparison.txt", text)
	markdown = _run(["compare", str(left_path), str(right_path), "--format", "markdown"], work)
	_write_markdown(REPORTS / "comparison.md", markdown)
	document = _run(["compare", str(left_path), str(right_path), "--format", "json"], work)
	_write(REPORTS / "comparison.json", document)


def _sweep(work: Path) -> None:
	"""Write a three-value sweep of the shared net-utility premise."""
	text = _run(
		[
			"sweep",
			"--document-case",
			"trolley_multitradition",
			"--premise",
			"consequences.net_utility",
			"--values=-2,0,2",
		],
		work,
	)
	_write(REPORTS / "sweep.txt", text)
	document = _run(
		[
			"sweep",
			"--document-case",
			"trolley_multitradition",
			"--premise",
			"consequences.net_utility",
			"--values=-2,0,2",
			"--format",
			"json",
		],
		work,
	)
	_write(REPORTS / "sweep.json", document)


def _batch(work: Path) -> None:
	"""Write a two-case batch over the multitradition and incomplete documents."""
	first = work / "batch_trolley_multitradition.json"
	second = work / "batch_trolley_incomplete.json"
	_export_document("trolley_multitradition", first, work)
	_export_document("trolley_incomplete", second, work)
	# Relative input names keep the checked-in report reproducible: an absolute
	# temporary-directory path would change on every regeneration.
	text = _run(["batch", first.name, second.name], work, allowed=(0, 1))
	_write(REPORTS / "batch.txt", text)
	document = _run(
		["batch", first.name, second.name, "--format", "json"],
		work,
		allowed=(0, 1),
	)
	_write(REPORTS / "batch.json", document)


def _analysis(work: Path) -> None:
	"""Write one finite sufficiency analysis over the legacy library-shift case."""
	library_shift = work / "library_shift.json"
	_export_complete_case("library_shift", library_shift, work)
	domain = REPORTS / "analysis_domain.json"
	text = _run(
		["analyze", str(library_shift), "--engine", "rawlsian", "--domain", str(domain)],
		work,
	)
	_write(REPORTS / "analysis.txt", text)
	markdown = _run(
		[
			"analyze",
			str(library_shift),
			"--engine",
			"rawlsian",
			"--domain",
			str(domain),
			"--format",
			"markdown",
		],
		work,
	)
	_write_markdown(REPORTS / "analysis.md", markdown)
	document = _run(
		[
			"analyze",
			str(library_shift),
			"--engine",
			"rawlsian",
			"--domain",
			str(domain),
			"--format",
			"json",
		],
		work,
	)
	_write(REPORTS / "analysis.json", document)


def main() -> int:
	"""Regenerate every representative report and return 0 on success."""
	with tempfile.TemporaryDirectory() as temporary_directory:
		work = Path(temporary_directory) / "reports work"
		work.mkdir()
		_multitradition(work)
		_status_reports(work)
		_comparison(work)
		_sweep(work)
		_batch(work)
		_analysis(work)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
