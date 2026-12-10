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
	EXISTENTIALIST_PREMISE_DEFINITIONS,
	EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE,
	EXISTENTIALIST_SPHERE,
	ExistenceSphere,
	ExistentialistEngine,
	ExistentialistMoralValue,
	ExistentialistPremises,
	FacticityConstraint,
	ModeReported,
	OthersFreedom,
)

DEFINITIONS = tuple(binding.definition for binding in EXISTENTIALIST_CONTRACT.bindings)

BASE_VALUES: dict[str, Any] = {
	EXISTENTIALIST_MODE_REPORTED.key: ModeReported.CRITICAL,
	EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.MODERATE,
	EXISTENTIALIST_CLAIMS_NO_CHOICE.key: False,
	EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: True,
	EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.AFFIRMS,
	EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key: True,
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
	"""Build an assessed case from the base values plus changed premises."""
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


def test_contract_declares_the_six_read_premises() -> None:
	assert EXISTENTIALIST_CONTRACT.version == "2"
	assert tuple(binding.field_name for binding in EXISTENTIALIST_CONTRACT.bindings) == (
		"mode_reported",
		"facticity_constraint",
		"claims_no_choice",
		"affirms_own_freedom",
		"affects_others_freedom",
		"ambiguity_acknowledged",
	)


def test_contract_metadata_is_complete_and_public() -> None:
	assert EXISTENTIALIST_CONTRACT.evaluand
	assert EXISTENTIALIST_CONTRACT.question
	assert EXISTENTIALIST_CONTRACT.interpretation_id == (
		"existentialist.beauvoir-sartre-situated-freedom.v2"
	)
	assert EXISTENTIALIST_CONTRACT.maturity == "preview"
	assert len(EXISTENTIALIST_CONTRACT.public_sources) >= 4
	for source in EXISTENTIALIST_CONTRACT.public_sources:
		assert source.strip()
		assert "/Users/" not in source
		assert ".md" not in source


def test_the_kierkegaardian_premises_are_public_but_not_bound() -> None:
	"""A Kierkegaardian sphere does not gate a Beauvoir/Sartre case."""
	assert EXISTENTIALIST_SPHERE.key == "existentialist.sphere"
	assert EXISTENTIALIST_SPHERE.version == "2"
	assert EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key == (
		"existentialist.public_account_available"
	)
	assert EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.version == "2"
	assert ExistenceSphere.RELIGIOUS.name == "RELIGIOUS"
	bound_keys = {binding.definition.key for binding in EXISTENTIALIST_CONTRACT.bindings}
	assert EXISTENTIALIST_SPHERE.key not in bound_keys
	assert EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE.key not in bound_keys
	assert EXISTENTIALIST_SPHERE in EXISTENTIALIST_PREMISE_DEFINITIONS
	assert EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE in EXISTENTIALIST_PREMISE_DEFINITIONS


def test_a_complete_sartrean_case_does_not_need_a_sphere() -> None:
	"""The case has only the six bound premises and is still determined."""
	decision = _decision(_case("no_sphere"))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is ExistentialistMoralValue.FREEDOM_AFFIRMED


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


def test_the_nihilist_mode_is_verdict_relevant() -> None:
	"""The four previously inert figures now change the judgment."""
	denied = _decision(
		_case(
			"nihilist",
			**{
				EXISTENTIALIST_MODE_REPORTED.key: ModeReported.NIHILIST,
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)
	mitigated = _decision(
		_case(
			"constrained_nihilist",
			**{
				EXISTENTIALIST_MODE_REPORTED.key: ModeReported.NIHILIST,
				EXISTENTIALIST_FACTICITY_CONSTRAINT.key: FacticityConstraint.HIGH,
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)
	critical = _decision(
		_case(
			"critical_non_owned",
			**{
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key: False,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)

	assert denied.value is ExistentialistMoralValue.FREEDOM_DENIED
	assert mitigated.value is ExistentialistMoralValue.AMBIGUOUS
	assert critical.value is ExistentialistMoralValue.UNDETERMINED


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"mode",
	[ModeReported.ADVENTURER, ModeReported.PASSIONATE],
)
def test_self_regarding_modes_need_an_affirmation_of_others(
	mode: ModeReported,
) -> None:
	"""The adventurer and the passionate figure are not clean affirmations alone."""
	without_others = _decision(
		_case(
			"self_regarding",
			**{
				EXISTENTIALIST_MODE_REPORTED.key: mode,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED,
			},
		)
	)
	with_others = _decision(
		_case(
			"affirming",
			**{EXISTENTIALIST_MODE_REPORTED.key: mode},
		)
	)
	assert without_others.value is ExistentialistMoralValue.AMBIGUOUS
	assert with_others.value is ExistentialistMoralValue.FREEDOM_AFFIRMED


def test_the_critical_mode_can_affirm_without_a_direct_effect_on_others() -> None:
	decision = _decision(
		_case(
			"critical",
			**{EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: OthersFreedom.NOT_AFFECTED},
		)
	)
	assert decision.value is ExistentialistMoralValue.FREEDOM_AFFIRMED
	assert decision.branch_id == "critical_mode_affirms_freedom"


def test_each_declared_premise_changes_the_verdict() -> None:
	"""Every bound premise is read by at least one branch of the rule."""
	assert (
		_verdict(
			_case(
				"mode_changed",
				**{
					EXISTENTIALIST_MODE_REPORTED.key: ModeReported.NIHILIST,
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


def test_the_assessment_explains_a_self_regarding_mode() -> None:
	engine = ExistentialistEngine()
	assessment = engine.assess_case(
		"the adventurer's project",
		ExistentialistPremises(
			mode_reported=ModeReported.ADVENTURER,
			facticity_constraint=FacticityConstraint.MODERATE,
			claims_no_choice=False,
			affirms_own_freedom=True,
			affects_others_freedom=OthersFreedom.NOT_AFFECTED,
			ambiguity_acknowledged=True,
		),
	)
	assert assessment.verdict is ExistentialistMoralValue.AMBIGUOUS
	assert assessment.branch_id == "self_regarding_mode_without_affirming_others"
	assert "ADVENTURER" in assessment.explanation
	assert "NOT_AFFECTED" in assessment.explanation
	assert "ambiguous" in assessment.explanation.lower()
	assert assessment.decisive_premises == (
		EXISTENTIALIST_MODE_REPORTED.key,
		EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
		EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
		EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
	)
	assert EXISTENTIALIST_FACTICITY_CONSTRAINT.key in assessment.considered_premises
	assert assessment.sources
	assert assessment.limitations


def test_assessment_explanations_are_case_specific() -> None:
	engine = ExistentialistEngine()
	denied = engine.assess_case(
		"act",
		ExistentialistPremises(
			mode_reported=ModeReported.SERIOUS,
			facticity_constraint=FacticityConstraint.LOW,
			claims_no_choice=False,
			affirms_own_freedom=False,
			affects_others_freedom=OthersFreedom.NOT_AFFECTED,
			ambiguity_acknowledged=False,
		),
	)
	affirmed = engine.assess_case(
		"act",
		ExistentialistPremises(
			mode_reported=ModeReported.CRITICAL,
			facticity_constraint=FacticityConstraint.MODERATE,
			claims_no_choice=False,
			affirms_own_freedom=True,
			affects_others_freedom=OthersFreedom.AFFIRMS,
			ambiguity_acknowledged=True,
		),
	)
	assert denied.branch_id == "role_or_serious_mode_without_owned_freedom"
	assert "SERIOUS" in denied.explanation
	assert "LOW" in denied.explanation
	assert affirmed.branch_id == "critical_mode_affirms_freedom"
	assert "CRITICAL" in affirmed.explanation
	assert denied.explanation != affirmed.explanation


def test_a_decisive_subset_returns_a_partial_basis_decision() -> None:
	entries = {
		EXISTENTIALIST_MODE_REPORTED.key: Assessment.exact(ModeReported.CRITICAL),
		EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: Assessment.exact(OthersFreedom.DENIES),
		EXISTENTIALIST_FACTICITY_CONSTRAINT.key: Assessment.exact(FacticityConstraint.MODERATE),
	}
	case = AssessedCase.from_entries("partial_denial", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["existentialist"])
	decision = runner.run_case("act", case).decision("existentialist")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is ExistentialistMoralValue.FREEDOM_DENIED
	assert decision.partial_basis is True
	assert decision.branch_id == "denial_of_others_freedom_sufficient_subset"
	assert EXISTENTIALIST_CLAIMS_NO_CHOICE.key in decision.missing
	assert EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key not in decision.missing


def test_a_denial_subset_without_the_mode_is_not_sufficient() -> None:
	"""A missing mode could be UNKNOWN, which the full rule checks first."""
	entries = {
		EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key: Assessment.exact(OthersFreedom.DENIES),
		EXISTENTIALIST_FACTICITY_CONSTRAINT.key: Assessment.exact(FacticityConstraint.MODERATE),
	}
	case = AssessedCase.from_entries("partial_denial_missing_mode", entries, DEFINITIONS)
	runner = MoralEngineRunner(select=["existentialist"])
	decision = runner.run_case("act", case).decision("existentialist")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert EXISTENTIALIST_MODE_REPORTED.key in decision.missing
