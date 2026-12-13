#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The read-only ``om_evaluate`` tool.

The server evaluates through the same public runner and builds the same
authoritative ``EvaluationReport`` the CLI uses. It then derives a short view
for chat. The canonical report is attached unchanged when the caller asks for
``detail='full'``; the short view never substitutes for it, and no verdict is
dropped or averaged.
"""

from typing import Any, Optional, Sequence

from morals import (
	build_evaluation_report,
	evaluation_document,
	report_document,
)

from .common import (
	case_metadata,
	resolve_case_source,
	runner_for,
	selected_engine_metadata,
)
from .errors import DomainError

DETAIL_LEVELS: tuple[str, ...] = ("summary", "standard", "verbose", "full")


def _normalize_detail(detail: str) -> str:
	"""Return one supported detail level, accepting ``full`` as its own mode."""
	if not isinstance(detail, str):
		raise DomainError("invalid_detail", "detail must be a string.", "detail")
	if detail not in DETAIL_LEVELS:
		raise DomainError(
			"invalid_detail",
			f"detail must be one of {list(DETAIL_LEVELS)}; got {detail!r}.",
			"detail",
			{"available": list(DETAIL_LEVELS)},
		)
	return detail


def _trim(text: Optional[str], limit: int = 400) -> Optional[str]:
	"""Trim a published explanation for chat without rewriting it."""
	if text is None:
		return None
	compact = " ".join(text.split())
	if len(compact) <= limit:
		return compact
	return compact[: limit - 3].rstrip() + "..."


def _undetermined_outcome(engine: Any) -> str:
	"""Classify why an engine has no verdict, preserving the reason."""
	if engine.missing:
		return "missing"
	if engine.constrained:
		return "constrained"
	if engine.inapplicable:
		return "inapplicable"
	return "undetermined"


def _engine_row(engine: Any, detail: str) -> dict[str, Any]:
	"""Return one compact engine row from the authoritative report entry."""
	row: dict[str, Any] = {
		"engine_id": engine.engine_id,
		"display_name": engine.display_name,
		"status": engine.status.value,
		"judgment_status": engine.judgment_status.value,
		"counts_as_determinate": (
			engine.status.value == "determined" and engine.judgment_status.value == "determinate"
		),
		"partial_basis": engine.partial_basis,
		"missing_count": len(engine.missing),
		"constrained_count": len(engine.constrained),
		"inapplicable_count": len(engine.inapplicable),
	}
	if engine.status.value == "determined":
		verdict = engine.verdict
		if verdict is None:  # Defensive; EngineReport validates this.
			raise DomainError("invalid_report", "A determined engine has no verdict.")
		row["native_verdict"] = verdict.label
		row["core_projection"] = verdict.core_projection
		if detail in ("standard", "verbose"):
			row["verdict_member"] = verdict.member
			row["quality"] = verdict.quality
	else:
		row["outcome"] = _undetermined_outcome(engine)
	if detail in ("standard", "verbose"):
		row["missing"] = list(engine.missing)
		row["constrained"] = list(engine.constrained)
		row["inapplicable"] = list(engine.inapplicable)
		row["decisive_premises"] = list(engine.decisive_premises or ())
		row["explanation"] = _trim(engine.explanation)
	if detail == "verbose":
		row["considered_premises"] = list(engine.considered_premises)
		row["sources"] = list(engine.sources)
		row["limitations"] = list(engine.limitations)
		row["branch_id"] = engine.branch_id
	return row


def evaluate_document(
	case: dict[str, Any],
	engine_ids: Optional[Sequence[str]] = None,
	detail: str = "summary",
) -> dict[str, Any]:
	"""Evaluate one case and return the versioned result payload."""
	actual_detail = _normalize_detail(detail)
	runner = runner_for(engine_ids)
	loaded, source = resolve_case_source(case, "case")
	result = runner.run_case(loaded.action, loaded.case)
	evaluation = evaluation_document(result)
	report = build_evaluation_report(result)
	canonical_report = report_document(report)

	rows = [_engine_row(engine, actual_detail) for engine in report.engines]
	non_determinate = sum(
		1 for row in rows if row["status"] == "determined" and not row["counts_as_determinate"]
	)
	undetermined = sum(1 for row in rows if row["status"] != "determined")
	warnings: list[str] = []
	if engine_ids is None:
		warnings.append(
			"The canonical 28-engine profile was selected. Pass engines to narrow the "
			"comparison and reduce the response size."
		)
	if non_determinate:
		warnings.append(
			f"{non_determinate} engine(s) returned a verdict whose judgment status is not "
			"'determinate'. They are not moral conclusions and are excluded from the "
			"GOOD/BAD/NEUTRAL projection."
		)
	if undetermined:
		warnings.append(
			f"{undetermined} engine(s) returned no verdict. Their missing, constrained, or "
			"inapplicable premises are reported; no default was supplied."
		)
	payload: dict[str, Any] = {
		"detail": actual_detail,
		"case": {**case_metadata(loaded), "source": source},
		"selection": {
			"engines": selected_engine_metadata(runner),
		},
		"summary": {
			"status": evaluation["status"],
			"total": report.summary.total,
			"engines_with_verdict": report.summary.determined,
			"engines_without_verdict": report.summary.undetermined,
			"determinate_judgments": sum(
				count for status, count in report.summary.judgment_counts if status == "determinate"
			),
			"non_determinate_judgments": sum(
				count for status, count in report.summary.judgment_counts if status != "determinate"
			),
			"judgment_counts": {status: count for status, count in report.summary.judgment_counts},
			"projection_groups": [
				{"core": group.core, "engines": list(group.engines)}
				for group in report.projection_groups
			],
			"projection_caveat": report.projection_caveat,
		},
		"engines": rows,
		"warnings": warnings,
	}
	if actual_detail == "summary":
		payload["unresolved_scope"] = (
			"Per-engine counts are included. Use detail='standard' or detail='verbose' "
			"for each unresolved premise key."
		)
	if actual_detail == "full":
		payload["report"] = canonical_report
	payload["text"] = evaluate_text(payload)
	return payload


def _verdict_line(row: dict[str, Any]) -> str:
	"""Return one engine's one-line result."""
	name = row["display_name"]
	if row["status"] != "determined":
		kind = row.get("outcome", "undetermined")
		if "missing" in row:
			unresolved = row["missing"] + row["constrained"] + row["inapplicable"]
			return f"{name}: no verdict ({kind}) — {', '.join(unresolved)}"
		counts = (
			f"missing {row['missing_count']}, constrained {row['constrained_count']}, "
			f"inapplicable {row['inapplicable_count']}"
		)
		return f"{name}: no verdict ({kind}; {counts})"
	verdict = row["native_verdict"]
	projection = row["core_projection"]
	qualifier = ""
	if not row["counts_as_determinate"]:
		qualifier = f"; judgment {row['judgment_status']}, not a determinate conclusion"
	if row["partial_basis"]:
		qualifier += "; partial basis"
	return f"{name}: {verdict} (projection {projection}{qualifier})"


def evaluate_text(payload: dict[str, Any]) -> str:
	"""Return a compact chat summary of one evaluation."""
	case = payload["case"]
	summary = payload["summary"]
	lines = [
		f"Evaluation — {case['label']} — {summary['total']} engines",
		f"Action: {_trim(case['action'], 240)}",
		(
			f"Outcome: {summary['status']}; {summary['engines_with_verdict']} with a verdict, "
			f"{summary['engines_without_verdict']} without one; "
			f"{summary['determinate_judgments']} determinate judgment(s)."
		),
	]
	for row in payload["engines"]:
		lines.append("- " + _verdict_line(row))
		if payload["detail"] in ("standard", "verbose") and row.get("explanation"):
			lines.append("  Why: " + str(row["explanation"]))
	groups = summary["projection_groups"]
	if groups:
		text = "; ".join(f"{group['core']} — {', '.join(group['engines'])}" for group in groups)
		lines.append("Lossy GOOD/BAD/NEUTRAL projection: " + text)
	lines.append("Caveat: " + (_trim(summary["projection_caveat"], 320) or ""))
	if payload["detail"] == "full":
		lines.append("The complete canonical evaluation report is included as JSON.")
	for warning in payload["warnings"]:
		lines.append("Note: " + warning)
	return "\n".join(lines)


__all__ = [
	"DETAIL_LEVELS",
	"evaluate_document",
	"evaluate_text",
]
