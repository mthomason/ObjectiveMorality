# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior of the corrected Islamic (Ashʿarī) engine.

The engine separates the jurisprudential category from the epistemic strength
of the evidence. A probable command is still an obligation with probable
confidence; it is not a recommendation. An opposing reason judgment does not
create an interpretive conflict on the declared Ashʿarī reading.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	JudgmentStatus,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.islamic_ethics import (
	EPISTEMIC_STRENGTH,
	ISLAMIC_ETHICS_CONTRACT,
	REASON_JUDGMENT,
	RULING_CATEGORY,
	TEXT_SOURCE,
	TEXT_STATUS,
	AshariEngine,
	EpistemicStrength,
	IslamicMoralValue,
	IslamicPremises,
	ReasonJudgment,
	RevealedRuling,
	TextSource,
	TextualStatus,
)

DEFINITIONS = tuple(binding.definition for binding in ISLAMIC_ETHICS_CONTRACT.bindings)


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		RULING_CATEGORY.key: RevealedRuling.OBLIGATORY,
		EPISTEMIC_STRENGTH.key: EpistemicStrength.DEFINITIVE,
		REASON_JUDGMENT.key: ReasonJudgment.SILENT,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "islamic_ethics_case",
	action: str = "a described action",
) -> EngineDecision:
	"""Run one assessed case through a runner with only this engine selected."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner()
	runner.select(["islamic_ethics"])
	return runner.run_case(action, case).decision("islamic_ethics")


def _value(entries: dict[str, Assessment]) -> IslamicMoralValue:
	"""Return the determined verdict, failing when the case is undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, IslamicMoralValue)
	return decision.value


def test_contract_declares_the_identity_and_binding_order() -> None:
	assert ISLAMIC_ETHICS_CONTRACT.engine_id == "islamic_ethics"
	assert ISLAMIC_ETHICS_CONTRACT.display_name == "Islamic (Ashʿarī)"
	assert ISLAMIC_ETHICS_CONTRACT.version == "3"
	assert ISLAMIC_ETHICS_CONTRACT.premise_type is IslamicPremises
	assert tuple(binding.field_name for binding in ISLAMIC_ETHICS_CONTRACT.bindings) == (
		"ruling_category",
		"epistemic_strength",
		"reason_judgment",
	)


def test_contract_metadata_is_complete_and_public() -> None:
	assert ISLAMIC_ETHICS_CONTRACT.evaluand
	assert ISLAMIC_ETHICS_CONTRACT.question
	assert ISLAMIC_ETHICS_CONTRACT.interpretation_id == ("islamic.ashari-five-categories.v3")
	assert ISLAMIC_ETHICS_CONTRACT.maturity == "preview"
	assert len(ISLAMIC_ETHICS_CONTRACT.public_sources) >= 5
	for source in ISLAMIC_ETHICS_CONTRACT.public_sources:
		assert source.strip()
		assert "/Users/" not in source
		assert ".md" not in source


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, IslamicMoralValue.OBLIGATORY),
		(
			{RULING_CATEGORY.key: RevealedRuling.RECOMMENDED},
			IslamicMoralValue.RECOMMENDED,
		),
		(
			{RULING_CATEGORY.key: RevealedRuling.PERMITTED},
			IslamicMoralValue.PERMITTED,
		),
		(
			{RULING_CATEGORY.key: RevealedRuling.DISAPPROVED},
			IslamicMoralValue.DISAPPROVED,
		),
		(
			{RULING_CATEGORY.key: RevealedRuling.FORBIDDEN},
			IslamicMoralValue.FORBIDDEN,
		),
		(
			{RULING_CATEGORY.key: RevealedRuling.SILENT},
			IslamicMoralValue.PERMITTED,
		),
		(
			{RULING_CATEGORY.key: RevealedRuling.UNKNOWN},
			IslamicMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"obligatory",
		"recommended",
		"permitted",
		"disapproved",
		"forbidden",
		"silent_permits",
		"unknown_undetermined",
	],
)
def test_every_produced_verdict_member_is_reachable(
	overrides: dict[str, Any], expected: IslamicMoralValue
) -> None:
	assert _value(_entries(**overrides)) is expected


def test_a_probable_command_is_obligatory_with_probable_confidence() -> None:
	"""The first-pass category error: ẓannī evidence is not a recommendation."""
	probable = _run(_entries(**{EPISTEMIC_STRENGTH.key: EpistemicStrength.PROBABLE}))
	assert probable.value is IslamicMoralValue.OBLIGATORY
	assert "probable" in (probable.explanation or "").lower()
	assert "ẓannī" in (probable.explanation or "")
	assert probable.branch_id == "obligatory_probable"


def test_a_probable_prohibition_is_forbidden_with_probable_confidence() -> None:
	probable = _run(
		_entries(
			**{
				RULING_CATEGORY.key: RevealedRuling.FORBIDDEN,
				EPISTEMIC_STRENGTH.key: EpistemicStrength.PROBABLE,
			}
		)
	)
	assert probable.value is IslamicMoralValue.FORBIDDEN
	assert "probable" in (probable.explanation or "").lower()
	assert probable.branch_id == "forbidden_probable"


def test_a_definitive_recommendation_stays_a_recommendation() -> None:
	"""Strength does not turn a recommendation into an obligation."""
	recommended = _run(
		_entries(
			**{
				RULING_CATEGORY.key: RevealedRuling.RECOMMENDED,
				EPISTEMIC_STRENGTH.key: EpistemicStrength.DEFINITIVE,
			}
		)
	)
	assert recommended.value is IslamicMoralValue.RECOMMENDED
	assert "definitive" in (recommended.explanation or "").lower()
	assert recommended.branch_id == "recommended_definitive"


def test_an_opposing_reason_judgment_does_not_invent_an_interpretive_conflict() -> None:
	"""The school follows revelation; the engine notes the tension, not a crisis."""
	command = _run(_entries(**{REASON_JUDGMENT.key: ReasonJudgment.OPPOSES}))
	prohibition = _run(
		_entries(
			**{
				RULING_CATEGORY.key: RevealedRuling.FORBIDDEN,
				REASON_JUDGMENT.key: ReasonJudgment.OPPOSES,
			}
		)
	)
	assert command.value is IslamicMoralValue.OBLIGATORY
	assert prohibition.value is IslamicMoralValue.FORBIDDEN
	assert "no independent authority" in (command.explanation or "")
	assert "taʾwīl" in (command.explanation or "")
	assert any("taʾwīl" in limitation for limitation in command.limitations)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"reason_judgment", list(ReasonJudgment)
)
def test_reason_does_not_change_the_revealed_category(
	reason_judgment: ReasonJudgment,
) -> None:
	"""Reason is not a second source of obligation on this reading."""
	for category, expected in (
		(RevealedRuling.OBLIGATORY, IslamicMoralValue.OBLIGATORY),
		(RevealedRuling.RECOMMENDED, IslamicMoralValue.RECOMMENDED),
		(RevealedRuling.DISAPPROVED, IslamicMoralValue.DISAPPROVED),
		(RevealedRuling.FORBIDDEN, IslamicMoralValue.FORBIDDEN),
	):
		value = _value(
			_entries(
				**{
					RULING_CATEGORY.key: category,
					REASON_JUDGMENT.key: reason_judgment,
				}
			)
		)
		assert value is expected


def test_reason_does_not_create_obligation_when_the_text_is_silent() -> None:
	"""The declared Muʿtazilī rival would obligate or forbid here; this school does not."""
	for reason_judgment in ReasonJudgment:
		value = _value(
			_entries(
				**{
					RULING_CATEGORY.key: RevealedRuling.SILENT,
					REASON_JUDGMENT.key: reason_judgment,
				}
			)
		)
		assert value is IslamicMoralValue.PERMITTED


def test_silence_and_permission_do_not_depend_on_strength() -> None:
	for category in (RevealedRuling.SILENT, RevealedRuling.PERMITTED):
		for strength in EpistemicStrength:
			value = _value(
				_entries(
					**{
						RULING_CATEGORY.key: category,
						EPISTEMIC_STRENGTH.key: strength,
					}
				)
			)
			assert value is IslamicMoralValue.PERMITTED


def test_unknown_strength_leaves_a_positive_category_undetermined() -> None:
	decision = _run(_entries(**{EPISTEMIC_STRENGTH.key: EpistemicStrength.UNKNOWN}))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is IslamicMoralValue.UNDETERMINED
	assert decision.branch_id == "unknown_epistemic_strength"


def test_the_retained_interpretive_conflict_member_is_not_produced() -> None:
	"""The member remains public vocabulary but the corrected rule never returns it."""
	assert IslamicMoralValue.INTERPRETIVE_CONFLICT.to_core() is MoralValue.NEUTRAL
	assert IslamicMoralValue.INTERPRETIVE_CONFLICT.judgment_status() is JudgmentStatus.CONFLICT
	assert "does not produce it" in (IslamicMoralValue.INTERPRETIVE_CONFLICT.moral_quality())
	old_trigger = _run(_entries(**{REASON_JUDGMENT.key: ReasonJudgment.OPPOSES}))
	assert old_trigger.value is not IslamicMoralValue.INTERPRETIVE_CONFLICT


def test_the_combined_text_status_and_source_are_not_bound() -> None:
	"""The separated premises replace the combined status; provenance stays audit data."""
	assert TEXT_STATUS.key == "islamic.text_status"
	assert TEXT_STATUS.version == "2"
	assert TextualStatus.PROBABLE_COMMAND.name == "PROBABLE_COMMAND"
	assert TEXT_SOURCE.key == "islamic.text_source"
	assert TEXT_SOURCE.version == "2"
	assert TextSource.QURAN.name == "QURAN"
	bound_keys = {binding.definition.key for binding in ISLAMIC_ETHICS_CONTRACT.bindings}
	assert TEXT_STATUS.key not in bound_keys
	assert TEXT_SOURCE.key not in bound_keys


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	"""Absence is unknown, not a default: the runner reports the missing premise."""
	entries = _entries()
	del entries[RULING_CATEGORY.key]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert RULING_CATEGORY.key in decision.missing


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	"""The label, action text, and entry order are not premises."""
	entries = _entries(**{RULING_CATEGORY.key: RevealedRuling.DISAPPROVED})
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
	assert first.value is second.value
	assert first.value is third.value


def test_every_verdict_member_has_a_core_mapping_and_quality() -> None:
	for member in IslamicMoralValue:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()


def test_the_assessment_reports_strength_and_reason_separately() -> None:
	engine = AshariEngine()
	assessment = engine.assess_case(
		"return a trust",
		IslamicPremises(
			ruling_category=RevealedRuling.OBLIGATORY,
			epistemic_strength=EpistemicStrength.PROBABLE,
			reason_judgment=ReasonJudgment.OPPOSES,
		),
	)
	assert assessment.verdict is IslamicMoralValue.OBLIGATORY
	assert assessment.branch_id == "obligatory_probable"
	assert "OBLIGATORY" in assessment.explanation
	assert "probable" in assessment.explanation.lower()
	assert "ẓannī" in assessment.explanation
	assert "taʾwīl" in assessment.explanation
	assert assessment.decisive_premises == (
		RULING_CATEGORY.key,
		EPISTEMIC_STRENGTH.key,
	)
	assert REASON_JUDGMENT.key in assessment.considered_premises
	assert assessment.sources
	assert assessment.limitations


def test_assessment_explanations_are_case_specific() -> None:
	engine = AshariEngine()
	obligatory = engine.assess_case(
		"act",
		IslamicPremises(
			ruling_category=RevealedRuling.OBLIGATORY,
			epistemic_strength=EpistemicStrength.DEFINITIVE,
			reason_judgment=ReasonJudgment.SILENT,
		),
	)
	forbidden = engine.assess_case(
		"act",
		IslamicPremises(
			ruling_category=RevealedRuling.FORBIDDEN,
			epistemic_strength=EpistemicStrength.PROBABLE,
			reason_judgment=ReasonJudgment.CONFIRMS,
		),
	)
	assert obligatory.branch_id == "obligatory_definitive"
	assert "OBLIGATORY" in obligatory.explanation
	assert "definitive" in obligatory.explanation.lower()
	assert forbidden.branch_id == "forbidden_probable"
	assert "FORBIDDEN" in forbidden.explanation
	assert "probable" in forbidden.explanation.lower()
	assert "concur" in forbidden.explanation
	assert obligatory.explanation != forbidden.explanation


def test_a_sufficient_subset_returns_a_partial_basis_decision() -> None:
	entries = {
		RULING_CATEGORY.key: Assessment.exact(RevealedRuling.OBLIGATORY),
		EPISTEMIC_STRENGTH.key: Assessment.exact(EpistemicStrength.DEFINITIVE),
	}
	case = AssessedCase.from_entries("partial_category", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["islamic_ethics"])
	decision = runner.run_case("act", case).decision("islamic_ethics")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is IslamicMoralValue.OBLIGATORY
	assert decision.partial_basis is True
	assert decision.branch_id == "obligatory_definitive_sufficient_subset"
	assert REASON_JUDGMENT.key in decision.missing
