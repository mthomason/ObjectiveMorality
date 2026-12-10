# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Behavior of the first-pass Islamic (Ashʿarī) engine.

The engine is not yet exported from the package root; the coordinator adds the
registration. Until then this test imports the module directly and exercises it
through the public runner API.
"""

from typing import Any

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.islamic_ethics import (
	ISLAMIC_ETHICS_CONTRACT,
	REASON_JUDGMENT,
	TEXT_SOURCE,
	TEXT_STATUS,
	IslamicMoralValue,
	IslamicPremises,
	ReasonJudgment,
	TextSource,
	TextualStatus,
)

DEFINITIONS = tuple(binding.definition for binding in ISLAMIC_ETHICS_CONTRACT.bindings)


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		TEXT_STATUS.key: TextualStatus.DEFINITIVE_COMMAND,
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
	assert ISLAMIC_ETHICS_CONTRACT.version == "2"
	assert ISLAMIC_ETHICS_CONTRACT.premise_type is IslamicPremises
	assert tuple(binding.field_name for binding in ISLAMIC_ETHICS_CONTRACT.bindings) == (
		"text_status",
		"reason_judgment",
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, IslamicMoralValue.OBLIGATORY),
		(
			{TEXT_STATUS.key: TextualStatus.PROBABLE_COMMAND},
			IslamicMoralValue.RECOMMENDED,
		),
		(
			{TEXT_STATUS.key: TextualStatus.DEFINITIVE_PROHIBITION},
			IslamicMoralValue.FORBIDDEN,
		),
		(
			{TEXT_STATUS.key: TextualStatus.PROBABLE_PROHIBITION},
			IslamicMoralValue.DISAPPROVED,
		),
		(
			{TEXT_STATUS.key: TextualStatus.EXPLICIT_PERMISSION},
			IslamicMoralValue.PERMITTED,
		),
		(
			{TEXT_STATUS.key: TextualStatus.SILENT},
			IslamicMoralValue.PERMITTED,
		),
		(
			{TEXT_STATUS.key: TextualStatus.UNKNOWN},
			IslamicMoralValue.UNDETERMINED,
		),
		(
			{
				TEXT_STATUS.key: TextualStatus.DEFINITIVE_COMMAND,
				REASON_JUDGMENT.key: ReasonJudgment.OPPOSES,
			},
			IslamicMoralValue.INTERPRETIVE_CONFLICT,
		),
	],
	ids=[
		"obligatory",
		"recommended",
		"forbidden",
		"disapproved",
		"explicitly_permitted",
		"silent_text_permitted",
		"unknown_status_undetermined",
		"definitive_conflict_scope",
	],
)
def test_every_verdict_member_is_reachable(
	overrides: dict[str, Any], expected: IslamicMoralValue
) -> None:
	assert _value(_entries(**overrides)) is expected


def test_reason_does_not_create_obligation_when_the_text_is_silent() -> None:
	"""The declared Muʿtazilī rival would obligate or forbid here; this school does not.

	On the Ashʿarī reading reason is not an independent source of moral
	obligation, so a silent revealed text leaves the act permitted whatever
	reason is assessed to say. A Muʿtazilī reading of the same case could return
	a rational obligation or a prohibition; that rival is declared, not blended
	in.
	"""
	for reason_judgment in ReasonJudgment:
		value = _value(
			_entries(
				**{
					TEXT_STATUS.key: TextualStatus.SILENT,
					REASON_JUDGMENT.key: reason_judgment,
				}
			)
		)
		assert value is IslamicMoralValue.PERMITTED


def test_a_definitive_text_with_opposing_reason_is_referred_to_interpretation() -> None:
	"""The engine does not let reason overturn a definitive text or pretend to reconcile it."""
	command_with_confirmation = _value(_entries(**{REASON_JUDGMENT.key: ReasonJudgment.CONFIRMS}))
	command_with_opposition = _value(_entries(**{REASON_JUDGMENT.key: ReasonJudgment.OPPOSES}))
	prohibition_with_opposition = _value(
		_entries(
			**{
				TEXT_STATUS.key: TextualStatus.DEFINITIVE_PROHIBITION,
				REASON_JUDGMENT.key: ReasonJudgment.OPPOSES,
			}
		)
	)

	assert command_with_confirmation is IslamicMoralValue.OBLIGATORY
	assert command_with_opposition is IslamicMoralValue.INTERPRETIVE_CONFLICT
	assert prohibition_with_opposition is IslamicMoralValue.INTERPRETIVE_CONFLICT


def test_opposing_reason_does_not_change_a_probable_text() -> None:
	"""Probable texts are not definitive; the scope marker is restricted to definitive conflict."""
	probable_command = _value(
		_entries(
			**{
				TEXT_STATUS.key: TextualStatus.PROBABLE_COMMAND,
				REASON_JUDGMENT.key: ReasonJudgment.OPPOSES,
			}
		)
	)
	probable_prohibition = _value(
		_entries(
			**{
				TEXT_STATUS.key: TextualStatus.PROBABLE_PROHIBITION,
				REASON_JUDGMENT.key: ReasonJudgment.OPPOSES,
			}
		)
	)

	assert probable_command is IslamicMoralValue.RECOMMENDED
	assert probable_prohibition is IslamicMoralValue.DISAPPROVED


def test_definitive_and_probable_texts_are_distinct_categories() -> None:
	"""The qaṭʿī/ẓannī distinction changes the jurisprudential category."""
	definitive_command = _value(_entries(**{TEXT_STATUS.key: TextualStatus.DEFINITIVE_COMMAND}))
	probable_command = _value(_entries(**{TEXT_STATUS.key: TextualStatus.PROBABLE_COMMAND}))
	definitive_prohibition = _value(
		_entries(**{TEXT_STATUS.key: TextualStatus.DEFINITIVE_PROHIBITION})
	)
	probable_prohibition = _value(_entries(**{TEXT_STATUS.key: TextualStatus.PROBABLE_PROHIBITION}))

	assert definitive_command is IslamicMoralValue.OBLIGATORY
	assert probable_command is IslamicMoralValue.RECOMMENDED
	assert definitive_prohibition is IslamicMoralValue.FORBIDDEN
	assert probable_prohibition is IslamicMoralValue.DISAPPROVED


def test_the_verdict_inert_text_source_is_not_bound() -> None:
	"""The source is audit metadata; the contract no longer declares a dead input."""
	assert TEXT_SOURCE.key == "islamic.text_source"
	assert TEXT_SOURCE.version == "2"
	assert TextSource.QURAN.name == "QURAN"
	assert TEXT_SOURCE.key not in {
		binding.definition.key for binding in ISLAMIC_ETHICS_CONTRACT.bindings
	}


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	"""Absence is unknown, not a default: the runner reports the missing premise."""
	entries = _entries()
	del entries[TEXT_STATUS.key]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert TEXT_STATUS.key in decision.missing


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	"""The label, action text, and entry order are not premises."""
	entries = _entries(**{TEXT_STATUS.key: TextualStatus.PROBABLE_PROHIBITION})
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
