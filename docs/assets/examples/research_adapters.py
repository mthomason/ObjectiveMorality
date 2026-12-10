# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run keyed comparison, sweep, and batch analyses.

All three adapters evaluate through ``MoralEngineRunner.run_case`` and keep
each engine's determined verdict or undetermined status. A batch aggregates
only cases that share one declared profile and one action.
"""

import copy

from morals import (
	MoralEngineRunner,
	build_keyed_batch_document,
	build_keyed_comparison_document,
	build_keyed_sweep_document,
	case_document_from_input,
	load_bundled_document_case,
	normalize_keyed_case,
	parse_case_document,
)

CASE_NAME = "contractualist_coerced_agreement"
SWEPT_KEY = "contractualist.unforced"


def main() -> None:
	"""Print concise results from each keyed research adapter."""
	runner = MoralEngineRunner(select=["contractualist"])
	left = load_bundled_document_case(CASE_NAME)

	document = case_document_from_input(normalize_keyed_case(left))
	changed = copy.deepcopy(document)
	changed["label"] = "contractualist_unforced_agreement"
	changed["premises"][SWEPT_KEY] = {"value": True}
	right = parse_case_document(changed, runner.profile)

	comparison = build_keyed_comparison_document(left, right, runner)
	print("Comparison schema:", comparison["schema_version"])
	print("Document family:", comparison["document"])
	print(
		"Selected engines:",
		", ".join(comparison["comparison_group"]["selected_engine_ids"]),
	)
	print("Premise differences:", len(comparison["premise_diff"]))
	print("Verdicts changed:", comparison["summary"]["value_changed"])

	sweep = build_keyed_sweep_document(left, SWEPT_KEY, [False, True], runner)
	print("Sweep schema:", sweep["schema_version"])
	print("Sweep points:", len(sweep["points"]))
	print("Sweep transitions:", sweep["summary"]["value_transitions"])
	transition = sweep["transitions"][0]
	print(
		"Sweep transition:",
		transition["from_verdict"],
		"->",
		transition["to_verdict"],
	)

	batch = build_keyed_batch_document(
		[left, right],
		runner,
		sources=["coerced", "unforced"],
	)
	print("Batch schema:", batch["schema_version"])
	print("Batch evaluated:", batch["summary"]["evaluated"])
	print("Batch groups:", batch["summary"]["groups"])
	print("Batch determined:", batch["summary"]["determined"])


if __name__ == "__main__":
	main()
