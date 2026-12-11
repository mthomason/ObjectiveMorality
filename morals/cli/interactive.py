#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Twenty Questions: interactive case authoring over the canonical contracts.

The flow asks the user for an action, a case name, and one or more traditions,
then generates typed questions from the selected engines' premise contracts.
After every answer the selected engines are re-evaluated. A tradition whose
verdict is already established is not questioned further. The user may skip a
premise, record a constrained answer, mark a premise inapplicable, revise an
earlier answer, finish with an incomplete case, and save the case and report.

The interface never asks the user to edit JSON. The saved artifact is the
canonical keyed case document, so the noninteractive CLI and Python API read
it unchanged. All prompts are English strings intended for a future
localization pass; the philosophical labels and descriptions live in
``morals.application.guidance``.
"""

import json
import os
import shlex
import tempfile
import textwrap
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence

from ..adapters.case_document import LoadedCase, parse_case_document
from ..application.authoring import (
	STARTER_ENGINE_IDS,
	AuthoringError,
	AuthoringSession,
	QuestionPlan,
	canonical_premise_definitions,
	engine_ids_from_profile,
	session_from_loaded_case,
)
from ..application.evaluation_report import (
	EvaluationReport,
	build_evaluation_report,
	render_markdown,
	render_text,
	report_document,
)
from ..application.guidance import (
	boolean_option_labels,
	enum_member_description,
	enum_member_label,
	enum_members_with_guidance,
	premise_domain_note,
	premise_explanation,
	premise_heading,
	premise_prompt,
	tradition_description,
	value_summary,
)
from ..application.presentation import Presentation, terminal_width
from ..philosophy.assessment import Assessment, AssessmentKind
from ..philosophy.canonical import CANONICAL_ENGINE_REGISTRY
from ..philosophy.contracts import (
	BooleanType,
	EnumType,
	IntegerRange,
	IntegerType,
	ListType,
	MappingType,
	PremiseDefinition,
	PremiseValueType,
	TextType,
	ValueSet,
)
from ..philosophy.expanded_registry import expanded_runner
from ..philosophy.registry import EngineSelectionError
from ..philosophy.runner import MoralEngineRunner
from . import reporting
from .file_safety import (
	FileSafetyError,
	PathExistence,
	PathRelation,
	packaged_json_files,
	path_existence,
	path_relation,
)
from .prompting import (
	Choice,
	InteractiveCancelled,
	Prompter,
	build_prompter,
)

# Case documents shipped with the package. An editable install keeps them in a
# writable directory, so every write path treats them as protected data.
PACKAGE_CASE_DIRECTORIES: tuple[Path, ...] = (
	Path(__file__).resolve().parents[1] / "data" / "cases",
	Path(__file__).resolve().parents[1] / "data" / "cases_v2",
)

# Answer outcomes returned by the premise prompts.
ANSWERED = "answered"
SKIPPED = "skipped"
INAPPLICABLE = "inapplicable"
BACK = "back"
FINISH = "finish"
EXPLAINED = "explained"

# Choice values that are actions, not premise values.
ACTION_BACK = "__back__"
ACTION_SKIP = "__skip__"
ACTION_INAPPLICABLE = "__inapplicable__"
ACTION_FINISH = "__finish__"
ACTION_EXPLAIN = "__explain__"
ACTION_CONSTRAIN = "__constrain__"
ACTION_EMPTY = "__empty__"
ACTION_CHOOSE = "__choose__"
ACTION_ADD = "__add__"
ACTION_REMOVE = "__remove__"
ACTION_DONE = "__done__"
ACTION_CANCEL = "__cancel__"
ACTION_ANSWER = "__answer__"
ACTION_RANGE = "__range__"
ACTION_SAVE = "__save__"
ACTION_CONTINUE = "__continue__"
ACTION_REVIEW = "__review__"
ACTION_REVISE = "__revise__"
ACTION_REVISIT = "__revisit__"
ACTION_QUIT = "__quit__"

EXIT_CANCELLED = 130


class InteractiveError(RuntimeError):
	"""A runtime problem in the interactive flow."""


@dataclass(frozen=True)
class InteractiveOptions:
	"""The command-line options that shape one interactive session."""

	output: Optional[str] = None
	report: Optional[str] = None
	report_format: str = "markdown"
	detail: str = "standard"
	engine_tokens: tuple[str, ...] = ()
	resume: Optional[str] = None
	force: bool = False
	plain: bool = False

	def __post_init__(self) -> None:
		if self.report_format not in ("text", "markdown", "json"):
			raise ValueError("report_format must be text, markdown, or json")
		for name in ("output", "report", "resume"):
			value = getattr(self, name)
			if value is not None and (not isinstance(value, str) or not value.strip()):
				raise ValueError(f"{name} must be a non-empty string or None")
		if not isinstance(self.engine_tokens, tuple) or not all(
			isinstance(token, str) and token for token in self.engine_tokens
		):
			raise ValueError("engine_tokens must be a tuple of non-empty strings")


@dataclass
class _RunState:
	"""Mutable state needed by the cancellation path."""

	session: Optional[AuthoringSession] = None
	case_path: Optional[Path] = None
	report_path: Optional[Path] = None
	case_path_preexisting: bool = False
	case_path_is_resume_target: bool = False
	saved: bool = False


_SPECIAL_DESCRIPTIONS: Mapping[str, str] = {
	ACTION_BACK: "Return to the previous question.",
	ACTION_SKIP: "No value is recorded. The premise stays unknown.",
	ACTION_INAPPLICABLE: "The question does not apply; a reason is required.",
	ACTION_FINISH: "Evaluate the selected traditions with the answers so far.",
	ACTION_EXPLAIN: "Show the premise's fuller philosophical meaning.",
	ACTION_CONSTRAIN: "Record several possible values instead of one exact answer.",
	ACTION_EMPTY: "Record an empty list or mapping as an explicit answer.",
	ACTION_CHOOSE: "Choose the values that apply.",
	ACTION_ADD: "Add a new entry or change an existing one.",
	ACTION_REMOVE: "Remove an entry.",
	ACTION_DONE: "Use the current entries as the answer.",
	ACTION_CANCEL: "Return without changing this entry.",
	ACTION_ANSWER: "Give an exact answer.",
	ACTION_RANGE: "Record a range of possible whole numbers.",
	ACTION_SAVE: "Write the case and the evaluation report.",
	ACTION_CONTINUE: "Return to the outstanding questions.",
	ACTION_REVIEW: "List every answer recorded so far.",
	ACTION_REVISE: "Change one recorded answer.",
	ACTION_REVISIT: "Return to a question that was skipped earlier.",
	ACTION_QUIT: "Leave without writing a file.",
}


def _action_choice(value: str, label: str) -> Choice:
	return Choice(value=value, label=label, description=_SPECIAL_DESCRIPTIONS[value])


def _back_choice() -> Choice:
	return _action_choice(ACTION_BACK, "Back - revise the previous answer")


def _skip_choice() -> Choice:
	return _action_choice(ACTION_SKIP, "Skip for now - leave this premise unknown")


def _inapplicable_choice() -> Choice:
	return _action_choice(ACTION_INAPPLICABLE, "Mark as inapplicable - record a reason")


def _finish_choice() -> Choice:
	return _action_choice(ACTION_FINISH, "Finish now - evaluate what I have")


def _explain_choice() -> Choice:
	return _action_choice(ACTION_EXPLAIN, "Explain this question")


def _constrain_choice(label: str) -> Choice:
	return _action_choice(ACTION_CONSTRAIN, label)


def _special_choices(
	*,
	include_constrain: Optional[str] = None,
	include_empty: bool = False,
) -> list[Choice]:
	choices: list[Choice] = []
	if include_constrain is not None:
		choices.append(_constrain_choice(include_constrain))
	if include_empty:
		choices.append(_action_choice(ACTION_EMPTY, "None apply - record an empty answer"))
	choices.extend(
		[
			_skip_choice(),
			_inapplicable_choice(),
			_explain_choice(),
			_back_choice(),
			_finish_choice(),
		]
	)
	return choices


def run_interactive(
	options: InteractiveOptions,
	prompter: Optional[Prompter] = None,
) -> int:
	"""Run one interactive authoring session and return a process exit code."""
	if not isinstance(options, InteractiveOptions):
		raise TypeError("options must be InteractiveOptions")
	active = prompter if prompter is not None else build_prompter(options.plain)
	state = _RunState()
	try:
		if options.resume is not None:
			return _run_resumed(active, options, state)
		return _run_new(active, options, state)
	except InteractiveCancelled:
		active.notify()
		if state.session is not None and state.session.entries and not state.saved:
			if state.case_path is not None:
				_recover_draft(active, state)
			else:
				active.notify(
					"No file was written. Run with -o FILE to save a draft automatically."
				)
		active.notify("Cancelled.")
		return EXIT_CANCELLED
	except AuthoringError as error:
		raise InteractiveError(str(error)) from error


def _existing_state(path: Path, action: str) -> PathExistence:
	"""Return a path's existence, or refuse when it cannot be established."""
	result = path_existence(path)
	if result.state is PathExistence.UNKNOWN:
		raise InteractiveError(
			f"Could not determine whether {path} exists before {action}; "
			f"refusing to continue. {result.detail}"
		)
	return result.state


def _set_case_path(
	state: _RunState,
	path: Optional[Path],
	*,
	is_resume_target: bool = False,
) -> None:
	"""Record a draft path and whether it already existed when approved."""
	state.case_path = path
	state.case_path_preexisting = (
		path is not None and _existing_state(path, "starting the session") is PathExistence.EXISTS
	)
	state.case_path_is_resume_target = is_resume_target


def _run_new(
	prompter: Prompter,
	options: InteractiveOptions,
	state: _RunState,
) -> int:
	_show_welcome(prompter)
	action = _ask_required_text(
		prompter,
		"What is the action or decision you want to examine?",
		instruction="Describe it in one or two plain sentences.",
	)
	default_label = _slugify(action)[:48] or "my_case"
	label = _ask_required_text(
		prompter,
		"What should we call this case?",
		default=default_label,
	)
	engine_ids = _select_engines(prompter, options.engine_tokens, inferred=())
	runner = _runner_for(engine_ids)
	session = AuthoringSession(label, action, runner)
	state.session = session
	_set_case_path(
		state,
		_resolve_start_path(prompter, options.output, options.force),
	)
	prompter.notify()
	prompter.notify(f"Ready. {len(engine_ids)} traditions selected; every question is optional.")
	return _question_and_finish(prompter, options, session, state)


def _run_resumed(
	prompter: Prompter,
	options: InteractiveOptions,
	state: _RunState,
) -> int:
	_show_welcome(prompter)
	resume_path = Path(options.resume or "")
	document = _load_resume_document(resume_path)
	try:
		loaded = parse_case_document(document, canonical_premise_definitions())
	except (KeyError, TypeError, ValueError) as error:
		raise InteractiveError(
			f"{resume_path}: the case document is not valid for the canonical premises: {error}"
		) from error
	engine_ids = _resume_engine_selection(prompter, loaded, options.engine_tokens)
	runner = _runner_for(engine_ids)
	session = session_from_loaded_case(loaded, runner)
	state.session = session
	if options.output is not None:
		_set_case_path(
			state,
			_resolve_start_path(prompter, options.output, options.force),
		)
	elif _is_package_path(resume_path):
		_set_case_path(state, None)
		prompter.notify(
			"This is a packaged case. Pass -o FILE, or choose a new file when saving; "
			"the bundled document is never overwritten."
		)
	else:
		_set_case_path(state, resume_path, is_resume_target=True)
	prompter.notify(f"Resumed {session.label!r}: {len(session.entries)} premises already answered.")
	return _question_and_finish(prompter, options, session, state)


def _show_welcome(prompter: Prompter) -> None:
	prompter.notify()
	prompter.notify("Objective Morality - Twenty Questions")
	prompter.notify("======================================")
	_notify_wrapped(
		prompter,
		"Answer what you can. Every question is optional, and an unfinished case is a valid result.",
	)


def _question_and_finish(
	prompter: Prompter,
	options: InteractiveOptions,
	session: AuthoringSession,
	state: _RunState,
) -> int:
	_question_loop(prompter, session)
	while True:
		result = session.evaluate()
		report = build_evaluation_report(result)
		prompter.notify()
		prompter.notify(
			render_text(
				report,
				options.detail,
				presentation=Presentation(width=terminal_width()),
			)
		)
		_notify_wrapped(prompter, _status_line(session))
		choices = _finish_menu_choices(session)
		action = prompter.select("What next?", choices)
		if action == ACTION_SAVE:
			if _save_case_and_report(prompter, options, session, state):
				state.saved = True
				return 0
			continue
		if action == ACTION_CONTINUE:
			if session.next_question() is None:
				prompter.notify(
					"No outstanding premise questions remain. Revise an answer to refine the case."
				)
				continue
			_question_loop(prompter, session)
			continue
		if action == ACTION_REVIEW:
			_review_answers(prompter, session)
			continue
		if action == ACTION_REVISIT:
			_revisit_skipped(prompter, session)
			continue
		if action == ACTION_REVISE:
			_revise_answer(prompter, session)
			continue
		if action == ACTION_QUIT:
			prompter.notify("No file was written.")
			return 0
	raise InteractiveError("The finish menu returned an unknown action")


def _finish_menu_choices(session: AuthoringSession) -> list[Choice]:
	choices = [
		_action_choice(ACTION_SAVE, "Save the case and report"),
		_action_choice(ACTION_CONTINUE, "Answer more questions"),
	]
	if session.answered_keys():
		choices.append(_action_choice(ACTION_REVIEW, "Review my answers"))
	if _remaining_skipped_keys(session):
		choices.append(_action_choice(ACTION_REVISIT, "Answer a skipped question"))
	if session.answered_keys():
		choices.append(_action_choice(ACTION_REVISE, "Revise an answer"))
	choices.append(_action_choice(ACTION_QUIT, "Quit without saving"))
	return choices


def _question_loop(prompter: Prompter, session: AuthoringSession) -> None:
	"""Ask questions until the user finishes or no useful question remains."""
	history: list[str] = []
	pending: Optional[str] = None
	while True:
		if pending is None and session.all_remaining_questions_skipped():
			prompter.notify()
			prompter.notify(
				"Every remaining question was skipped. You can evaluate what you have, "
				"revisit a skipped question, or save."
			)
			return
		if pending is None:
			plan = session.next_question()
			if plan is None:
				return
		else:
			plan = session.plan_for(pending)
			pending = None
		_print_progress(prompter, session)
		outcome = _ask_premise(prompter, session, plan)
		if outcome == FINISH:
			return
		if outcome == BACK:
			if not history:
				prompter.notify("There is no earlier question to go back to.")
				continue
			pending = history.pop()
			continue
		if outcome in (ANSWERED, SKIPPED, INAPPLICABLE):
			history.append(plan.key)


def _revisit_skipped(prompter: Prompter, session: AuthoringSession) -> None:
	keys = _remaining_skipped_keys(session)
	if not keys:
		prompter.notify("There are no skipped questions that still matter.")
		return
	choices = [
		Choice(
			value=key,
			label=premise_heading(session.definition(key)),
			description=premise_explanation(session.definition(key)),
		)
		for key in keys
	]
	key = prompter.select("Which skipped question?", choices)
	_ask_premise(prompter, session, session.plan_for(key))


def _remaining_skipped_keys(session: AuthoringSession) -> tuple[str, ...]:
	missing = set(session.remaining_missing_keys())
	return tuple(key for key in session.skipped_order if key in missing)


def _revise_answer(prompter: Prompter, session: AuthoringSession) -> None:
	keys = session.answered_keys()
	if not keys:
		prompter.notify("There are no recorded answers to revise.")
		return
	choices: list[Choice] = []
	for key in keys:
		definition = session.definition(key)
		assessment = session.entries[key]
		summary = _assessment_summary(definition, assessment)
		choices.append(
			Choice(
				value=key,
				label=f"{premise_heading(definition)} - {summary}",
				description=premise_explanation(definition),
			)
		)
	key = prompter.select("Which answer do you want to revise?", choices)
	_ask_premise(prompter, session, session.plan_for(key))


def _review_answers(prompter: Prompter, session: AuthoringSession) -> None:
	prompter.notify()
	prompter.notify(f"Recorded answers ({len(session.entries)})")
	prompter.notify("-" * 24)
	if not session.entries:
		prompter.notify("None yet.")
	for index, key in enumerate(session.answered_keys(), start=1):
		definition = session.definition(key)
		assessment = session.entries[key]
		prompter.notify(
			f"  {index}. {premise_heading(definition)} - "
			f"{_assessment_summary(definition, assessment)}"
		)
		prompter.notify(f"     {premise_explanation(definition)}")
		prompter.notify(f"     {key}")
	relevant_skipped = [
		key for key in session.skipped_order if key in set(session.remaining_missing_keys())
	]
	if relevant_skipped:
		prompter.notify()
		prompter.notify(
			"Skipped and left unknown: "
			+ ", ".join(premise_heading(session.definition(key)) for key in relevant_skipped)
		)


def _assessment_summary(definition: PremiseDefinition, assessment: Assessment) -> str:
	if assessment.kind is AssessmentKind.EXACT:
		return value_summary(definition, assessment.value)
	if assessment.kind is AssessmentKind.CONSTRAINED:
		constraint = assessment.constraint
		if isinstance(constraint, IntegerRange):
			return _describe_integer_range(constraint.minimum, constraint.maximum)
		if isinstance(constraint, ValueSet):
			value_type = definition.value_type
			if isinstance(value_type, EnumType):
				labels = [
					enum_member_label(value_type.enum_type, value)
					for value in constraint.values
					if isinstance(value, Enum)
				]
				return "one of " + ", ".join(labels)
			return "one of " + ", ".join(str(value) for value in constraint.values)
		return "a constrained answer"
	return f"inapplicable - {assessment.reason}"


def _print_progress(prompter: Prompter, session: AuthoringSession) -> None:
	"""Show one concise progress line between questions."""
	progress = session.progress()
	prompter.notify()
	prompter.notify(
		f"Progress: {progress.answered} answered; {progress.determined} of "
		f"{progress.total_engines} traditions have a result."
	)


def _notify_wrapped(
	prompter: Prompter,
	text: str,
	initial: str = "",
) -> None:
	"""Print one notice wrapped to the visible terminal width."""
	width = max(terminal_width(), 40)
	subsequent = " " * len(initial)
	prompter.notify(
		textwrap.fill(
			text,
			width=width,
			initial_indent=initial,
			subsequent_indent=subsequent,
			break_long_words=False,
			break_on_hyphens=False,
		)
	)


def _print_panel(
	prompter: Prompter,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> None:
	prompter.notify()
	prompter.notify("Question: " + premise_heading(plan.definition))
	prompter.notify("-" * (9 + len(premise_heading(plan.definition))))
	_notify_wrapped(prompter, premise_explanation(plan.definition))
	value_type = plan.definition.value_type
	choices_already_show_values = isinstance(value_type, (BooleanType, EnumType))
	if plan.definition.domain_note and not choices_already_show_values:
		_notify_wrapped(prompter, premise_domain_note(plan.definition), initial="Values: ")
	_notify_wrapped(prompter, plan.explanation)
	if current is not None:
		_notify_wrapped(
			prompter,
			_assessment_summary(plan.definition, current),
			initial="Current answer: ",
		)
	_notify_wrapped(prompter, plan.key, initial="Premise: ")


def _print_explanation(prompter: Prompter, definition: PremiseDefinition) -> None:
	prompter.notify()
	prompter.notify(premise_heading(definition))
	prompter.notify()
	_notify_wrapped(prompter, definition.semantics)
	prompter.notify()
	_notify_wrapped(
		prompter,
		premise_domain_note(definition),
		initial="Admissible values: ",
	)


def _current_assessment(session: AuthoringSession, plan: QuestionPlan) -> Optional[Assessment]:
	return session.entries.get(plan.key)


def _ask_premise(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
) -> str:
	definition = plan.definition
	current = _current_assessment(session, plan)
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return _ask_boolean(prompter, session, plan, current)
	if isinstance(value_type, EnumType):
		return _ask_enum(prompter, session, plan, current)
	if isinstance(value_type, IntegerType):
		return _ask_integer(prompter, session, plan, current)
	if isinstance(value_type, TextType):
		return _ask_text(prompter, session, plan, current)
	if isinstance(value_type, ListType):
		return _ask_list(prompter, session, plan, current)
	if isinstance(value_type, MappingType):
		return _ask_mapping(prompter, session, plan, current)
	raise InteractiveError(
		f"Premise {plan.key!r} has an unsupported value type {type(value_type).__name__}"
	)


def _repeat_panel(
	prompter: Prompter,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> None:
	_print_panel(prompter, plan, current)


def _selection_instruction(prompter: Prompter, enhanced: str, plain: str) -> str:
	"""Return guidance that matches the active prompting implementation."""
	return enhanced if getattr(prompter, "arrow_key_navigation", False) else plain


def _ask_boolean(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	choices = [
		Choice(
			value="true" if value else "false",
			label=label,
			description=description,
		)
		for value, label, description in boolean_option_labels()
	]
	choices.extend(_special_choices())
	default = ACTION_SKIP
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			default = "true" if current.value is True else "false"
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default = ACTION_INAPPLICABLE
	while True:
		_repeat_panel(prompter, plan, current)
		answer = prompter.select(
			premise_prompt(plan.definition),
			choices,
			default=default,
			instruction=_selection_instruction(
				prompter,
				"Up/down to move, Enter to choose.",
				"Type the number of your choice, then press Enter.",
			),
		)
		if answer == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if answer == ACTION_BACK:
			return BACK
		if answer == ACTION_FINISH:
			return FINISH
		if answer == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if answer == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		session.record_exact(plan.key, answer == "true")
		_confirm_answer(prompter, plan.definition, "True" if answer == "true" else "False")
		return ANSWERED


def _ask_enum(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	value_type = plan.definition.value_type
	if not isinstance(value_type, EnumType):
		raise InteractiveError(f"Premise {plan.key!r} is not an enum premise")
	enum_type = value_type.enum_type
	choices = [
		Choice(value=member.name, label=label, description=description)
		for member, label, description in _enum_choices(enum_type)
	]
	choices.extend(_special_choices(include_constrain="Not sure - choose the possible values"))
	default = ACTION_SKIP
	current_members: tuple[Enum, ...] = ()
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			value = current.value
			if isinstance(value, Enum):
				default = value.name
		elif current.kind is AssessmentKind.CONSTRAINED:
			default = ACTION_CONSTRAIN
			constraint = current.constraint
			if isinstance(constraint, ValueSet):
				current_members = tuple(
					value for value in constraint.values if isinstance(value, Enum)
				)
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default = ACTION_INAPPLICABLE
	while True:
		_repeat_panel(prompter, plan, current)
		answer = prompter.select(
			premise_prompt(plan.definition),
			choices,
			default=default,
			instruction=_selection_instruction(
				prompter,
				"Up/down to move, Enter to choose. Typing filters long lists.",
				"Type the number of your choice, then press Enter.",
			),
		)
		if answer == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if answer == ACTION_BACK:
			return BACK
		if answer == ACTION_FINISH:
			return FINISH
		if answer == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if answer == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		if answer == ACTION_CONSTRAIN:
			outcome = _ask_enum_constraint(
				prompter,
				session,
				plan,
				enum_type,
				checked=current_members,
			)
			if outcome is not None:
				return outcome
			continue
		member = enum_type[answer]
		session.record_exact(plan.key, member)
		_confirm_answer(
			prompter,
			plan.definition,
			enum_member_label(enum_type, member),
		)
		return ANSWERED


def _enum_choices(enum_type: type[Enum]) -> list[tuple[Enum, str, str]]:
	return [
		(member, label, description)
		for member, label, description in enum_members_with_guidance(enum_type)
	]


def _ask_enum_constraint(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	enum_type: type[Enum],
	checked: Sequence[Enum] = (),
) -> Optional[str]:
	choices = [
		Choice(value=member.name, label=label, description=description)
		for member, label, description in _enum_choices(enum_type)
	]
	selected = prompter.checkbox(
		"Which values are still possible?",
		choices,
		checked=[member.name for member in checked if isinstance(member, Enum)],
		instruction="Select at least one. This records a set, not an exact value.",
	)
	if not selected:
		prompter.notify("No values were selected; nothing was recorded.")
		return None
	members = tuple(enum_type[name] for name in selected)
	try:
		session.record_constraint(plan.key, ValueSet(members))
	except AuthoringError as error:
		prompter.notify(f"Could not record the answer: {error}")
		return None
	_confirm_answer(
		prompter,
		plan.definition,
		"one of " + ", ".join(enum_member_label(enum_type, member) for member in members),
	)
	return ANSWERED


def _ask_integer(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	mode_choices = [
		_action_choice(ACTION_ANSWER, "Give an exact whole number"),
		_action_choice(ACTION_RANGE, "Not sure - record a range"),
	]
	mode_choices.extend(_special_choices())
	default_value: Optional[int] = None
	default_mode = ACTION_SKIP
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			default_mode = ACTION_ANSWER
			if isinstance(current.value, int) and not isinstance(current.value, bool):
				default_value = current.value
		elif current.kind is AssessmentKind.CONSTRAINED:
			default_mode = ACTION_RANGE
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default_mode = ACTION_INAPPLICABLE
	while True:
		_repeat_panel(prompter, plan, current)
		mode = prompter.select(
			"How would you like to answer?",
			mode_choices,
			default=default_mode,
		)
		if mode == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if mode == ACTION_BACK:
			return BACK
		if mode == ACTION_FINISH:
			return FINISH
		if mode == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if mode == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		if mode == ACTION_RANGE:
			outcome = _ask_integer_constraint(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		minimum, maximum, allowed = _integer_domain(plan.definition)
		value = prompter.integer(
			premise_prompt(plan.definition),
			default=default_value,
			minimum=minimum,
			maximum=maximum,
			allowed=allowed,
			instruction="Leave the line empty to skip this question.",
		)
		if value is None:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		session.record_exact(plan.key, value)
		_confirm_answer(prompter, plan.definition, str(value))
		return ANSWERED


def _integer_domain(
	definition: PremiseDefinition,
) -> tuple[Optional[int], Optional[int], Optional[tuple[int, ...]]]:
	constraint = definition.domain_constraint
	if isinstance(constraint, IntegerRange):
		return constraint.minimum, constraint.maximum, None
	if isinstance(constraint, ValueSet):
		values = tuple(
			value
			for value in constraint.values
			if isinstance(value, int) and not isinstance(value, bool)
		)
		if values:
			return None, None, values
	return None, None, None


def _ask_integer_constraint(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> Optional[str]:
	domain_minimum, domain_maximum, _ = _integer_domain(plan.definition)
	current_minimum: Optional[int] = None
	current_maximum: Optional[int] = None
	if current is not None and current.kind is AssessmentKind.CONSTRAINED:
		constraint = current.constraint
		if isinstance(constraint, IntegerRange):
			current_minimum = constraint.minimum
			current_maximum = constraint.maximum
	minimum = prompter.integer(
		"Lowest possible value",
		default=current_minimum,
		minimum=domain_minimum,
		maximum=domain_maximum,
		instruction="Leave the line empty if there is no lower bound.",
	)
	maximum = prompter.integer(
		"Highest possible value",
		default=current_maximum,
		minimum=domain_minimum,
		maximum=domain_maximum,
		instruction="Leave the line empty if there is no upper bound.",
	)
	if minimum is None and maximum is None:
		prompter.notify("That range allows every integer; nothing was recorded.")
		return None
	if minimum is None:
		minimum = domain_minimum
	if maximum is None:
		maximum = domain_maximum
	if minimum is not None and maximum is not None and minimum > maximum:
		prompter.notify("The lowest value must not exceed the highest value.")
		return None
	try:
		session.record_constraint(plan.key, IntegerRange(minimum, maximum))
	except AuthoringError as error:
		prompter.notify(f"Could not record the answer: {error}")
		return None
	_confirm_answer(
		prompter,
		plan.definition,
		_describe_integer_range(minimum, maximum),
	)
	return ANSWERED


def _describe_integer_range(minimum: Optional[int], maximum: Optional[int]) -> str:
	if minimum is not None and maximum is not None:
		return f"any integer from {minimum} to {maximum}"
	if minimum is not None:
		return f"any integer at least {minimum}"
	if maximum is not None:
		return f"any integer at most {maximum}"
	return "any integer"


def _ask_text(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	mode_choices = [_action_choice(ACTION_ANSWER, "Enter text")]
	mode_choices.extend(_special_choices())
	default_text = ""
	default_mode = ACTION_SKIP
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			default_mode = ACTION_ANSWER
			if isinstance(current.value, str):
				default_text = current.value
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default_mode = ACTION_INAPPLICABLE
	while True:
		_repeat_panel(prompter, plan, current)
		mode = prompter.select(
			"How would you like to answer?",
			mode_choices,
			default=default_mode,
		)
		if mode == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if mode == ACTION_BACK:
			return BACK
		if mode == ACTION_FINISH:
			return FINISH
		if mode == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if mode == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		text = prompter.text(
			premise_prompt(plan.definition),
			default=default_text,
			instruction="Type the text and press Enter.",
		)
		if not text.strip():
			prompter.notify("No text was entered; choose Skip if you want to leave it unknown.")
			continue
		session.record_exact(plan.key, text)
		_confirm_answer(prompter, plan.definition, text)
		return ANSWERED


def _ask_list(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	value_type = plan.definition.value_type
	if not isinstance(value_type, ListType):
		raise InteractiveError(f"Premise {plan.key!r} is not a list")
	if isinstance(value_type.item_type, EnumType):
		return _ask_enum_list(prompter, session, plan, current, value_type.item_type)
	if isinstance(value_type.item_type, IntegerType):
		return _ask_integer_list(prompter, session, plan, current)
	raise InteractiveError(
		f"Premise {plan.key!r} has a list item type the interactive flow does not edit: "
		f"{type(value_type.item_type).__name__}"
	)


def _ask_enum_list(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
	item_type: EnumType,
) -> str:
	enum_type = item_type.enum_type
	mode_choices = [
		_action_choice(ACTION_CHOOSE, "Choose the values that apply"),
		_action_choice(ACTION_EMPTY, "None apply - record an empty list"),
	]
	mode_choices.extend(_special_choices())
	checked: list[str] = []
	default_mode = ACTION_SKIP
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			assert current.value is not None
			checked = [value.name for value in current.value if isinstance(value, Enum)]
			default_mode = ACTION_CHOOSE if checked else ACTION_EMPTY
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default_mode = ACTION_INAPPLICABLE
	while True:
		_repeat_panel(prompter, plan, current)
		mode = prompter.select(
			"How would you like to answer?",
			mode_choices,
			default=default_mode,
		)
		if mode == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if mode == ACTION_BACK:
			return BACK
		if mode == ACTION_FINISH:
			return FINISH
		if mode == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if mode == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		if mode == ACTION_EMPTY:
			session.record_exact(plan.key, tuple())
			_confirm_answer(prompter, plan.definition, "none (an empty list)")
			return ANSWERED
		choices = [
			Choice(value=member.name, label=label, description=description)
			for member, label, description in _enum_choices(enum_type)
		]
		selected = prompter.checkbox(
			premise_prompt(plan.definition),
			choices,
			checked=checked,
			instruction=_selection_instruction(
				prompter,
				"Space toggles a value; Enter confirms the selection.",
				"Type numbers separated by spaces or commas to toggle them, then 'done'.",
			),
		)
		if not selected:
			empty_choice = prompter.select(
				"You selected no values. What does that mean?",
				[
					_action_choice(ACTION_EMPTY, "None apply - record an empty list"),
					_skip_choice(),
					_action_choice(ACTION_CANCEL, "Go back without answering"),
				],
				default=ACTION_EMPTY,
			)
			if empty_choice == ACTION_EMPTY:
				session.record_exact(plan.key, tuple())
				_confirm_answer(prompter, plan.definition, "none (an empty list)")
				return ANSWERED
			if empty_choice == ACTION_SKIP:
				session.record_skip(plan.key)
				_confirm_skip(prompter, plan)
				return SKIPPED
			continue
		members = tuple(enum_type[name] for name in selected)
		session.record_exact(plan.key, members)
		_confirm_answer(
			prompter,
			plan.definition,
			", ".join(enum_member_label(enum_type, member) for member in members),
		)
		return ANSWERED


def _ask_integer_list(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	values: list[int] = []
	default_menu = ACTION_SKIP
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			assert current.value is not None
			values = [
				value
				for value in current.value
				if isinstance(value, int) and not isinstance(value, bool)
			]
			default_menu = ACTION_DONE
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default_menu = ACTION_INAPPLICABLE
	value_type = plan.definition.value_type
	item_minimum = item_maximum = None
	item_allowed: Optional[tuple[int, ...]] = None
	if isinstance(value_type, ListType) and isinstance(value_type.item_type, IntegerType):
		constraint = plan.definition.domain_constraint
		if isinstance(constraint, IntegerRange):
			item_minimum = constraint.minimum
			item_maximum = constraint.maximum
		elif isinstance(constraint, ValueSet):
			allowed_values = tuple(
				value
				for value in constraint.values
				if isinstance(value, int) and not isinstance(value, bool)
			)
			if allowed_values:
				item_allowed = allowed_values
	while True:
		_repeat_panel(prompter, plan, current)
		_summary = ", ".join(str(value) for value in values) if values else "none"
		prompter.notify("Current values: " + _summary)
		menu = [
			_action_choice(ACTION_ADD, "Add a number"),
			_action_choice(ACTION_REMOVE, "Remove the last number"),
			_action_choice(ACTION_DONE, "Finish - use this list"),
		]
		if values:
			menu.append(_action_choice(ACTION_EMPTY, "Clear the list"))
		menu.extend(_special_choices())
		action = prompter.select("What next?", menu, default=default_menu)
		if action == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if action == ACTION_BACK:
			return BACK
		if action == ACTION_FINISH:
			return FINISH
		if action == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if action == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		if action == ACTION_ADD:
			value = prompter.integer(
				"Enter a whole number",
				minimum=item_minimum,
				maximum=item_maximum,
				allowed=item_allowed,
				instruction="Leave the line empty to return to the list menu.",
			)
			if value is not None:
				values.append(value)
				default_menu = ACTION_DONE
			continue
		if action == ACTION_REMOVE:
			if values:
				removed = values.pop()
				prompter.notify(f"Removed {removed}.")
				default_menu = ACTION_DONE
			continue
		if action == ACTION_EMPTY:
			values = []
			default_menu = ACTION_DONE
			continue
		if action == ACTION_DONE:
			if not values:
				empty_choice = prompter.select(
					"The list is empty. What does that mean?",
					[
						_action_choice(ACTION_EMPTY, "Record an empty list"),
						_skip_choice(),
					],
					default=ACTION_EMPTY,
				)
				if empty_choice == ACTION_EMPTY:
					session.record_exact(plan.key, tuple())
					_confirm_answer(prompter, plan.definition, "none (an empty list)")
					return ANSWERED
				session.record_skip(plan.key)
				_confirm_skip(prompter, plan)
				return SKIPPED
			session.record_exact(plan.key, tuple(values))
			_confirm_answer(
				prompter,
				plan.definition,
				", ".join(str(value) for value in values),
			)
			return ANSWERED


def _ask_mapping(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> str:
	value_type = plan.definition.value_type
	if not isinstance(value_type, MappingType):
		raise InteractiveError(f"Premise {plan.key!r} is not a mapping")
	key_enum = value_type.key_type.enum_type
	values: dict[Enum, object] = {}
	default_menu = ACTION_SKIP
	if current is not None:
		if current.kind is AssessmentKind.EXACT:
			assert current.value is not None
			values = {key: value for key, value in current.value.items() if isinstance(key, Enum)}
			default_menu = ACTION_DONE
		elif current.kind is AssessmentKind.INAPPLICABLE:
			default_menu = ACTION_INAPPLICABLE
	while True:
		_repeat_panel(prompter, plan, current)
		_print_mapping(prompter, key_enum, values, value_type.value_type)
		menu = [
			_action_choice(ACTION_ADD, "Add or change an entry"),
		]
		if values:
			menu.append(_action_choice(ACTION_REMOVE, "Remove an entry"))
		menu.append(_action_choice(ACTION_DONE, "Finish - use these entries"))
		menu.extend(_special_choices())
		action = prompter.select("What next?", menu, default=default_menu)
		if action == ACTION_EXPLAIN:
			_print_explanation(prompter, plan.definition)
			continue
		if action == ACTION_BACK:
			return BACK
		if action == ACTION_FINISH:
			return FINISH
		if action == ACTION_SKIP:
			session.record_skip(plan.key)
			_confirm_skip(prompter, plan)
			return SKIPPED
		if action == ACTION_INAPPLICABLE:
			outcome = _ask_inapplicable(prompter, session, plan, current)
			if outcome is not None:
				return outcome
			continue
		if action == ACTION_ADD:
			key_choice = _ask_mapping_key(prompter, key_enum, value_type.value_type, values)
			if key_choice is None:
				continue
			value = _ask_mapping_value(
				prompter,
				key_choice,
				value_type.value_type,
				values.get(key_choice),
			)
			if value is not None:
				values[key_choice] = value
				default_menu = ACTION_DONE
			continue
		if action == ACTION_REMOVE:
			_remove_mapping_entry(prompter, key_enum, values)
			default_menu = ACTION_DONE
			continue
		if action == ACTION_DONE:
			if not values:
				empty_choice = prompter.select(
					"The mapping is empty. What does that mean?",
					[
						_action_choice(ACTION_EMPTY, "Record an empty mapping"),
						_skip_choice(),
					],
					default=ACTION_EMPTY,
				)
				if empty_choice == ACTION_EMPTY:
					session.record_exact(plan.key, {})
					_confirm_answer(prompter, plan.definition, "none (an empty mapping)")
					return ANSWERED
				session.record_skip(plan.key)
				_confirm_skip(prompter, plan)
				return SKIPPED
			session.record_exact(plan.key, dict(values))
			_confirm_answer(
				prompter,
				plan.definition,
				value_summary(plan.definition, dict(values)),
			)
			return ANSWERED


def _print_mapping(
	prompter: Prompter,
	key_enum: type[Enum],
	values: Mapping[Enum, object],
	value_type: PremiseValueType,
) -> None:
	if not values:
		prompter.notify("Current entries: none")
		return
	prompter.notify("Current entries:")
	for key, value in values.items():
		prompter.notify(
			f"  {enum_member_label(key_enum, key)}: {_mapping_value_label(value_type, value)}"
		)


def _mapping_value_label(value_type: PremiseValueType, value: object) -> str:
	if isinstance(value_type, EnumType) and isinstance(value, Enum):
		return enum_member_label(type(value), value)
	return str(value)


def _ask_mapping_key(
	prompter: Prompter,
	key_enum: type[Enum],
	value_type: PremiseValueType,
	values: Mapping[Enum, object],
) -> Optional[Enum]:
	choices = [
		Choice(
			value=member.name,
			label=enum_member_label(key_enum, member)
			+ (
				f" (currently {_mapping_value_label(value_type, values[member])})"
				if member in values
				else ""
			),
			description=enum_member_description(key_enum, member),
		)
		for member in key_enum
	]
	choices.append(
		Choice(
			value=ACTION_CANCEL,
			label="Cancel",
			description=_SPECIAL_DESCRIPTIONS[ACTION_CANCEL],
		)
	)
	selected = prompter.select("Which entry?", choices)
	if selected == ACTION_CANCEL:
		return None
	return key_enum[selected]


def _ask_mapping_value(
	prompter: Prompter,
	key: Enum,
	value_type: PremiseValueType,
	current: Optional[object],
) -> Optional[object]:
	if isinstance(value_type, IntegerType):
		value = prompter.integer(
			f"Value for {key.name.replace('_', ' ').lower()}",
			default=current if isinstance(current, int) else None,
			instruction="Leave the line empty to cancel this entry.",
		)
		return value
	if isinstance(value_type, EnumType):
		choices = [
			Choice(
				value=member.name,
				label=enum_member_label(value_type.enum_type, member),
				description=enum_member_description(value_type.enum_type, member),
			)
			for member in value_type.enum_type
		]
		choices.append(
			Choice(
				value=ACTION_CANCEL,
				label="Cancel",
				description=_SPECIAL_DESCRIPTIONS[ACTION_CANCEL],
			)
		)
		default = current.name if isinstance(current, Enum) else None
		selected = prompter.select("Which value?", choices, default=default)
		if selected == ACTION_CANCEL:
			return None
		return value_type.enum_type[selected]
	raise InteractiveError(
		f"Mapping values of type {type(value_type).__name__} cannot be edited interactively"
	)


def _remove_mapping_entry(
	prompter: Prompter,
	key_enum: type[Enum],
	values: dict[Enum, object],
) -> None:
	choices = [
		Choice(
			value=member.name,
			label=enum_member_label(key_enum, member),
			description=enum_member_description(key_enum, member),
		)
		for member in values
	]
	if not choices:
		return
	choices.append(
		Choice(
			value=ACTION_CANCEL,
			label="Cancel",
			description=_SPECIAL_DESCRIPTIONS[ACTION_CANCEL],
		)
	)
	selected = prompter.select("Which entry should be removed?", choices)
	if selected == ACTION_CANCEL:
		return
	for member in list(values):
		if member.name == selected:
			del values[member]
			prompter.notify(f"Removed {enum_member_label(key_enum, member)}.")
			return


def _ask_inapplicable(
	prompter: Prompter,
	session: AuthoringSession,
	plan: QuestionPlan,
	current: Optional[Assessment],
) -> Optional[str]:
	default_reason = ""
	if current is not None and current.kind is AssessmentKind.INAPPLICABLE:
		default_reason = current.reason or ""
	reason = prompter.text(
		"Why does this premise not apply?",
		default=default_reason,
		instruction=(
			"A non-empty reason is required. It is recorded in the case and shown in the report."
		),
	)
	if not reason.strip():
		prompter.notify("An inapplicable premise needs a reason; nothing was recorded.")
		return None
	try:
		session.record_inapplicable(plan.key, reason.strip())
	except AuthoringError as error:
		prompter.notify(f"Could not record the answer: {error}")
		return None
	_confirm_answer(prompter, plan.definition, "inapplicable - " + reason.strip())
	return INAPPLICABLE


def _confirm_answer(
	prompter: Prompter,
	definition: PremiseDefinition,
	summary: str,
) -> None:
	prompter.notify(f"Recorded {premise_heading(definition)}: {summary}")


def _confirm_skip(prompter: Prompter, plan: QuestionPlan) -> None:
	prompter.notify(
		f"Skipped {premise_heading(plan.definition)}; it stays unknown, not false or zero."
	)


def _ask_required_text(
	prompter: Prompter,
	message: str,
	*,
	default: str = "",
	instruction: Optional[str] = None,
) -> str:
	while True:
		answer = prompter.text(message, default=default, instruction=instruction)
		if answer.strip():
			return answer.strip()
		prompter.notify("Please enter a non-empty answer.")


def _select_engines(
	prompter: Prompter,
	tokens: Sequence[str],
	inferred: Sequence[str],
) -> tuple[str, ...]:
	if tokens:
		return _validate_engine_tokens(tokens)
	if inferred:
		selected = _checkbox_engines(prompter, checked=inferred)
		return _validate_engine_tokens(selected)
	mode = prompter.select(
		"Which traditions should answer?",
		[
			Choice(
				value="starter",
				label="A starter set - Kantian, Utilitarian, Rossian, and Ethics of Care",
				description=(
					"Four traditions with different questions. A good first comparison "
					"and a manageable number of premises."
				),
			),
			Choice(
				value="choose",
				label="Choose traditions myself",
				description="Pick any of the twenty-eight canonical traditions.",
			),
			Choice(
				value="all",
				label="All 28 traditions",
				description=(
					"The full canonical profile. Expect many more questions; shared "
					"premises are asked only once."
				),
			),
		],
	)
	if mode == "starter":
		return STARTER_ENGINE_IDS
	if mode == "all":
		return tuple(registration.contract.engine_id for registration in CANONICAL_ENGINE_REGISTRY)
	selected = _checkbox_engines(prompter, checked=())
	return _validate_engine_tokens(selected)


def _checkbox_engines(
	prompter: Prompter,
	checked: Sequence[str],
) -> tuple[str, ...]:
	choices = [
		Choice(
			value=registration.contract.engine_id,
			label=registration.contract.display_name,
			description=tradition_description(registration.contract),
		)
		for registration in CANONICAL_ENGINE_REGISTRY
	]
	while True:
		selected = prompter.checkbox(
			"Which traditions should answer?",
			choices,
			checked=checked,
			instruction=_selection_instruction(
				prompter,
				"Space toggles a tradition; Enter confirms the selection.",
				"Type numbers separated by spaces or commas to toggle them, then 'done'.",
			),
		)
		if selected:
			return tuple(selected)
		prompter.notify("Select at least one tradition.")


def _validate_engine_tokens(tokens: Sequence[str]) -> tuple[str, ...]:
	try:
		runner = expanded_runner(select=list(tokens))
	except EngineSelectionError as error:
		raise InteractiveError(str(error)) from error
	except ValueError as error:
		raise InteractiveError(str(error)) from error
	return runner.selected_engine_ids


def _runner_for(engine_ids: Sequence[str]) -> MoralEngineRunner:
	try:
		return expanded_runner(select=list(engine_ids))
	except EngineSelectionError as error:
		raise InteractiveError(str(error)) from error
	except ValueError as error:
		raise InteractiveError(str(error)) from error


def _resume_engine_selection(
	prompter: Prompter,
	loaded: LoadedCase,
	tokens: Sequence[str],
) -> tuple[str, ...]:
	if tokens:
		return _validate_engine_tokens(tokens)
	recorded = engine_ids_from_profile(loaded.profile)
	if recorded is not None:
		return _validate_engine_tokens(recorded)
	inferred = _inferred_engines(loaded)
	prompter.notify()
	return _select_engines(prompter, (), inferred)


def _inferred_engines(loaded: LoadedCase) -> tuple[str, ...]:
	assessed = set(loaded.case.entries)
	inferred: list[str] = []
	for registration in CANONICAL_ENGINE_REGISTRY:
		if any(binding.definition.key in assessed for binding in registration.contract.bindings):
			inferred.append(registration.contract.engine_id)
	return tuple(inferred)


def _load_resume_document(path: Path) -> Mapping[str, Any]:
	if not path.is_file():
		raise InteractiveError(f"Resume file not found: {path}")
	_refuse_private_case(path)
	try:
		text = path.read_text(encoding="utf-8")
	except UnicodeDecodeError as error:
		raise InteractiveError(f"{path} is not valid UTF-8: {error}") from error
	except OSError as error:
		raise InteractiveError(f"Could not read {path}: {error}") from error
	try:
		document = json.loads(text)
	except json.JSONDecodeError as error:
		raise InteractiveError(
			f"{path}: invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}"
		) from error
	if not isinstance(document, Mapping):
		raise InteractiveError(f"{path}: a case document must be a JSON object")
	return document


def _refuse_private_case(path: Path) -> None:
	"""Refuse to open the nonpublic suicide regression case by any packaged path."""
	for directory in PACKAGE_CASE_DIRECTORIES:
		private = directory / "suicide.json"
		existence = path_existence(private)
		if existence.state is PathExistence.UNKNOWN:
			raise InteractiveError(
				f"Could not check the private regression case {private}; "
				f"refusing to open the case. {existence.detail}"
			)
		if existence.state is PathExistence.MISSING:
			continue
		relation = path_relation(path, private)
		if relation.relation is PathRelation.UNKNOWN:
			raise InteractiveError(
				f"Could not determine whether {path} is private regression data; "
				f"refusing to open it. {relation.detail}"
			)
		if relation.relation is PathRelation.SAME:
			raise InteractiveError(
				"That case is private regression data and is not available in the "
				"interactive interface."
			)


def _resolve_start_path(
	prompter: Prompter,
	raw_path: Optional[str],
	force: bool,
) -> Optional[Path]:
	"""Resolve the draft path before the session, protecting existing files."""
	if raw_path is None:
		return None
	path = Path(raw_path)
	_refuse_package_path(path)
	if _existing_state(path, "starting the session") is PathExistence.EXISTS and not force:
		choice = prompter.select(
			f"{path} already exists.",
			[
				Choice(
					value="choose",
					label="Choose another file",
					description="Keep the existing file.",
				),
				Choice(
					value="overwrite",
					label="Overwrite it",
					description="Replace the existing file with this case.",
				),
				Choice(
					value="none",
					label="Continue without saving a draft",
					description="You can still save at the end.",
				),
			],
		)
		if choice == "choose":
			replacement = prompter.text(
				"New case file",
				default=str(path),
				instruction="Enter a different path.",
			)
			if not replacement.strip() or replacement.strip() == str(path):
				prompter.notify("No different file was chosen; continuing without a draft.")
				return None
			return _resolve_start_path(prompter, replacement.strip(), force=False)
		if choice == "overwrite":
			return path
		return None
	return path


def _save_case_and_report(
	prompter: Prompter,
	options: InteractiveOptions,
	session: AuthoringSession,
	state: _RunState,
) -> bool:
	case_path = state.case_path
	if case_path is None:
		raw = prompter.text(
			"Case file",
			default=_slugify(session.label) + ".json",
			instruction="Enter the file to write; leave it empty to cancel.",
		)
		if not raw.strip():
			prompter.notify("No case file was chosen.")
			return False
		case_path = Path(raw.strip())
		_refuse_package_path(case_path)

	if (
		_existing_state(case_path, "saving the case") is PathExistence.EXISTS
		and not options.force
		and not _is_resume_target(options, case_path)
		and (case_path != state.case_path or not state.case_path_preexisting)
	):
		confirmed = _confirm_overwrite(prompter, case_path)
		if confirmed is None:
			return False
		case_path = confirmed

	report_path = _choose_report_path(prompter, options, case_path)
	if report_path is not None and _same_path(case_path, report_path):
		raise InteractiveError("The report must be written to a different file from the case.")
	report_text: Optional[str] = None
	if report_path is not None:
		result = session.evaluate()
		report = build_evaluation_report(result)
		report_text = _render_report_for_file(report, options)

	try:
		_write_case(case_path, session)
	except (OSError, InteractiveError) as error:
		prompter.notify(f"Could not write the case: {error}")
		return False

	if report_path is not None and report_text is not None:
		try:
			_write_text(report_path, report_text)
		except (OSError, InteractiveError) as error:
			prompter.notify(f"The case was saved, but the report could not be written: {error}")
			report_path = None
	state.case_path = case_path
	state.report_path = report_path
	prompter.notify()
	prompter.notify(f"Saved case: {case_path}")
	if report_path is not None:
		prompter.notify(f"Saved report: {report_path}")
	_show_next_commands(prompter, case_path, session)
	return True


def _same_path(first: Path, second: Path) -> bool:
	"""Return whether two paths name the same file, following aliases.

	If the operating system prevents the identity from being established,
	this raises rather than reporting that the paths are different.
	"""
	relation = path_relation(first, second)
	if relation.relation is PathRelation.UNKNOWN:
		raise InteractiveError(
			f"Could not determine whether {first} and {second} are the same file; "
			f"refusing to write. {relation.detail}"
		)
	return relation.relation is PathRelation.SAME


def _is_resume_target(options: InteractiveOptions, case_path: Path) -> bool:
	if options.resume is None:
		return False
	relation = path_relation(Path(options.resume), case_path)
	if relation.relation is PathRelation.UNKNOWN:
		raise InteractiveError(
			f"Could not determine whether {case_path} is the resume file; "
			f"refusing to overwrite it. {relation.detail}"
		)
	return relation.relation is PathRelation.SAME


def _confirm_overwrite(prompter: Prompter, path: Path) -> Optional[Path]:
	choice = prompter.select(
		f"{path} already exists.",
		[
			Choice(
				value="choose",
				label="Choose another file",
				description="Keep the existing file.",
			),
			Choice(
				value="overwrite",
				label="Overwrite it",
				description="Replace the existing file.",
			),
			Choice(
				value="cancel",
				label="Cancel saving",
				description="Return to the menu without writing.",
			),
		],
	)
	if choice == "cancel":
		return None
	if choice == "overwrite":
		return path
	replacement = prompter.text(
		"New file",
		default=str(path),
		instruction="Enter a different path.",
	)
	if not replacement.strip() or replacement.strip() == str(path):
		prompter.notify("No different file was chosen.")
		return None
	replacement_path = Path(replacement.strip())
	_refuse_package_path(replacement_path)
	if _existing_state(replacement_path, "choosing a replacement file") is PathExistence.EXISTS:
		return _confirm_overwrite(prompter, replacement_path)
	return replacement_path


def _choose_report_path(
	prompter: Prompter,
	options: InteractiveOptions,
	case_path: Path,
) -> Optional[Path]:
	if options.report is not None:
		report_path = Path(options.report)
		_refuse_package_path(report_path)
		if (
			_existing_state(report_path, "choosing the report file") is PathExistence.EXISTS
			and not options.force
		):
			return _confirm_overwrite(prompter, report_path)
		return report_path
	default = _default_report_path(case_path, options.report_format)
	choice = prompter.select(
		"Save the evaluation report as well?",
		[
			Choice(
				value="yes",
				label=f"Yes - {default}",
				description="Write a persistent record next to the case.",
			),
			Choice(
				value="no",
				label="No - only the case",
				description="The report was already shown in the terminal.",
			),
		],
	)
	if choice == "no":
		return None
	if (
		_existing_state(default, "choosing the report file") is PathExistence.EXISTS
		and not options.force
	):
		return _confirm_overwrite(prompter, default)
	return default


def _default_report_path(case_path: Path, report_format: str) -> Path:
	extension = {"text": ".txt", "markdown": ".md", "json": ".json"}[report_format]
	return case_path.with_suffix("").with_name(case_path.stem + ".report" + extension)


def _render_report_for_file(report: EvaluationReport, options: InteractiveOptions) -> str:
	if options.report_format == "json":
		return reporting.render_json(report_document(report))
	if options.report_format == "markdown":
		return render_markdown(report, options.detail)
	return render_text(report, options.detail)


def _write_case(path: Path, session: AuthoringSession) -> None:
	document = session.case_document()
	_write_text(path, reporting.render_json(document))


def _recover_draft(prompter: Prompter, state: _RunState) -> None:
	"""Save a cancellation draft without bypassing existing-file protection."""
	session = state.session
	path = state.case_path
	if session is None or path is None:
		return
	try:
		_refuse_package_path(path)
		path_exists = _existing_state(path, "saving the draft") is PathExistence.EXISTS
	except (OSError, InteractiveError) as error:
		prompter.notify(f"Could not safely save the draft: {error}")
		return
	if path_exists and not state.case_path_preexisting and not state.case_path_is_resume_target:
		prompter.notify(
			f"Not overwriting {path}: it appeared after the session started. "
			"Use the save menu to replace it explicitly."
		)
		return
	try:
		_write_case(path, session)
	except (OSError, InteractiveError) as error:
		prompter.notify(f"Could not save the draft: {error}")
	else:
		prompter.notify(f"Draft saved to {path}")


def _write_text(path: Path, text: str) -> None:
	"""Write through a unique temporary sibling and an atomic replace.

	The temporary file is created with ``mkstemp`` so another process cannot
	predict, pre-create, or symlink its name. A new file receives owner-only
	permissions; an existing file keeps its mode across the replacement.
	"""
	_refuse_package_path(path)
	parent = path.parent
	if not parent.exists():
		raise InteractiveError(f"The directory does not exist: {parent}")
	existing_mode: Optional[int] = None
	try:
		existing_mode = os.stat(path).st_mode & 0o777
	except FileNotFoundError:
		existing_mode = None
	except OSError as error:
		raise InteractiveError(f"Could not inspect {path} before writing: {error}") from error
	descriptor = -1
	temporary_name = ""
	try:
		descriptor, temporary_name = tempfile.mkstemp(
			prefix=f".{path.name}.",
			suffix=".tmp",
			dir=str(parent),
		)
		with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
			descriptor = -1
			handle.write(text)
			handle.flush()
			os.fsync(handle.fileno())
		if existing_mode is not None:
			os.chmod(temporary_name, existing_mode)
		os.replace(temporary_name, path)
	except OSError:
		if descriptor >= 0:
			try:
				os.close(descriptor)
			except OSError:
				pass
		if temporary_name:
			try:
				os.unlink(temporary_name)
			except OSError:
				pass
		raise


def _is_package_path(path: Path) -> bool:
	"""Return whether a path would replace package data.

	Package data includes a direct child of an installed case directory and
	any symbolic-link or hard-link alias of a packaged case. If that identity
	cannot be established, this raises rather than returning ``False``.
	"""
	try:
		resolved = path.resolve()
	except (OSError, RuntimeError) as error:
		raise InteractiveError(
			f"Could not resolve {path} to check whether it is package data; "
			f"refusing to write. {error}"
		) from error
	for directory in PACKAGE_CASE_DIRECTORIES:
		try:
			directory_resolved = directory.resolve()
		except (OSError, RuntimeError) as error:
			raise InteractiveError(
				f"Could not resolve the package case directory {directory}: {error}"
			) from error
		if resolved.parent == directory_resolved:
			return True
		try:
			case_paths = packaged_json_files(directory)
		except FileSafetyError as error:
			raise InteractiveError(
				f"Could not check the packaged cases before writing: {error}"
			) from error
		for case_path in case_paths:
			relation = path_relation(path, case_path)
			if relation.relation is PathRelation.UNKNOWN:
				raise InteractiveError(
					f"Could not determine whether {path} would replace package data; "
					f"refusing to write. {relation.detail}"
				)
			if relation.relation is PathRelation.SAME:
				return True
	return False


def _refuse_package_path(path: Path) -> None:
	if _is_package_path(path):
		raise InteractiveError(f"Refusing to write {path}: it would replace package data.")


def _show_next_commands(
	prompter: Prompter,
	case_path: Path,
	session: AuthoringSession,
) -> None:
	engine_flags = " ".join(f"--engine {engine_id}" for engine_id in session.selected_engine_ids)
	quoted_path = shlex.quote(str(case_path))
	prompter.notify()
	prompter.notify("Run it again with:")
	prompter.notify(f"  morals run {quoted_path} {engine_flags}")
	prompter.notify("Validate it with:")
	prompter.notify(f"  morals validate {quoted_path} {engine_flags}")


def _status_line(session: AuthoringSession) -> str:
	progress = session.progress()
	determinate = progress.determinate
	non_determinate = progress.non_determinate
	if progress.determined == progress.total_engines:
		if non_determinate == 0:
			return (
				f"All {progress.total_engines} selected traditions returned a determinate "
				"judgment from the premises supplied. Determined does not mean that no "
				"other fact could matter."
			)
		return (
			f"{determinate} of {progress.total_engines} traditions returned a determinate "
			f"judgment; {non_determinate} returned a non-determinate result such as "
			"insufficient information. The report keeps them separate."
		)
	if progress.determined == 0:
		return (
			"No selected tradition has returned a result yet. You can keep answering, or "
			"save the incomplete case as a legitimate result."
		)
	if non_determinate:
		return (
			f"{progress.determined} of {progress.total_engines} traditions returned a "
			f"result ({determinate} determinate, {non_determinate} non-determinate). "
			"Still open: " + ", ".join(progress.undetermined_names) + "."
		)
	return (
		f"{progress.determined} of {progress.total_engines} traditions returned a result. "
		"Still open: " + ", ".join(progress.undetermined_names) + "."
	)


def _slugify(text: str) -> str:
	characters: list[str] = []
	previous_underscore = False
	for character in text.lower():
		if character.isalnum():
			characters.append(character)
			previous_underscore = False
		elif not previous_underscore:
			characters.append("_")
			previous_underscore = True
	slug = "".join(characters).strip("_")
	return slug or "my_case"


__all__ = [
	"EXIT_CANCELLED",
	"InteractiveError",
	"InteractiveOptions",
	"run_interactive",
]
