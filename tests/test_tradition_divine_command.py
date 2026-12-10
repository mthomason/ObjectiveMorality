# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Divine Command engine's verdict table, filters, and invariance."""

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
from morals.philosophy.traditions.divine_command import (
	DIVINE_COMMAND_ACTUAL_DEMAND,
	DIVINE_COMMAND_CHANGE_TYPE,
	DIVINE_COMMAND_COMMAND_STATUS,
	DIVINE_COMMAND_CONTENT,
	DIVINE_COMMAND_CONTRACT,
	DIVINE_COMMAND_DIVINE_WILL,
	DIVINE_COMMAND_PRIOR_STATUS,
	DIVINE_COMMAND_SOURCE,
	ChangeType,
	CommandContent,
	CommandSource,
	CommandStatus,
	DivineCommandEngine,
	DivineCommandMoralValue,
	DivineCommandPremises,
	DivineWill,
	PriorStatus,
)

DEFINITIONS = (
	DIVINE_COMMAND_COMMAND_STATUS,
	DIVINE_COMMAND_SOURCE,
	DIVINE_COMMAND_ACTUAL_DEMAND,
	DIVINE_COMMAND_CONTENT,
	DIVINE_COMMAND_PRIOR_STATUS,
	DIVINE_COMMAND_CHANGE_TYPE,
	DIVINE_COMMAND_DIVINE_WILL,
)

BASE_VALUES: dict[str, Any] = {
	DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.COMMANDED,
	DIVINE_COMMAND_SOURCE.key: CommandSource.LOVING_GOD,
	DIVINE_COMMAND_ACTUAL_DEMAND.key: True,
	DIVINE_COMMAND_CONTENT.key: CommandContent.CONSISTENT_WITH_LOVE,
	DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.PERMITTED,
	DIVINE_COMMAND_CHANGE_TYPE.key: ChangeType.CONSTITUTIVE,
	DIVINE_COMMAND_DIVINE_WILL.key: DivineWill.NOT_WILLED,
}

VERDICT_CASES: tuple[tuple[dict[str, Any], DivineCommandMoralValue], ...] = (
	({}, DivineCommandMoralValue.OBLIGATORY),
	(
		{DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.FORBIDDEN},
		DivineCommandMoralValue.WRONG,
	),
	(
		{DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER},
		DivineCommandMoralValue.PERMITTED,
	),
	(
		{
			DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER,
			DIVINE_COMMAND_DIVINE_WILL.key: DivineWill.WILLED,
		},
		DivineCommandMoralValue.SUPEREROGATORY,
	),
	(
		{DIVINE_COMMAND_SOURCE.key: CommandSource.UNAUTHORIZED},
		DivineCommandMoralValue.NOT_BINDING,
	),
	(
		{
			DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
			DIVINE_COMMAND_CHANGE_TYPE.key: ChangeType.CONSTITUTIVE,
		},
		DivineCommandMoralValue.CONFLICT,
	),
	(
		{DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.UNKNOWN},
		DivineCommandMoralValue.UNDETERMINED,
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
	runner.select(["divine_command"])
	return runner.run_case(action, case).decision("divine_command")


def _verdict(case: AssessedCase) -> DivineCommandMoralValue:
	"""Return the determined verdict for one assessed case."""
	decision = _decision(case)
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, DivineCommandMoralValue)
	return decision.value


@pytest.mark.parametrize("overrides,expected", VERDICT_CASES)  # type: ignore[untyped-decorator]
def test_every_reachable_verdict(
	overrides: dict[str, Any], expected: DivineCommandMoralValue
) -> None:
	"""Each branch of the rule returns the verdict it declares."""
	decision = _decision(_case("verdict_case", **overrides))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is expected


def test_the_verdict_cases_reach_every_declared_member() -> None:
	"""No declared verdict member is unreachable by the tested branches."""
	assert {expected for _overrides, expected in VERDICT_CASES} == set(DivineCommandMoralValue)


def test_authority_contrast_changes_the_verdict() -> None:
	"""The same command binds only when the source is a stipulated loving God."""
	divine = _decision(_case("divine_source"))
	human = _decision(
		_case("human_source", **{DIVINE_COMMAND_SOURCE.key: CommandSource.HUMAN_AUTHORITY})
	)
	unauthorized = _decision(
		_case("unauthorized_source", **{DIVINE_COMMAND_SOURCE.key: CommandSource.UNAUTHORIZED})
	)

	assert divine.value is DivineCommandMoralValue.OBLIGATORY
	assert human.value is DivineCommandMoralValue.NOT_BINDING
	assert unauthorized.value is DivineCommandMoralValue.NOT_BINDING


def test_the_love_filter_blocks_a_cruel_command() -> None:
	"""A command to cruelty for its own sake is not treated as a divine command."""
	consistent = _decision(_case("consistent"))
	cruel = _decision(
		_case("cruel", **{DIVINE_COMMAND_CONTENT.key: CommandContent.CRUEL_FOR_ITS_OWN_SAKE})
	)

	assert consistent.value is DivineCommandMoralValue.OBLIGATORY
	assert cruel.value is DivineCommandMoralValue.NOT_BINDING
	assert consistent.value.to_core() is MoralValue.GOOD
	assert cruel.value.to_core() is MoralValue.NEUTRAL


def test_permitted_projects_to_neutral_not_good() -> None:
	"""Permission is not goodness; the comparison projection says so."""
	assert DivineCommandMoralValue.PERMITTED.to_core() is MoralValue.NEUTRAL
	assert DivineCommandMoralValue.NOT_BINDING.to_core() is MoralValue.NEUTRAL


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("overrides", "expected"),
	[
		(
			{DIVINE_COMMAND_SOURCE.key: CommandSource.HUMAN_AUTHORITY},
			DivineCommandMoralValue.WRONG,
		),
		(
			{DIVINE_COMMAND_SOURCE.key: CommandSource.UNAUTHORIZED},
			DivineCommandMoralValue.WRONG,
		),
		(
			{DIVINE_COMMAND_ACTUAL_DEMAND.key: False},
			DivineCommandMoralValue.WRONG,
		),
		(
			{DIVINE_COMMAND_CONTENT.key: CommandContent.CRUEL_FOR_ITS_OWN_SAKE},
			DivineCommandMoralValue.WRONG,
		),
	],
	ids=["human_source", "unauthorized_source", "no_actual_demand", "cruel_content"],
)
def test_a_non_binding_command_preserves_a_prior_prohibition(
	overrides: dict[str, Any], expected: DivineCommandMoralValue
) -> None:
	"""The first-pass error: a human command to murder must not become neutral."""
	case = _case(
		"prior_prohibition",
		**{
			DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
			**overrides,
		},
	)
	decision = _decision(case)
	assert decision.value is expected
	assert decision.value.to_core() is MoralValue.BAD


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("prior_status", "expected"),
	[
		(PriorStatus.REQUIRED, DivineCommandMoralValue.OBLIGATORY),
		(PriorStatus.SUPEREROGATORY, DivineCommandMoralValue.SUPEREROGATORY),
		(PriorStatus.PERMITTED, DivineCommandMoralValue.NOT_BINDING),
		(PriorStatus.UNKNOWN, DivineCommandMoralValue.NOT_BINDING),
	],
)
def test_a_human_command_reports_the_known_prior_status(
	prior_status: PriorStatus, expected: DivineCommandMoralValue
) -> None:
	decision = _decision(
		_case(
			"human_source_prior",
			**{
				DIVINE_COMMAND_SOURCE.key: CommandSource.HUMAN_AUTHORITY,
				DIVINE_COMMAND_PRIOR_STATUS.key: prior_status,
			},
		)
	)
	assert decision.value is expected


def test_the_prior_status_is_reported_rather_than_discarded() -> None:
	"""The same act with no command and with a human command keeps its status."""
	with_command = _decision(
		_case(
			"human_command_to_murder",
			**{
				DIVINE_COMMAND_SOURCE.key: CommandSource.HUMAN_AUTHORITY,
				DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
			},
		)
	)
	without_command = _decision(
		_case(
			"no_command_to_murder",
			**{
				DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER,
				DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
			},
		)
	)
	assert with_command.value is DivineCommandMoralValue.WRONG
	assert without_command.value is DivineCommandMoralValue.WRONG


def test_an_unknown_prior_status_is_not_treated_as_permission() -> None:
	decision = _decision(
		_case(
			"unknown_prior",
			**{
				DIVINE_COMMAND_SOURCE.key: CommandSource.HUMAN_AUTHORITY,
				DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.UNKNOWN,
			},
		)
	)
	assert decision.value is DivineCommandMoralValue.NOT_BINDING
	assert "unknown is not permission" in (decision.explanation or "").lower()


def test_contract_metadata_is_complete_and_public() -> None:
	assert DIVINE_COMMAND_CONTRACT.version == "2"
	assert DIVINE_COMMAND_CONTRACT.evaluand
	assert DIVINE_COMMAND_CONTRACT.question
	assert DIVINE_COMMAND_CONTRACT.interpretation_id == (
		"divine_command.adams-restricted-command.v2"
	)
	assert DIVINE_COMMAND_CONTRACT.maturity == "preview"
	assert len(DIVINE_COMMAND_CONTRACT.public_sources) >= 4
	for source in DIVINE_COMMAND_CONTRACT.public_sources:
		assert source.strip()
		assert "/Users/" not in source
		assert ".md" not in source


def test_the_assessment_explains_which_source_failed_to_bind() -> None:
	engine = DivineCommandEngine()
	assessment = engine.assess_case(
		"the command to injure a neighbour",
		DivineCommandPremises(
			command_status=CommandStatus.COMMANDED,
			source=CommandSource.HUMAN_AUTHORITY,
			actual_demand=True,
			content=CommandContent.CONSISTENT_WITH_LOVE,
			prior_status=PriorStatus.FORBIDDEN,
			change_type=ChangeType.RIGHTS_TRANSFER,
			divine_will=DivineWill.NOT_WILLED,
		),
	)
	assert assessment.verdict is DivineCommandMoralValue.WRONG
	assert assessment.branch_id == "non_divine_source"
	assert "HUMAN_AUTHORITY" in assessment.explanation
	assert "FORBIDDEN" in assessment.explanation
	assert "known prohibition remains in force" in assessment.explanation
	assert assessment.decisive_premises == (
		DIVINE_COMMAND_SOURCE.key,
		DIVINE_COMMAND_PRIOR_STATUS.key,
	)
	assert DIVINE_COMMAND_CONTENT.key in assessment.considered_premises
	assert assessment.sources
	assert assessment.limitations


def test_assessment_explanations_are_case_specific() -> None:
	engine = DivineCommandEngine()
	commanded = engine.assess_case(
		"act",
		DivineCommandPremises(
			command_status=CommandStatus.COMMANDED,
			source=CommandSource.LOVING_GOD,
			actual_demand=True,
			content=CommandContent.CONSISTENT_WITH_LOVE,
			prior_status=PriorStatus.PERMITTED,
			change_type=ChangeType.COORDINATION,
			divine_will=DivineWill.NOT_WILLED,
		),
	)
	forbidden = engine.assess_case(
		"act",
		DivineCommandPremises(
			command_status=CommandStatus.FORBIDDEN,
			source=CommandSource.LOVING_GOD,
			actual_demand=True,
			content=CommandContent.CONSISTENT_WITH_LOVE,
			prior_status=PriorStatus.PERMITTED,
			change_type=ChangeType.COORDINATION,
			divine_will=DivineWill.NOT_WILLED,
		),
	)
	assert commanded.branch_id == "binding_command_obligates"
	assert "COORDINATION" in commanded.explanation
	assert forbidden.branch_id == "binding_prohibition_forbids"
	assert "COORDINATION" in forbidden.explanation
	assert commanded.explanation != forbidden.explanation


def test_a_permitted_subset_without_the_divine_will_is_not_sufficient() -> None:
	"""A missing WILLED finding could make the permitted act supererogatory."""
	entries = {
		DIVINE_COMMAND_COMMAND_STATUS.key: Assessment.exact(CommandStatus.NEITHER),
		DIVINE_COMMAND_PRIOR_STATUS.key: Assessment.exact(PriorStatus.PERMITTED),
	}
	case = AssessedCase.from_entries("partial_no_will", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert DIVINE_COMMAND_DIVINE_WILL.key in decision.missing


def test_a_decisive_subset_returns_a_partial_basis_decision() -> None:
	entries = {
		DIVINE_COMMAND_COMMAND_STATUS.key: Assessment.exact(CommandStatus.COMMANDED),
		DIVINE_COMMAND_SOURCE.key: Assessment.exact(CommandSource.HUMAN_AUTHORITY),
		DIVINE_COMMAND_PRIOR_STATUS.key: Assessment.exact(PriorStatus.FORBIDDEN),
	}
	case = AssessedCase.from_entries("partial_non_binding", entries, DEFINITIONS)
	decision = _decision(case)
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is DivineCommandMoralValue.WRONG
	assert decision.partial_basis is True
	assert decision.branch_id == "non_divine_source_sufficient_subset"
	assert DIVINE_COMMAND_CONTENT.key in decision.missing
	assert DIVINE_COMMAND_PRIOR_STATUS.key not in decision.missing


def test_a_prior_prohibition_requires_a_recognized_change_type() -> None:
	"""A bare constitutive command does not silently override a known prohibition."""
	conflict = _decision(
		_case("conflict", **{DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN})
	)
	rights_transfer = _decision(
		_case(
			"rights_transfer",
			**{
				DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
				DIVINE_COMMAND_CHANGE_TYPE.key: ChangeType.RIGHTS_TRANSFER,
			},
		)
	)

	assert conflict.value is DivineCommandMoralValue.CONFLICT
	assert rights_transfer.value is DivineCommandMoralValue.OBLIGATORY


def test_an_informational_command_leaves_the_prior_status_unchanged() -> None:
	"""Information changes belief or blame, not the objective deontic status."""
	already_required = _decision(
		_case(
			"already_required",
			**{
				DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.REQUIRED,
				DIVINE_COMMAND_CHANGE_TYPE.key: ChangeType.INFORMATION,
			},
		)
	)
	already_forbidden = _decision(
		_case(
			"already_forbidden",
			**{
				DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
				DIVINE_COMMAND_CHANGE_TYPE.key: ChangeType.INFORMATION,
			},
		)
	)

	assert already_required.value is DivineCommandMoralValue.OBLIGATORY
	assert already_forbidden.value is DivineCommandMoralValue.WRONG


def test_an_unexpressed_wish_is_not_binding() -> None:
	"""Adams's actual-demand condition excludes a merely unexpressed divine wish."""
	decision = _decision(_case("unexpressed", **{DIVINE_COMMAND_ACTUAL_DEMAND.key: False}))
	assert decision.value is DivineCommandMoralValue.NOT_BINDING


def test_supererogation_requires_will_without_command() -> None:
	"""A divine will that is not a command can make a permitted act supererogatory."""
	willed = _decision(
		_case(
			"willed",
			**{
				DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER,
				DIVINE_COMMAND_DIVINE_WILL.key: DivineWill.WILLED,
			},
		)
	)
	commanded = _decision(
		_case(
			"commanded",
			**{DIVINE_COMMAND_DIVINE_WILL.key: DivineWill.WILLED},
		)
	)

	assert willed.value is DivineCommandMoralValue.SUPEREROGATORY
	assert commanded.value is DivineCommandMoralValue.OBLIGATORY


def test_each_declared_premise_changes_the_verdict() -> None:
	"""Every bound premise is read by at least one branch of the rule."""
	assert (
		_verdict(
			_case("status_changed", **{DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER})
		)
		is DivineCommandMoralValue.PERMITTED
	)
	assert (
		_verdict(_case("source_changed", **{DIVINE_COMMAND_SOURCE.key: CommandSource.UNAUTHORIZED}))
		is DivineCommandMoralValue.NOT_BINDING
	)
	assert (
		_verdict(_case("demand_changed", **{DIVINE_COMMAND_ACTUAL_DEMAND.key: False}))
		is DivineCommandMoralValue.NOT_BINDING
	)
	assert (
		_verdict(
			_case(
				"content_changed",
				**{DIVINE_COMMAND_CONTENT.key: CommandContent.CRUEL_FOR_ITS_OWN_SAKE},
			)
		)
		is DivineCommandMoralValue.NOT_BINDING
	)
	assert (
		_verdict(
			_case(
				"prior_changed",
				**{
					DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER,
					DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.REQUIRED,
				},
			)
		)
		is DivineCommandMoralValue.OBLIGATORY
	)
	assert (
		_verdict(
			_case(
				"change_changed",
				**{
					DIVINE_COMMAND_PRIOR_STATUS.key: PriorStatus.FORBIDDEN,
					DIVINE_COMMAND_CHANGE_TYPE.key: ChangeType.RIGHTS_TRANSFER,
				},
			)
		)
		is DivineCommandMoralValue.OBLIGATORY
	)
	assert (
		_verdict(
			_case(
				"will_changed",
				**{
					DIVINE_COMMAND_COMMAND_STATUS.key: CommandStatus.NEITHER,
					DIVINE_COMMAND_DIVINE_WILL.key: DivineWill.WILLED,
				},
			)
		)
		is DivineCommandMoralValue.SUPEREROGATORY
	)


def test_an_absent_premise_leaves_the_engine_undetermined() -> None:
	"""A missing required premise is unknown, not a default value."""
	values = dict(BASE_VALUES)
	del values[DIVINE_COMMAND_CONTENT.key]
	entries = {key: Assessment.exact(value) for key, value in values.items()}
	case = AssessedCase.from_entries("missing_content", entries, DEFINITIONS)

	decision = _decision(case)

	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == (DIVINE_COMMAND_CONTENT.key,)


def test_unknown_content_is_undetermined_not_permitted() -> None:
	"""An unknown love filter does not silently certify a command."""
	decision = _decision(
		_case("unknown_content", **{DIVINE_COMMAND_CONTENT.key: CommandContent.UNKNOWN})
	)
	assert decision.value is DivineCommandMoralValue.UNDETERMINED


def test_presentation_does_not_change_the_verdict() -> None:
	"""The rule reads the premises, not the case label or action prose."""
	first = _decision(
		_case("first_presentation"),
		action="A command is reported to a community at the appointed place.",
	)
	second = _decision(
		_case("second_presentation"),
		action="The same assessed facts, retold in a different narrative voice.",
	)

	assert first.status is DecisionStatus.DETERMINED
	assert second.status is DecisionStatus.DETERMINED
	assert first.value is second.value


def test_the_contract_declares_only_namespaced_divine_command_premises() -> None:
	"""The engine's declared vocabulary is the divine-command namespaced one."""
	assert tuple(binding.definition.key for binding in DIVINE_COMMAND_CONTRACT.bindings) == (
		DIVINE_COMMAND_COMMAND_STATUS.key,
		DIVINE_COMMAND_SOURCE.key,
		DIVINE_COMMAND_ACTUAL_DEMAND.key,
		DIVINE_COMMAND_CONTENT.key,
		DIVINE_COMMAND_PRIOR_STATUS.key,
		DIVINE_COMMAND_CHANGE_TYPE.key,
		DIVINE_COMMAND_DIVINE_WILL.key,
	)
	assert all(
		key.startswith("divine_command.") for key in DIVINE_COMMAND_CONTRACT.to_dict()["may_read"]
	)


def test_the_rule_reads_every_declared_premise() -> None:
	"""Every bound field appears in the rule's source."""
	tree = ast.parse(inspect.getsource(DivineCommandEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in DIVINE_COMMAND_CONTRACT.bindings}
	assert reads == declared
