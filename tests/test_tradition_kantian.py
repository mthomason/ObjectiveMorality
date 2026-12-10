# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected 0.8 Kantian engine.

The corrected engine is self-contained in
``morals/philosophy/traditions/kantian.py`` and is not yet exported by the
coordinator. These tests import its module directly and register a
non-reserved test alias of its contract, so the shared canonical registry and
its v1 Kantian fixture are untouched.
"""

import ast
import inspect
from dataclasses import replace

import pytest

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.traditions.kantian import (
	CORRECTED_KANTIAN_CONTRACT,
	CORRECTED_KANTIAN_PREMISE_DEFINITIONS,
	CorrectedKantianEngine,
	KantianMoralVerdict,
	KantianMotive,
)

TEST_CONTRACT = replace(
	CORRECTED_KANTIAN_CONTRACT,
	engine_id="kantian_corrected_test",
	display_name="Kantian Corrected Test",
)

TEST_REGISTRATION = EngineRegistration(
	TEST_CONTRACT,
	"morals.philosophy.traditions.kantian:CorrectedKantianEngine",
	CorrectedKantianEngine,
	canonical=False,
)

BASE_ENTRIES: dict[str, object] = {
	"kantian.maxim_fails_conception": False,
	"kantian.maxim_fails_will": False,
	"kantian.omission_fails_conception": False,
	"kantian.humanity_used_merely_as_means": False,
	"kantian.humanity_end_adopted": True,
	"kantian.motive": KantianMotive.INCLINATION,
}


def _entries(**overrides: object) -> dict[str, Assessment]:
	values = dict(BASE_ENTRIES)
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "kantian_case",
	action: str = "the case narrates a maxim and its circumstances",
) -> EngineDecision:
	case = AssessedCase.from_entries(
		label,
		entries,
		CORRECTED_KANTIAN_PREMISE_DEFINITIONS,
	)
	runner = MoralEngineRunner(registrations=[TEST_REGISTRATION])
	result = runner.run_case(action, case)
	return result.decision(TEST_CONTRACT.engine_id)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"overrides, expected",
	[
		(
			{"kantian.maxim_fails_conception": True},
			KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY,
		),
		(
			{"kantian.maxim_fails_will": True},
			KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY,
		),
		(
			{
				"kantian.omission_fails_conception": True,
				"kantian.motive": KantianMotive.DUTY,
			},
			KantianMoralVerdict.OBLIGATORY_FROM_DUTY,
		),
		(
			{"kantian.omission_fails_conception": True},
			KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH,
		),
		(
			{"kantian.motive": KantianMotive.DUTY},
			KantianMoralVerdict.PERMISSIBLE_FROM_DUTY,
		),
		(
			{},
			KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION,
		),
	],
)
def test_every_reachable_verdict_member(
	overrides: dict[str, object], expected: KantianMoralVerdict
) -> None:
	decision = _run(_entries(**overrides))
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is expected


def test_perfect_and_imperfect_duty_are_distinct() -> None:
	perfect = _run(_entries(**{"kantian.maxim_fails_conception": True}))
	imperfect = _run(_entries(**{"kantian.maxim_fails_will": True}))
	assert perfect.value is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY
	assert imperfect.value is KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY


def test_formula_of_universal_law_alone_can_forbid() -> None:
	# The humanity tests pass; the contradiction in conception still forbids.
	decision = _run(
		_entries(
			**{
				"kantian.maxim_fails_conception": True,
				"kantian.humanity_used_merely_as_means": False,
				"kantian.humanity_end_adopted": True,
			}
		)
	)
	assert decision.value is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY


def test_formula_of_humanity_alone_can_forbid() -> None:
	# The universal-law tests pass; treating humanity merely as a means still
	# forbids. This is the case the v1 engine could not represent.
	decision = _run(
		_entries(
			**{
				"kantian.maxim_fails_conception": False,
				"kantian.maxim_fails_will": False,
				"kantian.humanity_used_merely_as_means": True,
			}
		)
	)
	assert decision.value is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY


def test_formula_of_humanity_contrast_is_perfect_versus_imperfect() -> None:
	mere_means = _run(_entries(**{"kantian.humanity_used_merely_as_means": True}))
	neglected_end = _run(_entries(**{"kantian.humanity_end_adopted": False}))
	assert mere_means.value is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY
	assert neglected_end.value is KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY


def test_omission_failing_conception_makes_the_action_obligatory() -> None:
	from_duty = _run(
		_entries(
			**{
				"kantian.omission_fails_conception": True,
				"kantian.motive": KantianMotive.DUTY,
			}
		)
	)
	from_inclination = _run(_entries(**{"kantian.omission_fails_conception": True}))
	assert from_duty.value is KantianMoralVerdict.OBLIGATORY_FROM_DUTY
	assert from_inclination.value is KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH


def test_motive_is_reported_without_changing_the_action_projection() -> None:
	from_duty = _run(_entries(**{"kantian.motive": KantianMotive.DUTY}))
	from_inclination = _run(_entries())
	assert from_duty.value is KantianMoralVerdict.PERMISSIBLE_FROM_DUTY
	assert from_inclination.value is KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION
	assert from_duty.value is not None
	assert from_inclination.value is not None
	# Both acts are neither required nor forbidden, so both project NEUTRAL.
	# The motive is carried by the member and its gloss, not by the core scale.
	assert from_duty.value.to_core() is MoralValue.NEUTRAL
	assert from_inclination.value.to_core() is MoralValue.NEUTRAL
	assert "reported motive is duty" in from_duty.value.moral_quality()
	assert "lacks moral worth" in from_inclination.value.moral_quality()


def test_core_projection_tracks_action_status_not_reported_motive() -> None:
	expected = {
		KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY: MoralValue.BAD,
		KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY: MoralValue.BAD,
		KantianMoralVerdict.OBLIGATORY_FROM_DUTY: MoralValue.GOOD,
		KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH: MoralValue.GOOD,
		KantianMoralVerdict.PERMISSIBLE_FROM_DUTY: MoralValue.NEUTRAL,
		KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION: MoralValue.NEUTRAL,
	}
	for verdict, expected_core in expected.items():
		assert verdict.to_core() is expected_core, verdict.name
		assert verdict.moral_quality().strip(), verdict.name

	# A required act done without moral worth is still required; a permitted
	# act done from duty is still merely permitted.
	assert (
		KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH.to_core()
		is KantianMoralVerdict.OBLIGATORY_FROM_DUTY.to_core()
	)
	assert (
		KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION.to_core()
		is KantianMoralVerdict.PERMISSIBLE_FROM_DUTY.to_core()
	)


def test_quality_texts_report_motive_without_claiming_a_worth_verdict() -> None:
	required_without_worth = KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH.moral_quality()
	permitted_from_duty = KantianMoralVerdict.PERMISSIBLE_FROM_DUTY.moral_quality()
	assert "Required by a perfect duty" in required_without_worth
	assert "reported motive is inclination" in required_without_worth
	assert "not the motive" in required_without_worth
	assert "Neither required nor forbidden" in permitted_from_duty
	assert "reported motive is duty" in permitted_from_duty
	assert "not a full verdict of moral worth" in permitted_from_duty


def test_imperfect_duty_gloss_marks_the_maxim_level_limitation() -> None:
	quality = KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY.moral_quality()
	assert "level of the maxim" in quality
	assert "particular omission may still be permitted" in quality


def test_perfect_duty_has_priority_over_imperfect_duty() -> None:
	decision = _run(
		_entries(
			**{
				"kantian.omission_fails_conception": True,
				"kantian.maxim_fails_will": True,
				"kantian.humanity_end_adopted": False,
			}
		)
	)
	assert decision.value is KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH


def test_prohibition_has_priority_over_requirement() -> None:
	decision = _run(
		_entries(
			**{
				"kantian.maxim_fails_conception": True,
				"kantian.omission_fails_conception": True,
			}
		)
	)
	assert decision.value is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY


def test_absent_premise_is_undetermined() -> None:
	entries = _entries()
	del entries["kantian.humanity_end_adopted"]
	decision = _run(entries)
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ("kantian.humanity_end_adopted",)


def test_presentation_does_not_change_the_verdict() -> None:
	entries = _entries(**{"kantian.motive": KantianMotive.DUTY})
	first = _run(entries, label="first", action="I keep the promise because it is owed.")
	second = _run(
		entries,
		label="second",
		action="A different narrative with different words and the same maxim facts.",
	)
	assert first.value is second.value is KantianMoralVerdict.PERMISSIBLE_FROM_DUTY


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"key, before, after, expected",
	[
		(
			"kantian.maxim_fails_conception",
			False,
			True,
			KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY,
		),
		(
			"kantian.maxim_fails_will",
			False,
			True,
			KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY,
		),
		(
			"kantian.omission_fails_conception",
			False,
			True,
			KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH,
		),
		(
			"kantian.humanity_used_merely_as_means",
			False,
			True,
			KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY,
		),
		(
			"kantian.humanity_end_adopted",
			True,
			False,
			KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY,
		),
		(
			"kantian.motive",
			KantianMotive.INCLINATION,
			KantianMotive.DUTY,
			KantianMoralVerdict.PERMISSIBLE_FROM_DUTY,
		),
	],
)
def test_each_declared_premise_can_change_the_verdict(
	key: str, before: object, after: object, expected: KantianMoralVerdict
) -> None:
	baseline = dict(BASE_ENTRIES)
	assert baseline[key] == before
	baseline[key] = after
	decision = _run({name: Assessment.exact(value) for name, value in baseline.items()})
	assert decision.value is expected


def test_the_corrected_rule_reads_every_declared_premise() -> None:
	tree = ast.parse(inspect.getsource(CorrectedKantianEngine))
	reads: set[str] = set()
	for node in ast.walk(tree):
		if (
			isinstance(node, ast.Attribute)
			and isinstance(node.value, ast.Name)
			and node.value.id == "premises"
		):
			reads.add(node.attr)
	declared = {binding.field_name for binding in CORRECTED_KANTIAN_CONTRACT.bindings}
	assert reads == declared
