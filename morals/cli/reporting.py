# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Presentation helpers for the one-shot command-line interface.

Engine logic, schema, validation, and structured result construction live outside
this module. These functions only turn already-computed data into text, Markdown,
or JSON, so the CLI and the library share one source of truth.
"""

import json
from contextlib import redirect_stdout
from enum import Enum
from io import StringIO
from typing import Any, Sequence, Type

from ..adapters.results import build_result_document
from ..application.guardrail import ReplayReport
from ..data.cases import load_bundled_case
from ..data.catalog import PUBLIC_CASES
from ..philosophy.engine import EngineResult
from ..philosophy.premises import MoralContext
from ..philosophy.values import (
	AristotelianMoralValue,
	CareMoralValue,
	ContractualistMoralValue,
	KantianMoralValue,
	NietzscheanMoralValue,
	RawlsianMoralValue,
	RossianMoralValue,
	UtilitarianMoralValue,
)
from .render import display_consistency_report, display_results

FORMATS: tuple[str, ...] = ("text", "json", "markdown")

# The engine registry name, its verdict enum, and what the implementation reads.
# Each description states the rule the engine actually applies, not the full
# breadth of the philosophical tradition. The registry name is the same key the
# runner and the audit record use; a test checks the order.
ENGINE_INFO: tuple[tuple[str, Type[Enum], str], ...] = (
	(
		"Kantian",
		KantianMoralValue,
		"Impermissible when universalizing the action collapses the practice "
		"or contradicts the will.",
	),
	(
		"Utilitarian",
		UtilitarianMoralValue,
		"Permissible when time-discounted net utility is positive, falling back "
		"to net flourishing when it is zero.",
	),
	(
		"Aristotelian",
		AristotelianMoralValue,
		"Reads net flourishing, stability, and the agent's virtues and vices "
		"to choose a virtuous, continent, incontinent, or vicious verdict.",
	),
	(
		"Contractualist",
		ContractualistMoralValue,
		"Impermissible when the action breaches trust or lowers societal trust.",
	),
	(
		"Rossian",
		RossianMoralValue,
		"Weighs upheld and violated prima facie duties by context; conflicting "
		"when the margin is within the uncertainty threshold.",
	),
	(
		"Nietzschean",
		NietzscheanMoralValue,
		"Reads power expression, trust, flourishing, and the agent's virtues "
		"and vices for an active or reactive character.",
	),
	(
		"Ethics of Care",
		CareMoralValue,
		"Uncaring when it exploits a care relationship; caring when it meets "
		"concrete needs or strengthens relationships.",
	),
	(
		"Rawlsian",
		RawlsianMoralValue,
		"Uses a fall in societal trust as the implementation's justice proxy; "
		"unjust when trust falls, otherwise just.",
	),
)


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
	]
	if document["consistency"]:
		lines.append("### Consistency notes")
		lines.append("")
		for issue in document["consistency"]:
			lines.append(f"- {issue}")
		lines.append("")
	return "\n".join(lines)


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
	lines = [
		f"## Comparing {left_name} vs {right_name}",
		"",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
		"",
		"### Premise differences",
		"",
	]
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
	lines = [
		f"## Sensitivity analysis: {name}",
		"",
		f"- Premise: `{swept['path']}` ({swept['kind']})",
		f"- Base value: `{swept['base_value']}`",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
		"",
		"### Verdicts by tested value",
		"",
	]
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
	lines.append("")
	if summary["core_distributions"]:
		lines.append(
			_text_table(("Engine", "Verdict counts", "Core counts"), _distribution_rows(document))
		)
	else:
		lines.append("No cases were evaluated.")
	lines.append("")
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
		if case["status"] != "ok" or not case["result"]["consistency"]:
			continue
		any_notes = True
		lines.append(f"  - [{case['index']}] {case['name']} ({case['source']}):")
		lines.extend(f"    - {note}" for note in case["result"]["consistency"])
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
	lines = [
		"## Batch evaluation",
		"",
		f"- Cases: {summary['total_cases']}",
		f"- Evaluated: {summary['evaluated']}",
		f"- Failed: {summary['errors']}",
		f"- Engine version: `{document['engine']['version']}`",
		f"- Engine revision: `{document['engine']['revision']}`",
		"",
		"### Errors",
		"",
	]
	failed = [case for case in document["cases"] if case["status"] == "error"]
	if failed:
		for case in failed:
			lines.append(f"- `[{case['index']}] {case['name']}` (`{case['source']}`):")
			lines.extend(f"  - {error}" for error in case["errors"])
	else:
		lines.append("None.")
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
		lines.append("Effective premises:")
		lines.append("")
		lines.append("```json")
		lines.append(json.dumps(result["case"]["premises"], indent=2, ensure_ascii=False))
		lines.append("```")
		lines.append("")
		case_verdict_rows = [
			(engine_name, verdict["value"], verdict["core"], verdict["quality"])
			for engine_name, verdict in result["verdicts"].items()
		]
		lines.append(_markdown_table(("Engine", "Verdict", "Core", "Meaning"), case_verdict_rows))
		lines.append("")
		lines.append("Consistency notes:")
		lines.append("")
		if result["consistency"]:
			lines.extend(f"- {note}" for note in result["consistency"])
		else:
			lines.append("None.")
		lines.append("")
	return "\n".join(lines)


def engine_rows() -> list[dict[str, Any]]:
	"""Return the eight engines with their verdict values and implementation note."""
	rows: list[dict[str, Any]] = []
	for name, verdict_enum, description in ENGINE_INFO:
		rows.append(
			{
				"name": name,
				"verdict_enum": verdict_enum.__name__,
				"values": [member.name for member in verdict_enum],
				"description": description,
			}
		)
	return rows


def render_engines(output_format: str) -> str:
	"""Render the engine list in the requested format."""
	rows = engine_rows()
	if output_format == "json":
		return render_json({"engines": rows})
	if output_format == "markdown":
		markdown_rows = [
			(
				row["name"],
				row["verdict_enum"],
				", ".join(row["values"]),
				row["description"],
			)
			for row in rows
		]
		return _markdown_table(
			("Engine", "Verdict enum", "Values", "Implementation"), markdown_rows
		)
	text_rows = [
		(
			row["name"],
			row["verdict_enum"],
			", ".join(row["values"]),
			row["description"],
		)
		for row in rows
	]
	return _text_table(("Engine", "Verdict enum", "Values", "Implementation"), text_rows)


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


def render_validation(label: str, errors: list[str], output_format: str) -> str:
	"""Render the outcome of validating one case."""
	if output_format == "json":
		return render_json({"case": label, "valid": not errors, "errors": errors})
	if errors:
		lines = [f"{label}: invalid"]
		lines.extend(f"  - {error}" for error in errors)
		return "\n".join(lines) + "\n"
	return f"{label}: valid\n"


def render_replay(report: ReplayReport, output_format: str) -> str:
	"""Render an audit replay report in the requested format."""
	comparisons: list[tuple[str, bool]] = [
		("Verdicts match", report.verdicts_match),
		("Decision match", report.decision_match),
		("Package version matches", report.package_version_matches),
		("Engine revision matches", report.engine_revision_matches),
		("Policy version matches", report.policy_version_matches),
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
		return "\n".join(lines)
	lines = [f"{label}: {matches}" for label, matches in comparisons]
	if report.differences:
		lines.append("Differences:")
		lines.extend(f"  - {difference}" for difference in report.differences)
	else:
		lines.append("Differences: none")
	return "\n".join(lines) + "\n"


__all__ = [
	"ENGINE_INFO",
	"FORMATS",
	"case_rows",
	"engine_rows",
	"render_batch",
	"render_cases",
	"render_compare",
	"render_engines",
	"render_sweep",
	"render_json",
	"render_replay",
	"render_run",
	"render_validation",
]
