#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The 0.8 case library: new keyed documents and their pinned outcomes.

The documents in this library are hypothetical cases written against the
current premise contracts. They exercise the traditions at a determined,
determinate verdict and supply the two traditions the historical
reconstructions could not: Divine Command and Environmental (Leopold).
The tests pin the public catalog order, every determined verdict, the
controlled pair, the incomplete and inapplicable findings, the genuine
conflict, and the whole-library coverage of the canonical profile.
"""

from pathlib import Path
from typing import Final

from morals import (
	DecisionStatus,
	JudgmentStatus,
	LoadedCase,
	MoralEngineRunner,
	ProfileResult,
)
from morals.data.document_cases import (
	BUNDLED_DOCUMENT_CASES,
	load_bundled_document_case,
)

ROOT: Final[Path] = Path(__file__).resolve().parents[1]

# The 0.8 case library, in the deliberate catalog order after the historical
# reconstructions. The confidentiality pair stays adjacent.
NEW_CASE_LIBRARY: Final[tuple[str, ...]] = (
	"medical_ventilator_triage",
	"medical_triage_incomplete",
	"confidentiality_disclosure_without_consent",
	"confidentiality_disclosure_with_consent",
	"wetland_restoration",
	"software_privacy_update",
	"religious_tithe",
	"institutional_inclusion_policy",
	"rawlsian_fair_value_failure",
	"discourse_fair_compromise",
	"care_home_photo_visit",
	"press_privacy_priority",
	"conflicting_medical_records",
	"office_renaming_inapplicable",
)

# The controlled pair differs in exactly this premise and no other.
CONTROLLED_PAIR: Final[tuple[str, str]] = (
	"confidentiality_disclosure_without_consent",
	"confidentiality_disclosure_with_consent",
)
CONTROLLED_PREMISE: Final[str] = "rights.justification"

# Current canonical outcomes at this revision. A deliberate engine change that
# alters one of these documents must update this table and explain the change.
EXPECTED_DETERMINED: Final[dict[str, dict[str, str]]] = {
	"medical_ventilator_triage": {
		"utilitarian": "OPTIMAL",
		"rawlsian": "VIOLATES_DIFFERENCE_PRINCIPLE",
		"buddhist": "MIXED",
		"mohist": "GROUP_HARM",
		"natural_law": "LICIT_SIDE_EFFECT",
		"stoic": "APPROPRIATE_ACTION",
		"ubuntu": "GOODWILL_WITHOUT_IDENTITY",
		"capabilities": "FALLS_SHORT",
	},
	"medical_triage_incomplete": {
		"ethics_of_care": "CARING",
	},
	"confidentiality_disclosure_without_consent": {
		"rights_based": "RIGHTS_VIOLATED",
	},
	"confidentiality_disclosure_with_consent": {
		"rights_based": "RIGHTS_INFRINGED_JUSTIFIED",
	},
	"wetland_restoration": {
		"utilitarian": "OPTIMAL",
		"aristotelian": "VIRTUOUS",
		"ethics_of_care": "CARING",
		"mohist": "RIGHT",
		"natural_law": "ORDINATE",
		"jain": "GRADED_HARM",
		"daoist": "EFFORTLESS_RESPONSIVENESS",
		"environmental_ethics": "PRESERVES_INTEGRITY",
	},
	"software_privacy_update": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "SUBOPTIMAL",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"existentialist": "FREEDOM_DENIED",
		"pragmatist": "UNREFLECTIVE_HABIT",
		"rights_based": "RIGHTS_VIOLATED",
		"discourse_ethics": "DISCOURSE_CONDITIONS_UNMET",
	},
	"religious_tithe": {
		"ethics_of_care": "CARING",
		"natural_law": "ORDINATE",
		"stoic": "APPROPRIATE_ACTION",
		"ubuntu": "GOODWILL_WITHOUT_IDENTITY",
		"divine_command": "OBLIGATORY",
		"islamic_ethics": "OBLIGATORY",
		"jewish_ethics": "BODY_ONLY",
		"bhagavad_gita": "DHARMA_FULFILLED_FOR_WORLD",
		"epicurean": "UNCHOICEWORTHY",
	},
	"institutional_inclusion_policy": {
		"ethics_of_care": "CARING",
		"rawlsian": "JUST_BASIC_STRUCTURE",
		"buddhist": "SKILLFUL",
		"confucian": "EXEMPLARY",
		"mohist": "RIGHT",
		"stoic": "APPROPRIATE_ACTION",
		"ubuntu": "HARMONIOUS",
		"existentialist": "FREEDOM_AFFIRMED",
		"bhagavad_gita": "DHARMA_FULFILLED_FOR_WORLD",
		"pragmatist": "WARRANTED_EXPERIMENT",
		"capabilities": "MEETS_THRESHOLD",
		"discourse_ethics": "DISCURSIVELY_JUSTIFIED",
		"moral_sentimentalism": "APPROVED_AS_ARTIFICIAL",
	},
	"rawlsian_fair_value_failure": {
		"rawlsian": "VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES",
	},
	"discourse_fair_compromise": {
		"discourse_ethics": "JUSTIFICATION_UNDERDETERMINED",
	},
	"care_home_photo_visit": {
		"nietzschean": "SLAVE_VALUATION",
		"ethics_of_care": "NEUTRAL",
		"ubuntu": "DISCORDANT",
		"moral_sentimentalism": "MIXED",
	},
	"press_privacy_priority": {
		"utilitarian": "SUBOPTIMAL",
		"ethics_of_care": "UNCARING",
		"buddhist": "UNSKILLFUL",
		"stoic": "WRONG_ACTION",
		"ubuntu": "DISCORDANT",
		"rights_based": "RIGHTS_PRIORITIZED",
		"discourse_ethics": "DISCOURSE_CONDITIONS_UNMET",
	},
	"conflicting_medical_records": {
		"utilitarian": "OPTIMAL",
		"rights_based": "RIGHTS_CONFLICT",
	},
	"office_renaming_inapplicable": {
		"stoic": "APPROPRIATE_ACTION",
		"pragmatist": "NO_PROBLEM",
	},
}

# The deliberately incomplete document leaves these contract premises absent.
# An absent key is unknown; no default is substituted.
INCOMPLETE_MISSING: Final[dict[str, tuple[str, ...]]] = {
	"kantian": (
		"kantian.humanity_used_merely_as_means",
		"kantian.humanity_end_adopted",
		"kantian.motive",
	),
	"utilitarian": (
		"utilitarian.alternative_utilities",
		"utilitarian.comparison_completeness",
		"utilitarian.value_theory",
		"utilitarian.aggregation_rule",
	),
	"rawlsian": (
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	),
}

# The inapplicable document marks every bound premise of these engines as a
# scope finding. The runner reports the keys; it does not manufacture a verdict.
INAPPLICABLE_KEYS: Final[dict[str, tuple[str, ...]]] = {
	"rawlsian": (
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	),
	"environmental_ethics": (
		"environmental.biotic_community_affected",
		"environmental.integrity_effect",
		"environmental.stability_effect",
		"environmental.beauty_effect",
		"environmental.individual_harm",
		"environmental.future_generations_effect",
	),
}


def _run(name: str) -> tuple[LoadedCase, ProfileResult]:
	"""Load one public document and evaluate it through the canonical runner."""
	loaded = load_bundled_document_case(name)
	result = MoralEngineRunner().run_case(loaded.action, loaded.case)
	return loaded, result


def _determined_verdicts(result: ProfileResult) -> dict[str, str]:
	"""Return the engine id to verdict name map for determined decisions."""
	verdicts: dict[str, str] = {}
	for decision in result.decisions:
		if decision.status is DecisionStatus.DETERMINED:
			assert decision.value is not None
			verdicts[decision.engine_id] = decision.value.name
	return verdicts


def test_new_documents_are_catalogued_after_the_historical_reconstructions() -> None:
	"""The names are explicit, public, ordered, and loadable."""
	assert BUNDLED_DOCUMENT_CASES[-len(NEW_CASE_LIBRARY) :] == NEW_CASE_LIBRARY
	assert len(set(NEW_CASE_LIBRARY)) == len(NEW_CASE_LIBRARY)
	assert "suicide" not in NEW_CASE_LIBRARY
	for name in NEW_CASE_LIBRARY:
		loaded = load_bundled_document_case(name)
		assert loaded.case.label == name
		assert loaded.action.strip()
		assert loaded.case.assessed_keys()


def test_each_new_document_reaches_its_pinned_determined_verdicts() -> None:
	"""Every document determines exactly the engines and verdicts expected."""
	for name in NEW_CASE_LIBRARY:
		loaded, result = _run(name)
		assert loaded.case.label == name
		assert _determined_verdicts(result) == EXPECTED_DETERMINED[name]


def test_controlled_pair_changes_one_premise_and_one_verdict() -> None:
	"""The confidentiality pair isolates the supplied justification premise."""
	without_consent, without_result = _run(CONTROLLED_PAIR[0])
	with_consent, with_result = _run(CONTROLLED_PAIR[1])
	assert without_consent.action == with_consent.action
	assert set(without_consent.case.assessed_keys()) == set(with_consent.case.assessed_keys())

	differing_keys: list[str] = []
	for key in without_consent.case.assessed_keys():
		without_entry = without_consent.case.entry(key)
		with_entry = with_consent.case.entry(key)
		assert without_entry is not None
		assert with_entry is not None
		if without_entry.value != with_entry.value:
			differing_keys.append(key)
	assert differing_keys == [CONTROLLED_PREMISE]

	without_rights = without_result.decision("rights_based")
	assert without_rights.value is not None
	assert without_rights.value.name == "RIGHTS_VIOLATED"
	with_rights = with_result.decision("rights_based")
	assert with_rights.value is not None
	assert with_rights.value.name == "RIGHTS_INFRINGED_JUSTIFIED"


def test_incomplete_document_reports_missing_keys_without_defaults() -> None:
	"""The transplant document is incomplete for three engines by design."""
	loaded, result = _run("medical_triage_incomplete")
	for engine_id, expected_missing in INCOMPLETE_MISSING.items():
		decision = result.decision(engine_id)
		assert decision.status is DecisionStatus.UNDETERMINED, engine_id
		assert decision.value is None
		assert decision.missing == expected_missing
		assert decision.constrained == ()
		assert decision.inapplicable == ()
	for missing_keys in INCOMPLETE_MISSING.values():
		for key in missing_keys:
			assert loaded.case.entry(key) is None

	# The fully assessed care premises still determine that engine.
	care = result.decision("ethics_of_care")
	assert care.status is DecisionStatus.DETERMINED
	assert care.value is not None
	assert care.value.name == "CARING"


def test_inapplicable_document_reports_scope_findings() -> None:
	"""The office renaming is outside the Rawlsian and Leopoldian evaluations."""
	loaded, result = _run("office_renaming_inapplicable")
	for engine_id, expected_keys in INAPPLICABLE_KEYS.items():
		decision = result.decision(engine_id)
		assert decision.status is DecisionStatus.UNDETERMINED, engine_id
		assert decision.value is None
		assert decision.missing == ()
		assert decision.constrained == ()
		assert decision.inapplicable == expected_keys
		for key in expected_keys:
			entry = loaded.case.entry(key)
			assert entry is not None
			assert entry.reason is not None
			assert entry.reason.strip()

	# The document still carries a determinate verdict and a distinct
	# non-applicability verdict; the scope findings are not neutral verdicts.
	stoic = result.decision("stoic")
	assert stoic.status is DecisionStatus.DETERMINED
	assert stoic.value is not None
	assert stoic.value.name == "APPROPRIATE_ACTION"
	assert stoic.judgment_status is JudgmentStatus.DETERMINATE
	pragmatist = result.decision("pragmatist")
	assert pragmatist.status is DecisionStatus.DETERMINED
	assert pragmatist.value is not None
	assert pragmatist.value.name == "NO_PROBLEM"
	assert pragmatist.judgment_status is JudgmentStatus.INAPPLICABLE


def test_conflict_document_reports_a_genuine_conflict() -> None:
	"""An unresolved rights conflict is a conflict judgment, not missing data."""
	loaded, result = _run("conflicting_medical_records")
	rights = result.decision("rights_based")
	assert loaded.case.label == "conflicting_medical_records"
	assert rights.status is DecisionStatus.DETERMINED
	assert rights.value is not None
	assert rights.value.name == "RIGHTS_CONFLICT"
	assert rights.judgment_status is JudgmentStatus.CONFLICT
	assert rights.judgment_status.value == "conflict"
	assert rights.missing == ()
	assert rights.constrained == ()
	assert rights.inapplicable == ()

	# A distinct engine in the same document reaches an ordinary verdict, so
	# the document is not merely an undetermined premise set.
	utilitarian = result.decision("utilitarian")
	assert utilitarian.value is not None
	assert utilitarian.value.name == "OPTIMAL"


def test_every_canonical_engine_is_determined_across_the_public_library() -> None:
	"""The combined public library exercises every canonical tradition."""
	runner = MoralEngineRunner()
	determined: set[str] = set()
	determinate: set[str] = set()
	for name in BUNDLED_DOCUMENT_CASES:
		_, result = _run(name)
		for decision in result.decisions:
			if decision.status is DecisionStatus.DETERMINED:
				determined.add(decision.engine_id)
				if decision.judgment_status is JudgmentStatus.DETERMINATE:
					determinate.add(decision.engine_id)
	assert determined == set(runner.profile.engine_ids)
	assert determinate == set(runner.profile.engine_ids)


def test_the_two_historically_unexercised_traditions_are_determined() -> None:
	"""Divine Command and Environmental reach determinate verdicts in this library."""
	_, tithe_result = _run("religious_tithe")
	divine_command = tithe_result.decision("divine_command")
	assert divine_command.status is DecisionStatus.DETERMINED
	assert divine_command.value is not None
	assert divine_command.value.name == "OBLIGATORY"
	assert divine_command.judgment_status is JudgmentStatus.DETERMINATE

	_, wetland_result = _run("wetland_restoration")
	environmental = wetland_result.decision("environmental_ethics")
	assert environmental.status is DecisionStatus.DETERMINED
	assert environmental.value is not None
	assert environmental.value.name == "PRESERVES_INTEGRITY"
	assert environmental.judgment_status is JudgmentStatus.DETERMINATE


def test_case_library_page_is_linked_and_does_not_claim_objectivity() -> None:
	"""The research page explains the library without claiming moral truth."""
	page = (ROOT / "docs" / "research" / "case-library.md").read_text(encoding="utf-8")
	assert "layout: landing" in page
	assert "permalink: /research/case-library/" in page
	assert "untranslated: true" in page
	for name in NEW_CASE_LIBRARY:
		assert f"`{name}`" in page

	# The generated case inventory lists the 0.7 legacy cases, not the keyed
	# library, so this page must not include it.
	assert "generated/case-inventory.md" not in page

	# The page must separate the implemented rule from the tradition's truth.
	assert "implemented rule" in page
	assert "does not establish moral truth" in page
	assert "not evidence that a tradition is true" in page
	assert "claim objectivity" not in page.lower()

	cases_page = (ROOT / "docs" / "cases.md").read_text(encoding="utf-8")
	assert "'/research/case-library/' | relative_url" in cases_page
	research_index = (ROOT / "docs" / "research" / "index.md").read_text(encoding="utf-8")
	assert "'/research/case-library/' | relative_url" in research_index
