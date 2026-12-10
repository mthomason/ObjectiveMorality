#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Stoic tradition engine.

The tests exercise the public runner path: an assessed case is built with
AssessedCase.from_entries, the engine is registered on a fresh runner, and the
runner selects the namespaced engine id "stoic". No private helper is tested.
"""

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	JudgmentStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.stoic import (
	STOIC_CONTRACT,
	STOIC_PREMISE_DEFINITIONS,
	StoicConcern,
	StoicEngine,
	StoicMoralValue,
	StoicSelection,
	StoicValueJudgment,
)


def _entries(
	*,
	action_within_control: bool = True,
	value_judgment: StoicValueJudgment = StoicValueJudgment.CORRECT,
	selection: StoicSelection = StoicSelection.PREFERRED_ACCORDING_TO_NATURE,
	reservation: bool = True,
	perfect_understanding: bool = True,
	concern: StoicConcern = StoicConcern.NO_OTHERS_AFFECTED,
) -> dict[str, Assessment]:
	"""Build the six explicit assessments the engine requires."""
	return {
		"stoic.action_within_control": Assessment.exact(action_within_control),
		"stoic.value_judgment": Assessment.exact(value_judgment),
		"stoic.selection": Assessment.exact(selection),
		"stoic.reservation": Assessment.exact(reservation),
		"stoic.perfect_understanding": Assessment.exact(perfect_understanding),
		"stoic.concern": Assessment.exact(concern),
	}


def _case(
	label: str = "stoic_case",
	*,
	action_within_control: bool = True,
	value_judgment: StoicValueJudgment = StoicValueJudgment.CORRECT,
	selection: StoicSelection = StoicSelection.PREFERRED_ACCORDING_TO_NATURE,
	reservation: bool = True,
	perfect_understanding: bool = True,
	concern: StoicConcern = StoicConcern.NO_OTHERS_AFFECTED,
) -> AssessedCase:
	"""Build one assessed case with the engine's declared definitions."""
	entries = _entries(
		action_within_control=action_within_control,
		value_judgment=value_judgment,
		selection=selection,
		reservation=reservation,
		perfect_understanding=perfect_understanding,
		concern=concern,
	)
	return AssessedCase.from_entries(label, entries, STOIC_PREMISE_DEFINITIONS)


def _evaluate(case: AssessedCase, action: str = "the described action") -> EngineDecision:
	"""Run one case through a runner that selects only the Stoic engine."""
	runner = MoralEngineRunner()
	runner.register_engine("Stoic", StoicEngine())
	runner.select(["stoic"])
	return runner.run_case(action, case).decision("stoic")


def test_contract_uses_namespaced_stoic_premises() -> None:
	"""The engine identity and premise keys are stable and namespaced."""
	assert STOIC_CONTRACT.engine_id == "stoic"
	assert STOIC_CONTRACT.display_name == "Stoic"
	assert STOIC_CONTRACT.version == "3"
	declared_keys = tuple(binding.definition.key for binding in STOIC_CONTRACT.bindings)
	expected_keys = tuple(definition.key for definition in STOIC_PREMISE_DEFINITIONS)
	assert declared_keys == expected_keys
	assert all(key.startswith("stoic.") for key in declared_keys)


def test_contract_metadata_is_complete() -> None:
	assert STOIC_CONTRACT.evaluand
	assert STOIC_CONTRACT.question
	assert STOIC_CONTRACT.interpretation_id == "stoic.dichotomy-of-control-katorthoma.v3"
	assert STOIC_CONTRACT.maturity == "defensible"
	assert STOIC_CONTRACT.public_sources
	assert all(source for source in STOIC_CONTRACT.public_sources)


def test_every_verdict_member_projects_to_the_core_scale() -> None:
	"""Every reachable verdict has a deliberate comparison projection.

	An appropriate action is a fitting act, so it projects to GOOD; only the
	tradition-specific verdict distinguishes it from the sage's right action.
	"""
	assert StoicMoralValue.RIGHT_ACTION.to_core() is MoralValue.GOOD
	assert StoicMoralValue.APPROPRIATE_ACTION.to_core() is MoralValue.GOOD
	assert StoicMoralValue.WRONG_ACTION.to_core() is MoralValue.BAD
	assert StoicMoralValue.OUTSIDE_CONTROL.to_core() is MoralValue.NEUTRAL
	for value in StoicMoralValue:
		assert value.moral_quality()


def test_outside_control_is_an_inapplicability_not_a_moral_verdict() -> None:
	"""The event is outside the agent's use of an indifferent, so it is not graded."""
	assert StoicMoralValue.OUTSIDE_CONTROL.judgment_status() is JudgmentStatus.INAPPLICABLE
	for value in (
		StoicMoralValue.RIGHT_ACTION,
		StoicMoralValue.APPROPRIATE_ACTION,
		StoicMoralValue.WRONG_ACTION,
	):
		assert value.judgment_status() is JudgmentStatus.DETERMINATE


def test_right_action_for_a_preferred_indifferent() -> None:
	"""A virtuous action can concern a preferred indifferent."""
	decision = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is StoicMoralValue.RIGHT_ACTION
	value = decision.value
	assert value is not None
	assert value.to_core() is MoralValue.GOOD


def test_right_action_for_a_dispreferred_indifferent() -> None:
	"""A virtuous action can accept a dispreferred indifferent for virtue."""
	decision = _evaluate(
		_case(
			selection=StoicSelection.DISPREFERRED_FOR_VIRTUE,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert decision.value is StoicMoralValue.RIGHT_ACTION


def test_appropriate_action_without_reservation() -> None:
	"""A fitting selection without reservation is appropriate, not right."""
	decision = _evaluate(
		_case(
			reservation=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is StoicMoralValue.APPROPRIATE_ACTION
	value = decision.value
	assert value is not None
	assert value.to_core() is MoralValue.GOOD


def test_wrong_action_from_false_value_judgment() -> None:
	"""Treating the preferred indifferent as itself good is a passion."""
	decision = _evaluate(
		_case(
			value_judgment=StoicValueJudgment.FALSE,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert decision.value is StoicMoralValue.WRONG_ACTION
	value = decision.value
	assert value is not None
	assert value.to_core() is MoralValue.BAD


def test_wrong_action_from_excluding_an_affected_person() -> None:
	"""A failure of oikeiosis is an action-level injustice."""
	decision = _evaluate(
		_case(
			concern=StoicConcern.EXCLUDES_SOME_AFFECTED,
		)
	)
	assert decision.value is StoicMoralValue.WRONG_ACTION


def test_wrong_action_from_dispreferred_selection_without_virtue() -> None:
	"""Accepting harm without a virtuous reason is contrary to nature."""
	decision = _evaluate(
		_case(
			selection=StoicSelection.DISPREFERRED_WITHOUT_VIRTUE,
		)
	)
	assert decision.value is StoicMoralValue.WRONG_ACTION


def test_outside_control_is_not_virtuous() -> None:
	"""An event outside the agent's control is reported as inapplicable.

	It remains a determined execution result so the explanation and branch can
	be audited, but its judgment status is INAPPLICABLE rather than a moral
	grade.
	"""
	decision = _evaluate(
		_case(
			action_within_control=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is StoicMoralValue.OUTSIDE_CONTROL
	assert decision.judgment_status is JudgmentStatus.INAPPLICABLE
	value = decision.value
	assert value is not None
	assert value.to_core() is MoralValue.NEUTRAL
	assert "does not arise" in value.moral_quality()


def test_control_contrast_holds_the_preferred_indifferent_constant() -> None:
	"""The same preferred outcome is right only when it is the agent's act.

	This is the contrast the simple add_framework example gets wrong: it calls
	the controlled case virtuous and the uncontrolled case indifferent without
	asking about the agent's use of the indifferent.
	"""
	controlled = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	uncontrolled = _evaluate(
		_case(
			action_within_control=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert controlled.value is StoicMoralValue.RIGHT_ACTION
	assert uncontrolled.value is StoicMoralValue.OUTSIDE_CONTROL


def test_reservation_contrast_separates_right_from_appropriate() -> None:
	"""The only changed premise is reservation."""
	with_reservation = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	without_reservation = _evaluate(
		_case(
			reservation=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert with_reservation.value is StoicMoralValue.RIGHT_ACTION
	assert without_reservation.value is StoicMoralValue.APPROPRIATE_ACTION


def test_non_sage_with_correct_valuation_and_reservation_is_appropriate() -> None:
	"""A fitting act by a progressor is a kathēkon, not a katorthōma.

	Every premise except perfect_understanding is held constant. The correct
	value judgment, fitting selection, reservation, and universal concern do
	not by themselves establish the sage's understanding.
	"""
	sage = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	progressor = _evaluate(
		_case(
			perfect_understanding=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert sage.value is StoicMoralValue.RIGHT_ACTION
	assert progressor.value is StoicMoralValue.APPROPRIATE_ACTION

	progressor_value = progressor.value
	assert progressor_value is not None
	assert "kathēkon" in progressor_value.moral_quality()
	assert "falls short" in progressor_value.moral_quality()


def test_right_action_requires_reservation_and_understanding_together() -> None:
	assert _evaluate(_case(perfect_understanding=True, reservation=True)).value is (
		StoicMoralValue.RIGHT_ACTION
	)
	assert _evaluate(_case(perfect_understanding=True, reservation=False)).value is (
		StoicMoralValue.APPROPRIATE_ACTION
	)
	assert _evaluate(_case(perfect_understanding=False, reservation=True)).value is (
		StoicMoralValue.APPROPRIATE_ACTION
	)
	assert _evaluate(_case(perfect_understanding=False, reservation=False)).value is (
		StoicMoralValue.APPROPRIATE_ACTION
	)


def test_valuation_contrast_turns_the_same_selection_wrong() -> None:
	"""The only changed premise is the value judgment."""
	correct = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	false = _evaluate(
		_case(
			value_judgment=StoicValueJudgment.FALSE,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert correct.value is StoicMoralValue.RIGHT_ACTION
	assert false.value is StoicMoralValue.WRONG_ACTION


def test_concern_contrast_turns_the_same_selection_wrong() -> None:
	"""The only changed premise is the scope of concern."""
	included = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	excluded = _evaluate(_case(concern=StoicConcern.EXCLUDES_SOME_AFFECTED))
	assert included.value is StoicMoralValue.RIGHT_ACTION
	assert excluded.value is StoicMoralValue.WRONG_ACTION


def test_rule_reads_every_declared_premise() -> None:
	"""Each premise changes the verdict in at least one branch."""
	baseline = _evaluate(_case(concern=StoicConcern.INCLUDES_ALL_AFFECTED))
	assert baseline.value is StoicMoralValue.RIGHT_ACTION

	control_changed = _evaluate(
		_case(
			action_within_control=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert control_changed.value is StoicMoralValue.OUTSIDE_CONTROL

	judgment_changed = _evaluate(
		_case(
			value_judgment=StoicValueJudgment.FALSE,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert judgment_changed.value is StoicMoralValue.WRONG_ACTION

	selection_changed = _evaluate(
		_case(
			selection=StoicSelection.DISPREFERRED_WITHOUT_VIRTUE,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert selection_changed.value is StoicMoralValue.WRONG_ACTION

	reservation_changed = _evaluate(
		_case(
			reservation=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert reservation_changed.value is StoicMoralValue.APPROPRIATE_ACTION

	understanding_changed = _evaluate(
		_case(
			perfect_understanding=False,
			concern=StoicConcern.INCLUDES_ALL_AFFECTED,
		)
	)
	assert understanding_changed.value is StoicMoralValue.APPROPRIATE_ACTION

	concern_changed = _evaluate(_case(concern=StoicConcern.EXCLUDES_SOME_AFFECTED))
	assert concern_changed.value is StoicMoralValue.WRONG_ACTION


def test_missing_required_premise_is_undetermined() -> None:
	"""An absent required premise yields an undetermined decision, not a guess."""
	entries = _entries(concern=StoicConcern.INCLUDES_ALL_AFFECTED)
	del entries["stoic.reservation"]
	case = AssessedCase.from_entries(
		"missing_reservation",
		entries,
		STOIC_PREMISE_DEFINITIONS,
	)
	decision = _evaluate(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ("stoic.reservation",)


def test_expected_branch_ids_and_explanations() -> None:
	"""Every branch publishes a stable identity and a case explanation."""
	cases: tuple[tuple[str, AssessedCase], ...] = (
		("event_outside_control", _case(action_within_control=False)),
		("false_value_judgment", _case(value_judgment=StoicValueJudgment.FALSE)),
		("concern_excludes_affected", _case(concern=StoicConcern.EXCLUDES_SOME_AFFECTED)),
		(
			"dispreferred_selection_without_virtue",
			_case(selection=StoicSelection.DISPREFERRED_WITHOUT_VIRTUE),
		),
		("right_action_from_understanding", _case()),
		("appropriate_action_without_reservation", _case(reservation=False)),
		(
			"appropriate_action_without_perfect_understanding",
			_case(perfect_understanding=False),
		),
	)
	for expected_branch, case in cases:
		decision = _evaluate(case)
		assert decision.status is DecisionStatus.DETERMINED
		assert decision.branch_id == expected_branch
		assert decision.explanation
		assert decision.explanation != "This engine does not publish an execution explanation."
		assert decision.decisive_premises
		assert decision.considered_premises


def test_outside_control_alone_is_a_partial_judgment() -> None:
	"""The control gate decides the case without the other five premises."""
	case = AssessedCase.from_entries(
		"partial_outside_control",
		{"stoic.action_within_control": Assessment.exact(False)},
		STOIC_PREMISE_DEFINITIONS,
	)
	decision = _evaluate(case)

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is StoicMoralValue.OUTSIDE_CONTROL
	assert decision.judgment_status is JudgmentStatus.INAPPLICABLE
	assert decision.decisive_premises == ("stoic.action_within_control",)
	assert decision.missing
	assert decision.explanation


def test_false_value_judgment_with_control_is_a_partial_judgment() -> None:
	"""Once control is affirmed, a false value judgment is wrong-making."""
	case = AssessedCase.from_entries(
		"partial_false_valuation",
		{
			"stoic.action_within_control": Assessment.exact(True),
			"stoic.value_judgment": Assessment.exact(StoicValueJudgment.FALSE),
		},
		STOIC_PREMISE_DEFINITIONS,
	)
	decision = _evaluate(case)

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.partial_basis is True
	assert decision.value is StoicMoralValue.WRONG_ACTION
	assert decision.decisive_premises == (
		"stoic.action_within_control",
		"stoic.value_judgment",
	)


def test_false_value_judgment_without_control_is_not_a_partial_judgment() -> None:
	"""An outside-control finding could still come first, so control is needed."""
	case = AssessedCase.from_entries(
		"partial_false_valuation_without_control",
		{"stoic.value_judgment": Assessment.exact(StoicValueJudgment.FALSE)},
		STOIC_PREMISE_DEFINITIONS,
	)
	decision = _evaluate(case)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.partial_basis is False
	assert decision.value is None


def test_presentation_invariance() -> None:
	"""Changing the label, action text, and entry order changes nothing."""
	entries = _entries(concern=StoicConcern.INCLUDES_ALL_AFFECTED)
	reversed_entries = dict(reversed(list(entries.items())))
	first_case = AssessedCase.from_entries(
		"first_label",
		entries,
		STOIC_PREMISE_DEFINITIONS,
	)
	second_case = AssessedCase.from_entries(
		"second_label",
		reversed_entries,
		STOIC_PREMISE_DEFINITIONS,
	)
	first = _evaluate(first_case, action="the agent returns the wallet")
	second = _evaluate(
		second_case,
		action="a different description with no bearing on the premises",
	)
	assert first.value is StoicMoralValue.RIGHT_ACTION
	assert second.value is StoicMoralValue.RIGHT_ACTION
