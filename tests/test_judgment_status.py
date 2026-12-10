# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Judgment status is explicit for every non-determinate canonical verdict.

The base class infers a status from the member name, which works for names
such as ``NOT_APPLICABLE`` and ``INSUFFICIENT_INFORMATION``. Two traditions
use vocabulary the convention cannot classify correctly, so they override the
method. This test pins the full non-determinate inventory across the canonical
profile, and checks that every other member is determinate.
"""

from morals import JudgmentStatus
from morals.philosophy.canonical import CANONICAL_ENGINE_REGISTRY

# Every canonical member that does not report a determinate judgment.
NON_DETERMINATE: dict[str, dict[str, JudgmentStatus]] = {
	"utilitarian": {"UNDETERMINED": JudgmentStatus.UNDETERMINED},
	"aristotelian": {"NOT_ASSESSED": JudgmentStatus.INSUFFICIENT_INFORMATION},
	"contractualist": {
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
		"NOT_APPLICABLE": JudgmentStatus.INAPPLICABLE,
	},
	"rossian": {
		"JUDGMENT_REQUIRED": JudgmentStatus.CONFLICT,
		"INSUFFICIENT_INFORMATION": JudgmentStatus.INSUFFICIENT_INFORMATION,
	},
	"nietzschean": {"UNDIAGNOSED": JudgmentStatus.UNDETERMINED},
	"ethics_of_care": {"INSUFFICIENT_INFORMATION": JudgmentStatus.INSUFFICIENT_INFORMATION},
	"buddhist": {"UNDETERMINED": JudgmentStatus.UNDETERMINED},
	"mohist": {"UNESTABLISHED": JudgmentStatus.UNDETERMINED},
	"stoic": {"OUTSIDE_CONTROL": JudgmentStatus.INAPPLICABLE},
	"divine_command": {
		"CONFLICT": JudgmentStatus.CONFLICT,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"existentialist": {"UNDETERMINED": JudgmentStatus.UNDETERMINED},
	"islamic_ethics": {
		"INTERPRETIVE_CONFLICT": JudgmentStatus.CONFLICT,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"jewish_ethics": {
		"CONFLICT": JudgmentStatus.CONFLICT,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"bhagavad_gita": {
		"DHARMA_CONFLICT": JudgmentStatus.CONFLICT,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"jain": {"PERSPECTIVE_UNDETERMINED": JudgmentStatus.UNDETERMINED},
	"daoist": {"PERSPECTIVE_UNDETERMINED": JudgmentStatus.UNDETERMINED},
	"pragmatist": {
		"NO_PROBLEM": JudgmentStatus.INAPPLICABLE,
		"INQUIRY_INCOMPLETE": JudgmentStatus.INSUFFICIENT_INFORMATION,
		"PLURAL_DEMANDS_UNRESOLVED": JudgmentStatus.CONFLICT,
	},
	"capabilities": {
		"INCOMPARABLE": JudgmentStatus.INSUFFICIENT_INFORMATION,
		"NOT_APPLICABLE": JudgmentStatus.INAPPLICABLE,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"rights_based": {
		"RIGHTS_CONFLICT": JudgmentStatus.CONFLICT,
		"NOT_APPLICABLE": JudgmentStatus.INAPPLICABLE,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"discourse_ethics": {
		"NO_NORMATIVE_CLAIM": JudgmentStatus.INAPPLICABLE,
		"DISCOURSE_CONDITIONS_UNMET": JudgmentStatus.INSUFFICIENT_INFORMATION,
		"JUSTIFICATION_UNDERDETERMINED": JudgmentStatus.UNDETERMINED,
		"APPLICATION_UNCERTAIN": JudgmentStatus.INSUFFICIENT_INFORMATION,
	},
	"moral_sentimentalism": {"UNDETERMINED": JudgmentStatus.UNDETERMINED},
	"environmental_ethics": {
		"NOT_APPLICABLE": JudgmentStatus.INAPPLICABLE,
		"UNDETERMINED": JudgmentStatus.UNDETERMINED,
	},
	"epicurean": {"UNDETERMINED": JudgmentStatus.UNDETERMINED},
}


def test_every_non_determinate_canonical_verdict_is_classified() -> None:
	"""Pin the status of every member whose judgment is not determinate."""
	for registration in CANONICAL_ENGINE_REGISTRY:
		engine_id = registration.contract.engine_id
		verdict_type = registration.contract.verdict_type
		expected = NON_DETERMINATE.get(engine_id, {})
		for member in verdict_type:
			if member.name in expected:
				assert member.judgment_status() is expected[member.name], (
					f"{engine_id}.{member.name}"
				)
			else:
				assert member.judgment_status() is JudgmentStatus.DETERMINATE, (
					f"{engine_id}.{member.name} is unlisted but classified as "
					f"{member.judgment_status().value}"
				)


def test_the_inventory_covers_every_canonical_tradition() -> None:
	"""A new canonical verdict type must be added to the inventory above."""
	inventory_ids = set(NON_DETERMINATE)
	canonical_ids = {registration.contract.engine_id for registration in CANONICAL_ENGINE_REGISTRY}
	assert inventory_ids <= canonical_ids


def test_pragmatist_and_discourse_statuses_are_not_name_inferred() -> None:
	"""The two overrides classify vocabulary the base convention would accept."""
	from morals.philosophy.traditions.discourse_ethics import DiscourseMoralValue
	from morals.philosophy.traditions.pragmatist import PragmatistMoralValue

	assert PragmatistMoralValue.NO_PROBLEM.judgment_status() is JudgmentStatus.INAPPLICABLE
	assert (
		PragmatistMoralValue.INQUIRY_INCOMPLETE.judgment_status()
		is JudgmentStatus.INSUFFICIENT_INFORMATION
	)
	assert (
		PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED.judgment_status() is JudgmentStatus.CONFLICT
	)
	assert DiscourseMoralValue.NO_NORMATIVE_CLAIM.judgment_status() is JudgmentStatus.INAPPLICABLE
	assert (
		DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED.judgment_status()
		is JudgmentStatus.UNDETERMINED
	)
	assert (
		DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET.judgment_status()
		is JudgmentStatus.INSUFFICIENT_INFORMATION
	)
	assert (
		DiscourseMoralValue.APPLICATION_UNCERTAIN.judgment_status()
		is JudgmentStatus.INSUFFICIENT_INFORMATION
	)
