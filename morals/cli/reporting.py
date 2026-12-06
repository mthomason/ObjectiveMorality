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

# The engine registry name, its verdict enum, and the question it answers. The
# registry name is the same key the runner and the audit record use. A test
# checks that these names match the runner's registry order.
ENGINE_INFO: tuple[tuple[str, Type[Enum], str], ...] = (
	(
		"Kantian",
		KantianMoralValue,
		"Could everyone act this way without contradiction?",
	),
	(
		"Utilitarian",
		UtilitarianMoralValue,
		"Does the action maximize net utility, discounted for time?",
	),
	(
		"Aristotelian",
		AristotelianMoralValue,
		"Does the action express virtue and support flourishing?",
	),
	(
		"Contractualist",
		ContractualistMoralValue,
		"Could everyone reasonably agree to this action?",
	),
	(
		"Rossian",
		RossianMoralValue,
		"Do the prima facie duties, weighted by context, permit it?",
	),
	(
		"Nietzschean",
		NietzscheanMoralValue,
		"Does the action express mastery or ressentiment?",
	),
	(
		"Ethics of Care",
		CareMoralValue,
		"Does the action respond to concrete needs without exploiting anyone?",
	),
	(
		"Rawlsian",
		RawlsianMoralValue,
		"Would the action be just behind a veil of ignorance?",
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
	rows = [
		(engine_name, result["value_str"], result["core"].name, result["quality"])
		for engine_name, result in results.items()
	]
	lines = [
		f"## Moral analysis: {label}",
		"",
		context.action_description,
		"",
		_markdown_table(("Engine", "Verdict", "Core", "Meaning"), rows),
	]
	if consistency_log:
		lines.append("### Consistency notes")
		lines.append("")
		for issue in consistency_log:
			lines.append(f"- {issue}")
		lines.append("")
	return "\n".join(lines)


def engine_rows() -> list[dict[str, Any]]:
	"""Return the eight engines with their verdict values and question."""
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
		return _markdown_table(("Engine", "Verdict enum", "Values", "Question"), markdown_rows)
	text_rows = [
		(
			row["name"],
			row["verdict_enum"],
			", ".join(row["values"]),
			row["description"],
		)
		for row in rows
	]
	return _text_table(("Engine", "Verdict enum", "Values", "Question"), text_rows)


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
	"render_cases",
	"render_engines",
	"render_json",
	"render_replay",
	"render_run",
	"render_validation",
]
