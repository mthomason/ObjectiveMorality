# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected 0.8 Rossian engine.

The corrected engine is self-contained in
``morals/philosophy/traditions/rossian.py`` and is not yet bound by the
coordinator in the shared registry. These tests register its own contract on a
private runner, so the classic v1 Rossian fixture is untouched.
"""

from typing import Mapping, Optional

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	DutyType,
	EngineAssessment,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.rossian import (
	CORRECTED_ROSSIAN_CONTRACT,
	ROSSIAN_CORRECTED_PREMISE_DEFINITIONS,
	ROSSIAN_DUTIES_UPHELD,
	ROSSIAN_DUTIES_VIOLATED,
	ROSSIAN_UPHELD_DEGREES,
	ROSSIAN_VIOLATED_DEGREES,
	CorrectedRossianEngine,
	DutyDegree,
	RossianAssessment,
	RossianMoralVerdict,
	RossianPremises,
	evaluate_rossian_case,
)

CONTRACT = CORRECTED_ROSSIAN_CONTRACT
DEFINITIONS = ROSSIAN_CORRECTED_PREMISE_DEFINITIONS
REGISTRATION = EngineRegistration(
	CONTRACT,
	"morals.philosophy.traditions.rossian:CorrectedRossianEngine",
	CorrectedRossianEngine,
	canonical=True,
)


def _entries(
	upheld: tuple[DutyType, ...] = (),
	violated: tuple[DutyType, ...] = (),
	upheld_degrees: Optional[Mapping[DutyType, DutyDegree]] = None,
	violated_degrees: Optional[Mapping[DutyType, DutyDegree]] = None,
) -> dict[str, Assessment]:
	"""Build a complete assessment from duty lists and their degree mappings."""
	return {
		ROSSIAN_DUTIES_UPHELD.key: Assessment.exact(upheld),
		ROSSIAN_DUTIES_VIOLATED.key: Assessment.exact(violated),
		ROSSIAN_UPHELD_DEGREES.key: Assessment.exact(dict(upheld_degrees or {})),
		ROSSIAN_VIOLATED_DEGREES.key: Assessment.exact(dict(violated_degrees or {})),
	}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "rossian_case",
	action: str = "a described action",
) -> EngineDecision:
	"""Run one assessed case through the corrected engine."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner(registrations=[REGISTRATION])
	return runner.run_case(action, case).decision(CONTRACT.engine_id)


def _value(entries: dict[str, Assessment]) -> RossianMoralVerdict:
	"""Return the determined verdict, failing when the case is undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, RossianMoralVerdict)
	return decision.value


def test_contract_declares_the_corrected_identity_and_view() -> None:
	assert CONTRACT.engine_id == "rossian"
	assert CONTRACT.display_name == "Rossian"
	assert CONTRACT.version == "3"
	assert CONTRACT.premise_type is RossianPremises
	assert tuple(binding.field_name for binding in CONTRACT.bindings) == (
		"duties_upheld",
		"duties_violated",
		"upheld_degrees",
		"violated_degrees",
	)


def test_contract_declares_the_prima_facie_act_evaluand_and_public_metadata() -> None:
	assert CONTRACT.evaluand == "one act's prima facie status"
	assert "prima facie" in CONTRACT.question.lower()
	assert CONTRACT.interpretation_id == "rossian.prima-facie-partial-order.v3"
	assert CONTRACT.maturity == "defensible-with-limitations"
	assert CONTRACT.public_sources
	assert any("The Right and the Good" in source for source in CONTRACT.public_sources)


def test_the_verdict_vocabulary_has_no_legacy_conflict_member() -> None:
	assert {member.name for member in RossianMoralVerdict} == {
		"NOT_OVERRIDDEN",
		"PRIMA_FACIE_OVERRIDDEN",
		"JUDGMENT_REQUIRED",
		"INSUFFICIENT_INFORMATION",
	}
	assert not hasattr(RossianMoralVerdict, "CONFLICTING")
	assert not hasattr(RossianMoralVerdict, "PERMISSIBLE")
	assert not hasattr(RossianMoralVerdict, "IMPERMISSIBLE")


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("entries", "expected"),
	[
		(
			_entries(
				upheld=(DutyType.BENEFICENCE,),
				upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
			),
			RossianMoralVerdict.NOT_OVERRIDDEN,
		),
		(
			_entries(
				violated=(DutyType.FIDELITY,),
				violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
			),
			RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN,
		),
		(
			_entries(
				upheld=(DutyType.FIDELITY,),
				violated=(DutyType.JUSTICE,),
				upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
				violated_degrees={DutyType.JUSTICE: DutyDegree.MODERATE},
			),
			RossianMoralVerdict.JUDGMENT_REQUIRED,
		),
		(
			_entries(),
			RossianMoralVerdict.INSUFFICIENT_INFORMATION,
		),
	],
	ids=[
		"not_overridden",
		"prima_facie_overridden",
		"judgment_required",
		"insufficient_information",
	],
)
def test_every_verdict_member_is_reachable(
	entries: dict[str, Assessment], expected: RossianMoralVerdict
) -> None:
	assert _value(entries) is expected


def test_degree_still_ranks_the_same_duty_against_itself() -> None:
	"""The degree condition remains where Ross's text supports it: same duty."""
	slight = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SLIGHT},
		)
	)
	serious = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		)
	)

	assert slight is RossianMoralVerdict.NOT_OVERRIDDEN
	assert serious is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN


def test_non_maleficence_outranks_beneficence_at_an_equal_degree() -> None:
	"""The one cross-duty constraint Ross states is encoded in both directions."""
	non_maleficence_violated = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			violated=(DutyType.NON_MALEFICENCE,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
			violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.MODERATE},
		)
	)
	non_maleficence_upheld = _value(
		_entries(
			upheld=(DutyType.NON_MALEFICENCE,),
			violated=(DutyType.BENEFICENCE,),
			upheld_degrees={DutyType.NON_MALEFICENCE: DutyDegree.MODERATE},
			violated_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
		)
	)

	assert non_maleficence_violated is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert non_maleficence_upheld is RossianMoralVerdict.NOT_OVERRIDDEN


def test_non_maleficence_outranks_beneficence_without_a_degree_threshold() -> None:
	"""Ross states the cross-duty comparison without a degree condition.

	A slight non-maleficence violation still outweighs a serious beneficence
	fulfillment, and the converse ranking holds in the other direction. The
	engine does not invent an "at least as serious" threshold for a comparison
	Ross leaves unqualified (RG pp. 21-22).
	"""
	violated_slight = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			violated=(DutyType.NON_MALEFICENCE,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.SERIOUS},
			violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SLIGHT},
		)
	)
	upheld_slight = _value(
		_entries(
			upheld=(DutyType.NON_MALEFICENCE,),
			violated=(DutyType.BENEFICENCE,),
			upheld_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SLIGHT},
			violated_degrees={DutyType.BENEFICENCE: DutyDegree.SERIOUS},
		)
	)

	assert violated_slight is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert upheld_slight is RossianMoralVerdict.NOT_OVERRIDDEN


def test_weighty_perfect_obligations_outrank_the_positive_duties() -> None:
	"""Fidelity, reparation, and gratitude are weighty, not absolute."""
	perfect_upheld = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.BENEFICENCE, DutyType.SELF_IMPROVEMENT),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
			violated_degrees={
				DutyType.BENEFICENCE: DutyDegree.SLIGHT,
				DutyType.SELF_IMPROVEMENT: DutyDegree.MODERATE,
			},
		)
	)
	perfect_violated = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE, DutyType.SELF_IMPROVEMENT),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={
				DutyType.BENEFICENCE: DutyDegree.SLIGHT,
				DutyType.SELF_IMPROVEMENT: DutyDegree.MODERATE,
			},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		)
	)

	assert perfect_upheld is RossianMoralVerdict.NOT_OVERRIDDEN
	assert perfect_violated is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN


def test_perfect_obligations_outrank_positive_duties_without_a_degree_threshold() -> None:
	"""A slight fidelity claim outranks a serious beneficence claim.

	Ross says a great deal of stringency belongs to the perfect obligations
	(RG pp. 41-42); the engine does not add a degree condition that the text
	does not state.
	"""
	perfect_violated = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.SERIOUS},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SLIGHT},
		)
	)
	perfect_upheld = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.BENEFICENCE,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.SLIGHT},
			violated_degrees={DutyType.BENEFICENCE: DutyDegree.SERIOUS},
		)
	)

	assert perfect_violated is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert perfect_upheld is RossianMoralVerdict.NOT_OVERRIDDEN


def test_unranked_cross_duty_comparisons_require_judgment() -> None:
	"""The engine does not invent a hierarchy between justice and fidelity."""
	fidelity_upheld = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.JUSTICE,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
			violated_degrees={DutyType.JUSTICE: DutyDegree.MODERATE},
		)
	)
	justice_upheld = _value(
		_entries(
			upheld=(DutyType.JUSTICE,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.JUSTICE: DutyDegree.MODERATE},
			violated_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
		)
	)

	assert fidelity_upheld is RossianMoralVerdict.JUDGMENT_REQUIRED
	assert justice_upheld is RossianMoralVerdict.JUDGMENT_REQUIRED


def test_a_genuine_conflict_is_judgment_required_not_missing_information() -> None:
	value = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.JUSTICE,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
			violated_degrees={DutyType.JUSTICE: DutyDegree.SERIOUS},
		)
	)

	assert value is RossianMoralVerdict.JUDGMENT_REQUIRED
	assert value.name != "INSUFFICIENT_INFORMATION"


def test_an_empty_assessment_is_missing_information_not_a_conflict() -> None:
	value = _value(_entries())

	assert value is RossianMoralVerdict.INSUFFICIENT_INFORMATION
	assert value.name != "JUDGMENT_REQUIRED"


def test_an_incomplete_degree_mapping_is_missing_information_not_a_conflict() -> None:
	missing_upheld_degree = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			upheld_degrees={},
		)
	)
	missing_violated_degree = _value(
		_entries(
			violated=(DutyType.NON_MALEFICENCE,),
			violated_degrees={},
		)
	)

	assert missing_upheld_degree is RossianMoralVerdict.INSUFFICIENT_INFORMATION
	assert missing_violated_degree is RossianMoralVerdict.INSUFFICIENT_INFORMATION


def test_the_same_duty_on_both_sides_is_not_cancelled() -> None:
	equal = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
			violated_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
		)
	)
	violated_stronger = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		)
	)
	upheld_stronger = _value(
		_entries(
			upheld=(DutyType.FIDELITY,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
			violated_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
		)
	)

	assert equal is RossianMoralVerdict.JUDGMENT_REQUIRED
	assert violated_stronger is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert upheld_stronger is RossianMoralVerdict.NOT_OVERRIDDEN


def test_adding_a_dominated_duty_does_not_change_the_verdict() -> None:
	"""There is no entry-count threshold: dominated duties do not raise a bar."""
	without_extra = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.SLIGHT},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		)
	)
	with_extra = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE, DutyType.SELF_IMPROVEMENT),
			violated=(DutyType.FIDELITY,),
			upheld_degrees={
				DutyType.BENEFICENCE: DutyDegree.SLIGHT,
				DutyType.SELF_IMPROVEMENT: DutyDegree.SLIGHT,
			},
			violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		)
	)

	assert without_extra is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert with_extra is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN


def test_adding_an_unranked_duty_changes_the_verdict_for_a_principled_reason() -> None:
	"""New information can create an unranked comparison, not merely a count."""
	determinate = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			violated=(DutyType.NON_MALEFICENCE,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
			violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SERIOUS},
		)
	)
	unranked = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE, DutyType.SELF_IMPROVEMENT),
			violated=(DutyType.NON_MALEFICENCE,),
			upheld_degrees={
				DutyType.BENEFICENCE: DutyDegree.MODERATE,
				DutyType.SELF_IMPROVEMENT: DutyDegree.SLIGHT,
			},
			violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SERIOUS},
		)
	)

	assert determinate is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert unranked is RossianMoralVerdict.JUDGMENT_REQUIRED


def test_duplicate_duty_entries_do_not_add_weight() -> None:
	single = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE,),
			violated=(DutyType.NON_MALEFICENCE,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
			violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SERIOUS},
		)
	)
	duplicated = _value(
		_entries(
			upheld=(DutyType.BENEFICENCE, DutyType.BENEFICENCE),
			violated=(DutyType.NON_MALEFICENCE,),
			upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
			violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SERIOUS},
		)
	)

	assert single is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert duplicated is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN


def test_an_absent_required_premise_is_undetermined() -> None:
	entries = _entries(
		upheld=(DutyType.BENEFICENCE,),
		violated=(DutyType.NON_MALEFICENCE,),
		upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
		violated_degrees={DutyType.NON_MALEFICENCE: DutyDegree.SERIOUS},
	)
	del entries[ROSSIAN_VIOLATED_DEGREES.key]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == (ROSSIAN_VIOLATED_DEGREES.key,)


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	entries = _entries(
		upheld=(DutyType.FIDELITY,),
		violated=(DutyType.JUSTICE,),
		upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
		violated_degrees={DutyType.JUSTICE: DutyDegree.MODERATE},
	)
	reordered = {key: entries[key] for key in reversed(list(entries))}

	first = _run(entries, label="first_label", action="First wording of the action.")
	second = _run(
		entries,
		label="second_label",
		action="A different description with the same declared premises.",
	)
	third = _run(reordered, label="third_label", action="First wording of the action.")

	assert first.status is DecisionStatus.DETERMINED
	assert second.status is DecisionStatus.DETERMINED
	assert third.status is DecisionStatus.DETERMINED
	assert first.value is RossianMoralVerdict.JUDGMENT_REQUIRED
	assert first.value is second.value
	assert first.value is third.value


def test_the_engine_does_not_claim_all_things_considered_actual_duty() -> None:
	"""The single-act premises cannot establish the greatest balance among all acts."""
	not_overridden = RossianMoralVerdict.NOT_OVERRIDDEN.moral_quality()
	overridden = RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN.moral_quality()

	assert "prima facie right" in not_overridden
	assert "the act is prima facie permitted" not in not_overridden
	assert "all-things-considered right" in not_overridden
	assert "prima facie" in overridden
	assert "not necessarily blameworthy" in overridden
	assert "stands with no upheld duty against it" in overridden


def _assessment(
	upheld: tuple[DutyType, ...] = (),
	violated: tuple[DutyType, ...] = (),
	upheld_degrees: Optional[Mapping[DutyType, DutyDegree]] = None,
	violated_degrees: Optional[Mapping[DutyType, DutyDegree]] = None,
) -> RossianAssessment:
	"""Build the typed view and return the verdict with its explanation."""
	return evaluate_rossian_case(
		RossianPremises(
			upheld,
			violated,
			dict(upheld_degrees or {}),
			dict(violated_degrees or {}),
		)
	)


def test_not_overridden_explanation_distinguishes_a_required_component_from_permission() -> None:
	"""An act may keep a promise and do more; the component is not the whole act."""
	required_component = _assessment(
		upheld=(DutyType.FIDELITY,),
		upheld_degrees={DutyType.FIDELITY: DutyDegree.MODERATE},
	)
	permitted = _assessment(
		upheld=(DutyType.BENEFICENCE,),
		upheld_degrees={DutyType.BENEFICENCE: DutyDegree.MODERATE},
	)

	assert required_component.verdict is RossianMoralVerdict.NOT_OVERRIDDEN
	assert "includes a prima facie required component" in required_component.explanation
	assert "does not make the whole act prima facie required" in required_component.explanation
	assert "not merely permitted" not in required_component.explanation
	assert permitted.verdict is RossianMoralVerdict.NOT_OVERRIDDEN
	assert "prima facie permitted" in permitted.explanation
	assert "not shown to include a required component" in permitted.explanation


def test_outweighed_violation_explanation_says_permitted_not_required() -> None:
	assessment = _assessment(
		upheld=(DutyType.FIDELITY,),
		violated=(DutyType.BENEFICENCE,),
		upheld_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		violated_degrees={DutyType.BENEFICENCE: DutyDegree.SLIGHT},
	)

	assert assessment.verdict is RossianMoralVerdict.NOT_OVERRIDDEN
	assert "prima facie permitted, not shown to be required" in assessment.explanation


def test_a_lone_violated_duty_is_prima_facie_wrong_without_an_outweighing() -> None:
	"""No upheld duty exists, so the gloss must not say it was outweighed."""
	assessment = _assessment(
		violated=(DutyType.FIDELITY,),
		violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
	)

	assert assessment.verdict is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert "no upheld duty is listed" in assessment.explanation
	assert "prima facie wrong" in assessment.explanation
	assert "outweighs the upheld" not in assessment.explanation


def test_explanation_names_the_duty_with_a_missing_degree() -> None:
	assessment = _assessment(
		upheld=(DutyType.BENEFICENCE,),
		upheld_degrees={},
	)

	assert assessment.verdict is RossianMoralVerdict.INSUFFICIENT_INFORMATION
	assert isinstance(assessment, RossianAssessment)
	assert "BENEFICENCE" in assessment.explanation
	assert "no prima facie verdict can be derived" in assessment.explanation


def test_every_verdict_member_has_a_core_mapping_and_quality() -> None:
	for member in RossianMoralVerdict:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()

	assert RossianMoralVerdict.NOT_OVERRIDDEN.to_core() is MoralValue.GOOD
	assert RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN.to_core() is MoralValue.BAD
	assert RossianMoralVerdict.JUDGMENT_REQUIRED.to_core() is MoralValue.NEUTRAL
	assert RossianMoralVerdict.INSUFFICIENT_INFORMATION.to_core() is MoralValue.NEUTRAL


def test_the_verdict_gloss_does_not_claim_the_whole_act_is_required() -> None:
	gloss = RossianMoralVerdict.NOT_OVERRIDDEN.moral_quality()
	assert "prima facie permitted or includes a prima facie required component" in gloss
	assert "prima facie permitted or required" not in gloss


def _typed_assessment(
	upheld: tuple[DutyType, ...] = (),
	violated: tuple[DutyType, ...] = (),
	upheld_degrees: Optional[Mapping[DutyType, DutyDegree]] = None,
	violated_degrees: Optional[Mapping[DutyType, DutyDegree]] = None,
) -> EngineAssessment:
	"""Run the engine's assessment path on one typed view."""
	premises = RossianPremises(
		upheld,
		violated,
		dict(upheld_degrees or {}),
		dict(violated_degrees or {}),
	)
	return CorrectedRossianEngine().assess_case("a described action", premises)


def test_assess_case_publishes_the_execution_basis() -> None:
	assessment = _typed_assessment(
		upheld=(DutyType.FIDELITY,),
		violated=(DutyType.BENEFICENCE,),
		upheld_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
		violated_degrees={DutyType.BENEFICENCE: DutyDegree.SLIGHT},
	)

	assert assessment.verdict is RossianMoralVerdict.NOT_OVERRIDDEN
	assert assessment.branch_id == "upheld_tendencies_outweigh_violated"
	assert "upheld side" in assessment.explanation
	assert assessment.decisive_premises == (
		ROSSIAN_DUTIES_UPHELD.key,
		ROSSIAN_DUTIES_VIOLATED.key,
		ROSSIAN_UPHELD_DEGREES.key,
		ROSSIAN_VIOLATED_DEGREES.key,
	)
	assert assessment.considered_premises == assessment.decisive_premises
	assert assessment.sources
	assert any("completeness flag" in limitation for limitation in assessment.limitations)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("upheld", "violated", "upheld_degrees", "violated_degrees", "branch_id", "expected"),
	[
		(
			(DutyType.BENEFICENCE,),
			(),
			{},
			{},
			"incomplete_upheld_degrees",
			RossianMoralVerdict.INSUFFICIENT_INFORMATION,
		),
		(
			(),
			(DutyType.NON_MALEFICENCE,),
			{},
			{},
			"incomplete_violated_degrees",
			RossianMoralVerdict.INSUFFICIENT_INFORMATION,
		),
		((), (), {}, {}, "no_duties_listed", RossianMoralVerdict.INSUFFICIENT_INFORMATION),
		(
			(DutyType.BENEFICENCE,),
			(),
			{DutyType.BENEFICENCE: DutyDegree.MODERATE},
			{},
			"no_duties_violated",
			RossianMoralVerdict.NOT_OVERRIDDEN,
		),
		(
			(),
			(DutyType.FIDELITY,),
			{},
			{DutyType.FIDELITY: DutyDegree.SERIOUS},
			"no_duties_upheld",
			RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN,
		),
		(
			(DutyType.BENEFICENCE,),
			(DutyType.NON_MALEFICENCE,),
			{DutyType.BENEFICENCE: DutyDegree.MODERATE},
			{DutyType.NON_MALEFICENCE: DutyDegree.SLIGHT},
			"violated_tendencies_outweigh_upheld",
			RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN,
		),
		(
			(DutyType.FIDELITY,),
			(DutyType.BENEFICENCE,),
			{DutyType.FIDELITY: DutyDegree.SLIGHT},
			{DutyType.BENEFICENCE: DutyDegree.SERIOUS},
			"upheld_tendencies_outweigh_violated",
			RossianMoralVerdict.NOT_OVERRIDDEN,
		),
		(
			(DutyType.FIDELITY,),
			(DutyType.JUSTICE,),
			{DutyType.FIDELITY: DutyDegree.MODERATE},
			{DutyType.JUSTICE: DutyDegree.MODERATE},
			"unranked_duties_require_judgment",
			RossianMoralVerdict.JUDGMENT_REQUIRED,
		),
	],
	ids=[
		"incomplete_upheld",
		"incomplete_violated",
		"no_duties",
		"no_violated",
		"no_upheld",
		"violated_outweighs",
		"upheld_outweighs",
		"unranked",
	],
)
def test_each_branch_has_a_stable_id_and_explanation(
	upheld: tuple[DutyType, ...],
	violated: tuple[DutyType, ...],
	upheld_degrees: Mapping[DutyType, DutyDegree],
	violated_degrees: Mapping[DutyType, DutyDegree],
	branch_id: str,
	expected: RossianMoralVerdict,
) -> None:
	assessment = _typed_assessment(upheld, violated, upheld_degrees, violated_degrees)

	assert assessment.verdict is expected
	assert assessment.branch_id == branch_id
	assert assessment.explanation
	assert assessment.sources
	assert assessment.limitations


def test_one_sided_empty_lists_are_negative_assessments_with_a_documented_limit() -> None:
	assessment = _typed_assessment(
		violated=(DutyType.FIDELITY,),
		violated_degrees={DutyType.FIDELITY: DutyDegree.SERIOUS},
	)

	assert assessment.verdict is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	assert "no upheld duty is listed" in assessment.explanation
	assert any("completeness flag" in limitation for limitation in assessment.limitations)


def test_evaluate_case_derives_from_the_single_assessment() -> None:
	assert "evaluate_case" not in CorrectedRossianEngine.__dict__
	premises = RossianPremises(
		(DutyType.FIDELITY,),
		(DutyType.JUSTICE,),
		{DutyType.FIDELITY: DutyDegree.MODERATE},
		{DutyType.JUSTICE: DutyDegree.MODERATE},
	)
	engine = CorrectedRossianEngine()
	assessment = engine.assess_case("a described action", premises)
	assert engine.evaluate_case("a described action", premises) is assessment.verdict
	assert evaluate_rossian_case(premises).explanation == assessment.explanation
