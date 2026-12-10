# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Bhagavad Gītā engine: svadharma performed as niṣkāma karma.

The implemented reading is Svadharma--Niṣkāma Karma, a duty-centered,
agent-perfectionist reading of the Gītā. It has four components.

1. **Svadharma is primary.** One's own station or role duty is assessed before
   another's duty, however well performed (3.35; 18.47--48). The case supplies
   the duty; the engine never derives it from birth or caste. That refusal is a
   normative choice, not a neutral reading of 18.41--48, which grounds the
   divisions in guṇas born of nature.
2. **Detachment is the performance condition.** The agent's authority is over
   action, not over its fruits (2.47); action is performed established in yoga,
   equable in success and failure (2.48). Renunciation means relinquishing the
   fruit, not abandoning prescribed action (18.5--11).
3. **Guṇa is a quality modifier.** Sāttvika action is prescribed, detached, and
   free of desire and aversion; rājasika action is driven by desire and ego;
   tāmasika action is undertaken through delusion without regard to
   consequences, loss, injury, or capacity (18.23--25). Guṇa describes the
   quality of an action already identified by svadharma; it is not a separate
   welfare score.
4. **Lokasaṃgraha is a secondary public orientation.** The wise act without
   attachment with a view to the holding-together of the world (3.20--25), and
   the exemplar's conduct sets the standard others follow (3.21). This is a
   role-model and social-order reason, not aggregate welfare.

Consequences therefore enter through the content of dharma, not as a maximand.
The case supplies ``harm_disregard`` as the 18.25 tāmasic marker and
``universal_dharma_conflict`` as a constraint on the claimed duty. A universal
dharma conflict blocks a harmful station duty: svadharma cannot justify an
atrocity. That constraint is a modern construction used to reject the text's
hierarchical social content, and the public page says so.

The Gītā's own case is Arjuna at Kurukṣetra. His svadharma as a kṣatriya is to
fight a righteous war (2.31--38), but he is overwhelmed by grief and aversion.
The same outward act is assessed by the mode of its performance. The case can
also stipulate that the war violates universal dharma; then the rule returns a
conflict rather than a permission. The devotional supersession of 18.66
("abandoning all dharmas, take refuge in me alone") is retained as a limit
case, not as a first-order rule.

``UNDETERMINED`` is a verdict of this rule when the case supplies no station or
role duty. It is distinct from the runner's undetermined status, which reports a
missing premise.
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


class SvadharmaStatus(MoralEnumBase):
	"""How the action stands to the agent's own station or role duty."""

	OWN_DUTY = auto()
	OTHER_DUTY = auto()
	NO_DUTY_SPECIFIED = auto()


class AttachmentToFruits(MoralEnumBase):
	"""How strongly the agent clings to the outcome of the action."""

	NONE = auto()
	PARTIAL = auto()
	DOMINANT = auto()


class GunaQuality(MoralEnumBase):
	"""The quality of the action in the Gītā's three-guṇa typology."""

	SATTVA = auto()
	RAJAS = auto()
	TAMAS = auto()
	MIXED = auto()


class BhagavadGitaMoralValue(PhilosophicalMoralValue):
	"""What the implemented Svadharma--Niṣkāma Karma reading can conclude."""

	DHARMA_FULFILLED = auto()
	DHARMA_FULFILLED_FOR_WORLD = auto()
	DHARMA_NEGLECTED = auto()
	ATTACHED_ACTION = auto()
	DHARMA_CONFLICT = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the Gītā's verdict onto the shared comparison scale.

		``ATTACHED_ACTION`` is a defective performance of the right duty, not
		a claim that the act harms anyone, so it projects to ``NEUTRAL``.
		``DHARMA_CONFLICT`` is unresolved rather than forbidden.
		"""
		if self is BhagavadGitaMoralValue.DHARMA_FULFILLED:
			return MoralValue.GOOD
		if self is BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD:
			return MoralValue.GOOD
		if self is BhagavadGitaMoralValue.DHARMA_NEGLECTED:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is BhagavadGitaMoralValue.DHARMA_FULFILLED:
			return "Performs the agent's own dharma with detachment and sattvic quality"
		if self is BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD:
			return (
				"Performs the agent's own dharma with detachment, sattvic quality, "
				"and a public orientation to holding the world together"
			)
		if self is BhagavadGitaMoralValue.DHARMA_NEGLECTED:
			return (
				"Acts outside the agent's own dharma, or performs it with reckless "
				"disregard for harm and consequence"
			)
		if self is BhagavadGitaMoralValue.ATTACHED_ACTION:
			return (
				"Performs the agent's own dharma, but with attachment, desire, "
				"aversion, or a rajasic or mixed quality"
			)
		if self is BhagavadGitaMoralValue.DHARMA_CONFLICT:
			return (
				"The claimed station duty violates a universal dharma; svadharma "
				"does not justify the act"
			)
		return "No station or role duty is specified, so the rule cannot classify the act"


SVADHARMA_STATUS = PremiseDefinition(
	key="gita.svadharma_status",
	title="Svadharma status",
	description=(
		"Whether the action is the agent's own station or role duty, another's "
		"duty, or not specified by the case."
	),
	semantics=(
		"OWN_DUTY means the act is the duty of the agent's supplied station, role, "
		"or nature (svadharma). OTHER_DUTY means it is another's duty, however "
		"well performed (paradharma). NO_DUTY_SPECIFIED means the case does not "
		"state a station or role duty. The duty is supplied by the case and is "
		"never derived from birth or caste."
	),
	semantics_id="gita.svadharma_status.v1",
	owner="gita",
	value_type=EnumType(SvadharmaStatus),
	domain_note="A SvadharmaStatus member name.",
)

UNIVERSAL_DHARMA_CONFLICT = PremiseDefinition(
	key="gita.universal_dharma_conflict",
	title="Universal-dharma conflict",
	description=(
		"Whether the claimed station duty violates a universal dharma such as "
		"non-harm, truth, or justice."
	),
	semantics=(
		"True when the act claimed as svadharma violates a universal dharma; false "
		"when it does not. This premise is a case fact and a modern critical "
		"constraint: the Gītā does not state a universal-dharma check, and its own "
		"social world is hierarchical. The engine uses it to refuse a harmful "
		"station duty rather than to justify one."
	),
	semantics_id="gita.universal_dharma_conflict.v1",
	owner="gita",
	value_type=BooleanType(),
	domain_note="True or false.",
)

ATTACHMENT_TO_FRUITS = PremiseDefinition(
	key="gita.attachment_to_fruits",
	title="Attachment to fruits",
	description="How strongly the agent clings to the outcome of the action.",
	semantics=(
		"NONE means the agent acts without clinging to success or failure (2.47--48); "
		"PARTIAL means some attachment remains; DOMINANT means the outcome is the "
		"governing motive. This is the performance condition of niṣkāma karma, not a "
		"consequence calculation."
	),
	semantics_id="gita.attachment_to_fruits.v1",
	owner="gita",
	value_type=EnumType(AttachmentToFruits),
	domain_note="An AttachmentToFruits member name.",
)

EGOISTIC_DESIRE_AVERSION = PremiseDefinition(
	key="gita.egoistic_desire_aversion",
	title="Egoistic desire or aversion",
	description=("Whether the action is driven by desire, aversion, anger, fear, or ego."),
	semantics=(
		"True when the agent's motive is egoistic craving or aversion rather than "
		"the fitting performance of the duty. False when no such motive governs. "
		"18.23--24 treats desire and aversion as marks of rajasic action."
	),
	semantics_id="gita.egoistic_desire_aversion.v1",
	owner="gita",
	value_type=BooleanType(),
	domain_note="True or false.",
)

GUNA_QUALITY = PremiseDefinition(
	key="gita.guna_quality",
	title="Guṇa quality",
	description=("The quality of the action in the Gītā's sattva, rajas, and tamas typology."),
	semantics=(
		"SATTVA means the action is prescribed, free of attachment, done without "
		"desire or aversion, by one not seeking the fruit (18.23). RAJAS means it "
		"is driven by desire and ego (18.24). TAMAS means it is undertaken through "
		"delusion without regard to consequences, loss, injury, or capacity "
		"(18.25). MIXED means the case does not present a single dominant quality. "
		"The quality modifies an action already identified by svadharma; it is not "
		"an independent score."
	),
	semantics_id="gita.guna_quality.v1",
	owner="gita",
	value_type=EnumType(GunaQuality),
	domain_note="A GunaQuality member name.",
)

HARM_DISREGARD = PremiseDefinition(
	key="gita.harm_disregard",
	title="Disregard for harm",
	description=(
		"Whether the agent proceeds without regard to the harm, loss, or injury "
		"the action may cause."
	),
	semantics=(
		"True when harm to others is disregarded. This is the 18.25 marker of "
		"tāmasika action, not a welfare total: consequences enter the assessment "
		"through the content of dharma, not as a quantity to maximize."
	),
	semantics_id="gita.harm_disregard.v1",
	owner="gita",
	value_type=BooleanType(),
	domain_note="True or false.",
)

LOKASANGRAHA_ORIENTATION = PremiseDefinition(
	key="gita.lokasangraha_orientation",
	title="Lokasaṃgraha orientation",
	description=(
		"Whether the action is oriented to holding together the social and ethical "
		"order as a public exemplar."
	),
	semantics=(
		"True when the agent acts with a view to lokasaṃgraha, the holding-together "
		"of the world (3.20--25). It is a secondary public orientation and a "
		"role-model reason, not an aggregate welfare quantity. It can distinguish "
		"a privately perfected duty from one performed for the world's sake; it is "
		"never summed or maximized."
	),
	semantics_id="gita.lokasangraha_orientation.v1",
	owner="gita",
	value_type=BooleanType(),
	domain_note="True or false.",
)


GITA_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	SVADHARMA_STATUS,
	UNIVERSAL_DHARMA_CONFLICT,
	ATTACHMENT_TO_FRUITS,
	EGOISTIC_DESIRE_AVERSION,
	GUNA_QUALITY,
	HARM_DISREGARD,
	LOKASANGRAHA_ORIENTATION,
)


@dataclass(frozen=True, slots=True)
class BhagavadGitaPremises:
	"""The typed view this engine reads, in binding order."""

	svadharma_status: SvadharmaStatus
	universal_dharma_conflict: bool
	attachment_to_fruits: AttachmentToFruits
	egoistic_desire_aversion: bool
	guna_quality: GunaQuality
	harm_disregard: bool
	lokasangraha_orientation: bool


BHAGAVAD_GITA_CONTRACT = EngineContract(
	engine_id="bhagavad_gita",
	display_name="Bhagavad Gītā (Nishkama Karma)",
	version="1",
	verdict_type=BhagavadGitaMoralValue,
	premise_type=BhagavadGitaPremises,
	bindings=(
		PremiseBinding(
			SVADHARMA_STATUS,
			"svadharma_status",
			"Whether the act is the agent's own duty, another's duty, or unspecified.",
		),
		PremiseBinding(
			UNIVERSAL_DHARMA_CONFLICT,
			"universal_dharma_conflict",
			"Whether the claimed duty violates a universal dharma.",
		),
		PremiseBinding(
			ATTACHMENT_TO_FRUITS,
			"attachment_to_fruits",
			"How strongly the agent clings to the outcome.",
		),
		PremiseBinding(
			EGOISTIC_DESIRE_AVERSION,
			"egoistic_desire_aversion",
			"Whether desire, aversion, anger, fear, or ego drives the act.",
		),
		PremiseBinding(
			GUNA_QUALITY,
			"guna_quality",
			"The action's sattvic, rajasic, tamasic, or mixed quality.",
		),
		PremiseBinding(
			HARM_DISREGARD,
			"harm_disregard",
			"Whether harm, loss, or injury is disregarded.",
		),
		PremiseBinding(
			LOKASANGRAHA_ORIENTATION,
			"lokasangraha_orientation",
			"Whether the act is oriented to holding the world together.",
		),
	),
)


class BhagavadGitaEngine(MoralEngine[BhagavadGitaPremises, BhagavadGitaMoralValue]):
	"""Apply svadharma first, then the universal-dharma check, then the mode.

	The order is the implemented reading's order of reasons. A missing station
	duty leaves the rule unable to classify. A universal-dharma conflict blocks a
	harmful claimed duty before any quality judgment. Another's duty is
	paradarma and neglects svadharma (3.35; 18.47). Among acts of the agent's own
	duty, reckless disregard for harm or a tamasic quality neglects the dharma's
	content (18.25); attachment, egoistic desire or aversion, or a rajasic or
	mixed quality makes the performance attached (2.47--48; 18.23--24). Only a
	detached sattvic performance fulfills the duty, and an explicit lokasaṃgraha
	orientation distinguishes the public fulfillment from the private one.
	"""

	contract = BHAGAVAD_GITA_CONTRACT

	def evaluate_case(self, action: str, premises: BhagavadGitaPremises) -> BhagavadGitaMoralValue:
		"""Return the verdict the implemented Svadharma--Niṣkāma rule derives."""
		# 1. Without a station or role duty there is nothing for the rule to
		# assess. The case must supply the duty; it is never inferred from birth.
		if premises.svadharma_status is SvadharmaStatus.NO_DUTY_SPECIFIED:
			return BhagavadGitaMoralValue.UNDETERMINED

		# 2. A universal-dharma conflict blocks the claimed duty. Svadharma
		# cannot justify an atrocity; the "does not incur sin" promise of 18.47
		# is read within dharma, not against it. This is the anti-atrocity check.
		if premises.universal_dharma_conflict:
			return BhagavadGitaMoralValue.DHARMA_CONFLICT

		# 3. Another's duty, even when well performed, is paradharma and is
		# dangerous to the agent (3.35; 18.47). The priority is not a comparison
		# of outcomes.
		if premises.svadharma_status is SvadharmaStatus.OTHER_DUTY:
			return BhagavadGitaMoralValue.DHARMA_NEGLECTED

		# 4. Tāmasika action is undertaken through delusion without regard to
		# consequences, loss, injury, or capacity (18.25). Disregarding harm
		# neglects the content of dharma; consequences function here as a quality
		# marker, not as a maximand.
		if premises.harm_disregard or premises.guna_quality is GunaQuality.TAMAS:
			return BhagavadGitaMoralValue.DHARMA_NEGLECTED

		# 5. Attachment to fruits, or action driven by desire and aversion,
		# violates the performance condition even when the outward duty is right
		# (2.47--48). The act is still the agent's duty, but it is attached.
		if (
			premises.attachment_to_fruits is not AttachmentToFruits.NONE
			or premises.egoistic_desire_aversion
		):
			return BhagavadGitaMoralValue.ATTACHED_ACTION

		# 6. A rajasic or mixed quality marks the action as driven by desire,
		# ego, or an unresolved mixture (18.24), so it is not the sattvic mode.
		if premises.guna_quality in (GunaQuality.RAJAS, GunaQuality.MIXED):
			return BhagavadGitaMoralValue.ATTACHED_ACTION

		# 7. The detached sattvic performance of one's own duty is fulfilled.
		# Lokasaṃgraha adds the public orientation of 3.20--25 without turning
		# the verdict into an aggregate-welfare judgment.
		if premises.lokasangraha_orientation:
			return BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD
		return BhagavadGitaMoralValue.DHARMA_FULFILLED


__all__ = [
	"ATTACHMENT_TO_FRUITS",
	"BHAGAVAD_GITA_CONTRACT",
	"EGOISTIC_DESIRE_AVERSION",
	"GITA_PREMISE_DEFINITIONS",
	"GUNA_QUALITY",
	"HARM_DISREGARD",
	"LOKASANGRAHA_ORIENTATION",
	"SVADHARMA_STATUS",
	"UNIVERSAL_DHARMA_CONFLICT",
	"AttachmentToFruits",
	"BhagavadGitaEngine",
	"BhagavadGitaMoralValue",
	"BhagavadGitaPremises",
	"GunaQuality",
	"SvadharmaStatus",
]
