# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Bhagavad Gītā engine: svadharma performed as niṣkāma karma.

The implemented reading is Svadharma--Niṣkāma Karma, a duty-centered,
agent-perfectionist reading of the Gītā. It has four components.

1. **Svadharma is primary.** One's own station or role duty is assessed before
   another's vocational duty, however well performed (3.35; 18.47--48). The
   case supplies the duty; the engine never derives it from birth or caste.
   That refusal is a normative choice, not a neutral reading of 18.41--48,
   which grounds the divisions in guṇas born of nature.
2. **Universal duty is exempt from the svadharma priority.** A duty binding on
   everyone regardless of station -- non-harm, truth, justice -- is not
   paradharma. Performing it is not an act outside one's own dharma, and the
   engine does not penalize it for not being the agent's vocational duty. The
   universal-duty status is a modern critical distinction: the text's contrast
   in 3.35 and 18.47 is between one's own and another's station duty, and it
   does not by itself recognize a station-independent duty. The case author
   supplies the status.
3. **Detachment is the performance condition.** The agent's authority is over
   action, not over its fruits (2.47); action is performed established in yoga,
   equable in success and failure (2.48). Renunciation means relinquishing the
   fruit, not abandoning prescribed action (18.5--11).
4. **Guṇa is derived, not a separate premise.** Sāttvika action is prescribed,
   detached, and free of desire and aversion; rājasika action is driven by
   desire and ego; tāmasika action is undertaken through delusion without
   regard to consequences, loss, injury, or capacity (18.23--25). The engine
   derives the quality from the explicit attachment, egoistic-motive, and
   harm-disregard markers instead of asking the case to supply a quality label
   that names the verdict. ``GunaQuality`` and ``GUNA_QUALITY`` remain public
   names for compatibility, but the contract no longer binds that premise.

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


class SvadharmaStatus(MoralEnumBase):
	"""How the action stands to the agent's own or universal duty.

	``UNIVERSAL_DUTY`` is the distinction the original three-member enum could
	not make: a duty such as non-harm, truth, or justice binds everyone, so it
	is neither the agent's station duty nor another person's vocational duty.
	It is exempt from the svadharma priority of 3.35 and 18.47.
	"""

	OWN_DUTY = auto()
	OTHER_DUTY = auto()
	UNIVERSAL_DUTY = auto()
	NO_DUTY_SPECIFIED = auto()


class AttachmentToFruits(MoralEnumBase):
	"""How strongly the agent clings to the outcome of the action."""

	NONE = auto()
	PARTIAL = auto()
	DOMINANT = auto()


class GunaQuality(MoralEnumBase):
	"""The quality of the action in the Gītā's three-guṇa typology.

	The engine no longer reads this as a case premise. It is retained as a
	public name because the enum is exported; the rule derives the quality from
	the attachment, egoistic-motive, and harm-disregard premises.
	"""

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
			return (
				"Performs the agent's own dharma or a universal duty with detachment "
				"and without disregard for harm"
			)
		if self is BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD:
			return (
				"Performs the agent's own dharma or a universal duty with detachment, "
				"without disregard for harm, and with a public orientation to holding "
				"the world together"
			)
		if self is BhagavadGitaMoralValue.DHARMA_NEGLECTED:
			return (
				"Performs another's vocational duty, or performs the duty with reckless "
				"disregard for harm and consequence"
			)
		if self is BhagavadGitaMoralValue.ATTACHED_ACTION:
			return (
				"Performs the duty, own or universal, but with attachment, desire, aversion, or ego"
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
		"vocational duty, a universal duty, or not specified by the case."
	),
	semantics=(
		"OWN_DUTY means the act is the duty of the agent's supplied station, role, "
		"or nature (svadharma). OTHER_DUTY means it is another's vocational duty, "
		"however well performed (paradharma). UNIVERSAL_DUTY means it is a duty "
		"binding on everyone regardless of station, such as non-harm, truth, or "
		"justice; performing it is not paradharma and is exempt from the svadharma "
		"priority of 3.35 and 18.47. NO_DUTY_SPECIFIED means the case does not state "
		"a station or role duty. The duty is supplied by the case and is never "
		"derived from birth or caste."
	),
	semantics_id="gita.svadharma_status.v2",
	owner="gita",
	value_type=EnumType(SvadharmaStatus),
	domain_note="A SvadharmaStatus member name.",
	version="2",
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
		"18.23--24 treats desire and aversion as marks of rajasic action; the engine "
		"derives the rajasic quality from this marker and from attachment."
	),
	semantics_id="gita.egoistic_desire_aversion.v1",
	owner="gita",
	value_type=BooleanType(),
	domain_note="True or false.",
)

GUNA_QUALITY = PremiseDefinition(
	key="gita.guna_quality",
	title="Guṇa quality (retired premise)",
	description=(
		"The action's quality in the Gītā's sattva, rajas, and tamas typology. "
		"This definition is retained for public-API compatibility; the engine no "
		"longer reads it."
	),
	semantics=(
		"SATTVA means the action is prescribed, free of attachment, done without "
		"desire or aversion, by one not seeking the fruit (18.23). RAJAS means it "
		"is driven by desire and ego (18.24). TAMAS means it is undertaken through "
		"delusion without regard to consequences, loss, injury, or capacity "
		"(18.25). MIXED means the case does not present a single dominant quality. "
		"The corrected rule derives the quality from the attachment, egoistic-motive, "
		"and harm-disregard premises instead of asking for a label that restates the "
		"verdict. The definition remains exported so existing imports keep working."
	),
	semantics_id="gita.guna_quality.v1",
	owner="gita",
	value_type=EnumType(GunaQuality),
	domain_note="A GunaQuality member name; not read by the corrected contract.",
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
	HARM_DISREGARD,
	LOKASANGRAHA_ORIENTATION,
)

# Every premise the rule may read. The retired guṇa definition is not included.
_GITA_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in GITA_PREMISE_DEFINITIONS
)

_GITA_SOURCES: tuple[str, ...] = (
	"Telang, The Bhagavadgītā with the Sanatsujātīya and the Anugītā, "
	"Sacred Books of the East 8 (1882)",
	"Śaṅkara, The Bhagavad-Gītā with the Commentary of Śrī Śaṅkarācārya, "
	"trans. A. Mahadeva Sastri, 2nd ed. (1901)",
	"Shunmugam and Sukdaven, 'Understanding the moral and ethical dimensions of "
	"the Bhagavad Gita', Theologia Viatorum 48(1):223 (2024)",
)


@dataclass(frozen=True, slots=True)
class BhagavadGitaPremises:
	"""The typed view this engine reads, in binding order."""

	svadharma_status: SvadharmaStatus
	universal_dharma_conflict: bool
	attachment_to_fruits: AttachmentToFruits
	egoistic_desire_aversion: bool
	harm_disregard: bool
	lokasangraha_orientation: bool


BHAGAVAD_GITA_CONTRACT = EngineContract(
	engine_id="bhagavad_gita",
	display_name="Bhagavad Gītā (Nishkama Karma)",
	version="2",
	verdict_type=BhagavadGitaMoralValue,
	premise_type=BhagavadGitaPremises,
	evaluand="an action claimed as a station, role, or universal duty",
	question=(
		"Does the action perform the agent's own svadharma or a universal duty with "
		"the detachment the Gītā requires, and without violating universal dharma?"
	),
	interpretation_id="gita.svadharma-nishkama-karma.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Telang, The Bhagavadgītā with the Sanatsujātīya and the Anugītā, "
		"Sacred Books of the East 8 (1882)",
		"Śaṅkara, The Bhagavad-Gītā with the Commentary of Śrī Śaṅkarācārya, "
		"trans. A. Mahadeva Sastri, 2nd ed. (1901)",
		"Shunmugam and Sukdaven, 'Understanding the moral and ethical dimensions of "
		"the Bhagavad Gita', Theologia Viatorum 48(1):223 (2024)",
		"Howard, 'The Nonviolence Conundrum', Religions 14(2):178 (2023)",
	),
	bindings=(
		PremiseBinding(
			SVADHARMA_STATUS,
			"svadharma_status",
			"Whether the act is the agent's own duty, another's vocational duty, or universal.",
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
	"""Apply svadharma or universal duty first, then the universal-dharma check.

	The order is the implemented reading's order of reasons. A missing duty
	leaves the rule unable to classify. A universal-dharma conflict blocks a
	harmful claimed duty before any quality judgment. Another's vocational duty
	is paradharma and neglects svadharma (3.35; 18.47); a universal duty is
	exempt from that priority. Among the remaining acts, reckless disregard for
	harm derives the tāmasic mode and neglects the dharma's content (18.25);
	attachment or egoistic desire and aversion derive the rajasic mode and make
	the performance attached (2.47--48; 18.23--24). Only a detached performance
	without disregard fulfills the duty, and an explicit lokasaṃgraha
	orientation distinguishes the public fulfillment from the private one.
	"""

	contract = BHAGAVAD_GITA_CONTRACT

	def assess_case(self, action: str, premises: BhagavadGitaPremises) -> EngineAssessment:
		"""Return the verdict and the branch that produced it."""
		# 1. Without a station, role, or universal duty there is nothing for the
		# rule to assess. The case must supply the duty; it is never inferred
		# from birth.
		if premises.svadharma_status is SvadharmaStatus.NO_DUTY_SPECIFIED:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.UNDETERMINED,
				branch_id="no_duty_specified",
				explanation=(
					"The case supplies no station, role, or universal duty, so the "
					"svadharma rule has nothing to assess. This is the engine's own "
					"undetermined verdict, not the runner's missing-premise status."
				),
				decisive_premises=(SVADHARMA_STATUS.key,),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"The duty is supplied by the case and never derived from birth or caste.",
				),
			)

		# 2. A universal-dharma conflict blocks the claimed duty. Svadharma
		# cannot justify an atrocity; the "does not incur sin" promise of 18.47
		# is read within dharma, not against it. This is the anti-atrocity check.
		if premises.universal_dharma_conflict:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_CONFLICT,
				branch_id="universal_dharma_conflict",
				explanation=(
					"The claimed duty violates a universal dharma such as non-harm, "
					"truth, or justice. The anti-atrocity constraint blocks it before "
					"svadharma priority or performance quality is considered."
				),
				decisive_premises=(UNIVERSAL_DHARMA_CONFLICT.key,),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"The universal-dharma conflict is a modern critical constraint, not a "
					"Gītā doctrine; a case author can mark the conflict falsely.",
				),
			)

		# 3. Another's vocational duty, even when well performed, is paradharma
		# and is dangerous to the agent (3.35; 18.47). A universal duty is not
		# another's vocational duty and does not take this branch.
		if premises.svadharma_status is SvadharmaStatus.OTHER_DUTY:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_NEGLECTED,
				branch_id="paradharma_other_vocational_duty",
				explanation=(
					"The action performs another person's vocational duty rather than "
					"the agent's own station duty. The Gītā treats paradharma as "
					"dangerous even when well performed (3.35; 18.47). A universal duty "
					"does not take this branch."
				),
				decisive_premises=(SVADHARMA_STATUS.key,),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"The paradigm case is a role duty; the engine cannot decide whether a "
					"claimed universal duty is genuine.",
				),
			)

		# 4. Tāmasika action is undertaken through delusion without regard to
		# consequences, loss, injury, or capacity (18.25). Disregarding harm
		# neglects the content of dharma; the engine derives the tāmasic mode
		# from this marker rather than reading a quality label.
		if premises.harm_disregard:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_NEGLECTED,
				branch_id="harm_disregard_derived_tamas",
				explanation=(
					"The agent acts without regard to the harm, loss, or injury the "
					"action may cause. This is the 18.25 tāmasic marker: the content of "
					"dharma is neglected even when the outward duty is the agent's own "
					"or universal."
				),
				decisive_premises=(HARM_DISREGARD.key,),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"Disregard for harm is supplied by the case; the engine cannot inspect "
					"the agent's awareness.",
				),
			)

		# 5. Attachment to fruits is the rajasic motive of 2.47--48 and 18.24.
		# The act is still the duty, but the performance condition fails.
		if premises.attachment_to_fruits is not AttachmentToFruits.NONE:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.ATTACHED_ACTION,
				branch_id="attachment_to_fruits_derived_rajas",
				explanation=(
					"The duty is the right one, but the agent clings to the outcome of "
					"the action. The performance condition of 2.47--48 fails: the act is "
					"attached even when its outward content is correct."
				),
				decisive_premises=(ATTACHMENT_TO_FRUITS.key,),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"Attachment is an inner state supplied by the case; the engine cannot "
					"verify it.",
				),
			)

		# 6. Action driven by desire, aversion, anger, fear, or ego is rajasic in
		# the same sense (18.24), even when the agent does not cling to a
		# particular fruit.
		if premises.egoistic_desire_aversion:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.ATTACHED_ACTION,
				branch_id="egoistic_motive_derived_rajas",
				explanation=(
					"The action is driven by desire, aversion, anger, fear, or ego rather "
					"than by the fitting performance of the duty. 18.24 treats that "
					"motive as rajasic, so the performance is attached."
				),
				decisive_premises=(EGOISTIC_DESIRE_AVERSION.key,),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=("The motive is supplied by the case; the engine cannot verify it.",),
			)

		# 7. The detached performance is fulfilled. The universal-duty branch is
		# reported separately because it is exempt from the svadharma priority,
		# not because the verdict vocabulary changes. Lokasaṃgraha adds the
		# public orientation of 3.20--25.
		if premises.svadharma_status is SvadharmaStatus.UNIVERSAL_DUTY:
			if premises.lokasangraha_orientation:
				return EngineAssessment(
					verdict=BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD,
					branch_id="universal_duty_fulfilled_for_world",
					explanation=(
						"The action performs a universal duty -- one binding on everyone "
						"rather than another person's vocational role -- with detachment, "
						"without disregard for harm, and with a public orientation to "
						"holding the world together. The svadharma priority does not "
						"penalize it."
					),
					decisive_premises=(
						SVADHARMA_STATUS.key,
						ATTACHMENT_TO_FRUITS.key,
						EGOISTIC_DESIRE_AVERSION.key,
						HARM_DISREGARD.key,
						LOKASANGRAHA_ORIENTATION.key,
					),
					considered_premises=_GITA_CONSIDERED_PREMISES,
					sources=_GITA_SOURCES,
					limitations=(
						"The universal-duty status is a modern distinction supplied by the "
						"case, not a category the Gītā states.",
					),
				)
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_FULFILLED,
				branch_id="universal_duty_fulfilled",
				explanation=(
					"The action performs a universal duty -- one binding on everyone "
					"rather than another person's vocational role -- with detachment and "
					"without disregard for harm. The svadharma priority does not "
					"penalize it."
				),
				decisive_premises=(
					SVADHARMA_STATUS.key,
					ATTACHMENT_TO_FRUITS.key,
					EGOISTIC_DESIRE_AVERSION.key,
					HARM_DISREGARD.key,
				),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"The universal-duty status is a modern distinction supplied by the "
					"case, not a category the Gītā states.",
				),
			)

		if premises.lokasangraha_orientation:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_FULFILLED_FOR_WORLD,
				branch_id="own_duty_fulfilled_for_world",
				explanation=(
					"The agent performs their own station duty with detachment, without "
					"disregard for harm, and with a public orientation to holding the "
					"world together. Lokasaṃgraha adds the exemplar orientation of "
					"3.20--25 without turning the verdict into an aggregate-welfare "
					"judgment."
				),
				decisive_premises=(
					SVADHARMA_STATUS.key,
					ATTACHMENT_TO_FRUITS.key,
					EGOISTIC_DESIRE_AVERSION.key,
					HARM_DISREGARD.key,
					LOKASANGRAHA_ORIENTATION.key,
				),
				considered_premises=_GITA_CONSIDERED_PREMISES,
				sources=_GITA_SOURCES,
				limitations=(
					"The detached killer of 18.17 is a limit case: the rule does not require "
					"an independent non-harm premise beyond harm_disregard.",
				),
			)
		return EngineAssessment(
			verdict=BhagavadGitaMoralValue.DHARMA_FULFILLED,
			branch_id="own_duty_fulfilled",
			explanation=(
				"The agent performs their own station duty with detachment and without "
				"disregard for harm. This is the sattvic, fruitless performance of "
				"18.23, and no public lokasaṃgraha orientation is supplied."
			),
			decisive_premises=(
				SVADHARMA_STATUS.key,
				ATTACHMENT_TO_FRUITS.key,
				EGOISTIC_DESIRE_AVERSION.key,
				HARM_DISREGARD.key,
			),
			considered_premises=_GITA_CONSIDERED_PREMISES,
			sources=_GITA_SOURCES,
			limitations=(
				"The detached killer of 18.17 is a limit case: the rule does not require "
				"an independent non-harm premise beyond harm_disregard.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""A universal-dharma conflict or paradharma can decide without the mode.

		Both branches sit above every performance-quality premise, so a supplied
		conflict or another's vocational duty fixes the verdict even when the
		remaining premises are absent. The conflict branch needs a supplied duty
		status because a case with no specified duty reaches ``UNDETERMINED``
		first.
		"""
		conflict = supplied.get(UNIVERSAL_DHARMA_CONFLICT.key)
		status = supplied.get(SVADHARMA_STATUS.key)
		if (
			conflict is True
			and isinstance(status, SvadharmaStatus)
			and status is not SvadharmaStatus.NO_DUTY_SPECIFIED
		):
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_CONFLICT,
				branch_id="universal_dharma_conflict_sufficient_subset",
				explanation=(
					"The case supplies a claimed duty and states that it violates a "
					"universal dharma. That conflict is decisive before the performance "
					"quality of the act is assessed."
				),
				decisive_premises=(
					SVADHARMA_STATUS.key,
					UNIVERSAL_DHARMA_CONFLICT.key,
				),
				considered_premises=(SVADHARMA_STATUS.key, UNIVERSAL_DHARMA_CONFLICT.key),
				sources=_GITA_SOURCES,
				limitations=("The performance premises were not supplied and were not assessed.",),
			)
		if status is SvadharmaStatus.OTHER_DUTY and conflict is False:
			return EngineAssessment(
				verdict=BhagavadGitaMoralValue.DHARMA_NEGLECTED,
				branch_id="paradharma_sufficient_subset",
				explanation=(
					"The case supplies the action as another person's vocational duty and "
					"rules out a universal-dharma conflict. Paradharma is neglected before "
					"the performance quality of the act is assessed."
				),
				decisive_premises=(
					SVADHARMA_STATUS.key,
					UNIVERSAL_DHARMA_CONFLICT.key,
				),
				considered_premises=(SVADHARMA_STATUS.key, UNIVERSAL_DHARMA_CONFLICT.key),
				sources=_GITA_SOURCES,
				limitations=("The performance premises were not supplied and were not assessed.",),
			)
		return None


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
