# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The authoring session's adaptive, typed, and resumable behavior."""

import pytest

from morals.adapters.case_document import parse_case_document
from morals.application.authoring import (
	INTERACTIVE_PROFILE_PREFIX,
	AuthoringError,
	AuthoringSession,
	canonical_premise_definitions,
	engine_ids_from_profile,
	interactive_profile_identifier,
	session_from_loaded_case,
)
from morals.philosophy.assessment import AssessmentKind
from morals.philosophy.contracts import IntegerRange
from morals.philosophy.engine import DecisionStatus
from morals.philosophy.expanded_registry import expanded_runner
from morals.philosophy.premises import DutyType
from morals.philosophy.traditions.rossian import DutyDegree
from morals.philosophy.values import JudgmentStatus


def _session(*engine_ids: str) -> AuthoringSession:
	return AuthoringSession(
		"authoring_test",
		"A person considers whether to break a promise to help a stranger.",
		expanded_runner(select=list(engine_ids)),
	)


def test_an_absent_premise_stays_unknown() -> None:
	session = _session("kantian")
	plan = session.next_question()
	assert plan is not None
	assert plan.key == "kantian.maxim_fails_conception"
	assert plan.engine_ids == ("kantian",)
	decision = session.evaluate().decision("kantian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert "kantian.maxim_fails_conception" in decision.missing
	assert session.entries == {}


def test_a_decisive_partial_judgment_ends_the_engine_questions() -> None:
	session = _session("kantian")
	before = session.next_question()
	assert before is not None
	session.record_exact(before.key, True)
	decision = session.evaluate().decision("kantian")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is not None
	assert session.next_question() is None
	progress = session.progress()
	assert progress.determined == 1
	assert progress.engines[0].partial_basis is True


def test_a_false_boolean_is_an_exact_answer_not_a_default() -> None:
	session = _session("kantian")
	session.record_exact("kantian.maxim_fails_conception", False)
	assessment = session.entries["kantian.maxim_fails_conception"]
	assert assessment.kind is AssessmentKind.EXACT
	assert assessment.value is False
	assert session.evaluate().decision("kantian").status is DecisionStatus.UNDETERMINED


def test_skipping_removes_the_answer_and_rotates_the_question() -> None:
	session = _session("utilitarian")
	first = session.next_question()
	assert first is not None
	# A skip on a premise with no recorded answer rotates it behind the others.
	session.record_skip(first.key)
	assert first.key not in session.entries
	assert first.key in session.skipped_order
	next_plan = session.next_question()
	assert next_plan is not None
	assert next_plan.key != first.key


def test_an_empty_list_is_distinct_from_a_skipped_premise() -> None:
	session = _session("rossian")
	session.record_exact("duty_assessment.duties_upheld", tuple())
	assessment = session.entries["duty_assessment.duties_upheld"]
	assert assessment.kind is AssessmentKind.EXACT
	assert assessment.value == ()
	document = session.case_document()
	assert document["premises"]["duty_assessment.duties_upheld"] == {"value": []}
	# The untouched violated list remains absent, not empty.
	assert "duty_assessment.duties_violated" not in document["premises"]


def test_an_empty_mapping_is_distinct_from_a_skipped_premise() -> None:
	session = _session("rossian")
	session.record_exact("rossian.upheld_degrees", {})
	document = session.case_document()
	assert document["premises"]["rossian.upheld_degrees"] == {"value": {}}
	assert "rossian.violated_degrees" not in document["premises"]


def test_constrained_and_inapplicable_entries_round_trip() -> None:
	session = _session("rawlsian", "kantian")
	session.record_constraint(
		"rawlsian.least_advantaged_position",
		IntegerRange(10, 20),
	)
	session.record_inapplicable(
		"kantian.motive",
		"The case does not report the agent's motive.",
	)
	document = session.case_document()
	assert document["premises"]["rawlsian.least_advantaged_position"] == {
		"constraint": {
			"kind": "integer_range",
			"minimum": 10,
			"maximum": 20,
		}
	}
	assert document["premises"]["kantian.motive"] == {
		"inapplicable": "The case does not report the agent's motive."
	}
	loaded = session_from_loaded_case(
		parse_case_document(document, canonical_premise_definitions()),
		session.runner,
	)
	assert loaded.entries["rawlsian.least_advantaged_position"].kind is AssessmentKind.CONSTRAINED
	assert loaded.entries["kantian.motive"].kind is AssessmentKind.INAPPLICABLE


def test_a_skipped_shared_premise_yields_to_unskipped_premises() -> None:
	session = _session("natural_law", "jain", "rossian")
	shared = session.next_question()
	assert shared is not None
	assert shared.key == "shared.less_harmful_alternative_available"
	assert shared.engine_ids == ("natural_law", "jain")
	session.record_skip(shared.key)
	next_plan = session.next_question()
	assert next_plan is not None
	assert next_plan.key != shared.key
	assert next_plan.key not in session.skipped_order
	# Every unskipped question is offered before the skipped shared one returns.
	for _ in range(30):
		plan = session.next_question()
		assert plan is not None
		if plan.key == shared.key:
			break
		assert plan.key not in session.skipped_order
		session.record_skip(plan.key)
	else:
		raise AssertionError("the skipped shared premise never returned")
	assert session.all_remaining_questions_skipped() is True


def test_a_shared_premise_is_asked_once_for_both_engines() -> None:
	session = _session("natural_law", "jain")
	plan = session.next_question()
	assert plan is not None
	assert plan.key == "shared.less_harmful_alternative_available"
	assert plan.engine_ids == ("natural_law", "jain")
	session.record_exact(plan.key, True)
	next_plan = session.next_question()
	assert next_plan is not None
	assert next_plan.key != plan.key


def test_finite_minimax_is_used_when_the_contract_has_natural_finite_domains() -> None:
	session = _session("kantian")
	plan = session.next_question()
	assert plan is not None
	assert plan.basis == "mathematical"
	assert "minimax" in plan.explanation


def test_open_ended_contracts_fall_back_to_deterministic_selection() -> None:
	session = _session("utilitarian")
	plan = session.next_question()
	assert plan is not None
	assert plan.basis == "deterministic"


def test_the_case_document_round_trips_to_a_resumed_session() -> None:
	session = _session("kantian", "rossian")
	session.record_exact("kantian.maxim_fails_conception", True)
	session.record_exact("duty_assessment.duties_upheld", (DutyType.BENEFICENCE,))
	session.record_exact("duty_assessment.duties_violated", (DutyType.FIDELITY,))
	session.record_exact(
		"rossian.upheld_degrees",
		{DutyType.BENEFICENCE: DutyDegree.MODERATE},
	)
	session.record_exact(
		"rossian.violated_degrees",
		{DutyType.FIDELITY: DutyDegree.MODERATE},
	)
	document = session.case_document()
	assert document["profile"] == "interactive:kantian,rossian"
	loaded = parse_case_document(document, canonical_premise_definitions())
	resumed = session_from_loaded_case(loaded, session.runner)
	assert resumed.label == session.label
	assert resumed.action == session.action
	assert dict(resumed.entries) == dict(session.entries)
	assert resumed.case_document() == document


def test_resumed_citations_are_preserved_until_their_premise_is_skipped() -> None:
	document = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "cited_case",
		"action": "A cited action.",
		"premises": {"kantian.maxim_fails_conception": {"value": True}},
		"citations": {"kantian.maxim_fails_conception": ["case-source-1"]},
		"profile": "interactive:kantian",
	}
	loaded = parse_case_document(document, canonical_premise_definitions())
	session = session_from_loaded_case(loaded, expanded_runner(select=["kantian"]))
	saved = session.case_document()
	assert saved["citations"] == {"kantian.maxim_fails_conception": ["case-source-1"]}
	session.record_skip("kantian.maxim_fails_conception")
	assert "citations" not in session.case_document()


def test_interactive_profile_identifiers_round_trip() -> None:
	identifier = interactive_profile_identifier(("kantian", "rossian"))
	assert identifier == INTERACTIVE_PROFILE_PREFIX + "kantian,rossian"
	assert engine_ids_from_profile(identifier) == ("kantian", "rossian")
	assert engine_ids_from_profile("canonical") is None
	assert engine_ids_from_profile(None) is None
	with pytest.raises(AuthoringError):
		interactive_profile_identifier(())
	with pytest.raises(AuthoringError):
		interactive_profile_identifier(("not_an_engine",))


def test_an_invalid_value_is_refused_immediately() -> None:
	session = _session("kantian")
	with pytest.raises(AuthoringError):
		session.record_exact("kantian.maxim_fails_conception", "yes")
	with pytest.raises(AuthoringError):
		session.record_inapplicable("kantian.motive", " ")
	with pytest.raises(AuthoringError):
		session.record_exact("not.a.premise", True)


def test_a_skipped_answer_can_still_be_revisited() -> None:
	session = _session("kantian")
	plan = session.next_question()
	assert plan is not None
	session.record_skip(plan.key)
	assert plan.key in session.skipped_order
	assert session.next_question() is not None
	revisit = session.plan_for(plan.key)
	assert revisit.key == plan.key
	assert revisit.explanation == "You chose to revise this answer."


def test_all_remaining_questions_can_be_skipped_without_looping() -> None:
	session = _session("kantian")
	for _ in range(12):
		if session.all_remaining_questions_skipped():
			break
		plan = session.next_question()
		assert plan is not None
		session.record_skip(plan.key)
	assert session.all_remaining_questions_skipped() is True
	assert session.remaining_missing_keys()
	assert set(session.remaining_missing_keys()) == set(session.skipped_order)


def test_progress_does_not_count_an_undetermined_engine_as_determined() -> None:
	session = _session("kantian", "rawlsian")
	progress = session.progress()
	assert progress.total_engines == 2
	assert progress.determined == 0
	assert progress.undetermined_names == ("Kantian", "Rawlsian")


def test_an_inapplicable_premise_is_not_a_verdict() -> None:
	session = _session("kantian")
	for key in (
		"kantian.maxim_fails_conception",
		"kantian.maxim_fails_will",
		"kantian.omission_fails_conception",
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
	):
		session.record_exact(key, False)
	session.record_inapplicable("kantian.motive", "The case reports no motive.")
	decision = session.evaluate().decision("kantian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.judgment_status is JudgmentStatus.INAPPLICABLE
	assert decision.value is None


def test_a_non_determinate_result_is_not_counted_as_a_determinate_judgment() -> None:
	session = _session("rossian")
	session.record_exact("duty_assessment.duties_upheld", tuple())
	session.record_exact("duty_assessment.duties_violated", tuple())
	session.record_exact("rossian.upheld_degrees", {})
	session.record_exact("rossian.violated_degrees", {})
	progress = session.progress()
	assert progress.determined == 1
	assert progress.determinate == 0
	assert progress.non_determinate == 1
	assert progress.engines[0].judgment_status is JudgmentStatus.INSUFFICIENT_INFORMATION


def test_partial_judgment_is_not_a_full_determination_claim() -> None:
	session = _session("kantian", "rawlsian")
	session.record_exact("kantian.maxim_fails_conception", True)
	progress = session.progress()
	kantian = progress.engines[0]
	rawlsian = progress.engines[1]
	assert kantian.partial_basis is True
	assert rawlsian.determined is False
	assert progress.determined == 1
