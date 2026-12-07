# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run selected-profile comparison, sweep, and batch analyses."""

from morals import (
	build_batch_document,
	build_comparison_document,
	build_sweep_document,
	load_bundled_case,
)


def main() -> None:
	"""Print concise results from each selected research adapter."""
	left = load_bundled_case("trolley_switch")
	right = load_bundled_case("trolley_fat_man")

	comparison = build_comparison_document(
		"trolley_switch", left, "trolley_fat_man", right, ["kantian", "rawlsian"]
	)
	print("Comparison schema:", comparison["schema_version"])
	print("Comparison profile:", ", ".join(comparison["profile"]["engine_ids"]))
	print("Verdicts changed:", comparison["summary"]["value_changed"])

	sweep = build_sweep_document(
		"trolley_switch",
		left,
		"consequences.net_utility",
		[-5, 0, 5],
		["utilitarian"],
	)
	print("Sweep schema:", sweep["schema_version"])
	print("Sweep points:", len(sweep["points"]))
	print("Sweep transitions:", sweep["summary"]["value_transitions"])

	batch = build_batch_document(
		[
			{"label": "trolley_switch", "source": "trolley_switch", "context": left},
			{"label": "trolley_fat_man", "source": "trolley_fat_man", "context": right},
		],
		["kantian"],
	)
	print("Batch schema:", batch["schema_version"])
	print("Batch evaluated:", batch["summary"]["evaluated"])
	print("Batch single engine:", batch["summary"]["single_engine"])
	print(
		"Cross-tradition agreement applicable:",
		batch["summary"]["cross_tradition_agreement_applicable"],
	)


if __name__ == "__main__":
	main()
