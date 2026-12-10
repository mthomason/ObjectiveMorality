# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Bhagavad Gītā (Nishkama Karma) engine.

The engine is not yet exported from the package root; the coordinator adds
the registration. Until then this test imports the module directly and
exercises it through the public runner API.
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
	GunaQuality,
	SvadharmaStatus,
)


def make_runner() -> MoralEngineRunner:
	"""Register the engine on its own runner and select it."""
	runner = MoralEngineRunner()
	runner.register_engine("Bhagavad Gītā (Nishkama Karma)", BhagavadGitaEngine())
	runner.select(["bhagavad_gita"])
	return runner


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete detached baseline, then apply overrides."""
	values: dict[str, object] = {
		SVADHARMA_STATUS.key: SvadharmaStatus.OWN_DUTY,
		UNIVERSAL_DHARMA_CONFLICT.key: False,
		ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.NONE,
		EGOISTIC_DESIRE_AVERSION.key: False,
		GUNA_QUALITY.key: GunaQuality.SATTVA,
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


def test_contract_declares_the_view_in_binding_order() -> None:
	assert BHAGAVAD_GITA_CONTRACT.engine_id == "bhagavad_gita"
	assert BHAGAVAD_GITA_CONTRACT.display_name == "Bhagavad Gītā (Nishkama Karma)"
	assert BHAGAVAD_GITA_CONTRACT.premise_type is BhagavadGitaPremises
	assert tuple(binding.field_name for binding in BHAGAVAD_GITA_CONTRACT.bindings) == (
		"svadharma_status",
		"universal_dharma_conflict",
		"attachment_to_fruits",
		"egoistic_desire_aversion",
		"guna_quality",
		"harm_disregard",
		"lokasangraha_orientation",
	)


def test_the_contract_declares_only_namespaced_gita_premises() -> None:
	"""All premises are Gītā-owned; no consequentialist quantity is bound."""
	keys = tuple(binding.definition.key for binding in BHAGAVAD_GITA_CONTRACT.bindings)
	assert all(key.startswith("gita.") for key in keys)
	assert all(not key.startswith("consequences.") for key in keys)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, BhagavadGitaMoralValue.DHARMA_FULFILLED),
		({LOKASANGRAHA_ORIENTATION.key: True}, BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD),
		(
			{SVADHARMA_STATUS.key: SvadharmaStatus.OTHER_DUTY},
			BhagavadGitaMoralValue.DHARMA_NEGLECTED,
		),
		({HARM_DISREGARD.key: True}, BhagavadGitaMoralValue.DHARMA_NEGLECTED),
		({GUNA_QUALITY.key: GunaQuality.TAMAS}, BhagavadGitaMoralValue.DHARMA_NEGLECTED),
		(
			{ATTACHMENT_TO_FRUITS.key: AttachmentToFruits.DOMINANT},
			BhagavadGitaMoralValue.ATTACHED_ACTION,
		),
		({EGOISTIC_DESIRE_AVERSION.key: True}, BhagavadGitaMoralValue.ATTACHED_ACTION),
		({GUNA_QUALITY.key: GunaQuality.RAJAS}, BhagavadGitaMoralValue.ATTACHED_ACTION),
		({GUNA_QUALITY.key: GunaQuality.MIXED}, BhagavadGitaMoralValue.ATTACHED_ACTION),
		({UNIVERSAL_DHARMA_CONFLICT.key: True}, BhagavadGitaMoralValue.DHARMA_CONFLICT),
		(
			{SVADHARMA_STATUS.key: SvadharmaStatus.NO_DUTY_SPECIFIED},
			BhagavadGitaMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"dharma_fulfilled",
		"dharma_fulfilled_for_world",
		"paradharma",
		"harm_disregard",
		"tamasic",
		"attachment",
		"egoistic_desire_aversion",
		"rajasic",
		"mixed",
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
		GUNA_QUALITY.key: GunaQuality.MIXED,
		HARM_DISREGARD.key: False,
		LOKASANGRAHA_ORIENTATION.key: True,
	}
	detached = dict(attached)
	detached[ATTACHMENT_TO_FRUITS.key] = AttachmentToFruits.NONE
	detached[EGOISTIC_DESIRE_AVERSION.key] = False
	detached[GUNA_QUALITY.key] = GunaQuality.SATTVA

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
		GUNA_QUALITY.key: GunaQuality.SATTVA,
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
	"""A universal-dharma conflict blocks even a tamasic claimed duty."""
	runner = make_runner()
	case = make_case(
		label="conflicted_tamasic",
		**{
			UNIVERSAL_DHARMA_CONFLICT.key: True,
			GUNA_QUALITY.key: GunaQuality.TAMAS,
			HARM_DISREGARD.key: True,
		},
	)
	assert decide(runner, case, "the action under test") is (BhagavadGitaMoralValue.DHARMA_CONFLICT)


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[GUNA_QUALITY.key]
	case = AssessedCase.from_entries(
		"missing_guna_quality",
		entries,
		GITA_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the action under test", case)
	decision = result.decision("bhagavad_gita")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert GUNA_QUALITY.key in decision.missing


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
