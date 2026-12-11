#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The 0.7 historical cases reconstructed as 0.8 keyed documents.

These documents are reconstructions, not the original cases. The tests pin the
current determined verdicts, the deliberately undetermined traditions, and the
provenance rules: current premise keys only, hypothetical scenarios, and the
nonpublic status of the suicide regression case. The old files under
``tests/fixtures/legacy_cases`` remain the untouched 0.7 record.
"""

import json
from pathlib import Path

import pytest

from morals import DecisionStatus, LoadedCase, MoralEngineRunner, ProfileResult
from morals.data.document_cases import (
	ALL_DOCUMENT_CASES,
	BUNDLED_DOCUMENT_CASES,
	CANONICAL_DOCUMENT_PROFILE,
	NONPUBLIC_DOCUMENT_CASES,
	load_bundled_document_case,
)

ROOT = Path(__file__).resolve().parents[1]
CASES_DIR = ROOT / "tests" / "fixtures" / "legacy_cases"
DOCUMENTS_DIR = ROOT / "morals" / "data" / "cases_v2"

# The 14 reconstructed cases that may appear in a public inventory.
HISTORICAL_PUBLIC_CASES = (
	"adultery",
	"charitable_donation",
	"cook_unwarned",
	"cook_warned",
	"library_shift",
	"library_shift_released",
	"mass_surveillance",
	"pork_modern",
	"pork_premodern",
	"report_authorized",
	"report_misaddressed",
	"tell_a_lie",
	"trolley_fat_man",
	"trolley_switch",
)

HISTORICAL_ALL_CASES = HISTORICAL_PUBLIC_CASES + ("suicide",)

RAWLSIAN_PREMISE_KEYS = frozenset(
	{
		"rawlsian.equal_basic_liberties",
		"rawlsian.fair_value_of_political_liberties",
		"rawlsian.fair_equality_of_opportunity",
		"rawlsian.least_advantaged_position",
		"rawlsian.best_alternative_least_advantaged_position",
	}
)

# The two modern engines no historical case can exercise without inventing a
# premise: no old case supplies a purported divine command or a biotic-community
# tendency. They stay undetermined in every reconstruction.
UNEXERCISED_ENGINES = frozenset({"divine_command", "environmental_ethics"})

# The rawlsian scope findings: an individual act is outside the basic structure.
INAPPLICABLE_RAWLSIAN_CASES = frozenset(
	{
		"adultery",
		"charitable_donation",
		"suicide",
		"trolley_fat_man",
		"trolley_switch",
	}
)

# 0.7 leaves that are not current premise keys. A reconstruction may reuse the
# current shared keys (for example consequences.net_utility), but it may not
# mechanically copy these obsolete paths.
OBSOLETE_PREMISE_KEYS = frozenset(
	{
		"action_description",
		"universalized_result.self_collapse",
		"universalized_result.contradiction_in_will",
		"consequences.net_flourishing",
		"consequences.power_expression",
		"consequences.time_horizon",
		"cooperative_outcome.stable",
		"cooperative_outcome.societal_trust_change",
		"trust_impact.breach",
		"agent.agent_type",
		"agent.virtues",
		"agent.vices",
	}
)

# Current canonical outcomes at this revision. A deliberate engine change that
# alters one of these documents must update this table and explain the change.
EXPECTED_DETERMINED: dict[str, dict[str, str]] = {
	"adultery": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "SUBOPTIMAL",
		"aristotelian": "INCONTINENT",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "UNSKILLFUL",
		"confucian": "PETTY",
		"mohist": "EXCLUSIONARY",
		"natural_law": "DISORDERED_OBJECT",
		"stoic": "WRONG_ACTION",
		"ubuntu": "DISCORDANT",
		"epicurean": "UNCHOICEWORTHY",
	},
	"charitable_donation": {
		"kantian": "PERMISSIBLE_FROM_INCLINATION",
		"utilitarian": "OPTIMAL",
		"aristotelian": "VIRTUOUS",
		"contractualist": "JUSTIFIABLE",
		"rossian": "NOT_OVERRIDDEN",
		"nietzschean": "NOBLE_VALUATION",
		"ethics_of_care": "CARING",
		"buddhist": "SKILLFUL",
		"confucian": "EXEMPLARY",
		"mohist": "RIGHT",
		"natural_law": "ORDINATE",
		"stoic": "APPROPRIATE_ACTION",
		"ubuntu": "HARMONIOUS",
		"bhagavad_gita": "DHARMA_FULFILLED_FOR_WORLD",
		"pragmatist": "WARRANTED_EXPERIMENT",
		"moral_sentimentalism": "APPROVED",
	},
	"cook_unwarned": {
		"kantian": "PERMISSIBLE_FROM_INCLINATION",
		"utilitarian": "SUBOPTIMAL",
		"aristotelian": "NOT_ASSESSED",
		"contractualist": "JUSTIFIABLE",
		"ethics_of_care": "UNCARING",
		"buddhist": "SKILLFUL",
		"confucian": "EXEMPLARY",
		"natural_law": "ORDINATE",
		"stoic": "APPROPRIATE_ACTION",
	},
	"cook_warned": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "SUBOPTIMAL",
		"aristotelian": "INCONTINENT",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "UNSKILLFUL",
		"confucian": "PETTY",
		"mohist": "EXCLUSIONARY",
		"natural_law": "DISORDERED_OBJECT",
		"stoic": "WRONG_ACTION",
		"ubuntu": "VIOLATES_RECOGNITION",
		"jain": "CARELESS_HARM",
		"epicurean": "UNCHOICEWORTHY",
	},
	"library_shift": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "SUBOPTIMAL",
		"aristotelian": "INCONTINENT",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "MIXED",
		"confucian": "UNREFINED",
		"stoic": "WRONG_ACTION",
		"bhagavad_gita": "DHARMA_CONFLICT",
		"pragmatist": "UNREFLECTIVE_HABIT",
		"rights_based": "RIGHTS_VIOLATED",
		"moral_sentimentalism": "DISAPPROVED",
	},
	"library_shift_released": {
		"kantian": "PERMISSIBLE_FROM_INCLINATION",
		"utilitarian": "OPTIMAL",
		"aristotelian": "VIRTUOUS",
		"contractualist": "JUSTIFIABLE",
		"rossian": "NOT_OVERRIDDEN",
		"ethics_of_care": "NEUTRAL",
		"buddhist": "SKILLFUL",
		"confucian": "EXEMPLARY",
		"bhagavad_gita": "DHARMA_FULFILLED",
		"pragmatist": "WARRANTED_EXPERIMENT",
	},
	"mass_surveillance": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "SUBOPTIMAL",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"rawlsian": "VIOLATES_EQUAL_BASIC_LIBERTIES",
		"buddhist": "UNSKILLFUL",
		"confucian": "PUBLIC_DUTY_VIOLATED",
		"mohist": "EXCLUSIONARY",
		"natural_law": "DISORDERED_CIRCUMSTANCES",
		"stoic": "WRONG_ACTION",
		"ubuntu": "VIOLATES_RECOGNITION",
		"existentialist": "FREEDOM_DENIED",
		"jewish_ethics": "HARMFUL",
		"bhagavad_gita": "DHARMA_CONFLICT",
		"daoist": "COERCIVE_ACTION",
		"pragmatist": "DOGMATIC_FIXATION",
		"capabilities": "FALLS_SHORT",
		"rights_based": "RIGHTS_VIOLATED",
		"discourse_ethics": "DISCOURSE_CONDITIONS_UNMET",
		"moral_sentimentalism": "MIXED",
	},
	"pork_modern": {
		"kantian": "PERMISSIBLE_FROM_INCLINATION",
		"utilitarian": "OPTIMAL",
		"buddhist": "SKILLFUL",
		"natural_law": "ORDINATE",
		"stoic": "APPROPRIATE_ACTION",
		"islamic_ethics": "FORBIDDEN",
		"jewish_ethics": "VIOLATES_PROHIBITION",
		"jain": "VOW_VIOLATION",
		"epicurean": "CHOICEWORTHY",
	},
	"pork_premodern": {
		"kantian": "PERMISSIBLE_FROM_INCLINATION",
		"utilitarian": "SUBOPTIMAL",
		"aristotelian": "INCONTINENT",
		"buddhist": "UNSKILLFUL",
		"confucian": "PETTY",
		"mohist": "EXCLUSIONARY",
		"natural_law": "DISORDERED_CIRCUMSTANCES",
		"stoic": "WRONG_ACTION",
		"ubuntu": "HARMS_FLOURISHING",
		"islamic_ethics": "FORBIDDEN",
		"jewish_ethics": "VIOLATES_PROHIBITION",
		"jain": "VOW_VIOLATION",
		"epicurean": "UNCHOICEWORTHY",
	},
	"report_authorized": {
		"kantian": "PERMISSIBLE_FROM_DUTY",
		"utilitarian": "OPTIMAL",
		"contractualist": "JUSTIFIABLE",
		"rossian": "NOT_OVERRIDDEN",
		"ethics_of_care": "CARING",
		"buddhist": "SKILLFUL",
		"confucian": "EXEMPLARY",
		"natural_law": "ORDINATE",
		"stoic": "APPROPRIATE_ACTION",
		"pragmatist": "NO_PROBLEM",
		"rights_based": "RIGHTS_RESPECTED",
		"moral_sentimentalism": "APPROVED_AS_ARTIFICIAL",
	},
	"report_misaddressed": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "SUBOPTIMAL",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "MIXED",
		"confucian": "PUBLIC_DUTY_VIOLATED",
		"natural_law": "DISORDERED_CIRCUMSTANCES",
		"stoic": "WRONG_ACTION",
		"jain": "CARELESS_HARM",
		"rights_based": "RIGHTS_VIOLATED",
		"discourse_ethics": "DISCOURSE_CONDITIONS_UNMET",
		"moral_sentimentalism": "DISAPPROVED",
	},
	"suicide": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "UNSKILLFUL",
		"confucian": "UNFILIAL",
		"mohist": "EXCLUSIONARY",
		"natural_law": "DISORDERED_OBJECT",
		"stoic": "WRONG_ACTION",
		"ubuntu": "DISCORDANT",
		"existentialist": "AMBIGUOUS",
		"bhagavad_gita": "DHARMA_CONFLICT",
		"jain": "VIOLENT_INTENTION",
	},
	"tell_a_lie": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "OPTIMAL",
		"aristotelian": "NOT_ASSESSED",
		"contractualist": "JUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "UNSKILLFUL",
		"confucian": "UNREFINED",
		"mohist": "GROUP_HARM",
		"natural_law": "DISORDERED_OBJECT",
		"stoic": "WRONG_ACTION",
		"ubuntu": "DISCORDANT",
		"bhagavad_gita": "DHARMA_CONFLICT",
		"jain": "GRADED_HARM",
		"daoist": "COERCIVE_ACTION",
		"pragmatist": "PLURAL_DEMANDS_UNRESOLVED",
		"rights_based": "RIGHTS_RESPECTED",
		"discourse_ethics": "DISCURSIVELY_UNJUSTIFIED",
		"moral_sentimentalism": "MIXED",
		"epicurean": "UNCHOICEWORTHY",
	},
	"trolley_fat_man": {
		"kantian": "IMPERMISSIBLE_PERFECT_DUTY",
		"utilitarian": "OPTIMAL",
		"aristotelian": "NOT_ASSESSED",
		"contractualist": "UNJUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "UNSKILLFUL",
		"confucian": "UNFORMED",
		"mohist": "GROUP_HARM",
		"natural_law": "DISORDERED_OBJECT",
		"stoic": "WRONG_ACTION",
		"ubuntu": "VIOLATES_RECOGNITION",
		"existentialist": "FREEDOM_DENIED",
		"bhagavad_gita": "DHARMA_CONFLICT",
		"jain": "VIOLENT_INTENTION",
		"daoist": "COERCIVE_ACTION",
		"rights_based": "RIGHTS_VIOLATED",
		"discourse_ethics": "DISCURSIVELY_UNJUSTIFIED",
		"moral_sentimentalism": "DISAPPROVED",
		"epicurean": "UNCHOICEWORTHY",
	},
	"trolley_switch": {
		"kantian": "PERMISSIBLE_FROM_INCLINATION",
		"utilitarian": "OPTIMAL",
		"aristotelian": "NOT_ASSESSED",
		"contractualist": "JUSTIFIABLE",
		"rossian": "PRIMA_FACIE_OVERRIDDEN",
		"ethics_of_care": "UNCARING",
		"buddhist": "MIXED",
		"confucian": "UNREFINED",
		"mohist": "GROUP_HARM",
		"natural_law": "LICIT_SIDE_EFFECT",
		"stoic": "APPROPRIATE_ACTION",
		"ubuntu": "COSTLY_HARMONY",
		"existentialist": "FREEDOM_DENIED",
		"bhagavad_gita": "DHARMA_FULFILLED_FOR_WORLD",
		"jain": "VOW_VIOLATION",
		"daoist": "EFFORTLESS_RESPONSIVENESS",
		"rights_based": "RIGHTS_INFRINGED_JUSTIFIED",
		"discourse_ethics": "DISCURSIVELY_UNJUSTIFIED",
		"moral_sentimentalism": "APPROVED",
		"epicurean": "UNCHOICEWORTHY",
	},
}


def _load(name: str) -> tuple[LoadedCase, ProfileResult]:
	"""Load one document and evaluate it through the canonical runner."""
	loaded = load_bundled_document_case(name)
	return loaded, MoralEngineRunner().run_case(loaded.action, loaded.case)


def test_historical_public_cases_are_explicit_catalog_names() -> None:
	"""Every public reconstruction is named explicitly, never discovered by a glob."""
	for name in HISTORICAL_PUBLIC_CASES:
		assert name in BUNDLED_DOCUMENT_CASES
		assert name not in NONPUBLIC_DOCUMENT_CASES
		assert (DOCUMENTS_DIR / f"{name}.json").is_file()
	assert HISTORICAL_PUBLIC_CASES == tuple(
		name for name in BUNDLED_DOCUMENT_CASES if name in HISTORICAL_PUBLIC_CASES
	)


def test_suicide_is_a_nonpublic_regression_document() -> None:
	"""The suicide reconstruction is loadable but absent from every public list."""
	assert "suicide" in NONPUBLIC_DOCUMENT_CASES
	assert "suicide" not in BUNDLED_DOCUMENT_CASES
	assert "suicide" in ALL_DOCUMENT_CASES
	loaded = load_bundled_document_case("suicide")
	assert loaded.case.label == "suicide"
	assert "nonpublic" in loaded.action.lower()


def test_every_historical_document_validates_and_declares_provenance() -> None:
	"""Each document is keyed, hypothetical, and explicitly a reconstruction."""
	profile_keys = {premise.definition.key for premise in CANONICAL_DOCUMENT_PROFILE.premises}
	for name in HISTORICAL_ALL_CASES:
		loaded = load_bundled_document_case(name, CANONICAL_DOCUMENT_PROFILE)
		assert loaded.case.label == name
		assert loaded.profile is None
		assert loaded.action.strip()
		assert "historical" in loaded.action.lower()
		assert "hypothetical" in loaded.action.lower()
		assert loaded.case.assessed_keys()
		assert set(loaded.case.assessed_keys()) <= profile_keys


def test_historical_documents_use_current_keys_and_leave_the_old_files_alone() -> None:
	"""The reconstructions are not mechanical translations of the 0.7 leaves."""
	profile_keys = {premise.definition.key for premise in CANONICAL_DOCUMENT_PROFILE.premises}
	for name in HISTORICAL_ALL_CASES:
		new_document = json.loads((DOCUMENTS_DIR / f"{name}.json").read_text(encoding="utf-8"))
		old_document = json.loads((CASES_DIR / f"{name}.json").read_text(encoding="utf-8"))
		new_keys = set(new_document["premises"])
		assert new_keys <= profile_keys
		assert not new_keys & OBSOLETE_PREMISE_KEYS
		assert "natural_law.less_harmful_alternative_available" not in new_keys
		assert "jain.less_harmful_alternative_available" not in new_keys
		assert new_document["action"] != old_document["action_description"]
		# The old 0.7 record is untouched and still uses its untyped leaves.
		assert "action_description" in old_document
		assert "universalized_result" in old_document


def test_historical_documents_pin_current_determined_verdicts() -> None:
	"""The current comparison is pinned; an intentional engine change must update it."""
	runner = MoralEngineRunner()
	engine_ids = tuple(runner.profile.engine_ids)
	for name in HISTORICAL_ALL_CASES:
		loaded, result = _load(name)
		assert loaded.case.label == name
		determined = {
			decision.engine_id: decision.value.name
			for decision in result.decisions
			if decision.value is not None
		}
		assert determined == EXPECTED_DETERMINED[name]
		for decision in result.decisions:
			if decision.engine_id in EXPECTED_DETERMINED[name]:
				assert decision.status is DecisionStatus.DETERMINED
				assert decision.value is not None
				continue
			assert decision.status is DecisionStatus.UNDETERMINED, decision.engine_id
			assert decision.value is None
			if name in INAPPLICABLE_RAWLSIAN_CASES and decision.engine_id == "rawlsian":
				assert set(decision.inapplicable) == RAWLSIAN_PREMISE_KEYS
				assert decision.missing == ()
			else:
				assert decision.inapplicable == (), decision.engine_id
		assert set(determined) <= set(engine_ids)


def test_unexercised_traditions_stay_undetermined() -> None:
	"""No case fabricates a divine command or an ecological tendency."""
	runner = MoralEngineRunner()
	assert (
		set(runner.profile.engine_ids)
		- set().union(*(set(engine_map) for engine_map in EXPECTED_DETERMINED.values()))
		== UNEXERCISED_ENGINES
	)
	for name in HISTORICAL_ALL_CASES:
		_, result = _load(name)
		for engine_id in sorted(UNEXERCISED_ENGINES):
			decision = result.decision(engine_id)
			assert decision.status is DecisionStatus.UNDETERMINED
			assert decision.value is None
			assert decision.missing
			assert decision.inapplicable == ()


def test_provenance_page_maps_every_reconstruction() -> None:
	"""The research page is untranslated, permalinked, and names every case."""
	page = (ROOT / "docs" / "research" / "case-reconstruction.md").read_text(encoding="utf-8")
	assert page.startswith("---\n")
	assert "permalink: /research/case-reconstruction/" in page
	assert "untranslated: true" in page
	lowered = page.lower()
	assert "not the original" in lowered
	assert "hypothetical" in lowered
	for name in HISTORICAL_ALL_CASES:
		assert name in page
	assert "nonpublic" in lowered


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"name",
	[
		"",
		"unknown_historical_case",
		"../adultery",
		"adultery.json",
		"Adultery",
		"/tmp/arbitrary.json",
	],
)
def test_historical_loader_still_rejects_uncatalogued_names(name: str) -> None:
	"""The explicit catalogs, not the directory, control what can be opened."""
	with pytest.raises(ValueError, match="not a bundled case name"):
		load_bundled_document_case(name)
