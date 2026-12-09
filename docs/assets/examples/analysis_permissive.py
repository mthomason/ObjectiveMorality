# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Show permissive sets through the Python API.

Permissive-set computation is a Python API capability in 0.7.0; the CLI does
not expose a ``--permissive`` option. A permissive set records which values of
one leaf can be removed while preserving the target verdict over the finite
declared domain. Maximality is reported only when the examination completed.
"""

from morals import AssessedCase, Assessment, analyze_sufficiency


def main() -> None:
	"""Print one single-leaf permissive-set result."""
	leaf = "universalized_result.self_collapse"
	case = AssessedCase.from_entries(
		"permissive_action",
		{leaf: Assessment.exact(True)},
	)
	result = analyze_sufficiency(
		"permissive action",
		case,
		engine_ids=("kantian",),
		permissive_leaves=(leaf,),
	)
	record = result.engines[0]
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
		"Scope: permissive sets are Python-API-only in 0.7.0 and cover the finite "
		"declared domain; maximality is claimed only when complete."
	)


if __name__ == "__main__":
	main()
