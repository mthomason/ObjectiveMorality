# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Presentation helpers for the one-shot command-line interface.

Engine logic, schema, validation, and structured result construction live outside
this module. These functions only turn already-computed data into text, Markdown,
or JSON, so the CLI and the library share one source of truth.
"""

import inspect
import json
import textwrap
from contextlib import redirect_stdout
from io import StringIO
from typing import Any, Optional, Sequence, cast

from ..adapters.results import build_profile_result_document, build_result_document
from ..adapters.sufficiency import EngineSufficiency, SufficiencyAnalysis
from ..application.evaluation_report import PARTIAL_BASIS_NOTE
from ..application.guardrail import KeyedReplayReport, ReplayReport
from ..application.presentation import Presentation
from ..data.document_cases import (
	BUNDLED_DOCUMENT_CASES,
	document_case_kind,
	load_bundled_document_case,
)
from ..philosophy.consistency import DEFAULT_CONSISTENCY_CHECKS
from ..philosophy.contracts import ProfileContract
from ..philosophy.engine import EngineResult
from ..philosophy.expanded_registry import expanded_engine_registrations
from ..philosophy.premises import MoralContext
from ..philosophy.registry import DEFAULT_ENGINE_IDS
from ..philosophy.runner import ProfileResult
from .render import RULE_SCOPE_NOTE, display_consistency_report, display_results

_DEFAULT_PRESENTATION = Presentation()

FORMATS: tuple[str, ...] = ("text", "json", "markdown")

# A text table is a terminal presentation, not a data serialization. Capping a
# column keeps a 28-engine comparison readable instead of one very long row.
TEXT_TABLE_MAX_COLUMN_WIDTH = 48


def render_json(document: Any) -> str:
	"""Serialize a document as indented JSON with a trailing newline."""
	return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def _text_table_cell_lines(cell: str, width: int) -> list[str]:
	"""Wrap one table cell to a column width without breaking a premise key."""
	if not cell:
		return [""]
	lines = textwrap.wrap(
		cell,
		width=width,
		break_long_words=False,
		break_on_hyphens=False,
	)
	return lines or [""]


def _text_table(headers: tuple[str, ...], rows: Sequence[Sequence[str]]) -> str:
	"""Render an aligned plain-text table with capped, wrapped columns."""
	natural_widths = [len(header) for header in headers]
	for row in rows:
		for index, cell in enumerate(row):
			natural_widths[index] = max(natural_widths[index], len(cell))
	column_limits = [min(width, TEXT_TABLE_MAX_COLUMN_WIDTH) for width in natural_widths]
	header_cells = [
		_text_table_cell_lines(header, column_limits[index]) for index, header in enumerate(headers)
	]
	row_cells = [
		[_text_table_cell_lines(cell, column_limits[index]) for index, cell in enumerate(row)]
		for row in rows
	]
	column_widths: list[int] = []
	for index in range(len(headers)):
		segments = list(header_cells[index])
		for cells in row_cells:
			segments.extend(cells[index])
		column_widths.append(max(len(segment) for segment in segments))

	def render_cells(cells: Sequence[list[str]]) -> list[str]:
		height = max(len(cell_lines) for cell_lines in cells)
		rendered: list[str] = []
		for line_index in range(height):
			parts: list[str] = []
			for column_index, cell_lines in enumerate(cells):
				text = cell_lines[line_index] if line_index < len(cell_lines) else ""
				parts.append(text.ljust(column_widths[column_index]))
			rendered.append(" | ".join(parts).rstrip())
		return rendered

	lines = render_cells(header_cells)
	lines.append("-+-".join("-" * width for width in column_widths))
	for cells in row_cells:
		lines.extend(render_cells(cells))
	return "\n".join(lines) + "\n"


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


def render_compare(
	document: dict[str, Any],
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render a comparison document as text, Markdown, or JSON.

	Summary puts verdict and judgment-status differences first. Standard adds
	the full per-engine table and the premise differences. Verbose adds the
	consistency notes and full provenance. JSON is always the complete
	document.
	"""
	if output_format == "json":
		return render_json(document)
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if document.get("document") == "keyed-comparison":
		if output_format == "markdown":
			return _render_keyed_compare_markdown(document, normalized)
		return _render_keyed_compare_text(document, normalized, context)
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


def render_sweep(
	document: dict[str, Any],
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render a sensitivity-analysis document as text, Markdown, or JSON.

	Summary is built from stable runs, with verdict transitions and
	judgment-status transitions reported separately. Standard adds transition
	detail; verbose adds every tested point. JSON is always complete.
	"""
	if output_format == "json":
		return render_json(document)
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if document.get("document") == "keyed-sweep":
		if output_format == "markdown":
			return _render_keyed_sweep_markdown(document, normalized)
		return _render_keyed_sweep_text(document, normalized, context)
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


def render_batch(
	document: dict[str, Any],
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render a batch document as text, Markdown, or JSON.

	Summary is one line per case plus a compact, non-pooled aggregate. Standard
	adds per-engine outcomes; verbose adds group distributions and consistency
	notes. JSON is always complete.
	"""
	if output_format == "json":
		return render_json(document)
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if document.get("document") == "keyed-batch":
		if output_format == "markdown":
			return _render_keyed_batch_markdown(document, normalized)
		return _render_keyed_batch_text(document, normalized, context)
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
	for registration in expanded_engine_registrations():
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


def _normalized_detail(detail: str) -> str:
	"""Normalize the ``full`` alias to ``verbose``."""
	return "verbose" if detail == "full" else detail


def render_engines(
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render the canonical engine list in the requested presentation.

	Summary is one line per engine so every stable ID is easy to copy into a
	following command. Standard adds the short description; verbose adds the
	contract, verdict vocabulary, implementation identity, and canonical flag.
	JSON is always the complete inventory.
	"""
	rows = engine_rows()
	if output_format == "json":
		return render_json({"engines": rows})
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if output_format == "markdown":
		if normalized == "summary":
			return _markdown_table(
				("Engine", "ID", "Premises"),
				[(row["name"], row["id"], str(row["premise_count"])) for row in rows],
			)
		if normalized == "standard":
			return _markdown_table(
				("Engine", "ID", "Premises", "Description"),
				[
					(row["name"], row["id"], str(row["premise_count"]), row["description"])
					for row in rows
				],
			)
		return _markdown_table(
			("Engine", "ID", "Contract", "Premises", "Verdict enum", "Values", "Implementation"),
			[
				(
					row["name"],
					row["id"],
					row["contract_version"],
					str(row["premise_count"]),
					row["verdict_enum"],
					", ".join(row["values"]),
					row["implementation_id"],
				)
				for row in rows
			],
		)
	lines = context.heading_lines(f"Canonical engines ({len(rows)}), in public profile order:")
	for row in rows:
		line = f"{row['id']}: {row['name']} ({row['premise_count']} premises)"
		lines.extend(context.wrap(line, initial="  ", subsequent="  "))
		if normalized == "standard" and row["description"]:
			lines.extend(context.wrap(row["description"], initial="      ", subsequent="      "))
	if normalized == "verbose":
		lines.append("")
		lines.append(context.heading("Contract detail:"))
		rows_for_table = [
			(
				row["name"],
				row["contract_version"],
				row["verdict_enum"],
				", ".join(row["values"]),
				row["implementation_id"],
			)
			for row in rows
		]
		lines.extend(
			context.table(
				("Engine", "Contract", "Verdict enum", "Values", "Implementation"),
				rows_for_table,
			)
		)
	lines.append("")
	lines.extend(context.wrap("Run one with: morals run --case NAME --engine ID"))
	if normalized == "summary":
		lines.extend(context.wrap("Descriptions: --detail standard | Contracts: --detail verbose"))
	return "\n".join(lines).rstrip() + "\n"


def _concise_action(action: str) -> str:
	"""Strip the historical reconstruction preamble for a one-line listing."""
	marker = "Historical reconstruction (hypothetical) of the 0.7 bundled case"
	if action.startswith(marker):
		_separator, found, remainder = action.partition(": ")
		if found and remainder:
			return remainder.strip()
	return action.strip()


def document_case_rows() -> list[dict[str, str]]:
	"""Return the canonical bundled keyed cases with concise metadata."""
	rows: list[dict[str, str]] = []
	for name in BUNDLED_DOCUMENT_CASES:
		loaded = load_bundled_document_case(name)
		rows.append(
			{
				"name": name,
				"kind": document_case_kind(name),
				"premises": str(len(loaded.case.assessed_keys())),
				"label": loaded.case.label,
				"description": _concise_action(loaded.action),
				"action": loaded.action,
			}
		)
	return rows


def render_cases(
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render the single public bundled-case inventory.

	Summary gives one line per case with its documentation category and premise
	count. Standard adds the concise action; verbose adds the full recorded
	action and label. The nonpublic suicide regression document is absent from
	every level.
	"""
	rows = document_case_rows()
	if output_format == "json":
		return render_json({"cases": rows})
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if output_format == "markdown":
		if normalized == "summary":
			return _markdown_table(
				("Case", "Kind", "Premises"),
				[(row["name"], row["kind"], row["premises"]) for row in rows],
			)
		if normalized == "standard":
			return _markdown_table(
				("Case", "Kind", "Premises", "Description"),
				[(row["name"], row["kind"], row["premises"], row["description"]) for row in rows],
			)
		return _markdown_table(
			("Case", "Kind", "Premises", "Label", "Action"),
			[
				(row["name"], row["kind"], row["premises"], row["label"], row["action"])
				for row in rows
			],
		)
	lines = context.heading_lines(f"Public bundled cases ({len(rows)}):")
	for row in rows:
		line = f"  {row['name']:<28} {row['kind']:<26} {row['premises']:>3} premises"
		lines.extend(context.wrap(line, width=context.width))
		if normalized == "standard":
			lines.extend(context.wrap(row["description"], initial="      ", subsequent="      "))
		elif normalized == "verbose":
			lines.extend(context.wrap(row["label"], initial="      label: "))
			lines.extend(
				context.wrap(row["action"], initial="      action: ", subsequent="        ")
			)
	if normalized == "summary":
		lines.extend(
			context.wrap(
				"Run one with: morals run --case NAME | Descriptions: --detail standard | "
				"Provenance: --detail verbose"
			)
		)
	else:
		lines.append("")
		lines.append("Run one with: morals run --case NAME")
	return "\n".join(lines).rstrip() + "\n"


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


def render_requirements(
	profile: ProfileContract,
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
	explicit_selection: bool = False,
) -> str:
	"""Render the selected profile's discovered premise requirements.

	The default summary is one line per selected engine and a distinct-premise
	count. When the caller explicitly selected engines with ``--engine``, the
	summary instead lists each selected engine's premise keys and value types.
	Standard lists every premise key with its type and readers. Verbose adds
	the full semantics, domain, version, and per-engine interpretations.
	JSON is always the complete machine document.
	"""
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
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if output_format == "markdown":
		if normalized == "verbose":
			return _render_requirements_markdown(document, checks, consistency_only)
		if normalized == "standard":
			rows = [
				(
					premise["key"],
					premise["type"],
					premise["version"],
					", ".join(premise["required_by"]),
				)
				for premise in document["premises"]
			]
			return _markdown_table(
				("Premise", "Type", "Version", "Required by"),
				rows,
			)
		engine_table_rows = [
			(
				engine["display_name"],
				engine["engine_id"],
				str(len(engine["bindings"])),
			)
			for engine in document["engines"]
		]
		return _markdown_table(("Engine", "ID", "Premises"), engine_table_rows)
	engine_count = len(document["engine_ids"])
	premise_count = len(document["premises"])
	lines = context.heading_lines(
		f"Selected profile: {engine_count} "
		f"{'engine' if engine_count == 1 else 'engines'}, "
		f"{premise_count} distinct {'premise' if premise_count == 1 else 'premises'}"
	)
	if normalized == "summary":
		if explicit_selection and document["engines"]:
			for engine in document["engines"]:
				engine_id = engine["engine_id"]
				engine_premises = [
					premise
					for premise in document["premises"]
					if engine_id in premise["required_by"]
				]
				lines.append("")
				lines.extend(
					context.wrap(
						f"{engine['display_name']} ({engine_id}):",
						subsequent="  ",
					)
				)
				if engine_premises:
					for premise in engine_premises:
						lines.extend(
							context.wrap(
								f"  {premise['key']}  {premise['type']}",
								subsequent="    ",
							)
						)
				else:
					lines.append("  (no premises)")
			lines.append("")
			lines.extend(
				context.wrap("A declared requirement is not a claim of logical sufficiency.")
			)
			lines.extend(
				context.wrap(
					"Readers and versions: --detail standard   Semantics: --detail verbose"
				)
			)
			return "\n".join(lines).rstrip() + "\n"
		premise_counts: dict[str, int] = {}
		for premise in document["premises"]:
			for engine_id in premise["required_by"]:
				premise_counts[engine_id] = premise_counts.get(engine_id, 0) + 1
		for engine in document["engines"]:
			engine_id = engine["engine_id"]
			count = premise_counts.get(engine_id, 0)
			lines.extend(
				context.wrap(
					f"  {engine_id:<20} {engine['display_name']:<32} "
					f"{count:>3} {'premise' if count == 1 else 'premises'}",
					subsequent="    ",
				)
			)
		lines.append("")
		lines.extend(context.wrap("A declared requirement is not a claim of logical sufficiency."))
		lines.extend(context.wrap("Premise keys: --detail standard   Semantics: --detail verbose"))
		return "\n".join(lines).rstrip() + "\n"
	lines.append("")
	lines.append(context.heading("Premise requirements:"))
	for premise in document["premises"]:
		lines.extend(
			context.wrap(
				f"  {premise['key']} ({premise['type']}) - "
				f"required by {', '.join(premise['required_by'])}"
			)
		)
		if normalized == "verbose":
			lines.extend(context.wrap(premise["title"], initial="      title: "))
			lines.extend(
				context.wrap(
					f"version {premise['version']}; owner {premise['owner']}; "
					f"semantics ID {premise['semantics_id']}",
					initial="      ",
					subsequent="      ",
				)
			)
			lines.extend(context.wrap(premise["domain_note"], initial="      domain: "))
			lines.extend(
				context.wrap(
					premise["semantics"], initial="      semantics: ", subsequent="        "
				)
			)
			for engine_id in premise["required_by"]:
				lines.extend(
					context.wrap(
						premise["interpretations"][engine_id],
						initial=f"      {engine_id}: ",
						subsequent="        ",
					)
				)
	lines.append("")
	if normalized == "verbose":
		lines.append("Consistency-only premises (optional checks, not engine requirements):")
		if consistency_only:
			using: dict[str, list[str]] = {}
			for check in checks:
				for key in check["premises"]:
					for premise in consistency_only:
						if premise["key"] == key:
							using.setdefault(key, []).append(check["check_id"])
			for premise in consistency_only:
				lines.append(
					f"  {premise['key']} - used by {', '.join(using.get(premise['key'], []))}"
				)
		else:
			lines.append("  (none for this profile)")
		lines.append("")
	lines.append("A declared requirement is not a claim of logical sufficiency.")
	return "\n".join(lines).rstrip() + "\n"


def _render_requirements_markdown(
	document: dict[str, Any],
	checks: list[dict[str, Any]],
	consistency_only: list[dict[str, Any]],
) -> str:
	"""Render the verbose requirements inventory as Markdown."""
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
		lines.append(f"- Title: {premise['title']}")
		for engine_id in premise["required_by"]:
			lines.append(f"- `{engine_id}` interpretation: {premise['interpretations'][engine_id]}")
		lines.append("")
	lines.append("### Consistency-only premises")
	lines.append("")
	if consistency_only:
		for premise in consistency_only:
			lines.append(f"- `{premise['key']}` - optional checks, not engine requirements")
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
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render the outcome of validating one case or assessment document.

	Validation checks structure and declared-premise completeness. It does not
	execute an engine, so it never claims that a partial assessment cannot
	reach a sufficient judgment. The machine document keeps ``ready`` for
	compatibility and adds ``declared_set_complete`` and ``exact_premises``.
	"""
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
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	if errors:
		lines = [context.error(f"{label}: invalid")]
		for error in errors:
			lines.extend(context.wrap(f"- {error}", initial="  ", subsequent="    "))
		return "\n".join(lines) + "\n"
	lines = [f"{label}: structurally valid"]
	if document_family is not None:
		lines.append(f"Document: {document_family}")
	if readiness:
		lines.append("Declared-premise completeness:")
		for engine_id, report in readiness.items():
			exact = report.get("exact_premises")
			declared = report.get("declared_premises")
			if report["ready"]:
				lines.append(f"  {engine_id}: all {declared} declared premises supplied exactly")
				continue
			if exact is None or declared is None:
				parts = []
				for name in ("missing", "constrained", "inapplicable"):
					if report.get(name):
						parts.append(f"{name}: {', '.join(report[name])}")
				lines.append(f"  {engine_id}: declared set incomplete ({'; '.join(parts)})")
				continue
			detail_parts: list[str] = []
			if report.get("missing"):
				detail_parts.append(f"{len(report['missing'])} not supplied")
			if report.get("constrained"):
				detail_parts.append(f"{len(report['constrained'])} constrained")
			if report.get("inapplicable"):
				detail_parts.append(f"{len(report['inapplicable'])} declared inapplicable")
			lines.append(
				f"  {engine_id}: {exact} of {declared} exact"
				+ (f" ({'; '.join(detail_parts)})" if detail_parts else "")
			)
			if normalized != "summary":
				for name in ("missing", "constrained", "inapplicable"):
					if report.get(name):
						lines.extend(
							context.wrap(
								f"{name}: {', '.join(report[name])}",
								initial="      ",
								subsequent="        ",
							)
						)
		lines.extend(
			context.wrap(
				"Validation does not execute an engine. An incomplete declared set does "
				"not by itself prevent a sufficient partial judgment; run the case to see "
				"the actual outcome."
			)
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
		lines = [
			f"- **Evaluation era:** `{report.evaluation_era}`",
			"",
			_markdown_table(("Comparison", "Matches"), rows),
		]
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
	lines = [f"Evaluation era: {report.evaluation_era}"]
	lines.extend(f"{label}: {matches}" for label, matches in comparisons)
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


_ANALYSIS_FINITE_CAVEAT = (
	"Finite determinations are exact only over the declared finite domain actually examined."
)
_ANALYSIS_PROFILE_CAVEAT = (
	"A selected-profile result is not a consensus, average, ranking, or aggregate verdict."
)
_ANALYSIS_BUDGET_CAVEAT = "Budget counts are operation counts, not time or memory guarantees."
_ANALYSIS_PROBABILITY_CAVEAT = (
	"Probability one under a supplied model is distinct from unconditional determination "
	"over admissible completions."
)
_ANALYSIS_NOT_VERDICT_CAVEAT = (
	"UNSUPPORTED, INCOMPLETE, UNKNOWN, and evaluation FAILURE are not verdicts."
)
_ANALYSIS_SYMBOLIC_SCOPE = (
	"Symbolic claims apply only to the audited fragment and effective domain shown."
)


def _display_value(value: Any) -> str:
	"""Render one already-serialized JSON value compactly and deterministically."""
	if value is None:
		return "none"
	if isinstance(value, bool):
		return "true" if value else "false"
	if isinstance(value, dict):
		if set(value) == {"numerator", "denominator"}:
			return f"{value['numerator']}/{value['denominator']}"
		return json.dumps(value, sort_keys=True, ensure_ascii=False)
	if isinstance(value, list):
		return json.dumps(value, sort_keys=True, ensure_ascii=False)
	return str(value)


def _display_counts(counts: Any) -> str:
	"""Render a name-to-count mapping in sorted order."""
	if not isinstance(counts, dict) or not counts:
		return "none"
	return ", ".join(f"{name}={counts[name]}" for name in sorted(counts))


def _display_names(values: Any) -> str:
	if not isinstance(values, list) or not values:
		return "none"
	return ", ".join(str(value) for value in values)


def _constraint_summary_text(constraint: Any) -> str:
	"""Render a reason constraint as one deterministic assignment string."""
	if not isinstance(constraint, dict) or not constraint:
		return "(no fixed premise values)"
	parts: list[str] = []
	for key in sorted(constraint):
		values = constraint[key]
		if isinstance(values, list):
			if len(values) == 1:
				parts.append(f"{key} = {_display_value(values[0])}")
			else:
				rendered = ", ".join(_display_value(value) for value in values)
				parts.append(f"{key} in {{{rendered}}}")
		else:
			parts.append(f"{key} = {_display_value(values)}")
	return "; ".join(parts)


def _reason_strength_text(reason: dict[str, Any]) -> str:
	"""Describe how strongly one sufficient reason is established."""
	if reason["minimality"] == "proven_minimal":
		minimality = "proven inclusion-minimal"
	elif reason["minimality"] == "minimality_unknown":
		minimality = "minimality unresolved"
	else:
		minimality = "not inclusion-minimal"
	if reason["establishment"] == "established_constraint":
		establishment = "established"
	else:
		establishment = "hypothetical completion"
	if reason["sufficiency"] == "conditional_on_success":
		sufficiency = "conditional on successful evaluations"
	else:
		sufficiency = str(reason["sufficiency"]).replace("_", " ")
	claim = str(reason["claim_strength"])
	if claim == "exhaustive_declared_domain":
		claim_text = "exhaustive over the declared finite domain"
	elif claim == "empirical":
		claim_text = "empirical sample; not a proof"
	else:
		claim_text = claim.replace("_", " ")
	return f"{minimality}; {establishment}; {sufficiency}; {claim_text}"


def _reason_set_summary_text(reason_set: dict[str, Any]) -> str:
	"""Describe one reason family without implying more than it establishes."""
	if reason_set["establishment"] == "established_constraint":
		establishment = "established constraint"
	else:
		establishment = "hypothetical completion"
	parts = [
		f"target {reason_set['target']}",
		establishment,
		str(reason_set["success_semantics"]).replace("_", " "),
		"one greedy reason" if reason_set["mode"] == "greedy" else "exhaustive family",
	]
	if reason_set["exhausted"]:
		parts.append(f"budget-limited at {_display_value(reason_set['exhausted_reason'])}")
	elif reason_set["unknown_subsets"]:
		parts.append(f"{reason_set['unknown_subsets']} unresolved subsets")
	elif reason_set["complete"]:
		parts.append("family complete")
	elif reason_set["mode"] != "greedy":
		parts.append("family not exhaustive")
	return "; ".join(parts)


def _requested_reason_summary(
	engine_document: dict[str, Any],
) -> tuple[str, list[tuple[str, str]], str]:
	"""Return a concise principal reason summary from retained results."""
	status = engine_document["status"]
	if status != "supported":
		overview = f"finite analysis is {status}; no reasons were established"
		if engine_document["reason_note"] is not None:
			overview += f" ({engine_document['reason_note']})"
		return overview, [], ""
	reason_sets: list[dict[str, Any]] = engine_document["sufficient_reasons"] or []
	if not reason_sets:
		overview = "no sufficient reason was retained"
		if engine_document["reason_note"] is not None:
			overview += f" ({engine_document['reason_note']})"
		return overview, [], ""
	primary = next(
		(
			reason_set
			for reason_set in reason_sets
			if reason_set["establishment"] == "established_constraint" and reason_set["reasons"]
		),
		None,
	)
	if primary is None:
		primary = next(
			(reason_set for reason_set in reason_sets if reason_set["reasons"]),
			reason_sets[0],
		)
	overview = _reason_set_summary_text(primary)
	reasons: list[dict[str, Any]] = primary["reasons"]
	if not reasons:
		overview += "; no sufficient reason was retained"
		if engine_document["reason_note"] is not None:
			overview += f" ({engine_document['reason_note']})"
		return overview, [], ""
	items = [
		(
			"sufficient reason (" + _reason_strength_text(reason) + ")",
			_constraint_summary_text(reason["constraint"]),
		)
		for reason in reasons[:2]
	]
	total_reasons = sum(len(reason_set["reasons"]) for reason_set in reason_sets)
	omitted_parts: list[str] = []
	omitted_reasons = total_reasons - len(items)
	if omitted_reasons > 0:
		omitted_parts.append(
			f"{omitted_reasons} more sufficient "
			f"{'reason' if omitted_reasons == 1 else 'reasons'} not shown"
		)
	remaining_families = len(reason_sets) - 1
	if remaining_families > 0:
		omitted_parts.append(
			f"{remaining_families} more reason "
			f"{'family' if remaining_families == 1 else 'families'} not shown"
		)
	omitted = ""
	if omitted_parts:
		omitted = "; ".join(omitted_parts) + "; full evidence: --detail standard."
	return overview, items, omitted


def _foil_reachability_summary_text(status: str) -> str:
	"""Name foil reachability with its evidential status."""
	if status == "reachable":
		return "reachable (witnessed)"
	if status == "unreachable_proven":
		return "unreachable (proven)"
	if status == "unknown":
		return "unknown (unresolved)"
	return status.replace("_", " ")


def _foil_reason_strength_text(reason: dict[str, Any]) -> str:
	"""Describe how strongly one cube excludes the requested foil."""
	if reason["minimality"] == "proven_minimal":
		minimality = "proven inclusion-minimal"
	elif reason["minimality"] == "minimality_unknown":
		minimality = "minimality unresolved"
	else:
		minimality = "not inclusion-minimal"
	exclusion = str(reason["foil_exclusion"])
	if exclusion == "foil_excluded_unconditionally":
		exclusion_text = "excludes foil unconditionally"
	elif exclusion == "foil_excluded_conditionally":
		exclusion_text = "excludes foil conditionally on successful evaluations"
	elif exclusion == "foil_excluded_vacuously":
		exclusion_text = "excludes foil vacuously"
	elif exclusion == "foil_possible":
		exclusion_text = "foil remains possible"
	else:
		exclusion_text = "exclusion unresolved"
	claim = str(reason["claim_strength"])
	if claim == "exhaustive_declared_domain":
		claim_text = "exhaustive over the declared finite domain"
	elif claim == "empirical":
		claim_text = "empirical sample; not a proof"
	else:
		claim_text = claim.replace("_", " ")
	return f"{minimality}; {exclusion_text}; {claim_text}"


def _requested_foil_summary(
	engine_document: dict[str, Any],
) -> tuple[str, list[tuple[str, str]], str]:
	"""Return a concise principal foil summary from retained results."""
	report = engine_document["foil_excluding"]
	if report is None:
		overview = "unavailable"
		if engine_document["foil_note"] is not None:
			overview += f": {engine_document['foil_note']}"
		else:
			overview += "; no foil report was retained"
		return overview, [], ""
	parts = [
		f"foil {report['foil']}",
		f"reachability {_foil_reachability_summary_text(report['foil_reachability'])}",
	]
	if report["target"] is not None:
		parts.append(f"target {report['target']}")
	if report["exhausted"]:
		parts.append(
			f"search budget-limited at {_display_value(report['exhausted_reason'])}; "
			"results are partial"
		)
	elif report["complete"]:
		parts.append("search complete")
	elif report["unknown_subsets"]:
		parts.append(f"{report['unknown_subsets']} unresolved subsets; results are partial")
	else:
		parts.append("search incomplete; results are partial")
	overview = "; ".join(parts)
	reasons: list[dict[str, Any]] = report["reasons"]
	if not reasons:
		overview += "; no foil-excluding reason was retained"
	items = [
		(
			"foil-excluding reason (" + _foil_reason_strength_text(reason) + ")",
			_constraint_summary_text(reason["constraint"]),
		)
		for reason in reasons[:1]
	]
	omitted_parts: list[str] = []
	omitted_reasons = len(reasons) - len(items)
	if omitted_reasons > 0:
		omitted_parts.append(
			f"{omitted_reasons} more foil-excluding "
			f"{'reason' if omitted_reasons == 1 else 'reasons'} not shown"
		)
	vacuous_count = len(report["vacuous_reasons"])
	if vacuous_count:
		omitted_parts.append(
			f"{vacuous_count} vacuous "
			f"{'exclusion' if vacuous_count == 1 else 'exclusions'} not shown "
			"(not established reasons)"
		)
	omitted = ""
	if omitted_parts:
		omitted = "; ".join(omitted_parts) + "; full evidence: --detail standard."
	return overview, items, omitted


def _requested_operation_summary_text(
	document: dict[str, Any],
	context: Presentation,
	show_reasons: bool,
	show_foil: bool,
) -> list[str]:
	"""Render explicitly requested reason and foil results for the summary."""
	lines: list[str] = []
	if show_reasons:
		lines.append("")
		lines.append(context.heading("Reasons (--reason)"))
		for engine_document in document["engines"]:
			overview, items, omitted = _requested_reason_summary(engine_document)
			lines.extend(
				context.wrap(
					f"  {engine_document['name']} ({engine_document['id']}): {overview}",
					subsequent="    ",
				)
			)
			for label, assignment in items:
				lines.extend(context.wrap(f"    {label}:", subsequent="      "))
				lines.extend(context.wrap(f"      {assignment}", subsequent="        "))
			if omitted:
				lines.extend(context.wrap(f"    {omitted}", subsequent="      "))
	if show_foil:
		lines.append("")
		lines.append(context.heading("Foil (--foil)"))
		for engine_document in document["engines"]:
			overview, items, omitted = _requested_foil_summary(engine_document)
			lines.extend(
				context.wrap(
					f"  {engine_document['name']} ({engine_document['id']}): {overview}",
					subsequent="    ",
				)
			)
			for label, assignment in items:
				lines.extend(context.wrap(f"    {label}:", subsequent="      "))
				lines.extend(context.wrap(f"      {assignment}", subsequent="        "))
			if omitted:
				lines.extend(context.wrap(f"    {omitted}", subsequent="      "))
	return lines


def _requested_operation_summary_markdown(
	document: dict[str, Any],
	show_reasons: bool,
	show_foil: bool,
) -> list[str]:
	"""Render explicitly requested reason and foil results for Markdown."""
	lines: list[str] = []
	if show_reasons:
		lines.extend(["### Reasons (`--reason`)", ""])
		for engine_document in document["engines"]:
			overview, items, omitted = _requested_reason_summary(engine_document)
			lines.append(f"- **{engine_document['name']} (`{engine_document['id']}`)**: {overview}")
			for label, assignment in items:
				lines.append(f"  - {label}: {assignment}")
			if omitted:
				lines.append(f"  - {omitted}")
	if show_foil:
		if lines:
			lines.append("")
		lines.extend(["### Foil (`--foil`)", ""])
		for engine_document in document["engines"]:
			overview, items, omitted = _requested_foil_summary(engine_document)
			lines.append(f"- **{engine_document['name']} (`{engine_document['id']}`)**: {overview}")
			for label, assignment in items:
				lines.append(f"  - {label}: {assignment}")
			if omitted:
				lines.append(f"  - {omitted}")
	return lines


def _verdict_gloss(
	record: Optional[EngineSufficiency],
	name: str,
	include_quality: bool = True,
) -> str:
	"""Render a verdict name with its judgment status and fixed gloss.

	A non-determinate member is never presented as if its lossy core projection
	were the judgment. ``NOT_ASSESSED``, for example, is insufficient
	information, not a neutral moral verdict.
	"""
	if record is None:
		return name
	verdict_type = record.finite_analysis.contract.verdict_type
	member = verdict_type.__members__.get(name)
	if member is None:
		return f"{name} (not a member of {verdict_type.__name__})"
	judgment_status = member.judgment_status().value.replace("_", " ")
	identity = (
		f"{name} ({member.to_core().name})"
		if judgment_status == "determinate"
		else f"{name} ({judgment_status}; lossy core {member.to_core().name})"
	)
	if not include_quality:
		return identity
	return f"{identity} — {member.moral_quality().rstrip('.')}"


def _symbolic_conclusion_proof(
	engine_document: dict[str, Any],
) -> Optional[dict[str, Any]]:
	"""Return the complete, unnarrowed symbolic proof that can certify a target."""
	for proof in reversed(engine_document["symbolic"] or []):
		if proof["status"] != "proven" or not proof["complete"]:
			continue
		if proof["constraint"] is None:
			return cast(dict[str, Any], proof)
	return None


def _scan_failure_count(scan: dict[str, Any]) -> int:
	return sum(int(count) for count in scan["failures"].values())


def _evidence_counts(scan: dict[str, Any]) -> str:
	completions = int(scan["total_completions"])
	failures = _scan_failure_count(scan)
	completion_word = "completion" if completions == 1 else "completions"
	failure_text = (
		"no evaluation failures"
		if failures == 0
		else f"{failures} evaluation failure{'s' if failures != 1 else ''}"
	)
	return f"{completions} {completion_word}; {failure_text}"


def _relevance_uncertainty(engine_document: dict[str, Any]) -> Optional[str]:
	relevance = engine_document["relevance"]
	if relevance is None:
		return None
	open_leaves = [
		f"{item['leaf']} ({item['status']})"
		for item in relevance["per_leaf"]
		if item["status"] != "irrelevant_proven"
	]
	if open_leaves:
		return "Remaining uncertainty: " + ", ".join(open_leaves) + "."
	if relevance["complete"]:
		return (
			"Relevance: every remaining leaf is proven irrelevant over the declared finite "
			"domain, so none can change this result there."
		)
	return "Remaining uncertainty: the relevance examination is incomplete."


def _acquisition_uncertainty(engine_document: dict[str, Any]) -> Optional[str]:
	acquisition = engine_document["acquisition"]
	if acquisition is not None:
		if acquisition["complete"]:
			questions = acquisition["first_questions"]
			if questions:
				return (
					"Additional information: the next model-free minimax question is "
					f"{questions[0]}."
				)
			if acquisition["depth"] == 0:
				return (
					"Additional information: none under model-free minimax; no question is "
					"needed over this domain."
				)
			return None
		if acquisition["exhausted_reason"] is not None:
			return (
				"Remaining uncertainty: the acquisition search stopped at "
				f"{acquisition['exhausted_reason']}."
			)
		return "Remaining uncertainty: the acquisition search is incomplete."
	preflight = engine_document["acquisition_preflight"]
	if preflight is not None:
		remaining = preflight["remaining_states"]
		return (
			"Additional information unavailable: acquisition was not attempted because the "
			f"conservative state bound {preflight['required_states']} exceeds the remaining "
			f"states cap {_display_value(remaining)}."
		)
	return None


def _engine_conclusion(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
	include_quality: bool = True,
) -> tuple[str, str, str]:
	"""Return a deterministic conclusion, evidence line, and uncertainty line."""
	name = engine_document["name"]
	status = engine_document["status"]
	determination = engine_document["determination"]
	scan = engine_document["scan"]
	possible = engine_document["possible_verdicts"]
	witnessed = [] if possible is None else possible["witnessed"]
	proof = _symbolic_conclusion_proof(engine_document)
	uncertainty_parts = [
		part
		for part in (
			_relevance_uncertainty(engine_document),
			_acquisition_uncertainty(engine_document),
		)
		if part is not None
	]
	uncertainty = " ".join(uncertainty_parts)

	judgment_status = engine_document.get("judgment_status")
	judgment_determinate = bool(engine_document.get("judgment_determinate"))
	judgment_sentence = (
		"The established outcome is a determinate moral judgment."
		if judgment_determinate
		else (
			f"The established outcome is {str(judgment_status).replace('_', ' ')}; a "
			"computationally determined non-determinate outcome is not a determinate "
			"moral judgment."
		)
	)

	if determination == "unconditional" and scan is not None and witnessed:
		verdict = _verdict_gloss(record, witnessed[0], include_quality)
		return (
			f"{name}: computationally determined {verdict} over the declared finite domain.",
			f"Finite evidence: exhaustive scan; {_evidence_counts(scan)}. {judgment_sentence}",
			uncertainty or "Additional information: none recorded.",
		)

	if proof is not None and record.unconditionally_determined():
		verdict = _verdict_gloss(record, proof["target"], include_quality)
		finite_evidence = (
			f"Finite evidence remains {status}: {engine_document['reason']}."
			if status != "supported"
			else f"Finite evidence is {determination or 'incomplete'}, not the certifying claim."
		)
		return (
			f"{name}: computationally determined {verdict} by a complete symbolic proof over "
			"the audited fragment.",
			finite_evidence + f" The symbolic result does not upgrade the finite claim. "
			f"{judgment_sentence}",
			(
				"Symbolic scope: the proof covers only the audited fragment and effective domain "
				"shown below."
			),
		)

	if determination == "conditional_on_success" and scan is not None and witnessed:
		verdict = _verdict_gloss(record, witnessed[0], include_quality)
		return (
			f"{name}: conditionally determined on successful completions as {verdict}; "
			"admissible evaluation failures remain possible.",
			f"Finite evidence: {_evidence_counts(scan)}.",
			uncertainty or "Additional information: none recorded.",
		)

	if determination == "not_determined":
		witnessed_text = ", ".join(
			_verdict_gloss(record, name, include_quality) for name in witnessed
		)
		return (
			f"{name}: not determined; no unconditional verdict is established.",
			"Finite scan witnessed possible verdicts as a lower bound: "
			f"{witnessed_text or 'none'}.",
			uncertainty or "Remaining uncertainty: no later evidence was retained.",
		)

	if status == "inconsistent":
		return (
			f"{name}: not determined; the finite analysis is inconsistent because the "
			"assessment admits no completion over the examined domain.",
			f"Finite evidence: {engine_document['reason']}.",
			uncertainty or "No verdict is established by an inconsistent finite scope.",
		)

	if status == "unsupported":
		remedy = engine_document["remedy"]
		evidence = f"Finite analysis unsupported: {engine_document['reason']}."
		if remedy is not None:
			evidence += f" Remedy: {remedy}"
		return (
			f"{name}: not determined; no finite analysis is available.",
			evidence,
			uncertainty or "No additional information can be inferred from the unavailable domain.",
		)

	if scan is None:
		return (
			f"{name}: not determined; the finite scan did not complete.",
			f"Finite analysis status: {status}.",
			uncertainty or "Remaining uncertainty: the finite scan is incomplete.",
		)

	return (
		f"{name}: no unconditional verdict is established.",
		f"Finite analysis status: {status}; determination: {_display_value(determination)}.",
		uncertainty or "Remaining uncertainty: no later evidence was retained.",
	)


def _profile_conclusion(profile: Optional[dict[str, Any]]) -> Optional[str]:
	if profile is None:
		return None
	status = profile["status"]
	vectors = profile["successful_witnesses"]
	if status == "determined" and vectors:
		vector = ", ".join(f"{engine_id}={verdict}" for engine_id, verdict in vectors[0]["vector"])
		return (
			f"Selected profile: jointly determined vector {vector}; this is not a consensus, "
			"average, ranking, or aggregate verdict."
		)
	if status == "not_determined" and vectors:
		distinct = len(profile["derived"]["distinct_successful_vectors"])
		return (
			f"Selected profile: not determined; {distinct} distinct jointly successful "
			"vectors remain. This is not a tie to be averaged."
		)
	return (
		f"Selected profile: {status}; no single jointly successful vector is established. "
		"This is not a consensus or aggregate verdict."
	)


def _strict_determination_line(document: dict[str, Any]) -> str:
	strict = document["strict_determination"]
	computational = bool(strict.get("satisfied"))
	judgment = bool(strict.get("determinate_judgment_satisfied", computational))
	if judgment:
		return (
			"Strict determination (--require-determined): met; every selected engine has a "
			"computationally unconditional outcome and every established outcome is a "
			"determinate moral judgment. This is per-engine determination, not a consensus."
		)
	non_determinate = (
		", ".join(strict.get("non_determinate_judgment_engine_ids", [])) or "none reported"
	)
	if computational:
		return (
			"Strict determination (--require-determined): not met. Computational "
			"determination is established for every selected engine, but these outcomes "
			f"are not determinate moral judgments: {non_determinate}. An invariant "
			"non-determinate outcome is not a philosophical verdict."
		)
	ids = ", ".join(strict["undetermined_engine_ids"]) or "none reported"
	return (
		f"Strict determination (--require-determined): not met; no unconditional finite "
		f"determination for: {ids}. This is the same result used by --require-determined."
	)


def _analysis_conclusion_rows(
	document: dict[str, Any],
	records: dict[str, EngineSufficiency],
	include_quality: bool = True,
) -> list[tuple[str, str, str]]:
	rows: list[tuple[str, str, str]] = []
	for engine_document in document["engines"]:
		record = records[engine_document["id"]]
		headline, evidence, uncertainty = _engine_conclusion(
			engine_document, record, include_quality
		)
		rows.append((engine_document["name"], headline, f"{evidence} {uncertainty}"))
	return rows


def _finite_section_lines(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[str]:
	contract = record.finite_analysis.contract
	if engine_document["status"] == "supported":
		lines = [
			"Status: supported (finite domain constructed; this is not a claim that a "
			"moral verdict is supported)"
		]
	else:
		lines = [f"Status: {engine_document['status']}"]
	reads = ", ".join(binding.definition.key for binding in contract.bindings)
	lines.append(f"Declared reads: {reads or 'none'}")
	if engine_document["status"] != "supported":
		lines.append(f"Reason: {engine_document['reason']}")
		lines.append(f"Leaf: {engine_document['leaf']}")
		if engine_document["remedy"] is not None:
			lines.append(f"Remedy: {engine_document['remedy']}")
		lines.append("Scan: not run")
		lines.append(f"Finite-scope caveat: {_ANALYSIS_FINITE_CAVEAT}")
		return lines
	domain = engine_document["domain"]
	if domain is not None:
		lines.append(f"Domain strategy: {domain['strategy']}")
		lines.append(f"Domain note: {domain['note']}")
		order_sensitive = _display_names(domain["order_sensitive"])
		lines.append(f"Order-sensitive leaves: {order_sensitive}")
		if domain["sizes"] is not None:
			sizes = ", ".join(f"{leaf}={domain['sizes'][leaf]}" for leaf in domain["leaves"])
			lines.append(f"Declared sizes: {sizes or 'none'}")
		elif domain["values"] is not None:
			values = ", ".join(
				f"{leaf}={_display_value(domain['values'][leaf])}" for leaf in domain["leaves"]
			)
			lines.append(f"Declared finite values: {values or 'none'}")
	constraint = engine_document["constraint"]
	if constraint is not None:
		lines.append(f"Assessment constraint: {_display_value(constraint)}")
	lines.append(f"Determination: {_display_value(engine_document['determination'])}")
	scan = engine_document["scan"]
	if scan is None:
		lines.append("Scan: not completed")
	else:
		lines.append(f"Scan status: {scan['status']}")
		lines.append(f"Completions: {scan['total_completions']}")
		lines.append(f"Evaluations: {scan['evaluations']}")
		lines.append(f"Successful evaluations: {scan['successful']}")
		lines.append(f"Failures: {_display_counts(scan['failures'])}")
		lines.append(f"Witnessed verdicts (lower bound): {_display_names(scan['witnessed'])}")
		if scan["upper_bound"] is None:
			lines.append("Upper bound: none (an exhausted scan reports no upper bound)")
		else:
			lines.append(f"Upper bound: {_display_names(scan['upper_bound'])}")
		lines.append(f"Claim strength: {scan['claim_strength']}")
		if scan["exhausted_reason"] is not None:
			lines.append(f"Exhausted reason: {scan['exhausted_reason']}")
	lines.append(f"Finite-scope caveat: {_ANALYSIS_FINITE_CAVEAT}")
	return lines


def _verdict_section_lines(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[str]:
	if engine_document["status"] != "supported":
		lines = [
			f"No finite verdict: the analysis is {engine_document['status']}, not a verdict.",
			f"Reason: {engine_document['reason']}",
		]
		if engine_document["remedy"] is not None:
			lines.append(f"Remedy: {engine_document['remedy']}")
		if engine_document["symbolic"]:
			lines.append(
				"Symbolic evidence is reported separately and is not a finite-scan verdict."
			)
		lines.append(_ANALYSIS_NOT_VERDICT_CAVEAT)
		return lines
	determination = engine_document["determination"]
	possible = engine_document["possible_verdicts"]
	witnessed = [] if possible is None else possible["witnessed"]
	upper_bound = [] if possible is None else possible["upper_bound"]
	if determination == "unconditional" and witnessed:
		lines = [f"Determined verdict: {_verdict_gloss(record, witnessed[0])}"]
	elif determination == "conditional_on_success" and witnessed:
		lines = [
			f"Conditional-on-success verdict: {_verdict_gloss(record, witnessed[0])}",
			"Conditional-on-success determination is not unconditional determination.",
		]
	elif determination == "not_determined":
		lines = ["Determination: not_determined (not a verdict)"]
		if witnessed:
			lines.append(
				"Witnessed possible verdicts (lower bound): "
				+ "; ".join(_verdict_gloss(record, name) for name in witnessed)
			)
	elif determination == "inconsistent":
		lines = ["Determination: inconsistent (the examined domain is empty)"]
	elif determination == "unknown":
		lines = ["Determination: unknown (not a verdict)"]
	else:
		lines = [f"Determination: {_display_value(determination)} (not a verdict)"]
	if upper_bound:
		lines.append(f"Possible verdicts upper bound: {_display_names(upper_bound)}")
	lines.append(f"Implemented-rule gloss: {RULE_SCOPE_NOTE}")
	return lines


def _relevance_section_lines(engine_document: dict[str, Any]) -> list[str]:
	relevance = engine_document["relevance"]
	if relevance is None:
		return ["Relevance: not examined."]
	lines = [
		f"Complete: {str(relevance['complete']).lower()}",
		f"Evaluations: {relevance['evaluations']}",
		f"Failures: {_display_counts(relevance['failures'])}",
		f"Fixed leaves: {_display_names(relevance['fixed_leaves'])}",
		f"Unresolved leaves: {_display_names(relevance['unresolved_leaves'])}",
	]
	for item in relevance["per_leaf"]:
		line = f"Leaf {item['leaf']}: {item['status']}"
		if item["verdicts"] is not None:
			line += f"; verdicts: {_display_names(item['verdicts'])}"
		if item["failure_count"]:
			line += f"; failures: {item['failure_count']}"
		if item["detail"] is not None:
			line += f"; detail: {item['detail']}"
		if item["witness"] is not None:
			line += f"; witness: {_display_value(item['witness'])}"
		lines.append(line)
	if relevance["exhausted_reason"] is not None:
		lines.append(f"Exhausted reason: {relevance['exhausted_reason']}")
	lines.append(f"Note: {relevance['note']}")
	return lines


def _reasons_section_lines(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[str]:
	if not record.reasons_requested:
		return ["Reasons: not requested (use --reason)."]
	reason_sets = engine_document["sufficient_reasons"] or []
	lines: list[str] = []
	if not reason_sets:
		lines.append("Reason sets: none retained.")
	for index, reason_set in enumerate(reason_sets, 1):
		lines.append(
			f"Reason set {index}: establishment={reason_set['establishment']}; "
			f"target={reason_set['target']}; scope={reason_set['scope']}; "
			f"success_semantics={reason_set['success_semantics']}; "
			f"mode={reason_set['mode']}; complete={str(reason_set['complete']).lower()}"
		)
		if not reason_set["reasons"]:
			lines.append("  Reasons: none.")
		for reason_index, reason in enumerate(reason_set["reasons"], 1):
			lines.append(
				f"  Reason {reason_index}: establishment={reason['establishment']}; "
				f"constraint={_display_value(reason['constraint'])}; "
				f"scope={reason['scope']}; sufficiency={reason['sufficiency']}; "
				f"minimality={reason['minimality']}; "
				f"claim_strength={reason['claim_strength']}; "
				f"cardinality={reason['cardinality']}; "
				f"scans={reason['scans']}; "
				f"failures={_display_counts(reason['failures'])}; "
				f"hypothetical_leaves={_display_names(reason['hypothetical_leaves'])}"
			)
		if reason_set["necessary_leaves"] is not None:
			lines.append(f"  Necessary leaves: {_display_names(reason_set['necessary_leaves'])}")
		if reason_set["minimum_cardinality"] is not None:
			lines.append(f"  Minimum cardinality: {reason_set['minimum_cardinality']}")
		if reason_set["unknown_subsets"]:
			lines.append(f"  Unknown subsets: {reason_set['unknown_subsets']}")
		lines.append(
			f"  Candidate visits: {reason_set['candidate_visits']}; "
			f"cache hits: {reason_set['cache_hits']}; "
			f"cache misses: {reason_set['cache_misses']}"
		)
		if reason_set["exhausted_reason"] is not None:
			lines.append(f"  Exhausted reason: {reason_set['exhausted_reason']}")
		if reason_set["note"] is not None:
			lines.append(f"  Note: {reason_set['note']}")
	if engine_document["reason_note"] is not None:
		lines.append(f"Note: {engine_document['reason_note']}")
	return lines


def _foil_section_lines(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[str]:
	report = engine_document["foil_excluding"]
	if not record.foil_requested and report is None:
		return ["Foil: not requested."]
	if report is None:
		lines = ["Foil: unavailable for this result; no foil report was retained."]
		if engine_document["foil_note"] is not None:
			lines.append(f"Note: {engine_document['foil_note']}")
		return lines
	lines = [
		f"Foil verdict: {report['foil']}",
		f"Target verdict: {report['target']}",
		f"Foil reachability: {report['foil_reachability']}",
		f"Complete: {str(report['complete']).lower()}",
		f"Candidate visits: {report['candidate_visits']}; "
		f"cache hits: {report['cache_hits']}; cache misses: {report['cache_misses']}",
		f"Unknown subsets: {report['unknown_subsets']}",
	]
	if not report["reasons"]:
		lines.append("Foil-excluding reasons: none.")
	for index, reason in enumerate(report["reasons"], 1):
		lines.append(
			f"  Reason {index}: constraint={_display_value(reason['constraint'])}; "
			f"target_sufficiency={_display_value(reason['target_sufficiency'])}; "
			f"foil_exclusion={reason['foil_exclusion']}; "
			f"minimality={reason['minimality']}; scope={reason['scope']}; "
			f"claim_strength={reason['claim_strength']}; scans={reason['scans']}; "
			f"failures={_display_counts(reason['failures'])}"
		)
	if report["vacuous_reasons"]:
		lines.append(f"Vacuous foil reasons: {len(report['vacuous_reasons'])}")
		for index, reason in enumerate(report["vacuous_reasons"], 1):
			lines.append(
				f"  Vacuous reason {index}: constraint={_display_value(reason['constraint'])}; "
				f"foil_exclusion={reason['foil_exclusion']}"
			)
	if report["exhausted_reason"] is not None:
		lines.append(f"Exhausted reason: {report['exhausted_reason']}")
	if report["note"] is not None:
		lines.append(f"Note: {report['note']}")
	if engine_document["foil_note"] is not None:
		lines.append(f"Note: {engine_document['foil_note']}")
	return lines


def _permissive_section_lines(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[str]:
	if not record.permissive_requested:
		return ["Permissive sets: not requested."]
	results = engine_document["permissive"] or []
	if not results:
		empty_lines = ["Permissive sets: none retained."]
		if engine_document["permissive_note"] is not None:
			empty_lines.append(f"Note: {engine_document['permissive_note']}")
		return empty_lines
	lines: list[str] = []
	for result in results:
		lines.append(
			f"Leaf {result['leaf']}: complete={str(result['complete']).lower()}; "
			f"claim_strength={result['claim_strength']}; scans={result['scans']}"
		)
		for value in result["values"]:
			lines.append(
				f"  Value {_display_value(value['value'])}: status={value['status']}; "
				f"verdict={_display_value(value['verdict'])}; "
				f"verdicts={_display_names(value['verdicts'])}; "
				f"failures={_display_counts(value['failures'])}"
			)
		for name in (
			"unconditional",
			"conditional_only",
			"failure_only",
			"maximal_unconditional",
			"maximal_conditional",
		):
			if result[name] is not None:
				lines.append(f"  {name}: {_display_value(result[name])}")
		if result["exhausted_reason"] is not None:
			lines.append(f"  Exhausted reason: {result['exhausted_reason']}")
		if result["note"] is not None:
			lines.append(f"  Note: {result['note']}")
	if engine_document["permissive_note"] is not None:
		lines.append(f"Note: {engine_document['permissive_note']}")
	return lines


def _acquisition_section_lines(engine_document: dict[str, Any]) -> list[str]:
	lines = [f"Acquisition section: {engine_document['acquisition_status']}"]
	acquisition = engine_document["acquisition"]
	if acquisition is not None:
		lines.append("Model: model-free minimax acquisition; no prior or cost model.")
		lines.append(
			f"Search outcome: {acquisition['status']} "
			"(the acquisition search result, not a moral-verdict determination)"
		)
		if acquisition["outcome"] is not None:
			outcome = acquisition["outcome"]
			lines.append(f"Outcome completions: {outcome['total_completions']}")
			lines.append(f"Outcome verdicts: {_display_counts(outcome['verdict_counts'])}")
			lines.append(f"Outcome failures: {_display_counts(outcome['failure_counts'])}")
		lines.append(f"Depth: {_display_value(acquisition['depth'])}")
		lines.append(f"Conditional depth: {_display_value(acquisition['conditional_depth'])}")
		lines.append(f"First question: {_display_value(acquisition['first_question'])}")
		lines.append(f"First questions: {_display_names(acquisition['first_questions'])}")
		lines.append(
			f"States: {acquisition['states']}; "
			f"attempted: {acquisition['states_attempted']}; "
			f"bound: {acquisition['state_bound']}"
		)
		lines.append(f"Complete: {str(acquisition['complete']).lower()}")
		if acquisition["exhausted_reason"] is not None:
			lines.append(f"Exhausted reason: {acquisition['exhausted_reason']}")
		if acquisition["note"] is not None:
			lines.append(f"Note: {acquisition['note']}")
	preflight = engine_document["acquisition_preflight"]
	if preflight is not None:
		lines.append(f"Preflight required states: {preflight['required_states']}")
		lines.append(f"Preflight remaining states: {_display_value(preflight['remaining_states'])}")
		lines.append(f"Preflight note: {preflight['note']}")
	if engine_document["acquisition_note"] is not None:
		lines.append(f"Note: {engine_document['acquisition_note']}")

	expected = engine_document["expected_cost"]
	model = engine_document["expected_cost_model"]
	if expected is not None:
		lines.append("Expected cost model: explicit supplied prior and cost model.")
		if model is not None:
			lines.append(
				f"Prior implementation: {model['prior_implementation']}; "
				f"cost implementation: {model['cost_implementation']}"
			)
			lines.append(f"Model note: {model['note']}")
		lines.append(f"Expected cost status: {expected['status']}")
		if expected["outcome"] is not None:
			outcome = expected["outcome"]
			lines.append(f"Expected outcome completions: {outcome['total_completions']}")
			lines.append(f"Expected outcome verdicts: {_display_counts(outcome['verdict_counts'])}")
			lines.append(f"Expected outcome failures: {_display_counts(outcome['failure_counts'])}")
		lines.append(
			f"Conditional expected cost: {_display_value(expected['conditional_expected_cost'])}"
		)
		lines.append(
			f"Unconditional expected cost: "
			f"{_display_value(expected['unconditional_expected_cost'])}"
		)
		lines.append(
			f"Success probability: {_display_value(expected['success_probability'])}; "
			f"failure probability: {_display_value(expected['failure_probability'])}"
		)
		lines.append(
			"Probability one under model: "
			f"{_display_value(expected['probability_one_under_model'])}; "
			"unconditional over admissible completions: "
			f"{_display_value(expected['unconditional_over_admissible'])}"
		)
		lines.append(
			f"Prior total mass: {_display_value(expected['prior_total_mass'])}; "
			f"prior support size: {_display_value(expected['prior_support_size'])}"
		)
		lines.append(
			f"First question: {_display_value(expected['first_question'])}; "
			f"conditional first question: "
			f"{_display_value(expected['conditional_first_question'])}; "
			f"unconditional first question: "
			f"{_display_value(expected['unconditional_first_question'])}"
		)
		lines.append(f"Complete: {str(expected['complete']).lower()}")
		if expected["exhausted_reason"] is not None:
			lines.append(f"Exhausted reason: {expected['exhausted_reason']}")
		if expected["note"] is not None:
			lines.append(f"Note: {expected['note']}")
		lines.append(f"Probability caveat: {_ANALYSIS_PROBABILITY_CAVEAT}")
	elif model is not None:
		lines.append("Expected cost model: explicit supplied prior and cost model.")
		lines.append(
			f"Prior implementation: {model['prior_implementation']}; "
			f"cost implementation: {model['cost_implementation']}"
		)
		lines.append(f"Model note: {model['note']}")
	else:
		lines.append("Expected cost: not computed; no explicit prior and cost model were supplied.")
	preflight = engine_document["expected_cost_preflight"]
	if preflight is not None:
		lines.append(f"Expected-cost preflight required states: {preflight['required_states']}")
		lines.append(
			f"Expected-cost preflight remaining states: "
			f"{_display_value(preflight['remaining_states'])}"
		)
		lines.append(f"Expected-cost preflight note: {preflight['note']}")
	if engine_document["expected_cost_note"] is not None:
		lines.append(f"Expected-cost note: {engine_document['expected_cost_note']}")
	return lines


def _symbolic_section_lines(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[str]:
	proofs = engine_document["symbolic"] or []
	lines: list[str] = []
	if not proofs:
		lines.append("Symbolic proof: none retained.")
		if engine_document["symbolic_note"] is not None:
			lines.append(f"Note: {engine_document['symbolic_note']}")
	else:
		for index, proof in enumerate(proofs, 1):
			lines.append(
				f"Proof {index}: status={proof['status']}; target={proof['target']}; "
				f"complete={str(proof['complete']).lower()}; "
				f"claim_strength={_display_value(proof['claim_strength'])}; "
				f"evidence=symbolic proof over the audited fragment"
			)
			if proof["target"]:
				lines.append(f"  Target gloss: {_verdict_gloss(record, proof['target'])}")
			if proof["unsupported"] is not None:
				lines.append(f"  Unsupported: {proof['unsupported']}")
			if proof["remedy"] is not None:
				lines.append(f"  Remedy: {proof['remedy']}")
			if proof["possible_verdicts"] is not None:
				lines.append(f"  Possible verdicts: {_display_names(proof['possible_verdicts'])}")
			lines.append(
				f"  Observed verdicts: {_display_names(proof['observed_verdicts'])}; "
				f"failure kinds: {_display_counts(proof['failure_kinds'])}"
			)
			if proof["counterexample"] is not None:
				counterexample = proof["counterexample"]
				lines.append(
					f"  Counterexample verdict: {_display_value(counterexample['verdict'])}; "
					f"assignment: {_display_value(counterexample['assignment'])}"
				)
			if proof["failure_witness"] is not None:
				lines.append(
					f"  Failure witness: {_display_value(proof['failure_witness']['assignment'])}"
				)
			if proof["target_witness"] is not None:
				lines.append(
					f"  Target witness: {_display_value(proof['target_witness']['assignment'])}"
				)
			if proof["exhausted_reason"] is not None:
				lines.append(f"  Exhausted reason: {proof['exhausted_reason']}")
			if proof["note"] is not None:
				lines.append(f"  Note: {proof['note']}")
		lines.append(f"Symbolic scope: {_ANALYSIS_SYMBOLIC_SCOPE}")
	lines.append(_ANALYSIS_NOT_VERDICT_CAVEAT)
	return lines


def _engine_sections(
	engine_document: dict[str, Any],
	record: EngineSufficiency,
) -> list[tuple[str, list[str]]]:
	return [
		("Finite determination", _finite_section_lines(engine_document, record)),
		("Verdict", _verdict_section_lines(engine_document, record)),
		("Relevance", _relevance_section_lines(engine_document)),
		("Reasons", _reasons_section_lines(engine_document, record)),
		("Foil", _foil_section_lines(engine_document, record)),
		("Permissive", _permissive_section_lines(engine_document, record)),
		("Acquisition and expected cost", _acquisition_section_lines(engine_document)),
		("Symbolic proof", _symbolic_section_lines(engine_document, record)),
	]


def _profile_section_lines(document: dict[str, Any]) -> list[str]:
	profile = document["profile"]
	lines: list[str] = []
	if profile is None:
		lines.append("Profile: not available (one engine selected, or not examined).")
	else:
		lines.append(f"Status: {profile['status']}")
		lines.append(f"Engines: {_display_names(profile['engines'])}")
		lines.append(f"Evidence source: {_display_value(profile['evidence_source'])}")
		lines.append(f"Vectors complete: {str(profile['vectors_complete']).lower()}")
		lines.append(f"Claim strength: {_display_value(profile['claim_strength'])}")
		common_domain = profile["common_domain"]
		if common_domain is not None:
			lines.append(f"Common domain leaves: {_display_names(common_domain['leaves'])}")
			if common_domain["sizes"] is not None:
				sizes = ", ".join(
					f"{leaf}={common_domain['sizes'][leaf]}" for leaf in common_domain["leaves"]
				)
				lines.append(f"Common domain sizes: {sizes or 'none'}")
		if profile["successful_witnesses"]:
			for index, witness in enumerate(profile["successful_witnesses"], 1):
				vector = ", ".join(
					f"{engine_id}={verdict}" for engine_id, verdict in witness["vector"]
				)
				lines.append(f"Successful vector {index}: {vector}")
		else:
			lines.append("Successful vectors: none.")
		lines.append(
			f"Distinct successful vectors: {len(profile['derived']['distinct_successful_vectors'])}"
		)
		lines.append(f"Failure components: {_display_names(profile['failure_components'])}")
		lines.append(
			"Unsupported components: "
			+ (
				_display_counts(profile["unsupported_components"])
				if profile["unsupported_components"]
				else "none"
			)
		)
		lines.append(
			"Inconsistent components: "
			+ (
				_display_counts(profile["inconsistent_components"])
				if profile["inconsistent_components"]
				else "none"
			)
		)
		lines.append(f"Exhausted: {str(profile['exhausted']).lower()}")
		if profile["exhausted_reason"] is not None:
			lines.append(f"Exhausted reason: {profile['exhausted_reason']}")
		lines.append(f"Note: {profile['note']}")
	lines.append(_ANALYSIS_PROFILE_CAVEAT)
	return lines


def _budget_section_lines(document: dict[str, Any]) -> list[str]:
	budget = document["budget"]
	caps = ", ".join(f"{name}={_display_value(budget['caps'][name])}" for name in budget["caps"])
	lines = [
		f"Caps: {caps}",
		f"Usage: {_display_counts(budget['usage'])}",
		f"Terminated: {str(budget['terminated']).lower()}; "
		f"kind: {_display_value(budget['termination_kind'])}; "
		f"reason: {_display_value(budget['termination_reason'])}",
		_ANALYSIS_BUDGET_CAVEAT,
	]
	return lines


def render_analyze(
	analysis: SufficiencyAnalysis,
	document: dict[str, Any],
	output_format: str,
	detail: str = "summary",
	presentation: Optional[Presentation] = None,
	requested_reasons: Optional[bool] = None,
	requested_foil: Optional[bool] = None,
) -> str:
	"""Render one sufficiency analysis as text, Markdown, or the full JSON document.

	Summary leads with the conclusions, finite scope, judgment status, strict
	gate, and completion state, then points to the evidence sections. When the
	caller requested reasons or a foil, the summary also shows the principal
	retained result of that request. Standard and verbose present the retained
	evidence in order. Text and Markdown never run a scan, classify a value,
	search for a reason, or infer a verdict that the analysis did not establish.
	"""
	if output_format == "json":
		return render_json(document)
	context = _DEFAULT_PRESENTATION if presentation is None else presentation
	normalized = _normalized_detail(detail)
	records = {record.engine_id: record for record in analysis.engines}
	show_reasons = (
		any(record.reasons_requested for record in records.values())
		if requested_reasons is None
		else requested_reasons
	)
	show_foil = (
		any(record.foil_requested for record in records.values())
		if requested_foil is None
		else requested_foil
	)
	if output_format == "markdown":
		return _render_analyze_markdown(
			document,
			records,
			normalized,
			show_reasons,
			show_foil,
		)
	return _render_analyze_text(
		document,
		records,
		normalized,
		context,
		show_reasons,
		show_foil,
	)


def _budget_conclusion_line(document: dict[str, Any]) -> Optional[str]:
	budget = document["budget"]
	if not budget["terminated"]:
		return None
	pool = budget["termination_reason"]
	cap = budget["caps"].get(pool)
	if isinstance(cap, int):
		suggested = max(cap * 2, cap + 10)
		action = f" Raise it, for example: --budget {pool}={suggested}."
	else:
		action = f" Raise it with --budget {pool}=VALUE."
	return (
		"Analysis incomplete: the shared budget terminated at "
		f"{_display_value(pool)} "
		f"({_display_value(budget['termination_kind'])}); later expensive sections were "
		f"not attempted.{action}"
	)


def _render_analyze_text(
	document: dict[str, Any],
	records: dict[str, EngineSufficiency],
	detail: str,
	context: Presentation,
	show_reasons: bool,
	show_foil: bool,
) -> str:
	header_lines = _analysis_header_lines_from_document(document, detail)
	lines: list[str] = []
	for header_line in header_lines:
		lines.extend(context.wrap(header_line))
	lines.append("")
	lines.append(context.heading("Conclusion"))
	budget_line = _budget_conclusion_line(document)
	if budget_line is not None:
		lines.append(f"  {budget_line}")
	for engine_document in document["engines"]:
		record = records[engine_document["id"]]
		headline, evidence, uncertainty = _engine_conclusion(
			engine_document, record, include_quality=detail != "summary"
		)
		lines.extend(context.wrap(f"  {headline}", subsequent="    "))
		lines.extend(context.wrap(f"    {evidence}", subsequent="      "))
		lines.extend(context.wrap(f"    {uncertainty}", subsequent="      "))
	if not document["engines"]:
		lines.append("  No engine was examined before termination.")
	profile_line = _profile_conclusion(document["profile"])
	if profile_line is not None:
		lines.extend(context.wrap(f"  {profile_line}", subsequent="    "))
	if detail == "summary":
		lines.extend(
			_requested_operation_summary_text(
				document,
				context,
				show_reasons,
				show_foil,
			)
		)
	lines.extend(context.wrap(f"  {_strict_determination_line(document)}", subsequent="    "))
	lines.append("")
	lines.append(
		f"  Completion: {'terminated' if document['budget']['terminated'] else 'complete'}."
	)
	lines.extend(
		context.wrap(
			"Budget usage: " + _display_counts(document["budget"]["usage"]) + ".",
			initial="  ",
			subsequent="    ",
		)
	)
	if detail == "summary":
		lines.append("")
		lines.append("Evidence detail: --detail standard")
		lines.extend(context.wrap(_ANALYSIS_FINITE_CAVEAT))
		return "\n".join(lines).rstrip() + "\n"
	for engine_document in document["engines"]:
		record = records[engine_document["id"]]
		lines.append("")
		lines.append(
			context.heading(f"Engine: {engine_document['name']} ({engine_document['id']})")
		)
		for title, section_lines in _engine_sections(engine_document, record):
			lines.append("")
			lines.append(f"  {title}")
			for line in section_lines:
				lines.extend(context.wrap(f"    {line}", subsequent="      "))
	if not document["engines"]:
		lines.append("")
		lines.append("Engines: none examined before termination.")
	lines.append("")
	lines.append(context.heading("Profile"))
	for line in _profile_section_lines(document):
		lines.extend(context.wrap(f"  {line}", subsequent="    "))
	lines.append("")
	lines.append(context.heading("Budget"))
	for line in _budget_section_lines(document):
		lines.extend(context.wrap(f"  {line}", subsequent="    "))
	lines.append("")
	lines.append(context.heading("Notes"))
	for note in document["notes"]:
		lines.extend(context.wrap(f"  - {note}", subsequent="    "))
	if detail == "verbose":
		lines.append("")
		lines.append(context.heading("Diagnostics"))
		lines.append(f"  Engine revision: {document['engine']['revision']}")
		lines.append(f"  Analysis revision: {document['analysis']['revision']}")
	return "\n".join(lines).rstrip() + "\n"


def _render_analyze_markdown(
	document: dict[str, Any],
	records: dict[str, EngineSufficiency],
	detail: str,
	show_reasons: bool,
	show_foil: bool,
) -> str:
	header = _analysis_header_lines_from_document(document, detail)
	lines = [f"## {header[0]}", ""]
	lines.extend(f"- {line}" for line in header[1:])
	lines.append("")
	lines.append("### Conclusion")
	lines.append("")
	budget_line = _budget_conclusion_line(document)
	if budget_line is not None:
		lines.append(f"- {budget_line}")
	rows = _analysis_conclusion_rows(document, records, include_quality=detail != "summary")
	if rows:
		table_rows = [
			(name, headline.removeprefix(f"{name}: "), uncertainty)
			for name, headline, uncertainty in rows
		]
		table = _markdown_table(
			("Engine", "Determination, judgment, and result", "Evidence and remaining uncertainty"),
			table_rows,
		)
		lines.extend(table.splitlines())
	else:
		lines.append("- No engine was examined before termination.")
	profile_line = _profile_conclusion(document["profile"])
	if profile_line is not None:
		lines.append("")
		lines.append(f"- {profile_line}")
	if detail == "summary":
		requested = _requested_operation_summary_markdown(
			document,
			show_reasons,
			show_foil,
		)
		if requested:
			lines.append("")
			lines.extend(requested)
	lines.append("")
	lines.append(f"**{_strict_determination_line(document)}**")
	if detail == "summary":
		lines.extend(
			[
				"",
				f"- Completion: {'terminated' if document['budget']['terminated'] else 'complete'}.",
				f"- Budget usage: {_display_counts(document['budget']['usage'])}.",
				"",
				f"{_ANALYSIS_FINITE_CAVEAT}",
				"",
			]
		)
		return "\n".join(lines).rstrip() + "\n"
	for engine_document in document["engines"]:
		record = records[engine_document["id"]]
		lines.append("")
		lines.append(f"### Engine: {engine_document['name']} (`{engine_document['id']}`)")
		for title, section_lines in _engine_sections(engine_document, record):
			lines.append("")
			lines.append(f"#### {title}")
			lines.append("")
			lines.extend(f"- {line}" for line in section_lines)
	if not document["engines"]:
		lines.append("")
		lines.append("### Engines")
		lines.append("")
		lines.append("- None examined before termination.")
	lines.append("")
	lines.append("### Profile")
	lines.append("")
	lines.extend(f"- {line}" for line in _profile_section_lines(document))
	lines.append("")
	lines.append("### Budget")
	lines.append("")
	lines.extend(f"- {line}" for line in _budget_section_lines(document))
	lines.append("")
	lines.append("### Notes")
	lines.append("")
	lines.extend(f"- {note}" for note in document["notes"])
	if detail == "verbose":
		lines.extend(
			[
				"",
				"### Diagnostics",
				"",
				f"- Engine revision: `{document['engine']['revision']}`",
				f"- Analysis revision: `{document['analysis']['revision']}`",
			]
		)
	return "\n".join(lines).rstrip() + "\n"


def _analysis_header_lines_from_document(
	document: dict[str, Any],
	detail: str = "standard",
) -> list[str]:
	"""Build header lines from the versioned document.

	Summary omits the 64-character revisions; verbose keeps them because they
	identify the exact sources of the analysis.
	"""
	selection = document["selection"]["engines"]
	selected = ", ".join(f"{item['name']} ({item['id']})" for item in selection)
	budget = document["budget"]
	termination = "none"
	if budget["terminated"]:
		termination = (
			f"{_display_value(budget['termination_kind'])} "
			f"({_display_value(budget['termination_reason'])})"
		)
	lines = [
		f"Moral sufficiency analysis: {document['action']}",
		f"Case: {document['case']['name']}",
		f"Document: {document['document']} (schema version {document['schema_version']})",
		f"Selected engines: {selected or 'none'}",
		f"Engine version: {document['engine']['version']}",
		f"Termination: {termination}",
	]
	if detail == "verbose":
		lines.insert(4, f"Engine revision: {document['engine']['revision']}")
		lines.insert(5, f"Analysis revision: {document['analysis']['revision']}")
	return lines


KEYED_UNDETERMINED_NOTE = (
	"Undetermined is not a neutral verdict: it records that the engine's required "
	"premises are missing, constrained, or inapplicable. No verdict is invented "
	"for that engine."
)
KEYED_SWEEP_SCOPE_NOTE = (
	"Stability is observed only across the tested values. An untested value may "
	"produce a different outcome. A transition is an observed difference between "
	"two consecutive tested values, not a causal claim."
)
KEYED_SWEEP_VALUE_NOTE = (
	"Only exact integer, boolean, and enum premises are swept. No value is invented "
	"for a list, mapping, or text premise."
)


def _keyed_display(value: Any) -> str:
	"""Render one JSON-ready keyed value compactly."""
	if isinstance(value, str):
		return value
	return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _presented_keyed_verdict(value: Any) -> str:
	"""Render a verdict member name for a human without changing the document."""
	return str(value).replace("_", " ").title()


def _judgment_status_label(value: Any) -> str:
	"""Render a machine judgment status with spaces."""
	return str(value).replace("_", " ")


def _short_judgment_status_label(value: Any) -> str:
	"""Render a compact judgment status for a one-line case summary."""
	if str(value) == "insufficient_information":
		return "insufficient info"
	return _judgment_status_label(value)


def _document_has_partial_basis(value: Any) -> bool:
	"""Return whether a keyed document carries an authoritative partial basis."""
	if isinstance(value, dict):
		if value.get("partial_basis") is True:
			return True
		return any(_document_has_partial_basis(item) for item in value.values())
	if isinstance(value, (list, tuple)):
		return any(_document_has_partial_basis(item) for item in value)
	return False


def _keyed_verdict_text(verdict: dict[str, Any]) -> str:
	"""Render one determined or undetermined keyed verdict entry.

	A determined engine can still report a non-determinate judgment. That is
	shown explicitly rather than being flattened into a verdict or called
	undetermined execution. An authoritative partial basis is named on the
	verdict itself; it is never inferred here.
	"""
	if verdict.get("status") == "determined":
		value = _presented_keyed_verdict(verdict.get("value"))
		status = verdict.get("judgment_status", "determinate")
		basis = " [partial basis]" if verdict.get("partial_basis") else ""
		if status == "determinate":
			return value + basis
		return f"{value} [{_judgment_status_label(status)}]{basis}"
	outcome = verdict.get("outcome")
	if outcome == "inapplicable":
		return "no verdict (declared inapplicable)"
	if outcome == "constrained":
		return "no verdict (constrained)"
	if verdict.get("judgment_status") == "inapplicable":
		return "no verdict (declared inapplicable)"
	return "no verdict (not supplied)"


def _keyed_verdict_detail_text(verdict: dict[str, Any]) -> str:
	"""Render one verdict with its core projection when it is determinate."""
	if verdict.get("status") == "determined" and verdict.get("judgment_status") == "determinate":
		value = _presented_keyed_verdict(verdict.get("value"))
		basis = " [partial basis]" if verdict.get("partial_basis") else ""
		core = verdict.get("core")
		return f"{value} [{core}]{basis}" if core else value + basis
	return _keyed_verdict_text(verdict)


def _keyed_judgment_summary(verdicts: dict[str, dict[str, Any]]) -> str:
	"""Return compact determinate/non-determinate/no-verdict counts."""
	determinate = 0
	non_determinate: dict[str, int] = {}
	no_verdict = 0
	for verdict in verdicts.values():
		if verdict.get("status") != "determined":
			no_verdict += 1
			continue
		status = verdict.get("judgment_status", "determinate")
		if status == "determinate":
			determinate += 1
		else:
			non_determinate[status] = non_determinate.get(status, 0) + 1
	parts = [f"{determinate} determinate"]
	for status, count in non_determinate.items():
		parts.append(f"{count} {_short_judgment_status_label(status)}")
	parts.append(f"{no_verdict} no verdict")
	return ", ".join(parts)


def _keyed_case_status_line(side: str, document: dict[str, Any]) -> str:
	"""Render one comparison side's identity and judgment counts."""
	case = document["cases"][side]
	return (
		f"{side.capitalize()}: {case['case']['label']} - "
		f"{_keyed_judgment_summary(case['verdicts'])}"
	)


def _keyed_row_changed(row: dict[str, Any]) -> bool:
	"""Return whether a comparison row reports an outcome difference."""
	if row.get("status_changed"):
		return True
	return bool(row.get("value_changed") or row.get("core_changed"))


def _keyed_comparison_change(row: dict[str, Any]) -> str:
	"""Describe one comparison row without claiming an absent verdict."""
	if not row.get("comparable"):
		if row.get("status_changed"):
			return "status changed"
		return "not comparable"
	changes: list[str] = []
	changes.append("verdict changed" if row.get("value_changed") else "verdict unchanged")
	if row.get("core_changed"):
		changes.append("core projection changed")
	return "; ".join(changes)


def _keyed_comparison_has_visible_partial_basis(
	document: dict[str, Any],
	changed_only: bool,
) -> bool:
	"""Return whether a displayed comparison row reports a partial basis."""
	for row in document["verdicts"]:
		if changed_only and not _keyed_row_changed(row):
			continue
		for side in ("left", "right"):
			verdict = row[side]
			if verdict.get("partial_basis"):
				return True
	return False


def _keyed_premise_difference_text(entry: dict[str, Any]) -> str:
	"""Render one keyed premise difference."""
	key = entry["key"]
	operation = entry["op"]
	if operation == "added":
		return f"{key}: added {_keyed_display(entry['right'])} (unknown on the left)"
	if operation == "removed":
		return f"{key}: removed {_keyed_display(entry['left'])} (unknown on the right)"
	return (
		f"{key}: changed from {_keyed_display(entry['left'])} to {_keyed_display(entry['right'])}"
	)


def _keyed_comparison_rows(document: dict[str, Any]) -> list[tuple[str, ...]]:
	"""Return one table row per engine for a keyed comparison."""
	return [
		(
			row["engine"],
			_keyed_verdict_detail_text(row["left"]),
			_keyed_verdict_detail_text(row["right"]),
			_keyed_comparison_change(row),
		)
		for row in document["verdicts"]
	]


def _keyed_difference_rows(document: dict[str, Any]) -> list[tuple[str, ...]]:
	"""Return only the rows that report an outcome or status difference."""
	rows: list[tuple[str, ...]] = []
	for row in document["verdicts"]:
		if not _keyed_row_changed(row):
			continue
		rows.append(
			(
				row["engine"],
				_keyed_verdict_detail_text(row["left"]),
				_keyed_verdict_detail_text(row["right"]),
				_keyed_comparison_change(row),
			)
		)
	return rows


def _keyed_engine_version_line(document: dict[str, Any], include_revision: bool = True) -> str:
	"""Render the engine identification line for a keyed document."""
	engine = document.get("engine", {})
	if not include_revision:
		return (
			f"Engine version: {engine.get('version')}; built-in sources only, "
			"not an authentication signature."
		)
	return (
		f"Engine version: {engine.get('version')}; revision: {engine.get('revision')}; "
		"built-in sources only, not an authentication signature."
	)


def _render_keyed_compare_text(
	document: dict[str, Any],
	detail: str,
	context: Presentation,
) -> str:
	"""Render a keyed comparison as plain text."""
	summary = document.get("summary", {})
	differences = document.get("premise_diff", [])
	difference_rows = _keyed_difference_rows(document)
	lines = context.heading_lines(
		f"Comparison: {document['cases']['left']['case']['label']} vs "
		f"{document['cases']['right']['case']['label']}"
	)
	lines.extend(context.wrap(_keyed_case_status_line("left", document), subsequent="       "))
	lines.extend(context.wrap(_keyed_case_status_line("right", document), subsequent="        "))
	same_case = (
		document["cases"]["left"]["case"]["label"] == document["cases"]["right"]["case"]["label"]
		and document["cases"]["left"]["case"]["action"]
		== document["cases"]["right"]["case"]["action"]
		and not differences
	)
	if same_case and not difference_rows:
		lines.append("")
		lines.append("No differences found: both sides are the same case and evaluation.")
	elif not difference_rows and not differences:
		lines.append("")
		lines.append("No differences found in the evaluated outcomes or premises.")
	else:
		lines.extend(["", context.heading(f"Outcome differences ({len(difference_rows)}):")])
		if difference_rows:
			for row in difference_rows:
				lines.extend(
					context.wrap(
						f"  {row[0]}: {row[1]} -> {row[2]} ({row[3]})",
						subsequent="    ",
					)
				)
		else:
			lines.append("  None.")
		if summary.get("unchanged"):
			lines.append(f"Unchanged determinate verdicts: {summary['unchanged']}.")
		if differences:
			lines.append(
				f"Premise differences: {len(differences)} (use --detail standard to list them)."
			)
	if _keyed_comparison_has_visible_partial_basis(document, detail == "summary"):
		lines.append("")
		lines.extend(context.wrap(PARTIAL_BASIS_NOTE))
	if detail == "standard" or detail == "verbose":
		lines.extend(["", context.heading("All engines:")])
		rows = _keyed_comparison_rows(document)
		if rows:
			lines.extend(context.table(("Engine", "Left", "Right", "Comparison"), rows))
		lines.extend(["", context.heading(f"Premise differences ({len(differences)}):")])
		if differences:
			for entry in differences:
				lines.extend(
					context.wrap(
						f"  {_keyed_premise_difference_text(entry)}",
						subsequent="    ",
					)
				)
		else:
			lines.append("  None.")
	if detail == "verbose":
		for side in ("left", "right"):
			notes = document.get("consistency", {}).get(side, [])
			if notes:
				lines.extend(["", context.heading(f"Consistency notes ({side}):")])
				for note in notes:
					lines.extend(context.wrap(f"  - {note}", subsequent="    "))
	lines.append("")
	lines.extend(context.wrap(KEYED_UNDETERMINED_NOTE))
	lines.append("")
	lines.extend(
		context.wrap(
			"GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a "
			"replacement verdict."
		)
	)
	if detail == "summary":
		lines.append("Full engine table and premise differences: --detail standard")
	lines.append(_keyed_engine_version_line(document, include_revision=detail == "verbose"))
	return "\n".join(lines).rstrip() + "\n"


def _render_keyed_compare_markdown(document: dict[str, Any], detail: str) -> str:
	"""Render a keyed comparison as Markdown."""
	summary = document.get("summary", {})
	differences = document.get("premise_diff", [])
	difference_rows = _keyed_difference_rows(document)
	lines = [
		f"## Comparison: {document['cases']['left']['case']['label']} vs "
		f"{document['cases']['right']['case']['label']}",
		"",
		_keyed_case_status_line("left", document),
		"",
		_keyed_case_status_line("right", document),
		"",
	]
	same_case = (
		document["cases"]["left"]["case"]["label"] == document["cases"]["right"]["case"]["label"]
		and document["cases"]["left"]["case"]["action"]
		== document["cases"]["right"]["case"]["action"]
		and not differences
	)
	if same_case and not difference_rows:
		lines.extend(["**No differences found: both sides are the same case and evaluation.**", ""])
	elif not difference_rows and not differences:
		lines.extend(["**No differences found in the evaluated outcomes or premises.**", ""])
	else:
		lines.extend(["### Outcome differences", ""])
		if difference_rows:
			lines.append(
				_markdown_table(("Engine", "Left", "Right", "Comparison"), difference_rows).rstrip()
			)
		else:
			lines.append("None.")
		lines.append("")
		if summary.get("unchanged"):
			lines.append(f"- Unchanged determinate verdicts: {summary['unchanged']}")
		if differences:
			lines.append(f"- Premise differences: {len(differences)}")
		lines.append("")
	if detail != "summary":
		lines.extend(["### All engines", ""])
		lines.append(
			_markdown_table(
				("Engine", "Left", "Right", "Comparison"),
				_keyed_comparison_rows(document),
			).rstrip()
		)
		lines.extend(["", "### Premise differences", ""])
		if differences:
			lines.extend(f"- {_keyed_premise_difference_text(entry)}" for entry in differences)
		else:
			lines.append("None.")
		lines.append("")
	if detail == "verbose":
		for side in ("left", "right"):
			notes = document.get("consistency", {}).get(side, [])
			lines.extend([f"### Consistency notes: {side}", ""])
			if notes:
				lines.extend(f"- {note}" for note in notes)
			else:
				lines.append("None.")
			lines.append("")
	if _keyed_comparison_has_visible_partial_basis(document, detail == "summary"):
		lines.extend([f"> {PARTIAL_BASIS_NOTE}", ""])
	lines.extend(
		[
			f"> {KEYED_UNDETERMINED_NOTE}",
			"",
			"> GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a "
			"replacement verdict.",
			"",
		]
	)
	lines.append(f"_{_keyed_engine_version_line(document, include_revision=detail == 'verbose')}_")
	return "\n".join(lines).rstrip() + "\n"


def _keyed_sweep_transition_text(entry: dict[str, Any]) -> str:
	"""Describe one keyed sweep transition without inventing an outcome."""
	changes: list[str] = []
	if entry.get("value_changed"):
		changes.append("verdict changed")
	if entry.get("judgment_status_changed"):
		changes.append("judgment status changed")
	if entry.get("execution_status_changed"):
		changes.append("execution status changed")
	if entry.get("core_changed"):
		changes.append("core projection changed")
	return ", ".join(changes) if changes else "changed"


def _keyed_transition_outcome_text(
	reported_verdict: Optional[str],
	judgment_status: str,
	status: str,
	core: Optional[str],
) -> str:
	"""Render one side of a sweep transition with its judgment status."""
	if reported_verdict is None:
		return "no verdict"
	if judgment_status == "determinate":
		value = _presented_keyed_verdict(reported_verdict)
		return f"{value} [{core}]" if core else value
	return (
		f"{_presented_keyed_verdict(reported_verdict)} [{_judgment_status_label(judgment_status)}]"
	)


def _keyed_sweep_transition_rows(document: dict[str, Any]) -> list[tuple[str, ...]]:
	"""Return one table row per keyed sweep transition."""
	rows: list[tuple[str, ...]] = []
	for entry in document["transitions"]:
		from_outcome = _keyed_transition_outcome_text(
			entry.get("from_reported_verdict"),
			entry.get("from_judgment_status", "undetermined"),
			entry.get("from_status", "undetermined"),
			entry.get("from_core"),
		)
		to_outcome = _keyed_transition_outcome_text(
			entry.get("to_reported_verdict"),
			entry.get("to_judgment_status", "undetermined"),
			entry.get("to_status", "undetermined"),
			entry.get("to_core"),
		)
		rows.append(
			(
				entry["engine"],
				f"{_keyed_display(entry['from_value'])} -> {from_outcome}",
				f"{_keyed_display(entry['to_value'])} -> {to_outcome}",
				_keyed_sweep_transition_text(entry),
			)
		)
	return rows


def _stable_run_outcome_text(entry: dict[str, Any]) -> str:
	"""Render one stable run's observed outcome without projecting a non-verdict."""
	if entry.get("judgment_determinate"):
		core = entry.get("core")
		value = _presented_keyed_verdict(entry["reported_verdict"])
		return f"{value} [{core}]" if core else value
	if entry.get("status") == "determined":
		return (
			f"{_presented_keyed_verdict(entry.get('reported_verdict'))} "
			f"[{_judgment_status_label(entry.get('judgment_status', 'undetermined'))}]"
		)
	outcome = entry.get("outcome")
	if outcome == "inapplicable":
		return "no verdict (declared inapplicable)"
	if outcome == "constrained":
		return "no verdict (constrained)"
	return "no verdict (not supplied)"


def _keyed_sweep_stable_rows(document: dict[str, Any]) -> list[tuple[str, ...]]:
	"""Return one table row per keyed sweep stable run."""
	rows: list[tuple[str, ...]] = []
	for entry in document["stable_runs"]:
		rows.append(
			(
				entry["engine"],
				f"{_keyed_display(entry['start_value'])} .. {_keyed_display(entry['end_value'])}",
				str(entry["count"]),
				_stable_run_outcome_text(entry),
			)
		)
	return rows


def _keyed_sweep_point_lines(point: dict[str, Any]) -> list[str]:
	"""Render one keyed sweep point's per-engine statuses."""
	lines = [f"  [{_keyed_display(point['value'])}] case status: {point['status']}"]
	for engine_name, verdict in point["verdicts"].items():
		lines.append(f"      {engine_name}: {_keyed_verdict_detail_text(verdict)}")
	return lines


def _keyed_sweep_point_markdown(point: dict[str, Any], index: int) -> list[str]:
	"""Render one keyed sweep point as a Markdown table."""
	rows = [
		(
			engine_name,
			verdict.get("status", "unknown"),
			_keyed_verdict_detail_text(verdict),
		)
		for engine_name, verdict in point["verdicts"].items()
	]
	return [
		f"### Point {index}: {_keyed_display(point['value'])}",
		"",
		f"Case status: **{point['status']}**",
		"",
		_markdown_table(("Engine", "Status", "Verdict or unresolved outcome"), rows).rstrip(),
		"",
	]


def _plural(count: int, singular: str, plural: str) -> str:
	"""Return a correctly pluralized noun."""
	return singular if count == 1 else plural


def _keyed_sweep_summary_text(document: dict[str, Any]) -> str:
	"""Return the keyed sweep summary sentence, separating stability kinds."""
	summary = document["summary"]
	return (
		f"{summary['evaluations']} evaluations across {summary['engines']} "
		f"{_plural(summary['engines'], 'engine', 'engines')}; "
		f"{summary['value_transitions']} verdict "
		f"{_plural(summary['value_transitions'], 'transition', 'transitions')}; "
		f"{summary['judgment_status_transitions']} judgment-status "
		f"{_plural(summary['judgment_status_transitions'], 'transition', 'transitions')}; "
		f"{summary['execution_status_transitions']} execution-status "
		f"{_plural(summary['execution_status_transitions'], 'change', 'changes')}; "
		f"{summary['stable_determinate_engines']} stable on a determinate verdict; "
		f"{summary['stable_non_determinate_engines']} stable on a non-determinate outcome; "
		f"{summary['stable_undetermined_engines']} stable without a verdict."
	)


def _stable_run_groups(
	document: dict[str, Any],
	include_all: bool = False,
) -> list[tuple[str, list[dict[str, Any]]]]:
	"""Group stable runs by their observed kind for the summary.

	By default only engines with no transition are shown, because a run of one
	tested value is not stability across the tested domain. The full stable-run
	table remains available at standard and verbose detail.
	"""
	groups: list[tuple[str, list[dict[str, Any]]]] = [
		("Stable determinate verdicts", []),
		("Stable non-determinate outcomes", []),
		("Stable outcomes without a verdict", []),
	]
	transition_engines = {entry["engine"] for entry in document["transitions"]}
	for entry in document["stable_runs"]:
		if not include_all and entry["engine"] in transition_engines:
			continue
		if entry.get("judgment_determinate"):
			groups[0][1].append(entry)
		elif entry.get("status") == "determined":
			groups[1][1].append(entry)
		else:
			groups[2][1].append(entry)
	return groups


def _render_keyed_sweep_text(
	document: dict[str, Any],
	detail: str,
	context: Presentation,
) -> str:
	"""Render a keyed sweep as plain text.

	Summary is built from the observed stable runs. A stable non-determinate
	outcome is never described as a stable verdict, and judgment-status changes
	are listed separately from verdict transitions.
	"""
	swept = document["swept"]
	case = document["case"]
	base_value = "unknown" if swept["base_value"] is None else _keyed_display(swept["base_value"])
	lines = context.heading_lines(f"Sweep: {case['name']}")
	lines.extend(
		context.wrap(
			f"{swept['key']} ({swept['kind']}); base value: {base_value} "
			f"(assessed: {'yes' if swept['base_assessed'] else 'no'})",
			initial="Premise: ",
			subsequent="         ",
		)
	)
	lines.extend(
		context.wrap(
			f"{document['summary']['evaluations']} (tested values only; exact scalar "
			"or enum premises only)",
			initial="Tested values: ",
			subsequent="               ",
		)
	)
	lines.append("")
	groups = _stable_run_groups(document)
	for title, entries in groups:
		if not entries:
			continue
		lines.append(context.heading(f"{title} ({len(entries)}):"))
		for entry in entries:
			values = (
				f"{_keyed_display(entry['start_value'])} .. {_keyed_display(entry['end_value'])}"
			)
			lines.extend(
				context.wrap(
					f"  {entry['engine']}: {_stable_run_outcome_text(entry)} "
					f"across {entry['count']} tested value(s) ({values})",
					subsequent="    ",
				)
			)
		lines.append("")
	transition_rows = _keyed_sweep_transition_rows(document)
	if transition_rows:
		lines.append(context.heading(f"Transitions ({len(transition_rows)}):"))
		for entry in document["transitions"]:
			from_outcome = _keyed_transition_outcome_text(
				entry.get("from_reported_verdict"),
				entry.get("from_judgment_status", "undetermined"),
				entry.get("from_status", "undetermined"),
				entry.get("from_core"),
			)
			to_outcome = _keyed_transition_outcome_text(
				entry.get("to_reported_verdict"),
				entry.get("to_judgment_status", "undetermined"),
				entry.get("to_status", "undetermined"),
				entry.get("to_core"),
			)
			lines.extend(
				context.wrap(
					f"  {entry['engine']}: {from_outcome} -> {to_outcome} at "
					f"{_keyed_display(entry['from_value'])} -> "
					f"{_keyed_display(entry['to_value'])} "
					f"({_keyed_sweep_transition_text(entry)})",
					subsequent="    ",
				)
			)
	else:
		lines.append("Transitions: none.")
	if detail != "summary" and transition_rows:
		lines.extend(["", context.heading("Transition detail:")])
		lines.extend(context.table(("Engine", "From", "To", "Change"), transition_rows))
	if detail == "verbose":
		lines.extend(["", context.heading("All tested points:")])
		for point in document["points"]:
			lines.extend(_keyed_sweep_point_lines(point))
		if _document_has_partial_basis(document):
			lines.append("")
			lines.extend(context.wrap(PARTIAL_BASIS_NOTE))
		lines.extend(["", context.heading("Stable-run detail:")])
		stable_rows = _keyed_sweep_stable_rows(document)
		if stable_rows:
			lines.extend(
				context.table(("Engine", "Tested values", "Count", "Outcome"), stable_rows)
			)
		else:
			lines.append("  (none)")
	lines.append("")
	lines.extend(context.wrap(f"Summary: {_keyed_sweep_summary_text(document)}"))
	lines.append("")
	lines.extend(context.wrap(KEYED_SWEEP_SCOPE_NOTE))
	lines.extend(context.wrap(KEYED_SWEEP_VALUE_NOTE))
	lines.extend(
		context.wrap(
			"GOOD/BAD/NEUTRAL is a lossy comparison projection, not a replacement verdict."
		)
	)
	if detail == "summary":
		lines.append("Transition detail and stable runs: --detail standard")
	if detail == "verbose" and document.get("consistency"):
		lines.append("Consistency notes:")
		lines.extend(f"  - {note}" for note in document["consistency"])
	lines.append(_keyed_engine_version_line(document, include_revision=detail == "verbose"))
	return "\n".join(lines).rstrip() + "\n"


def _render_keyed_sweep_markdown(document: dict[str, Any], detail: str) -> str:
	"""Render a keyed sweep as Markdown."""
	swept = document["swept"]
	case = document["case"]
	base_value = "unknown" if swept["base_value"] is None else _keyed_display(swept["base_value"])
	lines = [
		f"## Sweep: {case['name']}",
		"",
		f"- **Premise:** `{swept['key']}` ({swept['kind']})",
		f"- **Base value:** {base_value} (assessed: {'yes' if swept['base_assessed'] else 'no'})",
		f"- **Tested values:** {document['summary']['evaluations']}",
		f"- **Summary:** {_keyed_sweep_summary_text(document)}",
		"",
	]
	for title, entries in _stable_run_groups(document):
		if not entries:
			continue
		lines.extend([f"### {title}", ""])
		for entry in entries:
			values = (
				f"{_keyed_display(entry['start_value'])} .. {_keyed_display(entry['end_value'])}"
			)
			lines.append(
				f"- **{entry['engine']}:** {_stable_run_outcome_text(entry)} "
				f"across {entry['count']} tested value(s) ({values})"
			)
		lines.append("")
	lines.extend(["### Transitions", ""])
	transition_rows = _keyed_sweep_transition_rows(document)
	if transition_rows:
		lines.append(_markdown_table(("Engine", "From", "To", "Change"), transition_rows).rstrip())
	else:
		lines.append("None.")
	lines.append("")
	if detail == "verbose":
		for index, point in enumerate(document["points"]):
			lines.extend(_keyed_sweep_point_markdown(point, index))
		if _document_has_partial_basis(document):
			lines.extend([f"> {PARTIAL_BASIS_NOTE}", ""])
		lines.extend(["### Stable runs", ""])
		stable_rows = _keyed_sweep_stable_rows(document)
		if stable_rows:
			lines.append(
				_markdown_table(
					("Engine", "Tested values", "Count", "Outcome"), stable_rows
				).rstrip()
			)
		else:
			lines.append("None.")
		lines.append("")
	lines.extend(
		[
			f"> {KEYED_SWEEP_SCOPE_NOTE}",
			"",
			f"> {KEYED_SWEEP_VALUE_NOTE}",
			"",
			"> GOOD/BAD/NEUTRAL is a lossy comparison projection, not a replacement verdict.",
			"",
		]
	)
	if detail == "verbose" and document.get("consistency"):
		lines.extend(["### Consistency notes", ""])
		lines.extend(f"- {note}" for note in document["consistency"])
		lines.append("")
	lines.append(f"_{_keyed_engine_version_line(document, include_revision=detail == 'verbose')}_")
	return "\n".join(lines).rstrip() + "\n"


def _keyed_group_distributions_text(group: dict[str, Any]) -> list[str]:
	"""Render one keyed batch group's distributions."""
	lines = [
		f"  [{group['index']}] declared profile: "
		f"{group['profile'] if group['profile'] is not None else 'none'}; "
		f"evaluand: {group['evaluand']}",
		f"      cases: {group['case_indices']}; evaluated: {group['evaluated']}; "
		f"errors: {group['errors']}; statuses: {group['status_counts']}",
	]
	for engine_name, counts in group.get("engine_status", {}).items():
		values = group.get("verdict_distributions", {}).get(engine_name, {})
		cores = group.get("core_distributions", {}).get(engine_name, {})
		lines.append(
			f"      {engine_name}: determinate {counts['determined']}, "
			f"non-determinate {counts['non_determinate']}, "
			f"no verdict {counts['undetermined']}; values {values}; cores {cores}"
		)
	return lines


def _keyed_group_distribution_cell(group: dict[str, Any]) -> str:
	"""Render one keyed batch group's distributions for a table cell."""
	parts: list[str] = []
	for engine_name, counts in group.get("engine_status", {}).items():
		values = group.get("verdict_distributions", {}).get(engine_name, {})
		parts.append(
			f"{engine_name}: determinate {counts['determined']}, "
			f"non-determinate {counts['non_determinate']}, values {values}"
		)
	return "; ".join(parts)


def _keyed_batch_case_judgment_counts(entry: dict[str, Any]) -> str:
	"""Render one case's judgment-status counts without pooling verdicts."""
	verdicts = entry.get("verdicts")
	if not verdicts:
		return "no evaluation"
	determinate = 0
	non_determinate: dict[str, int] = {}
	no_verdict = 0
	for verdict in verdicts.values():
		if verdict.get("status") != "determined":
			no_verdict += 1
			continue
		status = verdict.get("judgment_status", "determinate")
		if status == "determinate":
			determinate += 1
		else:
			non_determinate[status] = non_determinate.get(status, 0) + 1
	parts = [f"{determinate} determinate"]
	for status, count in non_determinate.items():
		parts.append(f"{count} {_short_judgment_status_label(status)}")
	parts.append(f"{no_verdict} no verdict")
	return ", ".join(parts)


def _keyed_batch_case_verdicts(entry: dict[str, Any]) -> str:
	"""Render one keyed batch case's per-engine statuses for standard detail."""
	verdicts = entry.get("verdicts")
	if not verdicts:
		return "no evaluation"
	return "; ".join(
		f"{engine_name}: {_keyed_verdict_text(verdict)}"
		for engine_name, verdict in verdicts.items()
	)


def _render_keyed_batch_text(
	document: dict[str, Any],
	detail: str,
	context: Presentation,
) -> str:
	"""Render a keyed batch as plain text.

	Summary is one line per case plus a compact, explicitly non-pooled
	aggregate. A successful evaluation with unresolved judgments is not
	reported as an error.
	"""
	profile = document.get("profile", {})
	summary = document["summary"]
	lines = [
		context.heading(
			f"Batch: {summary['total_cases']} cases, {len(profile.get('engines', []))} engines"
		),
		f"Evaluated: {summary['evaluated']}; errors: {summary['errors']}.",
		f"Judgments: {summary['determinate_judgments']} determinate, "
		f"{summary['non_determinate_judgments']} non-determinate, "
		f"{summary['undetermined_judgments']} without a verdict.",
		"Grouping: same declared profile and evaluand only; verdicts are never pooled.",
		"",
		context.heading("Cases:"),
	]
	for entry in document["cases"]:
		name = entry["name"]
		if entry["status"] == "error":
			message = "; ".join(entry.get("errors", ["could not be evaluated"]))
			lines.extend(context.wrap(f"  {name}: error - {message}", subsequent="    "))
			continue
		verdicts = entry.get("verdicts", {})
		determinate = 0
		other_counts: dict[str, int] = {}
		no_verdict = 0
		for verdict in verdicts.values():
			if verdict.get("status") != "determined":
				no_verdict += 1
				continue
			status = verdict.get("judgment_status", "determinate")
			if status == "determinate":
				determinate += 1
			else:
				other_counts[status] = other_counts.get(status, 0) + 1
		pieces = [f"{determinate} det"]
		for status, count in other_counts.items():
			label = _short_judgment_status_label(status)
			if label == "insufficient info":
				label = "insuff"
			pieces.append(f"{count} {label}")
		pieces.append(f"{no_verdict} none")
		lines.extend(
			context.wrap(
				f"  {name}: {', '.join(pieces)}",
				subsequent="    ",
			)
		)
	lines.extend(
		context.wrap(
			"det = determinate judgment; insuff = insufficient information; "
			"none = no verdict. Other labels are the engine's judgment status."
		)
	)
	if detail != "summary":
		for entry in document["cases"]:
			if entry["status"] == "error":
				continue
			lines.extend(["", context.heading(f"{entry['name']}:")])
			for engine_name, verdict in entry["verdicts"].items():
				lines.extend(
					context.wrap(
						f"  {engine_name}: {_keyed_verdict_detail_text(verdict)}",
						subsequent="    ",
					)
				)
		if _document_has_partial_basis(document):
			lines.append("")
			lines.extend(context.wrap(PARTIAL_BASIS_NOTE))
	if detail == "verbose":
		lines.extend(["", context.heading("Groups:")])
		if document["groups"]:
			for group in document["groups"]:
				lines.extend(_keyed_group_distributions_text(group))
		else:
			lines.append("  (none)")
		if document.get("consistency"):
			lines.extend(["", context.heading("Consistency notes:")])
			for note in document["consistency"]:
				lines.extend(context.wrap(f"  - {note}", subsequent="    "))
	lines.append("")
	lines.extend(context.wrap(KEYED_UNDETERMINED_NOTE))
	lines.extend(
		context.wrap(
			"GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a "
			"replacement verdict."
		)
	)
	if detail == "summary":
		lines.append("Per-engine outcomes: --detail standard")
	lines.append(_keyed_engine_version_line(document, include_revision=detail == "verbose"))
	return "\n".join(lines).rstrip() + "\n"


def _render_keyed_batch_markdown(document: dict[str, Any], detail: str) -> str:
	"""Render a keyed batch as Markdown."""
	profile = document.get("profile", {})
	summary = document["summary"]
	lines = [
		f"## Batch: {summary['total_cases']} cases, {len(profile.get('engines', []))} engines",
		"",
		f"- **Evaluated:** {summary['evaluated']}",
		f"- **Errors:** {summary['errors']}",
		f"- **Determinate judgments:** {summary['determinate_judgments']}",
		f"- **Non-determinate judgments:** {summary['non_determinate_judgments']}",
		f"- **No verdict:** {summary['undetermined_judgments']}",
		f"- **Groups:** {summary['groups']}",
		"",
		"> Grouping is by declared profile and evaluand only; verdicts are never pooled.",
		"",
		"### Cases",
		"",
	]
	case_rows = [
		(
			entry["name"],
			entry["source"],
			entry["status"],
			(
				"; ".join(entry.get("errors", []))
				if entry["status"] == "error"
				else _keyed_batch_case_judgment_counts(entry)
			),
		)
		for entry in document["cases"]
	]
	lines.append(_markdown_table(("Case", "Source", "Status", "Judgments"), case_rows).rstrip())
	if detail != "summary":
		lines.extend(["", "### Per-engine outcomes", ""])
		for entry in document["cases"]:
			if entry["status"] == "error":
				continue
			lines.extend([f"#### {entry['name']}", ""])
			for engine_name, verdict in entry["verdicts"].items():
				lines.append(f"- **{engine_name}:** {_keyed_verdict_detail_text(verdict)}")
			lines.append("")
		if _document_has_partial_basis(document):
			lines.extend([f"> {PARTIAL_BASIS_NOTE}", ""])
	if detail == "verbose":
		lines.extend(["### Groups", ""])
		if document["groups"]:
			group_rows = [
				(
					str(group["index"]),
					group["profile"] if group["profile"] is not None else "none",
					group["evaluand"],
					str(group["case_indices"]),
					str(group["status_counts"]),
					_keyed_group_distribution_cell(group),
				)
				for group in document["groups"]
			]
			lines.append(
				_markdown_table(
					("Group", "Declared profile", "Evaluand", "Cases", "Statuses", "Per-engine"),
					group_rows,
				).rstrip()
			)
		else:
			lines.append("None.")
		lines.append("")
		if document.get("consistency"):
			lines.extend(["### Consistency notes", ""])
			lines.extend(f"- {note}" for note in document["consistency"])
			lines.append("")
	lines.extend(
		[
			f"> {KEYED_UNDETERMINED_NOTE}",
			"",
			"> GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a "
			"replacement verdict.",
			"",
		]
	)
	lines.append(f"_{_keyed_engine_version_line(document, include_revision=detail == 'verbose')}_")
	return "\n".join(lines).rstrip() + "\n"


def _keyed_replay_rows(report: KeyedReplayReport) -> list[tuple[str, ...]]:
	"""Return one recorded/re-evaluated row per engine."""
	names = sorted(set(report.recorded_verdicts) | set(report.reevaluated_verdicts))
	rows: list[tuple[str, ...]] = []
	for name in names:
		recorded = report.recorded_verdicts.get(name)
		reevaluated = report.reevaluated_verdicts.get(name)
		rows.append(
			(
				name,
				_keyed_verdict_text(recorded) if recorded is not None else "absent",
				_keyed_verdict_text(reevaluated) if reevaluated is not None else "absent",
			)
		)
	return rows


def _keyed_replay_lines(report: KeyedReplayReport) -> list[str]:
	"""Render the keyed replay comparison fields."""
	return [
		f"Statuses match: {report.status_match}",
		f"Verdicts match: {report.verdicts_match}",
		f"Case matches: {report.case_matches}",
		f"Profile matches: {report.profile_match}",
		f"Contract identities match: {report.contract_identities_match}",
		f"Revision metadata matches: {report.revision_metadata_matches}",
		f"Premise contract version matches: {report.premise_contract_version_matches}",
		f"Explanation identity matches: {report.explanation_identity_matches}",
		f"Package version matches: {report.package_version_matches}",
		f"Engine revision matches: {report.engine_revision_matches}",
		f"Metadata match: {report.metadata_match}",
		f"Semantic match: {report.semantic_match}",
		f"Exact match: {report.exact_match}",
		f"Rules changed: {report.rules_changed}",
	]


def render_keyed_replay(report: KeyedReplayReport, output_format: str) -> str:
	"""Render a keyed audit replay as text, Markdown, or JSON."""
	if not isinstance(report, KeyedReplayReport):
		raise TypeError("report must be a KeyedReplayReport")
	if output_format == "json":
		return render_json(report.to_dict())
	if output_format == "markdown":
		return _render_keyed_replay_markdown(report)
	return _render_keyed_replay_text(report)


def _render_keyed_replay_text(report: KeyedReplayReport) -> str:
	"""Render a keyed audit replay as plain text."""
	lines = ["Keyed audit replay (schema version 4)", ""]
	lines.extend(_keyed_replay_lines(report))
	lines.append("Differences:")
	if report.differences:
		lines.extend(f"  - {difference}" for difference in report.differences)
	else:
		lines.append("  none")
	lines.extend(["", "Recorded vs re-evaluated outcomes:"])
	lines.append(
		_text_table(
			("Engine", "Recorded", "Re-evaluated"),
			_keyed_replay_rows(report),
		).rstrip()
	)
	return "\n".join(lines).rstrip() + "\n"


def _render_keyed_replay_markdown(report: KeyedReplayReport) -> str:
	"""Render a keyed audit replay as Markdown."""
	lines = ["## Keyed audit replay (schema version 4)", ""]
	lines.extend(f"- {line}" for line in _keyed_replay_lines(report))
	lines.extend(["", "### Differences", ""])
	if report.differences:
		lines.extend(f"- {difference}" for difference in report.differences)
	else:
		lines.append("None.")
	lines.extend(["", "### Recorded vs re-evaluated outcomes", ""])
	lines.append(
		_markdown_table(
			("Engine", "Recorded", "Re-evaluated"),
			_keyed_replay_rows(report),
		).rstrip()
	)
	return "\n".join(lines).rstrip() + "\n"


__all__ = [
	"FORMATS",
	"document_case_rows",
	"engine_rows",
	"render_analyze",
	"render_batch",
	"render_cases",
	"render_compare",
	"render_engines",
	"render_keyed_replay",
	"render_profile_result",
	"render_requirements",
	"render_sweep",
	"render_json",
	"render_replay",
	"render_run",
	"render_validation",
]
