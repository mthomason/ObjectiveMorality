# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Reproduce the premise-dependency and sufficiency observations.

Run from a checkout, or with the package installed::

    python3 research_premises.py

The printed transcript backs the premise-sufficiency research page. It lists
the context fields each engine reads (by static analysis of the installed
engine source) and computes, for the three simplest engines, which partial
premise assignments determine the verdict.

The results are about *computational* sufficiency under the implemented rules.
They do not establish that a premise set is sufficient for a defensible
judgment under the underlying ethical tradition.
"""

import ast
from itertools import combinations, product
from pathlib import Path
from typing import Callable, Optional

import morals
from morals import (
	ContractualistEngine,
	CooperativeOutcome,
	KantianEngine,
	MoralContext,
	MoralEngineRunner,
	RawlsianEngine,
	TrustImpact,
	UniversalizedResult,
	build_result_document,
)

PACKAGE = Path(morals.__file__).resolve().parent
MODULES = {
	"Kantian": "philosophy/traditions/kantian.py",
	"Utilitarian": "philosophy/traditions/utilitarian.py",
	"Aristotelian": "philosophy/traditions/aristotelian.py",
	"Contractualist": "philosophy/traditions/contractualist.py",
	"Rossian": "philosophy/traditions/rossian.py",
	"Nietzschean": "philosophy/traditions/nietzschean.py",
	"Ethics of Care": "philosophy/traditions/ethics_of_care.py",
	"Rawlsian": "philosophy/traditions/rawlsian.py",
}


def context_chains(relative_path: str) -> list[str]:
	"""Return every ``context.<attr>...`` chain the module's AST mentions."""
	tree = ast.parse((PACKAGE / relative_path).read_text(encoding="utf-8"))
	chains: set[str] = set()
	for node in ast.walk(tree):
		if not isinstance(node, ast.Attribute):
			continue
		parts: list[str] = []
		current: ast.expr = node
		while isinstance(current, ast.Attribute):
			parts.append(current.attr)
			current = current.value
		if isinstance(current, ast.Name) and current.id == "context":
			chains.add(".".join(reversed(parts)))
	return sorted(chains)


# --- three simplest engines, expressed over short leaf names ---


def as_int(value: object) -> int:
	"""Narrow an unknown premise value to an integer, for mypy and for clarity."""
	assert isinstance(value, int)
	return value


def run_kantian(values: dict[str, object]) -> str:
	context = MoralContext(
		universalized_result=UniversalizedResult(
			self_collapse=bool(values["self_collapse"]),
			contradiction_in_will=bool(values["contradiction_in_will"]),
		)
	)
	return KantianEngine().evaluate("probe", context).name


def run_rawlsian(values: dict[str, object]) -> str:
	context = MoralContext(
		cooperative_outcome=CooperativeOutcome(
			stable=True,
			societal_trust_change=as_int(values["trust"]),
		)
	)
	return RawlsianEngine().evaluate("probe", context).name


def run_contractualist(values: dict[str, object]) -> str:
	context = MoralContext(
		cooperative_outcome=CooperativeOutcome(
			stable=True,
			societal_trust_change=as_int(values["trust"]),
		),
		trust_impact=TrustImpact(breach=bool(values["breach"])),
	)
	return ContractualistEngine().evaluate("probe", context).name


Domain = tuple[object, ...]
ENGINES: dict[str, tuple[Callable[[dict[str, object]], str], dict[str, Domain]]] = {
	"Kantian": (
		run_kantian,
		{"self_collapse": (False, True), "contradiction_in_will": (False, True)},
	),
	"Rawlsian": (run_rawlsian, {"trust": tuple(range(-2, 3))}),
	"Contractualist": (
		run_contractualist,
		{"breach": (False, True), "trust": tuple(range(-2, 3))},
	),
}


def completions(
	constraint: dict[str, Domain], leaves: dict[str, Domain]
) -> list[dict[str, object]]:
	"""Return every total assignment consistent with the partial constraint."""
	keys = list(leaves)
	result: list[dict[str, object]] = []
	for values in product(*(constraint.get(key, leaves[key]) for key in keys)):
		result.append(dict(zip(keys, values)))
	return result


def outcomes(
	run: Callable[[dict[str, object]], str],
	constraint: dict[str, Domain],
	leaves: dict[str, Domain],
) -> set[str]:
	"""Return the set of verdicts reachable under the constraint."""
	return {run(full) for full in completions(constraint, leaves)}


def is_sufficient(
	run: Callable[[dict[str, object]], str],
	constraint: dict[str, Domain],
	leaves: dict[str, Domain],
) -> tuple[bool, Optional[str]]:
	"""A constraint is sufficient when every completion yields one verdict."""
	reached = outcomes(run, constraint, leaves)
	if len(reached) == 1:
		return True, next(iter(reached))
	return False, None


def proper_subsets(keys: tuple[str, ...]) -> list[tuple[str, ...]]:
	"""Return every proper subset of the keys, including the empty set."""
	return [subset for size in range(len(keys)) for subset in combinations(keys, size)]


def minimal_point_sets(engine: str) -> list[tuple[dict[str, object], str]]:
	"""Return the inclusion-minimal sufficient point-assignments."""
	run, leaves = ENGINES[engine]
	found: list[tuple[dict[str, object], str]] = []
	for size in range(1, len(leaves) + 1):
		for keys in combinations(leaves, size):
			for values in product(*(leaves[key] for key in keys)):
				constraint: dict[str, Domain] = {key: (value,) for key, value in zip(keys, values)}
				ok, verdict = is_sufficient(run, constraint, leaves)
				if not ok:
					continue
				smaller = [
					{key: constraint[key] for key in subset} for subset in proper_subsets(keys)
				]
				if any(is_sufficient(run, subset, leaves)[0] for subset in smaller):
					continue
				assert verdict is not None
				found.append(({key: value[0] for key, value in constraint.items()}, verdict))
	return found


def maximal_value_sets(engine: str, leaf: str) -> list[tuple[Domain, str]]:
	"""Return the maximally permissive value-sets of one leaf that still determine the verdict."""
	run, leaves = ENGINES[engine]
	domain = leaves[leaf]
	sufficient: list[tuple[Domain, str]] = []
	for size in range(1, len(domain) + 1):
		for subset in combinations(domain, size):
			ok, verdict = is_sufficient(run, {leaf: subset}, leaves)
			if ok and verdict is not None:
				sufficient.append((subset, verdict))
	return [
		(subset, verdict)
		for subset, verdict in sufficient
		if not any(
			set(subset) < set(other) and other_verdict == verdict
			for other, other_verdict in sufficient
		)
	]


def decision_depth(
	run: Callable[[dict[str, object]], str],
	constraint: dict[str, Domain],
	leaves: dict[str, Domain],
) -> int:
	"""Return the minimax number of further assessments needed to determine the verdict."""
	if is_sufficient(run, constraint, leaves)[0]:
		return 0
	unassigned = [key for key in leaves if key not in constraint]
	best = len(leaves) + 1
	for leaf in unassigned:
		worst = 0
		for value in leaves[leaf]:
			worst = max(worst, 1 + decision_depth(run, {**constraint, leaf: (value,)}, leaves))
		best = min(best, worst)
	return best


def print_runner_subset_limitation() -> None:
	"""Show that a custom engine subset currently fails the consistency checks."""
	runner = MoralEngineRunner({"Kantian": KantianEngine()})
	try:
		runner.run_engines("probe", MoralContext())
	except KeyError as error:
		print("A one-engine runner raises KeyError:", error)
	else:
		print("A one-engine runner completed without error.")


def print_identity() -> None:
	"""Print the package version and engine revision under test."""
	runner = MoralEngineRunner()
	results = runner.run_engines("probe", MoralContext())
	document = build_result_document("probe", MoralContext(), results, runner.consistency_log)
	print("Engine version:", document["engine"]["version"])
	print("Engine revision:", document["engine"]["revision"])


def main() -> None:
	"""Print the dependency table, the sufficiency results, and default verdicts."""
	print_identity()
	print()
	print("Context chains each engine reads (static AST analysis):")
	for name, module in MODULES.items():
		print(f"  {name:16} {context_chains(module)}")
	print()
	print("Inclusion-minimal sufficient point-assignments:")
	for engine in ENGINES:
		print(f"  {engine}:")
		for partial, verdict in minimal_point_sets(engine):
			print(f"    {partial} => {verdict}")
	print()
	print("Rawlsian: the maximally permissive value-sets that still determine the verdict:")
	for subset, verdict in maximal_value_sets("Rawlsian", "trust"):
		print(f"    trust in {subset} => {verdict}")
	print()
	print("Adaptive worst-case number of additional assessments from no premises:")
	for engine, (run, leaves) in ENGINES.items():
		print(f"  {engine:16} {decision_depth(run, {}, leaves)}")
	print()
	print("Default context: every premise is defaulted, none is 'unknown':")
	runner = MoralEngineRunner()
	for name, result in runner.run_engines("default", MoralContext()).items():
		print(f"  {name:16} {result['value_str']}")
	print()
	print("Engine-subset limitation (MoralEngineRunner):")
	print_runner_subset_limitation()


if __name__ == "__main__":
	main()
