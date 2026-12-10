# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Discourse Ethics (Habermas) norm-justification engine."""

from typing import Any

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.discourse_ethics import (
	DISCOURSE_ACCEPTABILITY,
	DISCOURSE_AFFECTED_INCLUDED,
	DISCOURSE_AFFECTS_OTHERS,
	DISCOURSE_ALTERNATIVES_CONSIDERED,
	DISCOURSE_APPLICATION_CONTESTED,
	DISCOURSE_COERCION_ABSENT,
	DISCOURSE_CONSEQUENCES_CONSIDERED,
	DISCOURSE_CONSEQUENCES_PREFERRED,
	DISCOURSE_EQUAL_STANDING,
	DISCOURSE_ETHICS_CONTRACT,
	DISCOURSE_FREEDOM_TO_QUESTION,
	DISCOURSE_NORM_DESCRIPTION,
	Acceptability,
	DiscourseEthicsEngine,
	DiscourseMoralValue,
)

DEFINITIONS = tuple(binding.definition for binding in DISCOURSE_ETHICS_CONTRACT.bindings)


def _entries(**overrides: Any) -> dict[str, Assessment]:
	"""Build a complete baseline assessment, with premise overrides."""
	values: dict[str, Any] = {
		DISCOURSE_AFFECTS_OTHERS.key: True,
		DISCOURSE_AFFECTED_INCLUDED.key: True,
		DISCOURSE_EQUAL_STANDING.key: True,
		DISCOURSE_FREEDOM_TO_QUESTION.key: True,
		DISCOURSE_COERCION_ABSENT.key: True,
		DISCOURSE_CONSEQUENCES_CONSIDERED.key: True,
		DISCOURSE_ALTERNATIVES_CONSIDERED.key: True,
		DISCOURSE_CONSEQUENCES_PREFERRED.key: True,
		DISCOURSE_ACCEPTABILITY.key: Acceptability.ALL_ACCEPT,
		DISCOURSE_APPLICATION_CONTESTED.key: False,
	}
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "discourse_case",
	action: str = "a described action",
) -> EngineDecision:
	"""Run one assessed case through the registered Discourse Ethics engine."""
	case = AssessedCase.from_entries(label, entries, DEFINITIONS)
	runner = MoralEngineRunner()
	runner.select(["discourse_ethics"])
	return runner.run_case(action, case).decision("discourse_ethics")


def _value(entries: dict[str, Assessment]) -> DiscourseMoralValue:
	"""Return the determined verdict, failing when the case is undetermined."""
	decision = _run(entries)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, DiscourseMoralValue)
	return decision.value


def test_contract_identity_matches_the_requested_engine() -> None:
	assert DiscourseEthicsEngine.contract is DISCOURSE_ETHICS_CONTRACT
	assert DISCOURSE_ETHICS_CONTRACT.engine_id == "discourse_ethics"
	assert DISCOURSE_ETHICS_CONTRACT.display_name == "Discourse Ethics (Habermas)"
	assert DISCOURSE_ETHICS_CONTRACT.version == "4"
	assert tuple(binding.field_name for binding in DISCOURSE_ETHICS_CONTRACT.bindings) == (
		"affects_others",
		"affected_included",
		"equal_standing",
		"freedom_to_question",
		"coercion_absent",
		"consequences_considered",
		"alternatives_considered",
		"consequences_preferred",
		"acceptability",
		"application_contested",
	)


def test_contract_declares_public_metadata() -> None:
	assert DISCOURSE_ETHICS_CONTRACT.evaluand
	assert DISCOURSE_ETHICS_CONTRACT.question
	assert DISCOURSE_ETHICS_CONTRACT.interpretation_id
	assert DISCOURSE_ETHICS_CONTRACT.maturity == "defensible-with-limitations"
	assert len(DISCOURSE_ETHICS_CONTRACT.public_sources) >= 3


def test_every_reachable_verdict_member() -> None:
	assert _value(_entries()) is DiscourseMoralValue.DISCURSIVELY_JUSTIFIED
	assert (
		_value(
			_entries(
				**{
					DISCOURSE_ACCEPTABILITY.key: (
						Acceptability.SOME_REJECT_WITH_GENERALIZABLE_REASON
					)
				}
			)
		)
		is DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED
	)
	assert (
		_value(_entries(**{DISCOURSE_ACCEPTABILITY.key: Acceptability.SOME_REJECT_WITH_REASON}))
		is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	)
	assert (
		_value(_entries(**{DISCOURSE_CONSEQUENCES_PREFERRED.key: False}))
		is DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED
	)
	assert (
		_value(_entries(**{DISCOURSE_AFFECTED_INCLUDED.key: False}))
		is DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET
	)
	assert (
		_value(_entries(**{DISCOURSE_ACCEPTABILITY.key: Acceptability.UNTESTED}))
		is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	)
	assert (
		_value(_entries(**{DISCOURSE_ACCEPTABILITY.key: Acceptability.ALL_ACCEPT_COMPROMISE}))
		is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	)
	assert (
		_value(_entries(**{DISCOURSE_APPLICATION_CONTESTED.key: True}))
		is DiscourseMoralValue.APPLICATION_UNCERTAIN
	)
	assert (
		_value(_entries(**{DISCOURSE_AFFECTS_OTHERS.key: False}))
		is DiscourseMoralValue.NO_NORMATIVE_CLAIM
	)


def test_exclusion_invalidates_the_test_rather_than_the_norm() -> None:
	justified = _value(_entries())
	excluded = _value(_entries(**{DISCOURSE_AFFECTED_INCLUDED.key: False}))

	assert justified is DiscourseMoralValue.DISCURSIVELY_JUSTIFIED
	assert excluded is DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET
	assert justified.to_core() is MoralValue.GOOD
	assert excluded.to_core() is MoralValue.NEUTRAL


def test_coerced_unanimity_is_not_discursive_justification() -> None:
	uncoerced = _value(_entries())
	coerced = _value(
		_entries(
			**{
				DISCOURSE_ACCEPTABILITY.key: Acceptability.ALL_ACCEPT,
				DISCOURSE_COERCION_ABSENT.key: False,
			}
		)
	)

	assert uncoerced is DiscourseMoralValue.DISCURSIVELY_JUSTIFIED
	assert coerced is DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET
	assert coerced.to_core() is MoralValue.NEUTRAL


def test_generalizable_reasoned_rejection_defeats_universal_acceptance() -> None:
	accepted = _value(_entries())
	rejected = _value(
		_entries(
			**{DISCOURSE_ACCEPTABILITY.key: (Acceptability.SOME_REJECT_WITH_GENERALIZABLE_REASON)}
		)
	)

	assert accepted is DiscourseMoralValue.DISCURSIVELY_JUSTIFIED
	assert rejected is DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED
	assert rejected.to_core() is MoralValue.BAD


def test_a_fair_compromise_is_not_a_common_interest_norm() -> None:
	"""A fair balance of particular interests is not yet a justified moral norm."""
	decision = _run(_entries(**{DISCOURSE_ACCEPTABILITY.key: Acceptability.ALL_ACCEPT_COMPROMISE}))

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	assert decision.branch_id == "fair_compromise_not_common_interest"
	assert decision.explanation is not None
	assert "common interest" in decision.explanation
	assert "compromise" in decision.explanation


def test_a_single_non_generalizable_rejection_is_not_a_failure_of_u() -> None:
	"""A self-serving articulated objection does not defeat universal acceptability."""
	decision = _run(
		_entries(**{DISCOURSE_ACCEPTABILITY.key: Acceptability.SOME_REJECT_WITH_REASON})
	)

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	assert decision.branch_id == "reasoned_rejection_not_generalizable"
	assert decision.explanation is not None
	assert "not shown to be generalizable" in decision.explanation


def test_a_norm_worse_than_a_known_alternative_is_not_justified() -> None:
	"""Universal acceptance alone does not satisfy the comparative clause of (U)."""
	decision = _run(_entries(**{DISCOURSE_CONSEQUENCES_PREFERRED.key: False}))

	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED
	assert decision.branch_id == "consequences_not_preferred_to_alternatives"
	assert decision.explanation is not None
	assert "known alternative" in decision.explanation


def test_assess_case_reports_branch_and_decisive_premises() -> None:
	decision = _run(_entries())

	assert decision.branch_id == "norm_justified_under_discourse"
	assert decision.explanation
	assert DISCOURSE_ACCEPTABILITY.key in decision.decisive_premises
	assert DISCOURSE_CONSEQUENCES_PREFERRED.key in decision.decisive_premises
	assert decision.considered_premises
	assert decision.sources
	assert decision.limitations


def test_bare_rejection_is_underdetermined_not_unjustified() -> None:
	verdict = _value(_entries(**{DISCOURSE_ACCEPTABILITY.key: Acceptability.SOME_REJECT_NO_REASON}))

	assert verdict is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	assert verdict.to_core() is MoralValue.NEUTRAL


def test_unconsidered_consequences_or_alternatives_leave_justification_open() -> None:
	assert (
		_value(_entries(**{DISCOURSE_CONSEQUENCES_CONSIDERED.key: False}))
		is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	)
	assert (
		_value(_entries(**{DISCOURSE_ALTERNATIVES_CONSIDERED.key: False}))
		is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED
	)


def test_a_justified_norm_can_have_a_contested_application() -> None:
	verdict = _value(
		_entries(
			**{
				DISCOURSE_ACCEPTABILITY.key: Acceptability.ALL_ACCEPT,
				DISCOURSE_APPLICATION_CONTESTED.key: True,
			}
		)
	)

	assert verdict is DiscourseMoralValue.APPLICATION_UNCERTAIN
	assert verdict.to_core() is MoralValue.NEUTRAL


def test_a_missing_required_premise_is_undetermined() -> None:
	entries = _entries()
	del entries[DISCOURSE_COERCION_ABSENT.key]

	decision = _run(entries)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert DISCOURSE_COERCION_ABSENT.key in decision.missing


def test_presentation_changes_without_premise_changes_preserve_the_verdict() -> None:
	entries = _entries()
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


def test_the_verdict_inert_norm_description_is_not_bound() -> None:
	"""The norm is named by the action text; the contract no longer declares a dead input."""
	assert DISCOURSE_NORM_DESCRIPTION.key == "discourse_ethics.norm_description"
	assert DISCOURSE_NORM_DESCRIPTION.version == "2"
	assert DISCOURSE_NORM_DESCRIPTION.key not in {
		binding.definition.key for binding in DISCOURSE_ETHICS_CONTRACT.bindings
	}


def test_every_verdict_member_has_a_core_mapping_and_quality() -> None:
	for member in DiscourseMoralValue:
		assert isinstance(member.to_core(), MoralValue)
		assert member.moral_quality().strip()
