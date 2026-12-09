#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The ethics-of-care engines.

The corrected engine follows Noddings's relational core. A caring action is a
response to the need of a particular cared-for person in a particular
relationship, not an action that merely uses care-related words or produces a
good total. The engine therefore reads the direction and power structure of each
affected relationship and the particular impact recorded for the cared-for. It
does not read the action description, use relationship weights, or substitute
net flourishing for particular care.

``EthicsOfCareEngineBasic`` is kept because it is part of the published package
API. It is unregistered; the corrected model is ``EthicsOfCareEngine``.
"""

from dataclasses import dataclass
from enum import Enum, auto
from types import MappingProxyType
from typing import Any, Mapping, Optional

from ..contracts import ETHICS_OF_CARE_CONTRACT
from ..engine import MoralEngine
from ..premise_views import CarePremises
from ..premises import ImpactSubject, MoralContext, RelationshipImpact, RelationshipType
from ..values import CareMoralValue


class EthicsOfCareEngineBasic(MoralEngine[Any, CareMoralValue]):
	"""
	Old basic implementation.  This shouldn't be used.
	"""

	def evaluate(self, action: str, context: MoralContext) -> CareMoralValue:
		# Focuses on relational impact, not abstract rules or total utility.
		if (
			RelationshipImpact.NURTURES in context.trust_impact.impact_type
			or RelationshipImpact.STRENGTHENS in context.trust_impact.impact_type
		):
			return CareMoralValue.CARING
		elif (
			RelationshipImpact.EXPLOITS in context.trust_impact.impact_type
			or RelationshipImpact.WEAKENS in context.trust_impact.impact_type
		):
			return CareMoralValue.UNCARING
		else:
			return CareMoralValue.NEUTRAL


class RelationOutcome(Enum):
	"""What the premises show about one particular care relation."""

	EXPLOITED = auto()
	HARMED = auto()
	RESPONSIVE = auto()
	UNRESPONSIVE = auto()


@dataclass(frozen=True, slots=True)
class CareRelation:
	"""One relationship type's cared-for subject and power structure.

	``cared_for`` is the party whose need the action should answer. When the
	relationship is asymmetrical, ``power_holder`` is the party with the greater
	power; when it is symmetrical, there is no fixed power holder. The explicit
	table below is the engine's interpretation of each relationship type, not a
	claim that a type name by itself supplies a direction.
	"""

	relationship: RelationshipType
	cared_for: ImpactSubject
	power_holder: Optional[ImpactSubject]


# The direction of care and the location of power are interpretive choices. The
# table makes them explicit so a reader can contest one relation at a time.
_CARE_RELATIONS: tuple[CareRelation, ...] = (
	CareRelation(RelationshipType.PARENT_CHILD, ImpactSubject.CHILD, ImpactSubject.PARENT),
	# A child who cares for a parent may have little power; dependency can also
	# reverse. The engine does not assume which party holds power here.
	CareRelation(RelationshipType.CHILD_PARENT, ImpactSubject.PARENT, None),
	CareRelation(RelationshipType.SPOUSE_SPOUSE, ImpactSubject.SPOUSE, None),
	CareRelation(RelationshipType.SIBLING_SIBLING, ImpactSubject.FAMILY_MEMBER, None),
	CareRelation(RelationshipType.FAMILY_MEMBER, ImpactSubject.FAMILY_MEMBER, None),
	CareRelation(RelationshipType.FRIEND_FRIEND, ImpactSubject.FRIEND, None),
	CareRelation(RelationshipType.ROMANTIC_PARTNERS, ImpactSubject.SPOUSE, None),
	CareRelation(
		RelationshipType.CAREGIVER_RECEIVER, ImpactSubject.RECIPIENT, ImpactSubject.CAREGIVER
	),
	CareRelation(RelationshipType.TEACHER_STUDENT, ImpactSubject.STUDENT, ImpactSubject.TEACHER),
	CareRelation(RelationshipType.NEIGHBOR_NEIGHBOR, ImpactSubject.COMMUNITY, None),
	CareRelation(RelationshipType.COMMUNITY_MEMBER, ImpactSubject.COMMUNITY, None),
	CareRelation(RelationshipType.WORK_COLLEAGUE, ImpactSubject.EMPLOYEE, None),
	# The state is the powerful party even though the type names citizens first.
	CareRelation(RelationshipType.CITIZEN_STATE, ImpactSubject.CITIZENS, ImpactSubject.GOVERNMENT),
	# The professional is the acting agent and holds the professional power.
	CareRelation(
		RelationshipType.PROFESSIONAL_CLIENT, ImpactSubject.RECIPIENT, ImpactSubject.AGENT
	),
	CareRelation(RelationshipType.STRANGER_STRANGER, ImpactSubject.STRANGER, None),
	CareRelation(RelationshipType.HUMAN_HUMAN, ImpactSubject.HUMANITY, None),
	CareRelation(
		RelationshipType.EMPLOYER_EMPLOYEE, ImpactSubject.EMPLOYEE, ImpactSubject.EMPLOYER
	),
	CareRelation(RelationshipType.BUSINESS_CUSTOMER, ImpactSubject.RECIPIENT, ImpactSubject.AGENT),
)

_CARE_RELATIONS_BY_TYPE: Mapping[RelationshipType, CareRelation] = MappingProxyType(
	{relation.relationship: relation for relation in _CARE_RELATIONS}
)

# These relation-level descriptions report harm to a relationship. They are used
# only when the premises record no particular impact on the cared-for, because a
# concrete impact is better evidence than a label that already sounds like a
# verdict.
_HARMFUL_RELATION_LABELS: tuple[RelationshipImpact, ...] = (
	RelationshipImpact.EXPLOITS,
	RelationshipImpact.WEAKENS,
	RelationshipImpact.BREACHES_TRUST,
)


class EthicsOfCareEngine(MoralEngine[CarePremises, CareMoralValue]):
	"""Judge an action by its responsiveness within particular care relations.

	The rule is relational and non-aggregative:

	1. Each affected relationship is read with the cared-for subject and power
	   structure the explicit table above assigns to its type.
	2. CARING requires a positive particular impact on the cared-for. A relation
	   labelled ``NURTURES`` or ``STRENGTHENS`` without such an impact is not
	   enough: an action can be care giving, or can serve an assumed need, while
	   ignoring what the cared-for actually needs (Noddings 2012, p. 773;
	   Noddings 2019, pp. 114-115).
	3. In an asymmetrical relation, the powerful party benefiting while the
	   cared-for is not served is exploitation, and exploitation is UNCARING.
	   This is the engine's power test.
	4. Harm to any cared-for, or relational harm reported when no particular
	   impact is recorded, is UNCARING and is not outweighed by benefit to
	   another relationship. The rule never sums impacts across relationships.
	5. Otherwise the action is NEUTRAL.

	The engine does not read ``action_description`` and does not use
	``net_flourishing``. Care is particular: a positive total is not evidence
	that a particular cared-for was served, and a care-related word is not
	evidence of care. The per-subject impact is a proxy for responsiveness, not
	a record of the cared-for's expressed need or response. The relationship
	type is assumed to express the direction the case author intends.
	"""

	contract = ETHICS_OF_CARE_CONTRACT

	def evaluate_case(self, action: str, premises: CarePremises) -> CareMoralValue:
		"""Classify the action by every care relation the premises report."""
		outcomes = tuple(
			self._assess_relation(relationship, premises)
			for relationship in premises.relationships_affected
		)

		if RelationOutcome.EXPLOITED in outcomes or RelationOutcome.HARMED in outcomes:
			return CareMoralValue.UNCARING

		if RelationOutcome.RESPONSIVE in outcomes:
			return CareMoralValue.CARING

		return CareMoralValue.NEUTRAL

	def _assess_relation(
		self, relationship: RelationshipType, premises: CarePremises
	) -> RelationOutcome:
		"""Assess one relationship using only that relationship's cared-for."""
		relation = _CARE_RELATIONS_BY_TYPE[relationship]
		cared_for_impact = premises.individual_impact.get(relation.cared_for)

		if self._exploits_dependency(relation, cared_for_impact, premises):
			return RelationOutcome.EXPLOITED

		if cared_for_impact is not None and cared_for_impact < 0:
			return RelationOutcome.HARMED

		if cared_for_impact is not None and cared_for_impact > 0:
			return RelationOutcome.RESPONSIVE

		if self._reports_relational_harm(premises.impact_type):
			return RelationOutcome.HARMED

		return RelationOutcome.UNRESPONSIVE

	def _exploits_dependency(
		self,
		relation: CareRelation,
		cared_for_impact: Optional[int],
		premises: CarePremises,
	) -> bool:
		"""Return whether the powerful party benefits while the cared-for is unserved.

		Absence of a recorded impact counts as "not served". A positive impact on
		the cared-for defeats this test: the engine treats concrete service as
		better evidence than an inference from power alone.
		"""
		if relation.power_holder is None:
			return False

		power_holder_benefit = premises.individual_impact.get(relation.power_holder, 0)
		agent_benefit = premises.individual_impact.get(ImpactSubject.AGENT, 0)
		self_benefit = premises.individual_impact.get(ImpactSubject.SELF, 0)
		cared_for_is_served = cared_for_impact is not None and cared_for_impact > 0

		powerful_party_benefited = power_holder_benefit > 0 or agent_benefit > 0 or self_benefit > 0
		return powerful_party_benefited and not cared_for_is_served

	def _reports_relational_harm(self, impact_type: tuple[RelationshipImpact, ...]) -> bool:
		"""Return whether the premises report harm to the relationship itself."""
		for impact in _HARMFUL_RELATION_LABELS:
			if impact in impact_type:
				return True
		return False


__all__ = ["EthicsOfCareEngine", "EthicsOfCareEngineBasic"]
