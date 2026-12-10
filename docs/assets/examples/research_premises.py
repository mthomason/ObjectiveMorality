# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Probe declared premise dependencies and finite sufficiency evidence.

The declared read set comes from each canonical engine contract. The finite
claims below are exact only over the explicit domain this script declares.
An empty keyed document leaves every engine undetermined because the
canonical profile substitutes no defaults.
"""

from typing import Any

from morals import (
	BooleanType,
	EngineSufficiency,
	EnumType,
	FiniteDomainDeclaration,
	IntegerType,
	MoralEngineRunner,
	analyze_sufficiency,
	build_evaluation_report,
	builtin_engine_contract,
	parse_case_document,
)

PROBED_ENGINES = ("kantian", "rawlsian", "stoic")


def declaration_for(engine_id: str) -> FiniteDomainDeclaration:
	"""Return one explicit finite domain covering a contract's scalar leaves."""
	contract = builtin_engine_contract(engine_id)
	values: dict[str, tuple[object, ...]] = {}
	for binding in contract.bindings:
		definition = binding.definition
		value_type = definition.value_type
		if isinstance(value_type, BooleanType):
			values[definition.key] = (False, True)
		elif isinstance(value_type, EnumType):
			values[definition.key] = tuple(value_type.enum_type)
		elif isinstance(value_type, IntegerType):
			values[definition.key] = (0, 1, 2)
	return FiniteDomainDeclaration(
		values,
		note=f"explicit finite example domain for {engine_id}",
	)


def empty_case_document(engine_id: str) -> dict[str, Any]:
	"""Return a keyed document with no assessed premises."""
	return {
		"format": "objective-morality-case",
		"version": "1",
		"label": f"{engine_id}_empty",
		"action": "An unspecified action is assessed over a declared finite domain.",
		"premises": {},
	}


def analyze_empty(engine_id: str) -> EngineSufficiency:
	"""Analyze an empty document over one engine's explicit finite domain."""
	runner = MoralEngineRunner(select=[engine_id])
	loaded = parse_case_document(empty_case_document(engine_id), runner.profile)
	result = analyze_sufficiency(
		loaded.action,
		loaded.case,
		engine_ids=(engine_id,),
		declarations={engine_id: declaration_for(engine_id)},
		include_reasons=True,
	)
	return result.engines[0]


def main() -> None:
	"""Print declared dependencies, finite evidence, and the no-default result."""
	print("Declared premise dependencies (canonical engine contracts):")
	for engine_id in PROBED_ENGINES:
		keys = [binding.definition.key for binding in builtin_engine_contract(engine_id).bindings]
		print(f"  {engine_id}: {', '.join(keys)}")

	print()
	print("Empty case over an explicit finite domain:")
	for engine_id in PROBED_ENGINES:
		record = analyze_empty(engine_id)
		scan = record.scan
		relevance = record.relevance
		assert scan is not None
		assert relevance is not None
		print(f"  {engine_id}:")
		print("    status:", record.finite_analysis.status.value)
		print("    completions:", scan.total_completions)
		print("    determination:", scan.determination.value)
		print("    witnessed verdicts:", ", ".join(sorted(scan.witnessed)))
		relevant = sum(
			1
			for leaf_result in relevance.per_leaf.values()
			if leaf_result.status.value == "relevant"
		)
		print("    relevant leaves:", relevant)

	print()
	print("Partial Kantian case (maxim fails conception) with reasons:")
	runner = MoralEngineRunner(select=["kantian"])
	document = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "partial_kantian",
		"action": "A person makes a false promise.",
		"premises": {"kantian.maxim_fails_conception": {"value": True}},
	}
	loaded = parse_case_document(document, runner.profile)
	result = analyze_sufficiency(
		loaded.action,
		loaded.case,
		engine_ids=("kantian",),
		declarations={"kantian": declaration_for("kantian")},
		include_reasons=True,
	)
	record = result.engines[0]
	assert record.scan is not None
	print("  determination:", record.scan.determination.value)
	print("  reason target:", record.reason_target)
	for family in record.reasons:
		print(f"  {family.establishment.value}: {len(family.reasons)} reason(s)")
		for reason in family.reasons:
			print("    constraint:", ", ".join(reason.constraint.leaves))
			print("    hypothetical:", ", ".join(reason.hypothetical_leaves) or "(none)")

	print()
	runner = MoralEngineRunner()
	empty_document: dict[str, Any] = {
		"format": "objective-morality-case",
		"version": "1",
		"label": "empty_case",
		"action": "No premise is supplied.",
		"premises": {},
	}
	loaded = parse_case_document(empty_document, runner.profile)
	report = build_evaluation_report(runner.run_case(loaded.action, loaded.case))
	print("Empty document under the canonical profile:")
	print("  determined:", report.summary.determined)
	print("  undetermined:", report.summary.undetermined)
	print("Scope: a declared read set is not a sufficiency proof.")


if __name__ == "__main__":
	main()
