# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Every canonical enum member has readable guidance, and prompts fit each type."""

from enum import Enum

import pytest

from morals.application.authoring import canonical_premise_definitions
from morals.application.guidance import (
	ENUM_MEMBER_GUIDANCE,
	enum_member_description,
	enum_member_label,
	enum_members_with_guidance,
	premise_domain_note,
	premise_explanation,
	premise_heading,
	premise_prompt,
	value_summary,
)
from morals.philosophy.canonical import CANONICAL_ENGINE_REGISTRY
from morals.philosophy.contracts import (
	BooleanType,
	EnumType,
	IntegerType,
	ListType,
	MappingType,
	PremiseValueType,
	TextType,
)
from morals.philosophy.premises import DutyType, RelationshipImpact
from morals.philosophy.traditions.rossian import DutyDegree


def _canonical_enums() -> tuple[type[Enum], ...]:
	"""Return every enum type a canonical engine reads, without duplicates."""
	seen: dict[str, type[Enum]] = {}

	def walk(value_type: object) -> None:
		if isinstance(value_type, EnumType):
			seen[value_type.enum_type.__name__] = value_type.enum_type
		elif isinstance(value_type, ListType):
			walk(value_type.item_type)
		elif isinstance(value_type, MappingType):
			walk(value_type.key_type)
			walk(value_type.value_type)

	for registration in CANONICAL_ENGINE_REGISTRY:
		for binding in registration.contract.bindings:
			walk(binding.definition.value_type)
	return tuple(seen[key] for key in sorted(seen))


def test_every_canonical_enum_member_has_authorship_guidance() -> None:
	canonical = _canonical_enums()
	assert canonical
	for enum_type in canonical:
		assert enum_type.__name__ in ENUM_MEMBER_GUIDANCE
		authored = ENUM_MEMBER_GUIDANCE[enum_type.__name__]
		for member in enum_type:
			assert member.name in authored, f"{enum_type.__name__}.{member.name} is missing"
			guidance = authored[member.name]
			assert guidance.label.strip()
			assert guidance.description.strip()
			assert enum_member_label(enum_type, member) == guidance.label
			assert enum_member_description(enum_type, member) == guidance.description


def test_guidance_has_no_entries_for_unknown_enums() -> None:
	known = {enum_type.__name__ for enum_type in _canonical_enums()}
	assert set(ENUM_MEMBER_GUIDANCE) == known


def test_ross_duty_labels_are_readable() -> None:
	assert enum_member_label(DutyType, DutyType.FIDELITY) == "Fidelity"
	assert enum_member_label(DutyType, DutyType.NON_MALEFICENCE) == "Non-maleficence"
	assert enum_member_label(DutyType, DutyType.SELF_IMPROVEMENT) == "Self-improvement"
	assert enum_member_description(DutyType, DutyType.BENEFICENCE) == (
		"Improving the lives and welfare of others."
	)


def test_shared_member_names_carry_their_own_tradition_context() -> None:
	"""A name such as NONE does not mean one thing across every enum."""
	from morals.philosophy.traditions.buddhist import BuddhistMentalRoot
	from morals.philosophy.traditions.epicurean import FearBasis
	from morals.philosophy.traditions.jain import HarmLevel

	buddhist_none = enum_member_description(BuddhistMentalRoot, BuddhistMentalRoot.NONE)
	epicurean_none = enum_member_description(FearBasis, FearBasis.NONE)
	jain_none = enum_member_description(HarmLevel, HarmLevel.NONE)
	assert buddhist_none != epicurean_none
	assert buddhist_none != jain_none
	assert "affirmative" in buddhist_none


def test_relationship_impact_guidance_matches_the_care_engine() -> None:
	assert enum_member_description(RelationshipImpact, RelationshipImpact.EXPLOITS) == (
		"Uses the other person for the agent's ends without regard for their good."
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("value_type", "expected"),
	[
		(BooleanType(), "Is this true of your case?"),
		(IntegerType(), "Which whole number should we record?"),
		(TextType(), "What text should we record?"),
		(EnumType(DutyType), "Which one applies?"),
		(ListType(EnumType(DutyType)), "Which ones apply?"),
		(ListType(IntegerType()), "Which whole numbers should we record?"),
		(MappingType(EnumType(DutyType), IntegerType()), "Which entries apply?"),
	],
)
def test_premise_prompt_is_specific_to_the_contract_type(
	value_type: PremiseValueType,
	expected: str,
) -> None:
	from morals.philosophy.contracts import PremiseDefinition

	definition = PremiseDefinition(
		key="test.premise",
		title="Test premise",
		description="A test premise.",
		semantics="A test premise.",
		semantics_id="test.premise.v1",
		owner="test",
		value_type=value_type,
		domain_note="Any admissible value.",
	)
	assert premise_prompt(definition) == expected
	assert premise_heading(definition) == "Test premise"
	assert premise_explanation(definition) == "A test premise."
	assert premise_domain_note(definition) == "Any admissible value."


def test_value_summary_distinguishes_empty_collections_from_absence() -> None:
	definitions = canonical_premise_definitions()
	upheld = definitions["duty_assessment.duties_upheld"]
	assert value_summary(upheld, tuple()) == "None (an empty list)"
	assert value_summary(upheld, (DutyType.FIDELITY,)) == "Fidelity"
	degrees = definitions["rossian.upheld_degrees"]
	assert value_summary(degrees, {}) == "None (an empty mapping)"
	assert value_summary(degrees, {DutyType.FIDELITY: DutyDegree.SERIOUS}) == ("Fidelity: Serious")
	net_utility = definitions["consequences.net_utility"]
	assert value_summary(net_utility, 0) == "0"


def test_boolean_summary_never_confuses_false_with_absence() -> None:
	definitions = canonical_premise_definitions()
	premise = definitions["kantian.maxim_fails_conception"]
	assert value_summary(premise, True) == "Yes"
	assert value_summary(premise, False) == "No"


def test_enum_members_with_guidance_follow_declaration_order() -> None:
	entries = enum_members_with_guidance(DutyType)
	assert [member for member, _, _ in entries] == list(DutyType)


def test_unknown_enum_member_is_rejected() -> None:
	with pytest.raises(TypeError):
		enum_member_label(DutyType, "FIDELITY")  # type: ignore[arg-type]
	with pytest.raises(TypeError):
		enum_member_description(DutyType, "FIDELITY")  # type: ignore[arg-type]
