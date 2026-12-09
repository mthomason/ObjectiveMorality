# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Keep an established constraint reason separate from a hypothetical completion.

The Contractualist assessment supplies a breach and a set of possible trust
changes. The established reason uses the supplied value-set. The compatible
completion chooses one point value inside it and is labelled hypothetical.
"""

from morals import AssessedCase, Assessment, ValueSet, analyze_sufficiency


def main() -> None:
	"""Print both assessment-scope reason families and their labels."""
	case = AssessedCase.from_entries(
		"reasons",
		{
			"trust_impact.breach": Assessment.exact(True),
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				ValueSet((-2, -1, 0, 1))
			),
		},
	)
	result = analyze_sufficiency(
		"reason case",
		case,
		engine_ids=("contractualist",),
		include_reasons=True,
	)
	record = result.engines[0]
	print("Reason target:", record.reason_target)

	for family in record.reasons:
		print("Family:", family.establishment.value)
		print("  Scope:", family.scope.value)
		print("  Complete:", family.complete)
		print("  Necessary leaves:", family.necessary_leaves)
		for reason in family.reasons:
			print("  Constraint leaves:", ", ".join(reason.constraint.leaves))
			print("  Hypothetical leaves:", reason.hypothetical_leaves)
			print("  Sufficiency:", reason.sufficiency.value)
			print("  Minimality:", reason.minimality.value)

	print(
		"Scope: an established constraint reason uses supplied values; "
		"a compatible completion is hypothetical."
	)


if __name__ == "__main__":
	main()
