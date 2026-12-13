#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The read-only ``om_compare`` tool.

Two sources may be compared directly, or one source may be compared with an
explicit list of typed premise edits. Edits apply to a copy. The result reports
the premise differences, every engine row (including unchanged and
inapplicable results), and the engines' own explanations. It never claims that
an edited premise caused a verdict change; a changed verdict can coincide with
several differences.
"""

import json
from typing import Any, Mapping, Optional, Sequence

from morals import (
	AssessedCase,
	Assessment,
	CaseDocumentError,
	LoadedCase,
	MoralEngineRunner,
	PremiseDefinition,
	build_keyed_comparison_document,
	case_document_from_input,
	compatible_declared_profile,
	normalize_keyed_case,
	parse_premise_constraint,
	validate_comparable_cases,
)

from .common import (
	case_metadata,
	entry_document,
	resolve_case_source,
	runner_for,
	selected_engine_metadata,
)
from .errors import DomainError

_EDIT_FORMS: tuple[str, ...] = ("value", "constraint", "inapplicable", "remove")
_EDIT_KEYS = frozenset(_EDIT_FORMS) | {"key"}


def _edit_error(position: int, message: str, detail: Optional[str] = None) -> DomainError:
	"""Return one edit error with a precise field location."""
	field = f"edits[{position}]"
	if detail is not None:
		field += f".{detail}"
	return DomainError("invalid_edit", message, field)


def _convert_value(
	position: int,
	key: str,
	raw: Any,
	definition: PremiseDefinition,
) -> Assessment:
	"""Convert and validate one exact edit value."""
	try:
		converted = definition.value_type.from_json_value(raw)
	except (TypeError, ValueError) as error:
		raise _edit_error(position, f"{key}: {error}", "value") from None
	errors = definition.validate_value(converted, key)
	if errors:
		raise _edit_error(position, "; ".join(errors), "value")
	return Assessment.exact(converted)


def _apply_edits(
	left: LoadedCase,
	edits: Sequence[Any],
	runner: MoralEngineRunner,
) -> tuple[LoadedCase, list[dict[str, Any]]]:
	"""Apply typed edits to a copy of the left case."""
	if isinstance(edits, (str, bytes)) or not isinstance(edits, Sequence):
		raise DomainError("invalid_edits", "edits must be an array of edit objects.", "edits")
	if not edits:
		raise DomainError(
			"invalid_edits",
			"edits must contain at least one edit, or supply right instead.",
			"edits",
		)
	selected_definitions = {
		premise.definition.key: premise.definition for premise in runner.profile.premises
	}
	entries: dict[str, Assessment] = dict(left.case.entries)
	definitions: dict[str, PremiseDefinition] = dict(left.case.definitions)
	applied: list[dict[str, Any]] = []
	seen: set[str] = set()
	for position, raw in enumerate(edits):
		if not isinstance(raw, Mapping):
			raise _edit_error(position, "Each edit must be an object.")
		unknown = set(raw) - _EDIT_KEYS
		if unknown:
			raise _edit_error(
				position, f"Unknown edit fields {sorted(str(name) for name in unknown)}."
			)
		key = raw.get("key")
		if not isinstance(key, str) or not key:
			raise _edit_error(position, "Each edit needs a non-empty premise key.", "key")
		if key in seen:
			raise _edit_error(position, f"Premise {key!r} is edited more than once.", "key")
		seen.add(key)
		definition = selected_definitions.get(key)
		if definition is None:
			raise DomainError(
				"premise_not_in_selection",
				f"Premise {key!r} is not read by any selected engine.",
				f"edits[{position}].key",
				{"premise": key},
			)
		forms = [form for form in _EDIT_FORMS if form in raw]
		if len(forms) != 1:
			raise _edit_error(
				position,
				f"Each edit must contain exactly one of {list(_EDIT_FORMS)}.",
			)
		existing_definition = definitions.get(key, definition)
		before = entry_document(existing_definition, entries[key]) if key in entries else None
		form = forms[0]
		if form == "value":
			entries[key] = _convert_value(position, key, raw["value"], definition)
		elif form == "constraint":
			try:
				constraint = parse_premise_constraint(key, raw["constraint"], definition)
			except CaseDocumentError as error:
				raise _edit_error(position, str(error), "constraint") from None
			errors = definition.validate_constraint(constraint, key)
			if errors:
				raise _edit_error(position, "; ".join(errors), "constraint")
			entries[key] = Assessment.constrained(constraint)
		elif form == "inapplicable":
			reason = raw["inapplicable"]
			if not isinstance(reason, str) or not reason.strip():
				raise _edit_error(
					position,
					"A premise marked inapplicable needs a non-empty reason.",
					"inapplicable",
				)
			entries[key] = Assessment.inapplicable(reason)
		else:
			if raw["remove"] is not True:
				raise _edit_error(position, "remove must be true when used.", "remove")
			if key not in entries:
				raise _edit_error(position, f"Premise {key!r} has no assessment to remove.", "key")
			entries.pop(key)
		definitions[key] = definition
		after = entry_document(definition, entries[key]) if key in entries else None
		applied.append(
			{
				"key": key,
				"change": form,
				"before": before,
				"after": after,
			}
		)
	try:
		edited_case = AssessedCase.from_entries(left.case.label, entries, definitions)
	except (TypeError, ValueError) as error:
		raise DomainError("invalid_edit", str(error), "edits") from None
	citations = {key: values for key, values in left.citations.items() if key in entries}
	edited = LoadedCase(
		action=left.action,
		case=edited_case,
		profile=left.profile,
		citations=citations,
	)
	return edited, applied


def _compact_side(verdict: Mapping[str, Any]) -> dict[str, Any]:
	"""Return one side of a keyed comparison row for chat."""
	side: dict[str, Any] = {
		"status": verdict["status"],
		"judgment_status": verdict["judgment_status"],
		"missing_count": len(verdict.get("missing", ())),
		"constrained_count": len(verdict.get("constrained", ())),
		"inapplicable_count": len(verdict.get("inapplicable", ())),
	}
	for key in (
		"outcome",
		"core",
		"partial_basis",
		"decisive_premises",
	):
		if key in verdict:
			side[key] = verdict[key]
	if "value" in verdict:
		# The report's presentation label replaces Python's underscores. Keep
		# both the stable value and the reader-facing label.
		side["verdict_value"] = verdict["value"]
		side["verdict"] = str(verdict["value"]).replace("_", " ")
	return side


def _row(
	entry: Mapping[str, Any],
	edited_keys: frozenset[str],
) -> dict[str, Any]:
	"""Return one compact comparison row, preserving both statuses."""
	row: dict[str, Any] = {
		"engine_id": entry["engine_id"],
		"display_name": entry["engine"],
		"left": _compact_side(entry["left"]),
		"right": _compact_side(entry["right"]),
		"status_changed": entry["status_changed"],
		"comparable": entry["comparable"],
		"value_changed": entry["value_changed"],
		"core_changed": entry["core_changed"],
	}
	left_decisive = set(entry["left"].get("decisive_premises", ()))
	right_decisive = set(entry["right"].get("decisive_premises", ()))
	reported = sorted(edited_keys & (left_decisive | right_decisive))
	if reported:
		row["edited_keys_reported_decisive"] = reported
	if entry["status_changed"] or entry["value_changed"]:
		if entry["left"].get("explanation"):
			row["left"]["explanation"] = entry["left"]["explanation"]
		if entry["right"].get("explanation"):
			row["right"]["explanation"] = entry["right"]["explanation"]
	return row


def compare_document(
	left: dict[str, Any],
	engine_ids: Sequence[str],
	right: Optional[dict[str, Any]] = None,
	edits: Optional[Sequence[Any]] = None,
	return_edited_case: bool = False,
) -> dict[str, Any]:
	"""Compare two cases, or one case with typed edits, under one selection."""
	if not isinstance(return_edited_case, bool):
		raise DomainError(
			"invalid_request",
			"return_edited_case must be a boolean.",
			"return_edited_case",
		)
	if right is not None and edits is not None:
		raise DomainError(
			"ambiguous_comparison",
			"Provide either right or edits, not both.",
			"edits",
		)
	if right is None and edits is None:
		raise DomainError(
			"missing_comparison",
			"Provide a right case source or a non-empty edits array.",
			"right",
		)
	runner = runner_for(engine_ids)
	left_loaded, left_source = resolve_case_source(left, "left")
	edited_document: Optional[dict[str, Any]] = None
	edits_applied: list[dict[str, Any]] = []
	if edits is not None:
		right_loaded, edits_applied = _apply_edits(left_loaded, edits, runner)
		right_source = {"kind": "edited", "from": left_source}
		edited_document = case_document_from_input(normalize_keyed_case(right_loaded))
	else:
		right_loaded, right_source = resolve_case_source(right, "right")
	# Validate the one shared declared profile and the shared premise
	# definitions before running the comparison. These public helpers raise an
	# actionable ValueError only for invalid input; the builder itself runs
	# outside this catch so an internal defect reaches the error guard and the
	# stderr trace instead of masquerading as a domain error.
	try:
		left_input = normalize_keyed_case(left_loaded)
		right_input = normalize_keyed_case(right_loaded)
		compatible_declared_profile(left_input, right_input)
		validate_comparable_cases(left_input.case, right_input.case)
	except ValueError as error:
		raise DomainError(
			"incompatible_cases",
			str(error),
			"right",
			{
				"left_profile": left_loaded.profile,
				"right_profile": right_loaded.profile,
			},
		) from None
	comparison = build_keyed_comparison_document(left_loaded, right_loaded, runner)
	edited_keys = frozenset(edit["key"] for edit in edits_applied)
	rows = [_row(entry, edited_keys) for entry in comparison["verdicts"]]
	changed = comparison["summary"]["value_changed"]
	status_changed = comparison["summary"]["status_changed"]
	warnings: list[str] = []
	if engine_ids is None:
		warnings.append(
			"The canonical 28-engine profile was selected. Pass engines to narrow the "
			"comparison and reduce the response size."
		)
	if edits_applied:
		warnings.append(
			"The comparison reports observed differences. An engine explanation describes "
			"that engine's own reason for its verdict; it is not proof that an edited premise "
			"caused a verdict change."
		)
		if changed == 0 and status_changed == 0:
			warnings.append(
				"No determined verdict changed under the edits. That is a result, not an error."
			)
	all_sides = [
		side for entry in comparison["verdicts"] for side in (entry["left"], entry["right"])
	]
	unresolved_premises = {
		kind: sorted({key for side in all_sides for key in side.get(kind, ())})
		for kind in ("missing", "constrained", "inapplicable")
	}
	payload: dict[str, Any] = {
		"cases": {
			"left": {**case_metadata(left_loaded), "source": left_source},
			"right": {**case_metadata(right_loaded), "source": right_source},
		},
		"selection": {
			"engine_ids": list(runner.selected_engine_ids),
			"engines": selected_engine_metadata(runner),
		},
		"edited_premises": edits_applied,
		"unresolved_premises": unresolved_premises,
		"premise_diff": comparison["premise_diff"],
		"summary": comparison["summary"],
		"engines": rows,
		"warnings": warnings,
	}
	if return_edited_case:
		if edited_document is None:
			raise DomainError(
				"invalid_request",
				"return_edited_case applies only when edits produced the right case.",
				"return_edited_case",
			)
		payload["edited_case"] = edited_document
	payload["text"] = compare_text(payload)
	return payload


def _entry_text(entry: Optional[Mapping[str, Any]]) -> str:
	"""Render one case-document entry compactly."""
	if entry is None:
		return "unknown"
	return json.dumps(entry, ensure_ascii=False, sort_keys=True)


def _side_text(side: Mapping[str, Any]) -> str:
	"""Render one comparison side."""
	if side["status"] != "determined":
		reason = side.get("outcome", "undetermined")
		counts = (
			f"missing {side['missing_count']}, constrained {side['constrained_count']}, "
			f"inapplicable {side['inapplicable_count']}"
		)
		return f"no verdict ({reason}; {counts})"
	text = str(side.get("verdict", side.get("verdict_value")))
	if side.get("judgment_status") != "determinate":
		text += f" [judgment {side['judgment_status']}]"
	if side.get("partial_basis"):
		text += " [partial basis]"
	return text


def compare_text(payload: dict[str, Any]) -> str:
	"""Return a compact chat summary of one comparison."""
	left = payload["cases"]["left"]
	right = payload["cases"]["right"]
	summary = payload["summary"]
	lines = [
		f"Comparison — {left['label']} → {right['label']} — {summary['engines']} engines",
		f"Left action: {left['action']}",
		f"Right action: {right['action']}",
	]
	if payload["edited_premises"]:
		lines.append(f"Edited premises ({len(payload['edited_premises'])}):")
		for edit in payload["edited_premises"]:
			lines.append(
				f"- {edit['key']}: {_entry_text(edit['before'])} → {_entry_text(edit['after'])}"
			)
	else:
		lines.append(f"Premise differences ({len(payload['premise_diff'])}):")
		for difference in payload["premise_diff"][:12]:
			lines.append(f"- {difference['key']} ({difference['op']})")
		if len(payload["premise_diff"]) > 12:
			lines.append(
				f"- ... {len(payload['premise_diff']) - 12} more in the structured premise_diff"
			)
	lines.append("Verdicts:")
	for row in payload["engines"]:
		left_text = _side_text(row["left"])
		right_text = _side_text(row["right"])
		if row["comparable"]:
			change = "changed" if row["value_changed"] else "unchanged"
			lines.append(f"- {row['display_name']}: {left_text} → {right_text} ({change})")
		else:
			state = "status changed" if row["status_changed"] else "no comparable value"
			lines.append(f"- {row['display_name']}: {left_text} → {right_text} ({state})")
		if row.get("edited_keys_reported_decisive"):
			lines.append(
				"  Engine-reported decisive premise(s) also edited: "
				+ ", ".join(row["edited_keys_reported_decisive"])
			)
		for side_name in ("left", "right"):
			explanation = row[side_name].get("explanation")
			if explanation:
				lines.append(f"  {side_name} reason: {explanation}")
	lines.append(
		"The comparison reports observed differences; it does not claim that any "
		"changed premise caused a verdict change."
	)
	lines.append(
		f"Summary: {summary['both_determined']} comparable engine(s); "
		f"{summary['value_changed']} changed verdict(s); "
		f"{summary['status_changed']} changed status(es); "
		f"{summary['either_undetermined']} row(s) without a comparable value."
	)
	if "edited_case" in payload:
		lines.append("The exact edited case document is included.")
	for warning in payload["warnings"]:
		lines.append("Note: " + warning)
	return "\n".join(lines)


__all__ = [
	"compare_document",
	"compare_text",
]
