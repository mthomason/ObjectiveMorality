# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Show a permissive-set result through the Python API.

A permissive set records which verdicts remain possible while one leaf's
value varies over the declared finite domain. Maximality is reported only
when the examination completed. The CLI has no permissive-set option.
"""

from typing import Any

from morals import (
	FiniteDomainDeclaration,
	KantianMotive,
	MoralEngineRunner,
	analyze_sufficiency,
	parse_case_document,
)

LEAF = "kantian.maxim_fails_conception"

DOCUMENT: dict[str, Any] = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "permissive_action",
	"action": "A person makes a promise they can keep.",
	"premises": {LEAF: {"value": True}},
}

DECLARATION = FiniteDomainDeclaration(
	{
		"kantian.maxim_fails_conception": (False, True),
		"kantian.maxim_fails_will": (False, True),
		"kantian.omission_fails_conception": (False, True),
		"kantian.humanity_used_merely_as_means": (False, True),
		"kantian.humanity_end_adopted": (False, True),
		"kantian.motive": (
			KantianMotive.DUTY,
			KantianMotive.INCLINATION,
			KantianMotive.SELF_INTEREST,
		),
	},
	note="explicit finite example domain",
)


def main() -> None:
	"""Print one single-leaf permissive-set result."""
	runner = MoralEngineRunner(select=["kantian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = analyze_sufficiency(
		loaded.action,
		loaded.case,
		engine_ids=("kantian",),
		declarations={"kantian": DECLARATION},
		permissive_leaves=(LEAF,),
	)
	record = result.engines[0]
	assert record.finite_analysis.status.value == "supported"
	assert len(record.permissive) == 1
	permissive = record.permissive[0]

	print("Leaf:", permissive.leaf)
	print("Complete:", permissive.complete)
	print("Claim strength:", permissive.claim_strength.value)
	print("Unconditional verdicts:", sorted(permissive.unconditional))
	print("Conditional-only verdicts:", sorted(permissive.conditional_only))
	print("Failure-only verdicts:", sorted(permissive.failure_only))
	print("Maximal unconditional verdicts:", sorted(permissive.maximal_unconditional))
	print("Maximal conditional verdicts:", sorted(permissive.maximal_conditional))
	print(
		"Scope: permissive sets cover the finite declared domain; maximality "
		"is claimed only when the examination completed."
	)


if __name__ == "__main__":
	main()
