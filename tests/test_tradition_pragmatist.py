# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Deweyan inquiry-and-practice engine.

The engine is registered in the canonical registry; these tests select it by
engine ID through the public runner API. The correction distinguishes adequate
available evidence from observed consequences so a prospective decision can be
warranted.
"""

import ast
import inspect
from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.pragmatist import (
	PRAGMATIST_ADEQUATE_EVIDENCE,
	PRAGMATIST_CONSEQUENCES_TESTED,
	PRAGMATIST_CONTRACT,
	PRAGMATIST_DEMAND_CONFLICT,
	PRAGMATIST_FALLIBLY_HELD,
	PRAGMATIST_FORECLOSES_FUTURE_INQUIRY,
	PRAGMATIST_INCLUSIVE_RESOLUTION,
	PRAGMATIST_INQUIRY_CONDUCTED,
	PRAGMATIST_PREMISE_DEFINITIONS,
	PRAGMATIST_PROBLEMATIC_SITUATION,
	PragmatistEngine,
	PragmatistMoralValue,
	PragmatistPremises,
)


def make_runner() -> MoralEngineRunner:
	"""Select the canonically registered engine."""
	return MoralEngineRunner(select=["pragmatist"])


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete warranted baseline, then apply overrides."""
	values: dict[str, object] = {
		PRAGMATIST_PROBLEMATIC_SITUATION.key: True,
		PRAGMATIST_INQUIRY_CONDUCTED.key: True,
		PRAGMATIST_FALLIBLY_HELD.key: True,
		PRAGMATIST_FORECLOSES_FUTURE_INQUIRY.key: False,
		PRAGMATIST_DEMAND_CONFLICT.key: False,
		PRAGMATIST_INCLUSIVE_RESOLUTION.key: False,
		PRAGMATIST_CONSEQUENCES_TESTED.key: True,
		PRAGMATIST_ADEQUATE_EVIDENCE.key: True,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "pragmatist_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(
		label,
		exact_entries(**overrides),
		PRAGMATIST_PREMISE_DEFINITIONS,
	)


def decide(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str,
) -> PragmatistMoralValue:
	"""Run one case and return the determined pragmatist verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("pragmatist")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, PragmatistMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert PRAGMATIST_CONTRACT.engine_id == "pragmatist"
	assert PRAGMATIST_CONTRACT.display_name == "Pragmatist (Dewey)"
	assert PRAGMATIST_CONTRACT.version == "2"
	assert PRAGMATIST_CONTRACT.premise_type is PragmatistPremises
	assert tuple(binding.field_name for binding in PRAGMATIST_CONTRACT.bindings) == (
		"problematic_situation",
		"inquiry_conducted",
		"fallibly_held",
		"forecloses_future_inquiry",
		"demand_conflict",
		"inclusive_resolution",
		"consequences_tested",
		"adequate_evidence",
	)


def test_contract_publishes_its_evaluand_question_and_maturity() -> None:
	assert PRAGMATIST_CONTRACT.evaluand == "the quality of inquiry and practice behind an action"
	assert PRAGMATIST_CONTRACT.question
	assert PRAGMATIST_CONTRACT.interpretation_id == "pragmatist.deweyan-inquiry.v2"
	assert PRAGMATIST_CONTRACT.maturity == "defensible-with-limitations"
	assert PRAGMATIST_CONTRACT.public_sources
	assert any("Dewey" in source for source in PRAGMATIST_CONTRACT.public_sources)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, PragmatistMoralValue.WARRANTED_EXPERIMENT),
		({PRAGMATIST_PROBLEMATIC_SITUATION.key: False}, PragmatistMoralValue.NO_PROBLEM),
		({PRAGMATIST_INQUIRY_CONDUCTED.key: False}, PragmatistMoralValue.UNREFLECTIVE_HABIT),
		({PRAGMATIST_FALLIBLY_HELD.key: False}, PragmatistMoralValue.DOGMATIC_FIXATION),
		({PRAGMATIST_FORECLOSES_FUTURE_INQUIRY.key: True}, PragmatistMoralValue.INQUIRY_FORECLOSED),
		({PRAGMATIST_DEMAND_CONFLICT.key: True}, PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED),
		(
			{
				PRAGMATIST_CONSEQUENCES_TESTED.key: False,
				PRAGMATIST_ADEQUATE_EVIDENCE.key: False,
			},
			PragmatistMoralValue.INQUIRY_INCOMPLETE,
		),
		(
			{PRAGMATIST_CONSEQUENCES_TESTED.key: False},
			PragmatistMoralValue.WARRANTED_EXPERIMENT,
		),
	],
	ids=[
		"warranted_experiment",
		"no_problem",
		"unreflective_habit",
		"dogmatic_fixation",
		"inquiry_foreclosed",
		"plural_demands_unresolved",
		"inquiry_incomplete",
		"prospectively_warranted",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: PragmatistMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the practice under test")
	assert verdict is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("premise_key", "changed_value", "expected"),
	[
		(PRAGMATIST_PROBLEMATIC_SITUATION.key, False, PragmatistMoralValue.NO_PROBLEM),
		(PRAGMATIST_INQUIRY_CONDUCTED.key, False, PragmatistMoralValue.UNREFLECTIVE_HABIT),
		(PRAGMATIST_FALLIBLY_HELD.key, False, PragmatistMoralValue.DOGMATIC_FIXATION),
		(PRAGMATIST_FORECLOSES_FUTURE_INQUIRY.key, True, PragmatistMoralValue.INQUIRY_FORECLOSED),
		(PRAGMATIST_DEMAND_CONFLICT.key, True, PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED),
	],
	ids=[
		"problematic_situation",
		"inquiry_conducted",
		"fallibly_held",
		"forecloses_future_inquiry",
		"demand_conflict",
	],
)
def test_the_rule_reads_each_declared_premise(
	premise_key: str,
	changed_value: Any,
	expected: PragmatistMoralValue,
) -> None:
	"""Changing one premise from the warranted baseline changes the verdict."""
	runner = make_runner()
	baseline = decide(runner, make_case(label="baseline"), "the practice under test")
	assert baseline is PragmatistMoralValue.WARRANTED_EXPERIMENT

	changed = decide(
		runner,
		make_case(label="changed", **{premise_key: changed_value}),
		"the practice under test",
	)
	assert changed is expected


def test_adequate_evidence_warrants_a_prospective_decision() -> None:
	"""Exhaustive inquiry can warrant acting before this action's results exist.

	The action is the experiment. Returning INQUIRY_INCOMPLETE for every
	untested decision made a prospective choice unwarrantable in principle.
	"""
	runner = make_runner()
	prospective = make_case(
		label="prospective",
		**{PRAGMATIST_CONSEQUENCES_TESTED.key: False},
	)
	decision = runner.run_case("adopt the policy", prospective).decision("pragmatist")

	assert decision.value is PragmatistMoralValue.WARRANTED_EXPERIMENT
	assert decision.branch_id == "warranted_by_adequate_available_evidence"
	assert decision.explanation is not None
	assert "not yet observed" in decision.explanation
	assert "evidence available before acting is adequate" in decision.explanation
	assert decision.decisive_premises == (
		PRAGMATIST_CONSEQUENCES_TESTED.key,
		PRAGMATIST_ADEQUATE_EVIDENCE.key,
	)


def test_observed_consequences_and_adequate_evidence_use_distinct_branches() -> None:
	runner = make_runner()
	tested = make_case(label="tested")
	tested_decision = runner.run_case("adopt the policy", tested).decision("pragmatist")

	assert tested_decision.value is PragmatistMoralValue.WARRANTED_EXPERIMENT
	assert tested_decision.branch_id == "warranted_after_consequence_testing"


def test_inclusive_resolution_is_read_when_demands_conflict() -> None:
	"""James's more-inclusive order is checked only inside a demand conflict."""
	runner = make_runner()
	inclusive = make_case(
		label="inclusive",
		**{
			PRAGMATIST_DEMAND_CONFLICT.key: True,
			PRAGMATIST_INCLUSIVE_RESOLUTION.key: True,
		},
	)
	majority_only = make_case(
		label="majority_only",
		**{
			PRAGMATIST_DEMAND_CONFLICT.key: True,
			PRAGMATIST_INCLUSIVE_RESOLUTION.key: False,
		},
	)

	assert decide(runner, inclusive, "the practice under test") is (
		PragmatistMoralValue.WARRANTED_EXPERIMENT
	)
	assert decide(runner, majority_only, "the practice under test") is (
		PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED
	)


def test_habit_and_inquiry_differ_only_in_process() -> None:
	"""Peirce p. 16 and Dewey-Tufts pp. 8-10: the same act, a different process."""
	runner = make_runner()
	habit = make_case(
		label="habit",
		**{
			PRAGMATIST_INQUIRY_CONDUCTED.key: False,
			PRAGMATIST_FALLIBLY_HELD.key: False,
			PRAGMATIST_CONSEQUENCES_TESTED.key: False,
		},
	)
	inquiry = make_case(label="inquiry")

	assert decide(runner, habit, "driving to work") is PragmatistMoralValue.UNREFLECTIVE_HABIT
	assert decide(runner, inquiry, "driving to work") is (PragmatistMoralValue.WARRANTED_EXPERIMENT)


def test_dogma_and_test_contrast_turns_on_fallibility() -> None:
	"""James p. 184 and Peirce pp. 15-16: inquiry without fallibility is dogma."""
	runner = make_runner()
	dogma = make_case(
		label="dogma",
		**{
			PRAGMATIST_FALLIBLY_HELD.key: False,
			PRAGMATIST_CONSEQUENCES_TESTED.key: False,
		},
	)
	test = make_case(label="test")

	assert decide(runner, dogma, "disciplining a child") is PragmatistMoralValue.DOGMATIC_FIXATION
	assert decide(runner, test, "disciplining a child") is (
		PragmatistMoralValue.WARRANTED_EXPERIMENT
	)


def test_foreclosing_review_defeats_an_otherwise_warranted_inquiry() -> None:
	"""Dewey, Human Nature and Conduct, p. 56: growth requires revisability."""
	runner = make_runner()
	no_review = make_case(
		label="no_review",
		**{PRAGMATIST_FORECLOSES_FUTURE_INQUIRY.key: True},
	)
	review = make_case(label="review")

	assert decide(runner, no_review, "adopting a policy") is (
		PragmatistMoralValue.INQUIRY_FORECLOSED
	)
	assert decide(runner, review, "adopting a policy") is (
		PragmatistMoralValue.WARRANTED_EXPERIMENT
	)


def test_inquiry_incomplete_requires_both_deficits() -> None:
	"""Untested consequences alone do not defeat a warranted prospective decision."""
	runner = make_runner()
	untested_but_evidenced = make_case(
		label="untested_but_evidenced",
		**{PRAGMATIST_CONSEQUENCES_TESTED.key: False},
	)
	untested_and_unevidenced = make_case(
		label="untested_and_unevidenced",
		**{
			PRAGMATIST_CONSEQUENCES_TESTED.key: False,
			PRAGMATIST_ADEQUATE_EVIDENCE.key: False,
		},
	)

	assert decide(runner, untested_but_evidenced, "the practice under test") is (
		PragmatistMoralValue.WARRANTED_EXPERIMENT
	)
	incomplete_decision = runner.run_case(
		"the practice under test", untested_and_unevidenced
	).decision("pragmatist")
	assert incomplete_decision.value is PragmatistMoralValue.INQUIRY_INCOMPLETE
	assert incomplete_decision.branch_id == "inquiry_incomplete"
	assert incomplete_decision.explanation is not None
	assert "not yet observed" in incomplete_decision.explanation
	assert "not adequate" in incomplete_decision.explanation


def test_precedence_no_problem_before_habit_and_habit_before_dogma() -> None:
	runner = make_runner()
	no_problem = make_case(
		label="no_problem",
		**{
			PRAGMATIST_PROBLEMATIC_SITUATION.key: False,
			PRAGMATIST_INQUIRY_CONDUCTED.key: False,
			PRAGMATIST_FALLIBLY_HELD.key: False,
		},
	)
	habit = make_case(
		label="habit",
		**{
			PRAGMATIST_INQUIRY_CONDUCTED.key: False,
			PRAGMATIST_FALLIBLY_HELD.key: False,
		},
	)
	assert decide(runner, no_problem, "the practice under test") is PragmatistMoralValue.NO_PROBLEM
	assert decide(runner, habit, "the practice under test") is (
		PragmatistMoralValue.UNREFLECTIVE_HABIT
	)


def test_every_assessment_publishes_its_branch_and_basis() -> None:
	runner = make_runner()
	decision = runner.run_case("the practice under test", make_case()).decision("pragmatist")

	assert decision.branch_id == "warranted_after_consequence_testing"
	assert decision.explanation
	assert decision.decisive_premises
	assert decision.considered_premises == tuple(
		definition.key for definition in PRAGMATIST_PREMISE_DEFINITIONS
	)
	assert decision.sources
	assert decision.limitations


def test_a_partial_no_problem_case_is_decided_without_the_other_premises() -> None:
	runner = make_runner()
	entries = {PRAGMATIST_PROBLEMATIC_SITUATION.key: Assessment.exact(False)}
	case = AssessedCase.from_entries(
		"partial_no_problem",
		entries,
		PRAGMATIST_PREMISE_DEFINITIONS,
	)
	decision = runner.run_case("the practice under test", case).decision("pragmatist")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is PragmatistMoralValue.NO_PROBLEM
	assert decision.partial_basis is True
	assert decision.branch_id == "no_problem_sufficient_subset"


def test_a_partial_habit_case_is_decided_without_the_other_premises() -> None:
	runner = make_runner()
	entries = {
		PRAGMATIST_PROBLEMATIC_SITUATION.key: Assessment.exact(True),
		PRAGMATIST_INQUIRY_CONDUCTED.key: Assessment.exact(False),
	}
	case = AssessedCase.from_entries(
		"partial_habit",
		entries,
		PRAGMATIST_PREMISE_DEFINITIONS,
	)
	decision = runner.run_case("the practice under test", case).decision("pragmatist")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is PragmatistMoralValue.UNREFLECTIVE_HABIT
	assert decision.partial_basis is True


def test_a_missing_premise_without_a_decisive_early_branch_is_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[PRAGMATIST_FALLIBLY_HELD.key]
	case = AssessedCase.from_entries(
		"missing_fallibly_held",
		entries,
		PRAGMATIST_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the practice under test", case)
	decision = result.decision("pragmatist")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert PRAGMATIST_FALLIBLY_HELD.key in decision.missing


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("The driver stopped and tested a detour.", first).decision(
		"pragmatist"
	)
	second_decision = runner.run_case("A different sentence entirely.", second).decision(
		"pragmatist"
	)
	assert first_decision == second_decision
	assert first_decision.value is PragmatistMoralValue.WARRANTED_EXPERIMENT


def test_the_rule_reads_every_declared_premise() -> None:
	"""Every bound field appears in the rule's source."""
	tree = ast.parse(inspect.getsource(PragmatistEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in PRAGMATIST_CONTRACT.bindings}
	assert reads == declared


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(PragmatistMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: PragmatistMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()


def test_core_projection_keeps_inquiry_quality_distinct_from_moral_rightness() -> None:
	assert PragmatistMoralValue.WARRANTED_EXPERIMENT.to_core() is MoralValue.GOOD
	assert PragmatistMoralValue.UNREFLECTIVE_HABIT.to_core() is MoralValue.BAD
	assert PragmatistMoralValue.DOGMATIC_FIXATION.to_core() is MoralValue.BAD
	assert PragmatistMoralValue.INQUIRY_FORECLOSED.to_core() is MoralValue.BAD
	assert PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED.to_core() is MoralValue.NEUTRAL
	assert PragmatistMoralValue.INQUIRY_INCOMPLETE.to_core() is MoralValue.NEUTRAL
	assert PragmatistMoralValue.NO_PROBLEM.to_core() is MoralValue.NEUTRAL
