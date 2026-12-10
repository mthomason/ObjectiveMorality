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
also states whether each person objects on their own behalf (standing) and
whether that objection is a reasonable basis for rejecting the principle, and
whether the agreement is informed, unforced, and general. Standing and
reasonableness are separate: a personal objection that is unreasonable or
irrelevant is excluded, so it is not called a reasonable rejection. These
premises make the test's preconditions explicit; the engine cannot measure or
discover them.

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
from typing import Mapping, Optional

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
from ..engine import EngineAssessment, MoralEngine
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
				"No person with a personal and reasonable objection has a complaint "
				"stronger than the strongest complaint against the alternative principle"
			)
		if self is ContractualistMoralValue.UNJUSTIFIABLE:
			return (
				"A person with a personal and reasonable objection has a complaint "
				"stronger than every complaint against the alternative; on the supplied "
				"reasonableness judgment the principle could reasonably be rejected"
			)
		if self is ContractualistMoralValue.UNDETERMINED:
			return (
				"The supplied premises do not determine whether a standing, reasonable "
				"objection defeats the principle"
			)
		return (
			"The contractualist test does not apply because the agreement is not "
			"informed, unforced, and general"
		)


class ComplaintStanding(MoralEnumBase):
	"""Whether a person's objection is a personal complaint on their own behalf."""

	PERSONAL_COMPLAINT = auto()
	NO_STANDING = auto()


class ComplaintReasonableness(MoralEnumBase):
	"""Whether a personal objection is a reasonable basis for rejecting a principle.

	``REASONABLE_BASIS`` means the objection is the kind of personal reason
	Scanlon's test compares: it concerns how the principle affects the person,
	and the case author judges that others similarly motivated could not
	dismiss it. ``NOT_A_REASONABLE_BASIS`` means the objection is personal but
	unreasonable or irrelevant to the comparison. Standing records who may
	object; reasonableness records whether the objection can ground rejection.
	The engine cannot assess reasonableness, so the case author supplies this
	judgment.
	"""

	REASONABLE_BASIS = auto()
	NOT_A_REASONABLE_BASIS = auto()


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


CONTRACTUALIST_OBJECTION_REASONABLENESS = PremiseDefinition(
	key="contractualist.objection_reasonableness",
	title="Reasonableness of each objection",
	description=(
		"Whether each person's objection is a reasonable basis for rejecting the "
		"principle, in the same entry order as the standing list."
	),
	semantics=(
		"One ComplaintReasonableness member per affected person. Scanlon's test "
		"asks whether a principle could reasonably be rejected, not whether "
		"anyone dislikes it: a person's complaint must have to do with how the "
		"principle affects them, and the rejection must be one others similarly "
		"motivated could not reasonably dismiss (What We Owe to Each Other, "
		"p. 229; SEP, 'Contractualism', section 3.1). REASONABLE_BASIS records "
		"that the objection is a reason of that kind; NOT_A_REASONABLE_BASIS "
		"records a personal but unreasonable or irrelevant objection, which is "
		"excluded from the rejection test. The engine cannot assess "
		"reasonableness; the case author supplies the judgment. Standing still "
		"governs who may object, and the alternative maximum still counts every "
		"person burdened by the alternative."
	),
	semantics_id="contractualist.objection_reasonableness.v1",
	owner="contractualist",
	value_type=ListType(EnumType(ComplaintReasonableness)),
	domain_note=(
		"A list of ComplaintReasonableness names, parallel to standing, the two "
		"burden lists, and the principle comparison."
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
	CONTRACTUALIST_OBJECTION_REASONABLENESS,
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
	objection_reasonableness: tuple[ComplaintReasonableness, ...]
	informed: bool
	unforced: bool
	general: bool


CONTRACTUALIST_CONTRACT = EngineContract(
	engine_id="contractualist",
	display_name="Contractualist",
	version="3",
	verdict_type=ContractualistMoralValue,
	premise_type=ContractualistPremises,
	evaluand=(
		"a principle permitting an action, compared with its best alternative "
		"under Scanlon's Complaint Model"
	),
	question=(
		"Could any affected person with a personal and reasonable objection "
		"reasonably reject the principle permitting the act, given the strongest "
		"complaint against the best alternative?"
	),
	interpretation_id="contractualist.scanlon-complaint-model.v3",
	maturity="preview",
	public_sources=(
		"Scanlon, What We Owe to Each Other (Belknap/Harvard, 1998), pp. 5, 153, 229-230, 239-240",
		"Scanlon, 'Contractualism and Utilitarianism' (1982), pp. 103-128",
		"Stanford Encyclopedia of Philosophy: 'Contractualism'",
	),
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
			CONTRACTUALIST_OBJECTION_REASONABLENESS,
			"objection_reasonableness",
			"Whether each personal objection is a reasonable basis for rejection.",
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


_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	binding.definition.key for binding in CONTRACTUALIST_CONTRACT.bindings
)

_SCANLON_SOURCES: tuple[str, ...] = (
	"Scanlon, What We Owe to Each Other (1998), p. 153 (the formula)",
	"Scanlon, What We Owe to Each Other (1998), p. 229 (the Complaint Model)",
	"Scanlon, What We Owe to Each Other (1998), pp. 229-230 (no aggregation)",
	"Scanlon, 'Contractualism and Utilitarianism' (1982), pp. 110-111",
)

_COMPARISON_LIMITATION = (
	"The case author supplies the reasonableness judgment and the common burden "
	"scale; the engine can assess neither."
)


def _join_findings(findings: list[str]) -> str:
	"""Join failed conditions into a readable phrase."""
	if len(findings) == 1:
		return findings[0]
	return ", ".join(findings[:-1]) + f", and {findings[-1]}"


def _unreasonable_objection_note(count: int) -> str:
	"""Describe excluded personal objections, if any."""
	if count == 0:
		return ""
	if count == 1:
		return (
			" One personal objection is recorded as not a reasonable basis and does "
			"not ground rejection."
		)
	return (
		f" {count} personal objections are recorded as not a reasonable basis and "
		"do not ground rejection."
	)


class ContractualistEngine(MoralEngine[ContractualistPremises, ContractualistMoralValue]):
	"""Apply the simplified Scanlonian Complaint Model to one typed view.

	The engine does not read the action text. The case author's principle,
	alternative, per-person burdens, standing, reasonableness, and agreement
	qualifications carry the whole comparison.
	"""

	contract = CONTRACTUALIST_CONTRACT

	def assess_case(self, action: str, premises: ContractualistPremises) -> EngineAssessment:
		"""Apply the Complaint Model and explain the branch taken."""
		# The test's preconditions come first. An uninformed, forced, or ad hoc
		# agreement is not the contractualist test; the engine says so rather
		# than reading the failure as permission or as rejection. (Scanlon,
		# What We Owe to Each Other, p. 153.)
		failed_preconditions: list[str] = []
		precondition_findings: list[str] = []
		if not premises.informed:
			failed_preconditions.append(CONTRACTUALIST_INFORMED.key)
			precondition_findings.append("the agreement is not informed")
		if not premises.unforced:
			failed_preconditions.append(CONTRACTUALIST_UNFORCED.key)
			precondition_findings.append("the agreement is not unforced")
		if not premises.general:
			failed_preconditions.append(CONTRACTUALIST_GENERAL.key)
			precondition_findings.append("the principle is not offered for general regulation")
		if failed_preconditions:
			return EngineAssessment(
				verdict=ContractualistMoralValue.NOT_APPLICABLE,
				branch_id="preconditions_not_applicable",
				explanation=(
					f"The contractualist test does not apply because "
					f"{_join_findings(precondition_findings)}. Scanlon's formula "
					"assesses principles for informed, unforced general agreement; a "
					"failed qualification is not a verdict that the principle is wrong "
					"or permissible."
				),
				decisive_premises=tuple(failed_preconditions),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_SCANLON_SOURCES,
				limitations=(
					"The qualifications are supplied booleans; the engine cannot inspect "
					"whether an agreement is informed, unforced, or general.",
				),
			)

		objections = premises.objection_burdens
		alternatives = premises.alternative_burdens
		standing = premises.standing
		reasonableness = premises.objection_reasonableness

		# A malformed comparison is a data problem, not a moral result. Collect
		# every problem so the explanation names what the case author must fix.
		malformed_keys: list[str] = []
		malformed_findings: list[str] = []
		if not premises.principle.strip():
			malformed_keys.append(CONTRACTUALIST_PRINCIPLE.key)
			malformed_findings.append("the permitting principle is blank")
		if not premises.alternative_principle.strip():
			malformed_keys.append(CONTRACTUALIST_ALTERNATIVE_PRINCIPLE.key)
			malformed_findings.append("the alternative principle is blank")
		if not objections or not alternatives:
			malformed_keys.extend(
				(
					CONTRACTUALIST_OBJECTION_BURDENS.key,
					CONTRACTUALIST_ALTERNATIVE_BURDENS.key,
				)
			)
			malformed_findings.append("a burden list is empty")
		if (
			len(objections) != len(alternatives)
			or len(objections) != len(standing)
			or len(objections) != len(reasonableness)
		):
			malformed_keys.extend(
				(
					CONTRACTUALIST_OBJECTION_BURDENS.key,
					CONTRACTUALIST_ALTERNATIVE_BURDENS.key,
					CONTRACTUALIST_STANDING.key,
					CONTRACTUALIST_OBJECTION_REASONABLENESS.key,
				)
			)
			malformed_findings.append(
				"the burden, standing, and reasonableness lists are not parallel"
			)
		if any(burden < 0 for burden in objections):
			malformed_keys.append(CONTRACTUALIST_OBJECTION_BURDENS.key)
			malformed_findings.append("an objection burden is negative")
		if any(burden < 0 for burden in alternatives):
			malformed_keys.append(CONTRACTUALIST_ALTERNATIVE_BURDENS.key)
			malformed_findings.append("an alternative burden is negative")
		if malformed_keys:
			return EngineAssessment(
				verdict=ContractualistMoralValue.UNDETERMINED,
				branch_id="malformed_comparison",
				explanation=(
					f"The comparison cannot be made: {_join_findings(malformed_findings)}. "
					"The engine does not invent a principle, an alternative, or a "
					"parallel set of personal entries."
				),
				decisive_premises=tuple(dict.fromkeys(malformed_keys)),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_SCANLON_SOURCES,
				limitations=(_COMPARISON_LIMITATION,),
			)

		# The comparison is made for persons with a personal complaint. If no
		# one has standing, the test has not been passed; it has not been made.
		standing_indices: list[int] = []
		for index, status in enumerate(standing):
			if status is ComplaintStanding.PERSONAL_COMPLAINT:
				standing_indices.append(index)
		if not standing_indices:
			return EngineAssessment(
				verdict=ContractualistMoralValue.UNDETERMINED,
				branch_id="no_standing_objector",
				explanation=(
					"No entry records a personal complaint. Standing governs who may "
					"object, so the complaint comparison has not been made; this is not "
					"a finding that the principle is justifiable."
				),
				decisive_premises=(CONTRACTUALIST_STANDING.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_SCANLON_SOURCES,
				limitations=(_COMPARISON_LIMITATION,),
			)

		# Only a personal objection that the case author records as a reasonable
		# basis can ground rejection. A personal but unreasonable or irrelevant
		# objection is excluded; standing alone is not enough.
		reasonable_indices: list[int] = []
		for index in standing_indices:
			if reasonableness[index] is ComplaintReasonableness.REASONABLE_BASIS:
				reasonable_indices.append(index)
		if not reasonable_indices:
			return EngineAssessment(
				verdict=ContractualistMoralValue.JUSTIFIABLE,
				branch_id="no_reasonable_objection",
				explanation=(
					"The entries record personal complaints, but every one is marked "
					"NOT_A_REASONABLE_BASIS. An unreasonable or irrelevant objection "
					"cannot ground reasonable rejection, so the principle survives the "
					"supplied complaint test. This is a determination for the principle, "
					"not an absence of a comparison."
				),
				decisive_premises=(
					CONTRACTUALIST_STANDING.key,
					CONTRACTUALIST_OBJECTION_REASONABLENESS.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_SCANLON_SOURCES,
				limitations=(_COMPARISON_LIMITATION,),
			)

		# The strongest complaint any person has against the alternative is the
		# benchmark. It is taken over everyone affected by the alternative, not
		# only over the people with standing against the assessed principle:
		# Scanlon's test asks whether anyone has a complaint against the
		# alternative at least as strong as the objector's complaint against the
		# principle. A person who cannot object to the principle can still be
		# burdened by its alternative. This is a maximum, not a sum:
		# contractualism does not aggregate burdens across persons.
		alternative_max = max(alternatives)

		# A person can reasonably reject the principle when their reasonable
		# complaint is stronger than every complaint against the alternative.
		# Equality is not enough; the complaint must be stronger.
		strongest_index: Optional[int] = None
		for index in reasonable_indices:
			if objections[index] > alternative_max:
				if strongest_index is None or objections[index] > objections[strongest_index]:
					strongest_index = index
		if strongest_index is not None:
			return EngineAssessment(
				verdict=ContractualistMoralValue.UNJUSTIFIABLE,
				branch_id="reasonable_rejection",
				explanation=(
					f"The person at entry {strongest_index + 1} has a personal and "
					f"reasonable objection of {objections[strongest_index]}, stronger "
					f"than the strongest burden under the alternative "
					f"({alternative_max}). No other person's complaint against the "
					"alternative is as strong, so the principle could reasonably be "
					"rejected on the supplied premises."
					+ _unreasonable_objection_note(len(standing_indices) - len(reasonable_indices))
				),
				decisive_premises=(
					CONTRACTUALIST_OBJECTION_BURDENS.key,
					CONTRACTUALIST_ALTERNATIVE_BURDENS.key,
					CONTRACTUALIST_STANDING.key,
					CONTRACTUALIST_OBJECTION_REASONABLENESS.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_SCANLON_SOURCES,
				limitations=(
					_COMPARISON_LIMITATION,
					"The alternative maximum counts every affected person, including "
					"those without standing against the principle.",
				),
			)

		return EngineAssessment(
			verdict=ContractualistMoralValue.JUSTIFIABLE,
			branch_id="no_reasonable_rejection",
			explanation=(
				f"No person with a personal and reasonable objection has a complaint "
				f"stronger than the strongest burden under the alternative "
				f"({alternative_max}). The principle survives the Complaint Model "
				"comparison."
				+ _unreasonable_objection_note(len(standing_indices) - len(reasonable_indices))
			),
			decisive_premises=(
				CONTRACTUALIST_OBJECTION_BURDENS.key,
				CONTRACTUALIST_ALTERNATIVE_BURDENS.key,
				CONTRACTUALIST_STANDING.key,
				CONTRACTUALIST_OBJECTION_REASONABLENESS.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_SCANLON_SOURCES,
			limitations=(
				_COMPARISON_LIMITATION,
				"Equality is not rejection: a complaint must be strictly stronger "
				"than every complaint against the alternative.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a not-applicable finding fixed by a supplied precondition.

		The agreement qualifications are checked before the comparison, so a
		supplied false qualification decides the case regardless of the
		principle, the burdens, or the other qualifications.
		"""
		failed: list[str] = []
		if supplied.get(CONTRACTUALIST_INFORMED.key) is False:
			failed.append(CONTRACTUALIST_INFORMED.key)
		if supplied.get(CONTRACTUALIST_UNFORCED.key) is False:
			failed.append(CONTRACTUALIST_UNFORCED.key)
		if supplied.get(CONTRACTUALIST_GENERAL.key) is False:
			failed.append(CONTRACTUALIST_GENERAL.key)
		if not failed:
			return None
		return EngineAssessment(
			verdict=ContractualistMoralValue.NOT_APPLICABLE,
			branch_id="preconditions_not_applicable_sufficient_subset",
			explanation=(
				"A supplied agreement qualification is false. The qualifications are "
				"checked before the complaint comparison, so the remaining premises "
				"cannot make the contractualist test apply."
			),
			decisive_premises=tuple(failed),
			considered_premises=tuple(failed),
			sources=_SCANLON_SOURCES,
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)


__all__ = [
	"CONTRACTUALIST_ALTERNATIVE_BURDENS",
	"CONTRACTUALIST_ALTERNATIVE_PRINCIPLE",
	"CONTRACTUALIST_CONTRACT",
	"CONTRACTUALIST_GENERAL",
	"CONTRACTUALIST_INFORMED",
	"CONTRACTUALIST_OBJECTION_BURDENS",
	"CONTRACTUALIST_OBJECTION_REASONABLENESS",
	"CONTRACTUALIST_PREMISE_DEFINITIONS",
	"CONTRACTUALIST_PRINCIPLE",
	"CONTRACTUALIST_STANDING",
	"CONTRACTUALIST_UNFORCED",
	"ComplaintReasonableness",
	"ComplaintStanding",
	"ContractualistEngine",
	"ContractualistMoralValue",
	"ContractualistPremises",
]
