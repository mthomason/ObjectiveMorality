# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Confucian engine: a role-and-cultivation reading of the Analects.

The implemented reading treats an action as exemplary when it is moved by
humane concern (ren), carried in the ritual and role form appropriate to the
relation (li), chosen for rightness rather than advantage (yi), honors filial
and elder obligations where they bear on the case (xiao), and, where kin and
non-kin claims genuinely compete, orders care toward kin before strangers
(graded love).

The order of care is role-relative. Graded love governs private relations, but
a public office may impose an impartial duty that overrides kin preference. The
``public_duty`` premise records that dimension: a magistrate who favors his son
violates the role's impartiality and is not exemplary, while a magistrate who
recuses himself because his son is a party upholds the role and is not
penalized for placing a stranger before kin. In a case where no public office
bears, ``NOT_AT_ISSUE`` leaves the ordinary graded reading in force.

The synthesis is centered on the Analects. Mencius supplies the account of
graded love and its extension outward; Xunzi supplies the emphasis on ritual
formation. The engine does not implement the Mohist rival of equal care, the
Mencian doctrine of innate sprouts as a causal mechanism, the Xunzian claim
that human nature is bad, or the Neo-Confucian metaphysics of pattern (li 理)
and vital energy (qi 氣). It judges one action-context through supplied
premises; it does not model a whole life of cultivation.

Every premise is an input the case author supplies, not a conclusion the
engine derives. ``humane_concern`` and ``rightness_over_advantage`` record
the agent's governing motive; ``ritual_fit`` records the fit of the outward
form; ``filial_conduct`` and ``care_order`` record the relational shape of
the action. The rule then applies the declared reading.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping, Optional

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


class ConfucianMoralValue(PhilosophicalMoralValue):
	"""What the implemented role-and-cultivation reading can conclude."""

	EXEMPLARY = auto()
	RITUALISTIC = auto()
	UNREFINED = auto()
	PETTY = auto()
	UNFILIAL = auto()
	PUBLIC_DUTY_VIOLATED = auto()
	UNGRADED_CARE = auto()
	UNFORMED = auto()

	def to_core(self) -> MoralValue:
		"""Project the tradition's verdict onto the shared comparison scale.

		The projection is coarse on purpose. ``PETTY``, ``UNFILIAL``, and
		``PUBLIC_DUTY_VIOLATED`` name clear failures. The remaining verdicts
		name ways of falling short of the exemplary person without asserting
		that the action harms anyone, so they project to NEUTRAL rather than to
		BAD.
		"""
		if self is ConfucianMoralValue.EXEMPLARY:
			return MoralValue.GOOD
		if self is ConfucianMoralValue.PETTY:
			return MoralValue.BAD
		if self is ConfucianMoralValue.UNFILIAL:
			return MoralValue.BAD
		if self is ConfucianMoralValue.PUBLIC_DUTY_VIOLATED:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is ConfucianMoralValue.EXEMPLARY:
			return "Acts with humane concern, ritual and role fit, and rightness over advantage"
		if self is ConfucianMoralValue.RITUALISTIC:
			return "Keeps the ritual and role form but lacks humane concern"
		if self is ConfucianMoralValue.UNREFINED:
			return "Acts with humane concern and rightness but without the fitting ritual form"
		if self is ConfucianMoralValue.PETTY:
			return "Chooses advantage over rightness"
		if self is ConfucianMoralValue.UNFILIAL:
			return "Fails the filial and elder obligations that root the tradition's ethics"
		if self is ConfucianMoralValue.PUBLIC_DUTY_VIOLATED:
			return (
				"Lets private or kin advantage override the impartial duty of a public "
				"office; the role, and the yi it requires, are betrayed"
			)
		if self is ConfucianMoralValue.UNGRADED_CARE:
			return "Extends care without the graded priority of kin that the implemented reading requires"
		return "Aims at rightness but is neither humane nor ritually formed"


class FilialConduct(MoralEnumBase):
	"""How an action treats the agent's obligations to parents and elders."""

	HONORED = auto()
	VIOLATED = auto()
	NOT_AT_ISSUE = auto()


class CareOrder(MoralEnumBase):
	"""How an action orders care among kin and non-kin when claims compete.

	``NOT_AT_ISSUE`` is the honest label for a case in which no kin claim
	competes with a non-kin claim, such as saving one of two strangers. The
	order of care is not a failure there because there is no kin priority to
	honor or invert.
	"""

	KIN_FIRST = auto()
	EQUAL_CARE = auto()
	KIN_LAST = auto()
	NOT_AT_ISSUE = auto()


class PublicDuty(MoralEnumBase):
	"""How an action treats an impartial duty imposed by a public role.

	``NOT_AT_ISSUE`` means the action is not performed in a public or
	fiduciary office whose role requires impartiality. ``UPHELD`` means such a
	duty bears on the case and the action meets it, for example by recusing
	from a matter involving kin or by applying the law equally. ``VIOLATED``
	means the action lets private or kin advantage override the duty. The
	premise makes the order of care role-relative: kin priority is fitting in
	private relations, not in a judicial or administrative decision that
	requires the agent to set kin preference aside.
	"""

	NOT_AT_ISSUE = auto()
	UPHELD = auto()
	VIOLATED = auto()


HUMANE_CONCERN = PremiseDefinition(
	key="confucian.humane_concern",
	title="Humane concern",
	description="Whether the action is moved by concern for the good of the person affected.",
	semantics=(
		"True when the agent acts from care for the affected person's good, the "
		"affective core the Analects calls ren (4.3, 6.30, 12.22). False when "
		"the action is performed only for appearance, obedience, or advantage. "
		"This is a premise about the agent's motive, not a conclusion that the "
		"act is ren."
	),
	semantics_id="confucian.humane_concern.v1",
	owner="confucian",
	value_type=BooleanType(),
	domain_note="True or false.",
)


RITUAL_FIT = PremiseDefinition(
	key="confucian.ritual_fit",
	title="Ritual and role fit",
	description="Whether the action's form and manner fit the agent's role and the occasion.",
	semantics=(
		"True when the outward conduct follows the li appropriate to the "
		"relation and occasion, including the reverence or grief the occasion "
		"calls for (Analects 3.3, 3.26, 12.1). False when the form is absent, "
		"misplaced, or merely decorative (17.11). The premise records the fit of "
		"form; humane motive is recorded separately."
	),
	semantics_id="confucian.ritual_fit.v1",
	owner="confucian",
	value_type=BooleanType(),
	domain_note="True or false.",
)


RIGHTNESS_OVER_ADVANTAGE = PremiseDefinition(
	key="confucian.rightness_over_advantage",
	title="Rightness over advantage",
	description="Whether the action is chosen because it is fitting, not because it is advantageous.",
	semantics=(
		"True when the agent's governing reason is yi, the fitting course for "
		"this relation and situation, rather than gain (li 利). The Analects "
		"contrasts the junzi, who understands yi, with the petty person, who "
		"understands advantage (4.16); Mencius 6A10 chooses righteousness over "
		"life. The premise records the agent's reason, not an independent "
		"verdict that the act is right."
	),
	semantics_id="confucian.rightness_over_advantage.v1",
	owner="confucian",
	value_type=BooleanType(),
	domain_note="True or false.",
)


FILIAL_CONDUCT = PremiseDefinition(
	key="confucian.filial_conduct",
	title="Filial conduct",
	description=(
		"How the action treats the agent's obligations to parents and elders "
		"where the case raises them."
	),
	semantics=(
		"HONORED when the action gives parents and elders the reverence and "
		"care that xiao requires in this situation (Analects 1.2, 2.5-2.8, "
		"4.18-4.21; Mencius 4A27, 7A15); VIOLATED when it disregards or "
		"dishonors them; NOT_AT_ISSUE when no parental or elder obligation "
		"bears on the case. This is the engine's declared operationalization of "
		"a thick virtue; the case author must judge it, and the public page "
		"states the limitation."
	),
	semantics_id="confucian.filial_conduct.v1",
	owner="confucian",
	value_type=EnumType(FilialConduct),
	domain_note="HONORED, VIOLATED, or NOT_AT_ISSUE.",
)


CARE_ORDER = PremiseDefinition(
	key="confucian.care_order",
	title="Order of care",
	description="How the action orders care among kin and non-kin when their claims compete.",
	semantics=(
		"NOT_AT_ISSUE when no kin/non-kin competition arises, for example when "
		"the action affects only strangers or only kin; KIN_FIRST when kin and "
		"non-kin claims genuinely compete and the action gives kin the priority "
		"that graded love requires before care is extended outward (Mencius 7A45, "
		"7B31; Analects 13.18); EQUAL_CARE when the claims compete and the action "
		"gives equal weight to kin and non-kin; KIN_LAST when it subordinates kin "
		"to non-kin. Only a genuine competition makes the order of care a "
		"failure: an action with no kin claim is not equal or inverted care. The "
		"premise describes the allocation of care, not its moral worth. It is "
		"read together with confucian.public_duty: where a public office requires "
		"impartiality, KIN_LAST or EQUAL_CARE may be the fitting role-relative "
		"order rather than ungraded care, and KIN_FIRST may be the violation. "
		"The engine implements the Mencian graded reading for private relations; "
		"EQUAL_CARE outside a public duty is the Mohist rival it does not adopt."
	),
	semantics_id="confucian.care_order.v3",
	owner="confucian",
	value_type=EnumType(CareOrder),
	domain_note="KIN_FIRST, EQUAL_CARE, KIN_LAST, or NOT_AT_ISSUE.",
	version="3",
)


PUBLIC_DUTY = PremiseDefinition(
	key="confucian.public_duty",
	title="Public duty",
	description=(
		"Whether the action gives an impartial public duty its due where the "
		"agent's office imposes one."
	),
	semantics=(
		"NOT_AT_ISSUE when the action is not performed in a public or fiduciary "
		"office whose role requires impartiality, or when no such duty bears on "
		"the case. UPHELD when such a duty bears on the case and the action meets "
		"it, for example by recusing from a matter involving kin or by applying "
		"the law equally to kin and strangers. VIOLATED when the action lets "
		"private or kin advantage override the duty, as when a magistrate favors "
		"his son. The premise makes the order of care role-relative: it records "
		"what the office requires, while confucian.care_order records what the "
		"action did. It is supplied by the case author, not derived by the "
		"engine."
	),
	semantics_id="confucian.public_duty.v1",
	owner="confucian",
	value_type=EnumType(PublicDuty),
	domain_note="NOT_AT_ISSUE, UPHELD, or VIOLATED.",
)


CONFUCIAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	HUMANE_CONCERN,
	RITUAL_FIT,
	RIGHTNESS_OVER_ADVANTAGE,
	FILIAL_CONDUCT,
	CARE_ORDER,
	PUBLIC_DUTY,
)


@dataclass(frozen=True, slots=True)
class ConfucianPremises:
	"""The typed premise view this engine reads, in binding order."""

	humane_concern: bool
	ritual_fit: bool
	rightness_over_advantage: bool
	filial_conduct: FilialConduct
	care_order: CareOrder
	public_duty: PublicDuty


CONFUCIAN_CONTRACT = EngineContract(
	engine_id="confucian",
	display_name="Confucian",
	version="2",
	verdict_type=ConfucianMoralValue,
	premise_type=ConfucianPremises,
	evaluand="an action within a role and relationship",
	question=(
		"Does the action express ren, li, yi, and xiao in the role-appropriate "
		"order of care, including any impartial public duty the agent's office "
		"imposes?"
	),
	interpretation_id="confucian.analects-role-cultivation.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Confucius, Analects, trans. James Legge, The Chinese Classics I (1893)",
		"Mencius, trans. James Legge, The Chinese Classics II (1895)",
		"Xunzi, trans. Homer H. Dubs (1928), partial",
		"Stanford Encyclopedia of Philosophy: 'Confucius', 'Mencius', 'Xunzi', "
		"and 'Chinese Ethics'",
	),
	bindings=(
		PremiseBinding(
			HUMANE_CONCERN,
			"humane_concern",
			"The action is moved by concern for the affected person's good.",
		),
		PremiseBinding(
			RITUAL_FIT,
			"ritual_fit",
			"The action's form fits the agent's role and the occasion.",
		),
		PremiseBinding(
			RIGHTNESS_OVER_ADVANTAGE,
			"rightness_over_advantage",
			"The action is chosen for fittingness rather than advantage.",
		),
		PremiseBinding(
			FILIAL_CONDUCT,
			"filial_conduct",
			"The action honors parents and elders where their claims bear on the case.",
		),
		PremiseBinding(
			CARE_ORDER,
			"care_order",
			"The action's order of care where kin and non-kin claims compete.",
		),
		PremiseBinding(
			PUBLIC_DUTY,
			"public_duty",
			"Whether an impartial public duty bears on the action and is upheld or violated.",
		),
	),
)


_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in CONFUCIAN_PREMISE_DEFINITIONS
)


class ConfucianEngine(MoralEngine[ConfucianPremises, ConfucianMoralValue]):
	"""The implemented role-and-cultivation reading of the Analects.

	The rule is a small decision tree. It does not read the action text; the
	case author carries the ethically relevant description in the premises.
	The order of care is read together with public duty, so a role that
	requires impartiality is not governed by the private kin-first rule.
	"""

	contract = CONFUCIAN_CONTRACT

	def assess_case(self, action: str, premises: ConfucianPremises) -> EngineAssessment:
		"""Apply the declared Confucian reading and explain the branch taken.

		The action text is deliberately unread. The premises are the case
		author's explicit description of the act, its motive, its relational
		shape, and any public duty its office imposes.
		"""
		# First gate: rightness over advantage. The junzi understands yi; the
		# petty person understands gain (Analects 4.16). An act chosen for
		# advantage cannot be exemplary even when it wears the form of li or
		# produces a kindness. Mencius 6A10 states the limit case: where life
		# and righteousness cannot both be kept, righteousness is chosen.
		if not premises.rightness_over_advantage:
			return EngineAssessment(
				verdict=ConfucianMoralValue.PETTY,
				branch_id="advantage_over_rightness",
				explanation=(
					"The action is chosen for advantage rather than fittingness. In "
					"the implemented reading the junzi understands yi while the petty "
					"person understands gain, so a humane appearance or a correct "
					"ritual form cannot make this action exemplary."
				),
				decisive_premises=(RIGHTNESS_OVER_ADVANTAGE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Analects 4.16; Mencius 6A10",),
				limitations=(
					"The governing reason is supplied by the case author; the engine "
					"does not infer motive from the action text.",
				),
			)

		# Second gate: an impartial public duty borne by the agent's office.
		# Graded love orders private relations; it does not license a magistrate
		# to favor his son. The order of care is therefore role-relative.
		if premises.public_duty is PublicDuty.VIOLATED:
			return EngineAssessment(
				verdict=ConfucianMoralValue.PUBLIC_DUTY_VIOLATED,
				branch_id="public_duty_violated",
				explanation=(
					"The action is performed in an office that requires impartiality, "
					"and it lets private or kin advantage override that duty. A "
					"magistrate who favors his son fails the role's yi even though "
					"filial feeling is honored and the private order of care is "
					"kin-first."
				),
				decisive_premises=(PUBLIC_DUTY.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Analects 12.11; Xunzi 9",),
				limitations=(
					"Public duty is an interpretive extension of role fit and yi; the "
					"inspected texts do not state a general rule of official "
					"impartiality.",
				),
			)

		# Third gate: filial and elder conduct. Xiao is the root of ren
		# (Analects 1.2) and the substance of ren and yi (Mencius 4A27). A
		# direct failure of filial or elder conduct is a decisive role failure,
		# not merely a stylistic defect.
		if premises.filial_conduct is FilialConduct.VIOLATED:
			return EngineAssessment(
				verdict=ConfucianMoralValue.UNFILIAL,
				branch_id="filial_conduct_violated",
				explanation=(
					"The action disregards the filial or elder obligation that bears on "
					"the case. Xiao is the root of ren and the substance of ren and yi, "
					"so this is a decisive role failure rather than a stylistic defect."
				),
				decisive_premises=(FILIAL_CONDUCT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Analects 1.2, 2.5-2.8; Mencius 4A27",),
				limitations=(
					"Filial conduct is a thick premise judged by the case author; one "
					"action cannot carry a lifelong relation of mourning and "
					"remonstrance.",
				),
			)

		# Fourth gate: the order of care. The implemented Mencian reading
		# extends care outward from kin (Mencius 7A45, 7B31). Equal care is the
		# Mohist rival; inverted care subordinates kin to strangers. The gate
		# applies only where kin and non-kin claims genuinely compete and no
		# public duty redefines the fitting order: saving one of two strangers
		# raises no order-of-care question, and a magistrate's recusal is not
		# inverted private care.
		care_order_is_private_failure = (
			premises.public_duty is PublicDuty.NOT_AT_ISSUE
			and premises.care_order in (CareOrder.EQUAL_CARE, CareOrder.KIN_LAST)
		)
		if care_order_is_private_failure:
			return EngineAssessment(
				verdict=ConfucianMoralValue.UNGRADED_CARE,
				branch_id="care_order_not_graded",
				explanation=(
					"Kin and non-kin claims genuinely compete, no public duty "
					"redefines the fitting order, and the action gives equal weight to "
					"kin and non-kin or subordinates kin to non-kin. The implemented "
					"Mencian reading requires graded care extended outward from kin."
				),
				decisive_premises=(CARE_ORDER.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mencius 3A5, 7A45, 7B31",),
				limitations=(
					"The Mencian graded reading is one Confucian strand; the engine "
					"does not adjudicate the Mohist dispute about inclusive care.",
					"Where public duty is NOT_AT_ISSUE, kin priority is the declared "
					"reading for private relations, not a universal rule.",
				),
			)

		# The remaining branches follow Analects 6.18. Substance without form
		# is unrefined; form without substance is ritualistic; the exemplary
		# person blends the two. "Substance" here is humane concern; "form" is
		# the ritual and role fit that carries it.
		if premises.humane_concern and premises.ritual_fit:
			return EngineAssessment(
				verdict=ConfucianMoralValue.EXEMPLARY,
				branch_id="humane_and_ritual",
				explanation=(
					"The action is moved by humane concern and carried in a ritual and "
					"role form that fits the occasion. No earlier gate is triggered: "
					"the aim is rightness, any public duty is upheld or not at issue, "
					"and any genuine kin competition is ordered as the private reading "
					"or the public role requires."
				),
				decisive_premises=(HUMANE_CONCERN.key, RITUAL_FIT.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Analects 6.18",),
				limitations=("Ren and li are supplied booleans, not a whole life of cultivation.",),
			)
		if premises.humane_concern:
			return EngineAssessment(
				verdict=ConfucianMoralValue.UNREFINED,
				branch_id="humane_without_ritual",
				explanation=(
					"The action is moved by humane concern but lacks the ritual and "
					"role form the occasion calls for. Substance exceeds form, which "
					"Analects 6.18 calls rusticity."
				),
				decisive_premises=(HUMANE_CONCERN.key, RITUAL_FIT.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Analects 6.18",),
				limitations=(
					"Ritual fit is a single supplied boolean; it cannot distinguish "
					"form that is absent from form that is rightly overridden.",
				),
			)
		if premises.ritual_fit:
			return EngineAssessment(
				verdict=ConfucianMoralValue.RITUALISTIC,
				branch_id="ritual_without_humane_concern",
				explanation=(
					"The action keeps the ritual and role form but is not moved by "
					"concern for the affected person's good. Form exceeds substance, "
					"which Analects 6.18 calls the manner of a clerk."
				),
				decisive_premises=(HUMANE_CONCERN.key, RITUAL_FIT.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Analects 3.3, 3.26, 6.18, 17.11",),
				limitations=(
					"Whether ritual without humane concern is a possible performance "
					"of li or only a diagnostic abstraction is contested.",
				),
			)

		# Rightness without humane concern or ritual form is not yet a
		# Confucian excellence; it is a correct aim that has not been formed.
		return EngineAssessment(
			verdict=ConfucianMoralValue.UNFORMED,
			branch_id="rightness_without_humane_or_ritual",
			explanation=(
				"The action aims at rightness, but it is neither moved by humane "
				"concern nor carried in a fitting ritual and role form. A correct aim "
				"alone is not yet a Confucian excellence."
			),
			decisive_premises=(HUMANE_CONCERN.key, RITUAL_FIT.key),
			considered_premises=_CONSIDERED_PREMISES,
			sources=("Analects 6.18",),
			limitations=(
				"The engine records an unformed action, not the agent's character or "
				"prospects for cultivation.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict fixed by a lexically prior premise, if supplied.

		The rightness gate comes first: a false rightness-over-advantage
		premise decides the case regardless of filial conduct, care order, ren,
		or li. When rightness is affirmed, a violated public duty outranks the
		remaining relational premises. Any other early branch needs premises
		the rule has not yet been given.
		"""
		rightness = supplied.get(RIGHTNESS_OVER_ADVANTAGE.key)
		if rightness is False:
			return EngineAssessment(
				verdict=ConfucianMoralValue.PETTY,
				branch_id="advantage_over_rightness_sufficient_subset",
				explanation=(
					"The supplied rightness-over-advantage premise is false. That "
					"finding is lexically prior in the implemented rule, so the "
					"remaining filial, care-order, ren, and li premises cannot make the "
					"action exemplary."
				),
				decisive_premises=(RIGHTNESS_OVER_ADVANTAGE.key,),
				considered_premises=(RIGHTNESS_OVER_ADVANTAGE.key,),
				sources=("Analects 4.16; Mencius 6A10",),
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		if rightness is True and supplied.get(PUBLIC_DUTY.key) is PublicDuty.VIOLATED:
			return EngineAssessment(
				verdict=ConfucianMoralValue.PUBLIC_DUTY_VIOLATED,
				branch_id="public_duty_violated_sufficient_subset",
				explanation=(
					"The action is affirmed as chosen for rightness, but a public duty "
					"that bears on it is violated. In the implemented rule that role "
					"failure is decided before filial conduct, care order, ren, and li."
				),
				decisive_premises=(RIGHTNESS_OVER_ADVANTAGE.key, PUBLIC_DUTY.key),
				considered_premises=(RIGHTNESS_OVER_ADVANTAGE.key, PUBLIC_DUTY.key),
				sources=("Analects 12.11; Xunzi 9",),
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		return None


__all__ = [
	"CONFUCIAN_CONTRACT",
	"CONFUCIAN_PREMISE_DEFINITIONS",
	"PUBLIC_DUTY",
	"CareOrder",
	"ConfucianEngine",
	"ConfucianMoralValue",
	"ConfucianPremises",
	"FilialConduct",
	"PublicDuty",
]
