# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Buddhist tradition engine."""

import pytest

from morals import (
	BUDDHIST_CONTRACT,
	AssessedCase,
	Assessment,
	BuddhistBrahmavihara,
	BuddhistEngine,
	BuddhistIntention,
	BuddhistMentalRoot,
	BuddhistMoralValue,
	BuddhistPreceptRelation,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)

DEFINITIONS = BUDDHIST_CONTRACT.may_read


def _entries(
	intention: BuddhistIntention = BuddhistIntention.NON_HARMFUL,
	mental_root: BuddhistMentalRoot = BuddhistMentalRoot.NONE,
	likely_harm: bool = False,
	precept_relation: BuddhistPreceptRelation = BuddhistPreceptRelation.NOT_COVERED,
	brahmavihara: BuddhistBrahmavihara = BuddhistBrahmavihara.NONE,
) -> dict[str, Assessment]:
	"""Build a complete assessment for the five declared premises."""
	return {
		"buddhist.intention": Assessment.exact(intention),
		"buddhist.mental_root": Assessment.exact(mental_root),
		"buddhist.likely_harm": Assessment.exact(likely_harm),
		"buddhist.precept_relation": Assessment.exact(precept_relation),
		"buddhist.brahmavihara": Assessment.exact(brahmavihara),
	}


def _decision(
	label: str,
	entries: dict[str, Assessment],
	action: str = "act",
) -> EngineDecision:
	"""Run one case through a fresh runner and return the Buddhist decision."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner()
	runner.register_engine("Buddhist", BuddhistEngine())
	runner.select(["buddhist"])
	return runner.run_case(action, case).decision("buddhist")


def test_contract_declares_the_five_namespaced_premises() -> None:
	keys = tuple(binding.definition.key for binding in BUDDHIST_CONTRACT.bindings)
	assert keys == (
		"buddhist.intention",
		"buddhist.mental_root",
		"buddhist.likely_harm",
		"buddhist.precept_relation",
		"buddhist.brahmavihara",
	)


def test_verdicts_project_to_the_shared_scale() -> None:
	assert BuddhistMoralValue.SKILLFUL.to_core() is MoralValue.GOOD
	assert BuddhistMoralValue.MIXED.to_core() is MoralValue.NEUTRAL
	assert BuddhistMoralValue.UNSKILLFUL.to_core() is MoralValue.BAD


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("entries", "expected"),
	[
		pytest.param(
			_entries(
				intention=BuddhistIntention.NON_HARMFUL,
				mental_root=BuddhistMentalRoot.NONE,
				likely_harm=False,
				precept_relation=BuddhistPreceptRelation.OBSERVED,
				brahmavihara=BuddhistBrahmavihara.COMPASSION,
			),
			BuddhistMoralValue.SKILLFUL,
			id="skillful",
		),
		pytest.param(
			_entries(
				intention=BuddhistIntention.NON_HARMFUL,
				mental_root=BuddhistMentalRoot.NONE,
				likely_harm=True,
				precept_relation=BuddhistPreceptRelation.BROKEN,
				brahmavihara=BuddhistBrahmavihara.COMPASSION,
			),
			BuddhistMoralValue.MIXED,
			id="mixed",
		),
		pytest.param(
			_entries(
				intention=BuddhistIntention.HARMFUL,
				mental_root=BuddhistMentalRoot.HATRED,
				likely_harm=True,
				precept_relation=BuddhistPreceptRelation.BROKEN,
				brahmavihara=BuddhistBrahmavihara.NONE,
			),
			BuddhistMoralValue.UNSKILLFUL,
			id="unskillful",
		),
	],
)
def test_every_verdict_member_is_reached(
	entries: dict[str, Assessment], expected: BuddhistMoralValue
) -> None:
	decision = _decision("verdict", entries)
	assert decision.value is expected


def test_the_implemented_branches_have_no_unreachable_verdict() -> None:
	observed = {
		_decision(
			"skillful",
			_entries(
				precept_relation=BuddhistPreceptRelation.OBSERVED,
				brahmavihara=BuddhistBrahmavihara.COMPASSION,
			),
		).value,
		_decision(
			"mixed",
			_entries(
				likely_harm=True,
				precept_relation=BuddhistPreceptRelation.BROKEN,
				brahmavihara=BuddhistBrahmavihara.COMPASSION,
			),
		).value,
		_decision(
			"unskillful",
			_entries(
				intention=BuddhistIntention.HARMFUL,
				mental_root=BuddhistMentalRoot.HATRED,
			),
		).value,
	}
	assert observed == set(BuddhistMoralValue)


def test_harmful_aim_is_unskillful_even_when_the_act_also_harms() -> None:
	non_harmful = _decision(
		"non_harmful_aim",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
			brahmavihara=BuddhistBrahmavihara.COMPASSION,
		),
	)
	harmful = _decision(
		"harmful_aim",
		_entries(
			intention=BuddhistIntention.HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
			brahmavihara=BuddhistBrahmavihara.COMPASSION,
		),
	)
	assert non_harmful.value is BuddhistMoralValue.MIXED
	assert harmful.value is BuddhistMoralValue.UNSKILLFUL


def test_foreseeable_harm_changes_an_otherwise_good_intention() -> None:
	safe = _decision(
		"safe",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
			brahmavihara=BuddhistBrahmavihara.COMPASSION,
		),
	)
	harmful = _decision(
		"harmful",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
			brahmavihara=BuddhistBrahmavihara.COMPASSION,
		),
	)
	assert safe.value is BuddhistMoralValue.SKILLFUL
	assert harmful.value is BuddhistMoralValue.MIXED


def test_each_declared_premise_can_change_the_verdict() -> None:
	baseline = _entries(
		intention=BuddhistIntention.NON_HARMFUL,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.OBSERVED,
		brahmavihara=BuddhistBrahmavihara.COMPASSION,
	)
	assert _decision("baseline", baseline).value is BuddhistMoralValue.SKILLFUL

	with_greed = _entries(
		intention=BuddhistIntention.NON_HARMFUL,
		mental_root=BuddhistMentalRoot.GREED,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.OBSERVED,
		brahmavihara=BuddhistBrahmavihara.COMPASSION,
	)
	assert _decision("greed", with_greed).value is BuddhistMoralValue.UNSKILLFUL

	with_self_serving = _entries(
		intention=BuddhistIntention.SELF_SERVING,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		brahmavihara=BuddhistBrahmavihara.NONE,
	)
	assert _decision("self_serving", with_self_serving).value is BuddhistMoralValue.UNSKILLFUL

	with_self_serving_and_compassion = _entries(
		intention=BuddhistIntention.SELF_SERVING,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		brahmavihara=BuddhistBrahmavihara.COMPASSION,
	)
	assert (
		_decision("self_serving_with_compassion", with_self_serving_and_compassion).value
		is BuddhistMoralValue.MIXED
	)

	with_harm = _entries(
		intention=BuddhistIntention.NON_HARMFUL,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=True,
		precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		brahmavihara=BuddhistBrahmavihara.COMPASSION,
	)
	assert _decision("harm", with_harm).value is BuddhistMoralValue.MIXED

	with_breach = _entries(
		intention=BuddhistIntention.NON_HARMFUL,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.BROKEN,
		brahmavihara=BuddhistBrahmavihara.COMPASSION,
	)
	assert _decision("breach", with_breach).value is BuddhistMoralValue.MIXED


def test_a_missing_premise_is_undetermined() -> None:
	entries = _entries()
	del entries["buddhist.brahmavihara"]
	decision = _decision("missing", entries)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ("buddhist.brahmavihara",)


def test_presentation_does_not_change_the_verdict() -> None:
	entries = _entries(
		intention=BuddhistIntention.NON_HARMFUL,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		brahmavihara=BuddhistBrahmavihara.COMPASSION,
	)
	first = _decision("returned_wallet", entries, action="return the wallet")
	second = _decision(
		"handed_back_wallet",
		entries,
		action="hand the wallet back to its owner",
	)
	reordered = {
		"buddhist.brahmavihara": entries["buddhist.brahmavihara"],
		"buddhist.precept_relation": entries["buddhist.precept_relation"],
		"buddhist.likely_harm": entries["buddhist.likely_harm"],
		"buddhist.mental_root": entries["buddhist.mental_root"],
		"buddhist.intention": entries["buddhist.intention"],
	}
	third = _decision("reordered", reordered, action="the wallet is returned")
	assert first.value is BuddhistMoralValue.SKILLFUL
	assert second.value is first.value
	assert third.value is first.value
