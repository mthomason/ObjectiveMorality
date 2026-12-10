# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Keep established constraint reasons separate from hypothetical completions.

The case supplies an exact universalization premise and constrains the
motive to two values. The established reason uses only supplied values; a
compatible completion chooses one motive inside the constraint and is
labelled hypothetical.
"""

from typing import Any

from morals import (
	FiniteDomainDeclaration,
	KantianMotive,
	MoralEngineRunner,
	analyze_sufficiency,
	parse_case_document,
)

DOCUMENT: dict[str, Any] = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "reasons",
	"action": "A person makes a false promise.",
	"premises": {
		"kantian.maxim_fails_conception": {"value": True},
		"kantian.motive": {
			"constraint": {
				"kind": "value_set",
				"values": ["DUTY", "INCLINATION"],
			}
		},
	},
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
	"""Print both reason families and their assessment scope."""
	runner = MoralEngineRunner(select=["kantian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = analyze_sufficiency(
		loaded.action,
		loaded.case,
		engine_ids=("kantian",),
		declarations={"kantian": DECLARATION},
		include_reasons=True,
	)
	record = result.engines[0]

	print("Reason target:", record.reason_target)
	for family in record.reasons:
		print("Family:", family.establishment.value)
		print("  Scope:", family.scope.value)
		print("  Complete:", family.complete)
		for reason in family.reasons:
			constraint = ", ".join(reason.constraint.leaves)
			hypothetical = ", ".join(reason.hypothetical_leaves) or "(none)"
			print("  Constraint leaves:", constraint)
			print("  Hypothetical leaves:", hypothetical)
			print("  Sufficiency:", reason.sufficiency.value)
			print("  Minimality:", reason.minimality.value)

	print(
		"Scope: an established constraint reason uses supplied values; "
		"a compatible completion is hypothetical."
	)


if __name__ == "__main__":
	main()
