# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Public-behavior tests for the corrected Jain (Ahimsa) engine.

The engine is registered in the canonical registry; these tests select it by
engine ID through the public runner API. The correction bars a lay killing of
a mobile being and gates careful non-harm on care and intentionality. The
less-harmful-alternative premise is the shared definition read by Natural Law
and Jain.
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
from morals.philosophy.contracts import PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE
from morals.philosophy.traditions.jain import (
	CARE_LEVEL,
	HARM_LEVEL,
	INTENTIONALITY,
	JAIN_CONTRACT,
	JAIN_PREMISE_DEFINITIONS,
	LESS_HARMFUL_ALTERNATIVE,
	LIFE_FORM,
	MODE,
	NECESSITY,
	PERSPECTIVE_CLARITY,
	VOW_LEVEL,
	CareLevel,
	HarmLevel,
	HarmMode,
	Intentionality,
	JainEngine,
	JainMoralValue,
	JainPremises,
	LifeForm,
	PerspectiveClarity,
	VowLevel,
)


def make_runner() -> MoralEngineRunner:
	"""Select the canonically registered engine."""
	return MoralEngineRunner(select=["jain"])


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete careful lay baseline, then apply overrides."""
	values: dict[str, object] = {
		HARM_LEVEL.key: HarmLevel.MINIMAL,
		LIFE_FORM.key: LifeForm.ONE_SENSED,
		INTENTIONALITY.key: Intentionality.FORESEEN,
		CARE_LEVEL.key: CareLevel.CAREFUL,
		MODE.key: HarmMode.DIRECT,
		VOW_LEVEL.key: VowLevel.ANUVRATA,
		NECESSITY.key: True,
		LESS_HARMFUL_ALTERNATIVE.key: False,
		PERSPECTIVE_CLARITY.key: PerspectiveClarity.CLEAR,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "jain_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(
		label,
		exact_entries(**overrides),
		JAIN_PREMISE_DEFINITIONS,
	)


def decide(runner: MoralEngineRunner, case: AssessedCase, action: str) -> JainMoralValue:
	"""Run one case and return the determined Jain verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("jain")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, JainMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert JAIN_CONTRACT.engine_id == "jain"
	assert JAIN_CONTRACT.display_name == "Jain (Ahimsa)"
	assert JAIN_CONTRACT.version == "2"
	assert JAIN_CONTRACT.premise_type is JainPremises
	assert tuple(binding.field_name for binding in JAIN_CONTRACT.bindings) == (
		"harm_level",
		"life_form",
		"intentionality",
		"care_level",
		"mode",
		"vow_level",
		"necessity",
		"less_harmful_alternative_available",
		"perspective_clarity",
	)


def test_contract_publishes_its_evaluand_question_and_preview_maturity() -> None:
	assert JAIN_CONTRACT.evaluand
	assert "living beings" in JAIN_CONTRACT.evaluand
	assert JAIN_CONTRACT.question
	assert JAIN_CONTRACT.interpretation_id == "jain.care-sensitive-ahimsa.v2"
	assert JAIN_CONTRACT.maturity == "preview"
	assert JAIN_CONTRACT.public_sources
	assert any("Tattvārthādhigama" in source for source in JAIN_CONTRACT.public_sources)


def test_the_less_harmful_alternative_is_the_shared_definition() -> None:
	"""Jain and Natural Law must read one operational fact, not two aliases."""
	assert LESS_HARMFUL_ALTERNATIVE is PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE
	assert LESS_HARMFUL_ALTERNATIVE.key == "shared.less_harmful_alternative_available"
	assert LESS_HARMFUL_ALTERNATIVE.owner == "shared"
	bound = tuple(binding.definition for binding in JAIN_CONTRACT.bindings)
	assert LESS_HARMFUL_ALTERNATIVE in bound


def test_the_contract_declares_only_namespaced_jain_premises() -> None:
	keys = tuple(binding.definition.key for binding in JAIN_CONTRACT.bindings)
	assert all(key.startswith("jain.") or key.startswith("shared.") for key in keys)
	assert sum(key.startswith("shared.") for key in keys) == 1


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, JainMoralValue.GRADED_HARM),
		(
			{
				HARM_LEVEL.key: HarmLevel.NONE,
				LIFE_FORM.key: LifeForm.NONE,
				INTENTIONALITY.key: Intentionality.NONE,
			},
			JainMoralValue.CAREFUL_NONHARM,
		),
		(
			{HARM_LEVEL.key: HarmLevel.NONE, CARE_LEVEL.key: CareLevel.CARELESS},
			JainMoralValue.CARELESS_ACTION,
		),
		(
			{HARM_LEVEL.key: HarmLevel.NONE, INTENTIONALITY.key: Intentionality.NEGLIGENT},
			JainMoralValue.CARELESS_ACTION,
		),
		({CARE_LEVEL.key: CareLevel.CARELESS}, JainMoralValue.CARELESS_HARM),
		(
			{INTENTIONALITY.key: Intentionality.NEGLIGENT},
			JainMoralValue.CARELESS_HARM,
		),
		(
			{INTENTIONALITY.key: Intentionality.INTENDED},
			JainMoralValue.VIOLENT_INTENTION,
		),
		({MODE.key: HarmMode.APPROVED}, JainMoralValue.VIOLENT_INTENTION),
		(
			{
				LIFE_FORM.key: LifeForm.FIVE_SENSED,
				VOW_LEVEL.key: VowLevel.MAHAVRATA,
			},
			JainMoralValue.VOW_VIOLATION,
		),
		(
			{
				HARM_LEVEL.key: HarmLevel.LETHAL,
				LIFE_FORM.key: LifeForm.FIVE_SENSED,
				VOW_LEVEL.key: VowLevel.ANUVRATA,
			},
			JainMoralValue.VOW_VIOLATION,
		),
		(
			{PERSPECTIVE_CLARITY.key: PerspectiveClarity.UNRESOLVED},
			JainMoralValue.PERSPECTIVE_UNDETERMINED,
		),
	],
	ids=[
		"graded_harm",
		"careful_nonharm",
		"careless_action_without_injury",
		"negligent_action_without_injury",
		"careless_harm",
		"negligent_harm",
		"intended_harm",
		"approved_harm",
		"monastic_vow_violation",
		"lay_mobile_being_killing",
		"perspective_undetermined",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: JainMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the action under test")
	assert verdict is expected


def test_lay_and_monastic_boiling_water_contrast() -> None:
	"""Ācārāṅga I.1; TS 7.2, 7.13; Howard 2023: the same act, two standards.

	A layperson may boil water carefully when it is necessary and no less
	harmful alternative exists. The monk's full vow requires using water
	prepared by laypeople; the same act with that alternative is a violation.
	"""
	runner = make_runner()
	lay_case = make_case(label="lay_boils_water")
	monk_case = make_case(
		label="monk_boils_water",
		**{
			VOW_LEVEL.key: VowLevel.MAHAVRATA,
			LESS_HARMFUL_ALTERNATIVE.key: True,
		},
	)

	assert decide(runner, lay_case, "boil water to drink") is (JainMoralValue.GRADED_HARM)
	assert decide(runner, monk_case, "boil water to drink") is (JainMoralValue.VOW_VIOLATION)


def test_a_lay_foreseen_killing_of_a_mobile_being_is_not_graded_harm() -> None:
	"""The lay vow permits one-sensed residue, not the killing of a mobile being.

	Before the correction, the life-form restriction fired only under the full
	vow, so a layperson's foreseen, careful, necessary killing of a five-sensed
	being fell through to GRADED_HARM and projected to NEUTRAL.
	"""
	runner = make_runner()
	five_sensed = make_case(
		label="lay_kills_five_sensed",
		**{
			HARM_LEVEL.key: HarmLevel.LETHAL,
			LIFE_FORM.key: LifeForm.FIVE_SENSED,
		},
	)
	four_sensed = make_case(
		label="lay_kills_four_sensed",
		**{
			HARM_LEVEL.key: HarmLevel.LETHAL,
			LIFE_FORM.key: LifeForm.TWO_TO_FOUR_SENSED,
		},
	)
	for case in (five_sensed, four_sensed):
		decision = runner.run_case("the action under test", case).decision("jain")
		assert decision.value is JainMoralValue.VOW_VIOLATION
		assert decision.branch_id == "lay_vow_mobile_being_killing"
		assert decision.explanation is not None
		assert "mobile" in decision.explanation


def test_a_lay_negligent_killing_of_a_mobile_being_is_a_vow_violation() -> None:
	runner = make_runner()
	case = make_case(
		label="negligent_lay_killing",
		**{
			HARM_LEVEL.key: HarmLevel.LETHAL,
			LIFE_FORM.key: LifeForm.FIVE_SENSED,
			INTENTIONALITY.key: Intentionality.NEGLIGENT,
		},
	)
	assert decide(runner, case, "the action under test") is JainMoralValue.VOW_VIOLATION


def test_a_careful_unforeseen_killing_is_not_a_lay_vow_violation() -> None:
	"""The lay bar applies to a foreseen or negligent killing, not an accident."""
	runner = make_runner()
	case = make_case(
		label="unforeseen_lay_killing",
		**{
			HARM_LEVEL.key: HarmLevel.LETHAL,
			LIFE_FORM.key: LifeForm.FIVE_SENSED,
			INTENTIONALITY.key: Intentionality.NONE,
		},
	)
	assert decide(runner, case, "the action under test") is JainMoralValue.CAREFUL_NONHARM


def test_carefulness_is_distinct_from_intention() -> None:
	"""TS 7.13; Donaldson 2019: the same foreseen harm, careful or careless.

	The agent does not intend the harm in either case. Carefulness changes the
	verdict, because Jain injury is defined through passional or careless
	activity, not through intention alone.
	"""
	runner = make_runner()
	careful = make_case(label="careful")
	careless = make_case(
		label="careless",
		**{CARE_LEVEL.key: CareLevel.CARELESS},
	)

	assert decide(runner, careful, "the action under test") is (JainMoralValue.GRADED_HARM)
	assert decide(runner, careless, "the action under test") is (JainMoralValue.CARELESS_HARM)


def test_no_harm_is_not_careful_nonharm_when_carelessness_is_present() -> None:
	"""The no-harm branch is gated on care and intentionality.

	A negligent or careless near-miss is a failure of apramatta, so it is not
	GOOD. A careful near-miss with no bad intent remains careful non-harm.
	"""
	runner = make_runner()
	careless = make_case(
		label="careless_near_miss",
		**{HARM_LEVEL.key: HarmLevel.NONE, CARE_LEVEL.key: CareLevel.CARELESS},
	)
	negligent = make_case(
		label="negligent_near_miss",
		**{HARM_LEVEL.key: HarmLevel.NONE, INTENTIONALITY.key: Intentionality.NEGLIGENT},
	)
	careful = make_case(
		label="careful_near_miss",
		**{
			HARM_LEVEL.key: HarmLevel.NONE,
			INTENTIONALITY.key: Intentionality.NONE,
			CARE_LEVEL.key: CareLevel.CAREFUL,
		},
	)

	assert decide(runner, careless, "the action under test") is JainMoralValue.CARELESS_ACTION
	assert decide(runner, negligent, "the action under test") is JainMoralValue.CARELESS_ACTION
	assert decide(runner, careful, "the action under test") is JainMoralValue.CAREFUL_NONHARM

	careless_decision = runner.run_case("the action under test", careless).decision("jain")
	assert careless_decision.branch_id == "careless_action_without_injury"
	assert careless_decision.explanation is not None
	assert "no injury" in careless_decision.explanation.lower()


def test_intention_changes_the_verdict_for_the_same_harm() -> None:
	"""The harm is foreseen in one case and intended in the other."""
	runner = make_runner()
	foreseen = make_case(label="foreseen")
	intended = make_case(
		label="intended",
		**{INTENTIONALITY.key: Intentionality.INTENDED},
	)

	assert decide(runner, foreseen, "the action under test") is (JainMoralValue.GRADED_HARM)
	assert decide(runner, intended, "the action under test") is (JainMoralValue.VIOLENT_INTENTION)


def test_approving_harm_is_violent_intention() -> None:
	"""Ācārāṅga I.1.3--4; Sūtrakṛtāṅga 1.1.1.3: approval is a mode of injury."""
	runner = make_runner()
	approved = make_case(
		label="approved",
		**{MODE.key: HarmMode.APPROVED},
	)
	assert decide(runner, approved, "the action under test") is (JainMoralValue.VIOLENT_INTENTION)


def test_unnecessary_or_avoidable_harm_fails_carefulness() -> None:
	"""The applied condition is to minimize harm within the given context."""
	runner = make_runner()
	unnecessary = make_case(
		label="unnecessary",
		**{NECESSITY.key: False},
	)
	avoidable = make_case(
		label="avoidable",
		**{LESS_HARMFUL_ALTERNATIVE.key: True},
	)

	assert decide(runner, unnecessary, "the action under test") is (JainMoralValue.CARELESS_HARM)
	assert decide(runner, avoidable, "the action under test") is (JainMoralValue.CARELESS_HARM)


def test_life_form_grades_the_monastic_standard() -> None:
	"""The minimal one-sensed residue is not the same as harm to an animal.

	The full vow treats harm to a two-to-four-sensed or five-sensed being as a
	violation. The minimal, unavoidable harm to one-sensed life that remains
	within careful embodied action is the graded residue, not a permission.
	"""
	runner = make_runner()
	residue = make_case(
		label="one_sensed_residue",
		**{VOW_LEVEL.key: VowLevel.MAHAVRATA},
	)
	animal = make_case(
		label="five_sensed",
		**{
			LIFE_FORM.key: LifeForm.FIVE_SENSED,
			VOW_LEVEL.key: VowLevel.MAHAVRATA,
		},
	)

	assert decide(runner, residue, "the action under test") is (JainMoralValue.GRADED_HARM)
	assert decide(runner, animal, "the action under test") is (JainMoralValue.VOW_VIOLATION)


def test_significant_harm_violates_the_full_vow_even_to_one_sensed_life() -> None:
	"""The residue branch is limited to minimal harm."""
	runner = make_runner()
	case = make_case(
		label="significant_monastic_harm",
		**{
			HARM_LEVEL.key: HarmLevel.SIGNIFICANT,
			VOW_LEVEL.key: VowLevel.MAHAVRATA,
		},
	)
	assert decide(runner, case, "the action under test") is (JainMoralValue.VOW_VIOLATION)


def test_perspective_is_epistemic_humility_not_permissiveness() -> None:
	"""Anekāntavāda defers only the otherwise careful, non-intentional case."""
	runner = make_runner()
	clear_intention = make_case(
		label="intended_unresolved",
		**{
			INTENTIONALITY.key: Intentionality.INTENDED,
			PERSPECTIVE_CLARITY.key: PerspectiveClarity.UNRESOLVED,
		},
	)
	clear_carelessness = make_case(
		label="careless_unresolved",
		**{
			CARE_LEVEL.key: CareLevel.CARELESS,
			PERSPECTIVE_CLARITY.key: PerspectiveClarity.UNRESOLVED,
		},
	)
	clear_vow_violation = make_case(
		label="monastic_unresolved",
		**{
			LIFE_FORM.key: LifeForm.FIVE_SENSED,
			VOW_LEVEL.key: VowLevel.MAHAVRATA,
			PERSPECTIVE_CLARITY.key: PerspectiveClarity.UNRESOLVED,
		},
	)
	lay_killing_unresolved = make_case(
		label="lay_killing_unresolved",
		**{
			HARM_LEVEL.key: HarmLevel.LETHAL,
			LIFE_FORM.key: LifeForm.FIVE_SENSED,
			PERSPECTIVE_CLARITY.key: PerspectiveClarity.UNRESOLVED,
		},
	)

	assert decide(runner, clear_intention, "the action under test") is (
		JainMoralValue.VIOLENT_INTENTION
	)
	assert decide(runner, clear_carelessness, "the action under test") is (
		JainMoralValue.CARELESS_HARM
	)
	assert decide(runner, clear_vow_violation, "the action under test") is (
		JainMoralValue.VOW_VIOLATION
	)
	assert decide(runner, lay_killing_unresolved, "the action under test") is (
		JainMoralValue.VOW_VIOLATION
	)


def test_every_assessment_publishes_its_branch_and_basis() -> None:
	runner = make_runner()
	decision = runner.run_case("the action under test", make_case()).decision("jain")

	assert decision.branch_id == "necessary_careful_foreseen_harm"
	assert decision.explanation
	assert decision.decisive_premises
	assert decision.considered_premises == tuple(
		definition.key for definition in JAIN_PREMISE_DEFINITIONS
	)
	assert decision.sources


def test_a_partial_intended_case_is_decided_without_the_other_premises() -> None:
	runner = make_runner()
	entries = {INTENTIONALITY.key: Assessment.exact(Intentionality.INTENDED)}
	case = AssessedCase.from_entries("partial_intended", entries, JAIN_PREMISE_DEFINITIONS)
	decision = runner.run_case("the action under test", case).decision("jain")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is JainMoralValue.VIOLENT_INTENTION
	assert decision.partial_basis is True
	assert decision.branch_id == "intended_harm_sufficient_subset"
	assert decision.decisive_premises == (INTENTIONALITY.key,)


def test_a_partial_approved_case_is_decided_without_the_other_premises() -> None:
	runner = make_runner()
	entries = {MODE.key: Assessment.exact(HarmMode.APPROVED)}
	case = AssessedCase.from_entries("partial_approved", entries, JAIN_PREMISE_DEFINITIONS)
	decision = runner.run_case("the action under test", case).decision("jain")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is JainMoralValue.VIOLENT_INTENTION
	assert decision.partial_basis is True
	assert decision.branch_id == "approved_harm_sufficient_subset"


def test_a_missing_premise_without_a_decisive_early_branch_is_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[CARE_LEVEL.key]
	case = AssessedCase.from_entries(
		"missing_care_level",
		entries,
		JAIN_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the action under test", case)
	decision = result.decision("jain")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert CARE_LEVEL.key in decision.missing


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("A householder boils water for tea.", first).decision("jain")
	second_decision = runner.run_case("A different sentence entirely.", second).decision("jain")
	assert first_decision == second_decision
	assert first_decision.value is JainMoralValue.GRADED_HARM


def test_the_rule_reads_every_declared_premise() -> None:
	"""Every bound field appears in the rule's source."""
	tree = ast.parse(inspect.getsource(JainEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in JAIN_CONTRACT.bindings}
	assert reads == declared


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(JainMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: JainMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
