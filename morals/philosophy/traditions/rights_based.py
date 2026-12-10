# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The rights engine: a Hohfeldian claim-right respect analysis.

Hohfeld distinguishes four first- and second-order incidents: claim, liberty
(privilege), power, and immunity. A claim correlates with a duty owed to the
right-holder; a liberty correlates with a no-right in others; a power is the
ability to alter normative positions; an immunity is a protection against
another's power (Hohfeld 1913, pp. 30-33; SEP Legal Rights, sections 3.1.1-
3.1.4). The engine assesses one asserted incident at a time.

The engine is structural, not substantive. It does not decide which rights
exist, does not adopt a canonical human-rights list, and does not treat the
case's ``RightType`` as morally authoritative. The first-pass contract bound
the case's right-type label; the label is case vocabulary, not a structural
premise, and cannot change a verdict, so version 2 does not read it.
``RightType`` remains public vocabulary for case records. Hohfeld's analysis is
legal; applying it to moral rights is an extension stated on the public page.

Infringement is not violation. A claim-right is infringed when the correlative
duty is not fulfilled or the right is otherwise interfered with; it is violated
only when the infringement is wrongful (SEP Legal Rights, section 8.6, citing
Thomson). A supplied necessity, consent, or specification can justify an
infringement; a supplied priority rule can resolve a conflict in favor of or
against the asserted right. The engine never balances competing rights silently.
Without a priority rule, a conflict is reported as a conflict.

A priority rule selects which right prevails; it does not make an infringement
disappear. When the asserted right is still infringed after a priority rule
selects it, the engine reports ``RIGHTS_PRIORITIZED``: the rule was applied, but
the right remains a pro tanto reason and the infringement is not converted into
respect. Legal authorization is treated differently. The engine assesses
asserted claim-rights as moral claims, so a legal permission does not by itself
justify infringing a claim-right or a protected liberty; it can justify altering
a power or immunity, where the incident is itself legal-structural.

A liberty is not a claim-right against interference (Duarte d'Almeida 2016,
p. 15). The engine therefore reports interference with a bare liberty as
RIGHTS_RESPECTED: no asserted claim-right is infringed. When a separate
claim-right against the interference is asserted, the case sets
``claim_right_against_interference`` and the claim-right layer applies. A
molecular right with several incidents requires one evaluation per incident,
or one evaluation with the protecting claim-right made explicit.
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
)
from ..engine import EngineAssessment, MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class RightsMoralValue(PhilosophicalMoralValue):
	"""What the implemented Hohfeldian claim-right analysis can conclude."""

	RIGHTS_RESPECTED = auto()
	RIGHTS_INFRINGED_JUSTIFIED = auto()
	RIGHTS_VIOLATED = auto()
	RIGHTS_CONFLICT = auto()
	RIGHTS_PRIORITIZED = auto()
	NOT_APPLICABLE = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the rights verdict onto the shared comparison scale.

		A respected claim-right is good in the comparison table; a violation is
		bad. A justified infringement, an unresolved conflict, a prioritized
		but still-infringed right, and a non-application are neutral: the
		asserted right is not fully honored, but the engine is not asserting
		that the action is wrong all things considered.
		"""
		if self is RightsMoralValue.RIGHTS_RESPECTED:
			return MoralValue.GOOD
		if self is RightsMoralValue.RIGHTS_VIOLATED:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is RightsMoralValue.RIGHTS_RESPECTED:
			return (
				"The asserted claim-right is fulfilled and no claim-right is "
				"infringed; a bare liberty is not a claim-right against "
				"interference"
			)
		if self is RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED:
			return (
				"The asserted right is infringed or overridden, but a supplied "
				"justification or priority rule defeats the violation; the "
				"right remains a pro tanto reason"
			)
		if self is RightsMoralValue.RIGHTS_VIOLATED:
			return (
				"The asserted claim-right, power, or immunity is infringed "
				"without a sufficient supplied justification or priority rule"
			)
		if self is RightsMoralValue.RIGHTS_CONFLICT:
			return (
				"Claim-rights conflict and no priority rule is supplied; the "
				"engine reports the conflict rather than balancing silently"
			)
		if self is RightsMoralValue.RIGHTS_PRIORITIZED:
			return (
				"The supplied priority rule selects the asserted right as "
				"prevailing, but the asserted right is still infringed; priority "
				"does not erase the infringement"
			)
		if self is RightsMoralValue.NOT_APPLICABLE:
			return (
				"No claim-right is asserted, or the asserted duty is undirected "
				"or a bare liberty, so the claim-right respect question does "
				"not arise"
			)
		return (
			"The premise set is structurally inconsistent or incomplete, so "
			"the Hohfeldian relation cannot be classified"
		)


class RightType(MoralEnumBase):
	"""A provisional case vocabulary for the asserted right.

	The list is not a canonical human-rights list. It exists so cases can name
	a right consistently; the engine does not treat the name as a moral
	justification.
	"""

	LIFE = auto()
	BODILY_INTEGRITY = auto()
	LIBERTY = auto()
	PROPERTY = auto()
	FAIR_TRIAL = auto()
	POLITICAL_PARTICIPATION = auto()
	EDUCATION = auto()
	HEALTH = auto()
	SUBSISTENCE = auto()
	NON_DISCRIMINATION = auto()
	PRIVACY = auto()
	ASSOCIATION = auto()
	OTHER = auto()


class HohfeldIncident(MoralEnumBase):
	"""The Hohfeldian incident the case asserts for this evaluation."""

	CLAIM = auto()
	LIBERTY = auto()
	POWER = auto()
	IMMUNITY = auto()


class JustificationType(MoralEnumBase):
	"""A supplied justification for an infringement of the asserted right."""

	NONE = auto()
	COMPETING_RIGHT = auto()
	NECESSITY = auto()
	CONSENT = auto()
	LEGAL_AUTHORIZATION = auto()
	SPECIFICATION = auto()


class PriorityRule(MoralEnumBase):
	"""A supplied rule for resolving a conflict of claim-rights."""

	NONE = auto()
	HIERARCHY = auto()
	SPECIFICATION = auto()
	BALANCING = auto()


RIGHT_ASSERTED = PremiseDefinition(
	key="rights.right_asserted",
	title="Right asserted",
	description="Whether the case asserts a right at stake.",
	semantics=(
		"False means no Hohfeldian incident is asserted, so the claim-right "
		"respect question does not arise. The engine takes asserted rights as "
		"input; it does not discover which rights exist."
	),
	semantics_id="rights.right_asserted.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


RIGHT_TYPE = PremiseDefinition(
	key="rights.right_type",
	title="Right type",
	description="The case-supplied name of the asserted right.",
	semantics=(
		"A provisional vocabulary, not a canonical human-rights list. The "
		"premise carries the case's own label for explanation and comparison; "
		"it cannot change the verdict. The first-pass contract bound it; version "
		"2 does not read it. The moral justification of the asserted right is not "
		"assessed."
	),
	semantics_id="rights.right_type.v2",
	owner="rights",
	value_type=EnumType(RightType),
	domain_note="A RightType name, including OTHER. Not bound by the current contract.",
	version="2",
)


INCIDENT_TYPE = PremiseDefinition(
	key="rights.incident_type",
	title="Incident type",
	description="Which Hohfeldian incident the asserted right is for this case.",
	semantics=(
		"CLAIM, LIBERTY, POWER, or IMMUNITY. A claim correlates with a directed "
		"duty; a liberty correlates with a no-right; a power is the ability to "
		"alter normative positions; an immunity is a protection against "
		"another's power (Hohfeld 1913, pp. 30-33; SEP Legal Rights, sections "
		"3.1.1-3.1.4). A molecular right can require several evaluations, one "
		"per incident."
	),
	semantics_id="rights.incident_type.v1",
	owner="rights",
	value_type=EnumType(HohfeldIncident),
	domain_note="CLAIM, LIBERTY, POWER, or IMMUNITY.",
)


DIRECTED = PremiseDefinition(
	key="rights.directed",
	title="Directed duty",
	description=(
		"Whether the correlative duty is owed to the right-holder rather than "
		"to the public or to no one."
	),
	semantics=(
		"Read for a CLAIM incident. A Hohfeldian claim-right is directed: if X "
		"has a right against Y that Y stay off X's land, 'the correlative (and "
		"equivalent) is that Y is under a duty toward X' (Hohfeld 1913, p. 32). "
		"Not every duty correlates with a claim-right; undirected criminal-law "
		"and public-law duties are outside Hohfeld's scheme (Duarte d'Almeida "
		"2016, pp. 15-16). An undirected 'claim' is not a claim-right."
	),
	semantics_id="rights.directed.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DUTY_FULFILLED = PremiseDefinition(
	key="rights.duty_fulfilled",
	title="Duty fulfilled",
	description="Whether the correlative duty is fulfilled.",
	semantics=(
		"Read for a CLAIM incident. If the duty is not fulfilled, the "
		"claim-right is infringed; the case author should also set infringed "
		"to true. The engine returns UNDETERMINED when the two premises "
		"disagree, rather than silently choosing one."
	),
	semantics_id="rights.duty_fulfilled.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


INFRINGED = PremiseDefinition(
	key="rights.infringed",
	title="Right infringed",
	description=(
		"Whether the action fails to fulfill the correlative duty or otherwise "
		"interferes with the claim-right."
	),
	semantics=(
		"Infringement is not yet violation. An infringement can be justified "
		"by necessity, consent, legal authorization, or specification, or "
		"resolved by a priority rule. Only an infringement without a supplied "
		"justification or prevailing priority is a violation (SEP Legal Rights, "
		"section 8.6, citing Thomson). Read for a CLAIM incident."
	),
	semantics_id="rights.infringed.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


JUSTIFICATION = PremiseDefinition(
	key="rights.justification",
	title="Justification",
	description="A supplied justification for an infringement of the asserted right.",
	semantics=(
		"NONE, COMPETING_RIGHT, NECESSITY, CONSENT, LEGAL_AUTHORIZATION, or "
		"SPECIFICATION. COMPETING_RIGHT must be paired with conflict true; the "
		"engine returns UNDETERMINED when a competing right is asserted without "
		"a recorded conflict. The premise is a label for a supplied argument, "
		"not a conclusion the engine verifies. A justified infringement still "
		"leaves the right as a pro tanto reason, so the verdict is neutral, not "
		"full respect. LEGAL_AUTHORIZATION is not an independent moral "
		"justification: for an asserted claim-right or a protected liberty it "
		"does not defeat the violation by itself, because the engine assesses "
		"the incident as a moral claim. It can justify altering a power or an "
		"immunity, where the incident is itself legal-structural."
	),
	semantics_id="rights.justification.v2",
	owner="rights",
	value_type=EnumType(JustificationType),
	domain_note=(
		"NONE, COMPETING_RIGHT, NECESSITY, CONSENT, LEGAL_AUTHORIZATION, or SPECIFICATION."
	),
)


CONFLICT = PremiseDefinition(
	key="rights.conflict",
	title="Conflict",
	description="Whether another claim-right conflicts with the asserted right.",
	semantics=(
		"Rights can conflict; conflicts may be dissolved by specification or "
		"resolved by hierarchy or balancing (SEP Legal Rights, section 8.5; SEP "
		"Rights, section 5.2). The engine reports an unresolved conflict and "
		"applies a supplied priority rule; it does not invent a weight. A "
		"liberty alone is not a claim-right against interference, so a conflict "
		"premise is read only for a claim-right relation, a power, or an "
		"immunity."
	),
	semantics_id="rights.conflict.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRIORITY_RULE = PremiseDefinition(
	key="rights.priority_rule",
	title="Priority rule",
	description="The supplied rule for resolving a conflict of claim-rights.",
	semantics=(
		"NONE, HIERARCHY, SPECIFICATION, or BALANCING. HIERARCHY and "
		"SPECIFICATION name the kind of reason supplied; BALANCING records that "
		"the case author supplied a balance, not that the engine computed one. "
		"A priority rule without a recorded conflict is structurally "
		"inconsistent and yields UNDETERMINED. A priority rule selects which "
		"right prevails; it does not fulfill a duty or erase an infringement."
	),
	semantics_id="rights.priority_rule.v2",
	owner="rights",
	value_type=EnumType(PriorityRule),
	domain_note="NONE, HIERARCHY, SPECIFICATION, or BALANCING.",
)


ASSERTED_RIGHT_PREVAILS = PremiseDefinition(
	key="rights.asserted_right_prevails",
	title="Asserted right prevails",
	description=(
		"Whether the supplied priority rule resolves the conflict in favor of the asserted right."
	),
	semantics=(
		"Read only when conflict is true and priority_rule is not NONE. True "
		"means the priority rule selects the asserted right as the one that "
		"should prevail. If the asserted incident is still affected, the verdict "
		"is RIGHTS_PRIORITIZED, not RIGHTS_RESPECTED: a priority rule cannot make "
		"an infringement disappear. False means the asserted right is overridden "
		"by the competing right, so an affected incident is "
		"RIGHTS_INFRINGED_JUSTIFIED. The engine does not decide which right "
		"should prevail."
	),
	semantics_id="rights.asserted_right_prevails.v2",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


LIBERTY_INTERFERED = PremiseDefinition(
	key="rights.liberty_interfered",
	title="Liberty interfered",
	description="Whether the action interferes with the holder's liberty.",
	semantics=(
		"Read for a LIBERTY incident. A liberty is the absence of a duty, not a "
		"claim-right against interference; its correlative is a no-right "
		"(Hohfeld 1913, pp. 32-33). Interference with a bare liberty is not, by "
		"itself, a claim-right violation (Duarte d'Almeida 2016, p. 15)."
	),
	semantics_id="rights.liberty_interfered.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


CLAIM_RIGHT_AGAINST_INTERFERENCE = PremiseDefinition(
	key="rights.claim_right_against_interference",
	title="Claim-right against interference",
	description=(
		"Whether a separate claim-right against the interference with the liberty is asserted."
	),
	semantics=(
		"Read for a LIBERTY incident when liberty_interfered is true. A liberty "
		"does not entail a claim-right against interference, but a molecular "
		"right may include both. When this premise is true, the engine assesses "
		"the interference as an infringement of that claim-right; when it is "
		"false, the bare liberty is not a claim-right and the verdict is "
		"RIGHTS_RESPECTED. A separate claim-right can also be evaluated as its "
		"own CLAIM case."
	),
	semantics_id="rights.claim_right_against_interference.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


POWER_REMOVED = PremiseDefinition(
	key="rights.power_removed",
	title="Power removed",
	description="Whether the action removes or nullifies the holder's power.",
	semantics=(
		"Read for a POWER incident. A power is the ability to alter one's own or "
		"another's Hohfeldian incidents; its correlative is liability (SEP Legal "
		"Rights, section 3.1.3; Markovich 2020, pp. 131-132). Removing a power "
		"without justification is a violation; a lawful removal is an "
		"infringement justified by the supplied justification."
	),
	semantics_id="rights.power_removed.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


IMMUNITY_BREACHED = PremiseDefinition(
	key="rights.immunity_breached",
	title="Immunity breached",
	description=(
		"Whether another party alters the holder's normative position despite the immunity."
	),
	semantics=(
		"Read for an IMMUNITY incident. An immunity is a protection against "
		"another's power; its correlative is disability (SEP Legal Rights, "
		"section 3.1.4). A breach without justification is a violation; a "
		"breach with a supplied justification is an infringement justified by "
		"that reason."
	),
	semantics_id="rights.immunity_breached.v1",
	owner="rights",
	value_type=BooleanType(),
	domain_note="True or false.",
)


RIGHTS_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	RIGHT_ASSERTED,
	INCIDENT_TYPE,
	DIRECTED,
	DUTY_FULFILLED,
	INFRINGED,
	JUSTIFICATION,
	CONFLICT,
	PRIORITY_RULE,
	ASSERTED_RIGHT_PREVAILS,
	LIBERTY_INTERFERED,
	CLAIM_RIGHT_AGAINST_INTERFERENCE,
	POWER_REMOVED,
	IMMUNITY_BREACHED,
)


@dataclass(frozen=True, slots=True)
class RightsPremises:
	"""The typed premise view this engine reads, in binding order."""

	right_asserted: bool
	incident_type: HohfeldIncident
	directed: bool
	duty_fulfilled: bool
	infringed: bool
	justification: JustificationType
	conflict: bool
	priority_rule: PriorityRule
	asserted_right_prevails: bool
	liberty_interfered: bool
	claim_right_against_interference: bool
	power_removed: bool
	immunity_breached: bool


RIGHTS_CONTRACT = EngineContract(
	engine_id="rights_based",
	display_name="Rights (Hohfeldian)",
	version="2",
	verdict_type=RightsMoralValue,
	premise_type=RightsPremises,
	evaluand="an action assessed against one asserted Hohfeldian incident",
	question=(
		"Does the action respect the asserted claim-right, liberty, power, or "
		"immunity, and if it does not, is the infringement justified or resolved "
		"by a supplied priority rule?"
	),
	interpretation_id="rights.hohfeldian-claim-infringement.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Hohfeld, 'Some Fundamental Legal Conceptions as Applied in Judicial Reasoning' (1913)",
		"Duarte d'Almeida, 'Fundamental Legal Concepts: The Hohfeldian Framework' (2016)",
		"Markovich, 'Understanding Hohfeld and Formalizing Legal Rights' (2020)",
		"Wenar, 'The Nature of Rights' (2005)",
		"Stanford Encyclopedia of Philosophy, 'Legal Rights', sections 3.1 and 8.6",
	),
	bindings=(
		PremiseBinding(
			RIGHT_ASSERTED,
			"right_asserted",
			"The case asserts a Hohfeldian incident at stake.",
		),
		PremiseBinding(
			INCIDENT_TYPE,
			"incident_type",
			"Which Hohfeldian incident this evaluation assesses.",
		),
		PremiseBinding(
			DIRECTED,
			"directed",
			"The correlative duty is owed to the right-holder.",
		),
		PremiseBinding(
			DUTY_FULFILLED,
			"duty_fulfilled",
			"The correlative duty is fulfilled.",
		),
		PremiseBinding(
			INFRINGED,
			"infringed",
			"The action fails to fulfill the duty or otherwise interferes with the claim-right.",
		),
		PremiseBinding(
			JUSTIFICATION,
			"justification",
			"A supplied justification for an infringement.",
		),
		PremiseBinding(
			CONFLICT,
			"conflict",
			"Another claim-right conflicts with the asserted right.",
		),
		PremiseBinding(
			PRIORITY_RULE,
			"priority_rule",
			"The supplied rule for resolving the conflict.",
		),
		PremiseBinding(
			ASSERTED_RIGHT_PREVAILS,
			"asserted_right_prevails",
			"The priority rule resolves the conflict in favor of the asserted right.",
		),
		PremiseBinding(
			LIBERTY_INTERFERED,
			"liberty_interfered",
			"The action interferes with the holder's liberty.",
		),
		PremiseBinding(
			CLAIM_RIGHT_AGAINST_INTERFERENCE,
			"claim_right_against_interference",
			"A separate claim-right against the interference is asserted.",
		),
		PremiseBinding(
			POWER_REMOVED,
			"power_removed",
			"The action removes or nullifies the holder's power.",
		),
		PremiseBinding(
			IMMUNITY_BREACHED,
			"immunity_breached",
			"Another party alters the holder's normative position despite the immunity.",
		),
	),
)


_RIGHTS_SOURCES: tuple[str, ...] = (
	"Hohfeld, 'Some Fundamental Legal Conceptions' (1913), pp. 30-33",
	"Duarte d'Almeida, 'Fundamental Legal Concepts' (2016), pp. 14-16",
	"Stanford Encyclopedia of Philosophy, 'Legal Rights', sections 8.5-8.6",
)

_RIGHTS_LIMITATIONS: tuple[str, ...] = (
	"The engine assesses one asserted incident and does not decide which rights "
	"exist; it applies the case author's structural description.",
	"The justification labels are supplied arguments, not conclusions the engine "
	"verifies; positive-right allocation, group rights, remedies, and molecular "
	"right aggregation are not represented.",
)

_ALL_RIGHTS_PREMISES: tuple[str, ...] = (
	RIGHT_ASSERTED.key,
	INCIDENT_TYPE.key,
	DIRECTED.key,
	DUTY_FULFILLED.key,
	INFRINGED.key,
	JUSTIFICATION.key,
	CONFLICT.key,
	PRIORITY_RULE.key,
	ASSERTED_RIGHT_PREVAILS.key,
	LIBERTY_INTERFERED.key,
	CLAIM_RIGHT_AGAINST_INTERFERENCE.key,
	POWER_REMOVED.key,
	IMMUNITY_BREACHED.key,
)


class RightsEngine(MoralEngine[RightsPremises, RightsMoralValue]):
	"""Apply the Hohfeldian claim-right structure to one asserted incident.

	The rule checks the incident's own structural conditions, then the
	conflict-and-justification layer, then the infringement/violation
	distinction. It never weighs competing rights on its own. A supplied
	priority rule is applied; an unresolved conflict is reported. A priority
	rule selects a prevailing right but never converts an infringement into
	respect.
	"""

	contract = RIGHTS_CONTRACT

	def assess_case(self, action: str, premises: RightsPremises) -> EngineAssessment:
		"""Apply the declared reading and explain the branch that decided it.

		The action text is deliberately unread. The premises are the case
		author's explicit description of the asserted incident, its
		correlative duty, and any supplied justification or priority rule.
		"""
		if not premises.right_asserted:
			return self._assessment(
				RightsMoralValue.NOT_APPLICABLE,
				"no_right_asserted",
				"The case asserts no Hohfeldian incident, so the claim-right "
				"respect question does not arise.",
				(RIGHT_ASSERTED.key,),
			)

		# A claim-right is directed. A duty owed to the public or to no one is
		# not a Hohfeldian claim-right (Duarte d'Almeida 2016, pp. 15-16).
		if premises.incident_type is HohfeldIncident.CLAIM and not premises.directed:
			return self._assessment(
				RightsMoralValue.NOT_APPLICABLE,
				"undirected_duty",
				"The asserted duty is owed to the public or to no one, not to the "
				"right-holder. That is not a Hohfeldian claim-right, so the "
				"claim-right respect question does not arise.",
				(INCIDENT_TYPE.key, DIRECTED.key),
			)

		# For a claim-right, the duty and infringement premises must agree.
		# This check runs before the conflict and priority layer: an
		# inconsistent claim cannot be rescued by a priority rule.
		if premises.incident_type is HohfeldIncident.CLAIM:
			if premises.duty_fulfilled and premises.infringed:
				return self._assessment(
					RightsMoralValue.UNDETERMINED,
					"claim_premises_inconsistent",
					"The duty is recorded as fulfilled while the right is recorded "
					"as infringed. The engine reports the structural inconsistency "
					"rather than choosing one premise over the other.",
					(DUTY_FULFILLED.key, INFRINGED.key),
				)
			if not premises.duty_fulfilled and not premises.infringed:
				return self._assessment(
					RightsMoralValue.UNDETERMINED,
					"claim_premises_inconsistent",
					"The duty is recorded as unfulfilled while the right is "
					"recorded as not infringed. The engine reports the structural "
					"inconsistency rather than choosing one premise over the other.",
					(DUTY_FULFILLED.key, INFRINGED.key),
				)

		# The conflict and justification layer must be internally coherent.
		# A priority rule or a competing right without a recorded conflict
		# leaves the structure incomplete.
		if premises.priority_rule is not PriorityRule.NONE and not premises.conflict:
			return self._assessment(
				RightsMoralValue.UNDETERMINED,
				"priority_rule_without_conflict",
				"A priority rule is supplied, but no conflict is recorded. The "
				"conflict layer is structurally incomplete, so the engine cannot "
				"classify the asserted incident.",
				(CONFLICT.key, PRIORITY_RULE.key),
			)
		if premises.justification is JustificationType.COMPETING_RIGHT and not premises.conflict:
			return self._assessment(
				RightsMoralValue.UNDETERMINED,
				"competing_right_without_conflict",
				"A competing right is supplied as the justification, but no "
				"conflict is recorded. The conflict layer is structurally "
				"incomplete, so the engine cannot classify the asserted incident.",
				(JUSTIFICATION.key, CONFLICT.key),
			)

		# A bare liberty is not a claim-right against interference. If the
		# liberty is not interfered with, the asserted relation is respected.
		# If it is interfered with but no separate claim-right is asserted,
		# there is still no claim-right for this engine to violate.
		if premises.incident_type is HohfeldIncident.LIBERTY:
			if not premises.liberty_interfered:
				return self._assessment(
					RightsMoralValue.RIGHTS_RESPECTED,
					"liberty_not_interfered",
					"The liberty is not interfered with, so there is no "
					"interference for a claim-right against interference to "
					"assess.",
					(INCIDENT_TYPE.key, LIBERTY_INTERFERED.key),
				)
			if not premises.claim_right_against_interference:
				return self._assessment(
					RightsMoralValue.RIGHTS_RESPECTED,
					"bare_liberty_not_claim_right",
					"The liberty is interfered with, but a liberty is not a "
					"claim-right against interference and no separate claim-right "
					"is asserted. No claim-right is therefore infringed.",
					(
						INCIDENT_TYPE.key,
						LIBERTY_INTERFERED.key,
						CLAIM_RIGHT_AGAINST_INTERFERENCE.key,
					),
				)

		affected = self._incident_affected(premises)
		affected_premises = self._affected_premises(premises)

		# A conflict without a supplied priority rule is reported, not
		# silently balanced. With a rule, the case author says which right
		# prevails; the engine does not decide. A priority rule never makes an
		# infringement disappear.
		if premises.conflict:
			if premises.priority_rule is PriorityRule.NONE:
				return self._assessment(
					RightsMoralValue.RIGHTS_CONFLICT,
					"conflict_without_priority_rule",
					"Another claim-right conflicts with the asserted right, and no "
					"priority rule is supplied. The engine reports the conflict "
					"rather than balancing the rights silently.",
					(CONFLICT.key, PRIORITY_RULE.key),
				)
			if not affected:
				return self._assessment(
					RightsMoralValue.RIGHTS_RESPECTED,
					"conflict_resolved_asserted_incident_unaffected",
					"A conflict and a priority rule are supplied, but the asserted "
					"incident is not affected: the claim-right is fulfilled, or "
					"the power or immunity is not removed or breached. The asserted "
					"incident is therefore respected.",
					(CONFLICT.key, PRIORITY_RULE.key, ASSERTED_RIGHT_PREVAILS.key),
				)
			if premises.asserted_right_prevails:
				return self._assessment(
					RightsMoralValue.RIGHTS_PRIORITIZED,
					"priority_rule_selects_still_infringed_right",
					"The supplied priority rule selects the asserted right as the "
					"one that should prevail, but the asserted incident is still "
					"infringed. A priority rule resolves the conflict; it does not "
					"fulfill the duty or erase the infringement.",
					(
						CONFLICT.key,
						PRIORITY_RULE.key,
						ASSERTED_RIGHT_PREVAILS.key,
						*affected_premises,
					),
				)
			return self._assessment(
				RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED,
				"priority_rule_overrides_asserted_right",
				"The supplied priority rule resolves the conflict against the "
				"asserted right. The infringement is overridden rather than "
				"wrongful, but the asserted right remains a pro tanto reason.",
				(
					CONFLICT.key,
					PRIORITY_RULE.key,
					ASSERTED_RIGHT_PREVAILS.key,
					*affected_premises,
				),
			)

		# No conflict. Determine whether the asserted incident is affected.
		if not affected:
			return self._assessment(
				RightsMoralValue.RIGHTS_RESPECTED,
				"asserted_incident_unaffected",
				"The asserted incident is not affected: the claim-right is "
				"fulfilled, the liberty is not interfered with, or the power or "
				"immunity is not removed or breached. No claim-right is infringed.",
				affected_premises,
			)

		return self._after_infringement(premises)

	def _after_infringement(self, premises: RightsPremises) -> EngineAssessment:
		"""Classify an affected incident after the conflict layer.

		Infringement is not violation: a supplied necessity, consent, or
		specification defeats the violation and leaves the right as a pro tanto
		reason. Legal authorization is not an independent moral justification
		for infringing a claim-right or a protected liberty. A competing right
		without a recorded conflict was rejected earlier as structurally
		incomplete.
		"""
		decisive = (*self._affected_premises(premises), JUSTIFICATION.key)
		if premises.justification is JustificationType.NECESSITY:
			return self._assessment(
				RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED,
				"necessity_justification",
				"The asserted incident is infringed, but the case supplies a "
				"necessity justification. The infringement is justified rather "
				"than wrongful, and the right remains a pro tanto reason.",
				decisive,
			)
		if premises.justification is JustificationType.CONSENT:
			return self._assessment(
				RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED,
				"consent_justification",
				"The asserted incident is infringed, but the case supplies "
				"consent. The infringement is justified rather than wrongful, and "
				"the right remains a pro tanto reason.",
				decisive,
			)
		if premises.justification is JustificationType.SPECIFICATION:
			return self._assessment(
				RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED,
				"specification_justification",
				"The asserted incident is infringed, but the case supplies a "
				"specification of the right's scope. The infringement is "
				"justified rather than wrongful, and the right remains a pro "
				"tanto reason.",
				decisive,
			)
		if premises.justification is JustificationType.LEGAL_AUTHORIZATION:
			if self._is_moral_claim_relation(premises):
				return self._assessment(
					RightsMoralValue.RIGHTS_VIOLATED,
					"legal_authorization_not_moral_justification",
					"The asserted incident is a claim-right or a protected liberty, "
					"and the only supplied justification is legal authorization. "
					"A legal permission is not an independent moral justification "
					"for infringing a moral claim-right, so the infringement is a "
					"violation within this reading.",
					decisive,
				)
			return self._assessment(
				RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED,
				"legal_authorization_structural_incident",
				"The asserted incident is a power or an immunity, which is a "
				"legal-structural position. The case supplies legal authorization "
				"for altering it, so the infringement is justified rather than "
				"wrongful.",
				decisive,
			)
		if premises.justification is JustificationType.COMPETING_RIGHT:
			return self._assessment(
				RightsMoralValue.UNDETERMINED,
				"competing_right_without_conflict",
				"A competing right is supplied as the justification without a "
				"recorded conflict, so the engine cannot classify the "
				"infringement.",
				decisive,
			)
		return self._assessment(
			RightsMoralValue.RIGHTS_VIOLATED,
			"unjustified_infringement",
			"The asserted incident is infringed and no sufficient justification "
			"is supplied. The infringement is therefore a violation.",
			decisive,
		)

	def _incident_affected(self, premises: RightsPremises) -> bool:
		"""Return whether the asserted incident is affected on this case."""
		if premises.incident_type is HohfeldIncident.CLAIM:
			return premises.infringed
		if premises.incident_type is HohfeldIncident.LIBERTY:
			return premises.liberty_interfered and premises.claim_right_against_interference
		if premises.incident_type is HohfeldIncident.POWER:
			return premises.power_removed
		if premises.incident_type is HohfeldIncident.IMMUNITY:
			return premises.immunity_breached
		return False

	def _affected_premises(self, premises: RightsPremises) -> tuple[str, ...]:
		"""Return the incident-specific premises that establish the effect."""
		if premises.incident_type is HohfeldIncident.CLAIM:
			return (DUTY_FULFILLED.key, INFRINGED.key)
		if premises.incident_type is HohfeldIncident.LIBERTY:
			return (
				LIBERTY_INTERFERED.key,
				CLAIM_RIGHT_AGAINST_INTERFERENCE.key,
			)
		if premises.incident_type is HohfeldIncident.POWER:
			return (POWER_REMOVED.key,)
		if premises.incident_type is HohfeldIncident.IMMUNITY:
			return (IMMUNITY_BREACHED.key,)
		return ()

	def _is_moral_claim_relation(self, premises: RightsPremises) -> bool:
		"""Return whether the affected incident is an asserted moral claim-right."""
		if premises.incident_type is HohfeldIncident.CLAIM:
			return True
		return (
			premises.incident_type is HohfeldIncident.LIBERTY
			and premises.claim_right_against_interference
		)

	def _assessment(
		self,
		verdict: RightsMoralValue,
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
				_ALL_RIGHTS_PREMISES if considered_premises is None else considered_premises
			),
			sources=_RIGHTS_SOURCES,
			limitations=_RIGHTS_LIMITATIONS,
		)


__all__ = [
	"ASSERTED_RIGHT_PREVAILS",
	"CLAIM_RIGHT_AGAINST_INTERFERENCE",
	"CONFLICT",
	"DIRECTED",
	"DUTY_FULFILLED",
	"IMMUNITY_BREACHED",
	"INCIDENT_TYPE",
	"INFRINGED",
	"JUSTIFICATION",
	"LIBERTY_INTERFERED",
	"POWER_REMOVED",
	"PRIORITY_RULE",
	"RIGHT_ASSERTED",
	"RIGHT_TYPE",
	"RIGHTS_CONTRACT",
	"RIGHTS_PREMISE_DEFINITIONS",
	"HohfeldIncident",
	"JustificationType",
	"PriorityRule",
	"RightType",
	"RightsEngine",
	"RightsMoralValue",
	"RightsPremises",
]
