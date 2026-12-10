#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The ethics-of-care engine.

The implemented reading follows Noddings's relational core. A caring action is
a response to the need of a particular cared-for person in a particular
relationship, not an action that merely uses care-related words or produces a
good total. The engine reads the direction, responsibility, and power structure
of each affected relationship from an explicit table, and it reads the
particular impact recorded for that relationship's cared-for person.

The central evidential rule is that silence is not a zero. An absent impact
entry means the case does not say what happened to that person; it is not
evidence that the person was not served. A recorded zero is established
non-service, but it is still not evidence of exploitation. Exploitation is
established by an explicit ``EXPLOITS`` label, or, in an asymmetrical relation,
by established harm to the cared-for together with established benefit to the
carer or power holder. An explicit ``EXPLOITS`` finding is decisive; benefit to
the powerful party by itself is not exploitation.

The verdict keeps unknown and established zero apart. When no harm or
exploitation is established and at least one affected relation's cared-for
impact is unknown, the verdict is ``INSUFFICIENT_INFORMATION`` rather than
``NEUTRAL``. A case whose every affected cared-for has a recorded zero, or that
affects no relationship, is a determined ``NEUTRAL`` result. So is a mixed case
in which one relation is responsive and another records established
non-service: a served cared-for person in one relation does not establish care
for a person another relation records as not served. An impact entry marked not
applicable is a distinct finding: the question does not arise for that party or
test, whereas unknown means the case is silent.

The relation-level labels ``WEAKENS`` and ``BREACHES_TRUST`` are case-level
findings. When several distinct relationship types are affected, the premise
does not say which cared-for person the label concerns, so the engine does not
attribute the label to any particular relation. That relation's particular
evidence then stands on its own, and an absent entry remains unknown. An
explicit ``EXPLOITS`` label is not subject to this limitation: it is an
exploitation finding for the assessment as a whole.

Established non-service defeats a whole-action ``CARING`` verdict. If one
affected relation is responsive and another records an exact zero for its
cared-for person, the engine does not call the action caring for the whole
case. Care is particular and non-aggregative: service to one person does not
answer the relation that records the other person as not served. The shared
Care verdict has no mixed or partial-care member, so this branch returns
``NEUTRAL`` and its explanation names the relations. That is a determined
"whole-action care is not established" result, not unknown information and not
harm.

The version 1 label-only rule is preserved in the immutable 0.7.0 release.
``EthicsOfCareEngineBasic`` now refers to the corrected class rather than to a
second implementation.
"""

from dataclasses import dataclass
from enum import Enum, auto
from types import MappingProxyType
from typing import Mapping, Optional

from ..contracts import ETHICS_OF_CARE_CONTRACT, PREMISE_IMPACT_TYPE
from ..engine import EngineAssessment, MoralEngine
from ..premise_views import CarePremises
from ..premises import ImpactSubject, RelationshipImpact, RelationshipType
from ..values import CareMoralValue


class ImpactEvidence(Enum):
	"""What the premises establish about one person's impact.

	``UNKNOWN`` means the case supplies no entry for that person. It is not a
	zero: the case has not said whether the person was served. ``NOT_APPLICABLE``
	means the question does not arise for this person or test. The remaining
	members report an exact entry: zero is established non-service, a positive
	value is an established benefit, and a negative value is established harm.
	"""

	UNKNOWN = auto()
	NOT_APPLICABLE = auto()
	ESTABLISHED_NONE = auto()
	ESTABLISHED_BENEFIT = auto()
	ESTABLISHED_HARM = auto()


class ExploitationEvidence(Enum):
	"""What the premises establish about exploitation of one relation."""

	ESTABLISHED = auto()
	NOT_ESTABLISHED = auto()
	UNKNOWN = auto()
	NOT_APPLICABLE = auto()


class RelationOutcome(Enum):
	"""What the premises show about one particular care relation."""

	EXPLOITED = auto()
	HARMED = auto()
	RESPONSIVE = auto()
	UNRESPONSIVE = auto()
	UNKNOWN = auto()


@dataclass(frozen=True, slots=True)
class CareRelation:
	"""One relationship type's cared-for, carer, and power structure.

	``cared_for`` is the party whose need the action should answer.
	``carer`` is the party the relationship type casts as responsible for
	responding; it is not a claim about who actually performed the action.
	``power_holder`` is the party with the greater power when the type makes
	that clear. The explicit table below is the engine's interpretation of each
	relationship type, not a claim that a type name by itself supplies a
	direction, a responsibility, or a power relation.
	"""

	relationship: RelationshipType
	cared_for: ImpactSubject
	carer: Optional[ImpactSubject]
	power_holder: Optional[ImpactSubject]


# The direction of care, the party responsible for responding, and the location
# of power are interpretive choices. The table makes them explicit so a reader
# can contest one relation at a time.
_CARE_RELATIONS: tuple[CareRelation, ...] = (
	# Parent and child: the parent is the carer and the stronger party.
	CareRelation(
		RelationshipType.PARENT_CHILD,
		ImpactSubject.CHILD,
		ImpactSubject.PARENT,
		ImpactSubject.PARENT,
	),
	# A child caring for a parent bears responsibility, but dependency and
	# power can run either way. The engine declines to name a power holder.
	CareRelation(RelationshipType.CHILD_PARENT, ImpactSubject.PARENT, ImpactSubject.CHILD, None),
	# Adult chosen relations are treated as mutual: either party may be the
	# carer, and the type names no stronger party.
	CareRelation(RelationshipType.SPOUSE_SPOUSE, ImpactSubject.SPOUSE, None, None),
	CareRelation(RelationshipType.SIBLING_SIBLING, ImpactSubject.FAMILY_MEMBER, None, None),
	CareRelation(RelationshipType.FAMILY_MEMBER, ImpactSubject.FAMILY_MEMBER, None, None),
	CareRelation(RelationshipType.FRIEND_FRIEND, ImpactSubject.FRIEND, None, None),
	CareRelation(RelationshipType.ROMANTIC_PARTNERS, ImpactSubject.SPOUSE, None, None),
	# Care work: the caregiver is the carer and holds the professional power.
	CareRelation(
		RelationshipType.CAREGIVER_RECEIVER,
		ImpactSubject.RECIPIENT,
		ImpactSubject.CAREGIVER,
		ImpactSubject.CAREGIVER,
	),
	CareRelation(
		RelationshipType.TEACHER_STUDENT,
		ImpactSubject.STUDENT,
		ImpactSubject.TEACHER,
		ImpactSubject.TEACHER,
	),
	# Community relations are coarse proxies: the counterpart is not a separate
	# subject in the shared vocabulary.
	CareRelation(RelationshipType.NEIGHBOR_NEIGHBOR, ImpactSubject.COMMUNITY, None, None),
	CareRelation(RelationshipType.COMMUNITY_MEMBER, ImpactSubject.COMMUNITY, None, None),
	CareRelation(RelationshipType.WORK_COLLEAGUE, ImpactSubject.EMPLOYEE, None, None),
	# The state is the carer and powerful party even though the type names
	# citizens first.
	CareRelation(
		RelationshipType.CITIZEN_STATE,
		ImpactSubject.CITIZENS,
		ImpactSubject.GOVERNMENT,
		ImpactSubject.GOVERNMENT,
	),
	# The professional is the acting agent, the carer, and the powerful party.
	CareRelation(
		RelationshipType.PROFESSIONAL_CLIENT,
		ImpactSubject.RECIPIENT,
		ImpactSubject.AGENT,
		ImpactSubject.AGENT,
	),
	CareRelation(RelationshipType.STRANGER_STRANGER, ImpactSubject.STRANGER, None, None),
	CareRelation(RelationshipType.HUMAN_HUMAN, ImpactSubject.HUMANITY, None, None),
	CareRelation(
		RelationshipType.EMPLOYER_EMPLOYEE,
		ImpactSubject.EMPLOYEE,
		ImpactSubject.EMPLOYER,
		ImpactSubject.EMPLOYER,
	),
	CareRelation(
		RelationshipType.BUSINESS_CUSTOMER,
		ImpactSubject.RECIPIENT,
		ImpactSubject.AGENT,
		ImpactSubject.AGENT,
	),
)

_CARE_RELATIONS_BY_TYPE: Mapping[RelationshipType, CareRelation] = MappingProxyType(
	{relation.relationship: relation for relation in _CARE_RELATIONS}
)

# These relation-level descriptions report harm to the relationship itself.
# They are used only when the cared-for has no established positive or negative
# impact, and only when the case names one distinct relationship type. With
# several types affected, the labels cannot be assigned to a particular
# cared-for person.
_HARMFUL_RELATION_LABELS: tuple[RelationshipImpact, ...] = (
	RelationshipImpact.WEAKENS,
	RelationshipImpact.BREACHES_TRUST,
)

# The premises this rule consults, in contract order. Every assessment reports
# them as considered even when an earlier branch does not need all three.
_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in ETHICS_OF_CARE_CONTRACT.may_read
)

_RELATION_PROXY_LIMITATION = (
	"The relationship type supplies direction, responsibility, and power; a recorded "
	"impact is a proxy for responsiveness, not the cared-for person's expressed need "
	"or response."
)


def _relation_label(relationship: RelationshipType) -> str:
	"""Return a readable relationship name for an explanation."""
	return relationship.name.replace("_", " ").lower()


def _relation_names(relationships: tuple[RelationshipType, ...]) -> str:
	"""Join relationship names for a human-readable explanation."""
	names = [_relation_label(relationship) for relationship in relationships]
	if len(names) == 1:
		return names[0]
	if len(names) == 2:
		return f"{names[0]} and {names[1]}"
	return ", ".join(names[:-1]) + f", and {names[-1]}"


def _problem_relation_summary(
	pairs: tuple[tuple[RelationshipType, RelationOutcome], ...],
) -> str:
	"""Name the exploited or harmed relations and their finding."""
	parts: list[str] = []
	for relationship, outcome in pairs:
		if outcome is RelationOutcome.EXPLOITED:
			parts.append(f"{_relation_label(relationship)} (exploited)")
		elif outcome is RelationOutcome.HARMED:
			parts.append(f"{_relation_label(relationship)} (harmed)")
	return ", ".join(parts)


class EthicsOfCareEngine(MoralEngine[CarePremises, CareMoralValue]):
	"""Judge an action by its responsiveness within particular care relations.

	The rule is relational, directed, and non-aggregative:

	1. Each affected relationship is read with the cared-for, carer, and power
	   structure the explicit table assigns to its type.
	2. The cared-for's recorded impact is evidence. A positive value is a proxy
	   for responsiveness, a negative value is harm, a recorded zero is
	   established non-service, and an absent entry is unknown.
	3. Unknown is not zero and not non-service. An absent entry cannot support
	   an exploitation finding. Benefit to a power holder or to the carer is
	   likewise not enough by itself.
	4. Exploitation is established by an explicit ``EXPLOITS`` relation label,
	   which is decisive for the assessment as a whole even when no affected
	   relationship is listed, or, in an asymmetrical relation, by established
	   harm to the cared-for together with established benefit to the carer or
	   power holder. A positive particular impact on the cared-for defeats that
	   inference, but it does not defeat an explicit ``EXPLOITS`` finding.
	5. A harmful relation label (``WEAKENS`` or ``BREACHES_TRUST``) is evidence
	   of harm to the relationship only when the case affects exactly one
	   distinct relationship type. When several types are affected, the global
	   label is not attributed to any particular cared-for; that relation's
	   particular evidence stands, and an absent entry stays unknown. A positive
	   label such as ``NURTURES`` never makes an action caring by itself.
	6. Any exploited or harmed relation yields ``UNCARING``. Otherwise, if at
	   least one affected relation's cared-for evidence is unknown, the verdict
	   is ``INSUFFICIENT_INFORMATION``. Otherwise, if one relation is responsive
	   and another records established non-service, established non-service
	   defeats ``CARING`` and the verdict is ``NEUTRAL``. Otherwise any
	   responsive relation yields ``CARING``; otherwise ``NEUTRAL``. Impacts are
	   never summed across relationships.

	A determined response in one relation does not resolve silence about another
	affected cared-for person, so unknown evidence outranks a responsive finding
	in the public verdict. ``INSUFFICIENT_INFORMATION`` projects to the shared
	``NEUTRAL`` comparison value, but its quality says that it is not a neutral
	verdict. Likewise, service in one relation does not establish care for a
	cared-for person another relation records as not served: that mixed case is
	a determined ``NEUTRAL`` result, and the engine's explanation names both
	relations. ``NEUTRAL`` is otherwise reserved for a determined result: every
	affected cared-for has a recorded zero, or no relationship is affected. An
	impact entry marked not applicable is not unknown: it says the question does
	not arise for that party or test.

	The engine does not read ``action_description`` and does not use
	``net_flourishing``. Care is particular: a positive total is not evidence
	that a particular cared-for was served, and a care-related word is not
	evidence of care. The recorded impact is a proxy for responsiveness, not a
	record of the cared-for's expressed need or response. The relationship type
	is assumed to express the direction the case author intends. An
	``Assessment.inapplicable`` for the whole impact mapping makes the case
	undetermined through the shared readiness check; the engine itself cannot
	distinguish that from a missing mapping.
	"""

	contract = ETHICS_OF_CARE_CONTRACT

	def assess_case(self, action: str, premises: CarePremises) -> EngineAssessment:
		"""Classify the action and explain which care relations decided it."""
		# An explicit exploitation finding is decisive for the assessment as a
		# whole. With a listed relationship, the per-relation assessment returns
		# EXPLOITED. An unlisted relationship would otherwise produce no outcome,
		# so the case-level finding is applied directly. A wholly inapplicable
		# assessment never reaches the engine: the runner reports the
		# inapplicable premise keys instead.
		if (
			RelationshipImpact.EXPLOITS in premises.impact_type
			and not premises.relationships_affected
		):
			return EngineAssessment(
				verdict=CareMoralValue.UNCARING,
				branch_id="explicit_exploitation_without_listed_relation",
				explanation=(
					"The assessor reports an explicit EXPLOITS relation, and no "
					"particular relationship is listed to narrow or rebut it. The care "
					"reading therefore treats the action as uncaring."
				),
				decisive_premises=(PREMISE_IMPACT_TYPE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Noddings, Caring, 2nd ed. (2013)",),
				limitations=(
					"An EXPLOITS entry is an assessor finding about the assessment as a "
					"whole; the engine does not infer it from the action text.",
					_RELATION_PROXY_LIMITATION,
				),
			)

		# Pair each relation with its own outcome so explanations can name the
		# relations that decided the branch. The engine never attributes one
		# relation's evidence to another.
		pairs: tuple[tuple[RelationshipType, RelationOutcome], ...] = tuple(
			(relationship, self._assess_relation(relationship, premises))
			for relationship in premises.relationships_affected
		)
		considered = _CONSIDERED_PREMISES

		if self._relations_with_outcome(
			pairs, RelationOutcome.EXPLOITED
		) or self._relations_with_outcome(pairs, RelationOutcome.HARMED):
			return EngineAssessment(
				verdict=CareMoralValue.UNCARING,
				branch_id="exploited_or_harmed_relation",
				explanation=(
					"At least one affected relation is exploited or harmed on the "
					f"assessed evidence: {_problem_relation_summary(pairs)}. Care is "
					"particular and non-aggregative, so that finding is not averaged "
					"away by a responsive relation elsewhere."
				),
				decisive_premises=(
					"trust_impact.relationships_affected",
					"consequences.individual_impact",
				),
				considered_premises=considered,
				sources=("Noddings, Caring, 2nd ed. (2013)", "Tronto, Moral Boundaries (1993)"),
				limitations=(
					"An exploited or harmed relation decides the whole action; the "
					"shared verdict cannot report a per-relation verdict.",
					_RELATION_PROXY_LIMITATION,
				),
			)

		unknown_relations = self._relations_with_outcome(pairs, RelationOutcome.UNKNOWN)
		if unknown_relations:
			return EngineAssessment(
				verdict=CareMoralValue.INSUFFICIENT_INFORMATION,
				branch_id="unknown_cared_for_impact",
				explanation=(
					f"The case records no impact for the cared-for person in "
					f"{_relation_names(unknown_relations)}, and no harm or exploitation "
					"is established. Silence is not a zero, so the engine reports "
					"insufficient information rather than a neutral verdict."
				),
				decisive_premises=("consequences.individual_impact",),
				considered_premises=considered,
				sources=("Noddings, Caring, 2nd ed. (2013)",),
				limitations=(
					"An absent impact entry is unknown; only an exact zero establishes "
					"non-service for a cared-for person.",
					_RELATION_PROXY_LIMITATION,
				),
			)

		responsive_relations = self._relations_with_outcome(pairs, RelationOutcome.RESPONSIVE)
		unresponsive_relations = self._relations_with_outcome(pairs, RelationOutcome.UNRESPONSIVE)

		# Established non-service defeats a whole-action CARING verdict. A
		# responsive relation elsewhere does not answer the relation whose
		# cared-for person is recorded as not served.
		if responsive_relations and unresponsive_relations:
			return EngineAssessment(
				verdict=CareMoralValue.NEUTRAL,
				branch_id="responsive_and_established_non_service",
				explanation=(
					f"The action is responsive in {_relation_names(responsive_relations)}, "
					f"but it records established non-service in "
					f"{_relation_names(unresponsive_relations)}. Care is particular and "
					"non-aggregative, so service to one cared-for person does not "
					"establish care for a person another affected relation records as "
					"not served. Established non-service defeats a whole-action CARING "
					"verdict; the shared Care verdict has no mixed member, so the action "
					"is NEUTRAL. That is determined non-service for part of the case, "
					"not unknown information and not harm."
				),
				decisive_premises=(
					"trust_impact.relationships_affected",
					"consequences.individual_impact",
				),
				considered_premises=considered,
				sources=("Noddings, Caring, 2nd ed. (2013)", "Tronto, Moral Boundaries (1993)"),
				limitations=(
					"The shared verdict has no MIXED or PARTIAL_CARE member; NEUTRAL "
					"records that whole-action care is not established, not that the "
					"action is morally indifferent.",
					_RELATION_PROXY_LIMITATION,
				),
			)

		if responsive_relations:
			return EngineAssessment(
				verdict=CareMoralValue.CARING,
				branch_id="responsive_relation_without_unknown_or_harm",
				explanation=(
					f"The cared-for person is recorded as served in "
					f"{_relation_names(responsive_relations)}, and no affected relation "
					"is established as harmed, exploited, unknown, or recorded as "
					"non-service."
				),
				decisive_premises=("consequences.individual_impact",),
				considered_premises=considered,
				sources=("Noddings, Caring, 2nd ed. (2013)",),
				limitations=(
					"A positive recorded impact is a proxy for responsiveness; attention "
					"and the cared-for person's acceptance are not recorded.",
					_RELATION_PROXY_LIMITATION,
				),
			)

		if unresponsive_relations:
			explanation = (
				f"Every affected cared-for person has a recorded zero impact: "
				f"{_relation_names(unresponsive_relations)}. This is a determined "
				"non-service finding, not unknown information."
			)
			decisive_premises = ("consequences.individual_impact",)
		else:
			explanation = (
				"No relationship is affected, so the care rule has no cared-for person "
				"to assess. This is a determined non-service result, not unknown "
				"information."
			)
			decisive_premises = ("trust_impact.relationships_affected",)
		return EngineAssessment(
			verdict=CareMoralValue.NEUTRAL,
			branch_id="determined_non_service",
			explanation=explanation,
			decisive_premises=decisive_premises,
			considered_premises=considered,
			sources=("Noddings, Caring, 2nd ed. (2013)",),
			limitations=(
				"NEUTRAL here means established non-service or no affected relation; "
				"it is not a claim that the action is morally indifferent.",
				_RELATION_PROXY_LIMITATION,
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""An explicit EXPLOITS finding decides the case without other premises."""
		impact_type = supplied.get(PREMISE_IMPACT_TYPE.key)
		if not isinstance(impact_type, tuple):
			return None
		if RelationshipImpact.EXPLOITS not in impact_type:
			return None
		return EngineAssessment(
			verdict=CareMoralValue.UNCARING,
			branch_id="explicit_exploitation_sufficient_subset",
			explanation=(
				"The assessor reports an explicit EXPLOITS relation. That finding is "
				"decisive in the care rule; the remaining relationship and impact "
				"premises are not needed to reach this conclusion."
			),
			decisive_premises=(PREMISE_IMPACT_TYPE.key,),
			considered_premises=(PREMISE_IMPACT_TYPE.key,),
			sources=("Noddings, Caring, 2nd ed. (2013)",),
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)

	def _relations_with_outcome(
		self,
		pairs: tuple[tuple[RelationshipType, RelationOutcome], ...],
		outcome: RelationOutcome,
	) -> tuple[RelationshipType, ...]:
		"""Return the relations whose assessed outcome is the given one."""
		return tuple(
			relationship for relationship, relation_outcome in pairs if relation_outcome is outcome
		)

	def _assess_relation(
		self, relationship: RelationshipType, premises: CarePremises
	) -> RelationOutcome:
		"""Assess one relationship using only that relationship's cared-for."""
		relation = _CARE_RELATIONS_BY_TYPE[relationship]
		cared_for_evidence = self._impact_evidence(premises.individual_impact, relation.cared_for)

		exploitation = self._assess_exploitation(relation, cared_for_evidence, premises)
		if exploitation is ExploitationEvidence.ESTABLISHED:
			return RelationOutcome.EXPLOITED

		if cared_for_evidence is ImpactEvidence.ESTABLISHED_HARM:
			return RelationOutcome.HARMED

		if cared_for_evidence is ImpactEvidence.ESTABLISHED_BENEFIT:
			return RelationOutcome.RESPONSIVE

		if self._relational_harm_applies(premises):
			return RelationOutcome.HARMED

		if cared_for_evidence is ImpactEvidence.ESTABLISHED_NONE:
			return RelationOutcome.UNRESPONSIVE

		return RelationOutcome.UNKNOWN

	def _impact_evidence(
		self,
		individual_impact: Mapping[ImpactSubject, int],
		subject: Optional[ImpactSubject],
	) -> ImpactEvidence:
		"""Return what the impact mapping establishes about one subject."""
		if subject is None:
			return ImpactEvidence.NOT_APPLICABLE
		if subject not in individual_impact:
			return ImpactEvidence.UNKNOWN
		value = individual_impact[subject]
		if value > 0:
			return ImpactEvidence.ESTABLISHED_BENEFIT
		if value < 0:
			return ImpactEvidence.ESTABLISHED_HARM
		return ImpactEvidence.ESTABLISHED_NONE

	def _assess_exploitation(
		self,
		relation: CareRelation,
		cared_for_evidence: ImpactEvidence,
		premises: CarePremises,
	) -> ExploitationEvidence:
		"""Return what the premises establish about exploitation.

		The old inference treated an absent cared-for entry as "not served" and
		then called any benefit to the powerful party exploitation. That
		conflated unknown information with established non-service. This rule
		keeps the two apart: silence yields ``UNKNOWN``, a recorded zero yields
		``ESTABLISHED_NONE``, and neither establishes exploitation.

		An explicit ``EXPLOITS`` label is an assessor finding about the
		assessment as a whole, so it is checked before particular impact. It is
		not defeated by a positive entry for the cared-for.
		"""
		if RelationshipImpact.EXPLOITS in premises.impact_type:
			return ExploitationEvidence.ESTABLISHED

		if cared_for_evidence is ImpactEvidence.ESTABLISHED_BENEFIT:
			# Concrete service defeats the inference from harm and power, but
			# the explicit label above has already been applied.
			return ExploitationEvidence.NOT_ESTABLISHED

		if relation.carer is None and relation.power_holder is None:
			return ExploitationEvidence.NOT_APPLICABLE

		if cared_for_evidence is ImpactEvidence.ESTABLISHED_HARM:
			if self._responsible_party_benefited(relation, premises):
				return ExploitationEvidence.ESTABLISHED
			return ExploitationEvidence.NOT_ESTABLISHED

		if cared_for_evidence is ImpactEvidence.UNKNOWN:
			return ExploitationEvidence.UNKNOWN

		return ExploitationEvidence.NOT_ESTABLISHED

	def _responsible_party_benefited(self, relation: CareRelation, premises: CarePremises) -> bool:
		"""Return whether the carer or power holder has an established benefit."""
		for subject in self._responsible_subjects(relation):
			evidence = self._impact_evidence(premises.individual_impact, subject)
			if evidence is ImpactEvidence.ESTABLISHED_BENEFIT:
				return True
		return False

	def _responsible_subjects(self, relation: CareRelation) -> tuple[ImpactSubject, ...]:
		"""Return the parties whose benefit counts in the power test.

		``AGENT`` and ``SELF`` both name the person acting. When the table casts
		that person as the carer or power holder, either key records the
		responsible party's gain. The engine does not guess that an ``AGENT``
		entry is the parent, teacher, or government when the table names a
		different subject.
		"""
		subjects: list[ImpactSubject] = []
		if relation.power_holder is not None:
			subjects.append(relation.power_holder)
		if relation.carer is not None and relation.carer is not relation.power_holder:
			subjects.append(relation.carer)
		if relation.carer is ImpactSubject.AGENT or relation.power_holder is ImpactSubject.AGENT:
			for alias in (ImpactSubject.AGENT, ImpactSubject.SELF):
				if alias not in subjects:
					subjects.append(alias)
		return tuple(subjects)

	def _relational_harm_applies(self, premises: CarePremises) -> bool:
		"""Return whether a harmful relation label belongs to this relation.

		``WEAKENS`` and ``BREACHES_TRUST`` are case-level labels. When the case
		affects several distinct relationship types, the premises do not say
		which cared-for person the label concerns. The engine therefore does not
		attribute the label to any one of them. Repeats of a single type still
		name one distinct relationship, so the engine's set-based reading is
		preserved.
		"""
		if not self._reports_relational_harm(premises.impact_type):
			return False
		distinct_relationship_count = len(set(premises.relationships_affected))
		return distinct_relationship_count == 1

	def _reports_relational_harm(self, impact_type: tuple[RelationshipImpact, ...]) -> bool:
		"""Return whether the premises report harm to the relationship itself."""
		for impact in _HARMFUL_RELATION_LABELS:
			if impact in impact_type:
				return True
		return False


# The published compatibility name refers to the one implementation.
EthicsOfCareEngineBasic = EthicsOfCareEngine


__all__ = ["EthicsOfCareEngine", "EthicsOfCareEngineBasic"]
