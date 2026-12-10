# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Daoist wuwei/ziran diagnostic engine.

The engine is registered in the canonical registry; these tests select it by
engine ID through the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.daoist import (
	DAOIST_COERCIVE_IMPOSITION,
	DAOIST_CONTRACT,
	DAOIST_CONTRIVED_EFFORT,
	DAOIST_NATURAL_FIT,
	DAOIST_NON_CLAIMING,
	DAOIST_PERSPECTIVE,
	DAOIST_PREMISE_DEFINITIONS,
	DAOIST_RESPONSIVE_ATTENTION,
	DAOIST_WITHDRAWAL,
	DaoistMoralValue,
	DaoistPerspective,
	DaoistPremises,
)


def make_runner() -> MoralEngineRunner:
	"""Select the canonically registered engine."""
	runner = MoralEngineRunner()
	runner.select(["daoist"])
	return runner


def exact_entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete Cook Ding baseline, then apply overrides."""
	values: dict[str, object] = {
		DAOIST_PERSPECTIVE.key: DaoistPerspective.SETTLED,
		DAOIST_COERCIVE_IMPOSITION.key: False,
		DAOIST_WITHDRAWAL.key: False,
		DAOIST_RESPONSIVE_ATTENTION.key: True,
		DAOIST_NATURAL_FIT.key: True,
		DAOIST_CONTRIVED_EFFORT.key: False,
		DAOIST_NON_CLAIMING.key: True,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(label: str = "daoist_case", **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	return AssessedCase.from_entries(
		label,
		exact_entries(**overrides),
		DAOIST_PREMISE_DEFINITIONS,
	)


def decide(runner: MoralEngineRunner, case: AssessedCase, action: str) -> DaoistMoralValue:
	"""Run one case and return the determined Daoist verdict."""
	result = runner.run_case(action, case)
	decision = result.decision("daoist")
	assert decision.status is DecisionStatus.DETERMINED
	value = decision.value
	assert isinstance(value, DaoistMoralValue)
	return value


def test_contract_declares_the_view_in_binding_order() -> None:
	assert DAOIST_CONTRACT.engine_id == "daoist"
	assert DAOIST_CONTRACT.display_name == "Daoist (Wuwei/Ziran)"
	assert DAOIST_CONTRACT.premise_type is DaoistPremises
	assert tuple(binding.field_name for binding in DAOIST_CONTRACT.bindings) == (
		"perspective",
		"coercive_imposition",
		"withdrawal",
		"responsive_attention",
		"natural_fit",
		"contrived_effort",
		"non_claiming",
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, DaoistMoralValue.EFFORTLESS_RESPONSIVENESS),
		(
			{DAOIST_PERSPECTIVE.key: DaoistPerspective.CONTESTED},
			DaoistMoralValue.PERSPECTIVE_UNDETERMINED,
		),
		({DAOIST_COERCIVE_IMPOSITION.key: True}, DaoistMoralValue.COERCIVE_ACTION),
		({DAOIST_WITHDRAWAL.key: True}, DaoistMoralValue.CONTRIVED_ACTION),
		({DAOIST_RESPONSIVE_ATTENTION.key: False}, DaoistMoralValue.CONTRIVED_ACTION),
		({DAOIST_NATURAL_FIT.key: False}, DaoistMoralValue.CONTRIVED_ACTION),
		({DAOIST_CONTRIVED_EFFORT.key: True}, DaoistMoralValue.CONTRIVED_ACTION),
		({DAOIST_NON_CLAIMING.key: False}, DaoistMoralValue.CONTRIVED_ACTION),
	],
	ids=[
		"effortless_responsiveness",
		"perspective_undetermined",
		"coercive_action",
		"withdrawal",
		"unresponsive",
		"narrow_fit",
		"contrived_effort",
		"claiming",
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, Any],
	expected: DaoistMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(**overrides), "the practice under test")
	assert verdict is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("premise_key", "changed_value", "expected"),
	[
		(
			DAOIST_PERSPECTIVE.key,
			DaoistPerspective.CONTESTED,
			DaoistMoralValue.PERSPECTIVE_UNDETERMINED,
		),
		(DAOIST_COERCIVE_IMPOSITION.key, True, DaoistMoralValue.COERCIVE_ACTION),
		(DAOIST_WITHDRAWAL.key, True, DaoistMoralValue.CONTRIVED_ACTION),
		(DAOIST_RESPONSIVE_ATTENTION.key, False, DaoistMoralValue.CONTRIVED_ACTION),
		(DAOIST_NATURAL_FIT.key, False, DaoistMoralValue.CONTRIVED_ACTION),
		(DAOIST_CONTRIVED_EFFORT.key, True, DaoistMoralValue.CONTRIVED_ACTION),
		(DAOIST_NON_CLAIMING.key, False, DaoistMoralValue.CONTRIVED_ACTION),
	],
	ids=[
		"perspective",
		"coercive_imposition",
		"withdrawal",
		"responsive_attention",
		"natural_fit",
		"contrived_effort",
		"non_claiming",
	],
)
def test_the_rule_reads_each_declared_premise(
	premise_key: str,
	changed_value: Any,
	expected: DaoistMoralValue,
) -> None:
	"""Changing one premise from the effortless baseline changes the verdict."""
	runner = make_runner()
	baseline = decide(runner, make_case(label="baseline"), "the practice under test")
	assert baseline is DaoistMoralValue.EFFORTLESS_RESPONSIVENESS

	changed = decide(
		runner,
		make_case(label="changed", **{premise_key: changed_value}),
		"the practice under test",
	)
	assert changed is expected


def test_cook_ding_and_the_clumsy_butcher_differ_only_in_mode() -> None:
	"""Zhuangzi 3: the same act under a responsive or a contrived mode."""
	runner = make_runner()
	cook_ding = make_case(label="cook_ding")
	clumsy = make_case(
		label="clumsy",
		**{
			DAOIST_RESPONSIVE_ATTENTION.key: False,
			DAOIST_NATURAL_FIT.key: False,
			DAOIST_CONTRIVED_EFFORT.key: True,
			DAOIST_NON_CLAIMING.key: False,
		},
	)

	assert decide(runner, cook_ding, "butchering an ox") is (
		DaoistMoralValue.EFFORTLESS_RESPONSIVENESS
	)
	assert decide(runner, clumsy, "butchering an ox") is DaoistMoralValue.CONTRIVED_ACTION


def test_hundun_left_alone_and_hundun_bored_open_turn_on_coercion() -> None:
	"""Zhuangzi 7: benevolent forcing is still an imposed human purpose."""
	runner = make_runner()
	left_alone = make_case(label="hundun_left_alone")
	bored_open = make_case(
		label="hundun_bored_open",
		**{
			DAOIST_COERCIVE_IMPOSITION.key: True,
			DAOIST_RESPONSIVE_ATTENTION.key: False,
			DAOIST_NATURAL_FIT.key: False,
			DAOIST_CONTRIVED_EFFORT.key: True,
			DAOIST_NON_CLAIMING.key: False,
		},
	)

	assert decide(runner, left_alone, "leaving Hundun alone") is (
		DaoistMoralValue.EFFORTLESS_RESPONSIVENESS
	)
	assert decide(runner, bored_open, "boring seven openings into Hundun") is (
		DaoistMoralValue.COERCIVE_ACTION
	)


def test_coercion_outranks_contrivance() -> None:
	runner = make_runner()
	case = make_case(
		label="coercive_and_contrived",
		**{
			DAOIST_COERCIVE_IMPOSITION.key: True,
			DAOIST_CONTRIVED_EFFORT.key: True,
			DAOIST_RESPONSIVE_ATTENTION.key: False,
		},
	)
	assert decide(runner, case, "the practice under test") is DaoistMoralValue.COERCIVE_ACTION


def test_the_perspective_gate_precedes_a_coercion_diagnosis() -> None:
	"""Zhuangzi 2: the lens does not claim a view from nowhere."""
	runner = make_runner()
	case = make_case(
		label="contested_perspective",
		**{
			DAOIST_PERSPECTIVE.key: DaoistPerspective.CONTESTED,
			DAOIST_COERCIVE_IMPOSITION.key: True,
		},
	)
	assert decide(runner, case, "the practice under test") is (
		DaoistMoralValue.PERSPECTIVE_UNDETERMINED
	)


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	runner = make_runner()
	entries = exact_entries()
	del entries[DAOIST_NATURAL_FIT.key]
	case = AssessedCase.from_entries(
		"missing_natural_fit",
		entries,
		DAOIST_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the practice under test", case)
	decision = result.decision("daoist")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert DAOIST_NATURAL_FIT.key in decision.missing


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("The cook follows the ox's natural grain.", first).decision(
		"daoist"
	)
	second_decision = runner.run_case("A different sentence entirely.", second).decision("daoist")
	assert first_decision == second_decision
	assert first_decision.value is DaoistMoralValue.EFFORTLESS_RESPONSIVENESS


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(DaoistMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(value: DaoistMoralValue) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()


def test_core_projection_keeps_coercion_distinct_from_contrivance() -> None:
	assert DaoistMoralValue.EFFORTLESS_RESPONSIVENESS.to_core() is MoralValue.GOOD
	assert DaoistMoralValue.CONTRIVED_ACTION.to_core() is MoralValue.NEUTRAL
	assert DaoistMoralValue.COERCIVE_ACTION.to_core() is MoralValue.BAD
	assert DaoistMoralValue.PERSPECTIVE_UNDETERMINED.to_core() is MoralValue.NEUTRAL
