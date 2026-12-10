# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Existentialist engine's freedom judgments, diagnoses, and invariance."""

import ast
import inspect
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
from morals.philosophy.traditions.existentialist import (
	EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM,
	EXISTENTIALIST_AFFIRMS_OWN_FREEDOM,
	EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED,
	EXISTENTIALIST_CLAIMS_NO_CHOICE,
	EXISTENTIALIST_CONTRACT,
	EXISTENTIALIST_FACTICITY_CONSTRAINT,
	EXISTENTIALIST_MODE_REPORTED,
	EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE,
	EXISTENTIALIST_SPHERE,
	ExistenceSphere,
	ExistentialistEngine,
	ExistentialistMoralValue,
	FacticityConstraint,
	ModeReported,
	OthersFreedom,
)

DEFINITIONS = (
	EXISTENTIALIST_MODE_REPORTED,
	EXISTENTIALIST_FACTICITY_CONSTRAINT,
	EXISTENTIALIST_CLAIMS_NO_CHOICE,
	EXISTENTIALIST_AFFIRMS_OWN_FREEDOM,
	EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM,
	EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED,
	EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE,
	EXISTENTIALIST_SPHERE,
)

BASE_VALUES: dict[str, Any] = {
	EXISTENTIALIST_MODE_REPORTED.key: ModeReported.CRITICAL,
	EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.MODERATE,
	EXISTENTIALIST_CLAIMS_NO_CHOICE.key: False,
	EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: True,
	EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.AFFIRMS,
	EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: True,
	EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key: True,
	EXISTENTIALIST_SPHERE.key: ExistenceSphere.ETHICAL,
}

VERDICT_CASES: tuple[tuple[dict[str, Any], ExistentialistMoralValue], ...] = (
	({}, ExistentialistMoralValue.FREEDOM_AFFIRMED),
	(
		{EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.DENIES},
		ExistentialistMoralValue.FREEDOM_DENIED,
	),
	(
		{
			EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.DENIES,
			EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.HIGH,
		},
		ExistentialistMoralValue.AMBIGUOUS,
	),
	(
		{EXISTENTIALIST_MODE_REPORTED.key: ModeReported.UNKNOWN},
		ExistentialistMoralValue.UNDETERMINED,
	),
)


def _case(label: str, **overrides: Any) -> AssessedCase:
	"""Build an assessed case from the base values plus one changed premise."""
	values = dict(BASE_VALUES)
	values.update(overrides)
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	return AssessedCase.from_entries(label, entries, DEFINITIONS)


def _decision(case: AssessedCase, action: str = "the action") -> EngineDecision:
	"""Select this engine on a fresh default runner and decide the case."""
	runner = MoralEngineRunner()
	runner.select(["existentialist"])
	return runner.run_case(action, case).decision("existentialist")


def _verdict(case: AssessedCase) -> ExistentialistMoralValue:
	"""Return the determined verdict for one assessed case."""
	decision = _decision(case)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, ExistentialistMoralValue)
	return decision.value


@pytest.mark.parametrize("overrides,expected", VERDICT_CASES)  # type: ignore[untyped-decorator]
def test_every_reachable_verdict(
	overrides: dict[str, Any], expected: ExistentialistMoralValue
) -> None:
	"""Each branch of the rule returns the freedom judgment it declares."""
	decision = _decision(_case("verdict_case", **overrides))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is expected


def test_the_verdict_cases_reach_every_declared_member() -> None:
	"""No declared verdict member is unreachable by the tested branches."""
	assert {expected for _overrides, expected in VERDICT_CASES} == set(ExistentialistMoralValue)


def test_denying_anothers_freedom_is_mitigated_by_high_constraint() -> None:
	"""The same denial is a clean denial under moderate constraint and ambiguous under high."""
	moderate = _decision(
		_case(
			"moderate_constraint",
			**{EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.DENIES},
		)
	)
	high = _decision(
		_case(
			"high_constraint",
			**{
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.DENIES,
				EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.HIGH,
			},
		)
	)

	assert moderate.value is ExistentialistMoralValue.FREEDOM_DENIED
	assert high.value is ExistentialistMoralValue.AMBIGUOUS


def test_claiming_no_choice_is_bad_faith_under_moderate_constraint() -> None:
	"""The claim of no choice changes the judgment when the constraint is not high."""
	claim = _decision(
		_case(
			"no_choice_claim",
			**{
				EXISTENTIALIST_CLAIMS_NO_CHOICE.key: True,
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)
	owned = _decision(
		_case(
			"owned_project",
			**{
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)

	assert claim.value is ExistentialistMoralValue.FREEDOM_DENIED
	assert owned.value is ExistentialistMoralValue.FREEDOM_AFFIRMED


def test_high_constraint_does_not_by_itself_produce_a_denial() -> None:
	"""Beauvoir's mitigation turns a constrained serious mode into an ambiguous judgment."""
	decision = _decision(
		_case(
			"constrained_serious_mode",
			**{
				EXISTENTIALIST_MODE_REPORTED.key: ModeReported.SERIOUS,
				EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.HIGH,
				EXISTENTIALIST_CLAIMS_NO_CHOICE.key: True,
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
				EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: False,
			},
		)
	)
	assert decision.value is ExistentialistMoralValue.AMBIGUOUS


def test_role_identification_without_owned_freedom_is_bad_faith() -> None:
	"""A role treated as the whole self denies a freedom the agent still has."""
	denied = _decision(
		_case(
			"role_identification",
			**{
				EXISTENTIALIST_MODE_REPORTED.key: ModeReported.ROLE_IDENTIFICATION,
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
				EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: False,
			},
		)
	)
	owned = _decision(
		_case(
			"owned_role",
			**{
				EXISTENTIALIST_MODE_REPORTED.key: ModeReported.ROLE_IDENTIFICATION,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)

	assert denied.value is ExistentialistMoralValue.FREEDOM_DENIED
	assert owned.value is ExistentialistMoralValue.FREEDOM_AFFIRMED


def test_affirmation_without_acknowledged_ambiguity_is_ambiguous() -> None:
	"""Beauvoir requires the agent to assume the situation's ambiguity."""
	acknowledged = _decision(_case("ambiguity_acknowledged"))
	refused = _decision(
		_case(
			"ambiguity_refused",
			**{EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: False},
		)
	)

	assert acknowledged.value is ExistentialistMoralValue.FREEDOM_AFFIRMED
	assert refused.value is ExistentialistMoralValue.AMBIGUOUS


def test_a_religious_mode_without_a_public_account_is_undetermined() -> None:
	"""The engine reports a religious sphere but does not assess faith."""
	private = _decision(
		_case(
			"private_faith",
			**{
				EXISTENTIALIST_SPHERE.key: ExistenceSphere.RELIGIOUS,
				EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key: False,
			},
		)
	)
	public = _decision(
		_case(
			"public_faith",
			**{
				EXISTENTIALIST_SPHERE.key: ExistenceSphere.RELIGIOUS,
				EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key: True,
			},
		)
	)

	assert private.value is ExistentialistMoralValue.UNDETERMINED
	assert public.value is ExistentialistMoralValue.FREEDOM_AFFIRMED


def test_the_spheres_are_reported_not_ranked() -> None:
	"""Changing the reported sphere alone does not rank one sphere above another."""
	aesthetic = _verdict(
		_case("aesthetic_sphere", **{EXISTENTIALIST_SPHERE.key: ExistenceSphere.AESTHETIC})
	)
	ethical = _verdict(
		_case("ethical_sphere", **{EXISTENTIALIST_SPHERE.key: ExistenceSphere.ETHICAL})
	)
	religious = _verdict(
		_case("religious_sphere", **{EXISTENTIALIST_SPHERE.key: ExistenceSphere.RELIGIOUS})
	)

	assert aesthetic is ExistentialistMoralValue.FREEDOM_AFFIRMED
	assert ethical is ExistentialistMoralValue.FREEDOM_AFFIRMED
	assert religious is ExistentialistMoralValue.FREEDOM_AFFIRMED


def test_each_declared_premise_changes_the_verdict() -> None:
	"""Every bound premise is read by at least one branch of the rule."""
	assert (
		_verdict(
			_case(
				"mode_changed",
				**{
					EXISTENTIALIST_MODE_REPORTED.key: ModeReported.ROLE_IDENTIFICATION,
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
					EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: False,
				},
			)
		)
		is ExistentialistMoralValue.FREEDOM_DENIED
	)
	assert (
		_verdict(
			_case(
				"constraint_changed",
				**{
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.DENIES,
					EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.HIGH,
				},
			)
		)
		is ExistentialistMoralValue.AMBIGUOUS
	)
	assert (
		_verdict(
			_case(
				"claim_changed",
				**{
					EXISTENTIALIST_CLAIMS_NO_CHOICE.key: True,
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
				},
			)
		)
		is ExistentialistMoralValue.FREEDOM_DENIED
	)
	assert (
		_verdict(
			_case(
				"affirmation_changed",
				**{
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
				},
			)
		)
		is ExistentialistMoralValue.UNDETERMINED
	)
	assert (
		_verdict(
			_case(
				"others_changed",
				**{EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.DENIES},
			)
		)
		is ExistentialistMoralValue.FREEDOM_DENIED
	)
	assert (
		_verdict(
			_case(
				"ambiguity_changed",
				**{EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: False},
			)
		)
		is ExistentialistMoralValue.AMBIGUOUS
	)
	assert (
		_verdict(
			_case(
				"account_changed",
				**{
					EXISTENTIALIST_SPHERE.key: ExistenceSphere.RELIGIOUS,
					EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key: False,
				},
			)
		)
		is ExistentialistMoralValue.UNDETERMINED
	)
	assert (
		_verdict(
			_case(
				"sphere_changed",
				**{EXISTENTIALIST_SPHERE.key: ExistenceSphere.RELIGIOUS},
			)
		)
		is ExistentialistMoralValue.FREEDOM_AFFIRMED
	)


def test_an_absent_premise_leaves_the_engine_undetermined() -> None:
	"""A missing required premise is unknown, not a default value."""
	values = dict(BASE_VALUES)
	del values[EXISTENTIALIST_MODE_REPORTED.key]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("missing_mode", entries, DEFINITIONS)

	decision = _decision(case)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == (EXISTENTIALIST_MODE_REPORTED.key,)


def test_unknown_reports_are_undetermined_not_neutral() -> None:
	"""An unknown mode is not a neutral mode."""
	decision = _decision(
		_case(
			"unknown_mode",
			**{EXISTENTIALIST_MODE_REPORTED.key: ModeReported.UNKNOWN},
		)
	)
	assert decision.value is ExistentialistMoralValue.UNDETERMINED


def test_presentation_does_not_change_the_verdict() -> None:
	"""The rule reads the premises, not the case label or action prose."""
	first = _decision(
		_case("first_presentation"),
		action="A worker organizes with colleagues and owns the project.",
	)
	second = _decision(
		_case("second_presentation"),
		action="The same assessed mode, retold in a different narrative voice.",
	)

	assert first.status is DecisionStatus.DETERMINED
	assert second.status is DecisionStatus.DETERMINED
	assert first.value is second.value


def test_the_contract_declares_only_namespaced_existentialist_premises() -> None:
	"""The engine's declared vocabulary is the existentialist namespaced one."""
	assert tuple(binding.definition.key for binding in EXISTENTIALIST_CONTRACT.bindings) == (
		EXISTENTIALIST_MODE_REPORTED.key,
		EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
		EXISTENTIALIST_CLAIMS_NO_CHOICE.key,
		EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
		EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
		EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
		EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key,
		EXISTENTIALIST_SPHERE.key,
	)
	assert all(
		key.startswith("existentialist.") for key in EXISTENTIALIST_CONTRACT.to_dict()["may_read"]
	)


def test_the_rule_reads_every_declared_premise() -> None:
	"""Every bound field appears in the rule's source."""
	tree = ast.parse(inspect.getsource(ExistentialistEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in EXISTENTIALIST_CONTRACT.bindings}
	assert reads == declared


def test_the_comparison_projection_is_not_an_act_permission_verdict() -> None:
	"""The four freedom judgments map onto the shared scale only for comparison."""
	assert ExistentialistMoralValue.FREEDOM_AFFIRMED.to_core() is MoralValue.GOOD
	assert ExistentialistMoralValue.FREEDOM_DENIED.to_core() is MoralValue.BAD
	assert ExistentialistMoralValue.AMBIGUOUS.to_core() is MoralValue.NEUTRAL
	assert ExistentialistMoralValue.UNDETERMINED.to_core() is MoralValue.NEUTRAL
