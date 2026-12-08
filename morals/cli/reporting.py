# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Presentation helpers for the one-shot command-line interface.

Engine logic, schema, validation, and structured result construction live outside
this module. These functions only turn already-computed data into text, Markdown,
or JSON, so the CLI and the library share one source of truth.
"""

import inspect
import json
from contextlib import redirect_stdout
from io import StringIO
from typing import Any, Optional, Sequence

from ..adapters.results import build_profile_result_document, build_result_document
from ..application.guardrail import ReplayReport
from ..data.cases import load_bundled_case
from ..data.catalog import PUBLIC_CASES
from ..philosophy.consistency import DEFAULT_CONSISTENCY_CHECKS
from ..philosophy.contracts import ProfileContract
from ..philosophy.engine import EngineResult
from ..philosophy.premises import MoralContext
from ..philosophy.registry import DEFAULT_ENGINE_IDS, DEFAULT_ENGINE_REGISTRY
from ..philosophy.runner import ProfileResult
from .render import RULE_SCOPE_NOTE, display_consistency_report, display_results

FORMATS: tuple[str, ...] = ("text", "json", "markdown")


def render_json(document: Any) -> str:
	"""Serialize a document as indented JSON with a trailing newline."""
	return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def _text_table(headers: tuple[str, ...], rows: Sequence[Sequence[str]]) -> str:
	"""Render an aligned plain-text table."""
	widths = [len(header) for header in headers]
	for row in rows:
		for index, cell in enumerate(row):
			widths[index] = max(widths[index], len(cell))
	lines = [" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers))]
	lines.append("-+-".join("-" * width for width in widths))
	for row in rows:
		lines.append(" | ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)))
	return "\n".join(line.rstrip() for line in lines) + "\n"


def _markdown_table(headers: tuple[str, ...], rows: Sequence[Sequence[str]]) -> str:
	"""Render a Markdown table, escaping pipes and line breaks in cells."""

	def escape(cell: str) -> str:
		return cell.replace("|", "\\|").replace("\n", " ")

	lines = [
		"| " + " | ".join(escape(header) for header in headers) + " |",
		"| " + " | ".join("---" for _ in headers) + " |",
	]
	for row in rows:
		lines.append("| " + " | ".join(escape(cell) for cell in row) + " |")
	return "\n".join(lines) + "\n"


def render_run(
	label: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	consistency_log: list[str],
	output_format: str,
) -> str:
	"""Render one evaluation in the requested format."""
	if output_format == "json":
		return render_json(build_result_document(label, context, results, consistency_log))
	if output_format == "markdown":
		return _render_run_markdown(label, context, results, consistency_log)
	return _render_run_text(label, context, results, consistency_log)


def _render_run_text(
	label: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	consistency_log: list[str],
) -> str:
	"""Reuse the demo's existing text renderers and capture their output."""
	buffer = StringIO()
	with redirect_stdout(buffer):
		display_results(label, context, results)
		display_consistency_report(consistency_log)
	return buffer.getvalue()


def _render_run_markdown(
	label: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	consistency_log: list[str],
) -> str:
	"""Render a self-contained, reproducible Markdown report.

	The report includes the effective premises, the engine version and source
	revision, the verdict table, and any consistency notes, so a reader can
	reproduce the run from the report alone.
	"""
	document = build_result_document(label, context, results, consistency_log)
	rows = [
		(engine_name, verdict["value"], verdict["core"], verdict["quality"])
		for engine_name, verdict in document["verdicts"].items()
	]
	lines = [
		f"## Moral analysis: {label}",
		"",
		context.action_description,
		"",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
		"",
		"### Effective premises",
		"",
		"```json",
		json.dumps(document["case"]["premises"], indent=2, ensure_ascii=False),
		"```",
		"",
		"### Verdicts",
		"",
		_markdown_table(("Engine", "Verdict", "Core", "Meaning"), rows),
		"",
		RULE_SCOPE_NOTE,
	]
	if document["consistency"]:
		lines.append("### Consistency notes")
		lines.append("")
		for issue in document["consistency"]:
			lines.append(f"- {issue}")
		lines.append("")
	return "\n".join(lines) + "\n"


def _format_compare_value(value: Any) -> str:
	"""Render one premise value for a text or Markdown difference line."""
	if isinstance(value, str):
		return value
	return json.dumps(value, ensure_ascii=False)


def _comparison_names(document: dict[str, Any]) -> tuple[str, str]:
	"""Return the left and right case labels from a comparison document."""
	return document["cases"][0]["name"], document["cases"][1]["name"]


def _comparison_rows(document: dict[str, Any]) -> list[tuple[str, str, str, str]]:
	"""Return one side-by-side table row per engine, in registry order."""
	rows: list[tuple[str, str, str, str]] = []
	for entry in document["verdicts"]:
		left = entry["left"]
		right = entry["right"]
		if entry["core_changed"]:
			change = "core changed"
		elif entry["value_changed"]:
			change = "verdict changed"
		else:
			change = "unchanged"
		left_text = f"{left['value']} ({left['core']})"
		right_text = f"{right['value']} ({right['core']})"
		rows.append((entry["engine"], left_text, right_text, change))
	return rows


def _comparison_difference_lines(document: dict[str, Any], code_path: bool = False) -> list[str]:
	"""Render each premise difference as one plain-text or Markdown bullet."""
	lines: list[str] = []
	for difference in document["premise_diff"]:
		path = f"`{difference['path']}`" if code_path else difference["path"]
		operation = difference["op"]
		if operation == "added":
			lines.append(f"{path}: (absent) -> {_format_compare_value(difference['right'])}")
		elif operation == "removed":
			lines.append(f"{path}: {_format_compare_value(difference['left'])} -> (absent)")
		else:
			left_text = _format_compare_value(difference["left"])
			right_text = _format_compare_value(difference["right"])
			lines.append(f"{path}: {left_text} -> {right_text}")
	return lines


NO_CAUSATION_NOTE = (
	"A changed verdict is an observed difference. When several premises change, "
	"the comparison cannot say which one caused it."
)

OBSERVED_STABILITY_NOTE = (
	"Stability is observed across the tested values only; an untested value may "
	"produce a different verdict. These results describe the implemented models, "
	"not statistical confidence or philosophical certainty."
)

BATCH_AGGREGATE_NOTE = (
	"Agreement and disagreement are observed across the evaluated cases only. "
	"They are descriptive counts, not correctness, and not a statistical "
	"frequency."
)


def render_compare(document: dict[str, Any], output_format: str) -> str:
	"""Render a comparison document as text, Markdown, or JSON."""
	if output_format == "json":
		return render_json(document)
	if output_format == "markdown":
		return _render_compare_markdown(document)
	return _render_compare_text(document)


def _render_compare_text(document: dict[str, Any]) -> str:
	"""Render a comparison as an aligned plain-text report."""
	left_name, right_name = _comparison_names(document)
	lines = [f"Comparing {left_name!r} vs {right_name!r}", ""]
	profile_names = _document_profile_names(document)
	if profile_names:
		lines.append(f"Profile: {', '.join(profile_names)}")
		lines.append("")
	lines.append("Premise differences:")
	difference_lines = _comparison_difference_lines(document)
	if difference_lines:
		lines.extend(f"  - {line}" for line in difference_lines)
	else:
		lines.append("  (none)")
	lines.append("")
	lines.append(
		_text_table(("Engine", left_name, right_name, "Change"), _comparison_rows(document))
	)
	summary = document["summary"]
	lines.append(
		f"Verdicts: {summary['value_changed']} changed, "
		f"{summary['core_changed']} core changed, "
		f"{summary['unchanged']} unchanged."
	)
	lines.append(NO_CAUSATION_NOTE)
	lines.append(
		f"Engine version: {document['engine']['version']}; "
		f"revision: {document['engine']['revision']}"
	)
	for side, name in (("left", left_name), ("right", right_name)):
		notes = document["consistency"][side]
		if notes:
			lines.append(f"Consistency notes for {name}:")
			lines.extend(f"  - {note}" for note in notes)
	return "\n".join(lines) + "\n"


def _render_compare_markdown(document: dict[str, Any]) -> str:
	"""Render a self-contained, reproducible Markdown comparison report.

	The report includes the premise differences, the summary counts, the
	effective premises of both cases, both evaluations' consistency notes, and
	the engine version and source revision. A reader can reproduce both runs
	from the report alone.
	"""
	left_name, right_name = _comparison_names(document)
	profile_names = _document_profile_names(document)
	lines = [
		f"## Comparing {left_name} vs {right_name}",
		"",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
	]
	if profile_names:
		lines.append(f"- Profile: {', '.join(profile_names)}")
	lines.extend(["", "### Premise differences", ""])
	difference_lines = _comparison_difference_lines(document, code_path=True)
	if difference_lines:
		lines.extend(f"- {line}" for line in difference_lines)
	else:
		lines.append("No premise differences.")
	lines.append("")
	lines.append("### Verdicts")
	lines.append("")
	lines.append(
		_markdown_table(("Engine", left_name, right_name, "Change"), _comparison_rows(document))
	)
	summary = document["summary"]
	lines.append("### Summary")
	lines.append("")
	lines.append(
		f"- Verdicts compared: {summary['engines']}\n"
		f"- Verdicts changed: {summary['value_changed']}\n"
		f"- Core values changed: {summary['core_changed']}\n"
		f"- Verdict changed but core stayed the same: {summary['value_changed_only']}\n"
		f"- Verdicts unchanged: {summary['unchanged']}"
	)
	lines.append("")
	lines.append(NO_CAUSATION_NOTE)
	lines.append("")
	for side, name in (("left", left_name), ("right", right_name)):
		index = 0 if side == "left" else 1
		lines.append(f"### Effective premises: {name}")
		lines.append("")
		lines.append("```json")
		lines.append(json.dumps(document["cases"][index]["premises"], indent=2, ensure_ascii=False))
		lines.append("```")
		lines.append("")
		notes = document["consistency"][side]
		lines.append(f"### Consistency notes: {name}")
		lines.append("")
		if notes:
			lines.extend(f"- {note}" for note in notes)
		else:
			lines.append("None.")
		lines.append("")
	return "\n".join(lines)


def _sweep_engine_names(document: dict[str, Any]) -> list[str]:
	"""Return the engine registry names in the order the runner produced them."""
	if not document["points"]:
		return []
	return list(document["points"][0]["verdicts"].keys())


def _has_repeated_values(points: Sequence[dict[str, Any]]) -> bool:
	"""Return whether two tested points share the same value."""
	seen: set[str] = set()
	for point in points:
		key = json.dumps(point["value"])
		if key in seen:
			return True
		seen.add(key)
	return False


def _sweep_rows(document: dict[str, Any]) -> list[tuple[str, ...]]:
	"""Return one table row per tested value, index-qualified when values repeat."""
	engine_names = _sweep_engine_names(document)
	repeated = _has_repeated_values(document["points"])
	rows: list[tuple[str, ...]] = []
	for index, point in enumerate(document["points"]):
		label = f"{point['value']} [{index}]" if repeated else f"{point['value']}"
		cells = [label]
		for engine_name in engine_names:
			verdict = point["verdicts"][engine_name]
			cells.append(f"{verdict['value']} ({verdict['core']})")
		rows.append(tuple(cells))
	return rows


def render_sweep(document: dict[str, Any], output_format: str) -> str:
	"""Render a sensitivity-analysis document as text, Markdown, or JSON."""
	if output_format == "json":
		return render_json(document)
	if output_format == "markdown":
		return _render_sweep_markdown(document)
	return _render_sweep_text(document)


def _render_sweep_text(document: dict[str, Any]) -> str:
	"""Render a sweep as an aligned plain-text report."""
	name = document["case"]["name"]
	swept = document["swept"]
	engine_names = _sweep_engine_names(document)
	lines = [f"Sweep of {name} on {swept['path']}", ""]
	profile_names = _document_profile_names(document)
	if profile_names:
		lines.append(f"Profile: {', '.join(profile_names)}")
	lines.append(f"Kind: {swept['kind']}; base value: {swept['base_value']}.")
	lines.append("")
	if engine_names:
		lines.append(_text_table(("Value", *engine_names), _sweep_rows(document)))
	lines.append("Transitions:")
	if document["transitions"]:
		for transition in document["transitions"]:
			core = "core changed" if transition["core_changed"] else "core unchanged"
			lines.append(
				f"  - {transition['engine']}: {transition['from_verdict']} -> "
				f"{transition['to_verdict']} at {transition['from_value']} "
				f"[{transition['from_index']}] -> {transition['to_value']} "
				f"[{transition['to_index']}] ({core})"
			)
	else:
		lines.append("  (none)")
	lines.append("")
	lines.append("Stable runs:")
	for run in document["stable_runs"]:
		lines.append(
			f"  - {run['engine']}: {run['verdict']} ({run['core']}) across "
			f"{run['count']} values (indices {run['start_index']}..{run['end_index']}; "
			f"{run['start_value']}..{run['end_value']})"
		)
	lines.append("")
	summary = document["summary"]
	lines.append(
		f"Evaluations: {summary['evaluations']}; verdict transitions: "
		f"{summary['value_transitions']}; core transitions: {summary['core_transitions']}; "
		f"verdict-only transitions: {summary['value_only_transitions']}; stable engines: "
		f"{summary['stable_engines']}."
	)
	lines.append(OBSERVED_STABILITY_NOTE)
	lines.append(
		f"Engine version: {document['engine']['version']}; "
		f"revision: {document['engine']['revision']}"
	)
	lines.append("")
	lines.append("Consistency notes by tested value:")
	any_notes = False
	for index, point in enumerate(document["points"]):
		if not point["consistency"]:
			continue
		any_notes = True
		lines.append(f"  - value {point['value']} (index {index}):")
		lines.extend(f"    - {note}" for note in point["consistency"])
	if not any_notes:
		lines.append("  (none)")
	return "\n".join(lines) + "\n"


def _render_sweep_markdown(document: dict[str, Any]) -> str:
	"""Render a self-contained, reproducible Markdown sweep report."""
	name = document["case"]["name"]
	swept = document["swept"]
	engine_names = _sweep_engine_names(document)
	profile_names = _document_profile_names(document)
	lines = [
		f"## Sensitivity analysis: {name}",
		"",
		f"- Premise: `{swept['path']}` ({swept['kind']})",
		f"- Base value: `{swept['base_value']}`",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
	]
	if profile_names:
		lines.append(f"- Profile: {', '.join(profile_names)}")
	lines.extend(["", "### Verdicts by tested value", ""])
	if engine_names:
		lines.append(_markdown_table(("Value", *engine_names), _sweep_rows(document)))
	else:
		lines.append("No values were tested.")
	lines.append("")
	lines.append("### Transitions")
	lines.append("")
	if document["transitions"]:
		for transition in document["transitions"]:
			core = "core changed" if transition["core_changed"] else "core unchanged"
			lines.append(
				f"- `{transition['engine']}`: {transition['from_verdict']} -> "
				f"{transition['to_verdict']} at `{transition['from_value']}` "
				f"(index {transition['from_index']}) -> `{transition['to_value']}` "
				f"(index {transition['to_index']}); {core}"
			)
	else:
		lines.append("No verdict transitions were observed.")
	lines.append("")
	lines.append("### Stable runs")
	lines.append("")
	for run in document["stable_runs"]:
		lines.append(
			f"- `{run['engine']}`: {run['verdict']} ({run['core']}) across "
			f"{run['count']} values (indices {run['start_index']}..{run['end_index']}; "
			f"`{run['start_value']}`..`{run['end_value']}`)"
		)
	lines.append("")
	summary = document["summary"]
	lines.append("### Summary")
	lines.append("")
	lines.append(
		f"- Evaluations: {summary['evaluations']}\n"
		f"- Verdict transitions: {summary['value_transitions']}\n"
		f"- Core transitions: {summary['core_transitions']}\n"
		f"- Verdict changed but core stayed the same: {summary['value_only_transitions']}\n"
		f"- Stable engines: {summary['stable_engines']}"
	)
	lines.append("")
	lines.append(OBSERVED_STABILITY_NOTE)
	lines.append("")
	lines.append("### Consistency notes by tested value")
	lines.append("")
	any_notes = False
	for index, point in enumerate(document["points"]):
		if not point["consistency"]:
			continue
		any_notes = True
		lines.append(f"- value `{point['value']}` (index {index}):")
		lines.extend(f"  - {note}" for note in point["consistency"])
	if not any_notes:
		lines.append("None.")
	lines.append("")
	lines.append("### Effective base premises")
	lines.append("")
	lines.append("```json")
	lines.append(json.dumps(document["case"]["premises"], indent=2, ensure_ascii=False))
	lines.append("```")
	lines.append("")
	return "\n".join(lines)


def _distribution_rows(document: dict[str, Any]) -> list[tuple[str, str, str]]:
	"""Return one per-engine row of verdict and core counts."""
	summary = document["summary"]
	rows: list[tuple[str, str, str]] = []
	for engine_name in summary["core_distributions"]:
		verdict_counts = summary["verdict_distributions"].get(engine_name, {})
		verdict_text = "; ".join(f"{value}: {count}" for value, count in verdict_counts.items())
		core_counts = summary["core_distributions"][engine_name]
		core_text = "; ".join(
			f"{core}: {core_counts.get(core, 0)}" for core in ("GOOD", "BAD", "NEUTRAL")
		)
		rows.append((engine_name, verdict_text or "(none)", core_text))
	return rows


def _case_reference_text(reference: dict[str, Any]) -> str:
	"""Render one unambiguous case reference."""
	return f"[{reference['index']}] {reference['name']} ({reference['source']})"


def _agreement_text(agreement: dict[str, Any]) -> str:
	"""Render one case's core grouping without declaring a winner."""
	groups = "; ".join(
		f"{core}: {', '.join(engines)}" for core, engines in agreement["groups"].items()
	)
	plurality = ", ".join(agreement["plurality_cores"])
	if agreement["plurality_tied"]:
		plurality = f"tied between {plurality}"
	return f"{groups}. Plurality: {plurality}."


def _batch_result_notes(result: dict[str, Any]) -> list[str]:
	"""Return message strings from either result-document consistency shape."""
	notes = result.get("consistency", [])
	if notes and isinstance(notes[0], dict):
		return [str(note.get("message", "")) for note in notes if note.get("message")]
	return [str(note) for note in notes]


def _document_profile_names(document: dict[str, Any]) -> list[str]:
	"""Return the selected engine display names recorded in a version-2 batch."""
	profile = document.get("profile")
	if not profile:
		return []
	return [str(engine["name"]) for engine in profile.get("engines", [])]


def render_batch(document: dict[str, Any], output_format: str) -> str:
	"""Render a batch document as text, Markdown, or JSON."""
	if output_format == "json":
		return render_json(document)
	if output_format == "markdown":
		return _render_batch_markdown(document)
	return _render_batch_text(document)


def _render_batch_text(document: dict[str, Any]) -> str:
	"""Render a batch as an aligned plain-text report."""
	summary = document["summary"]
	lines = [f"Batch: {summary['evaluated']} evaluated, {summary['errors']} failed.", ""]
	profile_names = _document_profile_names(document)
	if profile_names:
		lines.append(f"Profile: {', '.join(profile_names)}")
		if summary.get("single_engine"):
			lines.append("Single-engine profile: cross-tradition agreement is not applicable.")
		lines.append("")
	if summary.get("undetermined", 0):
		lines.append(f"Undetermined cases: {summary['undetermined']}")
		lines.append("")
	lines.append("Errors:")
	failed = [case for case in document["cases"] if case["status"] == "error"]
	if failed:
		for case in failed:
			lines.append(f"  - [{case['index']}] {case['name']} ({case['source']}):")
			lines.extend(f"    - {error}" for error in case["errors"])
			if "premises" in case:
				lines.append("    (the validated effective premises are in the JSON report)")
	else:
		lines.append("  (none)")
	undetermined_cases = [case for case in document["cases"] if case["status"] == "undetermined"]
	if undetermined_cases:
		lines.append("")
		lines.append("Undetermined cases (not counted as neutral):")
		for case in undetermined_cases:
			lines.append(f"  - [{case['index']}] {case['name']} ({case['source']}):")
			lines.extend(f"    - {error}" for error in case["errors"])
	lines.append("")
	if summary["core_distributions"]:
		lines.append(
			_text_table(("Engine", "Verdict counts", "Core counts"), _distribution_rows(document))
		)
	else:
		lines.append("No cases were evaluated.")
	lines.append("")
	if summary.get("single_engine"):
		lines.append("Cross-tradition agreement: not applicable to a single-engine profile.")
	else:
		lines.append(
			f"Agreement: {summary['unanimous_count']} unanimous, "
			f"{summary['non_unanimous_count']} non-unanimous."
		)
	if summary["unanimous_cases"]:
		lines.append("  Unanimous:")
		lines.extend(
			f"    - {_case_reference_text(reference)}" for reference in summary["unanimous_cases"]
		)
	if summary["non_unanimous_cases"]:
		lines.append("  Non-unanimous:")
		lines.extend(
			f"    - {_case_reference_text(reference)}"
			for reference in summary["non_unanimous_cases"]
		)
	lines.append("")
	non_unanimous = [
		agreement for agreement in document["core_agreement"] if not agreement["unanimous"]
	]
	if non_unanimous:
		lines.append("Core groupings:")
		for agreement in non_unanimous:
			lines.append(f"  - {_case_reference_text(agreement)} {_agreement_text(agreement)}")
		lines.append("")
	lines.append("Consistency notes by case:")
	any_notes = False
	for case in document["cases"]:
		if case["status"] != "ok":
			continue
		notes = _batch_result_notes(case["result"])
		if not notes:
			continue
		any_notes = True
		lines.append(f"  - [{case['index']}] {case['name']} ({case['source']}):")
		lines.extend(f"    - {note}" for note in notes)
	if not any_notes:
		lines.append("  (none)")
	lines.append("")
	lines.append(BATCH_AGGREGATE_NOTE)
	lines.append(
		f"Engine version: {document['engine']['version']}; "
		f"revision: {document['engine']['revision']}"
	)
	return "\n".join(lines) + "\n"


def _render_batch_markdown(document: dict[str, Any]) -> str:
	"""Render a self-contained, reproducible Markdown batch report.

	Aggregate statistics come first, then every case with its effective premises,
	verdicts, and its own consistency notes, so a reader can reproduce any single
	evaluation without another data source.
	"""
	summary = document["summary"]
	profile_names = _document_profile_names(document)
	lines = [
		"## Batch evaluation",
		"",
		f"- Cases: {summary['total_cases']}",
		f"- Evaluated: {summary['evaluated']}",
		f"- Failed: {summary['errors']}",
	]
	if profile_names:
		lines.append(f"- Profile: {', '.join(profile_names)}")
	if "undetermined" in summary:
		lines.append(f"- Undetermined: {summary['undetermined']}")
	lines.extend(
		[
			f"- Engine version: `{document['engine']['version']}`",
			f"- Engine revision: `{document['engine']['revision']}`",
			"",
		]
	)
	if summary.get("single_engine"):
		lines.extend(
			[
				"Single-engine profile: cross-tradition agreement is not applicable.",
				"",
			]
		)
	lines.extend(["### Errors", ""])
	failed = [case for case in document["cases"] if case["status"] == "error"]
	if failed:
		for case in failed:
			lines.append(f"- `[{case['index']}] {case['name']}` (`{case['source']}`):")
			lines.extend(f"  - {error}" for error in case["errors"])
	else:
		lines.append("None.")
	undetermined_cases = [case for case in document["cases"] if case["status"] == "undetermined"]
	if undetermined_cases:
		lines.append("")
		lines.append("### Undetermined cases")
		lines.append("")
		lines.append(
			"These cases are excluded from the distributions; undetermined is not neutral."
		)
		lines.append("")
		for case in undetermined_cases:
			lines.append(f"- `[{case['index']}] {case['name']}` (`{case['source']}`):")
			lines.extend(f"  - {error}" for error in case["errors"])
	lines.append("")
	lines.append("### Verdict distributions")
	lines.append("")
	if summary["verdict_distributions"]:
		verdict_rows = [
			(
				engine_name,
				"; ".join(f"{value}: {count}" for value, count in counts.items()) or "(none)",
			)
			for engine_name, counts in summary["verdict_distributions"].items()
		]
		lines.append(_markdown_table(("Engine", "Verdict counts"), verdict_rows))
	else:
		lines.append("No cases were evaluated.")
	lines.append("")
	lines.append("### Core distributions")
	lines.append("")
	if summary["core_distributions"]:
		core_rows = [
			(
				engine_name,
				"; ".join(f"{core}: {counts.get(core, 0)}" for core in ("GOOD", "BAD", "NEUTRAL")),
			)
			for engine_name, counts in summary["core_distributions"].items()
		]
		lines.append(_markdown_table(("Engine", "Core counts"), core_rows))
	else:
		lines.append("No cases were evaluated.")
	lines.append("")
	lines.append("### Agreement")
	lines.append("")
	if summary.get("single_engine"):
		lines.append("Not applicable: cross-tradition agreement requires at least two engines.")
	else:
		lines.append(
			f"- Unanimous: {summary['unanimous_count']}\n"
			f"- Non-unanimous: {summary['non_unanimous_count']}"
		)
	if summary["unanimous_cases"]:
		lines.append("")
		lines.append("Unanimous cases:")
		lines.extend(
			f"- {_case_reference_text(reference)}" for reference in summary["unanimous_cases"]
		)
	if summary["non_unanimous_cases"]:
		lines.append("")
		lines.append("Non-unanimous cases:")
		lines.extend(
			f"- {_case_reference_text(reference)}" for reference in summary["non_unanimous_cases"]
		)
	lines.append("")
	non_unanimous = [
		agreement for agreement in document["core_agreement"] if not agreement["unanimous"]
	]
	if non_unanimous:
		lines.append("Core groupings:")
		lines.append("")
		for agreement in non_unanimous:
			lines.append(f"- {_case_reference_text(agreement)} {_agreement_text(agreement)}")
		lines.append("")
	lines.append(BATCH_AGGREGATE_NOTE)
	lines.append("")
	lines.append("### Cases")
	lines.append("")
	for case in document["cases"]:
		lines.append(f"#### [{case['index']}] {case['name']}")
		lines.append("")
		lines.append(f"- Source: `{case['source']}`")
		lines.append(f"- Status: {case['status']}")
		lines.append("")
		if case["status"] != "ok":
			if "premises" in case:
				lines.append("Effective premises:")
				lines.append("")
				lines.append("```json")
				lines.append(json.dumps(case["premises"], indent=2, ensure_ascii=False))
				lines.append("```")
				lines.append("")
			for error in case["errors"]:
				lines.append(f"- {error}")
			lines.append("")
			continue
		result = case["result"]
		premises = case.get("premises")
		if premises is None:
			premises = result["case"]["premises"]
		lines.append("Effective premises:")
		lines.append("")
		lines.append("```json")
		lines.append(json.dumps(premises, indent=2, ensure_ascii=False))
		lines.append("```")
		lines.append("")
		case_verdict_rows = [
			(engine_name, verdict["value"], verdict["core"], verdict["quality"])
			for engine_name, verdict in result["verdicts"].items()
			if verdict.get("status", "determined") == "determined"
		]
		lines.append(_markdown_table(("Engine", "Verdict", "Core", "Meaning"), case_verdict_rows))
		lines.append("")
		lines.append("Consistency notes:")
		lines.append("")
		notes = _batch_result_notes(result)
		if notes:
			lines.extend(f"- {note}" for note in notes)
		else:
			lines.append("None.")
		lines.append("")
	return "\n".join(lines)


def engine_rows() -> list[dict[str, Any]]:
	"""Return canonical engine metadata from the registry and contracts."""
	rows: list[dict[str, Any]] = []
	for registration in DEFAULT_ENGINE_REGISTRY:
		contract = registration.contract
		description = inspect.getdoc(registration.engine_factory) or ""
		description = description.split("\n\n")[0].replace("\n", " ").strip()
		rows.append(
			{
				"id": contract.engine_id,
				"name": contract.display_name,
				"contract_version": contract.version,
				"premise_count": len(contract.bindings),
				"implementation_id": registration.implementation_id,
				"canonical": registration.canonical,
				"verdict_enum": contract.verdict_type.__name__,
				"values": [member.name for member in contract.verdict_type],
				"description": description,
			}
		)
	return rows


def render_engines(output_format: str) -> str:
	"""Render the canonical engine list in the requested format."""
	rows = engine_rows()
	if output_format == "json":
		return render_json({"engines": rows})
	table_rows = [
		(
			row["name"],
			row["id"],
			row["contract_version"],
			str(row["premise_count"]),
			row["verdict_enum"],
			", ".join(row["values"]),
		)
		for row in rows
	]
	headers = ("Engine", "ID", "Contract", "Premises", "Verdict enum", "Values")
	if output_format == "markdown":
		return _markdown_table(headers, table_rows)
	return _text_table(headers, table_rows)


def case_rows() -> list[dict[str, str]]:
	"""Return the curated public cases with their action descriptions."""
	rows: list[dict[str, str]] = []
	for name in PUBLIC_CASES:
		context = load_bundled_case(name)
		rows.append({"name": name, "description": context.action_description})
	return rows


def render_cases(output_format: str) -> str:
	"""Render the public case list in the requested format."""
	rows = case_rows()
	if output_format == "json":
		return render_json({"cases": rows})
	table_rows = [(row["name"], row["description"]) for row in rows]
	if output_format == "markdown":
		return _markdown_table(("Case", "Description"), table_rows)
	return _text_table(("Case", "Description"), table_rows)


def _decision_status_text(decision: Any) -> str:
	"""Render one decision's status and unresolved premises for text output."""
	if decision.status.name == "DETERMINED":
		value = decision.value
		return f"{value} ({value.to_core().name}) — {value.moral_quality()}"
	parts: list[str] = []
	if decision.missing:
		parts.append(f"missing: {', '.join(decision.missing)}")
	if decision.constrained:
		parts.append(f"constrained: {', '.join(decision.constrained)}")
	if decision.inapplicable:
		parts.append(f"inapplicable: {', '.join(decision.inapplicable)}")
	return "Undetermined (not a verdict) — " + "; ".join(parts)


def render_profile_result(result: ProfileResult, output_format: str) -> str:
	"""Render a selected or partial evaluation."""
	if output_format == "json":
		return render_json(build_profile_result_document(result))
	if output_format == "markdown":
		return _render_profile_result_markdown(result, build_profile_result_document(result))
	return _render_profile_result_text(result)


def _render_profile_result_text(result: ProfileResult) -> str:
	profile_names = ", ".join(engine.display_name for engine in result.profile.engines)
	lines = [
		f"Moral analysis: {result.label}",
		f"Action: {result.action}",
		"Document: profile-result (schema version 1)",
		f"Profile: {profile_names}",
		"",
		"Verdicts:",
	]
	for decision in result.decisions:
		lines.append(f"  {decision.display_name}: {_decision_status_text(decision)}")
	scope = result.consistency_scope
	total = len(scope.checks_run) + len(scope.checks_skipped)
	lines.append("")
	lines.append(
		f"Consistency scope: {len(scope.checks_run)} of {total} checks ran; "
		f"{len(scope.checks_skipped)} skipped."
	)
	for skipped in scope.checks_skipped:
		detail = f" ({skipped.detail})" if skipped.detail else ""
		lines.append(f"  - {skipped.check_id}: {skipped.reason}{detail}")
	if result.consistency_notes:
		lines.append("Consistency notes:")
		lines.extend(f"  - {note.message}" for note in result.consistency_notes)
	else:
		lines.append("Consistency notes: none.")
	lines.append("")
	lines.append(
		"Undetermined means this evaluator has not established a verdict; it is not "
		"a neutral verdict and does not prove the premises are logically insufficient."
	)
	lines.append(RULE_SCOPE_NOTE)
	return "\n".join(lines) + "\n"


def _render_profile_result_markdown(result: ProfileResult, document: dict[str, Any]) -> str:
	rows: list[tuple[str, str, str, str]] = []
	for decision in result.decisions:
		if decision.status.name == "DETERMINED":
			value = decision.value
			assert value is not None
			rows.append(
				(
					decision.display_name,
					"determined",
					f"{value} ({value.to_core().name})",
					value.moral_quality(),
				)
			)
		else:
			unresolved: list[str] = []
			if decision.missing:
				unresolved.append(f"missing: {', '.join(decision.missing)}")
			if decision.constrained:
				unresolved.append(f"constrained: {', '.join(decision.constrained)}")
			if decision.inapplicable:
				unresolved.append(f"inapplicable: {', '.join(decision.inapplicable)}")
			rows.append(
				(
					decision.display_name,
					"undetermined",
					"Not a verdict",
					"; ".join(unresolved),
				)
			)
	lines = [
		f"## Moral analysis: {result.label}",
		"",
		f"- Action: {result.action}",
		"- Document: `profile-result` (schema version 1)",
		f"- Profile: {', '.join(engine.display_name for engine in result.profile.engines)}",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
		f"- Revision scope: `{document['engine']['revision_scope']}` "
		f"(authentication: {str(document['engine']['revision_authentication']).lower()})",
		f"- Premise contract version: `{document['engine']['premise_contract_version']}`",
		"",
		"### Verdicts",
		"",
		_markdown_table(("Engine", "Status", "Verdict", "Meaning or unresolved premises"), rows),
	]
	scope = result.consistency_scope
	total = len(scope.checks_run) + len(scope.checks_skipped)
	lines.append("### Consistency")
	lines.append("")
	lines.append(
		f"- Checks run: {len(scope.checks_run)} of {total}\n"
		f"- Checks skipped: {len(scope.checks_skipped)}"
	)
	for skipped in scope.checks_skipped:
		detail = f" ({skipped.detail})" if skipped.detail else ""
		lines.append(f"- `{skipped.check_id}` skipped: {skipped.reason}{detail}")
	for note in result.consistency_notes:
		lines.append(f"- Note: {note.message}")
	lines.append("")
	lines.append("### Effective assessment")
	lines.append("")
	lines.append("```json")
	lines.append(json.dumps(document["case"]["assessment"], indent=2, ensure_ascii=False))
	lines.append("```")
	lines.append("")
	lines.append("### Selected implementations")
	lines.append("")
	lines.append(
		_markdown_table(
			("Engine", "ID", "Contract", "Implementation", "Canonical", "Revision covered"),
			[
				(
					engine["name"],
					engine["id"],
					engine["contract_version"],
					engine["implementation_id"],
					"yes" if engine["canonical"] else "no",
					"yes" if engine["revision_covered"] else "no",
				)
				for engine in document["profile"]["engines"]
			],
		)
	)
	lines.append("")
	lines.append(
		"The revision identifies the built-in engine source files listed in "
		"`ENGINE_FILES`. It is not an authentication signature and does not cover "
		"arbitrary custom implementations; a custom engine is identified by its "
		"implementation ID and marked as not revision-covered."
	)
	lines.append("")
	lines.append(
		"Undetermined means this evaluator has not established a verdict; it is not "
		"a neutral verdict and does not prove the premises are logically insufficient."
	)
	lines.append("")
	lines.append(RULE_SCOPE_NOTE)
	return "\n".join(lines) + "\n"


def _consistency_metadata(
	profile: ProfileContract,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
	"""Return check metadata and premises used only by checks."""
	profile_keys = {premise.definition.key for premise in profile.premises}
	selected_ids = set(profile.engine_ids)
	checks: list[dict[str, Any]] = []
	consistency_only: dict[str, Any] = {}
	for check in DEFAULT_CONSISTENCY_CHECKS:
		premises = [premise.key for premise in check.premises]
		available = all(engine_id in selected_ids for engine_id in check.engine_ids) and (
			not check.requires_default_engines or set(DEFAULT_ENGINE_IDS) <= selected_ids
		)
		checks.append(
			{
				"check_id": check.check_id,
				"engine_ids": list(check.engine_ids),
				"premises": premises,
				"requires_default_engines": check.requires_default_engines,
				"available": available,
			}
		)
		if not available:
			continue
		for premise in check.premises:
			if premise.key not in profile_keys:
				consistency_only.setdefault(premise.key, premise.machine_dict())
	return checks, [consistency_only[key] for key in sorted(consistency_only)]


def render_requirements(profile: ProfileContract, output_format: str) -> str:
	"""Render the selected profile's discovered premise requirements."""
	document = profile.to_dict()
	checks, consistency_only = _consistency_metadata(profile)
	if output_format == "json":
		document["consistency_checks"] = checks
		document["consistency_only_premises"] = consistency_only
		document["note"] = (
			"These are the premises each selected engine reads. A declared "
			"requirement is not a claim of logical sufficiency."
		)
		return render_json(document)
	if output_format == "markdown":
		return _render_requirements_markdown(document, checks, consistency_only)
	return _render_requirements_text(document, checks, consistency_only)


def _render_requirements_text(
	document: dict[str, Any],
	checks: list[dict[str, Any]],
	consistency_only: list[dict[str, Any]],
) -> str:
	count = len(document["engine_ids"])
	engine_word = "engine" if count == 1 else "engines"
	lines = [
		f"Profile: {count} {engine_word}",
		"Engines: " + ", ".join(engine["display_name"] for engine in document["engines"]),
		"",
		"Engine requirements:",
	]
	for premise in document["premises"]:
		lines.append(f"  {premise['key']}")
		lines.append(f"    Title: {premise['title']}")
		lines.append(
			f"    Type: {premise['type']}; version: {premise['version']}; "
			f"owner: {premise['owner']}; semantics ID: {premise['semantics_id']}"
		)
		lines.append(f"    Domain: {premise['domain_note']}")
		lines.append(f"    Semantics: {premise['semantics']}")
		lines.append(f"    Required by: {', '.join(premise['required_by'])}")
		for engine_id in premise["required_by"]:
			lines.append(f"      {engine_id}: {premise['interpretations'][engine_id]}")
		lines.append("")
	lines.append(
		"Consistency-only premises (optional checks available for this profile, "
		"not engine requirements):"
	)
	if consistency_only:
		using: dict[str, list[str]] = {}
		for check in checks:
			for key in check["premises"]:
				for premise in consistency_only:
					if premise["key"] == key:
						using.setdefault(key, []).append(check["check_id"])
		for premise in consistency_only:
			lines.append(f"  {premise['key']} — used by {', '.join(using.get(premise['key'], []))}")
	else:
		lines.append("  (none for this profile)")
	lines.append("")
	lines.append(
		"These are the premises each selected engine reads. A declared requirement "
		"is not a claim of logical sufficiency."
	)
	return "\n".join(lines) + "\n"


def _render_requirements_markdown(
	document: dict[str, Any],
	checks: list[dict[str, Any]],
	consistency_only: list[dict[str, Any]],
) -> str:
	rows = [
		(
			premise["key"],
			premise["type"],
			premise["version"],
			premise["domain_note"],
			", ".join(premise["required_by"]),
		)
		for premise in document["premises"]
	]
	lines = [
		"## Selected engine requirements",
		"",
		f"- Engines: {', '.join(engine['display_name'] for engine in document['engines'])}",
		"",
		_markdown_table(("Premise", "Type", "Version", "Domain", "Required by"), rows),
	]
	for premise in document["premises"]:
		lines.append(f"### `{premise['key']}`")
		lines.append("")
		lines.append(f"- Semantics: {premise['semantics']}")
		lines.append(f"- Semantics ID: `{premise['semantics_id']}`")
		lines.append(f"- Owner: `{premise['owner']}`")
		for engine_id in premise["required_by"]:
			lines.append(f"- `{engine_id}` interpretation: {premise['interpretations'][engine_id]}")
		lines.append("")
	lines.append("### Consistency-only premises")
	lines.append("")
	if consistency_only:
		for premise in consistency_only:
			lines.append(f"- `{premise['key']}` — optional checks, not engine requirements")
	else:
		lines.append("None for this profile.")
	lines.append("")
	lines.append("A declared requirement is not a claim of logical sufficiency.")
	return "\n".join(lines) + "\n"


def render_validation(
	label: str,
	errors: list[str],
	output_format: str,
	document_family: Optional[str] = None,
	readiness: Optional[dict[str, Any]] = None,
) -> str:
	"""Render the outcome of validating one case or assessment document."""
	if output_format == "json":
		document: dict[str, Any] = {
			"case": label,
			"valid": not errors,
			"errors": errors,
		}
		if document_family is not None:
			document["document"] = document_family
		if readiness is not None:
			document["readiness"] = readiness
		return render_json(document)
	if errors:
		lines = [f"{label}: invalid"]
		lines.extend(f"  - {error}" for error in errors)
		return "\n".join(lines) + "\n"
	lines = [f"{label}: valid"]
	if document_family is not None:
		lines.append(f"Document: {document_family}")
	if readiness is not None:
		lines.append("Readiness:")
		for engine_id, report in readiness.items():
			if report["ready"]:
				lines.append(f"  {engine_id}: ready")
				continue
			parts: list[str] = []
			for name in ("missing", "constrained", "inapplicable"):
				if report.get(name):
					parts.append(f"{name}: {', '.join(report[name])}")
			lines.append(f"  {engine_id}: not ready ({'; '.join(parts)})")
		lines.append(
			"Readiness is not logical sufficiency; an undetermined engine is valid "
			"when its premises are not supplied."
		)
	return "\n".join(lines) + "\n"


def render_replay(report: ReplayReport, output_format: str) -> str:
	"""Render an audit replay report in the requested format."""
	comparisons: list[tuple[str, bool]] = [
		("Verdicts match", report.verdicts_match),
		("Decision match", report.decision_match),
		("Profile match", report.profile_match),
		("Contract identities match", report.contract_identities_match),
		("Revision metadata matches", report.revision_metadata_matches),
		("Premise contract version matches", report.premise_contract_version_matches),
		("Package version matches", report.package_version_matches),
		("Engine revision matches", report.engine_revision_matches),
		("Policy version matches", report.policy_version_matches),
		("Metadata match", report.metadata_match),
		("Metadata drift", report.metadata_drift),
		("Semantic match", report.semantic_match),
		("Semantic mismatch", report.semantic_mismatch),
		("Strict match", report.strict_match),
	]
	if output_format == "json":
		return render_json(report.to_dict())
	if output_format == "markdown":
		rows = [(label, "yes" if matches else "no") for label, matches in comparisons]
		lines = [_markdown_table(("Comparison", "Matches"), rows)]
		if report.differences:
			lines.append("### Differences")
			lines.append("")
			lines.extend(f"- {difference}" for difference in report.differences)
			lines.append("")
		else:
			lines.extend(["Differences: none", ""])
		lines.append(
			"A matching replay compares recorded fields; it does not authenticate the "
			"record or prove that the record was never edited."
		)
		return "\n".join(lines) + "\n"
	lines = [f"{label}: {matches}" for label, matches in comparisons]
	if report.differences:
		lines.append("Differences:")
		lines.extend(f"  - {difference}" for difference in report.differences)
	else:
		lines.append("Differences: none")
	lines.append(
		"A matching replay compares recorded fields; it does not authenticate the "
		"record or prove that the record was never edited."
	)
	return "\n".join(lines) + "\n"


__all__ = [
	"FORMATS",
	"case_rows",
	"engine_rows",
	"render_batch",
	"render_cases",
	"render_compare",
	"render_engines",
	"render_profile_result",
	"render_requirements",
	"render_sweep",
	"render_json",
	"render_replay",
	"render_run",
	"render_validation",
]
