#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The read-only ``om_next_question`` tool.

The tool is a thin JSON wrapper around the public guided-authoring protocol in
``morals``. It keeps the terminal out of MCP: one call applies at most one
explicit answer, skip, or revision and returns the updated keyed document, the
separate skip rotation, progress, and at most one next question. An answer is
recorded only when the caller supplies it; the agent cannot mark a premise as
known by silence. A skip defers only an unanswered question; revising or
removing a confirmed answer requires an explicit revision or removal.
"""

from typing import Any, Mapping, Optional, Sequence, cast

from morals import (
	AgentAuthoringError,
	advance_agent_authoring,
	start_agent_authoring,
)

from .errors import DomainError


def _domain_text(domain: Mapping[str, Any]) -> str:
	"""Return a one-line description of an answer domain."""
	kind = domain.get("type")
	values = domain.get("values")
	if isinstance(values, list) and values:
		return f"{kind}: " + ", ".join(str(value) for value in values)
	if kind == "integer":
		minimum = domain.get("minimum")
		maximum = domain.get("maximum")
		if minimum is not None and maximum is not None:
			return f"integer from {minimum} to {maximum}"
		if minimum is not None:
			return f"integer >= {minimum}"
		if maximum is not None:
			return f"integer <= {maximum}"
		return "whole number"
	return str(kind)


def _question_text(question: Mapping[str, Any]) -> str:
	"""Return the plain-language question block."""
	return "\n".join(
		[
			f"Next question: {question['title']}",
			f"Premise: {question['key']}",
			f"Ask: {question['description']}",
			f"Answer form: {question['prompt']}",
			f"Allowed: {_domain_text(question['answer_domain'])}",
			f"Domain note: {question['domain_note']}",
			f"Needed by: {', '.join(question['required_by_names'])} ({question['explanation']})",
		]
	)


def _answer_action(
	answer: Optional[Mapping[str, Any]],
	answered_key: Optional[str],
) -> str:
	"""Return the past-tense description of one applied answer form."""
	if answered_key is None:
		return ""
	if answer is not None and answer.get("skip") is True:
		return f"Recorded the explicit skip for {answered_key}."
	if answer is not None and answer.get("remove") is True:
		return f"Removed the recorded answer for {answered_key}."
	if answer is not None and "inapplicable" in answer:
		return f"Recorded {answered_key} as inapplicable."
	if answer is not None and "constraint" in answer:
		return f"Recorded the constraint for {answered_key}."
	return f"Recorded the explicit answer for {answered_key}."


def _turn_text(
	payload: Mapping[str, Any],
	created: bool,
	answered_key: Optional[str],
	answer: Optional[Mapping[str, Any]] = None,
) -> str:
	"""Return a compact chat summary for one authoring turn."""
	lines: list[str] = []
	if created:
		selection = payload["selection"]
		if selection["defaulted_from_starter_set"]:
			lines.append(
				"Guided case started with the default starter set: "
				+ ", ".join(selection["engine_ids"])
				+ "."
			)
		else:
			lines.append("Guided case started with: " + ", ".join(selection["engine_ids"]) + ".")
	applied = _answer_action(answer, answered_key)
	if applied:
		lines.append(applied)
	progress = payload["progress"]
	lines.append(
		f"Progress: {progress['answered']} answered; "
		f"{progress['determined']} of {progress['total_engines']} engine(s) have a verdict; "
		f"{progress['non_determinate']} non-determinate judgment(s)."
	)
	question = payload["question"]
	if question is not None:
		lines.append(_question_text(question))
		lines.append(
			"Continue with document (returned above), engines (from selection.engine_ids), "
			"skipped_keys (from skipped), and at most one answer (or finish=true). The request "
			"field is engines, never engine_ids."
		)
	stop = payload["stop"]
	if stop is not None:
		lines.append("Stop: " + stop["message"])
		if stop.get("skipped"):
			lines.append("Skipped premises: " + ", ".join(stop["skipped"]))
		if stop.get("reason") != "finished_by_client":
			lines.append(
				"To finish instead, send document, engines, skipped_keys, and finish=true."
			)
	for warning in payload.get("warnings", []):
		lines.append("Note: " + warning)
	return "\n".join(lines)


def next_question_document(
	action: Optional[str] = None,
	label: Optional[str] = None,
	document: Optional[Mapping[str, Any]] = None,
	engine_ids: Optional[Sequence[str]] = None,
	skipped_keys: Optional[Sequence[str]] = None,
	answer: Optional[Mapping[str, Any]] = None,
	finish: bool = False,
) -> dict[str, Any]:
	"""Start or continue one guided authoring interview."""
	if not isinstance(finish, bool):
		raise DomainError("invalid_finish", "finish must be a boolean.", "finish")
	if action is not None and document is not None:
		raise DomainError(
			"ambiguous_request",
			"Provide either action (start a case) or document (continue a case), not both.",
			"document",
		)
	if action is None and document is None:
		raise DomainError(
			"missing_case",
			"Provide action to start a case, or document to continue one.",
			"action",
		)
	if action is not None:
		if skipped_keys is not None:
			raise DomainError(
				"invalid_request",
				"skipped_keys applies only when continuing a document.",
				"skipped_keys",
			)
		if answer is not None:
			raise DomainError(
				"ambiguous_request",
				"Start a case with action; answer a question on a later turn.",
				"answer",
			)
		if finish:
			raise DomainError(
				"ambiguous_request",
				"Start a case with action; finish a case on a later turn.",
				"finish",
			)
		try:
			payload = cast(
				dict[str, Any],
				start_agent_authoring(action, label=label, engine_ids=engine_ids),
			)
		except AgentAuthoringError as error:
			raise DomainError(error.code, str(error), error.field, error.details) from None
		payload["text"] = _turn_text(payload, created=True, answered_key=None)
		return payload
	if label is not None:
		raise DomainError(
			"invalid_request",
			"label applies only when starting a case; the document carries its label.",
			"label",
		)
	assert document is not None
	try:
		payload = cast(
			dict[str, Any],
			advance_agent_authoring(
				document,
				engine_ids=engine_ids,
				skipped_keys=skipped_keys or (),
				answer=answer,
				finish=finish,
			),
		)
	except AgentAuthoringError as error:
		raise DomainError(error.code, str(error), error.field, error.details) from None
	if skipped_keys is None:
		payload["warnings"].append(
			"skipped_keys was omitted; any premises skipped on an earlier turn are not "
			"restored. Pass the `skipped` array returned by the previous call as `skipped_keys`."
		)
	payload["text"] = _turn_text(
		payload,
		created=False,
		answered_key=payload.get("answered_key"),
		answer=answer,
	)
	return payload


__all__ = ["next_question_document"]
