#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Scanlonian contractualist engine built on the Complaint Model.

The implemented reading is contractualism at the level of principles. An act is
wrong when any principle that permitted it could reasonably be rejected by a
person who is moved to find principles for the general regulation of behavior
that others, similarly motivated, could not reasonably reject (Scanlon, *What
We Owe to Each Other*, p. 153). The engine does not ask how much trust the act
creates or destroys. It asks whether a principle permitting the act survives
the objections of the affected persons, compared with the best alternative
principle supplied by the case author.

The rule is the simplified Complaint Model. A person's complaint has to do with
the principle's effects on that person, and a person can reasonably reject a
principle when some alternative leaves no other person with a complaint as
strong (Scanlon, p. 229). The engine compares each standing objection with the
strongest alternative burden. It never adds burdens across persons. A thousand
people who each bear a small cost do not together outweigh one person who
bears a great cost (Scanlon, pp. 229-230).

The evaluand is the act under a principle, not the act's consequences for
social trust. The case author supplies two principles and the burden each
affected person would bear under each, on one common teaching scale. The author
also states whether each person objects on their own behalf (standing), and
whether the agreement is informed, unforced, and general. These premises make
the test's preconditions explicit; the engine cannot measure or discover them.

The verdict is about justifiability, not about the agent's blameworthiness.
Scanlon separates the wrongness or permissibility of an act from questions of
responsibility, blame, and praise. This engine has no agent-standing channel
and returns no blame verdict. ``JUSTIFIABLE`` means no standing person's
complaint defeats the principle; it does not mean the agent is praiseworthy.
``UNJUSTIFIABLE`` means a standing person could reasonably reject the
principle; it does not mean the agent is blameworthy.

Gauthier's contractarianism is a different tradition with a different currency:
self-interested bargaining, minimax relative concession, constrained
maximization, and the Lockean proviso. It is not implemented here and cannot be
read into these premises.

The action text is deliberately unread. The principle premise carries the
description under which the act is assessed, so two presentations of the same
premise set must receive the same verdict.
"""

from dataclasses import dataclass
from enum import auto

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	ListType,
	PremiseBinding,
	PremiseDefinition,
	TextType,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class ContractualistMoralValue(PhilosophicalMoralValue):
	"""What the implemented Scanlonian rule can conclude about an act."""

	JUSTIFIABLE = auto()
	UNJUSTIFIABLE = auto()
	UNDETERMINED = auto()
	NOT_APPLICABLE = auto()

	def to_core(self) -> MoralValue:
		"""Project the verdict onto the shared comparison scale.

		The projection is a comparison device, not a blame verdict.
		``JUSTIFIABLE`` and ``UNJUSTIFIABLE`` record whether the principle
		survives the complaint test. ``UNDETERMINED`` and ``NOT_APPLICABLE``
		are not moral permissions; they project to ``NEUTRAL`` because the
		engine has not reached a justifiability verdict.
		"""
		if self is ContractualistMoralValue.JUSTIFIABLE:
			return MoralValue.GOOD
		if self is ContractualistMoralValue.UNJUSTIFIABLE:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the verdict in one sentence, without a blame claim."""
		if self is ContractualistMoralValue.JUSTIFIABLE:
			return (
				"No person with standing has a complaint stronger than the strongest "
				"complaint against the alternative principle"
			)
		if self is ContractualistMoralValue.UNJUSTIFIABLE:
			return (
				"A person with standing could reasonably reject the principle because "
				"their complaint is stronger than every complaint against the alternative"
			)
		if self is ContractualistMoralValue.UNDETERMINED:
			return (
				"The supplied premises do not determine whether a standing objection "
				"defeats the principle"
			)
		return (
			"The contractualist test does not apply because the agreement is not "
			"informed, unforced, and general"
		)


class ComplaintStanding(MoralEnumBase):
	"""Whether a person's objection is a personal complaint on their own behalf."""

	PERSONAL_COMPLAINT = auto()
	NO_STANDING = auto()


CONTRACTUALIST_PRINCIPLE = PremiseDefinition(
	key="contractualist.principle",
	title="Principle permitting the act",
	description=(
		"The principle that permits the action under assessment, stated in general "
		"terms rather than as a one-off exception."
	),
	semantics=(
		"The object of the contractualist test. Scanlon tests principles for the "
		"general regulation of behavior, not isolated acts (What We Owe to Each "
		"Other, p. 153). The case author supplies the principle as text; the engine "
		"does not generate it, interpret it, or check that it is general. A blank "
		"principle leaves the comparison undetermined."
	),
	semantics_id="contractualist.principle.v1",
	owner="contractualist",
	value_type=TextType(),
	domain_note="Any non-empty text describing the principle.",
)


CONTRACTUALIST_ALTERNATIVE_PRINCIPLE = PremiseDefinition(
	key="contractualist.alternative_principle",
	title="Best alternative principle",
	description=(
		"The best alternative principle under consideration, against which the "
		"objections to the permitting principle are compared."
	),
	semantics=(
		"A person can reasonably reject a principle only if there is some "
		"alternative to which no other person has a complaint that is as strong "
		"(What We Owe to Each Other, p. 229). The case author supplies the "
		"alternative as text. The engine assumes it is feasible and does not "
		"search the space of alternatives. A blank alternative leaves the "
		"comparison undetermined."
	),
	semantics_id="contractualist.alternative_principle.v1",
	owner="contractualist",
	value_type=TextType(),
	domain_note="Any non-empty text describing the alternative principle.",
)


CONTRACTUALIST_OBJECTION_BURDENS = PremiseDefinition(
	key="contractualist.objection_burdens",
	title="Objection burdens under the principle",
	description=(
		"The burden each affected person would bear if the permitting principle "
		"were accepted, in entry order."
	),
	semantics=(
		"A list of non-negative integers on one common teaching scale. Entry i is "
		"the burden the same person bears under the principle. A burden is a "
		"personal cost, not an aggregate social outcome; the engine compares "
		"entries one by one and never sums them (What We Owe to Each Other, "
		"pp. 229-230). The scale is supplied by the case author and is not a "
		"measurement the engine can check."
	),
	semantics_id="contractualist.objection_burdens.v1",
	owner="contractualist",
	value_type=ListType(IntegerType()),
	domain_note=(
		"A list of non-negative integers, parallel to alternative_burdens and "
		"standing; negative entries are treated as undetermined."
	),
)


CONTRACTUALIST_ALTERNATIVE_BURDENS = PremiseDefinition(
	key="contractualist.alternative_burdens",
	title="Burdens under the alternative principle",
	description=(
		"The burden the same person would bear under the best alternative "
		"principle, in the same entry order as the objection burdens."
	),
	semantics=(
		"A list of non-negative integers on the same teaching scale as "
		"objection_burdens. Entry i is the burden the same person bears under "
		"the alternative principle. The two burden lists and the standing list "
		"must be parallel; a mismatch is a data error, not a moral result."
	),
	semantics_id="contractualist.alternative_burdens.v1",
	owner="contractualist",
	value_type=ListType(IntegerType()),
	domain_note=(
		"A list of non-negative integers, parallel to objection_burdens and "
		"standing; negative entries are treated as undetermined."
	),
)


CONTRACTUALIST_STANDING = PremiseDefinition(
	key="contractualist.standing",
	title="Standing of each objection",
	description=(
		"Whether each person objects on their own behalf as a personal complaint, "
		"in the same entry order as the burden lists."
	),
	semantics=(
		"One ComplaintStanding member per affected person. PERSONAL_COMPLAINT "
		"means the person's reason for rejecting the principle concerns how the "
		"principle affects them; NO_STANDING means the entry is not a personal "
		"complaint and is excluded from the comparison. Contractualism bars "
		"aggregation partly because objections must be made on one's own behalf, "
		"not on behalf of a group (Scanlon, p. 229; SEP, 'Contractualism', "
		"section 3.1). If no person has standing, the test is not thereby passed."
	),
	semantics_id="contractualist.standing.v1",
	owner="contractualist",
	value_type=ListType(EnumType(ComplaintStanding)),
	domain_note=(
		"A list of ComplaintStanding names, parallel to the two burden lists; "
		"order and repeats are kept."
	),
)


CONTRACTUALIST_INFORMED = PremiseDefinition(
	key="contractualist.informed",
	title="Informed agreement",
	description=(
		"Whether the agreement is based on the relevant information rather than "
		"superstition or false belief about the consequences."
	),
	semantics=(
		"The formula's first qualification. 'Informed agreement' excludes "
		"agreement based on superstition or false belief about the consequences "
		"of actions (What We Owe to Each Other, p. 153; 'Contractualism and "
		"Utilitarianism', p. 110). The case author supplies this judgment; the "
		"engine does not test anyone's information. False does not mean the "
		"principle is wrong; it means the contractualist test does not apply."
	),
	semantics_id="contractualist.informed.v1",
	owner="contractualist",
	value_type=BooleanType(),
	domain_note="True or false; false yields NOT_APPLICABLE.",
)


CONTRACTUALIST_UNFORCED = PremiseDefinition(
	key="contractualist.unforced",
	title="Unforced agreement",
	description=(
		"Whether the agreement is unforced, rather than the product of coercion "
		"or a weak bargaining position."
	),
	semantics=(
		"The formula's second qualification. 'Unforced' excludes not only "
		"coercion but also being forced to accept an agreement from a weak "
		"bargaining position (What We Owe to Each Other, p. 153; 'Contractualism "
		"and Utilitarianism', p. 110). The case author supplies this judgment. "
		"False does not mean the principle is wrong; it means the contractualist "
		"test does not apply."
	),
	semantics_id="contractualist.unforced.v1",
	owner="contractualist",
	value_type=BooleanType(),
	domain_note="True or false; false yields NOT_APPLICABLE.",
)


CONTRACTUALIST_GENERAL = PremiseDefinition(
	key="contractualist.general",
	title="General agreement",
	description=(
		"Whether the principle is offered for the general regulation of behavior, "
		"not as a one-off exception or a bargain addressed only to these parties."
	),
	semantics=(
		"The formula's third qualification. The agreement must be general: a "
		"basis for principles for the general regulation of behavior, not a "
		"particular exception framed for one case (What We Owe to Each Other, "
		"p. 153; 'Contractualism and Utilitarianism', p. 110). The case author "
		"supplies this judgment. False does not mean the principle is wrong; it "
		"means the supplied principle is not the kind of object the test "
		"assesses."
	),
	semantics_id="contractualist.general.v1",
	owner="contractualist",
	value_type=BooleanType(),
	domain_note="True or false; false yields NOT_APPLICABLE.",
)


CONTRACTUALIST_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	CONTRACTUALIST_PRINCIPLE,
	CONTRACTUALIST_ALTERNATIVE_PRINCIPLE,
	CONTRACTUALIST_OBJECTION_BURDENS,
	CONTRACTUALIST_ALTERNATIVE_BURDENS,
	CONTRACTUALIST_STANDING,
	CONTRACTUALIST_INFORMED,
	CONTRACTUALIST_UNFORCED,
	CONTRACTUALIST_GENERAL,
)


@dataclass(frozen=True, slots=True)
class ContractualistPremises:
	"""The typed view this engine reads, in binding order."""

	principle: str
	alternative_principle: str
	objection_burdens: tuple[int, ...]
	alternative_burdens: tuple[int, ...]
	standing: tuple[ComplaintStanding, ...]
	informed: bool
	unforced: bool
	general: bool


CONTRACTUALIST_CONTRACT = EngineContract(
	engine_id="contractualist",
	display_name="Contractualist",
	version="2",
	verdict_type=ContractualistMoralValue,
	premise_type=ContractualistPremises,
	bindings=(
		PremiseBinding(
			CONTRACTUALIST_PRINCIPLE,
			"principle",
			"The principle permitting the act, stated in general terms.",
		),
		PremiseBinding(
			CONTRACTUALIST_ALTERNATIVE_PRINCIPLE,
			"alternative_principle",
			"The best alternative principle against which rejection is tested.",
		),
		PremiseBinding(
			CONTRACTUALIST_OBJECTION_BURDENS,
			"objection_burdens",
			"Each affected person's burden under the permitting principle.",
		),
		PremiseBinding(
			CONTRACTUALIST_ALTERNATIVE_BURDENS,
			"alternative_burdens",
			"Each affected person's burden under the alternative principle.",
		),
		PremiseBinding(
			CONTRACTUALIST_STANDING,
			"standing",
			"Whether each person's objection is a personal complaint.",
		),
		PremiseBinding(
			CONTRACTUALIST_INFORMED,
			"informed",
			"Whether the agreement is informed rather than based on false belief.",
		),
		PremiseBinding(
			CONTRACTUALIST_UNFORCED,
			"unforced",
			"Whether the agreement is unforced rather than coerced.",
		),
		PremiseBinding(
			CONTRACTUALIST_GENERAL,
			"general",
			"Whether the principle is for the general regulation of behavior.",
		),
	),
)


class ContractualistEngine(MoralEngine[ContractualistPremises, ContractualistMoralValue]):
	"""Apply the simplified Scanlonian Complaint Model to one typed view.

	The engine does not read the action text. The case author's principle,
	alternative, per-person burdens, standing, and agreement qualifications
	carry the whole comparison.
	"""

	contract = CONTRACTUALIST_CONTRACT

	def evaluate_case(
		self, action: str, premises: ContractualistPremises
	) -> ContractualistMoralValue:
		"""Return the verdict the implemented contractualist test derives."""
		# The test's preconditions come first. An uninformed, forced, or ad hoc
		# agreement is not the contractualist test; the engine says so rather
		# than reading the failure as permission or as rejection. (Scanlon,
		# What We Owe to Each Other, p. 153.)
		if not premises.informed or not premises.unforced or not premises.general:
			return ContractualistMoralValue.NOT_APPLICABLE

		# A principle and an alternative must both be stated. Blank text is
		# not a comparison, and the engine does not invent the missing object.
		if not premises.principle.strip() or not premises.alternative_principle.strip():
			return ContractualistMoralValue.UNDETERMINED

		objections = premises.objection_burdens
		alternatives = premises.alternative_burdens
		standing = premises.standing

		# Entry i must refer to the same person in all three lists. An empty
		# list gives no one to compare, and a mismatch is a data error, not a
		# moral result.
		if not objections or not alternatives:
			return ContractualistMoralValue.UNDETERMINED
		if len(objections) != len(alternatives) or len(objections) != len(standing):
			return ContractualistMoralValue.UNDETERMINED

		# A burden is a cost, not a benefit. A negative entry is outside the
		# declared teaching scale; the engine will not turn it into a claim.
		for burden in objections:
			if burden < 0:
				return ContractualistMoralValue.UNDETERMINED
		for burden in alternatives:
			if burden < 0:
				return ContractualistMoralValue.UNDETERMINED

		# The comparison is made for persons with a personal complaint. If no
		# one has standing, the test has not been passed; it has not been made.
		standing_indices: list[int] = []
		for index, status in enumerate(standing):
			if status is ComplaintStanding.PERSONAL_COMPLAINT:
				standing_indices.append(index)
		if not standing_indices:
			return ContractualistMoralValue.UNDETERMINED

		# The strongest complaint any person has against the alternative is the
		# benchmark. It is taken over everyone affected by the alternative, not
		# only over the people with standing against the assessed principle:
		# Scanlon's test asks whether anyone has a complaint against the
		# alternative at least as strong as the objector's complaint against the
		# principle. A person who cannot object to the principle can still be
		# burdened by its alternative. This is a maximum, not a sum:
		# contractualism does not aggregate burdens across persons.
		alternative_max = max(alternatives)

		# A person can reasonably reject the principle when their complaint is
		# stronger than every complaint against the alternative. Equality is
		# not enough; the complaint must be stronger.
		for index in standing_indices:
			if objections[index] > alternative_max:
				return ContractualistMoralValue.UNJUSTIFIABLE

		return ContractualistMoralValue.JUSTIFIABLE


__all__ = [
	"CONTRACTUALIST_ALTERNATIVE_BURDENS",
	"CONTRACTUALIST_ALTERNATIVE_PRINCIPLE",
	"CONTRACTUALIST_CONTRACT",
	"CONTRACTUALIST_GENERAL",
	"CONTRACTUALIST_INFORMED",
	"CONTRACTUALIST_OBJECTION_BURDENS",
	"CONTRACTUALIST_PREMISE_DEFINITIONS",
	"CONTRACTUALIST_PRINCIPLE",
	"CONTRACTUALIST_STANDING",
	"CONTRACTUALIST_UNFORCED",
	"ComplaintStanding",
	"ContractualistEngine",
	"ContractualistMoralValue",
	"ContractualistPremises",
]
