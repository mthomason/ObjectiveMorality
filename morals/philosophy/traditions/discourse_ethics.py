#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Discourse ethics (Habermas): a norm-justification assessment, not an act verdict.

Habermas's principle (D) states that "only those action norms are valid to
which all possibly affected persons could agree as participants in rational
discourse." Principle (U) asks whether all affected can accept the
consequences and side effects of the norm's general observance for the
satisfaction of everyone's interests, and whether those consequences are
preferred to known alternatives. The discourse rules require inclusion of
every competent speaker, freedom to question and assert, freedom to express
needs, and the absence of internal or external coercion.

This engine therefore assesses a norm, not a token act. An act is assessed
only as falling under a norm. The engine asks whether the premises supplied
for that norm describe a valid discursive test and whether the norm could be
accepted by all affected. It does not run a discourse, simulate an ideal
speech situation, count votes, or generate a norm. Every premise is
assessor-supplied: the engine cannot discover who is affected, whether a
discourse was inclusive, or whether a rejection is reasoned. The first-pass
contract also bound a free-text norm description. The rule never read it, and
an audit label cannot change a verdict, so version 2 does not bind it; the
norm is named by the case's action text, and ``norm_description`` remains
public vocabulary for records.

Two distinctions carry the interpretation:

* If inclusion, equal standing, freedom to question, or non-coercion is
  absent, the engine returns ``DISCOURSE_CONDITIONS_UNMET``. A coerced or
  exclusionary process invalidates the test; it is not evidence that the
  norm is unjustified.
* If a valid test yields a reasoned rejection that is generalizable and
  reciprocal, the engine returns ``DISCURSIVELY_UNJUSTIFIED``. A bare
  rejection, or a self-serving rejection whose reason is not shown to apply
  to everyone affected, leaves the justification underdetermined: (U) asks
  whether all affected could accept the norm, not whether one person objects.
* If the consequences of general observance are not preferred to those of a
  known alternative, the norm fails the comparative clause of (U) and is
  ``DISCURSIVELY_UNJUSTIFIED`` even when everyone accepts it. A checklist
  that only records that consequences and alternatives were considered is
  not enough.

Habermas also distinguishes the justification of a norm from its application
to a situation. The engine keeps that distinction: a justified norm whose
application is contested returns ``APPLICATION_UNCERTAIN`` rather than
reopening the norm's justification. The application layer is provisional;
the detailed theory of application discourse is not implemented.

The formulations of (D) and (U) are checked against *Moral Consciousness and
Communicative Action* (trans. Lenhardt and Nicholsen, 1990), pp. 65-66. The
distinction between a practical discourse about a common interest and a fair
compromise among particular interests is Habermas's, ibid., pp. 72-73. The
justification/application distinction follows Habermas's 1988 Howison
lectures. Forst's right to justification and Apel's transcendental pragmatics
are rival extensions, not the rule implemented here.
"""

from dataclasses import dataclass
from enum import auto
from typing import Optional

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
	TextType,
)
from ..engine import EngineAssessment, MoralEngine
from ..values import JudgmentStatus, MoralValue, PhilosophicalMoralValue


class Acceptability(MoralEnumBase):
	"""The assessor's judgment about acceptance by all affected.

	This is not a vote count. A bare rejection without an articulated reason
	is not yet a discursive objection. An articulated rejection blocks the
	claim that all affected could accept the norm only when its reason is
	generalizable and reciprocal: the rejector claims no exception and does
	not impose a non-generalizable burden on others. A single self-serving
	rejection is not a failure of (U).

	``ALL_ACCEPT_COMPROMISE`` records the case in which every affected person
	accepts a fair balance of their particular interests, but no common
	interest has been established. Habermas distinguishes a practical
	discourse about a common interest from the negotiation of a compromise;
	a fair compromise can be legitimate without being a discursively justified
	moral norm.
	"""

	ALL_ACCEPT = auto()
	ALL_ACCEPT_COMPROMISE = auto()
	SOME_REJECT_WITH_GENERALIZABLE_REASON = auto()
	SOME_REJECT_WITH_REASON = auto()
	SOME_REJECT_NO_REASON = auto()
	UNTESTED = auto()


class DiscourseMoralValue(PhilosophicalMoralValue):
	"""What this reading of discourse ethics can conclude about a norm."""

	DISCURSIVELY_JUSTIFIED = auto()
	DISCURSIVELY_UNJUSTIFIED = auto()
	DISCOURSE_CONDITIONS_UNMET = auto()
	JUSTIFICATION_UNDERDETERMINED = auto()
	APPLICATION_UNCERTAIN = auto()
	NO_NORMATIVE_CLAIM = auto()

	def judgment_status(self) -> JudgmentStatus:
		"""Classify the discourse verdict without treating every outcome as a finding.

		NO_NORMATIVE_CLAIM is a non-application: no one else is affected.
		DISCOURSE_CONDITIONS_UNMET and APPLICATION_UNCERTAIN report that the
		available discourse or application evidence cannot settle the judgment.
		JUSTIFICATION_UNDERDETERMINED reports no established justification.
		"""
		if self is DiscourseMoralValue.NO_NORMATIVE_CLAIM:
			return JudgmentStatus.INAPPLICABLE
		if self is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED:
			return JudgmentStatus.UNDETERMINED
		if self in (
			DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET,
			DiscourseMoralValue.APPLICATION_UNCERTAIN,
		):
			return JudgmentStatus.INSUFFICIENT_INFORMATION
		return JudgmentStatus.DETERMINATE

	def to_core(self) -> MoralValue:
		"""Map the discourse verdict to the shared comparison scale."""
		if self is DiscourseMoralValue.DISCURSIVELY_JUSTIFIED:
			return MoralValue.GOOD
		if self is DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe what the rule concluded in one sentence."""
		if self is DiscourseMoralValue.DISCURSIVELY_JUSTIFIED:
			return (
				"The norm could be accepted by all affected under valid discourse "
				"conditions, and its consequences are preferred to known alternatives"
			)
		if self is DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED:
			return (
				"A generalizable reasoned rejection or a less-preferred consequence "
				"set defeats the norm's claim to universal acceptability"
			)
		if self is DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET:
			return (
				"Inclusion, equal standing, freedom to question, or non-coercion is "
				"absent; no valid discursive test occurred"
			)
		if self is DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED:
			return (
				"Acceptability is untested, consequences or alternatives are "
				"unconsidered, or a rejection lacks a generalizable articulated "
				"reason"
			)
		if self is DiscourseMoralValue.APPLICATION_UNCERTAIN:
			return (
				"The norm is discursively justified, but its application to this "
				"situation is contested"
			)
		return "The norm affects no one other than the agent; there is no discourse claim to test"


DISCOURSE_NORM_DESCRIPTION = PremiseDefinition(
	key="discourse_ethics.norm_description",
	title="Norm under assessment",
	description=(
		"The action norm under which the action falls, stated in general form by the assessor."
	),
	semantics=(
		"The norm, not a token action. This premise is for audit and explanation; "
		"the verdict rule does not read it. An act is assessed only as falling "
		"under a norm, so the case states the norm through its action text. The "
		"first-pass contract bound this free-text label; because it could not "
		"change a verdict, version 2 does not read it."
	),
	semantics_id="discourse_ethics.norm_description.v2",
	owner="discourse_ethics",
	value_type=TextType(),
	domain_note="Free text naming the general action norm. Not bound by the current contract.",
	version="2",
)

DISCOURSE_AFFECTS_OTHERS = PremiseDefinition(
	key="discourse_ethics.affects_others",
	title="Affects others",
	description="Whether the norm affects anyone other than the agent.",
	semantics=(
		"True when the norm's general observance can be expected to change the "
		"situation of at least one person other than the agent. False when no one "
		"else is affected. The assessor supplies this judgment; the engine cannot "
		"discover affected parties from the action text."
	),
	semantics_id="discourse_ethics.affects_others.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_AFFECTED_INCLUDED = PremiseDefinition(
	key="discourse_ethics.affected_included",
	title="All affected included",
	description="Whether every possibly affected person is included in the discourse.",
	semantics=(
		"True when every person who would be affected by the norm's general "
		"observance is included in the discourse that tests it. This is discourse "
		"rule (1): every subject with the competence to speak and act is allowed "
		"to take part. The assessor supplies this judgment."
	),
	semantics_id="discourse_ethics.affected_included.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_EQUAL_STANDING = PremiseDefinition(
	key="discourse_ethics.equal_standing",
	title="Equal standing",
	description=(
		"Whether participants have equal standing to question, assert, and express their needs."
	),
	semantics=(
		"True when no participant's contribution is discounted because of status, "
		"dependence, wealth, or bargaining power. Inclusion without equal standing "
		"is not yet a discourse among equals; the assessor supplies this judgment."
	),
	semantics_id="discourse_ethics.equal_standing.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_FREEDOM_TO_QUESTION = PremiseDefinition(
	key="discourse_ethics.freedom_to_question",
	title="Freedom to question and assert",
	description=(
		"Whether participants may question any assertion, introduce any assertion, "
		"and express their attitudes, desires, and needs."
	),
	semantics=(
		"True when discourse rule (2) is satisfied: everyone may question any "
		"assertion, introduce any assertion, and express attitudes, desires, and "
		"needs. The assessor supplies this judgment."
	),
	semantics_id="discourse_ethics.freedom_to_question.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_COERCION_ABSENT = PremiseDefinition(
	key="discourse_ethics.coercion_absent",
	title="Coercion absent",
	description="Whether internal or external coercion is absent from the discourse.",
	semantics=(
		"True when no threat, manipulation, or structural dependence prevents a "
		"participant from exercising the rights in rules (1) and (2). This is "
		"discourse rule (3). A coerced agreement is not a discursive consensus; "
		"the assessor supplies this judgment."
	),
	semantics_id="discourse_ethics.coercion_absent.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_CONSEQUENCES_CONSIDERED = PremiseDefinition(
	key="discourse_ethics.consequences_considered",
	title="Consequences of general observance considered",
	description=(
		"Whether the foreseeable consequences and side effects of the norm's "
		"general observance for everyone's interests have been considered."
	),
	semantics=(
		"True when the discourse has considered the consequences and side effects "
		"that general observance can be anticipated to have for the satisfaction "
		"of everyone's interests. This is the first clause of principle (U); the "
		"assessor supplies this judgment."
	),
	semantics_id="discourse_ethics.consequences_considered.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_ALTERNATIVES_CONSIDERED = PremiseDefinition(
	key="discourse_ethics.alternatives_considered",
	title="Known alternatives considered",
	description=(
		"Whether the known alternative possibilities have been considered and "
		"compared with the norm under assessment."
	),
	semantics=(
		"True when the consequences of the norm's general observance have been "
		"compared with those of known alternatives. This is the comparative clause "
		"of principle (U); the assessor supplies this judgment."
	),
	semantics_id="discourse_ethics.alternatives_considered.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)

DISCOURSE_CONSEQUENCES_PREFERRED = PremiseDefinition(
	key="discourse_ethics.consequences_preferred",
	title="Consequences preferred to known alternatives",
	description=(
		"Whether the consequences of the norm's general observance are preferred "
		"to those of known alternative possibilities."
	),
	semantics=(
		"Read only after consequences_considered and alternatives_considered are "
		"both true. True when the assessor judges that the consequences of "
		"general observance for everyone's interests are preferred to those of "
		"the known alternatives; this supplies the comparative clause of (U). "
		"False when a known alternative is preferred, so the norm fails (U) even "
		"if everyone could accept it. This is a comparative judgment, not a vote "
		"count."
	),
	semantics_id="discourse_ethics.consequences_preferred.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DISCOURSE_ACCEPTABILITY = PremiseDefinition(
	key="discourse_ethics.acceptability",
	title="Acceptability among all affected",
	description=(
		"The state of acceptability of the norm among all affected persons, as "
		"judged by the assessor."
	),
	semantics=(
		"The assessor's judgment, not a vote count. ALL_ACCEPT means every affected "
		"person could accept the norm under the stated conditions as a norm "
		"expressing a common interest. ALL_ACCEPT_COMPROMISE means every affected "
		"person accepts a fair balance of their particular interests, but no "
		"common interest has been established; Habermas distinguishes a practical "
		"discourse about a common interest from the negotiation of a compromise. "
		"SOME_REJECT_WITH_GENERALIZABLE_REASON means at least one affected person "
		"rejects it with an articulated reason that is generalizable and "
		"reciprocal; that rejection defeats the claim that all affected could "
		"accept the norm. SOME_REJECT_WITH_REASON means at least one rejects it "
		"with an articulated reason whose generalizability or reciprocity is not "
		"established; a single self-serving objection is not a failure of (U), so "
		"the justification remains underdetermined. SOME_REJECT_NO_REASON means at "
		"least one rejects it without an articulated reason. UNTESTED means no "
		"acceptability assessment has been supplied."
	),
	semantics_id="discourse_ethics.acceptability.v3",
	owner="discourse_ethics",
	value_type=EnumType(Acceptability),
	domain_note=(
		"One of ALL_ACCEPT, ALL_ACCEPT_COMPROMISE, "
		"SOME_REJECT_WITH_GENERALIZABLE_REASON, SOME_REJECT_WITH_REASON, "
		"SOME_REJECT_NO_REASON, or UNTESTED."
	),
)

DISCOURSE_APPLICATION_CONTESTED = PremiseDefinition(
	key="discourse_ethics.application_contested",
	title="Application contested",
	description=("Whether applying the already-justified norm to this situation is contested."),
	semantics=(
		"True when the norm is justified in general but it is disputed which norm "
		"applies, or how it applies, in this situation. Habermas distinguishes "
		"justification from application and calls for a separate application "
		"discourse. The assessor supplies this judgment; the application layer is "
		"provisional in this engine."
	),
	semantics_id="discourse_ethics.application_contested.v1",
	owner="discourse_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)


@dataclass(frozen=True, slots=True)
class DiscourseEthicsPremises:
	"""The ten assessor-supplied judgments this engine reads, in binding order."""

	affects_others: bool
	affected_included: bool
	equal_standing: bool
	freedom_to_question: bool
	coercion_absent: bool
	consequences_considered: bool
	alternatives_considered: bool
	consequences_preferred: bool
	acceptability: Acceptability
	application_contested: bool


DISCOURSE_ETHICS_CONTRACT = EngineContract(
	engine_id="discourse_ethics",
	display_name="Discourse Ethics (Habermas)",
	version="4",
	verdict_type=DiscourseMoralValue,
	premise_type=DiscourseEthicsPremises,
	evaluand="an action norm under which an action falls",
	question=(
		"Could all possibly affected persons accept the norm's general observance, "
		"with its consequences preferred to known alternatives, under conditions "
		"of rational discourse?"
	),
	interpretation_id="discourse.habermas-norm-justification.v4",
	maturity="defensible-with-limitations",
	public_sources=(
		"Habermas, Moral Consciousness and Communicative Action (1990), pp. 65-66, 72-73",
		"Habermas, 'The Concept of Practical Reason', Howison Lecture (1988)",
		"Stanford Encyclopedia of Philosophy, 'Jürgen Habermas', sections 3.1-3.4",
		"Forst, 'The Justification of Basic Rights' (2016), pp. 7-14",
	),
	bindings=(
		PremiseBinding(
			DISCOURSE_AFFECTS_OTHERS,
			"affects_others",
			"Whether the norm has any affected party other than the agent.",
		),
		PremiseBinding(
			DISCOURSE_AFFECTED_INCLUDED,
			"affected_included",
			"Discourse rule (1): all possibly affected persons are included.",
		),
		PremiseBinding(
			DISCOURSE_EQUAL_STANDING,
			"equal_standing",
			"Participants can question and assert with equal standing.",
		),
		PremiseBinding(
			DISCOURSE_FREEDOM_TO_QUESTION,
			"freedom_to_question",
			"Discourse rule (2): freedom to question, assert, and express needs.",
		),
		PremiseBinding(
			DISCOURSE_COERCION_ABSENT,
			"coercion_absent",
			"Discourse rule (3): no internal or external coercion.",
		),
		PremiseBinding(
			DISCOURSE_CONSEQUENCES_CONSIDERED,
			"consequences_considered",
			"Principle (U): consequences of general observance considered.",
		),
		PremiseBinding(
			DISCOURSE_ALTERNATIVES_CONSIDERED,
			"alternatives_considered",
			"Principle (U): known alternatives considered.",
		),
		PremiseBinding(
			DISCOURSE_CONSEQUENCES_PREFERRED,
			"consequences_preferred",
			"Principle (U): consequences of general observance preferred to known alternatives.",
		),
		PremiseBinding(
			DISCOURSE_ACCEPTABILITY,
			"acceptability",
			"The assessor's acceptability judgment, not a vote count.",
		),
		PremiseBinding(
			DISCOURSE_APPLICATION_CONTESTED,
			"application_contested",
			"Whether applying a justified norm to this situation is contested.",
		),
	),
)


_DISCOURSE_SOURCES: tuple[str, ...] = (
	"Habermas, Moral Consciousness and Communicative Action (1990), pp. 65-66, 72-73",
	"Habermas, 'The Concept of Practical Reason', Howison Lecture (1988)",
	"Stanford Encyclopedia of Philosophy, 'Jürgen Habermas', sections 3.1-3.4",
	"Forst, 'The Justification of Basic Rights' (2016), pp. 7-14",
)

_DISCOURSE_LIMITATIONS: tuple[str, ...] = (
	"The engine cannot run a discourse, test the generalizability of a reason, or "
	"discover who is affected; its verdict is only as good as the assessor's "
	"premises.",
	"The application layer is provisional; the detailed theory of application "
	"discourse is not implemented.",
)

_ALL_DISCOURSE_PREMISES: tuple[str, ...] = (
	DISCOURSE_AFFECTS_OTHERS.key,
	DISCOURSE_AFFECTED_INCLUDED.key,
	DISCOURSE_EQUAL_STANDING.key,
	DISCOURSE_FREEDOM_TO_QUESTION.key,
	DISCOURSE_COERCION_ABSENT.key,
	DISCOURSE_CONSEQUENCES_CONSIDERED.key,
	DISCOURSE_ALTERNATIVES_CONSIDERED.key,
	DISCOURSE_CONSEQUENCES_PREFERRED.key,
	DISCOURSE_ACCEPTABILITY.key,
	DISCOURSE_APPLICATION_CONTESTED.key,
)

_CONDITION_PREMISES: tuple[str, ...] = (
	DISCOURSE_AFFECTED_INCLUDED.key,
	DISCOURSE_EQUAL_STANDING.key,
	DISCOURSE_FREEDOM_TO_QUESTION.key,
	DISCOURSE_COERCION_ABSENT.key,
)

_COMPARATIVE_PREMISES: tuple[str, ...] = (
	DISCOURSE_CONSEQUENCES_CONSIDERED.key,
	DISCOURSE_ALTERNATIVES_CONSIDERED.key,
	DISCOURSE_CONSEQUENCES_PREFERRED.key,
	DISCOURSE_ACCEPTABILITY.key,
)


class DiscourseEthicsEngine(MoralEngine[DiscourseEthicsPremises, DiscourseMoralValue]):
	"""Evaluate whether an action norm could be accepted under (D) and (U).

	The action text and the audit-only norm description are deliberately unread;
	the assessor-supplied judgments carry the discursive test. A reasoned
	rejection defeats the norm only when its reason is generalizable and
	reciprocal, and a norm is justified only when its consequences are preferred
	to those of known alternatives.
	"""

	contract = DISCOURSE_ETHICS_CONTRACT

	def assess_case(
		self,
		action: str,
		premises: DiscourseEthicsPremises,
	) -> EngineAssessment:
		"""Apply the declared reading and explain the branch that decided it."""
		# 1. A norm that affects no one else raises no discourse claim. The
		# engine does not manufacture a normative question where there is none.
		if not premises.affects_others:
			return self._assessment(
				DiscourseMoralValue.NO_NORMATIVE_CLAIM,
				"no_other_affected_party",
				"The norm affects no one other than the agent, so there is no "
				"claim of universal acceptability for a discourse to test.",
				(DISCOURSE_AFFECTS_OTHERS.key,),
			)

		# 2. The discourse rules are gates. If they fail, no valid test
		# occurred, so the engine must not say the norm is unjustified. This
		# is the central Habermasian distinction in the rule.
		if not premises.affected_included:
			return self._assessment(
				DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET,
				"affected_not_included",
				"At least one possibly affected person is not included in the "
				"discourse. An exclusionary process invalidates the test; it is "
				"not evidence that the norm itself is unjustified.",
				(DISCOURSE_AFFECTED_INCLUDED.key,),
				_CONDITION_PREMISES,
			)
		if not premises.equal_standing:
			return self._assessment(
				DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET,
				"unequal_standing",
				"Participants do not have equal standing to question, assert, and "
				"express their needs. The test is not a discourse among equals, so "
				"its outcome cannot establish the norm's justification.",
				(DISCOURSE_EQUAL_STANDING.key,),
				_CONDITION_PREMISES,
			)
		if not premises.freedom_to_question:
			return self._assessment(
				DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET,
				"freedom_to_question_absent",
				"Participants may not question every assertion, introduce "
				"assertions, or express their needs. Discourse rule (2) fails, so "
				"no valid test occurred.",
				(DISCOURSE_FREEDOM_TO_QUESTION.key,),
				_CONDITION_PREMISES,
			)
		if not premises.coercion_absent:
			return self._assessment(
				DiscourseMoralValue.DISCOURSE_CONDITIONS_UNMET,
				"coercion_present",
				"Internal or external coercion prevented at least one participant "
				"from exercising the rights of discourse. A coerced agreement is "
				"not a discursive consensus, so no valid test occurred.",
				(DISCOURSE_COERCION_ABSENT.key,),
				_CONDITION_PREMISES,
			)

		# 3. An untested norm, or one whose consequences and alternatives were
		# not considered, has not yet been justified. The engine reports the
		# gap rather than treating silence as consent.
		if premises.acceptability is Acceptability.UNTESTED:
			return self._assessment(
				DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED,
				"acceptability_untested",
				"No acceptability assessment has been supplied. Silence is not "
				"consent, so the norm's justification remains underdetermined.",
				(DISCOURSE_ACCEPTABILITY.key,),
				_COMPARATIVE_PREMISES,
			)
		if not premises.consequences_considered:
			return self._assessment(
				DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED,
				"consequences_not_considered",
				"The foreseeable consequences of general observance for everyone's "
				"interests were not considered. Principle (U) has not been applied, "
				"so the justification remains open.",
				(DISCOURSE_CONSEQUENCES_CONSIDERED.key,),
				_COMPARATIVE_PREMISES,
			)
		if not premises.alternatives_considered:
			return self._assessment(
				DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED,
				"alternatives_not_considered",
				"Known alternative possibilities were not considered. The "
				"comparative clause of (U) cannot be assessed, so the "
				"justification remains open.",
				(DISCOURSE_ALTERNATIVES_CONSIDERED.key,),
				_COMPARATIVE_PREMISES,
			)

		# 4. A norm whose consequences are worse than a known alternative fails
		# the comparative clause of (U), even if everyone could accept it.
		if not premises.consequences_preferred:
			return self._assessment(
				DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED,
				"consequences_not_preferred_to_alternatives",
				"The consequences of the norm's general observance are not "
				"preferred to those of a known alternative. Principle (U) requires "
				"the consequences to be preferred, so universal acceptance alone "
				"does not justify the norm.",
				(
					DISCOURSE_CONSEQUENCES_PREFERRED.key,
					DISCOURSE_ALTERNATIVES_CONSIDERED.key,
				),
				_COMPARATIVE_PREMISES,
			)

		# 5. A fair compromise among particular interests is not yet a
		# discursively justified moral norm. Habermas distinguishes the common
		# interest established in a practical discourse from the balance of
		# particular interests negotiated in a compromise. The compromise may be
		# legitimate, but it does not establish the norm's moral validity.
		if premises.acceptability is Acceptability.ALL_ACCEPT_COMPROMISE:
			return self._assessment(
				DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED,
				"fair_compromise_not_common_interest",
				"Every affected person accepts a fair balance of their particular "
				"interests, but no common interest has been established. Habermas "
				"distinguishes a practical discourse about a common interest from "
				"the negotiation of a compromise: a fair compromise can be "
				"legitimate without being a discursively justified moral norm. A "
				"practical discourse about the common interest remains necessary.",
				(DISCOURSE_ACCEPTABILITY.key,),
				_COMPARATIVE_PREMISES,
			)

		# 6. A reasoned rejection defeats the claim that all affected could
		# accept the norm only when the reason is generalizable and reciprocal.
		# The majority does not decide, and neither does a single self-serving
		# objection.
		if premises.acceptability is Acceptability.SOME_REJECT_WITH_GENERALIZABLE_REASON:
			return self._assessment(
				DiscourseMoralValue.DISCURSIVELY_UNJUSTIFIED,
				"generalizable_reasoned_rejection",
				"At least one affected person rejects the norm with a reason that "
				"is generalizable and reciprocal. That reason bears on whether all "
				"affected could accept the norm, so the norm cannot claim the "
				"universal acceptability (U) requires.",
				(DISCOURSE_ACCEPTABILITY.key,),
				_COMPARATIVE_PREMISES,
			)
		if premises.acceptability is Acceptability.SOME_REJECT_WITH_REASON:
			return self._assessment(
				DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED,
				"reasoned_rejection_not_generalizable",
				"At least one affected person rejects the norm with an articulated "
				"reason, but the reason is not shown to be generalizable or "
				"reciprocal. A single self-serving objection is not a failure of "
				"(U), so the justification remains underdetermined.",
				(DISCOURSE_ACCEPTABILITY.key,),
				_COMPARATIVE_PREMISES,
			)

		# 7. A bare rejection has not yet entered the space of reasons. It
		# blocks a claim of consensus, but it does not establish injustice.
		if premises.acceptability is Acceptability.SOME_REJECT_NO_REASON:
			return self._assessment(
				DiscourseMoralValue.JUSTIFICATION_UNDERDETERMINED,
				"bare_rejection",
				"At least one affected person rejects the norm without an "
				"articulated reason. The rejection blocks a claim of consensus, "
				"but it does not establish that the norm is unjustified.",
				(DISCOURSE_ACCEPTABILITY.key,),
				_COMPARATIVE_PREMISES,
			)

		# 8. The norm is justified in general, but its application here is
		# contested. The engine flags the application without reopening the
		# justification.
		if premises.application_contested:
			return self._assessment(
				DiscourseMoralValue.APPLICATION_UNCERTAIN,
				"justified_norm_application_contested",
				"The norm is justified in general, but its application to this "
				"situation is contested. The engine flags the application problem "
				"without reopening the norm's justification.",
				(DISCOURSE_APPLICATION_CONTESTED.key,),
			)

		# 9. Every affected person could accept the norm, the conditions of a
		# valid discourse are met, and the consequences are preferred to known
		# alternatives.
		return self._assessment(
			DiscourseMoralValue.DISCURSIVELY_JUSTIFIED,
			"norm_justified_under_discourse",
			"Every affected person could accept the norm under valid discourse "
			"conditions, and the consequences of general observance are preferred "
			"to those of known alternatives.",
			(
				DISCOURSE_ACCEPTABILITY.key,
				DISCOURSE_CONSEQUENCES_PREFERRED.key,
			),
		)

	def _assessment(
		self,
		verdict: DiscourseMoralValue,
		branch_id: str,
		explanation: str,
		decisive_premises: tuple[str, ...],
		considered_premises: Optional[tuple[str, ...]] = None,
	) -> EngineAssessment:
		"""Build an assessment with the engine's common sources and limits."""
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=explanation,
			decisive_premises=decisive_premises,
			considered_premises=(
				_ALL_DISCOURSE_PREMISES if considered_premises is None else considered_premises
			),
			sources=_DISCOURSE_SOURCES,
			limitations=_DISCOURSE_LIMITATIONS,
		)


__all__ = [
	"DISCOURSE_ACCEPTABILITY",
	"DISCOURSE_AFFECTED_INCLUDED",
	"DISCOURSE_AFFECTS_OTHERS",
	"DISCOURSE_ALTERNATIVES_CONSIDERED",
	"DISCOURSE_APPLICATION_CONTESTED",
	"DISCOURSE_COERCION_ABSENT",
	"DISCOURSE_CONSEQUENCES_CONSIDERED",
	"DISCOURSE_CONSEQUENCES_PREFERRED",
	"DISCOURSE_ETHICS_CONTRACT",
	"DISCOURSE_EQUAL_STANDING",
	"DISCOURSE_FREEDOM_TO_QUESTION",
	"DISCOURSE_NORM_DESCRIPTION",
	"Acceptability",
	"DiscourseEthicsEngine",
	"DiscourseEthicsPremises",
	"DiscourseMoralValue",
]
