# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Selected-profile determination over a common finite domain."""

from __future__ import annotations

import itertools
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from types import MappingProxyType
from typing import Tuple

import pytest

from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	ClaimStrength,
	Constraint,
	DeclaredDomain,
	FunctionClassifier,
	InvalidProfileInput,
	ProfileComponent,
	ProfileComponentStatus,
	ProfileEvidenceSource,
	ProfileReport,
	ProfileStatus,
	ProfileVectorWitness,
	ResourceBudget,
	Verdict,
	constant_classifier,
	profile_determination,
)


def _domain(**values: Tuple[object, ...]) -> DeclaredDomain:
	return DeclaredDomain(dict(values))


def _constraint(**values: Tuple[object, ...]) -> Constraint:
	return Constraint(dict(values))


def _component(
	engine_id: str,
	leaves: Tuple[str, ...],
	fn: Callable[[Mapping[str, object]], object],
) -> ProfileComponent:
	classifier = FunctionClassifier(engine_id, leaves, fn)
	return ProfileComponent(engine_id, leaves, classifier)


def _effective(leaf: str, constraint: Constraint, domain: DeclaredDomain) -> Tuple[object, ...]:
	return constraint.allowed.get(leaf, domain.values[leaf])


def _assert_evidence_replays(
	components: Sequence[ProfileComponent],
	report: ProfileReport,
) -> None:
	for retained in report.successful_witnesses:
		observed: list[Tuple[str, str]] = []
		for component in components:
			assert component.classifier is not None
			result = component.classifier.evaluate(retained.assignment)
			assert result.ok and result.value is not None
			observed.append((component.engine_id, result.value))
		assert tuple(observed) == retained.vector
	assert report.distinct_successful_vectors == tuple(
		witness.vector for witness in report.successful_witnesses
	)


def _oracle_status(
	components: Sequence[ProfileComponent],
	domain: DeclaredDomain,
	constraint: Constraint,
) -> ProfileStatus:
	"""Independent full common-domain enumeration for a small profile."""
	per_leaf = [_effective(leaf, constraint, domain) for leaf in domain.leaves]
	vectors: set[Tuple[Tuple[str, str], ...]] = set()
	saw_failure = False
	for combo in itertools.product(*per_leaf):
		assignment = MappingProxyType(dict(zip(domain.leaves, combo)))
		vector: list[Tuple[str, str]] = []
		failed = False
		for component in components:
			assert component.classifier is not None
			result = component.classifier.evaluate(assignment)
			if not result.ok:
				failed = True
				saw_failure = True
				break
			assert result.value is not None
			vector.append((component.engine_id, result.value))
		if not failed:
			vectors.add(tuple(vector))
	if not vectors:
		return ProfileStatus.NO_JOINT_SUCCESS
	if len(vectors) > 1:
		return ProfileStatus.NOT_DETERMINED
	if saw_failure:
		return ProfileStatus.DETERMINED_CONDITIONAL
	return ProfileStatus.DETERMINED


def test_unconditional_composition_determines_the_profile() -> None:
	domain = _domain(x=(0, 1, 2), y=(False, True))
	constraint = _constraint()
	components = (
		_component("a", ("x",), lambda assignment: "A"),
		_component("b", ("x", "y"), lambda assignment: "B"),
	)
	report = profile_determination(components, domain, constraint)
	assert report.status is ProfileStatus.DETERMINED
	assert report.successful_vector == (("a", "A"), ("b", "B"))
	assert report.distinct_successful_vectors == ((("a", "A"), ("b", "B")),)
	assert report.vectors_complete is True
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert report.failure_components == ()
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.common_domain is not None
	assert report.common_domain.leaves == ("x", "y")
	assert report.exhausted is False
	_assert_evidence_replays(components, report)


def test_two_joint_vectors_establish_non_determination() -> None:
	domain = _domain(x=(0, 1))
	constraint = _constraint()
	components = (
		_component("a", ("x",), lambda assignment: "A0" if assignment["x"] == 0 else "A1"),
		_component("b", ("x",), lambda assignment: "B0" if assignment["x"] == 0 else "B1"),
	)
	report = profile_determination(components, domain, constraint)
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert report.successful_vector is None
	assert len(report.distinct_successful_vectors) == 2
	assert report.vectors_complete is False
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.unsupported_components == {}
	assert report.inconsistent_components == {}
	_assert_evidence_replays(components, report)


def test_component_multiple_verdicts_with_one_joint_vector_is_conditional() -> None:
	domain = _domain(x=(0, 1))
	constraint = _constraint()
	components = (
		_component("a", ("x",), lambda assignment: "A0" if assignment["x"] == 0 else "A1"),
		_component(
			"b",
			("x",),
			lambda assignment: "B0" if assignment["x"] == 0 else Verdict.failure("no_b0"),
		),
	)
	report = profile_determination(components, domain, constraint)
	assert report.status is ProfileStatus.DETERMINED_CONDITIONAL
	assert report.successful_vector == (("a", "A0"), ("b", "B0"))
	assert report.joint_success_witness is not None
	assert report.failure_components == ("b",)
	assert report.vectors_complete is True
	assert report.evidence_source is ProfileEvidenceSource.COMPLETED_COMMON_DOMAIN
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	_assert_evidence_replays(components, report)


def test_unique_first_witnesses_can_miss_a_joint_assignment() -> None:
	domain = _domain(x=(0, 1, 2))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A" if assignment["x"] in (0, 2) else Verdict.failure("a_middle"),
		),
		_component(
			"b",
			("x",),
			lambda assignment: "B" if assignment["x"] in (1, 2) else Verdict.failure("b_zero"),
		),
	)
	report = profile_determination(components, domain, _constraint())
	assert report.status is ProfileStatus.DETERMINED_CONDITIONAL
	assert report.successful_vector == (("a", "A"), ("b", "B"))
	assert report.joint_success_witness is not None
	assert report.joint_success_witness["x"] == 2
	assert report.failure_components == ("a", "b")


def test_disjoint_component_successes_have_no_joint_success() -> None:
	domain = _domain(x=(0, 1))
	constraint = _constraint()
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else Verdict.failure("a_at_one"),
		),
		_component(
			"b",
			("x",),
			lambda assignment: "B1" if assignment["x"] == 1 else Verdict.failure("b_at_zero"),
		),
	)
	report = profile_determination(components, domain, constraint)
	assert report.status is ProfileStatus.NO_JOINT_SUCCESS
	assert report.distinct_successful_vectors == ()
	assert report.vectors_complete is True
	assert report.failure_components == ("a", "b")
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN


def test_zero_success_component_proves_no_joint_success_without_fallback() -> None:
	domain = _domain(x=(0, 1))
	constraint = _constraint()
	components = (
		_component("a", ("x",), lambda assignment: "A"),
		_component("b", ("x",), lambda assignment: Verdict.failure("never")),
	)
	report = profile_determination(components, domain, constraint)
	assert report.status is ProfileStatus.NO_JOINT_SUCCESS
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	# The complete zero-success component scan is the proof; no fallback product
	# needs to be charged.
	assert report.budget_usage.completions == 4


def test_zero_success_component_terminates_before_later_examinations() -> None:
	domain = _domain(x=(0, 1), y=(0, 1))
	components = (
		_component("a", ("x",), lambda assignment: Verdict.failure("never")),
		_component("b", ("x", "y"), lambda assignment: "B"),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_completions=2),
	)
	assert report.status is ProfileStatus.NO_JOINT_SUCCESS
	assert report.exhausted is False
	assert report.budget_usage.completions == 2
	assert report.budget_usage.evaluations == 2
	assert report.component_results[0].status is ProfileComponentStatus.SUPPORTED
	assert report.component_results[1].status is ProfileComponentStatus.NOT_EXAMINED


def test_zero_success_proof_is_sound_even_with_an_unsupported_component() -> None:
	domain = _domain(x=(0, 1), y=(False, True))
	components = (
		_component("a", ("x",), lambda assignment: Verdict.failure("never")),
		ProfileComponent(
			"b",
			("y",),
			classifier=None,
			unavailable_status=ProfileComponentStatus.UNSUPPORTED,
			unavailable_reason="no finite domain",
		),
	)
	report = profile_determination(components, domain, _constraint())
	assert report.status is ProfileStatus.NO_JOINT_SUCCESS
	assert report.unsupported_components == {"b": "no finite domain"}
	assert report.vectors_complete is True


def test_bounded_failed_witness_search_is_unknown_not_no_joint_success() -> None:
	domain = _domain(x=tuple(range(10)), y=tuple(range(10)))
	constraint = _constraint()
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else Verdict.failure("a"),
		),
		_component(
			"b",
			("x", "y"),
			lambda assignment: "B1" if assignment["x"] == 1 else Verdict.failure("b"),
		),
	)
	report = profile_determination(
		components,
		domain,
		constraint,
		budget=ResourceBudget(max_completions=150),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.claim_strength is None
	assert report.vectors_complete is False
	assert report.exhausted is False
	assert "not affordable" in report.note
	# Component scans paid 10 + 10 * 10, not the union product 10 * 10.
	assert report.budget_usage.completions == 110


def test_unknown_preserves_a_verified_joint_witness_before_an_unaffordable_fallback() -> None:
	domain = _domain(x=tuple(range(10)), y=tuple(range(10)))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else "A1",
		),
		_component(
			"b",
			("x", "y"),
			lambda assignment: "B0" if assignment["x"] == 0 else Verdict.failure("b"),
		),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_completions=150),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.joint_success_witness is not None
	assert report.joint_success_witness["x"] == 0
	assert len(report.distinct_successful_vectors) == 1
	assert report.vectors_complete is False


def test_interrupted_fallback_preserves_a_verified_vector_and_witness() -> None:
	domain = _domain(x=tuple(range(10)), y=tuple(range(10)))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else "A1",
		),
		_component(
			"b",
			("x", "y"),
			lambda assignment: "B0" if assignment["x"] == 1 else Verdict.failure("b"),
		),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_completions=300, max_evaluations=118),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.distinct_successful_vectors == ((("a", "A1"), ("b", "B0")),)
	assert report.joint_success_witness is not None
	assert report.joint_success_witness["x"] == 1
	assert report.vectors_complete is False
	assert report.evidence_source is ProfileEvidenceSource.BOUNDED_JOINT_SEARCH
	assert report.exhausted is True
	assert report.exhausted_reason == "evaluations"
	_assert_evidence_replays(components, report)


def test_unknown_partial_evidence_cannot_claim_completed_domain_evidence() -> None:
	domain = _domain(x=tuple(range(10)), y=tuple(range(10)))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else "A1",
		),
		_component(
			"b",
			("x", "y"),
			lambda assignment: "B0" if assignment["x"] == 0 else Verdict.failure("b"),
		),
	)
	valid = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_completions=150),
	)
	assert valid.status is ProfileStatus.UNKNOWN
	assert valid.evidence_source is ProfileEvidenceSource.BOUNDED_JOINT_SEARCH
	with pytest.raises(InvalidProfileInput, match="completed-domain"):
		replace(valid, evidence_source=ProfileEvidenceSource.COMPLETED_COMMON_DOMAIN)


def test_unique_fallback_stops_once_conditional_determination_is_decisive() -> None:
	domain = _domain(x=tuple(range(10)))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A" if assignment["x"] in (0, 2) else Verdict.failure("a"),
		),
		_component(
			"b",
			("x",),
			lambda assignment: "B" if assignment["x"] in (1, 2) else Verdict.failure("b"),
		),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_completions=30, max_evaluations=30),
	)
	assert report.status is ProfileStatus.DETERMINED_CONDITIONAL
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert report.exhausted is False
	assert report.budget_usage.completions == 30
	assert report.budget_usage.evaluations == 28
	assert report.successful_witnesses[0].assignment["x"] == 2
	_assert_evidence_replays(components, report)


def test_affordable_common_fallback_proves_no_joint_success() -> None:
	domain = _domain(x=tuple(range(10)), y=tuple(range(10)))
	constraint = _constraint()
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else Verdict.failure("a"),
		),
		_component(
			"b",
			("x", "y"),
			lambda assignment: "B1" if assignment["x"] == 1 else Verdict.failure("b"),
		),
	)
	report = profile_determination(
		components,
		domain,
		constraint,
		budget=ResourceBudget(max_completions=250),
	)
	assert report.status is ProfileStatus.NO_JOINT_SUCCESS
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.vectors_complete is True
	assert report.evidence_source is ProfileEvidenceSource.COMPLETED_COMMON_DOMAIN
	assert report.budget_usage.completions == 210


def test_empty_effective_common_domain_is_inconsistent() -> None:
	domain = _domain(x=(0, 1))
	constraint = _constraint(x=())
	component = _component("a", ("x",), lambda assignment: "A")
	report = profile_determination((component,), domain, constraint)
	assert report.status is ProfileStatus.INCONSISTENT
	assert report.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN
	assert report.component_results[0].status is ProfileComponentStatus.NOT_EXAMINED
	assert report.budget_usage.completions == 0


def test_empty_declared_common_domain_is_inconsistent() -> None:
	domain = _domain(x=())
	component = _component("a", ("x",), lambda assignment: "A")
	report = profile_determination((component,), domain, _constraint())
	assert report.status is ProfileStatus.INCONSISTENT
	assert report.common_domain is not None
	assert report.common_domain.values["x"] == ()


def test_missing_common_domain_for_supported_components_is_refused() -> None:
	component = _component("a", ("x",), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="common domain is required"):
		profile_determination((component,), None, None)


def test_duplicate_common_domain_values_are_refused() -> None:
	domain = _domain(x=(1, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="duplicate domain value"):
		profile_determination((component,), domain, _constraint())


def test_duplicate_common_constraint_values_are_refused() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="duplicate allowed value"):
		profile_determination((component,), domain, _constraint(x=(1, 1)))


def test_unavailable_only_leaves_still_validate_common_records() -> None:
	supported = _component("a", ("x",), lambda assignment: "A")
	unavailable = ProfileComponent(
		"b",
		("y",),
		classifier=None,
		unavailable_status=ProfileComponentStatus.UNSUPPORTED,
		unavailable_reason="no finite domain",
	)
	with pytest.raises(InvalidProfileInput, match="duplicate domain value"):
		profile_determination(
			(supported, unavailable),
			_domain(x=(0, 1), y=(1, 1)),
			_constraint(),
		)
	with pytest.raises(InvalidProfileInput, match="duplicate allowed value"):
		profile_determination(
			(supported, unavailable),
			_domain(x=(0, 1), y=(1, 2)),
			_constraint(y=(1, 1)),
		)
	with pytest.raises(InvalidProfileInput, match="outside the common domain"):
		profile_determination(
			(supported, unavailable),
			_domain(x=(0, 1), y=(1, 2)),
			_constraint(y=(3,)),
		)


def test_unavailable_component_requires_a_reason() -> None:
	with pytest.raises(InvalidProfileInput, match="needs a non-empty reason"):
		ProfileComponent(
			"a",
			("x",),
			classifier=None,
			unavailable_status=ProfileComponentStatus.UNSUPPORTED,
		)


def test_leaf_outside_the_common_domain_is_refused() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x", "y"), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="cover exactly"):
		profile_determination((component,), domain, _constraint())


def test_constraint_leaf_outside_the_common_domain_is_refused() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="outside the common domain"):
		profile_determination((component,), domain, _constraint(z=(0,)))


def test_shared_leaf_uses_canonical_bool_and_int_identity() -> None:
	domain = _domain(x=(True, 1))
	constraint = _constraint()

	def annotate(prefix: str) -> Callable[[Mapping[str, object]], object]:
		return lambda assignment: (
			f"{prefix}_bool" if type(assignment["x"]) is bool else f"{prefix}_int"
		)

	report = profile_determination(
		(
			_component("a", ("x",), annotate("A")),
			_component("b", ("x",), annotate("B")),
		),
		domain,
		constraint,
	)
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert len(report.distinct_successful_vectors) == 2


def test_shared_structured_values_preserve_order_and_multiplicity() -> None:
	domain = _domain(x=((1, 1), (1, 2)))
	components = (
		_component("a", ("x",), lambda assignment: str(assignment["x"])),
		_component("b", ("x",), lambda assignment: "B"),
	)
	report = profile_determination(components, domain, _constraint())
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert len(report.distinct_successful_vectors) == 2
	assert {vector[0][1] for vector in report.distinct_successful_vectors} == {
		"(1, 1)",
		"(1, 2)",
	}


def test_duplicate_engine_ids_and_shared_classifier_objects_are_refused() -> None:
	domain = _domain(x=(0, 1))
	classifier = FunctionClassifier("same", ("x",), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="unique engine IDs"):
		profile_determination(
			(
				ProfileComponent("a", ("x",), classifier),
				ProfileComponent("a", ("x",), classifier),
			),
			domain,
			_constraint(),
		)
	with pytest.raises(InvalidProfileInput, match="share classifier identities"):
		profile_determination(
			(
				ProfileComponent("a", ("x",), classifier),
				ProfileComponent("b", ("x",), classifier),
			),
			domain,
			_constraint(),
		)


def test_component_leaves_must_match_the_classifier() -> None:
	classifier = FunctionClassifier("a", ("x",), lambda assignment: "A")
	with pytest.raises(InvalidProfileInput, match="must equal"):
		ProfileComponent("a", ("y",), classifier)


def test_unavailable_components_distinguish_unsupported_and_inconsistent() -> None:
	domain = _domain(x=(0, 1), y=(False, True))
	component = _component("a", ("x",), lambda assignment: "A")
	unsupported = ProfileComponent(
		"b",
		("y",),
		classifier=None,
		unavailable_status=ProfileComponentStatus.UNSUPPORTED,
		unavailable_reason="no finite domain",
	)
	report = profile_determination((component, unsupported), domain, _constraint())
	assert report.status is ProfileStatus.UNKNOWN
	assert report.unsupported_components == {"b": "no finite domain"}
	assert report.inconsistent_components == {}
	assert report.component_results[1].status is ProfileComponentStatus.UNSUPPORTED

	inconsistent = ProfileComponent(
		"b",
		("y",),
		classifier=None,
		unavailable_status=ProfileComponentStatus.INCONSISTENT,
		unavailable_reason="empty assessment intersection",
	)
	inconsistent_report = profile_determination((component, inconsistent), domain, _constraint())
	assert inconsistent_report.status is ProfileStatus.INCONSISTENT
	assert inconsistent_report.inconsistent_components == {"b": "empty assessment intersection"}
	assert inconsistent_report.unsupported_components == {}
	assert inconsistent_report.component_results[1].status is ProfileComponentStatus.INCONSISTENT


def test_initial_validation_exhaustion_omits_unvalidated_common_records() -> None:
	nested = tuple(range(1000))
	domain = _domain(x=(nested, nested))
	component = _component("a", ("x",), lambda assignment: "A")
	report = profile_determination(
		(component,),
		domain,
		_constraint(),
		budget=ResourceBudget(
			max_completions=10,
			max_evaluations=10,
			max_validations=1,
		),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "validations"
	assert report.common_domain is None
	assert report.common_constraint is None
	assert report.component_results[0].engine_id == "a"
	assert report.component_results[0].leaves == ("x",)
	assert report.component_results[0].status is ProfileComponentStatus.NOT_EXAMINED
	assert "omitted" in report.note


def test_validation_exhaustion_returns_unknown_without_partial_projection_errors() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	report = profile_determination(
		(component,),
		domain,
		_constraint(),
		budget=ResourceBudget(
			max_completions=10,
			max_evaluations=10,
			max_validations=0,
		),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "validations"
	assert report.component_results[0].status is ProfileComponentStatus.NOT_EXAMINED


def test_unsupported_component_preserves_the_actual_exhaustion_reason() -> None:
	domain = _domain(x=(0, 1), y=(False, True))
	components = (
		_component("a", ("x",), lambda assignment: "A"),
		ProfileComponent(
			"b",
			("y",),
			classifier=None,
			unavailable_status=ProfileComponentStatus.UNSUPPORTED,
			unavailable_reason="no finite domain",
		),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(
			max_completions=10,
			max_evaluations=1,
			max_profile_evaluations=10,
		),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "evaluations"
	assert report.unsupported_components == {"b": "no finite domain"}


def test_component_scan_exhaustion_is_unknown_and_reports_no_claim() -> None:
	domain = _domain(x=(0, 1))
	components = (
		_component("a", ("x",), lambda assignment: "A"),
		_component("b", ("x",), lambda assignment: "B"),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(
			max_completions=10,
			max_evaluations=1,
			max_profile_evaluations=10,
		),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "evaluations"
	assert report.claim_strength is None
	assert report.component_results[0].status is ProfileComponentStatus.EXHAUSTED
	assert report.component_results[1].status is ProfileComponentStatus.NOT_EXAMINED


def test_profile_usage_is_cumulative_on_a_shared_ledger() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	ledger = BudgetLedger()
	ledger.charge(BudgetPool.EVALUATIONS, 5)
	report = profile_determination((component,), domain, _constraint(), ledger=ledger)
	assert report.status is ProfileStatus.DETERMINED
	assert report.budget_usage.evaluations == report.budget_usage.profile_evaluations + 5


def test_profile_evaluations_pool_is_charged_separately() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	report = profile_determination(
		(component,),
		domain,
		_constraint(),
		budget=ResourceBudget(
			max_completions=10,
			max_evaluations=10,
			max_profile_evaluations=1,
		),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "profile_evaluations"
	assert report.budget_usage.evaluations == 1
	assert report.budget_usage.profile_evaluations == 1


def test_candidates_cap_stops_witness_search_without_overclaiming() -> None:
	domain = _domain(x=(0, 1))
	components = (
		_component("a", ("x",), lambda assignment: "A0" if assignment["x"] == 0 else "A1"),
		_component("b", ("x",), lambda assignment: "B0" if assignment["x"] == 0 else "B1"),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_candidates=1),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "candidates"
	assert report.successful_vector is None
	assert report.distinct_successful_vectors == ((("a", "A0"), ("b", "B0")),)
	assert report.joint_success_witness is not None
	assert report.joint_success_witness["x"] == 0
	assert report.vectors_complete is False
	_assert_evidence_replays(components, report)


def test_zero_candidate_cap_stops_before_seed_construction() -> None:
	domain = _domain(x=(0, 1))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A0" if assignment["x"] == 0 else "A1",
		),
		_component("b", ("x",), lambda assignment: "B"),
	)
	report = profile_determination(
		components,
		domain,
		_constraint(),
		budget=ResourceBudget(max_candidates=0),
	)
	assert report.status is ProfileStatus.UNKNOWN
	assert report.exhausted is True
	assert report.exhausted_reason == "candidates"
	assert report.distinct_successful_vectors == ()
	assert report.joint_success_witness is None
	# Component scans were paid; no seeded candidate was constructed or evaluated.
	assert report.budget_usage.evaluations == 4


def test_hard_completion_cap_raises_before_partial_evaluation() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	with pytest.raises(BudgetExhausted) as raised:
		profile_determination(
			(component,),
			domain,
			_constraint(),
			budget=ResourceBudget(max_completions=1),
		)
	assert raised.value.hard is True
	assert raised.value.pool.value == "completions"


def test_empty_leaf_component_is_a_constant_profile() -> None:
	domain = DeclaredDomain({})
	classifier = FunctionClassifier("a", (), lambda assignment: "A")
	report = profile_determination(
		(ProfileComponent("a", (), classifier),),
		domain,
		Constraint({}),
	)
	assert report.status is ProfileStatus.DETERMINED
	assert report.successful_vector == (("a", "A"),)
	assert report.common_domain is not None
	assert report.common_domain.leaves == ()


def test_large_union_is_composed_without_union_product_enumeration() -> None:
	leaves = tuple(f"leaf_{index}" for index in range(16))
	domain = DeclaredDomain({leaf: (False, True) for leaf in leaves})
	components = []
	for index in range(8):
		pair = (leaves[index * 2], leaves[index * 2 + 1])
		classifier = constant_classifier(pair, f"V{index}", name=f"c{index}")
		components.append(ProfileComponent(f"c{index}", pair, classifier))
	report = profile_determination(
		tuple(components),
		domain,
		_constraint(),
		budget=ResourceBudget(max_completions=32),
	)
	assert domain.size() == 65_536
	assert report.status is ProfileStatus.DETERMINED
	assert report.vectors_complete is True
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert report.budget_usage.completions == 32
	assert report.budget_usage.evaluations == 32
	assert report.budget_usage.profile_evaluations == 32
	assert report.budget_usage.candidates == 0
	assert len(report.distinct_successful_vectors) == 1


def test_profile_matches_full_enumeration_on_small_domains() -> None:
	domain = _domain(x=(0, 1, 2), y=(False, True))
	constraint = _constraint()

	def a(assignment: Mapping[str, object]) -> object:
		value = assignment["x"]
		if value == 0:
			return "A0"
		if value == 1:
			return "A1"
		return Verdict.failure("a_at_two")

	def b(assignment: Mapping[str, object]) -> object:
		if assignment["y"] is True and assignment["x"] != 2:
			return "B_TRUE"
		if assignment["y"] is False and assignment["x"] == 0:
			return "B_ZERO"
		return Verdict.failure("b_other")

	def c(assignment: Mapping[str, object]) -> object:
		return "C_TRUE" if assignment["y"] else Verdict.failure("c_false")

	cases = [
		(_component("a", ("x",), a),),
		(_component("a", ("x",), a), _component("b", ("x", "y"), b)),
		(
			_component("a", ("x",), a),
			_component("b", ("x", "y"), b),
			_component("c", ("y",), c),
		),
		(
			_component("d", ("x",), lambda assignment: "D"),
			_component("e", ("y",), lambda assignment: "E"),
		),
		(
			_component("f", ("x",), lambda assignment: "F"),
			_component(
				"g",
				("x",),
				lambda assignment: "G" if assignment["x"] == 0 else Verdict.failure("g"),
			),
		),
		(
			_component(
				"h",
				("x",),
				lambda assignment: "H" if assignment["x"] == 0 else Verdict.failure("h"),
			),
			_component("i", ("x",), lambda assignment: Verdict.failure("i")),
		),
	]
	for components in cases:
		leaves: list[str] = []
		for component in components:
			for leaf in component.leaves:
				if leaf not in leaves:
					leaves.append(leaf)
		case_domain = _domain(**{leaf: domain.values[leaf] for leaf in leaves})
		report = profile_determination(components, case_domain, constraint)
		assert report.status is _oracle_status(components, case_domain, constraint)


def _determined_report() -> ProfileReport:
	return profile_determination(
		(_component("a", ("x",), lambda assignment: "A"),),
		_domain(x=(0, 1)),
		_constraint(),
	)


def test_report_rejects_status_inconsistent_evidence() -> None:
	valid = _determined_report()
	with pytest.raises(InvalidProfileInput, match="at least two distinct"):
		replace(
			valid,
			status=ProfileStatus.NOT_DETERMINED,
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		)


def test_broadening_the_common_domain_without_projections_is_refused() -> None:
	valid = _determined_report()
	with pytest.raises(InvalidProfileInput, match="projected domain"):
		replace(valid, common_domain=_domain(x=(0, 1, 2)))


def test_component_result_order_and_coverage_are_checked() -> None:
	components = (
		_component("a", ("x",), lambda assignment: "A"),
		_component("b", ("x",), lambda assignment: "B"),
	)
	valid = profile_determination(components, _domain(x=(0, 1)), _constraint())
	with pytest.raises(InvalidProfileInput, match="engine order"):
		replace(valid, component_results=tuple(reversed(valid.component_results)))
	with pytest.raises(InvalidProfileInput, match="engine order"):
		replace(valid, component_results=valid.component_results[:-1])


def test_failure_and_unavailable_metadata_must_match_component_results() -> None:
	valid = _determined_report()
	with pytest.raises(InvalidProfileInput, match="failure_components"):
		replace(valid, failure_components=("a",))
	with pytest.raises(InvalidProfileInput, match="unsupported_components"):
		replace(valid, unsupported_components={"a": "not supported"})


def test_component_projection_constraint_must_match_the_common_constraint() -> None:
	domain = _domain(x=(0, 1))
	component = _component("a", ("x",), lambda assignment: "A")
	valid = profile_determination((component,), domain, _constraint(x=(0,)))
	changed = replace(
		valid.component_results[0],
		projected_constraint=_constraint(x=(1,)),
	)
	with pytest.raises(InvalidProfileInput, match="projected constraint"):
		replace(valid, component_results=(changed,))


def test_evidence_vector_must_have_component_scan_support() -> None:
	valid = _determined_report()
	assigned = next(iter(valid.successful_witnesses)).assignment
	unsupported = ProfileVectorWitness((("a", "WRONG"),), assigned)
	with pytest.raises(InvalidProfileInput, match="no scan evidence"):
		replace(valid, successful_witnesses=(unsupported,))


def test_determined_profile_requires_the_complete_vector_set() -> None:
	valid = _determined_report()
	with pytest.raises(InvalidProfileInput, match="complete vector set"):
		replace(valid, vectors_complete=False)


def test_component_no_joint_proof_needs_a_zero_success_scan() -> None:
	domain = _domain(x=(0, 1, 2))
	components = (
		_component(
			"a",
			("x",),
			lambda assignment: "A" if assignment["x"] == 0 else Verdict.failure("a"),
		),
		_component(
			"b",
			("x",),
			lambda assignment: "B" if assignment["x"] == 1 else Verdict.failure("b"),
		),
	)
	valid = profile_determination(components, domain, _constraint())
	assert valid.status is ProfileStatus.NO_JOINT_SUCCESS
	assert valid.evidence_source is ProfileEvidenceSource.COMPLETED_COMMON_DOMAIN
	with pytest.raises(InvalidProfileInput, match="zero-success"):
		replace(valid, evidence_source=ProfileEvidenceSource.COMPONENT_COMPOSITION)


def test_evidence_must_lie_in_the_effective_common_domain() -> None:
	valid = _determined_report()
	outside = ProfileVectorWitness((("a", "A"),), {"x": 2})
	with pytest.raises(InvalidProfileInput, match="effective common domain"):
		replace(valid, successful_witnesses=(outside,))


def test_retained_witness_reproduces_its_ordered_vector() -> None:
	domain = _domain(x=(0, 1))
	components = (
		_component("a", ("x",), lambda assignment: "A0" if assignment["x"] == 0 else "A1"),
		_component("b", ("x",), lambda assignment: "B0" if assignment["x"] == 0 else "B1"),
	)
	report = profile_determination(components, domain, _constraint())
	assert report.status is ProfileStatus.NOT_DETERMINED
	assert report.evidence_source is ProfileEvidenceSource.COMPONENT_COMPOSITION
	assert len(report.successful_witnesses) == 2
	_assert_evidence_replays(components, report)
