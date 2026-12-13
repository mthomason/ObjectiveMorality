#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""JSON-compatible guided authoring for non-terminal clients.

The interactive command line owns a terminal. This module owns a small
request/response protocol on top of :class:`AuthoringSession`, so an agent or
another program can ask and answer one premise at a time without importing the
CLI. Each call rehydrates the session from the returned keyed case document,
applies at most one explicit answer or skip, and returns:

* the updated ``objective-morality-case`` document,
* the separate skip rotation, because a skipped premise stays unknown and is
  not written into the document,
* per-engine progress, and
* at most one next question with its guidance and admissible domain.

The helper never completes an unknown premise. It records only an answer the
caller supplied. A skip only defers a question that has no recorded assessment;
changing a confirmed answer requires an explicit revision or ``remove`` answer.
The terminal prompt helpers in :mod:`morals.application.guidance` supply the
same plain-language labels and descriptions the CLI uses.
"""

from typing import Any, Mapping, Optional, Sequence

from ..adapters.case_document import (
	CaseDocumentError,
	LoadedCase,
	parse_case_document,
	parse_premise_constraint,
)
from ..philosophy.contracts import (
	BooleanType,
	EnumType,
	IntegerRange,
	IntegerType,
	ListType,
	MappingType,
	PremiseDefinition,
	TextType,
)
from ..philosophy.engine import DecisionStatus
from ..philosophy.registry import EngineSelectionError
from ..philosophy.runner import MoralEngineRunner
from .authoring import (
	STARTER_ENGINE_IDS,
	AuthoringError,
	AuthoringSession,
	QuestionPlan,
	canonical_contract,
	canonical_premise_definitions,
	engine_ids_from_profile,
)
from .guidance import (
	enum_members_with_guidance,
	premise_domain_note,
	premise_explanation,
	premise_heading,
	premise_prompt,
)

# The response shape this helper produces. A future incompatible change to the
# request or response contract increments this version.
AUTHORING_PROTOCOL_VERSION = "1"

# The answer forms one turn accepts. Exactly one is allowed per answer. A skip
# defers an unanswered question; it never removes a recorded assessment.
ANSWER_FORMS: tuple[str, ...] = ("value", "constraint", "inapplicable", "skip", "remove")

# Above this many selected engines, guided turns use the deterministic question
# planner only. The finite minimax analysis is a per-engine aid; running it for
# a large multi-engine selection can take many seconds per turn without changing
# any verdict.
MAX_MINIMAX_ENGINES = 4

_ANSWER_KEYS = frozenset(ANSWER_FORMS) | {"key"}


class AgentAuthoringError(ValueError):
	"""A guided-authoring request is invalid.

	``code`` and ``field`` are stable identifiers an agent can act on. The
	message is suitable to show a person; it does not include a traceback.
	"""

	def __init__(
		self,
		code: str,
		message: str,
		field: Optional[str] = None,
		details: Optional[Mapping[str, Any]] = None,
	) -> None:
		if not isinstance(code, str) or not code:
			raise TypeError("code must be a non-empty string")
		if not isinstance(message, str) or not message:
			raise TypeError("message must be a non-empty string")
		if field is not None and (not isinstance(field, str) or not field):
			raise TypeError("field must be a non-empty string or None")
		self.code = code
		self.field = field
		self.details = dict(details or {})
		super().__init__(message)


def _runner_for(engine_ids: Sequence[str]) -> MoralEngineRunner:
	"""Build a canonical runner for one explicit selection."""
	try:
		runner = MoralEngineRunner(select=list(engine_ids))
	except EngineSelectionError as error:
		raise AgentAuthoringError("unknown_engine", str(error), "engines") from None
	if len(runner.selected_engine_ids) != len(engine_ids):
		raise AgentAuthoringError(
			"invalid_engines",
			"engine_ids names the same engine more than once.",
			"engines",
			{"resolved": list(runner.selected_engine_ids)},
		)
	return runner


def _selected_premise_keys(runner: MoralEngineRunner) -> frozenset[str]:
	"""Return every premise key bound by at least one selected engine."""
	return frozenset(binding.definition.key for binding in runner.profile.premises)


def _validate_engine_ids(engine_ids: Sequence[str]) -> tuple[str, ...]:
	"""Validate an explicit engine selection without resolving it."""
	if isinstance(engine_ids, str):
		raise AgentAuthoringError(
			"invalid_engines",
			"engine_ids must be an array of engine IDs, not a single string.",
			"engines",
		)
	ids = tuple(engine_ids)
	if not ids:
		raise AgentAuthoringError(
			"invalid_engines",
			"engine_ids must contain at least one engine ID.",
			"engines",
		)
	for engine_id in ids:
		if not isinstance(engine_id, str) or not engine_id:
			raise AgentAuthoringError(
				"invalid_engines",
				"Every engine ID must be a non-empty string.",
				"engines",
			)
	if len(set(ids)) != len(ids):
		raise AgentAuthoringError(
			"invalid_engines",
			"engine_ids must not repeat an engine ID.",
			"engines",
		)
	return ids


def _parse_document(document: Mapping[str, Any]) -> LoadedCase:
	"""Parse a keyed document against the canonical premise definitions."""
	try:
		return parse_case_document(document, canonical_premise_definitions())
	except (CaseDocumentError, TypeError, ValueError) as error:
		raise AgentAuthoringError("invalid_document", str(error), "document") from None


def _validate_skipped_keys(
	skipped_keys: Sequence[str],
	runner: MoralEngineRunner,
	loaded: LoadedCase,
) -> tuple[str, ...]:
	"""Validate the caller's separate skip rotation."""
	if isinstance(skipped_keys, str):
		raise AgentAuthoringError(
			"invalid_skipped_keys",
			"skipped_keys must be an array of premise keys, not a single string.",
			"skipped_keys",
		)
	keys = tuple(skipped_keys)
	for key in keys:
		if not isinstance(key, str) or not key:
			raise AgentAuthoringError(
				"invalid_skipped_keys",
				"Every skipped key must be a non-empty string.",
				"skipped_keys",
			)
	if len(set(keys)) != len(keys):
		raise AgentAuthoringError(
			"invalid_skipped_keys",
			"skipped_keys must not repeat a premise key.",
			"skipped_keys",
		)
	selected = _selected_premise_keys(runner)
	for key in keys:
		if key not in selected:
			raise AgentAuthoringError(
				"premise_not_in_selection",
				f"Skipped premise {key!r} is not read by any selected engine.",
				"skipped_keys",
				{"premise": key},
			)
		if key in loaded.case.entries:
			raise AgentAuthoringError(
				"skip_conflicts_with_answer",
				f"Premise {key!r} is both assessed in the document and listed as skipped.",
				"skipped_keys",
				{"premise": key},
			)
	return keys


def _answer_domain(definition: PremiseDefinition) -> dict[str, Any]:
	"""Return the JSON-compatible admissible answer domain for one premise.

	The domain is a presentation of the contract, not a second rule. A client
	should still submit the answer as a ``value`` and let the engine validate
	it; this document helps the client ask the right question.
	"""
	value_type = definition.value_type
	domain: dict[str, Any] = {
		"type": definition.to_dict()["type"],
		"json_schema": value_type.to_json_schema(),
	}
	if isinstance(value_type, BooleanType):
		domain["kind"] = "boolean"
		domain["values"] = [False, True]
		return domain
	if isinstance(value_type, EnumType):
		domain["kind"] = "enum"
		domain["values"] = [member.name for member in value_type.enum_type]
		domain["options"] = [
			{"value": member.name, "label": label, "description": description}
			for member, label, description in enum_members_with_guidance(value_type.enum_type)
		]
		return domain
	if isinstance(value_type, IntegerType):
		domain["kind"] = "integer"
		if isinstance(definition.domain_constraint, IntegerRange):
			if definition.domain_constraint.minimum is not None:
				domain["minimum"] = definition.domain_constraint.minimum
			if definition.domain_constraint.maximum is not None:
				domain["maximum"] = definition.domain_constraint.maximum
		return domain
	if isinstance(value_type, TextType):
		domain["kind"] = "text"
		return domain
	if isinstance(value_type, ListType):
		domain["kind"] = "list"
		domain["item_type"] = value_type.item_type.to_json_schema()
		return domain
	if isinstance(value_type, MappingType):
		domain["kind"] = "mapping"
		domain["key_type"] = value_type.key_type.to_json_schema()
		domain["value_type"] = value_type.value_type.to_json_schema()
		return domain
	# A future PremiseValueType still gets a usable schema and no invented domain.
	return domain


def _question_document(plan: QuestionPlan) -> dict[str, Any]:
	"""Return the JSON-compatible next-question document."""
	definition = plan.definition
	required_by_names = [
		canonical_contract(engine_id).display_name for engine_id in plan.engine_ids
	]
	return {
		"key": definition.key,
		"title": premise_heading(definition),
		"description": premise_explanation(definition),
		"prompt": premise_prompt(definition),
		"domain_note": premise_domain_note(definition),
		"premise": definition.to_dict(),
		"answer_domain": _answer_domain(definition),
		"answer_forms": list(ANSWER_FORMS),
		"required_by": list(plan.engine_ids),
		"required_by_names": required_by_names,
		"basis": plan.basis,
		"explanation": plan.explanation,
	}


def _progress_document(session: AuthoringSession) -> dict[str, Any]:
	"""Return the current per-engine progress as JSON-ready values."""
	progress = session.progress()
	engines: list[dict[str, Any]] = []
	for engine in progress.engines:
		engines.append(
			{
				"engine_id": engine.engine_id,
				"display_name": engine.display_name,
				"determined": engine.determined,
				"partial_basis": engine.partial_basis,
				"unresolved": list(engine.unresolved),
				"judgment_status": (
					engine.judgment_status.value if engine.judgment_status is not None else None
				),
			}
		)
	return {
		"answered": progress.answered,
		"determined": progress.determined,
		"total_engines": progress.total_engines,
		"determinate": progress.determinate,
		"non_determinate": progress.non_determinate,
		"undetermined_names": list(progress.undetermined_names),
		"engines": engines,
	}


def _stop_document(reason: str, message: str, **extra: Any) -> dict[str, Any]:
	"""Return one stop explanation."""
	document: dict[str, Any] = {"reason": reason, "message": message}
	document.update(extra)
	return document


def _turn(
	session: AuthoringSession,
	*,
	defaulted_from_starter_set: bool,
	warnings: Sequence[str],
) -> dict[str, Any]:
	"""Return the current document, progress, and at most one next question."""
	progress = _progress_document(session)
	document = session.case_document()
	skipped = list(session.skipped_order)
	question: Optional[dict[str, Any]] = None
	stop: Optional[dict[str, Any]] = None
	if session.all_remaining_questions_skipped():
		stop = _stop_document(
			"all_remaining_questions_skipped",
			"Every remaining question was skipped. Revisit one by answering it, "
			"or finish the case with finish=true.",
			skipped=skipped,
			actions=["revisit", "finish"],
		)
	else:
		plan = session.next_question()
		if plan is None:
			if progress["determined"] == progress["total_engines"]:
				stop = _stop_document(
					"determined",
					"Every selected engine has a verdict. Evaluate or save the returned document.",
				)
			else:
				undetermined = [
					decision
					for decision in session.evaluate().decisions
					if decision.status is DecisionStatus.UNDETERMINED
				]
				constrained = sorted(
					{key for decision in undetermined for key in decision.constrained}
				)
				inapplicable = sorted(
					{key for decision in undetermined for key in decision.inapplicable}
				)
				if constrained or inapplicable:
					stop = _stop_document(
						"unresolved_non_exact_premises",
						"No missing-premise question remains, but constrained or "
						"inapplicable premises still leave the selected engines without a "
						"verdict. Revise one of them or finish the case.",
						constrained=constrained,
						inapplicable=inapplicable,
						actions=["revise", "finish"],
					)
				else:
					stop = _stop_document(
						"no_question",
						"No unresolved question remains for the selected engines.",
					)
		else:
			question = _question_document(plan)
	return {
		"schema_version": AUTHORING_PROTOCOL_VERSION,
		"document": document,
		"skipped": skipped,
		"selection": {
			"engine_ids": list(session.selected_engine_ids),
			"defaulted_from_starter_set": defaulted_from_starter_set,
			"declared_profile": document.get("profile"),
		},
		"progress": progress,
		"question": question,
		"stop": stop,
		"warnings": list(warnings),
	}


def start_agent_authoring(
	action: str,
	label: Optional[str] = None,
	engine_ids: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
	"""Start one guided case and return its first question.

	When ``engine_ids`` is omitted, the CLI starter set (Kantian, Utilitarian,
	Rossian, and Ethics of Care) is used and the response says so. That default
	is disclosed, not hidden, and any explicit selection overrides it.
	"""
	if not isinstance(action, str) or not action.strip():
		raise AgentAuthoringError(
			"invalid_action",
			"action must be a non-empty description of the proposed action.",
			"action",
		)
	if label is None:
		compact_action = " ".join(action.split())
		actual_label = (
			compact_action if len(compact_action) <= 120 else compact_action[:117].rstrip() + "..."
		)
	else:
		if not isinstance(label, str) or not label.strip():
			raise AgentAuthoringError(
				"invalid_label",
				"label must be a non-empty string when supplied.",
				"label",
			)
		actual_label = label
	defaulted = engine_ids is None
	if engine_ids is None:
		selected_ids: tuple[str, ...] = STARTER_ENGINE_IDS
	else:
		selected_ids = _validate_engine_ids(engine_ids)
	runner = _runner_for(selected_ids)
	try:
		session = AuthoringSession(
			label=actual_label,
			action=action,
			runner=runner,
			use_minimax=len(selected_ids) <= MAX_MINIMAX_ENGINES,
		)
	except AuthoringError as error:
		raise AgentAuthoringError("invalid_case", str(error)) from None
	warnings: list[str] = []
	if defaulted:
		names = ", ".join(canonical_contract(engine_id).display_name for engine_id in selected_ids)
		warnings.append(
			"engine_ids was omitted, so the guided starter set is used: "
			f"{names}. Pass engines to choose a different selection."
		)
	return _turn(session, defaulted_from_starter_set=defaulted, warnings=warnings)


def _resolve_continuation(
	document: Mapping[str, Any],
	engine_ids: Optional[Sequence[str]],
) -> tuple[str, ...]:
	"""Return the engine selection for a continued document."""
	profile = document.get("profile")
	declared_ids: Optional[tuple[str, ...]] = None
	if isinstance(profile, str):
		try:
			declared_ids = engine_ids_from_profile(profile)
		except AuthoringError as error:
			raise AgentAuthoringError(
				"invalid_document_profile", str(error), "document.profile"
			) from None
		if declared_ids is None:
			raise AgentAuthoringError(
				"declared_profile_not_authorable",
				f"The document declares profile {profile!r}, which is not an interactive "
				"authoring profile. Continue from a document returned by "
				"start_agent_authoring or pass a document without a profile.",
				"document.profile",
			)
	if engine_ids is None:
		if declared_ids is None:
			raise AgentAuthoringError(
				"selection_required",
				"Provide engine_ids, or continue from a document that records an "
				"interactive authoring profile.",
				"engines",
			)
		return declared_ids
	selected_ids = _validate_engine_ids(engine_ids)
	# The profile records canonical IDs in registry order. Resolve the request
	# the same way the runner does, so a reordered or display-name selection that
	# names the same engines is not rejected as a mismatch.
	resolved_ids = _runner_for(selected_ids).selected_engine_ids
	if declared_ids is not None and resolved_ids != declared_ids:
		raise AgentAuthoringError(
			"profile_mismatch",
			"engine_ids does not match the document's recorded interactive profile.",
			"engines",
			{
				"requested": list(resolved_ids),
				"recorded": list(declared_ids),
			},
		)
	return resolved_ids


def _candidate_value(key: str, raw: Any, definition: PremiseDefinition) -> Any:
	"""Convert one JSON value and validate it against the premise definition."""
	try:
		converted = definition.value_type.from_json_value(raw)
	except (TypeError, ValueError) as error:
		raise AgentAuthoringError(
			"invalid_answer",
			f"{key}: {error}",
			"answer.value",
			{"premise": key},
		) from None
	errors = definition.validate_value(converted, key)
	if errors:
		raise AgentAuthoringError(
			"invalid_answer",
			"; ".join(errors),
			"answer.value",
			{"premise": key},
		)
	return converted


def _apply_answer(
	session: AuthoringSession,
	answer: Mapping[str, Any],
	selected_keys: frozenset[str],
) -> str:
	"""Apply exactly one explicit answer and return the answered premise key."""
	unknown = sorted(str(name) for name in set(answer) - _ANSWER_KEYS)
	if unknown:
		shown = unknown[:10]
		more = len(unknown) - len(shown)
		description = ", ".join(repr(name) for name in shown)
		if more:
			description += f", and {more} more"
		raise AgentAuthoringError(
			"invalid_answer",
			f"Unknown answer fields {description}; use one of {sorted(ANSWER_FORMS)}.",
			"answer",
			{"shown": shown, "count": len(unknown), "truncated": more > 0},
		)
	key = answer.get("key")
	if not isinstance(key, str) or not key:
		raise AgentAuthoringError(
			"invalid_answer",
			"answer.key must be a non-empty premise key.",
			"answer.key",
		)
	forms = [form for form in ANSWER_FORMS if form in answer]
	if len(forms) != 1:
		raise AgentAuthoringError(
			"ambiguous_answer",
			f"answer must contain exactly one of {list(ANSWER_FORMS)}.",
			"answer",
			{"premise": key},
		)
	if key not in selected_keys:
		raise AgentAuthoringError(
			"premise_not_in_selection",
			f"Premise {key!r} is not read by any selected engine.",
			"answer.key",
			{"premise": key},
		)
	remaining = set(session.remaining_missing_keys())
	assessed = set(session.answered_keys())
	if key not in remaining and key not in assessed:
		raise AgentAuthoringError(
			"stale_answer",
			f"Premise {key!r} is not a current question and has no recorded answer. "
			"The selected engines no longer need it, or it belongs to an earlier state.",
			"answer.key",
			{"premise": key},
		)
	form = forms[0]
	if form == "value":
		definition = session.definition(key)
		value = _candidate_value(key, answer["value"], definition)
		session.record_exact(key, value)
		return key
	if form == "constraint":
		definition = session.definition(key)
		try:
			constraint = parse_premise_constraint(key, answer["constraint"], definition)
		except CaseDocumentError as error:
			raise AgentAuthoringError(
				"invalid_answer",
				str(error),
				"answer.constraint",
				{"premise": key},
			) from None
		errors = definition.validate_constraint(constraint, key)
		if errors:
			raise AgentAuthoringError(
				"invalid_answer",
				"; ".join(errors),
				"answer.constraint",
				{"premise": key},
			)
		session.record_constraint(key, constraint)
		return key
	if form == "inapplicable":
		reason = answer["inapplicable"]
		if not isinstance(reason, str) or not reason.strip():
			raise AgentAuthoringError(
				"invalid_answer",
				"answer.inapplicable must be a non-empty reason.",
				"answer.inapplicable",
				{"premise": key},
			)
		session.record_inapplicable(key, reason)
		return key
	if form == "skip":
		if answer["skip"] is not True:
			raise AgentAuthoringError(
				"invalid_answer",
				"answer.skip must be true when used.",
				"answer.skip",
				{"premise": key},
			)
		if key in assessed:
			raise AgentAuthoringError(
				"skip_conflicts_with_answer",
				f"Premise {key!r} already has a recorded assessment. A skip only "
				"defers an unanswered question. Use remove=true to remove the answer, "
				"or a value, constraint, or inapplicable answer to revise it.",
				"answer.key",
				{"premise": key, "actions": ["revise", "remove"]},
			)
		session.record_skip(key)
		return key
	if answer["remove"] is not True:
		raise AgentAuthoringError(
			"invalid_answer",
			"answer.remove must be true when used.",
			"answer.remove",
			{"premise": key},
		)
	if key not in assessed:
		raise AgentAuthoringError(
			"not_answered",
			f"Premise {key!r} has no recorded answer to remove.",
			"answer.key",
			{"premise": key},
		)
	session.remove_answer(key)
	return key


def advance_agent_authoring(
	document: Mapping[str, Any],
	engine_ids: Optional[Sequence[str]] = None,
	skipped_keys: Sequence[str] = (),
	answer: Optional[Mapping[str, Any]] = None,
	finish: bool = False,
) -> dict[str, Any]:
	"""Apply one turn to a keyed document and return the next question.

	The input document is never mutated. ``skipped_keys`` is the separate skip
	rotation returned by a previous call. Exactly one of ``answer`` or
	``finish`` may be supplied; a call with neither simply returns the current
	question for the document state.

	A ``skip`` answer is accepted only for a question that has no recorded
	assessment. A skip that names a recorded premise is rejected with
	``skip_conflicts_with_answer``; removing or revising a recorded answer must
	be explicit.
	"""
	if not isinstance(document, Mapping):
		raise AgentAuthoringError(
			"invalid_document",
			"document must be a keyed case-document object.",
			"document",
		)
	if not isinstance(finish, bool):
		raise AgentAuthoringError(
			"invalid_finish",
			"finish must be a boolean.",
			"finish",
		)
	if answer is not None and finish:
		raise AgentAuthoringError(
			"ambiguous_request",
			"Provide an answer or finish=true, not both.",
			"answer",
		)
	if answer is not None and not isinstance(answer, Mapping):
		raise AgentAuthoringError(
			"invalid_answer",
			"answer must be an object.",
			"answer",
		)
	selected_ids = _resolve_continuation(document, engine_ids)
	runner = _runner_for(selected_ids)
	loaded = _parse_document(document)
	skipped = _validate_skipped_keys(skipped_keys, runner, loaded)
	try:
		session = AuthoringSession(
			label=loaded.case.label,
			action=loaded.action,
			runner=runner,
			entries=loaded.case.entries,
			skipped_order=skipped,
			citations=loaded.citations,
			use_minimax=len(selected_ids) <= MAX_MINIMAX_ENGINES,
		)
	except AuthoringError as error:
		raise AgentAuthoringError("invalid_document", str(error), "document") from None
	answered_key: Optional[str] = None
	if answer is not None:
		answered_key = _apply_answer(session, answer, _selected_premise_keys(runner))
	turn = _turn(session, defaulted_from_starter_set=False, warnings=[])
	if answered_key is not None:
		turn["answered_key"] = answered_key
	if finish:
		turn["question"] = None
		turn["stop"] = _stop_document(
			"finished_by_client",
			"The caller finished the case. Evaluate or save the returned document.",
			answered=session.answered_keys(),
		)
	return turn


__all__ = [
	"ANSWER_FORMS",
	"AUTHORING_PROTOCOL_VERSION",
	"AgentAuthoringError",
	"MAX_MINIMAX_ENGINES",
	"advance_agent_authoring",
	"start_agent_authoring",
]
