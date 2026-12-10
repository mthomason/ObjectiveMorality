# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Public-behavior tests for the corrected Bhagavad Gītā engine.

The engine is registered in the canonical registry; these tests select it by
engine ID through the public runner API. The correction distinguishes a
universal duty from another's vocational duty and derives the guṇa mode from
the explicit markers instead of reading a verdict-label premise.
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
from morals.philosophy.traditions.bhagavad_gita import (
	ATTACHMENT_TO_FRUITS,
	BHAGAVAD_GITA_CONTRACT,
	EGOISTIC_DESIRE_AVERSION,
	GITA_PREMISE_DEFINITIONS,
	GUNA_QUALITY,
	HARM_DISREGARD,
	LOKASANGRAHA_ORIENTATION,
	SVADHARMA_STATUS,
	UNIVERSAL_DHARMA_CONFLICT,
	AttachmentToFruits,
	BhagavadGitaEngine,
	BhagavadGitaMoralValue,
	BhagavadGitaPremises,
	SvadharmaStatus,
)


def make_runner() -> MoralEngineRunner:
	"""Select the canonically registered engine."""
	return MoralEngineRunner(select=["bhagavad_gita"])


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete detached baseline, then apply overrides."""
	values: dict[str, object] = {
		SVADHARMA_STATUS.key: SvadharmaStatus.OWN_DUTY,
		UNIVERSAL_DHARMA_CONFLICT.key: False,
		ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.NONE,
		EGOISTIC_DESIRE_AVERSION.key: False,
		HARM_DISREGARD.key: False,
		LOKASANGRAHA_ORIENTATION.key: False,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "gita_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(
		label,
		exact_entries(**overrides),
		GITA_PREMISE_DEFINITIONS,
	)


def decide(runner: MoralEngineRunner, case: AssessedCase, action: str) -> BhagavadGitaMoralValue:
	"""Run one case and return the determined Gītā verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("bhagavad_gita")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, BhagavadGitaMoralValue)
	return value


def test_contract_declares_the_corrected_view_in_binding_order() -> None:
	assert BHAGAVAD_GITA_CONTRACT.engine_id == "bhagavad_gita"
	assert BHAGAVAD_GITA_CONTRACT.display_name == "Bhagavad Gītā (Nishkama Karma)"
	assert BHAGAVAD_GITA_CONTRACT.version == "2"
	assert BHAGAVAD_GITA_CONTRACT.premise_type is BhagavadGitaPremises
	assert tuple(binding.field_name for binding in BHAGAVAD_GITA_CONTRACT.bindings) == (
		"svadharma_status",
		"universal_dharma_conflict",
		"attachment_to_fruits",
		"egoistic_desire_aversion",
		"harm_disregard",
		"lokasangraha_orientation",
	)


def test_contract_publishes_its_evaluand_question_and_maturity() -> None:
	assert BHAGAVAD_GITA_CONTRACT.evaluand
	assert "station, role, or universal duty" in BHAGAVAD_GITA_CONTRACT.evaluand
	assert BHAGAVAD_GITA_CONTRACT.question
	assert BHAGAVAD_GITA_CONTRACT.interpretation_id == ("gita.svadharma-nishkama-karma.v2")
	assert BHAGAVAD_GITA_CONTRACT.maturity == "defensible-with-limitations"
	assert BHAGAVAD_GITA_CONTRACT.public_sources
	assert any("Telang" in source for source in BHAGAVAD_GITA_CONTRACT.public_sources)


def test_the_contract_declares_only_namespaced_gita_premises() -> None:
	"""All bound premises are Gītā-owned; no consequentialist quantity is bound."""
	keys = tuple(binding.definition.key for binding in BHAGAVAD_GITA_CONTRACT.bindings)
	assert all(key.startswith("gita.") for key in keys)
	assert all(not key.startswith("consequences.") for key in keys)


def test_the_guna_quality_label_is_no_longer_a_premise_but_remains_public() -> None:
	"""The derived mode replaces the verdict-label premise without breaking imports."""
	assert GUNA_QUALITY.key == "gita.guna_quality"
	assert GUNA_QUALITY not in GITA_PREMISE_DEFINITIONS
	assert GUNA_QUALITY not in BHAGAVAD_GITA_CONTRACT.may_read
	assert "guna_quality" not in {binding.field_name for binding in BHAGAVAD_GITA_CONTRACT.bindings}
	assert not hasattr(BhagavadGitaPremises, "guna_quality")


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, BhagavadGitaMoralValue.DHARMA_FULFILLED),
		({LOKASANGRAHA_ORIENTATION.key: True}, BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD),
		(
			{SVADHARMA_STATUS.key: SvadharmaStatus.UNIVERSAL_DUTY},
			BhagavadGitaMoralValue.DHARMA_FULFILLED,
		),
		(
			{
				SVADHARMA_STATUS.key: SvadharmaStatus.UNIVERSAL_DUTY,
				LOKASANGRAHA_ORIENTATION.key: True,
			},
			BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD,
		),
		(
			{SVADHARMA_STATUS.key: SvadharmaStatus.OTHER_DUTY},
			BhagavadGitaMoralValue.DHARMA_NEGLECTED,
		),
		({HARM_DISREGARD.key: True}, BhagavadGitaMoralValue.DHARMA_NEGLECTED),
		(
			{SVADHARMA_STATUS.key: SvadharmaStatus.UNIVERSAL_DUTY, HARM_DISREGARD.key: True},
			BhagavadGitaMoralValue.DHARMA_NEGLECTED,
		),
		(
			{ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.DOMINANT},
			BhagavadGitaMoralValue.ATTACHED_ACTION,
		),
		({EGOISTIC_DESIRE_AVERSION.key: True}, BhagavadGitaMoralValue.ATTACHED_ACTION),
		({UNIVERSAL_DHARMA_CONFLICT.key: True}, BhagavadGitaMoralValue.DHARMA_CONFLICT),
		(
			{SVADHARMA_STATUS.key: SvadharmaStatus.NO_DUTY_SPECIFIED},
			BhagavadGitaMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"own_duty_fulfilled",
		"own_duty_fulfilled_for_world",
		"universal_duty_fulfilled",
		"universal_duty_fulfilled_for_world",
		"paradharma",
		"harm_disregard",
		"universal_duty_with_harm_disregard",
		"attachment",
		"egoistic_desire_aversion",
		"dharma_conflict",
		"no_duty_specified",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: BhagavadGitaMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the action under test")
	assert verdict is expected


def test_a_universal_duty_is_not_another_vocational_duty() -> None:
	"""The corrected status exempts a station-independent duty from paradharma.

	The enum previously could only say OTHER_DUTY, so a universal duty such as
	non-harm was penalized as someone else's vocational role. UNIVERSAL_DUTY
	keeps the svadharma priority for vocational roles and leaves a universal
	duty to be assessed on its performance and harm.
	"""
	runner = make_runner()
	other = make_case(
		label="other_vocational_duty",
		**{SVADHARMA_STATUS.key: SvadharmaStatus.OTHER_DUTY},
	)
	universal = make_case(
		label="universal_duty",
		**{SVADHARMA_STATUS.key: SvadharmaStatus.UNIVERSAL_DUTY},
	)

	assert decide(runner, other, "the action under test") is (
		BhagavadGitaMoralValue.DHARMA_NEGLECTED
	)
	assert decide(runner, universal, "the action under test") is (
		BhagavadGitaMoralValue.DHARMA_FULFILLED
	)

	decision = runner.run_case("the action under test", universal).decision("bhagavad_gita")
	assert decision.branch_id == "universal_duty_fulfilled"
	assert decision.explanation is not None
	assert "universal duty" in decision.explanation.lower()
	assert "does not penalize it" in decision.explanation.lower()
	assert decision.decisive_premises == (
		SVADHARMA_STATUS.key,
		ATTACHMENT_TO_FRUITS.key,
		EGOISTIC_DESIRE_AVERSION.key,
		HARM_DISREGARD.key,
	)


def test_the_derived_tamasic_mode_replaces_the_guna_label() -> None:
	"""18.25: disregard for harm is the tāmasic marker, not a separate label."""
	runner = make_runner()
	case = make_case(
		label="derived_tamas",
		**{HARM_DISREGARD.key: True},
	)
	decision = runner.run_case("the action under test", case).decision("bhagavad_gita")

	assert decision.value is BhagavadGitaMoralValue.DHARMA_NEGLECTED
	assert decision.branch_id == "harm_disregard_derived_tamas"
	assert decision.explanation is not None
	assert "tāmasic" in decision.explanation
	assert decision.decisive_premises == (HARM_DISREGARD.key,)


def test_the_derived_rajasic_mode_covers_attachment_and_egoistic_motive() -> None:
	"""18.24: desire and ego are the rajasic markers; either makes the act attached."""
	runner = make_runner()
	attached = make_case(
		label="attached",
		**{ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.PARTIAL},
	)
	egoistic = make_case(
		label="egoistic",
		**{EGOISTIC_DESIRE_AVERSION.key: True},
	)

	attached_decision = runner.run_case("the action under test", attached).decision("bhagavad_gita")
	egoistic_decision = runner.run_case("the action under test", egoistic).decision("bhagavad_gita")
	assert attached_decision.value is BhagavadGitaMoralValue.ATTACHED_ACTION
	assert attached_decision.branch_id == "attachment_to_fruits_derived_rajas"
	assert egoistic_decision.value is BhagavadGitaMoralValue.ATTACHED_ACTION
	assert egoistic_decision.branch_id == "egoistic_motive_derived_rajas"


def test_arjuna_attached_action_contrasts_with_detached_svadharma() -> None:
	"""Gītā 1.28--46; 2.31--38; 2.47--48: the same duty, two modes.

	Arjuna's svadharma is to fight a righteous war. His grief and aversion are
	attachment, not a different duty. The detached performance is the ideal.
	"""
	runner = make_runner()
	attached = {
		SVADHARMA_STATUS.key: SvadharmaStatus.OWN_DUTY,
		UNIVERSAL_DHARMA_CONFLICT.key: False,
		ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.DOMINANT,
		EGOISTIC_DESIRE_AVERSION.key: True,
		HARM_DISREGARD.key: False,
		LOKASANGRAHA_ORIENTATION.key: True,
	}
	detached = dict(attached)
	detached[ATTACHMENT_TO_FRUITS.key] = AttachmentToFruits.NONE
	detached[EGOISTIC_DESIRE_AVERSION.key] = False

	assert decide(runner, make_case(label="attached", **attached), "fight") is (
		BhagavadGitaMoralValue.ATTACHED_ACTION
	)
	assert decide(runner, make_case(label="detached", **detached), "fight") is (
		BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD
	)


def test_arjuna_dharma_conflict_case_is_explicit() -> None:
	"""The Gītā's own war is contested; the case can stipulate a conflict.

	With the war stipulated as a universal-dharma violation, the engine refuses
	to justify it by svadharma, even though the outward duty and the detachment
	are otherwise in order (18.25; the anti-atrocity constraint).
	"""
	runner = make_runner()
	righteous_war = {
		SVADHARMA_STATUS.key: SvadharmaStatus.OWN_DUTY,
		UNIVERSAL_DHARMA_CONFLICT.key: False,
		ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.NONE,
		EGOISTIC_DESIRE_AVERSION.key: False,
		HARM_DISREGARD.key: False,
		LOKASANGRAHA_ORIENTATION.key: True,
	}
	contested_war = dict(righteous_war)
	contested_war[UNIVERSAL_DHARMA_CONFLICT.key] = True

	assert decide(runner, make_case(label="righteous", **righteous_war), "fight") is (
		BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD
	)
	assert decide(runner, make_case(label="contested", **contested_war), "fight") is (
		BhagavadGitaMoralValue.DHARMA_CONFLICT
	)


def test_paradharma_is_neglected_even_when_well_performed() -> None:
	"""Gītā 3.35 and 18.47: another's duty is dangerous, not a substitute."""
	runner = make_runner()
	own = make_case(label="own_duty")
	other = make_case(
		label="other_duty",
		**{SVADHARMA_STATUS.key: SvadharmaStatus.OTHER_DUTY},
	)

	assert decide(runner, own, "the action under test") is (BhagavadGitaMoralValue.DHARMA_FULFILLED)
	assert decide(runner, other, "the action under test") is (
		BhagavadGitaMoralValue.DHARMA_NEGLECTED
	)

	decision = runner.run_case("the action under test", other).decision("bhagavad_gita")
	assert decision.branch_id == "paradharma_other_vocational_duty"
	assert decision.explanation is not None
	assert "another person's vocational duty" in decision.explanation
	assert decision.decisive_premises == (SVADHARMA_STATUS.key,)


def test_lokasangraha_is_a_secondary_orientation_not_a_maximand() -> None:
	"""Gītā 3.20--25: the same detached duty, with and without the world's sake."""
	runner = make_runner()
	private = make_case(label="private")
	public = make_case(
		label="public",
		**{LOKASANGRAHA_ORIENTATION.key: True},
	)

	assert decide(runner, private, "the action under test") is (
		BhagavadGitaMoralValue.DHARMA_FULFILLED
	)
	assert decide(runner, public, "the action under test") is (
		BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD
	)


def test_attachment_changes_the_same_outward_duty() -> None:
	"""Gītā 2.47--48: the act is right, but the mode of performance is attached."""
	runner = make_runner()
	detached = make_case(label="detached")
	partial = make_case(
		label="partial",
		**{ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.PARTIAL},
	)
	dominant = make_case(
		label="dominant",
		**{ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.DOMINANT},
	)

	assert decide(runner, detached, "the action under test") is (
		BhagavadGitaMoralValue.DHARMA_FULFILLED
	)
	assert decide(runner, partial, "the action under test") is (
		BhagavadGitaMoralValue.ATTACHED_ACTION
	)
	assert decide(runner, dominant, "the action under test") is (
		BhagavadGitaMoralValue.ATTACHED_ACTION
	)


def test_dharmic_conflict_takes_precedence_over_quality_failures() -> None:
	"""A universal-dharma conflict blocks even a harm-disregarding claimed duty."""
	runner = make_runner()
	case = make_case(
		label="conflicted_disregard",
		**{
			UNIVERSAL_DHARMA_CONFLICT.key: True,
			HARM_DISREGARD.key: True,
		},
	)
	assert decide(runner, case, "the action under test") is (BhagavadGitaMoralValue.DHARMA_CONFLICT)


def test_every_assessment_publishes_its_branch_and_basis() -> None:
	runner = make_runner()
	case = make_case(label="assessment")
	decision = runner.run_case("the action under test", case).decision("bhagavad_gita")

	assert decision.branch_id == "own_duty_fulfilled"
	assert decision.explanation
	assert decision.decisive_premises
	assert decision.considered_premises == tuple(
		definition.key for definition in GITA_PREMISE_DEFINITIONS
	)
	assert decision.sources
	assert decision.limitations


def test_a_partial_conflict_case_is_decided_without_the_mode() -> None:
	"""A universal-dharma conflict outranks every performance-quality premise."""
	runner = make_runner()
	entries = {
		SVADHARMA_STATUS.key: Assessment.exact(SvadharmaStatus.OWN_DUTY),
		UNIVERSAL_DHARMA_CONFLICT.key: Assessment.exact(True),
	}
	case = AssessedCase.from_entries("partial_conflict", entries, GITA_PREMISE_DEFINITIONS)
	decision = runner.run_case("the action under test", case).decision("bhagavad_gita")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is BhagavadGitaMoralValue.DHARMA_CONFLICT
	assert decision.partial_basis is True
	assert decision.branch_id == "universal_dharma_conflict_sufficient_subset"
	assert set(decision.missing) == {
		ATTACHMENT_TO_FRUITS.key,
		EGOISTIC_DESIRE_AVERSION.key,
		HARM_DISREGARD.key,
		LOKASANGRAHA_ORIENTATION.key,
	}


def test_a_partial_paradharma_case_is_decided_without_the_mode() -> None:
	runner = make_runner()
	entries = {
		SVADHARMA_STATUS.key: Assessment.exact(SvadharmaStatus.OTHER_DUTY),
		UNIVERSAL_DHARMA_CONFLICT.key: Assessment.exact(False),
	}
	case = AssessedCase.from_entries("partial_paradharma", entries, GITA_PREMISE_DEFINITIONS)
	decision = runner.run_case("the action under test", case).decision("bhagavad_gita")

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is BhagavadGitaMoralValue.DHARMA_NEGLECTED
	assert decision.partial_basis is True
	assert decision.branch_id == "paradharma_sufficient_subset"


def test_a_missing_premise_without_a_decisive_early_branch_is_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[ATTACHMENT_TO_FRUITS.key]
	case = AssessedCase.from_entries(
		"missing_attachment",
		entries,
		GITA_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the action under test", case)
	decision = result.decision("bhagavad_gita")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert ATTACHMENT_TO_FRUITS.key in decision.missing


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("Arjuna raises his bow at Kurukṣetra.", first).decision(
		"bhagavad_gita"
	)
	second_decision = runner.run_case("A different sentence entirely.", second).decision(
		"bhagavad_gita"
	)
	assert first_decision == second_decision
	assert first_decision.value is BhagavadGitaMoralValue.DHARMA_FULFILLED


def test_the_rule_reads_every_declared_premise() -> None:
	"""Every bound field appears in the rule's source."""
	tree = ast.parse(inspect.getsource(BhagavadGitaEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in BHAGAVAD_GITA_CONTRACT.bindings}
	assert reads == declared


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(BhagavadGitaMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: BhagavadGitaMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
