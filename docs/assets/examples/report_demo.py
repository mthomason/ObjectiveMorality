# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Build one evaluation report and print its presentation forms.

The report is the authoritative structured evaluation. The summary, standard,
and verbose text, the Markdown, and the JSON below are all derived from that
one report, so they cannot drift from each other. Standard is the default
level; verbose reveals more detail without performing new reasoning.

The case is illustrative. It supplies only the premises the selected engines
read; the Confucian engine is deliberately left without premises so the report
can show the difference between an undetermined engine and a neutral verdict.
"""

import json

from morals import (
	AssessedCase,
	Assessment,
	EvaluationReport,
	FlourishingEffect,
	KantianMotive,
	MoralEngineRunner,
	PremiseDefinition,
	RelationshipEffect,
	StoicConcern,
	StoicSelection,
	StoicValueJudgment,
	build_evaluation_report,
	render_markdown,
	render_text,
	report_document,
)

ACTION = (
	"During a vaccine shortage, a nurse shares a small part of the clinic's "
	"surplus doses with a neighboring elder-care home without authorization."
)

SELECTED_ENGINES = ("kantian", "stoic", "ubuntu", "confucian")


def _definitions_for(runner: MoralEngineRunner) -> tuple[PremiseDefinition, ...]:
	"""Collect the selected engines' premise definitions without duplicates."""
	by_key: dict[str, PremiseDefinition] = {}
	for contract in runner.profile.engines:
		for binding in contract.bindings:
			by_key.setdefault(binding.definition.key, binding.definition)
	return tuple(by_key.values())


def build_demo_report() -> EvaluationReport:
	"""Evaluate the illustrative case and build its authoritative report."""
	runner = MoralEngineRunner(select=list(SELECTED_ENGINES))
	case = AssessedCase.from_entries(
		"vaccine_share",
		{
			# Kantian: a permitted act done from duty.
			"kantian.maxim_fails_conception": Assessment.exact(False),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.DUTY),
			# Stoic: a fitting use of an indifferent, but without reservation.
			"stoic.action_within_control": Assessment.exact(True),
			"stoic.value_judgment": Assessment.exact(StoicValueJudgment.CORRECT),
			"stoic.selection": Assessment.exact(StoicSelection.PREFERRED_ACCORDING_TO_NATURE),
			"stoic.reservation": Assessment.exact(False),
			"stoic.perfect_understanding": Assessment.exact(False),
			"stoic.concern": Assessment.exact(StoicConcern.INCLUDES_ALL_AFFECTED),
			# Ubuntu: shared identity and good-will grow, and no one is excluded.
			"ubuntu.shared_identity_effect": Assessment.exact(RelationshipEffect.STRENGTHENS),
			"ubuntu.goodwill_effect": Assessment.exact(RelationshipEffect.STRENGTHENS),
			"ubuntu.persons_recognized": Assessment.exact(True),
			"ubuntu.flourishing_effect": Assessment.exact(FlourishingEffect.SUPPORTS),
			# The Confucian premises are deliberately absent, so that engine is
			# undetermined rather than silently treated as neutral.
		},
		_definitions_for(runner),
	)
	result = runner.run_case(ACTION, case)
	return build_evaluation_report(result)


def main() -> None:
	"""Print summary, standard, verbose, Markdown, and JSON for one report."""
	report = build_demo_report()
	print("=== Summary text ===")
	print(render_text(report, "summary"))
	print("=== Standard text (default) ===")
	print(render_text(report, "standard"))
	print("=== Full text ===")
	print(render_text(report, "verbose"))
	print("=== Markdown (summary) ===")
	print(render_markdown(report, "summary"))
	print("=== JSON ===")
	print(json.dumps(report_document(report), indent=2, ensure_ascii=False))


if __name__ == "__main__":
	main()
