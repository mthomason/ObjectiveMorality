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
