# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Probe corrected canonical engines through keyed case documents.

The probes cover the relational Ethics of Care rule, the institutional
Rawlsian rule, the canonical Contractualist rule, and the Nietzschean
diagnostic. A final empty document shows that the canonical profile supplies
no defaults: every engine is undetermined.
"""

from typing import Any

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	load_bundled_document_case,
	parse_case_document,
)


def care_verdict(
	runner: MoralEngineRunner,
	impact_type: list[str],
	individual_impact: dict[str, int],
) -> str:
	"""Evaluate one parent-child care case and return its verdict name."""
	document: dict[str, Any] = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "care_probe",
		"action": "A parent acts toward a child.",
		"premises": {
			"trust_impact.relationships_affected": {"value": ["PARENT_CHILD"]},
			"trust_impact.impact_type": {"value": impact_type},
			"consequences.individual_impact": {"value": individual_impact},
		},
	}
	loaded = parse_case_document(document, runner.profile)
	decision = runner.run_case(loaded.action, loaded.case).decision("ethics_of_care")
	if decision.value is None:
		return decision.status.value
	return decision.value.name


def rawlsian_verdict(
	runner: MoralEngineRunner,
	least_advantaged: int,
	best_alternative: int,
) -> str:
	"""Evaluate one basic-structure case and return its verdict name."""
	document: dict[str, Any] = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "institution_probe",
		"action": "A basic institution distributes primary goods.",
		"premises": {
			"rawlsian.equal_basic_liberties": {"value": True},
			"rawlsian.fair_value_of_political_liberties": {"value": True},
			"rawlsian.fair_equality_of_opportunity": {"value": True},
			"rawlsian.least_advantaged_position": {"value": least_advantaged},
			"rawlsian.best_alternative_least_advantaged_position": {"value": best_alternative},
		},
	}
	loaded = parse_case_document(document, runner.profile)
	decision = runner.run_case(loaded.action, loaded.case).decision("rawlsian")
	if decision.value is None:
		return decision.status.value
	return decision.value.name


def nietzschean_verdict(
	runner: MoralEngineRunner,
	premises: dict[str, Any],
) -> str:
	"""Evaluate one assessed valuation and return its verdict name."""
	document: dict[str, Any] = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "valuation_probe",
		"action": "A valuation is assessed through its indicators.",
		"premises": premises,
	}
	loaded = parse_case_document(document, runner.profile)
	decision = runner.run_case(loaded.action, loaded.case).decision("nietzschean")
	if decision.value is None:
		return decision.status.value
	return decision.value.name


def print_identity() -> None:
	"""Print the package version and engine revision under test."""
	runner = MoralEngineRunner(select=["ethics_of_care"])
	loaded = load_bundled_document_case("trolley_incomplete")
	report = build_evaluation_report(runner.run_case(loaded.action, loaded.case))
	print("Engine version:", report.engine_version)
	print("Engine revision:", report.engine_revision)


def print_care_probes() -> None:
	"""Print the particular-impact probes."""
	runner = MoralEngineRunner(select=["ethics_of_care"])
	print("Ethics of Care: particular impact on the cared-for child:")
	print("  child served:", care_verdict(runner, ["NURTURES"], {"CHILD": 2}))
	print("  child harmed:", care_verdict(runner, ["WEAKENS"], {"CHILD": -2}))
	print("  no impact entry:", care_verdict(runner, [], {}))
	print("  recorded zero impact:", care_verdict(runner, [], {"CHILD": 0}))


def print_rawlsian_and_contractualist() -> None:
	"""Print the institutional Rawlsian and canonical Contractualist probes."""
	rawlsian = MoralEngineRunner(select=["rawlsian"])
	print("Rawlsian: institutional basic-structure probes:")
	print("  just institution:", rawlsian_verdict(rawlsian, 10, 8))
	print("  difference-principle violation:", rawlsian_verdict(rawlsian, 5, 8))

	scope = load_bundled_document_case("rawlsian_out_of_scope")
	scope_report = build_evaluation_report(rawlsian.run_case(scope.action, scope.case))
	scope_engine = scope_report.engines[0]
	print("  outside the basic structure:", scope_engine.status.value)

	contractualist = MoralEngineRunner(select=["contractualist"])
	agreement = load_bundled_document_case("contractualist_coerced_agreement")
	agreement_report = build_evaluation_report(
		contractualist.run_case(agreement.action, agreement.case)
	)
	agreement_engine = agreement_report.engines[0]
	agreement_label = (
		"not a verdict" if agreement_engine.verdict is None else agreement_engine.verdict.label
	)
	print("Contractualist coerced agreement:", agreement_label)


def print_nietzschean_probes() -> None:
	"""Print one noble, one slave, and one unassessed valuation."""
	runner = MoralEngineRunner(select=["nietzschean"])
	noble = {
		"nietzschean.self_reverence": {"value": "PRESENT"},
		"nietzschean.creative_overflow": {"value": "PRESENT"},
		"nietzschean.ressentiment": {"value": "ABSENT"},
		"nietzschean.herd_conformity": {"value": "ABSENT"},
		"nietzschean.life_denial": {"value": "ABSENT"},
		"nietzschean.rank_order": {"value": "AFFIRMS_RANK"},
		"nietzschean.appropriation": {"value": "ABSENT"},
	}
	slave = {
		"nietzschean.self_reverence": {"value": "ABSENT"},
		"nietzschean.creative_overflow": {"value": "ABSENT"},
		"nietzschean.ressentiment": {"value": "PRESENT"},
		"nietzschean.herd_conformity": {"value": "PRESENT"},
		"nietzschean.life_denial": {"value": "PRESENT"},
		"nietzschean.rank_order": {"value": "DENIES_RANK"},
		"nietzschean.appropriation": {"value": "PRESENT"},
	}
	print("Nietzschean diagnostic probes:")
	print("  noble indicators:", nietzschean_verdict(runner, noble))
	print("  slave indicators:", nietzschean_verdict(runner, slave))
	print("  unassessed indicators:", nietzschean_verdict(runner, {}))


def print_profile_unknowns() -> None:
	"""Show that an incomplete or empty document leaves engines undetermined."""
	runner = MoralEngineRunner()
	incomplete = load_bundled_document_case("trolley_incomplete")
	incomplete_report = build_evaluation_report(runner.run_case(incomplete.action, incomplete.case))
	determined = [
		engine.display_name for engine in incomplete_report.engines if engine.verdict is not None
	]
	print("Full canonical profile on trolley_incomplete:")
	print("  determined:", ", ".join(determined) or "(none)")
	print("  undetermined:", incomplete_report.summary.undetermined)

	empty_document: dict[str, Any] = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "empty_case",
		"action": "No premise is supplied.",
		"premises": {},
	}
	empty = parse_case_document(empty_document, runner.profile)
	empty_report = build_evaluation_report(runner.run_case(empty.action, empty.case))
	print("Empty document:")
	print("  determined:", empty_report.summary.determined)
	print("  undetermined:", empty_report.summary.undetermined)


def main() -> None:
	"""Print the canonical engine probes."""
	print_identity()
	print()
	print_care_probes()
	print()
	print_rawlsian_and_contractualist()
	print()
	print_nietzschean_probes()
	print()
	print_profile_unknowns()
	print()
	print("Scope: an undetermined engine is not a neutral verdict.")


if __name__ == "__main__":
	main()
