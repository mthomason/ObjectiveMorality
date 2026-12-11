# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The single evaluation core and the status-aware result."""

from dataclasses import dataclass, replace
from typing import Any

import pytest
from legacy_cases import load_legacy_case

from morals import (
	PREMISE_SOCIETAL_TRUST_CHANGE,
	AssessedCase,
	Assessment,
	CareMoralValue,
	ComplaintReasonableness,
	ComplaintStanding,
	ConsistencyNote,
	DecisionStatus,
	EngineContract,
	EngineDecision,
	EngineSelectionError,
	EngineVerdictError,
	ImpactSubject,
	IntegerRange,
	IntegerType,
	KantianMoralValue,
	KantianMotive,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	PremiseContractConflict,
	PremiseDefinition,
	ProfileResult,
	RawlsianInstitutionalVerdict,
	RawlsianMoralValue,
	RelationshipImpact,
	RelationshipType,
	builtin_engine_contract,
)


class LegacyEngine(MoralEngine[MoralContext, Any]):
	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


@dataclass(frozen=True)
class TrustPremises:
	societal_trust_change: int


TRUST_CONTRACT = EngineContract(
	engine_id="trust_probe",
	display_name="Trust Probe",
	version="1",
	verdict_type=RawlsianMoralValue,
	premise_type=TrustPremises,
	bindings=(
		PremiseBinding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"A trust probe.",
		),
	),
)


class TrustProbeEngine(MoralEngine[TrustPremises, RawlsianMoralValue]):
	contract = TRUST_CONTRACT

	def evaluate_case(self, action: str, premises: TrustPremises) -> RawlsianMoralValue:
		if premises.societal_trust_change < 0:
			return RawlsianMoralValue.UNJUST
		return RawlsianMoralValue.JUST


class WrongVerdictEngine(MoralEngine[TrustPremises, RawlsianMoralValue]):
	contract = TRUST_CONTRACT

	def evaluate_case(self, action: str, premises: TrustPremises) -> RawlsianMoralValue:
		return CareMoralValue.CARING  # type: ignore[return-value]


class NoneVerdictEngine(MoralEngine[TrustPremises, RawlsianMoralValue]):
	contract = TRUST_CONTRACT

	def evaluate_case(self, action: str, premises: TrustPremises) -> RawlsianMoralValue:
		return None  # type: ignore[return-value]


class NoneLegacyEngine(MoralEngine[MoralContext, Any]):
	def evaluate(self, action: str, context: MoralContext) -> Any:
		return None


class CareLegacyEngine(MoralEngine[MoralContext, Any]):
	def evaluate(self, action: str, context: MoralContext) -> Any:
		return CareMoralValue.CARING


SCORE_DEFINITION = PremiseDefinition(
	key="custom.score",
	title="Score",
	description="A custom score.",
	semantics="A test-only score.",
	semantics_id="custom.score.v1",
	owner="custom",
	value_type=IntegerType(),
	domain_note="Any integer.",
)


@dataclass(frozen=True)
class ScorePremises:
	score: int


SCORE_CONTRACT = EngineContract(
	engine_id="score_engine",
	display_name="Score Engine",
	version="1",
	verdict_type=KantianMoralValue,
	premise_type=ScorePremises,
	bindings=(PremiseBinding(SCORE_DEFINITION, "score", "A test score."),),
)


class ScoreEngine(MoralEngine[ScorePremises, KantianMoralValue]):
	contract = SCORE_CONTRACT

	def evaluate_case(self, action: str, premises: ScorePremises) -> KantianMoralValue:
		if premises.score < 0:
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE


def _complete_case() -> AssessedCase:
	return AssessedCase.from_context(load_legacy_case("trolley_switch"), label="trolley_switch")


def test_run_case_matches_the_complete_case_adapter() -> None:
	# The version-1 complete-context adapter remains valid for engines whose
	# contracts still bind version-1 premises. Ethics of Care is the canonical
	# engine that does; the other corrected engines require assessed premises.
	context = load_legacy_case("trolley_switch")
	case = AssessedCase.from_context(context, label="trolley_switch")
	runner = MoralEngineRunner(select=["ethics_of_care"])
	result = runner.run_case("trolley_switch", case)
	legacy = runner.run_engines("trolley_switch", context)

	assert isinstance(result, ProfileResult)
	assert result.case is case
	assert result.label == "trolley_switch"
	assert result.action == "trolley_switch"
	assert result.profile.engine_ids == runner.selected_engine_ids
	assert tuple(decision.engine_id for decision in result.decisions) == runner.selected_engine_ids
	assert result.consistency_scope.selected_engines == runner.selected_engine_ids
	for decision in result.decisions:
		assert decision.status is DecisionStatus.DETERMINED
		entry = legacy[decision.display_name]
		assert decision.value is entry["value_obj"]
		assert decision.to_result() == entry


def _diverging_case(label: str = "case_label") -> AssessedCase:
	definitions = (
		builtin_engine_contract("kantian").may_read
		+ builtin_engine_contract("contractualist").may_read
	)
	return AssessedCase.from_entries(
		label,
		{
			"kantian.maxim_fails_conception": Assessment.exact(True),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.DUTY),
			"contractualist.principle": Assessment.exact("keep the promise"),
			"contractualist.alternative_principle": Assessment.exact("break the promise"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((0,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
			"contractualist.informed": Assessment.exact(True),
			"contractualist.unforced": Assessment.exact(True),
			"contractualist.general": Assessment.exact(True),
		},
		definitions,
	)


def test_action_and_case_label_have_distinct_meanings() -> None:
	case = _diverging_case(label="case_label")
	result = MoralEngineRunner(select=["kantian", "contractualist"]).run_case(
		"supplied action", case
	)
	assert result.label == "case_label"
	assert result.action == "supplied action"
	note = next(
		note
		for note in result.consistency_notes
		if note.check_id == "kantian_contractualist_divergence"
	)
	assert "supplied action" in note.message
	assert "case_label" not in note.message


def test_subset_execution_returns_only_selected_engines() -> None:
	runner = MoralEngineRunner(select=["rawlsian", "kantian"])
	result = runner.run_case("subset", _complete_case())
	assert tuple(decision.engine_id for decision in result.decisions) == ("kantian", "rawlsian")

	# The complete-context adapter rejects canonical engines that require
	# assessed premises instead of inventing them.
	with pytest.raises(EngineSelectionError, match="undetermined"):
		runner.run_engines("subset", load_legacy_case("trolley_switch"))

	care = MoralEngineRunner(select=["ethics_of_care"])
	care_results = care.run_engines("subset", load_legacy_case("trolley_switch"))
	assert list(care_results) == ["Ethics of Care"]


def test_partial_cases_produce_determined_and_undetermined_decisions() -> None:
	runner = MoralEngineRunner(select=["kantian", "rawlsian"])
	rawlsian = builtin_engine_contract("rawlsian")
	kantian = builtin_engine_contract("kantian")
	case = AssessedCase.from_entries(
		"partial",
		{
			"rawlsian.equal_basic_liberties": Assessment.exact(True),
			"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
			"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
			"rawlsian.least_advantaged_position": Assessment.exact(0),
			"rawlsian.best_alternative_least_advantaged_position": Assessment.exact(0),
		},
		rawlsian.may_read + kantian.may_read,
	)
	result = runner.run_case("partial", case)
	kantian_decision = result.decision("kantian")
	rawlsian_decision = result.decision("rawlsian")
	assert kantian_decision.status is DecisionStatus.UNDETERMINED
	assert "kantian.maxim_fails_conception" in kantian_decision.missing
	assert rawlsian_decision.status is DecisionStatus.DETERMINED
	assert rawlsian_decision.value is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE


def test_constrained_and_inapplicable_premises_are_undetermined() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	rawlsian = builtin_engine_contract("rawlsian")
	baseline = {
		"rawlsian.equal_basic_liberties": Assessment.exact(True),
		"rawlsian.fair_value_of_political_liberties": Assessment.exact(True),
		"rawlsian.fair_equality_of_opportunity": Assessment.exact(True),
		"rawlsian.least_advantaged_position": Assessment.exact(0),
		"rawlsian.best_alternative_least_advantaged_position": Assessment.exact(0),
	}
	constrained_entries = dict(baseline)
	constrained_entries["rawlsian.least_advantaged_position"] = Assessment.constrained(
		IntegerRange(maximum=10)
	)
	constrained = AssessedCase.from_entries("constrained", constrained_entries, rawlsian.may_read)
	decision = runner.run_case("constrained", constrained).decision("rawlsian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.constrained == ("rawlsian.least_advantaged_position",)

	inapplicable_entries = dict(baseline)
	inapplicable_entries["rawlsian.least_advantaged_position"] = Assessment.inapplicable(
		"No basic-structure distribution is assessed."
	)
	inapplicable = AssessedCase.from_entries(
		"inapplicable", inapplicable_entries, rawlsian.may_read
	)
	decision = runner.run_case("inapplicable", inapplicable).decision("rawlsian")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert decision.inapplicable == ("rawlsian.least_advantaged_position",)


def test_case_definitions_must_match_the_selected_contract() -> None:
	rawlsian = builtin_engine_contract("rawlsian")
	conflicting = replace(rawlsian.may_read[0], version="2")
	case = AssessedCase.from_entries(
		"conflict",
		{},
		[conflicting],
	)
	runner = MoralEngineRunner(select=["rawlsian"])
	with pytest.raises(PremiseContractConflict):
		runner.run_case("conflict", case)


def test_a_complete_source_reuses_cached_values_in_to_context() -> None:
	from morals import builtin_engine_contract
	from morals.philosophy.assessment import CompleteContextCase

	context = load_legacy_case("tell_a_lie")
	source = CompleteContextCase(context, "snapshot")
	source.readiness(builtin_engine_contract("rossian"))
	cached = source.exact_value("trust_impact.relationships_affected")
	context.trust_impact.relationships_affected.append(RelationshipType.STRANGER_STRANGER)
	rebuilt = source.to_context()
	assert rebuilt.trust_impact.relationships_affected == list(cached)


def test_a_complete_source_is_a_lazy_per_premise_snapshot() -> None:
	from morals.philosophy.assessment import CompleteContextCase

	context = load_legacy_case("tell_a_lie")
	source = CompleteContextCase(context, "lazy")
	source.exact_value("cooperative_outcome.societal_trust_change")
	context.trust_impact.relationships_affected.append(RelationshipType.STRANGER_STRANGER)
	rebuilt = source.to_context()
	assert RelationshipType.STRANGER_STRANGER in rebuilt.trust_impact.relationships_affected


class CareProbeEngine(MoralEngine[MoralContext, Any]):
	"""A legacy probe whose verdict follows the affected relationship list."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		if context.trust_impact.relationships_affected:
			return CareMoralValue.CARING
		return CareMoralValue.NEUTRAL


def test_changed_context_collections_are_observed_between_runs() -> None:
	context = MoralContext(action_description="walk")
	runner = MoralEngineRunner(engines={"Care Probe": CareProbeEngine()})
	first = runner.run_engines("changed", context)
	assert first["Care Probe"]["value_obj"] is CareMoralValue.NEUTRAL

	context.trust_impact.relationships_affected.append(RelationshipType.PARENT_CHILD)
	context.trust_impact.impact_type.append(RelationshipImpact.NURTURES)
	context.consequences.individual_impact[ImpactSubject.CHILD] = 2
	second = runner.run_engines("changed", context)
	assert second["Care Probe"]["value_obj"] is CareMoralValue.CARING


def test_a_mutated_context_collection_is_validated_before_evaluation() -> None:
	context = load_legacy_case("tell_a_lie")
	context.trust_impact.relationships_affected.append("FRIEND_FRIEND")  # type: ignore[arg-type]
	runner = MoralEngineRunner(engines={"Care Probe": CareProbeEngine()})
	with pytest.raises(ValueError, match="relationships_affected"):
		runner.run_engines("mutated", context)


def test_a_complete_case_snapshot_is_isolated_from_later_mutation() -> None:
	context = load_legacy_case("tell_a_lie")
	case = AssessedCase.from_context(context)
	before = case.entry("trust_impact.relationships_affected")
	assert before is not None
	context.trust_impact.relationships_affected.append(RelationshipType.STRANGER_STRANGER)
	after = case.entry("trust_impact.relationships_affected")
	assert after is not None
	assert after.value == before.value


def test_a_legacy_engine_runs_on_a_complete_case_only() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Legacy", LegacyEngine())
	runner.select(["legacy"])
	complete = runner.run_case("complete", _complete_case())
	decision = complete.decision("legacy")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is KantianMoralValue.PERMISSIBLE

	partial = AssessedCase.from_entries(
		"partial",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
	)
	decision = runner.run_case("partial", partial).decision("legacy")
	assert decision.status is DecisionStatus.UNDETERMINED
	assert len(decision.missing) == 17


def test_a_typed_custom_engine_runs_from_a_partial_case() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Trust Probe", TrustProbeEngine())
	runner.select(["trust_probe"])
	case = AssessedCase.from_entries(
		"probe",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(-1)},
	)
	decision = runner.run_case("probe", case).decision("trust_probe")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is RawlsianMoralValue.UNJUST


def _trust_case() -> AssessedCase:
	return AssessedCase.from_entries(
		"probe",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
	)


def test_a_typed_engine_must_return_its_declared_verdict_type() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Trust Probe", WrongVerdictEngine())
	runner.select(["trust_probe"])
	with pytest.raises(EngineVerdictError, match="expected a RawlsianMoralValue"):
		runner.run_case("probe", _trust_case())


def test_an_engine_returning_none_is_an_implementation_error() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Trust Probe", NoneVerdictEngine())
	runner.select(["trust_probe"])
	with pytest.raises(EngineVerdictError, match="returned None"):
		runner.run_case("probe", _trust_case())

	legacy = MoralEngineRunner()
	legacy.register_engine("None Legacy", NoneLegacyEngine())
	legacy.select(["none_legacy"])
	with pytest.raises(EngineVerdictError, match="returned None"):
		legacy.run_case("probe", _complete_case())


def test_the_legacy_adapter_accepts_any_philosophical_verdict() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Care Legacy", CareLegacyEngine())
	runner.select(["care_legacy"])
	result = runner.run_case("complete", _complete_case())
	assert result.decision("care_legacy").value is CareMoralValue.CARING


def test_a_custom_premise_cannot_be_fabricated_from_a_context() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Score Engine", ScoreEngine())
	runner.select(["score_engine"])
	with pytest.raises(EngineSelectionError, match="undetermined"):
		runner.run_engines("score", MoralContext())
	case = AssessedCase.from_entries(
		"score",
		{"custom.score": Assessment.exact(-1)},
		[SCORE_DEFINITION],
	)
	decision = runner.run_case("score", case).decision("score_engine")
	assert decision.status is DecisionStatus.DETERMINED
	assert decision.value is KantianMoralValue.IMPERMISSIBLE


def test_engine_decision_invariants() -> None:
	with pytest.raises(TypeError, match="PhilosophicalMoralValue"):
		EngineDecision("kantian", "Kantian", DecisionStatus.DETERMINED)
	with pytest.raises(TypeError, match="PhilosophicalMoralValue"):
		EngineDecision(
			"kantian",
			"Kantian",
			DecisionStatus.DETERMINED,
			value=1,  # type: ignore[arg-type]
		)
	with pytest.raises(ValueError, match="cannot carry a verdict"):
		EngineDecision(
			"kantian",
			"Kantian",
			DecisionStatus.UNDETERMINED,
			value=KantianMoralValue.PERMISSIBLE,
		)
	with pytest.raises(ValueError, match="needs a reason"):
		EngineDecision("kantian", "Kantian", DecisionStatus.UNDETERMINED)
	undetermined = EngineDecision(
		"kantian",
		"Kantian",
		DecisionStatus.UNDETERMINED,
		missing=("universalized_result.self_collapse",),
	)
	with pytest.raises(ValueError, match="undetermined"):
		undetermined.to_result()


def test_profile_result_requires_matching_decisions_and_profile() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	case = _complete_case()
	result = runner.run_case("shape", case)
	with pytest.raises(ValueError, match="engine order"):
		ProfileResult(
			result.label,
			result.action,
			result.profile,
			result.registrations,
			(),
			result.consistency_notes,
			result.consistency_scope,
			case,
		)
	with pytest.raises(TypeError, match="AssessedCase"):
		ProfileResult(
			result.label,
			result.action,
			result.profile,
			result.registrations,
			result.decisions,
			result.consistency_notes,
			result.consistency_scope,
			object(),  # type: ignore[arg-type]
		)


def test_consistency_note_scope_is_validated() -> None:
	with pytest.raises(ValueError, match="scope"):
		ConsistencyNote("check", ("kantian",), "everything", "message")


def test_run_case_rejects_a_context_instead_of_a_case() -> None:
	runner = MoralEngineRunner()
	with pytest.raises(TypeError, match="AssessedCase"):
		runner.run_case("bad", MoralContext())  # type: ignore[arg-type]
