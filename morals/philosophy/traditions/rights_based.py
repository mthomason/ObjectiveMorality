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
Thomson). A supplied necessity, consent, legal authorization, or specification
can justify an infringement; a supplied priority rule can resolve a conflict
in favor of or against the asserted right. The engine never balances competing
rights silently. Without a priority rule, a conflict is reported as a conflict.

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

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class RightsMoralValue(PhilosophicalMoralValue):
	"""What the implemented Hohfeldian claim-right analysis can conclude."""

	RIGHTS_RESPECTED = auto()
	RIGHTS_INFRINGED_JUSTIFIED = auto()
	RIGHTS_VIOLATED = auto()
	RIGHTS_CONFLICT = auto()
	NOT_APPLICABLE = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the rights verdict onto the shared comparison scale.

		A respected claim-right is good in the comparison table; a violation is
		bad. An infringement that is justified, an unresolved conflict, and a
		non-application are neutral: the asserted right is not fully honored,
		but the engine is not asserting that the action is wrong all things
		considered.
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
				"without a supplied justification or priority rule"
			)
		if self is RightsMoralValue.RIGHTS_CONFLICT:
			return (
				"Claim-rights conflict and no priority rule is supplied; the "
				"engine reports the conflict rather than balancing silently"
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
		"full respect."
	),
	semantics_id="rights.justification.v1",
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
		"inconsistent and yields UNDETERMINED."
	),
	semantics_id="rights.priority_rule.v1",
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
		"means the asserted right is honored after the conflict is resolved, so "
		"the verdict is RIGHTS_RESPECTED. False means the asserted right is "
		"overridden by the competing right, so the verdict is "
		"RIGHTS_INFRINGED_JUSTIFIED. The engine does not decide which right "
		"should prevail."
	),
	semantics_id="rights.asserted_right_prevails.v1",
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


class RightsEngine(MoralEngine[RightsPremises, RightsMoralValue]):
	"""Apply the Hohfeldian claim-right structure to one asserted incident.

	The rule checks the incident's own structural conditions, then the
	conflict-and-justification layer, then the infringement/violation
	distinction. It never weighs competing rights on its own. A supplied
	priority rule is applied; an unresolved conflict is reported.
	"""

	contract = RIGHTS_CONTRACT

	def evaluate_case(self, action: str, premises: RightsPremises) -> RightsMoralValue:
		"""Apply the declared reading to one typed premise view.

		The action text is deliberately unread. The premises are the case
		author's explicit description of the asserted incident, its
		correlative duty, and any supplied justification or priority rule.
		"""
		if not premises.right_asserted:
			return RightsMoralValue.NOT_APPLICABLE

		# A claim-right is directed. A duty owed to the public or to no one is
		# not a Hohfeldian claim-right (Duarte d'Almeida 2016, pp. 15-16).
		if premises.incident_type is HohfeldIncident.CLAIM and not premises.directed:
			return RightsMoralValue.NOT_APPLICABLE

		# The conflict and justification layer must be internally coherent.
		# A priority rule or a competing right without a recorded conflict
		# leaves the structure incomplete.
		if premises.priority_rule is not PriorityRule.NONE and not premises.conflict:
			return RightsMoralValue.UNDETERMINED
		if premises.justification is JustificationType.COMPETING_RIGHT and not premises.conflict:
			return RightsMoralValue.UNDETERMINED

		# A bare liberty is not a claim-right against interference. If the
		# liberty is not interfered with, the asserted relation is respected.
		# If it is interfered with but no separate claim-right is asserted,
		# there is still no claim-right for this engine to violate.
		if premises.incident_type is HohfeldIncident.LIBERTY:
			if not premises.liberty_interfered:
				return RightsMoralValue.RIGHTS_RESPECTED
			if not premises.claim_right_against_interference:
				return RightsMoralValue.RIGHTS_RESPECTED

		# For a claim-right, the duty and infringement premises must agree.
		# The engine reports the structural inconsistency instead of choosing
		# one premise over the other.
		if premises.incident_type is HohfeldIncident.CLAIM:
			if premises.duty_fulfilled and premises.infringed:
				return RightsMoralValue.UNDETERMINED
			if not premises.duty_fulfilled and not premises.infringed:
				return RightsMoralValue.UNDETERMINED

		# A conflict without a supplied priority rule is reported, not
		# silently balanced. With a rule, the case author says which right
		# prevails; the engine does not decide.
		if premises.conflict:
			if premises.priority_rule is PriorityRule.NONE:
				return RightsMoralValue.RIGHTS_CONFLICT
			if premises.asserted_right_prevails:
				return RightsMoralValue.RIGHTS_RESPECTED
			return RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED

		# No conflict. Determine whether the asserted incident is affected.
		if premises.incident_type is HohfeldIncident.CLAIM:
			if not premises.infringed:
				return RightsMoralValue.RIGHTS_RESPECTED
			return self._after_infringement(premises)

		if premises.incident_type is HohfeldIncident.LIBERTY:
			# The only way to reach this branch is an interfered liberty with a
			# separate claim-right against the interference.
			return self._after_infringement(premises)

		if premises.incident_type is HohfeldIncident.POWER:
			if not premises.power_removed:
				return RightsMoralValue.RIGHTS_RESPECTED
			return self._after_infringement(premises)

		if premises.incident_type is HohfeldIncident.IMMUNITY:
			if not premises.immunity_breached:
				return RightsMoralValue.RIGHTS_RESPECTED
			return self._after_infringement(premises)

		# The incident enum is exhaustive. A future member without a rule is
		# reported as undetermined rather than silently treated as respected.
		return RightsMoralValue.UNDETERMINED

	def _after_infringement(self, premises: RightsPremises) -> RightsMoralValue:
		"""Classify an affected incident after the conflict layer.

		Infringement is not violation: a supplied necessity, consent, legal
		authorization, or specification defeats the violation and leaves the
		right as a pro tanto reason. A competing right without a recorded
		conflict was rejected earlier as structurally incomplete.
		"""
		if premises.justification is JustificationType.NECESSITY:
			return RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
		if premises.justification is JustificationType.CONSENT:
			return RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
		if premises.justification is JustificationType.LEGAL_AUTHORIZATION:
			return RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
		if premises.justification is JustificationType.SPECIFICATION:
			return RightsMoralValue.RIGHTS_INFRINGED_JUSTIFIED
		if premises.justification is JustificationType.COMPETING_RIGHT:
			return RightsMoralValue.UNDETERMINED
		return RightsMoralValue.RIGHTS_VIOLATED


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
