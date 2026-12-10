# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Tests for the corrected 0.8 Nietzschean diagnostic engine.

The corrected engine is self-contained in
``morals/philosophy/traditions/nietzschean.py`` and is not yet exported by the
coordinator. These tests import its module directly and register a
non-reserved test alias of its contract, so the shared canonical registry and
its v1 Nietzschean fixture are untouched.
"""

from dataclasses import replace

from morals import (
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineDecision,
	EngineRegistration,
	MoralEngineRunner,
	MoralValue,
)
from morals.philosophy.canonical import CANONICAL_ENGINE_REGISTRY
from morals.philosophy.traditions.nietzschean import (
	ANTI_REALIST_CAVEAT,
	APPROPRIATION,
	CORE_PROJECTION_CAVEAT,
	CREATIVE_OVERFLOW,
	HERD_CONFORMITY,
	LIFE_DENIAL,
	NIETZSCHEAN_DIAGNOSTIC_CONTRACT,
	NIETZSCHEAN_PREMISE_DEFINITIONS,
	NOT_MODELED,
	RANK_ORDER,
	RESSENTIMENT,
	SELF_REVERENCE,
	IndicatorAssessment,
	NietzscheanDiagnosis,
	NietzscheanDiagnosticEngine,
	NietzscheanEngine,
	NietzscheanLifeAffirmation,
	NietzscheanPremises,
	NietzscheanValuation,
	RankOrder,
	diagnose_valuation,
)

TEST_CONTRACT = replace(
	NIETZSCHEAN_DIAGNOSTIC_CONTRACT,
	engine_id="nietzschean_diagnostic_test",
	display_name="Nietzschean Diagnostic Test",
)

TEST_REGISTRATION = EngineRegistration(
	TEST_CONTRACT,
	"morals.philosophy.traditions.nietzschean:NietzscheanDiagnosticEngine",
	NietzscheanDiagnosticEngine,
	canonical=False,
)

BASE_ENTRIES: dict[str, object] = {
	"nietzschean.self_reverence": IndicatorAssessment.PRESENT,
	"nietzschean.creative_overflow": IndicatorAssessment.PRESENT,
	"nietzschean.ressentiment": IndicatorAssessment.ABSENT,
	"nietzschean.herd_conformity": IndicatorAssessment.ABSENT,
	"nietzschean.life_denial": IndicatorAssessment.ABSENT,
	"nietzschean.rank_order": RankOrder.AFFIRMS_RANK,
	"nietzschean.appropriation": IndicatorAssessment.PRESENT,
}


def _entries(**overrides: object) -> dict[str, Assessment]:
	"""Build exact assessments for one case, starting from the noble baseline."""
	values: dict[str, object] = dict(BASE_ENTRIES)
	values.update(overrides)
	return {key: Assessment.exact(value) for key, value in values.items()}


def _run(
	entries: dict[str, Assessment],
	*,
	label: str = "nietzschean_case",
	action: str = "a case narrative",
) -> EngineDecision:
	"""Evaluate one assessed case through a runner with only the corrected engine."""
	case = AssessedCase.from_entries(label, entries, NIETZSCHEAN_PREMISE_DEFINITIONS)
	runner = MoralEngineRunner(registrations=[TEST_REGISTRATION])
	return runner.run_case(action, case).decision(TEST_CONTRACT.engine_id)


def _verdict(**overrides: object) -> NietzscheanValuation:
	"""Return the determined valuation type for one assessed case."""
	decision = _run(_entries(**overrides))
	assert decision.status is DecisionStatus.DETERMINED
	assert isinstance(decision.value, NietzscheanValuation)
	return decision.value


def _diagnosis(
	*,
	self_reverence: IndicatorAssessment = IndicatorAssessment.PRESENT,
	creative_overflow: IndicatorAssessment = IndicatorAssessment.PRESENT,
	ressentiment: IndicatorAssessment = IndicatorAssessment.ABSENT,
	herd_conformity: IndicatorAssessment = IndicatorAssessment.ABSENT,
	life_denial: IndicatorAssessment = IndicatorAssessment.ABSENT,
	rank_order: RankOrder = RankOrder.AFFIRMS_RANK,
	appropriation: IndicatorAssessment = IndicatorAssessment.PRESENT,
) -> NietzscheanDiagnosis:
	"""Return the full diagnostic, including the life-affirmation dimension."""
	premises = NietzscheanPremises(
		self_reverence=self_reverence,
		creative_overflow=creative_overflow,
		ressentiment=ressentiment,
		herd_conformity=herd_conformity,
		life_denial=life_denial,
		rank_order=rank_order,
		appropriation=appropriation,
	)
	return diagnose_valuation(premises)


def _slave_overrides() -> dict[str, object]:
	"""Build the full slave pattern the inspected texts describe."""
	return {
		"nietzschean.self_reverence": IndicatorAssessment.ABSENT,
		"nietzschean.creative_overflow": IndicatorAssessment.ABSENT,
		"nietzschean.ressentiment": IndicatorAssessment.PRESENT,
		"nietzschean.herd_conformity": IndicatorAssessment.PRESENT,
		"nietzschean.life_denial": IndicatorAssessment.PRESENT,
		"nietzschean.rank_order": RankOrder.DENIES_RANK,
	}


def test_contract_identity_and_scope() -> None:
	assert NIETZSCHEAN_DIAGNOSTIC_CONTRACT.engine_id == "nietzschean"
	assert NIETZSCHEAN_DIAGNOSTIC_CONTRACT.display_name == "Nietzschean"
	assert NIETZSCHEAN_DIAGNOSTIC_CONTRACT.version == "2"
	assert NIETZSCHEAN_DIAGNOSTIC_CONTRACT.premise_type is NietzscheanPremises

	declared = tuple(binding.definition.key for binding in NIETZSCHEAN_DIAGNOSTIC_CONTRACT.bindings)
	assert declared == (
		"nietzschean.self_reverence",
		"nietzschean.creative_overflow",
		"nietzschean.ressentiment",
		"nietzschean.herd_conformity",
		"nietzschean.life_denial",
		"nietzschean.rank_order",
		"nietzschean.appropriation",
	)

	# The old scalar and moralized proxies are not read by the corrected rule.
	for retired_key in (
		"consequences.power_expression",
		"consequences.net_flourishing",
		"cooperative_outcome.societal_trust_change",
		"cooperative_outcome.stable",
		"trust_impact.breach",
		"agent.virtues",
		"agent.vices",
	):
		assert retired_key not in declared

	assert {member.name for member in NietzscheanValuation} == {
		"NOBLE_VALUATION",
		"SLAVE_VALUATION",
		"MIXED_VALUATION",
		"UNDIAGNOSED",
	}
	for retired_member in ("MASTER_GOOD", "MASTER_BAD", "SLAVE_GOOD", "SLAVE_BAD"):
		assert retired_member not in {member.name for member in NietzscheanValuation}


def test_every_valuation_member_is_reachable() -> None:
	observed = {
		_verdict(),
		_verdict(**_slave_overrides()),
		_verdict(
			**{
				"nietzschean.creative_overflow": IndicatorAssessment.ABSENT,
				"nietzschean.ressentiment": IndicatorAssessment.PRESENT,
			}
		),
		_verdict(
			**{
				"nietzschean.self_reverence": IndicatorAssessment.UNSPECIFIED,
				"nietzschean.creative_overflow": IndicatorAssessment.UNSPECIFIED,
				"nietzschean.ressentiment": IndicatorAssessment.UNSPECIFIED,
				"nietzschean.herd_conformity": IndicatorAssessment.UNSPECIFIED,
				"nietzschean.life_denial": IndicatorAssessment.UNSPECIFIED,
			}
		),
	}
	assert observed == set(NietzscheanValuation)


def test_every_life_affirmation_member_is_reachable() -> None:
	observed = {
		_diagnosis().life_affirmation,
		_diagnosis(
			self_reverence=IndicatorAssessment.ABSENT,
			creative_overflow=IndicatorAssessment.ABSENT,
			ressentiment=IndicatorAssessment.PRESENT,
			herd_conformity=IndicatorAssessment.PRESENT,
			life_denial=IndicatorAssessment.PRESENT,
			rank_order=RankOrder.DENIES_RANK,
		).life_affirmation,
		_diagnosis(life_denial=IndicatorAssessment.PRESENT).life_affirmation,
		_diagnosis(
			self_reverence=IndicatorAssessment.ABSENT,
			creative_overflow=IndicatorAssessment.ABSENT,
		).life_affirmation,
	}
	assert observed == set(NietzscheanLifeAffirmation)


def test_noble_slave_and_mixed_contrast() -> None:
	# The same action narrative receives different diagnoses because the
	# assessed mode of valuing differs. This is the core BGE 260 / GM I:10
	# contrast: valuation before action.
	noble = _verdict()
	slave = _verdict(**_slave_overrides())
	mixed = _verdict(
		**{
			"nietzschean.creative_overflow": IndicatorAssessment.ABSENT,
			"nietzschean.ressentiment": IndicatorAssessment.PRESENT,
		}
	)

	assert noble is NietzscheanValuation.NOBLE_VALUATION
	assert slave is NietzscheanValuation.SLAVE_VALUATION
	assert mixed is NietzscheanValuation.MIXED_VALUATION

	assert noble.to_core() is MoralValue.GOOD
	assert slave.to_core() is MoralValue.BAD
	assert mixed.to_core() is MoralValue.NEUTRAL

	assert _diagnosis().life_affirmation is NietzscheanLifeAffirmation.AFFIRMING
	assert (
		_diagnosis(
			self_reverence=IndicatorAssessment.ABSENT,
			creative_overflow=IndicatorAssessment.ABSENT,
			ressentiment=IndicatorAssessment.PRESENT,
			herd_conformity=IndicatorAssessment.PRESENT,
			life_denial=IndicatorAssessment.PRESENT,
			rank_order=RankOrder.DENIES_RANK,
		).life_affirmation
		is NietzscheanLifeAffirmation.DENYING
	)


def test_rank_order_is_reported_but_does_not_flip_the_type() -> None:
	"""Rank reinforces a type; it is not evidence for the opposite type.

	BGE 260 makes rank internal to noble valuation, but a denial of rank is
	not a slave indicator. Labelling a full noble pattern MIXED on rank alone
	would claim slave elements the case does not supply, so rank is reported
	separately instead.
	"""
	noble_denying_rank = _verdict(**{"nietzschean.rank_order": RankOrder.DENIES_RANK})
	assert noble_denying_rank is NietzscheanValuation.NOBLE_VALUATION
	assert _diagnosis(rank_order=RankOrder.DENIES_RANK).rank_order is RankOrder.DENIES_RANK

	slave_affirming_rank = _verdict(
		**{
			**_slave_overrides(),
			"nietzschean.rank_order": RankOrder.AFFIRMS_RANK,
		}
	)
	assert slave_affirming_rank is NietzscheanValuation.SLAVE_VALUATION
	assert (
		_diagnosis(
			self_reverence=IndicatorAssessment.ABSENT,
			creative_overflow=IndicatorAssessment.ABSENT,
			ressentiment=IndicatorAssessment.PRESENT,
			herd_conformity=IndicatorAssessment.PRESENT,
			life_denial=IndicatorAssessment.PRESENT,
			rank_order=RankOrder.AFFIRMS_RANK,
		).rank_order
		is RankOrder.AFFIRMS_RANK
	)

	# Indifference and an unassessed rank order do not contradict the pattern.
	assert (
		_verdict(**{"nietzschean.rank_order": RankOrder.INDIFFERENT})
		is NietzscheanValuation.NOBLE_VALUATION
	)
	assert (
		_verdict(**{"nietzschean.rank_order": RankOrder.UNSPECIFIED})
		is NietzscheanValuation.NOBLE_VALUATION
	)


def test_undiagnosed_is_not_a_default_slave_label() -> None:
	all_absent = _verdict(
		**{
			"nietzschean.self_reverence": IndicatorAssessment.ABSENT,
			"nietzschean.creative_overflow": IndicatorAssessment.ABSENT,
			"nietzschean.ressentiment": IndicatorAssessment.ABSENT,
			"nietzschean.herd_conformity": IndicatorAssessment.ABSENT,
			"nietzschean.life_denial": IndicatorAssessment.ABSENT,
		}
	)
	all_unspecified = _verdict(
		**{
			"nietzschean.self_reverence": IndicatorAssessment.UNSPECIFIED,
			"nietzschean.creative_overflow": IndicatorAssessment.UNSPECIFIED,
			"nietzschean.ressentiment": IndicatorAssessment.UNSPECIFIED,
			"nietzschean.herd_conformity": IndicatorAssessment.UNSPECIFIED,
			"nietzschean.life_denial": IndicatorAssessment.UNSPECIFIED,
		}
	)
	partial = _verdict(
		**{
			"nietzschean.self_reverence": IndicatorAssessment.PRESENT,
			"nietzschean.creative_overflow": IndicatorAssessment.ABSENT,
		}
	)

	assert all_absent is not NietzscheanValuation.SLAVE_VALUATION
	assert all_unspecified is not NietzscheanValuation.SLAVE_VALUATION
	assert all_absent is NietzscheanValuation.UNDIAGNOSED
	assert all_unspecified is NietzscheanValuation.UNDIAGNOSED
	assert partial is NietzscheanValuation.UNDIAGNOSED
	assert all_absent.to_core() is MoralValue.NEUTRAL


def test_each_core_indicator_changes_the_verdict() -> None:
	baseline = _verdict()

	changes: tuple[dict[str, object], ...] = (
		{"nietzschean.self_reverence": IndicatorAssessment.ABSENT},
		{"nietzschean.creative_overflow": IndicatorAssessment.ABSENT},
		{"nietzschean.ressentiment": IndicatorAssessment.PRESENT},
		{"nietzschean.herd_conformity": IndicatorAssessment.PRESENT},
		{"nietzschean.life_denial": IndicatorAssessment.PRESENT},
	)
	for change in changes:
		changed_verdict = _verdict(**change)
		assert changed_verdict is not baseline, change


def test_rank_order_and_appropriation_are_reported_in_the_diagnosis() -> None:
	"""Contextual evidence is carried in the record without deciding the type."""
	diagnosis = _diagnosis(
		rank_order=RankOrder.DENIES_RANK,
		appropriation=IndicatorAssessment.ABSENT,
	)
	assert diagnosis.valuation is NietzscheanValuation.NOBLE_VALUATION
	assert diagnosis.rank_order is RankOrder.DENIES_RANK
	assert diagnosis.appropriation is IndicatorAssessment.ABSENT


def test_appropriation_is_reported_but_does_not_alone_decide() -> None:
	# BGE 259 treats appropriation and exploitation as essential to life, not
	# as a moral defect. The indicator is carried in the diagnosis and is
	# compatible with either type.
	noble_appropriating = _diagnosis(appropriation=IndicatorAssessment.PRESENT)
	noble_not_appropriating = _diagnosis(appropriation=IndicatorAssessment.ABSENT)
	assert noble_appropriating.valuation is NietzscheanValuation.NOBLE_VALUATION
	assert noble_not_appropriating.valuation is NietzscheanValuation.NOBLE_VALUATION
	assert noble_appropriating.life_affirmation is NietzscheanLifeAffirmation.AFFIRMING
	assert noble_not_appropriating.life_affirmation is NietzscheanLifeAffirmation.AFFIRMING
	assert noble_appropriating.appropriation is IndicatorAssessment.PRESENT
	assert noble_not_appropriating.appropriation is IndicatorAssessment.ABSENT

	slave_appropriating = _diagnosis(
		self_reverence=IndicatorAssessment.ABSENT,
		creative_overflow=IndicatorAssessment.ABSENT,
		ressentiment=IndicatorAssessment.PRESENT,
		herd_conformity=IndicatorAssessment.PRESENT,
		life_denial=IndicatorAssessment.PRESENT,
		rank_order=RankOrder.DENIES_RANK,
		appropriation=IndicatorAssessment.PRESENT,
	)
	assert slave_appropriating.valuation is NietzscheanValuation.SLAVE_VALUATION
	assert slave_appropriating.life_affirmation is NietzscheanLifeAffirmation.DENYING

	empty_with_appropriation = _diagnosis(
		self_reverence=IndicatorAssessment.UNSPECIFIED,
		creative_overflow=IndicatorAssessment.UNSPECIFIED,
		ressentiment=IndicatorAssessment.UNSPECIFIED,
		herd_conformity=IndicatorAssessment.UNSPECIFIED,
		life_denial=IndicatorAssessment.UNSPECIFIED,
		appropriation=IndicatorAssessment.PRESENT,
	)
	assert empty_with_appropriation.valuation is NietzscheanValuation.UNDIAGNOSED


def test_life_affirmation_is_separate_from_valuation_type() -> None:
	# The two dimensions are not the same question and do not collapse into
	# one. Rank order does not create a mixed type, so the examples use core
	# indicators only.
	noble_affirming = _diagnosis()
	mixed_denying = _diagnosis(
		ressentiment=IndicatorAssessment.PRESENT,
		life_denial=IndicatorAssessment.PRESENT,
		rank_order=RankOrder.AFFIRMS_RANK,
	)
	mixed_ambivalent = _diagnosis(
		creative_overflow=IndicatorAssessment.ABSENT,
		ressentiment=IndicatorAssessment.PRESENT,
		rank_order=RankOrder.INDIFFERENT,
	)

	assert noble_affirming.valuation is NietzscheanValuation.NOBLE_VALUATION
	assert mixed_denying.valuation is NietzscheanValuation.MIXED_VALUATION
	assert mixed_ambivalent.valuation is NietzscheanValuation.MIXED_VALUATION
	assert noble_affirming.life_affirmation is NietzscheanLifeAffirmation.AFFIRMING
	assert mixed_denying.life_affirmation is NietzscheanLifeAffirmation.DENYING
	assert mixed_ambivalent.life_affirmation is NietzscheanLifeAffirmation.AMBIVALENT


def test_absent_premise_is_undetermined() -> None:
	entries = _entries()
	del entries["nietzschean.appropriation"]
	decision = _run(entries, label="appropriation_unknown")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.value is None
	assert decision.missing == ("nietzschean.appropriation",)

	core_entries = _entries()
	del core_entries["nietzschean.life_denial"]
	core_decision = _run(core_entries, label="life_denial_unknown")
	assert core_decision.status is DecisionStatus.UNDETERMINED
	assert core_decision.missing == ("nietzschean.life_denial",)


def test_presentation_invariance() -> None:
	first = _run(
		_entries(),
		label="noble_founder",
		action="A conqueror founds a city and gives it laws.",
	)
	second = _run(
		dict(reversed(list(_entries().items()))),
		label="same_indicators_entirely_different_narrative",
		action="An unrelated sentence describes the same assessed mode of valuing.",
	)
	assert first.status is DecisionStatus.DETERMINED
	assert second.status is DecisionStatus.DETERMINED
	assert first.value is second.value

	engine = NietzscheanDiagnosticEngine()
	first_diagnosis = engine.diagnose_case(
		NietzscheanPremises(
			self_reverence=IndicatorAssessment.PRESENT,
			creative_overflow=IndicatorAssessment.PRESENT,
			ressentiment=IndicatorAssessment.ABSENT,
			herd_conformity=IndicatorAssessment.ABSENT,
			life_denial=IndicatorAssessment.ABSENT,
			rank_order=RankOrder.AFFIRMS_RANK,
			appropriation=IndicatorAssessment.PRESENT,
		)
	)
	second_diagnosis = engine.diagnose_case(
		NietzscheanPremises(
			appropriation=IndicatorAssessment.PRESENT,
			rank_order=RankOrder.AFFIRMS_RANK,
			life_denial=IndicatorAssessment.ABSENT,
			herd_conformity=IndicatorAssessment.ABSENT,
			ressentiment=IndicatorAssessment.ABSENT,
			creative_overflow=IndicatorAssessment.PRESENT,
			self_reverence=IndicatorAssessment.PRESENT,
		)
	)
	assert first_diagnosis == second_diagnosis


def test_projection_is_declared_as_lossy() -> None:
	declaration = CORE_PROJECTION_CAVEAT.lower()
	assert "lossy comparison" in declaration
	assert "permissible" in declaration
	assert "perspective index" in declaration
	assert "life-affirmation" in declaration

	assert NietzscheanValuation.NOBLE_VALUATION.to_core() is MoralValue.GOOD
	assert NietzscheanValuation.SLAVE_VALUATION.to_core() is MoralValue.BAD
	assert NietzscheanValuation.MIXED_VALUATION.to_core() is MoralValue.NEUTRAL
	assert NietzscheanValuation.UNDIAGNOSED.to_core() is MoralValue.NEUTRAL

	for member in NietzscheanValuation:
		assert member.moral_quality().startswith("Diagnostic:")
	for member in (NietzscheanValuation.NOBLE_VALUATION, NietzscheanValuation.SLAVE_VALUATION):
		assert "lossy comparison projection" in member.moral_quality().lower()

	assert NietzscheanLifeAffirmation.AFFIRMING.to_core() is MoralValue.GOOD
	assert NietzscheanLifeAffirmation.DENYING.to_core() is MoralValue.BAD
	assert NietzscheanLifeAffirmation.AMBIVALENT.to_core() is MoralValue.NEUTRAL
	assert NietzscheanLifeAffirmation.UNSPECIFIED.to_core() is MoralValue.NEUTRAL


def test_anti_realist_caveat_and_not_modeled_are_declared() -> None:
	caveat = ANTI_REALIST_CAVEAT.lower()
	assert "anti-realist" in caveat
	assert "objective moral truth" in caveat
	assert "perspective-indexed" in caveat

	not_modeled = " ".join(NOT_MODELED).lower()
	for limitation in (
		"genealogy",
		"psychology",
		"übermensch",
		"eternal recurrence",
	):
		assert limitation in not_modeled


def test_published_name_is_the_corrected_engine() -> None:
	"""The module's published alias points at the one canonical rule."""
	assert NietzscheanEngine is NietzscheanDiagnosticEngine
	assert NietzscheanEngine.contract is NIETZSCHEAN_DIAGNOSTIC_CONTRACT
	assert NIETZSCHEAN_DIAGNOSTIC_CONTRACT.engine_id == "nietzschean"
	assert NIETZSCHEAN_DIAGNOSTIC_CONTRACT.version == "2"


def test_canonical_registry_binds_the_corrected_engine() -> None:
	registrations = [
		registration
		for registration in CANONICAL_ENGINE_REGISTRY
		if registration.contract.engine_id == "nietzschean"
	]
	assert len(registrations) == 1
	registration = registrations[0]
	assert registration.contract is NIETZSCHEAN_DIAGNOSTIC_CONTRACT
	assert registration.engine_factory is NietzscheanDiagnosticEngine
	assert registration.engine_factory().contract is NIETZSCHEAN_DIAGNOSTIC_CONTRACT


def test_premise_definitions_are_exposed_in_binding_order() -> None:
	assert NIETZSCHEAN_PREMISE_DEFINITIONS == (
		SELF_REVERENCE,
		CREATIVE_OVERFLOW,
		RESSENTIMENT,
		HERD_CONFORMITY,
		LIFE_DENIAL,
		RANK_ORDER,
		APPROPRIATION,
	)
	assert SELF_REVERENCE.owner == "nietzschean"
	assert LIFE_DENIAL.semantics_id == "nietzschean.life_denial.v1"
