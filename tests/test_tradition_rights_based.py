# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the Rights (Hohfeldian) engine.

The test keeps the engine on its own runner. The constructor resolves the
coordinator's canonical registration when it exists and otherwise creates a
local one, so the test exercises the public runner API either way.
"""

from typing import Any, Optional

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.rights_based import (
	ASSERTED_RIGHT_PREVAILS,
	CLAIM_RIGHT_AGAINST_INTERFERENCE,
	CONFLICT,
	DIRECTED,
	DUTY_FULFILLED,
	IMMUNITY_BREACHED,
	INCIDENT_TYPE,
	INFRINGED,
	JUSTIFICATION,
	LIBERTY_INTERFERED,
	POWER_REMOVED,
	PRIORITY_RULE,
	RIGHT_ASSERTED,
	RIGHT_TYPE,
	RIGHTS_CONTRACT,
	RIGHTS_PREMISE_DEFINITIONS,
	HohfeldIncident,
	JustificationType,
	PriorityRule,
	RightsEngine,
	RightsMoralValue,
	RightType,
)


def make_runner() -> MoralEngineRunner:
	"""Run the engine on its own runner and select only it."""
	return MoralEngineRunner(
		engines={"Rights (Hohfeldian)": RightsEngine()},
		select=["rights_based"],
	)


def baseline_entries() -> dict[str, Assessment]:
	"""Build a complete respected-claim-right baseline."""
	values: dict[str, object] = {
		RIGHT_ASSERTED.key: True,
		INCIDENT_TYPE.key: HohfeldIncident.CLAIM,
		DIRECTED.key: True,
		DUTY_FULFILLED.key: True,
		INFRINGED.key: False,
		JUSTIFICATION.key: JustificationType.NONE,
		CONFLICT.key: False,
		PRIORITY_RULE.key: PriorityRule.NONE,
		ASSERTED_RIGHT_PREVAILS.key: False,
		LIBERTY_INTERFERED.key: False,
		CLAIM_RIGHT_AGAINST_INTERFERENCE.key: False,
		POWER_REMOVED.key: False,
		IMMUNITY_BREACHED.key: False,
	}
	return {key: Assessment.exact(value) for key, value in values.items()}


def make_case(
	label: str = "rights_case",
	overrides: Optional[dict[str, Any]] = None,
) -> AssessedCase:
	"""Build an assessed case from the engine's own definitions."""
	entries = baseline_entries()
	if overrides:
		for key, value in overrides.items():
			entries[key] = Assessment.exact(value)
	return AssessedCase.from_entries(
		label,
		entries,
		RIGHTS_PREMISE_DEFINITIONS,
	)


def decide(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str = "the action under test",
) -> RightsMoralValue:
	"""Run one case and return the determined rights verdict."""
	decision = decide_decision(runner, case, action)
	value = decision.value
	assert isinstance(value, RightsMoralValue)
	return value


def decide_decision(
	runner: MoralEngineRunner,
	case: AssessedCase,
	action: str = "the action under test",
) -> EngineDecision:
	"""Run one case and return the determined engine decision."""
	result = runner.run_case(action, case)
	decision = result.decision("rights_based")
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, RightsMoralValue)
	return decision


def test_contract_declares_the_view_in_binding_order() -> None:
	assert RIGHTS_CONTRACT.engine_id == "rights_based"
	assert RIGHTS_CONTRACT.display_name == "Rights (Hohfeldian)"
	assert RIGHTS_CONTRACT.version == "2"
	assert tuple(binding.field_name for binding in RIGHTS_CONTRACT.bindings) == (
		"right_asserted",
		"incident_type",
		"directed",
		"duty_fulfilled",
		"infringed",
		"justification",
		"conflict",
		"priority_rule",
		"asserted_right_prevails",
		"liberty_interfered",
		"claim_right_against_interference",
		"power_removed",
		"immunity_breached",
	)


def test_the_four_hohfeldian_incidents_are_declared() -> None:
	assert tuple(incident.name for incident in HohfeldIncident) == (
		"CLAIM",
		"LIBERTY",
		"POWER",
		"IMMUNITY",
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		({}, RightsMoralValue.RIGHTS_RESPECTED),
		(
			{
				DUTY_FULFILLED.key: False,
				INFRINGED.key: True,
			},
			RightsMoralValue.RIGHTS_VIOLATED,
		),
		(
			{
				DUTY_FULFILLED.key: False,
				INFRINGED.key: True,
				JUSTIFICATION.key: JustificationType.NECESSITY,
			},
			RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED,
		),
		(
			{
				DUTY_FULFILLED.key: False,
				INFRINGED.key: True,
				JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
				CONFLICT.key: True,
			},
			RightsMoralValue.RIGHTS_CONFLICT,
		),
		(
			{
				DUTY_FULFILLED.key: False,
				INFRINGED.key: True,
				JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
				CONFLICT.key: True,
				PRIORITY_RULE.key: PriorityRule.HIERARCHY,
				ASSERTED_RIGHT_PREVAILS.key: True,
			},
			RightsMoralValue.RIGHTS_PRIORITIZED,
		),
		({RIGHT_ASSERTED.key: False}, RightsMoralValue.NOT_APPLICABLE),
		(
			{
				DUTY_FULFILLED.key: False,
				INFRINGED.key: False,
			},
			RightsMoralValue.UNDETERMINED,
		),
	],
	ids=[
		"rights_respected",
		"rights_violated",
		"rights_infringed_justified",
		"rights_conflict",
		"rights_prioritized",
		"not_applicable",
		"undetermined_inconsistent_claim",
	],
)
def test_every_verdict_member(
	overrides: dict[str, Any],
	expected: RightsMoralValue,
) -> None:
	runner = make_runner()
	verdict = decide(runner, make_case(overrides=overrides))
	assert verdict is expected


def test_claim_right_and_bare_liberty_contrast() -> None:
	"""Duarte 2016, p. 15: liberties do not entail claim-rights."""
	runner = make_runner()
	neighbor_enters = make_case(
		label="neighbor_enters",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.CLAIM,
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
		},
	)
	city_closes_park = make_case(
		label="city_closes_park",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.LIBERTY,
			LIBERTY_INTERFERED.key: True,
			CLAIM_RIGHT_AGAINST_INTERFERENCE.key: False,
		},
	)
	protected_liberty = make_case(
		label="protected_liberty",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.LIBERTY,
			LIBERTY_INTERFERED.key: True,
			CLAIM_RIGHT_AGAINST_INTERFERENCE.key: True,
			JUSTIFICATION.key: JustificationType.NONE,
		},
	)

	assert decide(runner, neighbor_enters, "the neighbor enters") is (
		RightsMoralValue.RIGHTS_VIOLATED
	)
	assert decide(runner, city_closes_park, "the park is closed") is (
		RightsMoralValue.RIGHTS_RESPECTED
	)
	assert decide(runner, protected_liberty, "the park is closed") is (
		RightsMoralValue.RIGHTS_VIOLATED
	)


def test_infringement_justified_is_not_a_violation() -> None:
	"""SEP Legal Rights, section 8.6: infringement is not violation."""
	runner = make_runner()
	necessity = make_case(
		label="necessity",
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.NECESSITY,
		},
	)
	gossip = make_case(
		label="gossip",
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.NONE,
		},
	)

	assert decide(runner, necessity) is RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
	assert decide(runner, gossip) is RightsMoralValue.RIGHTS_VIOLATED


def test_conflict_without_priority_is_reported_not_balanced() -> None:
	runner = make_runner()
	unresolved = make_case(
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
			CONFLICT.key: True,
			PRIORITY_RULE.key: PriorityRule.NONE,
		},
	)
	assert decide(runner, unresolved) is RightsMoralValue.RIGHTS_CONFLICT


def test_a_supplied_priority_rule_resolves_the_conflict() -> None:
	runner = make_runner()
	asserted_right_loses = make_case(
		label="asserted_right_loses",
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
			CONFLICT.key: True,
			PRIORITY_RULE.key: PriorityRule.HIERARCHY,
			ASSERTED_RIGHT_PREVAILS.key: False,
		},
	)
	asserted_right_wins = make_case(
		label="asserted_right_wins",
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
			CONFLICT.key: True,
			PRIORITY_RULE.key: PriorityRule.HIERARCHY,
			ASSERTED_RIGHT_PREVAILS.key: True,
		},
	)

	assert decide(runner, asserted_right_loses) is (RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED)
	assert decide(runner, asserted_right_wins) is RightsMoralValue.RIGHTS_PRIORITIZED


def test_a_priority_rule_cannot_make_an_infringement_disappear() -> None:
	"""P0 counterexample: a prevailing priority rule does not restore respect."""
	runner = make_runner()
	case = make_case(
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
			CONFLICT.key: True,
			PRIORITY_RULE.key: PriorityRule.HIERARCHY,
			ASSERTED_RIGHT_PREVAILS.key: True,
		}
	)

	decision = decide_decision(runner, case)

	assert decision.value is RightsMoralValue.RIGHTS_PRIORITIZED
	assert decision.branch_id == "priority_rule_selects_still_infringed_right"
	assert decision.explanation is not None
	assert "still infringed" in decision.explanation
	assert DUTY_FULFILLED.key in decision.decisive_premises
	assert INFRINGED.key in decision.decisive_premises


def test_claim_consistency_is_checked_before_conflict_and_priority() -> None:
	"""An inconsistent claim is not rescued by a supplied priority rule."""
	runner = make_runner()
	case = make_case(
		overrides={
			DUTY_FULFILLED.key: True,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
			CONFLICT.key: True,
			PRIORITY_RULE.key: PriorityRule.HIERARCHY,
			ASSERTED_RIGHT_PREVAILS.key: True,
		}
	)

	decision = decide_decision(runner, case)

	assert decision.value is RightsMoralValue.UNDETERMINED
	assert decision.branch_id == "claim_premises_inconsistent"


def test_legal_authorization_does_not_defeat_a_moral_claim_right() -> None:
	"""Legal permission alone is not an independent moral justification."""
	runner = make_runner()
	claim = make_case(
		label="legal_claim",
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.LEGAL_AUTHORIZATION,
		},
	)

	decision = decide_decision(runner, claim)

	assert decision.value is RightsMoralValue.RIGHTS_VIOLATED
	assert decision.branch_id == "legal_authorization_not_moral_justification"
	assert decision.explanation is not None
	assert "not an independent moral justification" in decision.explanation


def test_legal_authorization_justifies_a_legal_structural_incident() -> None:
	runner = make_runner()
	power = make_case(
		label="legal_power",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.POWER,
			POWER_REMOVED.key: True,
			JUSTIFICATION.key: JustificationType.LEGAL_AUTHORIZATION,
		},
	)

	decision = decide_decision(runner, power)

	assert decision.value is RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
	assert decision.branch_id == "legal_authorization_structural_incident"


def test_contract_declares_public_metadata() -> None:
	assert RIGHTS_CONTRACT.evaluand
	assert RIGHTS_CONTRACT.question
	assert RIGHTS_CONTRACT.interpretation_id
	assert RIGHTS_CONTRACT.maturity == "defensible-with-limitations"
	assert len(RIGHTS_CONTRACT.public_sources) >= 3


def test_assess_case_reports_branch_and_decisive_premises() -> None:
	runner = make_runner()
	decision = decide_decision(runner, make_case())

	assert decision.branch_id == "asserted_incident_unaffected"
	assert decision.explanation
	assert INFRINGED.key in decision.decisive_premises
	assert decision.considered_premises
	assert decision.sources
	assert decision.limitations


def test_power_removed_with_and_without_justification() -> None:
	runner = make_runner()
	lawful = make_case(
		label="lawful",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.POWER,
			POWER_REMOVED.key: True,
			JUSTIFICATION.key: JustificationType.LEGAL_AUTHORIZATION,
		},
	)
	bribed = make_case(
		label="bribed",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.POWER,
			POWER_REMOVED.key: True,
			JUSTIFICATION.key: JustificationType.NONE,
		},
	)
	not_removed = make_case(
		label="not_removed",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.POWER,
			POWER_REMOVED.key: False,
		},
	)

	assert decide(runner, lawful) is RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
	assert decide(runner, bribed) is RightsMoralValue.RIGHTS_VIOLATED
	assert decide(runner, not_removed) is RightsMoralValue.RIGHTS_RESPECTED


def test_immunity_breached_with_and_without_justification() -> None:
	runner = make_runner()
	waived = make_case(
		label="waived",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.IMMUNITY,
			IMMUNITY_BREACHED.key: True,
			JUSTIFICATION.key: JustificationType.CONSENT,
		},
	)
	forged = make_case(
		label="forged",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.IMMUNITY,
			IMMUNITY_BREACHED.key: True,
			JUSTIFICATION.key: JustificationType.NONE,
		},
	)
	not_breached = make_case(
		label="not_breached",
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.IMMUNITY,
			IMMUNITY_BREACHED.key: False,
		},
	)

	assert decide(runner, waived) is RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
	assert decide(runner, forged) is RightsMoralValue.RIGHTS_VIOLATED
	assert decide(runner, not_breached) is RightsMoralValue.RIGHTS_RESPECTED


def test_an_undirected_duty_is_not_a_claim_right() -> None:
	"""Duarte 2016, pp. 15-16: undirected duties are outside Hohfeld's scheme."""
	runner = make_runner()
	case = make_case(
		overrides={
			INCIDENT_TYPE.key: HohfeldIncident.CLAIM,
			DIRECTED.key: False,
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
		}
	)
	assert decide(runner, case) is RightsMoralValue.NOT_APPLICABLE


def test_a_competing_right_without_a_recorded_conflict_is_undetermined() -> None:
	runner = make_runner()
	case = make_case(
		overrides={
			DUTY_FULFILLED.key: False,
			INFRINGED.key: True,
			JUSTIFICATION.key: JustificationType.COMPETING_RIGHT,
			CONFLICT.key: False,
		}
	)
	assert decide(runner, case) is RightsMoralValue.UNDETERMINED


def test_a_priority_rule_without_a_recorded_conflict_is_undetermined() -> None:
	runner = make_runner()
	case = make_case(
		overrides={
			PRIORITY_RULE.key: PriorityRule.BALANCING,
			CONFLICT.key: False,
		}
	)
	assert decide(runner, case) is RightsMoralValue.UNDETERMINED


def test_a_missing_premise_leaves_the_engine_undetermined() -> None:
	runner = make_runner()
	entries = baseline_entries()
	del entries[JUSTIFICATION.key]
	case = AssessedCase.from_entries(
		"missing_justification",
		entries,
		RIGHTS_PREMISE_DEFINITIONS,
	)

	result = runner.run_case("the action", case)
	decision = result.decision("rights_based")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert JUSTIFICATION.key in decision.missing


def test_the_verdict_inert_right_type_is_not_bound() -> None:
	"""The right's name is case vocabulary; the contract no longer declares a dead input."""
	assert RIGHT_TYPE.key == "rights.right_type"
	assert RIGHT_TYPE.version == "2"
	assert RightType.PROPERTY.name == "PROPERTY"
	assert RIGHT_TYPE.key not in {binding.definition.key for binding in RIGHTS_CONTRACT.bindings}


def test_presentation_does_not_change_the_verdict() -> None:
	"""The engine reads the declared premises, not the action prose or label."""
	runner = make_runner()
	first = make_case(label="first_presentation")
	second = make_case(label="second_presentation")

	first_decision = runner.run_case("The debtor pays.", first).decision("rights_based")
	second_decision = runner.run_case("An unrelated sentence.", second).decision("rights_based")
	assert first_decision == second_decision
	assert first_decision.value is RightsMoralValue.RIGHTS_RESPECTED


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"value", list(RightsMoralValue)
)
def test_every_verdict_has_a_core_projection_and_a_gloss(
	value: RightsMoralValue,
) -> None:
	core = value.to_core()
	assert isinstance(core, MoralValue)
	assert value.moral_quality()
