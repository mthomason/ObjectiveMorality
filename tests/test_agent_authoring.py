# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The public JSON authoring helper drives the same session as the CLI."""

import copy
import json
import time

import pytest

from morals import (
	AUTHORING_PROTOCOL_VERSION,
	DEFAULT_ENGINE_REGISTRY,
	STARTER_ENGINE_IDS,
	AgentAuthoringError,
	advance_agent_authoring,
	load_public_document_case,
	start_agent_authoring,
)


def _valid_answer(question: dict[str, object]) -> dict[str, object]:
	"""Return one valid exact answer for a returned question document."""
	domain = question["answer_domain"]
	assert isinstance(domain, dict)
	kind = domain["kind"]
	key = question["key"]
	if kind == "boolean":
		return {"key": key, "value": True}
	if kind == "enum":
		return {"key": key, "value": domain["values"][0]}
	if kind == "integer":
		minimum = domain.get("minimum")
		return {"key": key, "value": minimum if minimum is not None else 0}
	if kind == "text":
		return {"key": key, "value": "A supplied textual premise."}
	if kind == "list":
		return {"key": key, "value": []}
	if kind == "mapping":
		return {"key": key, "value": {}}
	raise AssertionError(f"unexpected answer domain {kind!r}")


def test_start_discloses_the_starter_set_and_returns_one_question() -> None:
	turn = start_agent_authoring("A promised refund was issued before checking the order.")

	assert turn["schema_version"] == AUTHORING_PROTOCOL_VERSION
	assert turn["selection"]["engine_ids"] == list(STARTER_ENGINE_IDS)
	assert turn["selection"]["defaulted_from_starter_set"] is True
	assert turn["document"]["format"] == "objective-morality-case"
	assert turn["document"]["profile"].startswith("interactive:")
	assert turn["skipped"] == []
	assert turn["progress"]["answered"] == 0
	assert turn["progress"]["total_engines"] == len(STARTER_ENGINE_IDS)
	assert turn["warnings"]
	assert "starter set" in turn["warnings"][0]
	question = turn["question"]
	assert question is not None
	assert set(question) >= {
		"key",
		"title",
		"description",
		"prompt",
		"domain_note",
		"premise",
		"answer_domain",
		"answer_forms",
		"required_by",
		"basis",
		"explanation",
	}
	assert question["answer_forms"] == ["value", "constraint", "inapplicable", "skip", "remove"]
	assert question["required_by"]
	assert turn["stop"] is None


def test_explicit_engines_override_the_starter_set() -> None:
	turn = start_agent_authoring(
		"A clinic discloses a diagnosis to an adult child.",
		label="disclosure",
		engine_ids=["kantian", "rawlsian"],
	)
	assert turn["selection"]["engine_ids"] == ["kantian", "rawlsian"]
	assert turn["selection"]["defaulted_from_starter_set"] is False
	assert turn["warnings"] == []
	assert turn["document"]["label"] == "disclosure"
	assert turn["question"] is not None
	assert set(turn["question"]["required_by"]) <= {"kantian", "rawlsian"}


def test_answer_records_the_exact_value_and_returns_the_next_question() -> None:
	turn = start_agent_authoring("An assistant promises a refund.", engine_ids=["utilitarian"])
	question = turn["question"]
	assert question is not None
	answer = _valid_answer(question)
	next_turn = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer=answer,
	)

	assert next_turn["answered_key"] == question["key"]
	assert next_turn["document"]["premises"][question["key"]] == {"value": answer["value"]}
	assert next_turn["progress"]["answered"] == 1
	assert next_turn["document"] != turn["document"]


def test_skip_is_carried_separately_and_can_be_revisited() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	question = turn["question"]
	assert question is not None
	skipped_turn = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer={"key": question["key"], "skip": True},
	)

	assert question["key"] in skipped_turn["skipped"]
	assert question["key"] not in skipped_turn["document"]["premises"]
	assert skipped_turn["progress"]["answered"] == 0
	assert skipped_turn["question"] is not None
	assert skipped_turn["question"]["key"] != question["key"]

	revisited = advance_agent_authoring(
		skipped_turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=skipped_turn["skipped"],
		answer=_valid_answer(question),
	)
	assert question["key"] in revisited["document"]["premises"]
	assert question["key"] not in revisited["skipped"]


def test_a_skip_cannot_remove_a_confirmed_answer() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	question = turn["question"]
	assert question is not None
	answered = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer=_valid_answer(question),
	)
	confirmed_key = question["key"]
	assert confirmed_key in answered["document"]["premises"]

	with pytest.raises(AgentAuthoringError) as conflict:
		advance_agent_authoring(
			answered["document"],
			engine_ids=["utilitarian"],
			skipped_keys=answered["skipped"],
			answer={"key": confirmed_key, "skip": True},
		)
	assert conflict.value.code == "skip_conflicts_with_answer"
	assert conflict.value.field == "answer.key"
	assert conflict.value.details["actions"] == ["revise", "remove"]

	# The rejected skip changed nothing: continuing from the same document still
	# carries the confirmed assessment.
	continued = advance_agent_authoring(
		answered["document"],
		engine_ids=["utilitarian"],
		skipped_keys=answered["skipped"],
	)
	assert confirmed_key in continued["document"]["premises"]
	assert confirmed_key not in continued["skipped"]
	assert continued["progress"]["answered"] == 1


def test_skip_conflict_covers_constrained_and_inapplicable_answers() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	constrained = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer={
			"key": "consequences.net_utility",
			"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10},
		},
	)
	with pytest.raises(AgentAuthoringError) as constrained_conflict:
		advance_agent_authoring(
			constrained["document"],
			engine_ids=["utilitarian"],
			skipped_keys=constrained["skipped"],
			answer={"key": "consequences.net_utility", "skip": True},
		)
	assert constrained_conflict.value.code == "skip_conflicts_with_answer"
	assert constrained["document"]["premises"]["consequences.net_utility"] == {
		"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10}
	}

	inapplicable = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer={
			"key": "utilitarian.comparison_completeness",
			"inapplicable": "The feasible alternatives are not enumerated in this case.",
		},
	)
	with pytest.raises(AgentAuthoringError) as inapplicable_conflict:
		advance_agent_authoring(
			inapplicable["document"],
			engine_ids=["utilitarian"],
			skipped_keys=inapplicable["skipped"],
			answer={"key": "utilitarian.comparison_completeness", "skip": True},
		)
	assert inapplicable_conflict.value.code == "skip_conflicts_with_answer"
	assert inapplicable["document"]["premises"]["utilitarian.comparison_completeness"] == {
		"inapplicable": "The feasible alternatives are not enumerated in this case."
	}


def test_only_skipped_questions_offer_revisit_or_finish() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["rossian"])
	for _ in range(20):
		question = turn["question"]
		if question is None:
			break
		turn = advance_agent_authoring(
			turn["document"],
			engine_ids=["rossian"],
			skipped_keys=turn["skipped"],
			answer={"key": question["key"], "skip": True},
		)
		if turn["stop"] is not None:
			break

	assert turn["question"] is None
	assert turn["stop"] is not None
	assert turn["stop"]["reason"] == "all_remaining_questions_skipped"
	assert turn["stop"]["actions"] == ["revisit", "finish"]
	assert set(turn["skipped"]) == set(turn["progress"]["engines"][0]["unresolved"])

	finished = advance_agent_authoring(
		turn["document"],
		engine_ids=["rossian"],
		skipped_keys=turn["skipped"],
		finish=True,
	)
	assert finished["question"] is None
	assert finished["stop"]["reason"] == "finished_by_client"
	assert finished["document"] == turn["document"]


def test_constraint_only_state_offers_revision_or_finish() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["kantian"])
	for _ in range(20):
		question = turn["question"]
		if question is None:
			break
		domain = question["answer_domain"]
		if domain["type"] == "boolean":
			values = [False, True]
		elif domain["type"] == "enum":
			values = domain["values"]
		else:
			raise AssertionError(domain["type"])
		turn = advance_agent_authoring(
			turn["document"],
			engine_ids=["kantian"],
			skipped_keys=turn["skipped"],
			answer={
				"key": question["key"],
				"constraint": {"kind": "value_set", "values": values},
			},
		)
	assert turn["question"] is None
	assert turn["stop"]["reason"] == "unresolved_non_exact_premises"
	assert turn["stop"]["actions"] == ["revise", "finish"]
	assert turn["stop"]["constrained"]
	assert turn["progress"]["determined"] == 0


def test_revision_replaces_an_answer_and_remove_clears_it() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	question = turn["question"]
	assert question is not None
	first = _valid_answer(question)
	answered = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=[],
		answer=first,
	)
	replacement = _valid_answer(question)
	if isinstance(replacement["value"], bool):
		replacement["value"] = not replacement["value"]
	elif isinstance(replacement["value"], int):
		replacement["value"] = int(replacement["value"]) + 1
	elif isinstance(replacement["value"], str) and question["answer_domain"]["kind"] == "enum":
		values = question["answer_domain"]["values"]
		replacement["value"] = values[1]
	else:
		pytest.skip("this question has no second distinct value")
	revised = advance_agent_authoring(
		answered["document"],
		engine_ids=["utilitarian"],
		skipped_keys=answered["skipped"],
		answer=replacement,
	)
	assert revised["document"]["premises"][question["key"]] == {"value": replacement["value"]}

	cleared = advance_agent_authoring(
		revised["document"],
		engine_ids=["utilitarian"],
		skipped_keys=revised["skipped"],
		answer={"key": question["key"], "remove": True},
	)
	assert question["key"] not in cleared["document"]["premises"]
	assert cleared["progress"]["answered"] == 0


def test_constraints_and_inapplicability_are_recorded() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	document = turn["document"]
	constrained = advance_agent_authoring(
		document,
		engine_ids=["utilitarian"],
		skipped_keys=[],
		answer={
			"key": "consequences.net_utility",
			"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10},
		},
	)
	assert constrained["document"]["premises"]["consequences.net_utility"] == {
		"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10}
	}

	inapplicable = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=[],
		answer={
			"key": "utilitarian.comparison_completeness",
			"inapplicable": "The feasible alternatives are not enumerated in this case.",
		},
	)
	assert inapplicable["document"]["premises"]["utilitarian.comparison_completeness"] == {
		"inapplicable": "The feasible alternatives are not enumerated in this case."
	}


def test_a_stale_answer_is_rejected_after_a_partial_verdict() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["kantian"])
	decided = advance_agent_authoring(
		turn["document"],
		engine_ids=["kantian"],
		skipped_keys=turn["skipped"],
		answer={"key": "kantian.maxim_fails_conception", "value": True},
	)
	assert decided["progress"]["determined"] == 1
	with pytest.raises(AgentAuthoringError) as stale:
		advance_agent_authoring(
			decided["document"],
			engine_ids=["kantian"],
			skipped_keys=decided["skipped"],
			answer={"key": "kantian.motive", "value": "DUTY"},
		)
	assert stale.value.code == "stale_answer"


def test_skip_conflict_not_answered_and_invalid_documents_are_rejected() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	question = turn["question"]
	assert question is not None
	answered = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer=_valid_answer(question),
	)
	with pytest.raises(AgentAuthoringError) as conflict:
		advance_agent_authoring(
			answered["document"],
			engine_ids=["utilitarian"],
			skipped_keys=[question["key"]],
		)
	assert conflict.value.code == "skip_conflicts_with_answer"

	with pytest.raises(AgentAuthoringError) as not_answered:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			skipped_keys=turn["skipped"],
			answer={"key": "consequences.net_utility", "remove": True},
		)
	assert not_answered.value.code == "not_answered"

	with pytest.raises(AgentAuthoringError) as bad_profile:
		advance_agent_authoring(
			{**turn["document"], "profile": "interactive:not_an_engine"},
			engine_ids=["utilitarian"],
		)
	assert bad_profile.value.code == "invalid_document_profile"

	with pytest.raises(AgentAuthoringError) as bad_action:
		start_agent_authoring("")
	assert bad_action.value.code == "invalid_action"

	with pytest.raises(AgentAuthoringError) as bad_label:
		start_agent_authoring("A promised refund.", label="")
	assert bad_label.value.code == "invalid_label"


def test_invalid_and_stale_answers_are_rejected_with_codes() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])

	with pytest.raises(AgentAuthoringError) as unknown_premise:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			answer={"key": "not.a.premise", "value": True},
		)
	assert unknown_premise.value.code == "premise_not_in_selection"

	with pytest.raises(AgentAuthoringError) as ambiguous:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			answer={"key": "consequences.net_utility", "value": 1, "skip": True},
		)
	assert ambiguous.value.code == "ambiguous_answer"

	with pytest.raises(AgentAuthoringError) as wrong_type:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			answer={"key": "consequences.net_utility", "value": "many"},
		)
	assert wrong_type.value.code == "invalid_answer"

	with pytest.raises(AgentAuthoringError) as stale:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			answer={"key": "rawlsian.equal_basic_liberties", "value": True},
		)
	assert stale.value.code == "premise_not_in_selection"

	with pytest.raises(AgentAuthoringError) as both:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			answer={"key": "consequences.net_utility", "value": 1},
			finish=True,
		)
	assert both.value.code == "ambiguous_request"


def test_non_string_engine_and_skip_keys_raise_authoring_errors() -> None:
	with pytest.raises(AgentAuthoringError) as engines:
		start_agent_authoring("A promised refund.", engine_ids=[["not", "a", "string"]])
	assert engines.value.code == "invalid_engines"

	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	with pytest.raises(AgentAuthoringError) as skipped:
		advance_agent_authoring(
			turn["document"],
			engine_ids=["utilitarian"],
			skipped_keys=[["not", "a", "string"]],
		)
	assert skipped.value.code == "invalid_skipped_keys"


def test_a_large_guide_selection_stays_responsive() -> None:
	engine_ids = [registration.contract.engine_id for registration in DEFAULT_ENGINE_REGISTRY]
	started = time.perf_counter()
	turn = start_agent_authoring(
		"A promised refund.",
		engine_ids=engine_ids,
	)
	elapsed = time.perf_counter() - started
	assert turn["question"] is not None
	assert turn["progress"]["total_engines"] == 28
	assert elapsed < 5.0


def test_a_long_action_gets_a_short_default_label() -> None:
	action = "A promised refund. " * 3000
	turn = start_agent_authoring(action, engine_ids=["utilitarian"])
	assert len(turn["document"]["label"]) <= 120
	assert turn["document"]["action"] == action


def test_duplicate_canonical_selection_is_rejected() -> None:
	with pytest.raises(AgentAuthoringError) as duplicate:
		start_agent_authoring(
			"A promised refund.",
			engine_ids=["kantian", "Kantian"],
		)
	assert duplicate.value.code == "invalid_engines"


def test_reordered_equivalent_selection_is_accepted() -> None:
	turn = start_agent_authoring(
		"A promised refund.",
		engine_ids=["utilitarian", "kantian"],
	)
	assert turn["selection"]["engine_ids"] == ["kantian", "utilitarian"]
	continued = advance_agent_authoring(
		turn["document"],
		engine_ids=["utilitarian", "kantian"],
		skipped_keys=turn["skipped"],
	)
	assert continued["selection"]["engine_ids"] == ["kantian", "utilitarian"]
	named = advance_agent_authoring(
		turn["document"],
		engine_ids=["Utilitarian", "Kantian"],
		skipped_keys=turn["skipped"],
	)
	assert named["selection"]["engine_ids"] == ["kantian", "utilitarian"]


def test_continuation_requires_a_compatible_selection() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])

	with pytest.raises(AgentAuthoringError) as mismatch:
		advance_agent_authoring(turn["document"], engine_ids=["kantian"])
	assert mismatch.value.code == "profile_mismatch"

	without_profile = dict(turn["document"])
	without_profile.pop("profile")
	with pytest.raises(AgentAuthoringError) as selection_required:
		advance_agent_authoring(without_profile)
	assert selection_required.value.code == "selection_required"

	with pytest.raises(AgentAuthoringError) as not_authorable:
		advance_agent_authoring(
			{**without_profile, "profile": "some-other-profile"},
			engine_ids=["utilitarian"],
		)
	assert not_authorable.value.code == "declared_profile_not_authorable"


def test_the_input_document_is_never_mutated() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	document = turn["document"]
	before = copy.deepcopy(document)
	question = turn["question"]
	assert question is not None
	advance_agent_authoring(
		document,
		engine_ids=["utilitarian"],
		skipped_keys=turn["skipped"],
		answer=_valid_answer(question),
	)
	assert document == before


def test_a_complete_interview_resumes_from_json_state() -> None:
	turn = start_agent_authoring("A promised refund.", engine_ids=["utilitarian"])
	for _ in range(30):
		if turn["stop"] is not None:
			break
		question = turn["question"]
		assert question is not None
		# Round-trip the state through JSON to prove it is portable.
		document = json.loads(json.dumps(turn["document"]))
		skipped = json.loads(json.dumps(turn["skipped"]))
		turn = advance_agent_authoring(
			document,
			engine_ids=["utilitarian"],
			skipped_keys=skipped,
			answer=_valid_answer(question),
		)

	assert turn["stop"] is not None
	assert turn["stop"]["reason"] == "determined"
	assert turn["question"] is None
	assert turn["progress"]["determined"] == turn["progress"]["total_engines"] == 1
	assert turn["document"]["premises"]
	assert not any(engine["unresolved"] for engine in turn["progress"]["engines"])


def test_the_public_loader_rejects_the_nonpublic_reconstruction() -> None:
	with pytest.raises(ValueError):
		load_public_document_case("suicide")
	assert load_public_document_case("trolley_switch").case.label == "trolley_switch"
