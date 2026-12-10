# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected 0.8 Aristotelian character-and-action engine.

The corrected engine is self-contained in
``morals/philosophy/traditions/aristotelian.py`` and is not yet exported by
the coordinator. These tests import its module directly and register a
non-reserved test alias of its contract, so the shared canonical registry and
its version 1 Aristotelian fixture are untouched.
"""

from dataclasses import replace
from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.aristotelian import (
	ARISTOTELIAN_ACTION_MEAN,
	ARISTOTELIAN_COERCION,
	ARISTOTELIAN_DESIRE_ALIGNMENT,
	ARISTOTELIAN_FOR_ITS_OWN_SAKE,
	ARISTOTELIAN_KNOWLEDGE,
	ARISTOTELIAN_STABLE_DISPOSITION,
	CORRECTED_ARISTOTELIAN_CONTRACT,
	CORRECTED_ARISTOTELIAN_PREMISE_DEFINITIONS,
	ActionMean,
	AristotelianActionQuality,
	AristotelianCharacterState,
	AristotelianPremises,
	AristotelianVerdict,
	CorrectedAristotelianEngine,
	DesireAlignment,
	evaluate_aristotelian_case,
)

TEST_CONTRACT = replace(
	CORRECTED_ARISTOTELIAN_CONTRACT,
	engine_id="aristotelian_corrected_test",
	display_name="Aristotelian Corrected Test",
)

TEST_REGISTRATION = EngineRegistration(
	TEST_CONTRACT,
	"morals.philosophy.traditions.aristotelian:CorrectedAristotelianEngine",
	CorrectedAristotelianEngine,
	canonical=False,
)

BASE_ENTRIES: dict[str, object] = {
	ARISTOTELIAN_ACTION_MEAN.key: ActionMean.MEAN,
	ARISTOTELIAN_KNOWLEDGE.key: True,
	ARISTOTELIAN_COERCION.key: False,
	ARISTOTELIAN_FOR_ITS_OWN_SAKE.key: True,
	ARISTOTELIAN_STABLE_DISPOSITION.key: True,
	ARISTOTELIAN_DESIRE_ALIGNMENT.key: DesireAlignment.ALIGNED,
}


def _entries(**overrides: object) -> dict[str, Assessment]:
	"""Build a complete virtuous baseline, then apply premise overrides."""
	values = dict(BASE_ENTRIES)
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "aristotelian_case",
	action: str = "the action under test",
) -> EngineDecision:
	"""Run one assessed case through the corrected engine's test registration."""
	case = AssessedCase.from_entries(
		label,
		entries,
		CORRECTED_ARISTOTELIAN_PREMISE_DEFINITIONS,
	)
	runner = MoralEngineRunner(registrations=[TEST_REGISTRATION])
	return runner.run_case(action, case).decision(TEST_CONTRACT.engine_id)


def _character(entries: dict[str, Assessment]) -> AristotelianCharacterState:
	"""Return the determined character verdict, failing when undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, AristotelianCharacterState)
	return value


def _premises(
	*,
	action_mean: ActionMean = ActionMean.MEAN,
	knowledge: bool = True,
	coercion: bool = False,
	for_its_own_sake: bool = True,
	stable_disposition: bool = True,
	desire_alignment: DesireAlignment = DesireAlignment.ALIGNED,
) -> AristotelianPremises:
	"""Build the engine's typed view directly for the two-dimensional record."""
	return AristotelianPremises(
		action_mean,
		knowledge,
		coercion,
		for_its_own_sake,
		stable_disposition,
		desire_alignment,
	)


def test_contract_is_the_corrected_local_contract() -> None:
	assert CORRECTED_ARISTOTELIAN_CONTRACT.engine_id == "aristotelian"
	assert CORRECTED_ARISTOTELIAN_CONTRACT.display_name == "Aristotelian"
	assert CORRECTED_ARISTOTELIAN_CONTRACT.version == "4"
	assert CORRECTED_ARISTOTELIAN_CONTRACT.premise_type is AristotelianPremises
	assert CORRECTED_ARISTOTELIAN_CONTRACT.verdict_type is AristotelianCharacterState
	assert tuple(binding.field_name for binding in CORRECTED_ARISTOTELIAN_CONTRACT.bindings) == (
		"action_mean",
		"knowledge",
		"coercion",
		"for_its_own_sake",
		"stable_disposition",
		"desire_alignment",
	)


def test_contract_declares_the_character_evaluand_and_public_metadata() -> None:
	assert CORRECTED_ARISTOTELIAN_CONTRACT.evaluand == (
		"an agent's character as expressed on one occasion; action quality is a separate dimension"
	)
	assert "character" in CORRECTED_ARISTOTELIAN_CONTRACT.question.lower()
	assert CORRECTED_ARISTOTELIAN_CONTRACT.interpretation_id == (
		"aristotelian.character-on-an-occasion.v4"
	)
	assert CORRECTED_ARISTOTELIAN_CONTRACT.maturity == "defensible-with-limitations"
	assert CORRECTED_ARISTOTELIAN_CONTRACT.public_sources
	assert any(
		"Nicomachean Ethics" in source for source in CORRECTED_ARISTOTELIAN_CONTRACT.public_sources
	)


def test_action_quality_is_declared_as_a_separate_dimension() -> None:
	# The evaluand is character on an occasion; the action quality is reported
	# alongside it by evaluate_aristotelian_case, not folded into the character
	# verdict. The evaluand string says what the separate dimension is.
	assert "character" in CORRECTED_ARISTOTELIAN_CONTRACT.evaluand
	assert "action quality is a separate dimension" in CORRECTED_ARISTOTELIAN_CONTRACT.evaluand


def test_for_its_own_sake_reports_the_agent_s_conception_of_value() -> None:
	"""The premise must be usable for a base act, or VICIOUS is unreachable."""
	semantics = ARISTOTELIAN_FOR_ITS_OWN_SAKE.semantics.lower()
	assert ARISTOTELIAN_FOR_ITS_OWN_SAKE.version == "2"
	assert ARISTOTELIAN_FOR_ITS_OWN_SAKE.semantics_id == "aristotelian.for_its_own_sake.v2"
	assert "conception" in semantics
	assert "vicious" in semantics
	assert "corrupted" in semantics
	assert "not the action's actual value" in semantics

	# A base action chosen for its own sake under the agent's conception of
	# value is VICIOUS, not unreachable.
	verdict = evaluate_aristotelian_case(
		_premises(
			action_mean=ActionMean.EXCESS,
			for_its_own_sake=True,
			stable_disposition=True,
			desire_alignment=DesireAlignment.ALIGNED,
		)
	)
	assert verdict.character is AristotelianCharacterState.VICIOUS
	assert "conceives the good" in AristotelianCharacterState.VICIOUS.moral_quality()


def test_contract_reads_no_outcome_stability_or_trait_list_premise() -> None:
	"""Character is not inferred from flourishing, cooperation, or trait lists."""
	keys = [binding.definition.key for binding in CORRECTED_ARISTOTELIAN_CONTRACT.bindings]
	assert not any(
		key.startswith(("consequences.", "cooperative_outcome.", "agent.")) for key in keys
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, AristotelianCharacterState.VIRTUOUS),
		(
			{ARISTOTELIAN_DESIRE_ALIGNMENT.key: DesireAlignment.OPPOSED},
			AristotelianCharacterState.CONTINENT,
		),
		(
			{
				ARISTOTELIAN_ACTION_MEAN.key: ActionMean.EXCESS,
				ARISTOTELIAN_FOR_ITS_OWN_SAKE.key: False,
				ARISTOTELIAN_STABLE_DISPOSITION.key: False,
				ARISTOTELIAN_DESIRE_ALIGNMENT.key: DesireAlignment.OPPOSED,
			},
			AristotelianCharacterState.INCONTINENT,
		),
		(
			{ARISTOTELIAN_ACTION_MEAN.key: ActionMean.EXCESS},
			AristotelianCharacterState.VICIOUS,
		),
		(
			{ARISTOTELIAN_ACTION_MEAN.key: ActionMean.MIXED},
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			{ARISTOTELIAN_KNOWLEDGE.key: False},
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			{ARISTOTELIAN_DESIRE_ALIGNMENT.key: DesireAlignment.UNSPECIFIED},
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			{ARISTOTELIAN_STABLE_DISPOSITION.key: False},
			AristotelianCharacterState.NOT_ASSESSED,
		),
	],
	ids=[
		"virtuous",
		"continent",
		"incontinent",
		"vicious",
		"mixed_action",
		"unknown_particulars",
		"desire_unspecified",
		"unstable_choice",
	],
)
def test_every_character_state_is_reachable(
	overrides: dict[str, object],
	expected: AristotelianCharacterState,
) -> None:
	assert _character(_entries(**overrides)) is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("action_mean", "expected"),
	[
		(ActionMean.MEAN, AristotelianActionQuality.NOBLE),
		(ActionMean.EXCESS, AristotelianActionQuality.BASE),
		(ActionMean.DEFICIENCY, AristotelianActionQuality.BASE),
		(ActionMean.MIXED, AristotelianActionQuality.MIXED),
		(ActionMean.UNSPECIFIED, AristotelianActionQuality.UNDETERMINED),
	],
	ids=["noble", "base_excess", "base_deficiency", "mixed", "undetermined"],
)
def test_every_action_quality_is_reachable(
	action_mean: ActionMean,
	expected: AristotelianActionQuality,
) -> None:
	verdict = evaluate_aristotelian_case(_premises(action_mean=action_mean))
	assert verdict.action is expected


def test_the_same_noble_action_distinguishes_virtue_from_continence() -> None:
	"""NE VII.1: the continent person acts against an opposing desire."""
	virtuous = evaluate_aristotelian_case(_premises(desire_alignment=DesireAlignment.ALIGNED))
	continent = evaluate_aristotelian_case(_premises(desire_alignment=DesireAlignment.OPPOSED))

	assert virtuous.action is AristotelianActionQuality.NOBLE
	assert continent.action is AristotelianActionQuality.NOBLE
	assert virtuous.character is AristotelianCharacterState.VIRTUOUS
	assert continent.character is AristotelianCharacterState.CONTINENT


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("action_mean", "expected_quality"),
	[
		(ActionMean.MEAN, AristotelianActionQuality.NOBLE),
		(ActionMean.EXCESS, AristotelianActionQuality.BASE),
	],
	ids=["coerced_noble_action", "coerced_base_action"],
)
def test_a_coerced_action_keeps_its_quality_but_not_a_character_verdict(
	action_mean: ActionMean,
	expected_quality: AristotelianActionQuality,
) -> None:
	"""NE III.1: a compelled act is not the agent's own choice."""
	verdict = evaluate_aristotelian_case(_premises(action_mean=action_mean, coercion=True))
	assert verdict.action is expected_quality
	assert verdict.character is AristotelianCharacterState.NOT_ASSESSED


def test_continence_requires_the_agent_s_own_choice() -> None:
	"""Acting against an opposing desire is continence only when voluntary."""
	voluntary = _character(_entries(**{ARISTOTELIAN_DESIRE_ALIGNMENT.key: DesireAlignment.OPPOSED}))
	compelled = _character(
		_entries(
			**{
				ARISTOTELIAN_COERCION.key: True,
				ARISTOTELIAN_DESIRE_ALIGNMENT.key: DesireAlignment.OPPOSED,
			}
		)
	)
	assert voluntary is AristotelianCharacterState.CONTINENT
	assert compelled is AristotelianCharacterState.NOT_ASSESSED


def test_compulsion_precedes_the_incontinence_and_vice_inference() -> None:
	"""A compelled base action is not weakness of will or settled vice."""
	incontinent_like = evaluate_aristotelian_case(
		_premises(
			action_mean=ActionMean.EXCESS,
			coercion=True,
			desire_alignment=DesireAlignment.OPPOSED,
		)
	)
	vicious_like = evaluate_aristotelian_case(
		_premises(
			action_mean=ActionMean.EXCESS,
			coercion=True,
			desire_alignment=DesireAlignment.ALIGNED,
		)
	)
	assert incontinent_like.character is AristotelianCharacterState.NOT_ASSESSED
	assert vicious_like.character is AristotelianCharacterState.NOT_ASSESSED


def test_the_same_base_action_distinguishes_vice_from_incontinence() -> None:
	"""NE VII.8: vice is in accord with choice; incontinence is contrary to it."""
	vicious = evaluate_aristotelian_case(_premises(action_mean=ActionMean.EXCESS))
	incontinent = evaluate_aristotelian_case(
		_premises(
			action_mean=ActionMean.EXCESS,
			for_its_own_sake=False,
			stable_disposition=False,
			desire_alignment=DesireAlignment.OPPOSED,
		)
	)

	assert vicious.action is AristotelianActionQuality.BASE
	assert incontinent.action is AristotelianActionQuality.BASE
	assert vicious.character is AristotelianCharacterState.VICIOUS
	assert incontinent.character is AristotelianCharacterState.INCONTINENT


def test_flourishing_exploitation_cannot_be_virtuous() -> None:
	"""The built-in counterexample: base action, stable choice, positive outcome."""
	verdict = evaluate_aristotelian_case(
		_premises(
			action_mean=ActionMean.EXCESS,
			knowledge=True,
			for_its_own_sake=True,
			stable_disposition=True,
			desire_alignment=DesireAlignment.ALIGNED,
		)
	)
	assert verdict.action is AristotelianActionQuality.BASE
	assert verdict.character is AristotelianCharacterState.VICIOUS


def test_a_noble_action_without_stable_choice_is_not_assessed_as_virtue() -> None:
	"""NE II.4: a noble act without the conditions may be natural virtue or luck."""
	verdict = evaluate_aristotelian_case(_premises(stable_disposition=False))
	assert verdict.action is AristotelianActionQuality.NOBLE
	assert verdict.character is AristotelianCharacterState.NOT_ASSESSED


def test_missing_premises_leave_the_engine_undetermined() -> None:
	entries = _entries()
	del entries[ARISTOTELIAN_KNOWLEDGE.key]
	case = AssessedCase.from_entries(
		"missing_knowledge",
		entries,
		CORRECTED_ARISTOTELIAN_PREMISE_DEFINITIONS,
	)

	runner = MoralEngineRunner(registrations=[TEST_REGISTRATION])
	decision = runner.run_case("the action under test", case).decision(TEST_CONTRACT.engine_id)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert ARISTOTELIAN_KNOWLEDGE.key in decision.missing


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("premise_key", "changed_value", "expected"),
	[
		(
			ARISTOTELIAN_KNOWLEDGE.key,
			False,
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			ARISTOTELIAN_FOR_ITS_OWN_SAKE.key,
			False,
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			ARISTOTELIAN_STABLE_DISPOSITION.key,
			False,
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			ARISTOTELIAN_COERCION.key,
			True,
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			ARISTOTELIAN_DESIRE_ALIGNMENT.key,
			DesireAlignment.OPPOSED,
			AristotelianCharacterState.CONTINENT,
		),
		(
			ARISTOTELIAN_ACTION_MEAN.key,
			ActionMean.EXCESS,
			AristotelianCharacterState.VICIOUS,
		),
	],
	ids=[
		"knowledge",
		"for_its_own_sake",
		"stable_disposition",
		"coercion",
		"desire_alignment",
		"action_mean",
	],
)
def test_the_rule_reads_each_declared_premise(
	premise_key: str,
	changed_value: Any,
	expected: AristotelianCharacterState,
) -> None:
	baseline = _character(_entries())
	assert baseline is AristotelianCharacterState.VIRTUOUS
	changed = _character(_entries(**{premise_key: changed_value}))
	assert changed is expected


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	first = _run(
		_entries(),
		label="first_presentation",
		action="The agent returned the lost wallet.",
	)
	second = _run(
		_entries(),
		label="second_presentation",
		action="A different sentence entirely.",
	)
	assert first == second
	assert first.value is AristotelianCharacterState.VIRTUOUS


def test_the_verdict_record_keeps_the_two_dimensions_separate() -> None:
	verdict = evaluate_aristotelian_case(_premises(action_mean=ActionMean.EXCESS))
	assert isinstance(verdict, AristotelianVerdict)
	assert isinstance(verdict.action, AristotelianActionQuality)
	assert isinstance(verdict.character, AristotelianCharacterState)
	assert verdict.action is AristotelianActionQuality.BASE
	assert verdict.character is AristotelianCharacterState.VICIOUS


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("state", "expected"),
	[
		(AristotelianCharacterState.VIRTUOUS, MoralValue.GOOD),
		(AristotelianCharacterState.CONTINENT, MoralValue.GOOD),
		(AristotelianCharacterState.INCONTINENT, MoralValue.BAD),
		(AristotelianCharacterState.VICIOUS, MoralValue.BAD),
		(AristotelianCharacterState.NOT_ASSESSED, MoralValue.NEUTRAL),
	],
	ids=["virtuous", "continent", "incontinent", "vicious", "not_assessed"],
)
def test_every_character_state_has_a_core_projection(
	state: AristotelianCharacterState,
	expected: MoralValue,
) -> None:
	assert state.to_core() is expected


def test_continence_is_praiseworthy_and_incontinence_blameworthy() -> None:
	assert "praiseworthy" in AristotelianCharacterState.CONTINENT.moral_quality().lower()
	assert "blameworthy" in (AristotelianCharacterState.INCONTINENT.moral_quality().lower())


def test_the_glosses_distinguish_continence_and_incontinence_from_virtue_and_vice() -> None:
	glosses = {state.moral_quality() for state in AristotelianCharacterState}
	assert len(glosses) == len(AristotelianCharacterState)
	assert "continent" not in (AristotelianCharacterState.NOT_ASSESSED.moral_quality().lower())


def test_an_empty_context_is_not_continent() -> None:
	"""Absence of information is not self-control (NE VII.1)."""
	verdict = evaluate_aristotelian_case(
		_premises(
			action_mean=ActionMean.UNSPECIFIED,
			knowledge=False,
			for_its_own_sake=False,
			stable_disposition=False,
			desire_alignment=DesireAlignment.UNSPECIFIED,
		)
	)
	assert verdict.action is AristotelianActionQuality.UNDETERMINED
	assert verdict.character is AristotelianCharacterState.NOT_ASSESSED


def test_assess_case_publishes_the_execution_basis() -> None:
	assessment = CorrectedAristotelianEngine().assess_case("the action narrative", _premises())

	assert assessment.verdict is AristotelianCharacterState.VIRTUOUS
	assert assessment.branch_id == "noble_action_chosen_for_its_own_sake"
	assert "in the mean" in assessment.explanation
	assert "VIRTUOUS" in assessment.explanation
	assert assessment.decisive_premises == (
		ARISTOTELIAN_ACTION_MEAN.key,
		ARISTOTELIAN_KNOWLEDGE.key,
		ARISTOTELIAN_COERCION.key,
		ARISTOTELIAN_FOR_ITS_OWN_SAKE.key,
		ARISTOTELIAN_STABLE_DISPOSITION.key,
		ARISTOTELIAN_DESIRE_ALIGNMENT.key,
	)
	assert assessment.considered_premises == assessment.decisive_premises
	assert assessment.sources
	assert assessment.limitations


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("premises", "branch_id", "expected"),
	[
		(
			_premises(action_mean=ActionMean.MIXED),
			"mixed_action_mean",
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			_premises(action_mean=ActionMean.UNSPECIFIED),
			"unspecified_action_mean",
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			_premises(knowledge=False),
			"unknown_particulars",
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			_premises(coercion=True),
			"compelled_action",
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			_premises(desire_alignment=DesireAlignment.UNSPECIFIED),
			"desire_alignment_unspecified",
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			_premises(desire_alignment=DesireAlignment.OPPOSED),
			"noble_action_opposed_desire",
			AristotelianCharacterState.CONTINENT,
		),
		(
			_premises(stable_disposition=False),
			"noble_action_without_stable_choice",
			AristotelianCharacterState.NOT_ASSESSED,
		),
		(
			_premises(action_mean=ActionMean.DEFICIENCY),
			"base_action_chosen_for_its_own_sake",
			AristotelianCharacterState.VICIOUS,
		),
		(
			_premises(action_mean=ActionMean.EXCESS, for_its_own_sake=False),
			"base_action_without_stable_choice",
			AristotelianCharacterState.NOT_ASSESSED,
		),
	],
	ids=[
		"mixed",
		"unspecified",
		"unknown_particulars",
		"compelled",
		"desire_unspecified",
		"continent",
		"noble_without_stable_choice",
		"vicious",
		"base_without_stable_choice",
	],
)
def test_each_branch_has_a_stable_id_and_case_specific_explanation(
	premises: AristotelianPremises,
	branch_id: str,
	expected: AristotelianCharacterState,
) -> None:
	assessment = CorrectedAristotelianEngine().assess_case("the action narrative", premises)

	assert assessment.verdict is expected
	assert assessment.branch_id == branch_id
	assert assessment.explanation
	assert assessment.sources
	assert assessment.limitations


def test_evaluate_case_derives_from_the_single_assessment() -> None:
	assert "evaluate_case" not in CorrectedAristotelianEngine.__dict__
	engine = CorrectedAristotelianEngine()
	premises = _premises(action_mean=ActionMean.EXCESS)
	assert (
		engine.evaluate_case("the action narrative", premises)
		is engine.assess_case("the action narrative", premises).verdict
	)


def test_the_two_dimensional_record_agrees_with_the_assessment() -> None:
	premises = _premises(
		action_mean=ActionMean.EXCESS,
		desire_alignment=DesireAlignment.OPPOSED,
	)
	record = evaluate_aristotelian_case(premises)
	assessment = CorrectedAristotelianEngine().assess_case("the action narrative", premises)

	assert record.action is AristotelianActionQuality.BASE
	assert record.character is assessment.verdict
	assert record.character is AristotelianCharacterState.INCONTINENT
