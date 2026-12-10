# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read a keyed case against canonical engine contracts.

The case supplies only some premises. Composing two canonical contracts
shows which definitions each engine declares and which engine reads each
premise. A declared read set is not a claim of logical sufficiency.
"""

from morals import (
	AssessmentKind,
	builtin_engine_contract,
	compose_engine_contracts,
	load_bundled_document_case,
)

CASE_NAME = "trolley_incomplete"


def main() -> None:
	"""Print the case's assessments and a composed canonical profile."""
	loaded = load_bundled_document_case(CASE_NAME)
	case = loaded.case

	profile = compose_engine_contracts(
		[
			builtin_engine_contract("kantian"),
			builtin_engine_contract("rawlsian"),
		]
	)

	print("Case:", case.label)
	print("Assessed:", ", ".join(case.assessed_keys()))
	for key in case.assessed_keys():
		assessment = case.entries[key]
		if assessment.kind is AssessmentKind.EXACT:
			print(f"  {key}: exact")
		elif assessment.kind is AssessmentKind.CONSTRAINED:
			print(f"  {key}: constrained")
		else:
			print(f"  {key}: inapplicable")

	print("Profile:", ", ".join(profile.engine_ids))
	for premise in profile.premises:
		readers = ", ".join(premise.required_by)
		print(f"  {premise.definition.key} | required by: {readers}")

	print("Absent premises remain unknown; no default is substituted.")


if __name__ == "__main__":
	main()
