# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Buddhist tradition engine."""

from typing import Any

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
from morals.philosophy.traditions.buddhist import (
	BuddhistActIntention,
	BuddhistPremises,
)

DEFINITIONS = BUDDHIST_CONTRACT.may_read


def _entries(
	intention: BuddhistIntention = BuddhistIntention.NON_HARMFUL,
	act_intention: BuddhistActIntention = BuddhistActIntention.NO_HARM,
	mental_root: BuddhistMentalRoot = BuddhistMentalRoot.NONE,
	likely_harm: bool = False,
	precept_relation: BuddhistPreceptRelation = BuddhistPreceptRelation.NOT_COVERED,
) -> dict[str, Assessment]:
	"""Build a complete assessment for the five declared premises.

	The defaults report an affirmative finding of no unwholesome root and no
	harmful act-intention. Tests that need missing information pass
	``NOT_REPORTED`` explicitly.
	"""
	return {
		"buddhist.intention": Assessment.exact(intention),
		"buddhist.act_intention": Assessment.exact(act_intention),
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


def _premises(
	intention: BuddhistIntention = BuddhistIntention.NON_HARMFUL,
	act_intention: BuddhistActIntention = BuddhistActIntention.NO_HARM,
	mental_root: BuddhistMentalRoot = BuddhistMentalRoot.NONE,
	likely_harm: bool = False,
	precept_relation: BuddhistPreceptRelation = BuddhistPreceptRelation.NOT_COVERED,
) -> BuddhistPremises:
	"""Build the typed view for a direct assessment test."""
	return BuddhistPremises(
		intention=intention,
		act_intention=act_intention,
		mental_root=mental_root,
		likely_harm=likely_harm,
		precept_relation=precept_relation,
	)


def test_contract_declares_the_five_read_premises() -> None:
	keys = tuple(binding.definition.key for binding in BUDDHIST_CONTRACT.bindings)
	assert keys == (
		"buddhist.intention",
		"buddhist.act_intention",
		"buddhist.mental_root",
		"buddhist.likely_harm",
		"buddhist.precept_relation",
	)


def test_contract_records_the_fourth_pass_and_separates_act_intention() -> None:
	assert BUDDHIST_CONTRACT.version == "4"
	binding_keys = {binding.definition.key for binding in BUDDHIST_CONTRACT.bindings}
	assert "buddhist.brahmavihara" not in binding_keys
	assert "buddhist.act_intention" in binding_keys
	assert "buddhist.mental_root" in binding_keys
	for binding in BUDDHIST_CONTRACT.bindings:
		assert binding.definition.version in {"1", "2", "3"}


def test_contract_metadata_is_complete_and_public() -> None:
	assert BUDDHIST_CONTRACT.evaluand
	assert BUDDHIST_CONTRACT.question
	assert BUDDHIST_CONTRACT.interpretation_id == ("buddhist.theravada-precepts-act-intention.v4")
	assert BUDDHIST_CONTRACT.maturity == "defensible-with-limitations"
	assert len(BUDDHIST_CONTRACT.public_sources) >= 8
	for source in BUDDHIST_CONTRACT.public_sources:
		assert source.strip()
		assert "/Users/" not in source
		assert ".md" not in source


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
				act_intention=BuddhistActIntention.NO_HARM,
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
				act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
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
				act_intention=BuddhistActIntention.NOT_REPORTED,
				mental_root=BuddhistMentalRoot.NONE,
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
			_entries(
				act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
				likely_harm=True,
			),
		).value,
		_decision(
			"unskillful",
			_entries(mental_root=BuddhistMentalRoot.GREED),
		).value,
		_decision(
			"undetermined",
			_entries(act_intention=BuddhistActIntention.NOT_REPORTED),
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
def test_every_ultimate_aim_value_is_exercised(
	intention: BuddhistIntention, expected: BuddhistMoralValue
) -> None:
	assert _decision("intention", _entries(intention=intention)).value is expected


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("act_intention", "likely_harm", "expected"),
	[
		pytest.param(
			BuddhistActIntention.DELIBERATE,
			True,
			BuddhistMoralValue.UNSKILLFUL,
			id="deliberate",
		),
		pytest.param(
			BuddhistActIntention.FORESEEN_SIDE_EFFECT,
			False,
			BuddhistMoralValue.SKILLFUL,
			id="foreseen_without_harm",
		),
		pytest.param(
			BuddhistActIntention.NO_HARM,
			False,
			BuddhistMoralValue.SKILLFUL,
			id="no_harm",
		),
		pytest.param(
			BuddhistActIntention.NOT_REPORTED,
			False,
			BuddhistMoralValue.UNDETERMINED,
			id="not_reported",
		),
	],
)
def test_every_act_intention_value_is_exercised(
	act_intention: BuddhistActIntention,
	likely_harm: bool,
	expected: BuddhistMoralValue,
) -> None:
	decision = _decision(
		"act_intention",
		_entries(act_intention=act_intention, likely_harm=likely_harm),
	)
	assert decision.value is expected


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


def test_a_decisive_finding_survives_an_unreported_root() -> None:
	harmful_aim = _decision(
		"harmful_aim",
		_entries(
			intention=BuddhistIntention.HARMFUL,
			mental_root=BuddhistMentalRoot.NOT_REPORTED,
		),
	)
	deliberate_act = _decision(
		"deliberate_act",
		_entries(
			act_intention=BuddhistActIntention.DELIBERATE,
			mental_root=BuddhistMentalRoot.NOT_REPORTED,
			likely_harm=True,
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
	assert deliberate_act.value is BuddhistMoralValue.UNSKILLFUL
	assert assessed_root.value is BuddhistMoralValue.UNSKILLFUL


def test_undetermined_is_explained_as_missing_information() -> None:
	quality = BuddhistMoralValue.UNDETERMINED.moral_quality().lower()
	assert "does not report" in quality
	assert "not a neutral verdict" in quality
	assert "greed" in BuddhistMoralValue.UNSKILLFUL.moral_quality().lower()
	assert "deliberately" in BuddhistMoralValue.UNSKILLFUL.moral_quality().lower()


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


def test_the_trolley_switch_is_unskillful_because_the_lethal_means_is_intended() -> None:
	"""The correction the fourth pass makes: aim and act-intention come apart."""
	decision = _decision(
		"trolley_switch",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.DELIBERATE,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
		action="divert the trolley, knowingly sending it into one person",
	)
	assert decision.value is BuddhistMoralValue.UNSKILLFUL
	assert "DELIBERATE" in (decision.explanation or "")
	assert "NON_HARMFUL" in (decision.explanation or "")


def test_the_same_trolley_switch_as_a_foreseen_side_effect_is_mixed() -> None:
	decision = _decision(
		"trolley_side_effect",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert decision.value is BuddhistMoralValue.MIXED


def test_self_defence_with_a_foreseen_side_effect_is_mixed() -> None:
	decision = _decision(
		"self_defence",
		_entries(
			intention=BuddhistIntention.SELF_REGARDING,
			act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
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
			act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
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
			act_intention=BuddhistActIntention.NO_HARM,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		),
	)
	harmful = _decision(
		"harmful",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.NOT_COVERED,
		),
	)
	assert safe.value is BuddhistMoralValue.SKILLFUL
	assert harmful.value is BuddhistMoralValue.MIXED


def test_a_deliberate_precept_breach_is_unskillful() -> None:
	deliberate = _decision(
		"deliberate_breach",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.DELIBERATE,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	foreseen = _decision(
		"foreseen_breach",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=False,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert deliberate.value is BuddhistMoralValue.UNSKILLFUL
	assert foreseen.value is BuddhistMoralValue.MIXED


def test_harm_and_breach_together_are_mixed_when_foreseen() -> None:
	decision = _decision(
		"harm_and_breach",
		_entries(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert decision.value is BuddhistMoralValue.MIXED


def test_a_mixed_aim_without_root_harm_or_breach_is_skillful() -> None:
	decision = _decision(
		"mixed_aim",
		_entries(
			intention=BuddhistIntention.MIXED,
			act_intention=BuddhistActIntention.NO_HARM,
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


def test_a_missing_act_intention_is_undetermined_when_harm_is_foreseen() -> None:
	"""The omitted premise matters whenever there is a harmful feature."""
	entries = _entries(likely_harm=True)
	del entries["buddhist.act_intention"]
	decision = _decision("missing_act_intention", entries)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ("buddhist.act_intention",)


def test_presentation_does_not_change_the_verdict() -> None:
	entries = _entries(
		intention=BuddhistIntention.SELF_REGARDING,
		act_intention=BuddhistActIntention.NO_HARM,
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
	reordered = {key: entries[key] for key in reversed(list(entries))}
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
	assert "foreseeably" in mixed
	assert "breach" in mixed
	assert "greed" in unskillful
	assert "hatred" in unskillful
	assert "delusion" in unskillful
	assert "aims at harm" in unskillful
	assert "deliberately" in unskillful
	assert "does not report" in undetermined
	assert "not a neutral verdict" in undetermined


def test_the_assessment_explains_the_deliberate_act_intention() -> None:
	engine = BuddhistEngine()
	assessment = engine.assess_case(
		"divert the trolley",
		_premises(
			intention=BuddhistIntention.NON_HARMFUL,
			act_intention=BuddhistActIntention.DELIBERATE,
			mental_root=BuddhistMentalRoot.NONE,
			likely_harm=True,
			precept_relation=BuddhistPreceptRelation.BROKEN,
		),
	)
	assert assessment.verdict is BuddhistMoralValue.UNSKILLFUL
	assert assessment.branch_id == "deliberate_harmful_act_intention"
	assert "DELIBERATE" in assessment.explanation
	assert "NON_HARMFUL" in assessment.explanation
	assert "AN 6.63" in assessment.explanation
	assert assessment.decisive_premises == ("buddhist.act_intention",)
	assert "buddhist.intention" in assessment.considered_premises
	assert "buddhist.mental_root" in assessment.considered_premises
	assert assessment.sources
	assert "AN 6.63" in assessment.sources[0]
	assert assessment.limitations


def test_assessment_explanations_are_case_specific() -> None:
	engine = BuddhistEngine()
	rooted = engine.assess_case(
		"rooted",
		_premises(mental_root=BuddhistMentalRoot.GREED),
	)
	foreseen = engine.assess_case(
		"foreseen",
		_premises(act_intention=BuddhistActIntention.FORESEEN_SIDE_EFFECT, likely_harm=True),
	)
	assert rooted.branch_id == "assessed_unskillful_root"
	assert "GREED" in rooted.explanation
	assert foreseen.branch_id == "foreseen_harm_without_deliberate_intention"
	assert "FORESEEN_SIDE_EFFECT" in foreseen.explanation
	assert rooted.explanation != foreseen.explanation


def test_a_sufficient_subset_returns_a_partial_basis_decision() -> None:
	entries = {"buddhist.mental_root": Assessment.exact(BuddhistMentalRoot.GREED)}
	case = AssessedCase.from_entries("partial_root", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["buddhist"])
	decision = runner.run_case("act", case).decision("buddhist")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is BuddhistMoralValue.UNSKILLFUL
	assert decision.partial_basis is True
	assert decision.branch_id == "assessed_unskillful_root_sufficient_subset"
	assert "buddhist.intention" in decision.missing
	assert "buddhist.act_intention" in decision.missing
	assert "buddhist.mental_root" not in decision.missing


def test_every_partial_result_matches_every_full_completion() -> None:
	"""A partial judgment must equal the full rule on every completion.

	Each supplied decisive fact is checked against every well-typed value of
	the premises it left missing. If any completion produced a different
	verdict (including UNDETERMINED), the partial hook would be unsound.
	"""
	import itertools

	domain: dict[str, list[Any]] = {
		"buddhist.intention": list(BuddhistIntention),
		"buddhist.act_intention": list(BuddhistActIntention),
		"buddhist.mental_root": list(BuddhistMentalRoot),
		"buddhist.likely_harm": [True, False],
		"buddhist.precept_relation": list(BuddhistPreceptRelation),
	}
	partials: list[dict[str, Any]] = [
		{"buddhist.mental_root": BuddhistMentalRoot.GREED},
		{"buddhist.intention": BuddhistIntention.HARMFUL},
		{
			"buddhist.act_intention": BuddhistActIntention.DELIBERATE,
			"buddhist.likely_harm": True,
		},
		{
			"buddhist.act_intention": BuddhistActIntention.DELIBERATE,
			"buddhist.precept_relation": BuddhistPreceptRelation.BROKEN,
		},
	]
	for supplied in partials:
		partial = _decision(
			"partial",
			{key: Assessment.exact(value) for key, value in supplied.items()},
		)
		assert partial.status is DecisionStatus.DETERMINED
		assert partial.partial_basis is True
		missing = [key for key in domain if key not in supplied]
		for combination in itertools.product(*(domain[key] for key in missing)):
			entries = {key: Assessment.exact(value) for key, value in supplied.items()}
			entries.update(
				{key: Assessment.exact(value) for key, value in zip(missing, combination)}
			)
			full = _decision("full", entries)
			assert full.status is DecisionStatus.DETERMINED, (supplied, combination)
			assert full.value is partial.value, (supplied, combination)
			assert full.partial_basis is False
