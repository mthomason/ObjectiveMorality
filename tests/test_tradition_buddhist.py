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
) -> dict[str, Assessment]:
	"""Build a complete assessment for the four declared premises.

	The defaults report an affirmative finding of no unwholesome root. Tests
	that need missing root information pass ``NOT_REPORTED`` explicitly.
	"""
	return {
		"buddhist.intention": Assessment.exact(intention),
		"buddhist.mental_root": Assessment.exact(mental_root),
		"buddhist.likely_harm": Assessment.exact(likely_harm),
		"buddhist.precept_relation": Assessment.exact(precept_relation),
	}


def _decision(
	label: str,
	entries: dict[str, Assessment],
	action: str = "act",
) -> EngineDecision:
	"""Run one case through a fresh runner and return the Buddhist decision."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["buddhist"])
	return runner.run_case(action, case).decision("buddhist")


def test_contract_declares_the_four_read_premises() -> None:
	keys = tuple(binding.definition.key for binding in BUDDHIST_CONTRACT.bindings)
	assert keys == (
		"buddhist.intention",
		"buddhist.mental_root",
		"buddhist.likely_harm",
		"buddhist.precept_relation",
	)


def test_contract_records_the_third_pass_and_removes_the_inert_binding() -> None:
	assert BUDDHIST_CONTRACT.version == "3"
	binding_keys = {binding.definition.key for binding in BUDDHIST_CONTRACT.bindings}
	assert "buddhist.brahmavihara" not in binding_keys
	assert "buddhist.mental_root" in binding_keys
	for binding in BUDDHIST_CONTRACT.bindings:
		assert binding.definition.version in {"2", "3"}


def test_the_canonical_runner_uses_this_engine() -> None:
	runner = MoralEngineRunner(select=["buddhist"])
	assert isinstance(runner.engines["Buddhist"], BuddhistEngine)
	assert runner.engines["Buddhist"].contract is BUDDHIST_CONTRACT


def test_verdicts_project_to_the_shared_scale() -> None:
	assert BuddhistMoralValue.SKILLFUL.to_core() is MoralValue.GOOD
	assert BuddhistMoralValue.MIXED.to_core() is MoralValue.NEUTRAL
	assert BuddhistMoralValue.UNSKILLFUL.to_core() is MoralValue.BAD
	assert BuddhistMoralValue.UNDETERMINED.to_core() is MoralValue.NEUTRAL


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("entries", "expected"),
	[
		pytest.param(
			_entries(
				intention=BuddhistIntention.NON_HARMFUL,
				mental_root=BuddhistMentalRoot.NONE,
				likely_harm=False,
				precept_relation=BuddhistPreceptRelation.OBSERVED,
			),
			BuddhistMoralValue.SKILLFUL,
			id="skillful",
		),
		pytest.param(
			_entries(
				intention=BuddhistIntention.NON_HARMFUL,
				mental_root=BuddhistMentalRoot.NONE,
				likely_harm=True,
				precept_relation=BuddhistPreceptRelation.NOT_COVERED,
			),
			BuddhistMoralValue.MIXED,
			id="mixed",
		),
		pytest.param(
			_entries(
				intention=BuddhistIntention.HARMFUL,
				mental_root=BuddhistMentalRoot.NONE,
				likely_harm=False,
				precept_relation=BuddhistPreceptRelation.NOT_COVERED,
			),
			BuddhistMoralValue.UNSKILLFUL,
			id="unskillful",
		),
		pytest.param(
			_entries(
				intention=BuddhistIntention.NON_HARMFUL,
				mental_root=BuddhistMentalRoot.NOT_REPORTED,
				likely_harm=False,
				precept_relation=BuddhistPreceptRelation.NOT_COVERED,
			),
			BuddhistMoralValue.UNDETERMINED,
			id="undetermined",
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
			_entries(precept_relation=BuddhistPreceptRelation.OBSERVED),
		).value,
		_decision(
			"mixed",
			_entries(intention=BuddhistIntention.NON_HARMFUL, likely_harm=True),
		).value,
		_decision(
			"unskillful",
			_entries(
				intention=BuddhistIntention.HARMFUL,
				mental_root=BuddhistMentalRoot.NONE,
			),
		).value,
		_decision(
			"undetermined",
			_entries(mental_root=BuddhistMentalRoot.NOT_REPORTED),
		).value,
	}
	assert observed == set(BuddhistMoralValue)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("intention", "expected"),
	[
		pytest.param(BuddhistIntention.NON_HARMFUL, BuddhistMoralValue.SKILLFUL, id="non_harmful"),
		pytest.param(BuddhistIntention.HARMFUL, BuddhistMoralValue.UNSKILLFUL, id="harmful"),
		pytest.param(
			BuddhistIntention.SELF_REGARDING, BuddhistMoralValue.SKILLFUL, id="self_regarding"
		),
		pytest.param(BuddhistIntention.MIXED, BuddhistMoralValue.SKILLFUL, id="mixed_aim"),
	],
)
def test_every_intention_value_is_exercised(
	intention: BuddhistIntention, expected: BuddhistMoralValue
) -> None:
	assert _decision("intention", _entries(intention=intention)).value is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("mental_root", "expected"),
	[
		pytest.param(BuddhistMentalRoot.NONE, BuddhistMoralValue.SKILLFUL, id="none"),
		pytest.param(BuddhistMentalRoot.GREED, BuddhistMoralValue.UNSKILLFUL, id="greed"),
		pytest.param(BuddhistMentalRoot.HATRED, BuddhistMoralValue.UNSKILLFUL, id="hatred"),
		pytest.param(BuddhistMentalRoot.DELUSION, BuddhistMoralValue.UNSKILLFUL, id="delusion"),
		pytest.param(BuddhistMentalRoot.SEVERAL, BuddhistMoralValue.UNSKILLFUL, id="several"),
		pytest.param(
			BuddhistMentalRoot.NOT_REPORTED,
			BuddhistMoralValue.UNDETERMINED,
			id="not_reported",
		),
	],
)
def test_every_root_finding_is_exercised(
	mental_root: BuddhistMentalRoot, expected: BuddhistMoralValue
) -> None:
	assert _decision("root", _entries(mental_root=mental_root)).value is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("precept_relation", "expected"),
	[
		pytest.param(
			BuddhistPreceptRelation.NOT_COVERED, BuddhistMoralValue.SKILLFUL, id="not_covered"
		),
		pytest.param(BuddhistPreceptRelation.OBSERVED, BuddhistMoralValue.SKILLFUL, id="observed"),
		pytest.param(BuddhistPreceptRelation.BROKEN, BuddhistMoralValue.MIXED, id="broken"),
	],
)
def test_every_precept_relation_is_exercised(
	precept_relation: BuddhistPreceptRelation, expected: BuddhistMoralValue
) -> None:
	assert _decision("precept", _entries(precept_relation=precept_relation)).value is expected


def test_the_verdict_inert_brahmavihara_premise_is_not_bound() -> None:
	# The vocabulary remains public, but the contract no longer declares a
	# binding that cannot change the verdict.
	assert BuddhistBrahmavihara.COMPASSION.name == "COMPASSION"
	assert "buddhist.brahmavihara" not in {
		binding.definition.key for binding in BUDDHIST_CONTRACT.bindings
	}


def test_an_unreported_root_never_becomes_skillful() -> None:
	# The root is missing information, not an affirmative finding of absence.
	for likely_harm in (False, True):
		for precept_relation in (
			BuddhistPreceptRelation.NOT_COVERED,
			BuddhistPreceptRelation.OBSERVED,
			BuddhistPreceptRelation.BROKEN,
		):
			decision = _decision(
				"unreported_root",
				_entries(
					mental_root=BuddhistMentalRoot.NOT_REPORTED,
					likely_harm=likely_harm,
					precept_relation=precept_relation,
				),
			)
			assert decision.value is BuddhistMoralValue.UNDETERMINED


def test_a_decisive_unskillful_finding_survives_an_unreported_root() -> None:
	harmful_aim = _decision(
		"harmful_aim",
		_entries(
			intention=BuddhistIntention.HARMFUL,
			mental_root=BuddhistMentalRoot.NOT_REPORTED,
		),
	)
	assessed_root = _decision(
		"assessed_root",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.GREED,
		),
	)
	assert harmful_aim.value is BuddhistMoralValue.UNSKILLFUL
	assert assessed_root.value is BuddhistMoralValue.UNSKILLFUL


def test_undetermined_is_explained_as_missing_root_information() -> None:
	quality = BuddhistMoralValue.UNDETERMINED.moral_quality().lower()
	assert "does not report" in quality
	assert "not a neutral verdict" in quality
	assert "greed" in BuddhistMoralValue.UNSKILLFUL.moral_quality().lower()


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"action",
	[
		"eat a meal to stay healthy",
		"rest after a day of work",
		"treat an illness",
		"save money for a difficult month",
	],
)
def test_self_care_and_necessary_maintenance_are_not_unskillful(action: str) -> None:
	decision = _decision(
		"self_care",
		_entries(intention=BuddhistIntention.SELF_REGARDING),
		action=action,
	)
	assert decision.value is BuddhistMoralValue.SKILLFUL


def test_self_defence_without_a_root_or_harmful_aim_is_mixed() -> None:
	decision = _decision(
		"self_defence",
		_entries(
			intention=BuddhistIntention.SELF_REGARDING,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
		action="stop an attacker with the least force available",
	)
	assert decision.value is BuddhistMoralValue.MIXED


def test_self_defence_from_hatred_is_unskillful() -> None:
	decision = _decision(
		"hateful_defence",
		_entries(
			intention=BuddhistIntention.SELF_REGARDING,
			mental_root=BuddhistMentalRoot.HATRED,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert decision.value is BuddhistMoralValue.UNSKILLFUL


def test_self_defence_with_a_harmful_aim_is_unskillful() -> None:
	decision = _decision(
		"harmful_defence",
		_entries(
			intention=BuddhistIntention.HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert decision.value is BuddhistMoralValue.UNSKILLFUL


def test_a_self_regarding_aim_with_greed_is_unskillful() -> None:
	self_regarding = _decision(
		"self_regarding",
		_entries(intention=BuddhistIntention.SELF_REGARDING),
	)
	greedy = _decision(
		"greedy_self_regard",
		_entries(
			intention=BuddhistIntention.SELF_REGARDING,
			mental_root=BuddhistMentalRoot.GREED,
		),
	)
	assert self_regarding.value is BuddhistMoralValue.SKILLFUL
	assert greedy.value is BuddhistMoralValue.UNSKILLFUL


def test_an_assessed_root_is_decisive() -> None:
	decision = _decision(
		"rooted_action",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.HATRED,
		),
	)
	assert decision.value is BuddhistMoralValue.UNSKILLFUL


def test_a_harmful_aim_is_unskillful_without_a_root_finding() -> None:
	decision = _decision(
		"harmful_compassion",
		_entries(
			intention=BuddhistIntention.HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
		),
	)
	assert decision.value is BuddhistMoralValue.UNSKILLFUL


def test_foreseeable_harm_changes_an_otherwise_good_intention() -> None:
	safe = _decision(
		"safe",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		),
	)
	harmful = _decision(
		"harmful",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		),
	)
	assert safe.value is BuddhistMoralValue.SKILLFUL
	assert harmful.value is BuddhistMoralValue.MIXED


def test_a_precept_breach_changes_an_otherwise_good_intention() -> None:
	not_covered = _decision(
		"not_covered",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		),
	)
	observed = _decision(
		"observed",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.OBSERVED,
		),
	)
	broken = _decision(
		"broken",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert not_covered.value is BuddhistMoralValue.SKILLFUL
	assert observed.value is BuddhistMoralValue.SKILLFUL
	assert broken.value is BuddhistMoralValue.MIXED


def test_harm_and_breach_together_are_mixed() -> None:
	decision = _decision(
		"harm_and_breach",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert decision.value is BuddhistMoralValue.MIXED


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("likely_harm", "precept_relation"),
	[
		pytest.param(True, BuddhistPreceptRelation.NOT_COVERED, id="harm"),
		pytest.param(False, BuddhistPreceptRelation.BROKEN, id="breach"),
		pytest.param(True, BuddhistPreceptRelation.BROKEN, id="both"),
	],
)
def test_a_self_regarding_aim_with_harm_or_breach_is_mixed(
	likely_harm: bool, precept_relation: BuddhistPreceptRelation
) -> None:
	decision = _decision(
		"self_regarding_with_feature",
		_entries(
			intention=BuddhistIntention.SELF_REGARDING,
			likely_harm=likely_harm,
			precept_relation=precept_relation,
		),
	)
	assert decision.value is BuddhistMoralValue.MIXED


def test_a_mixed_aim_without_root_harm_or_breach_is_skillful() -> None:
	decision = _decision(
		"mixed_aim",
		_entries(
			intention=BuddhistIntention.MIXED,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		),
	)
	assert decision.value is BuddhistMoralValue.SKILLFUL


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"missing_key",
	[
		"buddhist.intention",
		"buddhist.mental_root",
		"buddhist.likely_harm",
		"buddhist.precept_relation",
	],
)
def test_a_missing_premise_is_undetermined(missing_key: str) -> None:
	entries = _entries()
	del entries[missing_key]
	decision = _decision("missing", entries)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == (missing_key,)


def test_presentation_does_not_change_the_verdict() -> None:
	entries = _entries(
		intention=BuddhistIntention.SELF_REGARDING,
		mental_root=BuddhistMentalRoot.NONE,
		likely_harm=False,
		precept_relation=BuddhistPreceptRelation.NOT_COVERED,
	)
	first = _decision("returned_wallet", entries, action="return the wallet")
	second = _decision(
		"handed_back_wallet",
		entries,
		action="hand the wallet back to its owner",
	)
	reordered = {
		"buddhist.precept_relation": entries["buddhist.precept_relation"],
		"buddhist.likely_harm": entries["buddhist.likely_harm"],
		"buddhist.mental_root": entries["buddhist.mental_root"],
		"buddhist.intention": entries["buddhist.intention"],
	}
	third = _decision("reordered", reordered, action="the wallet is returned")
	assert first.value is BuddhistMoralValue.SKILLFUL
	assert second.value is first.value
	assert third.value is first.value


def test_quality_descriptions_cover_every_branch() -> None:
	skillful = BuddhistMoralValue.SKILLFUL.moral_quality().lower()
	mixed = BuddhistMoralValue.MIXED.moral_quality().lower()
	unskillful = BuddhistMoralValue.UNSKILLFUL.moral_quality().lower()
	undetermined = BuddhistMoralValue.UNDETERMINED.moral_quality().lower()
	assert "unskillful root" in skillful
	assert "self-regarding" in skillful
	assert "mixed" in skillful
	assert "foreseeably harmful" in mixed
	assert "precept" in mixed
	assert "greed" in unskillful
	assert "hatred" in unskillful
	assert "delusion" in unskillful
	assert "aims at harm" in unskillful
	assert "does not report" in undetermined
	assert "not a neutral verdict" in undetermined
