#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The canonical demonstration: trolley switch versus footbridge.

Both cases are bundled keyed documents that assess the same premises for the
same selected traditions. The demonstration uses the shared comparison builder,
so the displayed rows are the engines' authoritative verdicts and judgment
statuses, not a second evaluation path. The two columns are different cases,
not two versions of the same one.
"""

from typing import Any

from ..adapters.comparison import build_keyed_comparison_document
from ..application.evaluation_report import PARTIAL_BASIS_NOTE
from ..application.presentation import Presentation
from ..data.document_cases import load_bundled_document_case
from ..philosophy.runner import MoralEngineRunner
from . import reporting

DEMO_ENGINE_IDS = (
	"kantian",
	"utilitarian",
	"aristotelian",
	"contractualist",
	"rossian",
	"ethics_of_care",
	"rawlsian",
	"buddhist",
	"confucian",
	"mohist",
	"natural_law",
	"stoic",
	"ubuntu",
)

DEMO_DOCUMENTS = (
	"trolley_switch",
	"trolley_fat_man",
)

DEMO_PROFILE_SIZE = 28


def build_demo_document() -> dict[str, Any]:
	"""Build the keyed comparison document for the demonstration pair."""
	runner = MoralEngineRunner(select=list(DEMO_ENGINE_IDS))
	left = load_bundled_document_case(DEMO_DOCUMENTS[0])
	right = load_bundled_document_case(DEMO_DOCUMENTS[1])
	return build_keyed_comparison_document(left, right, runner)


def _presented(value: Any) -> str:
	"""Render one verdict member name in title case."""
	return str(value).replace("_", " ").title()


def _cell(verdict: dict[str, Any], presentation: Presentation) -> str:
	"""Render one engine's side of the comparison."""
	if verdict.get("status") != "determined":
		if verdict.get("outcome") == "inapplicable":
			return "no verdict (inapplicable)"
		if verdict.get("outcome") == "constrained":
			return "no verdict (constrained)"
		return "no verdict (not supplied)"
	label = _presented(verdict.get("value"))
	basis = " [partial basis]" if verdict.get("partial_basis") else ""
	status = verdict.get("judgment_status", "determinate")
	if status != "determinate":
		short_status = {
			"insufficient_information": "insufficient",
			"inapplicable": "inapplicable",
			"conflict": "conflict",
			"undetermined": "undetermined",
		}.get(str(status), str(status).replace("_", " "))
		return presentation.style(f"{label} [{short_status}]{basis}", "status")
	core = str(verdict.get("core"))
	return presentation.core(label + basis, core)


def render_demo(
	output_format: str = "text",
	detail: str = "summary",
	presentation: Presentation = Presentation(),
) -> str:
	"""Render the trolley switch/footbridge comparison.

	Summary is one header block, one row per selected tradition, and one shared
	caveat. JSON is the complete keyed comparison document.
	"""
	document = build_demo_document()
	if output_format == "json":
		return reporting.render_json(document)
	if output_format == "markdown":
		return _render_demo_markdown(document, detail)
	return _render_demo_text(document, detail, presentation)


def _render_demo_text(
	document: dict[str, Any],
	detail: str,
	presentation: Presentation,
) -> str:
	"""Render the demonstration as plain text."""
	cases = document["cases"]
	left_name = cases["left"]["case"]["label"]
	right_name = cases["right"]["case"]["label"]
	lines = presentation.heading_lines(f"Trolley switch ({left_name}) vs footbridge ({right_name})")
	lines.append(f"Profile: {len(DEMO_ENGINE_IDS)} of {DEMO_PROFILE_SIZE} canonical engines")
	if detail != "summary":
		lines.extend(
			presentation.wrap(
				cases["left"]["case"]["action"],
				initial="Switch: ",
				subsequent="        ",
			)
		)
		lines.extend(
			presentation.wrap(
				cases["right"]["case"]["action"],
				initial="Footbridge: ",
				subsequent="            ",
			)
		)
	lines.append("")
	rows = [
		(
			row["engine"],
			_cell(row["left"], presentation),
			_cell(row["right"], presentation),
		)
		for row in document["verdicts"]
	]
	lines.extend(
		presentation.table(
			("Engine", "Switch", "Footbridge"),
			rows,
			cap=28,
		)
	)
	lines.append("")
	if reporting._document_has_partial_basis(document):
		lines.extend(presentation.wrap(PARTIAL_BASIS_NOTE))
		lines.append("")
	lines.extend(
		presentation.wrap(
			"The columns are different cases evaluated by the same selected profile. "
			"Each cell is that tradition's own authoritative verdict; brackets name a "
			"non-determinate judgment status or a partial basis, and 'no verdict' is "
			"not neutral."
		)
	)
	if detail != "summary":
		differences = document.get("premise_diff", [])
		lines.extend(
			presentation.wrap(f"Premise differences between the two cases: {len(differences)}.")
		)
		summary = document.get("summary", {})
		lines.extend(
			presentation.wrap(
				f"Verdict changes: {summary.get('value_changed', 0)}; "
				f"status changes: {summary.get('status_changed', 0)}."
			)
		)
	lines.extend(
		presentation.wrap(
			"GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement between "
			"traditions and not a replacement verdict."
		)
	)
	lines.extend(
		presentation.wrap(
			f"Engine: {document['engine']['version']} | "
			"More detail: --detail standard | JSON: --format json"
		)
	)
	return "\n".join(lines).rstrip() + "\n"


def _render_demo_markdown(document: dict[str, Any], detail: str) -> str:
	"""Render the demonstration as plain Markdown."""
	cases = document["cases"]
	lines = [
		f"## Trolley comparison: {cases['left']['case']['label']} vs "
		f"{cases['right']['case']['label']}",
		"",
		f"**Profile:** {len(DEMO_ENGINE_IDS)} of {DEMO_PROFILE_SIZE} canonical engines",
		"",
	]
	rows = [
		(row["engine"], _cell(row["left"], Presentation()), _cell(row["right"], Presentation()))
		for row in document["verdicts"]
	]
	lines.append(
		reporting._markdown_table(
			("Engine", "Pull the lever", "Push the fat man"),
			rows,
		).rstrip()
	)
	if reporting._document_has_partial_basis(document):
		lines.extend(["", f"> {PARTIAL_BASIS_NOTE}"])
	lines.extend(
		[
			"",
			"The columns are different cases evaluated by the same selected profile. "
			"Brackets name a non-determinate judgment status or a partial basis; "
			"'no verdict' is not neutral.",
			"",
			"> GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement between "
			"traditions and not a replacement verdict.",
			"",
			f"_Engine {document['engine']['version']}._",
		]
	)
	return "\n".join(lines).rstrip() + "\n"


def main() -> None:
	"""Print the summary demonstration (the historical entry point)."""
	print(render_demo("text", "summary", Presentation()), end="")


if __name__ == "__main__":
	main()
