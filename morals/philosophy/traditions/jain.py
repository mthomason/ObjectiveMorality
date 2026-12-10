# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Jain engine: intention-sensitive graded non-harm under carefulness.

The implemented reading is an ethics of *ahiṃsā* under *apramatta*, the
carefulness that the tradition treats as the operative norm. It has five
components.

1. **Ahiṃsā is the central constraint.** The five vows begin with abstention
   from injury (Tattvārthasūtra 7.1). The Ācārāṅga opens with the "Knowledge of
   the Weapon": injury to earth-, water-, fire-, air-, plant-, and animal-bodies,
   whether done, caused, or approved (I.1.2--6). The ground is the value of
   life: all beings are fond of life and hate pain (I.2.3.4).
2. **The operative distinction is carefulness, not intention alone.**
   Tattvārthasūtra 7.13 defines injury as the hurting of vitalities through
   passional or careless activity (*pramattayoga*). The careless stand outside
   the religious life; the careful lead it (Ācārāṅga I.4.1.5). Carefulness is
   distinct from intention: ignorance and carelessness can themselves
   constitute an intent to harm (Donaldson 2019; Granoff 1992). A careless act
   that completes no injury is still a failure of *apramatta*, so it is not
   called careful non-harm; the engine reports ``CARELESS_ACTION``.
3. **Harm is graded.** The case grades the harm by life-form, by level, by mode
   (doing, causing, approving), by vow level (the full *mahāvrata* or the lay
   *aṇuvrata*), and by necessity and available alternatives. The engine does not
   compute a karma score; karma is the causal-soteriological mechanism, not a
   metric. The verdict vocabulary names the moral quality of the action.
4. **Anekāntavāda is epistemic humility, not permissiveness.** The doctrine of
   perspectives treats an action as classifiable from more than one standpoint.
   The engine records whether the classification is unresolved and defers only
   the otherwise careful, non-intentional case. Clear intention, carelessness,
   and a vow violation are not deferred; the perspective premise cannot
   license violence.
5. **Role differentiates the standard.** The lay *aṇuvratas* permit the
   necessary, careful residue of harm to one-sensed life; they do not permit a
   foreseen or negligent killing of a mobile being (a two-to-four- or
   five-sensed animal). The monastic *mahāvrata* requires abstention and treats
   every harm to a sentient animal, and every significant or avoidable harm, as
   a violation. The one exception is the minimal, unavoidable harm to
   one-sensed life that remains within careful embodied action; the tradition's
   graded ascetic practice (Ācārāṅga I.4.4.1, as read by Donaldson 2019) is
   modeled as the residue of carefulness, not as a permission.

The less-harmful-alternative premise is the shared definition
``shared.less_harmful_alternative_available``: the same operational fact is
read by Natural Law's double-effect condition and by this engine's carefulness
condition, with different moral significance. The module keeps
``LESS_HARMFUL_ALTERNATIVE`` as its compatibility alias for the shared
definition. Existing case documents that use the former
``jain.less_harmful_alternative_available`` key must migrate to the shared key
when the coordinator publishes the renamed contract.

The engine is Śvetāmbara-leaning because the inspected canon is SBE 22 and SBE
45, with the Tattvārthasūtra in Jaini's translation. It does not model
*sallekhanā*, the monastic-medicine dispute, or the full karma doctrine. Those
are recorded as limitations on the public page. The corpus is thinner than the
Gītā's, and this is a corrected second-pass reading, not a claim to represent
all Jain traditions.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping, Optional

from ..base import MoralEnumBase
from ..contracts import (
	PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE,
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class HarmLevel(MoralEnumBase):
	"""A coarse level of injury to living beings."""

	NONE = auto()
	MINIMAL = auto()
	SIGNIFICANT = auto()
	LETHAL = auto()


class LifeForm(MoralEnumBase):
	"""The kind of being harmed, in the tradition's graded life-form taxonomy."""

	NONE = auto()
	ONE_SENSED = auto()
	TWO_TO_FOUR_SENSED = auto()
	FIVE_SENSED = auto()


class Intentionality(MoralEnumBase):
	"""How the harm stands to the agent's intention and foresight."""

	NONE = auto()
	FORESEEN = auto()
	NEGLIGENT = auto()
	INTENDED = auto()


class CareLevel(MoralEnumBase):
	"""How carefully the agent acts toward the living beings affected."""

	CAREFUL = auto()
	ORDINARY = auto()
	CARELESS = auto()


class HarmMode(MoralEnumBase):
	"""The agent's mode of participation in the harm."""

	DIRECT = auto()
	CAUSED = auto()
	APPROVED = auto()


class VowLevel(MoralEnumBase):
	"""The vow standard the agent has undertaken."""

	ANUVRATA = auto()
	MAHAVRATA = auto()


class PerspectiveClarity(MoralEnumBase):
	"""Whether the case's classification of the action is settled."""

	CLEAR = auto()
	UNRESOLVED = auto()


class JainMoralValue(PhilosophicalMoralValue):
	"""What the implemented care-sensitive Jain reading can conclude."""

	CAREFUL_NONHARM = auto()
	CARELESS_ACTION = auto()
	GRADED_HARM = auto()
	CARELESS_HARM = auto()
	VIOLENT_INTENTION = auto()
	VOW_VIOLATION = auto()
	PERSPECTIVE_UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the Jain verdict onto the shared comparison scale.

		``GRADED_HARM`` is a permitted but karmically imperfect action, so it
		projects to ``NEUTRAL``. ``PERSPECTIVE_UNDETERMINED`` records an
		epistemic limit, not a permission. The karma doctrine itself is not
		reduced to this scale.
		"""
		if self is JainMoralValue.CAREFUL_NONHARM:
			return MoralValue.GOOD
		if self is JainMoralValue.GRADED_HARM:
			return MoralValue.NEUTRAL
		if self is JainMoralValue.PERSPECTIVE_UNDETERMINED:
			return MoralValue.NEUTRAL
		return MoralValue.BAD

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is JainMoralValue.CAREFUL_NONHARM:
			return (
				"No harm occurred, or harm was neither intended nor foreseen under careful action"
			)
		if self is JainMoralValue.CARELESS_ACTION:
			return (
				"The act fails the standard of carefulness through negligence or "
				"insufficient care, although no injury was completed"
			)
		if self is JainMoralValue.GRADED_HARM:
			return (
				"A foreseen harm is necessary, carefully minimized, and not "
				"intended; it remains a graded karmic imperfection"
			)
		if self is JainMoralValue.CARELESS_HARM:
			return (
				"Harm follows from negligence, insufficient care, unnecessary "
				"action, or an available less harmful alternative"
			)
		if self is JainMoralValue.VIOLENT_INTENTION:
			return "The agent intends the harm, or consents to it by approving it"
		if self is JainMoralValue.VOW_VIOLATION:
			return (
				"A harm violates the agent's undertaken vow: under the full vow, harm "
				"to a sentient animal or significant or avoidable harm; under the lay "
				"vow, a foreseen or negligent killing of a mobile being"
			)
		return (
			"The harm classification depends on an unresolved perspective; the "
			"rule declines to pronounce"
		)


HARM_LEVEL = PremiseDefinition(
	key="jain.harm_level",
	title="Harm level",
	description="The level of injury to living beings that the action causes.",
	semantics=(
		"NONE means no living being is injured; MINIMAL means a slight or "
		"one-sensed injury; SIGNIFICANT means a serious injury to sentient life; "
		"LETHAL means death. The level is a case fact and a coarse grading "
		"input, not a utility quantity."
	),
	semantics_id="jain.harm_level.v1",
	owner="jain",
	value_type=EnumType(HarmLevel),
	domain_note="A HarmLevel member name.",
)

LIFE_FORM = PremiseDefinition(
	key="jain.life_form",
	title="Life-form harmed",
	description=("The kind of being harmed: none, one-sensed, two-to-four-sensed, or five-sensed."),
	semantics=(
		"NONE means no being is harmed; ONE_SENSED means an earth-, water-, fire-, "
		"air-, or plant-bodied being; TWO_TO_FOUR_SENSED means an animal with two "
		"to four senses; FIVE_SENSED means a human or other five-sensed animal. "
		"The tradition grades karmic gravity by life-form; the engine uses the "
		"grade to distinguish the monastic residue from a full-vow violation and "
		"to bar the killing of mobile beings under the lay vow, not to compute a "
		"karma score."
	),
	semantics_id="jain.life_form.v1",
	owner="jain",
	value_type=EnumType(LifeForm),
	domain_note="A LifeForm member name.",
)

INTENTIONALITY = PremiseDefinition(
	key="jain.intentionality",
	title="Intentionality",
	description=(
		"How the harm stands to the agent's intention and foresight: none, "
		"foreseen, negligent, or intended."
	),
	semantics=(
		"NONE means the agent neither intended nor foresaw the harm; FORESEEN "
		"means the agent knew the harm would or could occur but did not intend it; "
		"NEGLIGENT means the harm follows from inattention or failure to know what "
		"the agent should have known; INTENDED means the agent aims at the harm. "
		"Intentionality does not replace carefulness: a careless agent can be "
		"culpable without intending the harm."
	),
	semantics_id="jain.intentionality.v1",
	owner="jain",
	value_type=EnumType(Intentionality),
	domain_note="An Intentionality member name.",
)

CARE_LEVEL = PremiseDefinition(
	key="jain.care_level",
	title="Care level",
	description=("How carefully the agent acts toward the living beings affected by the action."),
	semantics=(
		"CAREFUL means the agent knows the situation, controls mind, speech, and "
		"body, attends to direct and indirect harm, and keeps reducing harm; "
		"ORDINARY means the agent takes usual precautions without the vigilance "
		"the tradition calls apramatta; CARELESS means the agent is heedless or "
		"negligent. Carefulness is judged from independent markers, not inferred "
		"from the verdict."
	),
	semantics_id="jain.care_level.v1",
	owner="jain",
	value_type=EnumType(CareLevel),
	domain_note="A CareLevel member name.",
)

MODE = PremiseDefinition(
	key="jain.mode",
	title="Mode of harm",
	description=(
		"Whether the agent does the harm directly, causes another to do it, or "
		"approves of its being done."
	),
	semantics=(
		"DIRECT is the agent's own act (kṛta); CAUSED is the agent's causing "
		"another to act (kārita); APPROVED is the agent's consenting to or "
		"approving another's harmful act (anumodana). The Ācārāṅga and the "
		"Sūtrakṛtāṅga treat all three as modes of injury. The engine treats "
		"approval as consent to harm and grades direct and caused harm through the "
		"same care and necessity conditions."
	),
	semantics_id="jain.mode.v1",
	owner="jain",
	value_type=EnumType(HarmMode),
	domain_note="A HarmMode member name.",
)

VOW_LEVEL = PremiseDefinition(
	key="jain.vow_level",
	title="Vow level",
	description="The vow standard the agent has undertaken: lay or full.",
	semantics=(
		"ANUVRATA is the layperson's partial vow, which permits the necessary, "
		"careful residue of harm to one-sensed life but does not permit a foreseen "
		"or negligent killing of a mobile two-to-four- or five-sensed being. "
		"MAHAVRATA is the monastic full vow, which requires abstention from injury. "
		"The vow level is a role premise supplied by the case; the engine does not "
		"infer it from a person's status."
	),
	semantics_id="jain.vow_level.v2",
	owner="jain",
	value_type=EnumType(VowLevel),
	domain_note="A VowLevel member name.",
	version="2",
)

NECESSITY = PremiseDefinition(
	key="jain.necessity",
	title="Necessity",
	description=("Whether the harm is necessary to prevent greater harm or to sustain life."),
	semantics=(
		"True when the harm is required for a legitimate necessity such as safe "
		"drinking water, medical treatment, or defense against aggression; false "
		"when the harm serves convenience or an optional end. Necessity does not "
		"make harm pure; it is one condition of a graded, carefully minimized harm."
	),
	semantics_id="jain.necessity.v1",
	owner="jain",
	value_type=BooleanType(),
	domain_note="True or false.",
)

# The shared definition is imported so Natural Law and Jain read one operational
# fact. The module-level alias preserves the public name and the old import.
LESS_HARMFUL_ALTERNATIVE = PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE

PERSPECTIVE_CLARITY = PremiseDefinition(
	key="jain.perspective_clarity",
	title="Perspective clarity",
	description=(
		"Whether the case's classification of the action as harmful or non-harmful "
		"is settled or depends on an unresolved perspective."
	),
	semantics=(
		"CLEAR means the case's classification is settled on the supplied facts; "
		"UNRESOLVED means the action is harmful from one perspective and "
		"non-harmful or permitted from another, and the case does not settle the "
		"classification. This is anekāntavāda as epistemic humility, not a "
		"permission: it defers only the otherwise careful, non-intentional case."
	),
	semantics_id="jain.perspective_clarity.v1",
	owner="jain",
	value_type=EnumType(PerspectiveClarity),
	domain_note="A PerspectiveClarity member name.",
)


JAIN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	HARM_LEVEL,
	LIFE_FORM,
	INTENTIONALITY,
	CARE_LEVEL,
	MODE,
	VOW_LEVEL,
	NECESSITY,
	LESS_HARMFUL_ALTERNATIVE,
	PERSPECTIVE_CLARITY,
)

_JAIN_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in JAIN_PREMISE_DEFINITIONS
)

_JAIN_SOURCES: tuple[str, ...] = (
	"Umāsvāti, Tattvārthādhigama Sūtra, trans. J. L. Jaini, Sacred Books of the Jainas II (1920)",
	"Ācārāṅga Sūtra and Kalpa Sūtra, trans. Hermann Jacobi, Sacred Books of the East 22 (1884)",
	"Donaldson, 'Bioethics and Jainism: From Ahiṃsā to an Applied Ethics of "
	"Carefulness', Religions 10(4):243 (2019)",
	"Howard, 'The Nonviolence Conundrum', Religions 14(2):178 (2023)",
)


@dataclass(frozen=True, slots=True)
class JainPremises:
	"""The typed view this engine reads, in binding order."""

	harm_level: HarmLevel
	life_form: LifeForm
	intentionality: Intentionality
	care_level: CareLevel
	mode: HarmMode
	vow_level: VowLevel
	necessity: bool
	less_harmful_alternative_available: bool
	perspective_clarity: PerspectiveClarity


JAIN_CONTRACT = EngineContract(
	engine_id="jain",
	display_name="Jain (Ahimsa)",
	version="2",
	verdict_type=JainMoralValue,
	premise_type=JainPremises,
	evaluand="an action that affects living beings, under an undertaken vow",
	question=(
		"Does the action meet the care standard (apramatta) for the harm it does, "
		"under the agent's lay or full vow?"
	),
	interpretation_id="jain.care-sensitive-ahimsa.v2",
	maturity="preview",
	public_sources=(
		"Umāsvāti, Tattvārthādhigama Sūtra, trans. J. L. Jaini, "
		"Sacred Books of the Jainas II (1920)",
		"Ācārāṅga Sūtra and Kalpa Sūtra, trans. Hermann Jacobi, Sacred Books of the East 22 (1884)",
		"Donaldson, 'Bioethics and Jainism: From Ahiṃsā to an Applied Ethics of "
		"Carefulness', Religions 10(4):243 (2019)",
		"Howard, 'The Nonviolence Conundrum', Religions 14(2):178 (2023)",
	),
	bindings=(
		PremiseBinding(HARM_LEVEL, "harm_level", "The level of injury caused."),
		PremiseBinding(LIFE_FORM, "life_form", "The kind of being harmed."),
		PremiseBinding(
			INTENTIONALITY,
			"intentionality",
			"How the harm stands to intention and foresight.",
		),
		PremiseBinding(CARE_LEVEL, "care_level", "How carefully the agent acts."),
		PremiseBinding(MODE, "mode", "Whether the agent does, causes, or approves harm."),
		PremiseBinding(VOW_LEVEL, "vow_level", "The lay or full vow standard."),
		PremiseBinding(
			NECESSITY,
			"necessity",
			"Whether the harm is necessary for a legitimate end.",
		),
		PremiseBinding(
			LESS_HARMFUL_ALTERNATIVE,
			"less_harmful_alternative_available",
			"Whether the same intended end could have been achieved with less harm.",
		),
		PremiseBinding(
			PERSPECTIVE_CLARITY,
			"perspective_clarity",
			"Whether the harm classification is settled.",
		),
	),
)


class JainEngine(MoralEngine[JainPremises, JainMoralValue]):
	"""Apply the graded care-sensitive rule in the order of its conditions.

	Clear violent intention comes first, because no carefulness or perspective
	can excuse an intended or approved harm. A completed harm is then assessed
	against carelessness and the vow standard: the full vow admits only the
	minimal, unavoidable one-sensed residue of careful embodied action, while
	the lay vow bars a foreseen or negligent killing of a mobile being.
	Negligence and insufficient care are careless harm even without intention.
	An unresolved perspective defers only the otherwise careful,
	non-intentional case. A careful, foreseen harm that is necessary and has no
	less harmful alternative is a graded harm: permitted under the lay standard
	but still karmically imperfect.
	"""

	contract = JAIN_CONTRACT

	def assess_case(self, action: str, premises: JainPremises) -> EngineAssessment:
		"""Return the verdict and the branch that produced it."""
		# 1. Intended harm is the paradigm violation, and approving another's
		# harm is consent to it (Ācārāṅga I.1.3--4; Sūtrakṛtāṅga 1.1.1.3).
		# Neither care nor an unresolved perspective can excuse it.
		if premises.intentionality is Intentionality.INTENDED:
			return EngineAssessment(
				verdict=JainMoralValue.VIOLENT_INTENTION,
				branch_id="intended_harm",
				explanation=(
					"The agent intends the harm. Intended injury is the paradigm "
					"violation of ahiṃsā; neither carefulness nor an unresolved "
					"perspective can excuse it."
				),
				decisive_premises=(INTENTIONALITY.key,),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
			)
		if premises.mode is HarmMode.APPROVED:
			return EngineAssessment(
				verdict=JainMoralValue.VIOLENT_INTENTION,
				branch_id="approved_harm",
				explanation=(
					"The agent approves another's harmful act. The Ācārāṅga and the "
					"Sūtrakṛtāṅga treat approval as a mode of injury, so it is consent "
					"to the harm rather than a lesser participation."
				),
				decisive_premises=(MODE.key,),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
			)

		# 2. No completed injury means no violation of ahiṃsā, but the verdict
		# must still reflect the care standard. A negligent or careless near-miss
		# is not careful non-harm: apramatta is a norm of the act, not only of
		# its result (TS 7.13; Ācārāṅga I.4.1.5).
		if premises.harm_level is HarmLevel.NONE:
			if premises.intentionality is Intentionality.NEGLIGENT:
				return EngineAssessment(
					verdict=JainMoralValue.CARELESS_ACTION,
					branch_id="negligent_action_without_injury",
					explanation=(
						"The action completes no injury, but the harm was negligent: the "
						"agent failed to attend to what they should have known. The act "
						"fails the standard of carefulness, so it is not careful non-harm."
					),
					decisive_premises=(HARM_LEVEL.key, INTENTIONALITY.key),
					considered_premises=_JAIN_CONSIDERED_PREMISES,
					sources=_JAIN_SOURCES,
				)
			if premises.care_level is not CareLevel.CAREFUL:
				return EngineAssessment(
					verdict=JainMoralValue.CARELESS_ACTION,
					branch_id="careless_action_without_injury",
					explanation=(
						"The action completes no injury, but the agent acts without the "
						"vigilance the tradition calls apramatta. Carelessness is a failure "
						"of the act's mode, so the rule does not call the near-miss careful "
						"non-harm."
					),
					decisive_premises=(HARM_LEVEL.key, CARE_LEVEL.key),
					considered_premises=_JAIN_CONSIDERED_PREMISES,
					sources=_JAIN_SOURCES,
				)
			return EngineAssessment(
				verdict=JainMoralValue.CAREFUL_NONHARM,
				branch_id="careful_action_without_injury",
				explanation=(
					"No living being is injured, and the agent acted carefully and without "
					"negligence. With no completed injury and no failure of carefulness, "
					"the act does not violate ahiṃsā."
				),
				decisive_premises=(HARM_LEVEL.key, CARE_LEVEL.key, INTENTIONALITY.key),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
			)

		# 3. The full vow requires abstention. Harm to a sentient animal, any
		# significant or lethal harm, or an avoidable or unnecessary harm is a
		# violation. Only the minimal, unavoidable one-sensed residue of careful
		# embodied action falls through to the graded layer. The graded ascetic
		# practice is documented on the public page; the stricter reading that
		# treats every harm as a violation is a rival.
		if premises.vow_level is VowLevel.MAHAVRATA:
			if premises.life_form in (LifeForm.TWO_TO_FOUR_SENSED, LifeForm.FIVE_SENSED):
				return EngineAssessment(
					verdict=JainMoralValue.VOW_VIOLATION,
					branch_id="full_vow_mobile_being_harm",
					explanation=(
						"The agent has undertaken the full vow, and the harm falls on a "
						"mobile two-to-four- or five-sensed being. The mahāvrata requires "
						"abstention from such injury."
					),
					decisive_premises=(VOW_LEVEL.key, LIFE_FORM.key),
					considered_premises=_JAIN_CONSIDERED_PREMISES,
					sources=_JAIN_SOURCES,
				)
			if premises.harm_level in (HarmLevel.SIGNIFICANT, HarmLevel.LETHAL):
				return EngineAssessment(
					verdict=JainMoralValue.VOW_VIOLATION,
					branch_id="full_vow_significant_or_lethal_harm",
					explanation=(
						"The agent has undertaken the full vow, and the harm is significant "
						"or lethal. The mahāvrata does not admit that degree of injury, even "
						"to one-sensed life."
					),
					decisive_premises=(VOW_LEVEL.key, HARM_LEVEL.key),
					considered_premises=_JAIN_CONSIDERED_PREMISES,
					sources=_JAIN_SOURCES,
				)
			if premises.less_harmful_alternative_available or not premises.necessity:
				return EngineAssessment(
					verdict=JainMoralValue.VOW_VIOLATION,
					branch_id="full_vow_avoidable_or_unnecessary_harm",
					explanation=(
						"The agent has undertaken the full vow, and the harm was avoidable or "
						"unnecessary. The tradition's graded ascetic restraint permits only "
						"the minimal, unavoidable residue of careful embodied action."
					),
					decisive_premises=(
						VOW_LEVEL.key,
						LESS_HARMFUL_ALTERNATIVE.key,
						NECESSITY.key,
					),
					considered_premises=_JAIN_CONSIDERED_PREMISES,
					sources=_JAIN_SOURCES,
					limitations=(
						"The minimal one-sensed residue branch is a modeling choice; a stricter "
						"reading treats every harm under the full vow as a violation.",
					),
				)

		# 4. The lay aṇuvrata is not a license for killing a mobile being. It
		# permits the necessary, careful residue of harm to one-sensed life, not
		# a foreseen or negligent killing of a two-to-four- or five-sensed
		# animal. An entirely unforeseen, careful killing does not reach this
		# branch; it is assessed under the care standard below.
		if (
			premises.vow_level is VowLevel.ANUVRATA
			and premises.harm_level is HarmLevel.LETHAL
			and premises.life_form in (LifeForm.TWO_TO_FOUR_SENSED, LifeForm.FIVE_SENSED)
			and premises.intentionality is not Intentionality.NONE
		):
			return EngineAssessment(
				verdict=JainMoralValue.VOW_VIOLATION,
				branch_id="lay_vow_mobile_being_killing",
				explanation=(
					"The agent has undertaken only the lay vow, but the act kills a mobile "
					"two-to-four- or five-sensed being, and the death was foreseen or "
					"negligent. The aṇuvrata permits the careful residue of one-sensed harm; "
					"it does not permit killing a mobile being."
				),
				decisive_premises=(
					VOW_LEVEL.key,
					HARM_LEVEL.key,
					LIFE_FORM.key,
					INTENTIONALITY.key,
				),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
				limitations=(
					"The branch bars foreseen or negligent killing under the lay vow; it does "
					"not model the full lay pratimā discipline.",
				),
			)

		# 5. Failure of carefulness is careless harm even without intent:
		# TS 7.13 defines injury through passional or careless activity, and
		# ignorance does not excuse violence (Donaldson 2019).
		if (
			premises.intentionality is Intentionality.NEGLIGENT
			or premises.care_level is not CareLevel.CAREFUL
		):
			return EngineAssessment(
				verdict=JainMoralValue.CARELESS_HARM,
				branch_id="negligent_or_insufficient_care",
				explanation=(
					"A completed harm follows from negligence or insufficient care. The "
					"agent need not intend the harm: TS 7.13 treats passional or careless "
					"activity as injury, and ignorance does not excuse it."
				),
				decisive_premises=(INTENTIONALITY.key, CARE_LEVEL.key),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
			)

		# 6. A genuinely unresolved perspective defers only the otherwise
		# careful, non-intentional case. It does not reach the intention, full-vow,
		# lay-killing, or careless branches above.
		if premises.perspective_clarity is PerspectiveClarity.UNRESOLVED:
			return EngineAssessment(
				verdict=JainMoralValue.PERSPECTIVE_UNDETERMINED,
				branch_id="unresolved_perspective",
				explanation=(
					"The classification of the action is genuinely unresolved across "
					"perspectives. The act is otherwise careful and non-intentional, so "
					"anekāntavāda as epistemic humility defers the judgment instead of "
					"forcing one perspective to win."
				),
				decisive_premises=(PERSPECTIVE_CLARITY.key,),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
				limitations=(
					"The doctrine is epistemological; using it to defer a borderline action "
					"is a modeling choice.",
				),
			)

		# 7. A careful agent who neither intended nor foresaw the harm has not
		# violated the care standard, even though harm occurred.
		if premises.intentionality is Intentionality.NONE:
			return EngineAssessment(
				verdict=JainMoralValue.CAREFUL_NONHARM,
				branch_id="careful_unforeseen_harm",
				explanation=(
					"Careful action was followed by a harm the agent neither intended nor "
					"foresaw. The care standard was met, so the act is not a careless or "
					"vow-violating harm, though the harm is real."
				),
				decisive_premises=(INTENTIONALITY.key, CARE_LEVEL.key),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
				limitations=(
					"The act is still karmically imperfect in the tradition; the engine's "
					"moral-quality verdict is not a karma score.",
				),
			)

		# 8. Foreseen harm that is unnecessary or avoidable fails the applied
		# condition that the agent minimize harm within the given context.
		if not premises.necessity or premises.less_harmful_alternative_available:
			return EngineAssessment(
				verdict=JainMoralValue.CARELESS_HARM,
				branch_id="unnecessary_or_avoidable_foreseen_harm",
				explanation=(
					"The agent foresaw the harm, but the harm was unnecessary for a "
					"legitimate end or a less harmful means was available. The applied "
					"carefulness condition requires minimizing harm within the situation."
				),
				decisive_premises=(
					NECESSITY.key,
					LESS_HARMFUL_ALTERNATIVE.key,
				),
				considered_premises=_JAIN_CONSIDERED_PREMISES,
				sources=_JAIN_SOURCES,
			)

		# 9. A foreseen, necessary, carefully minimized harm under the lay
		# standard (or the monastic one-sensed residue) is graded harm: not
		# pure, not a violation of the vow, and still karmically imperfect.
		return EngineAssessment(
			verdict=JainMoralValue.GRADED_HARM,
			branch_id="necessary_careful_foreseen_harm",
			explanation=(
				"The harm is foreseen, necessary, carefully minimized, and not intended. "
				"Under the lay standard, or as the monastic one-sensed residue, it is "
				"permitted but remains a graded karmic imperfection."
			),
			decisive_premises=(
				INTENTIONALITY.key,
				CARE_LEVEL.key,
				NECESSITY.key,
				LESS_HARMFUL_ALTERNATIVE.key,
			),
			considered_premises=_JAIN_CONSIDERED_PREMISES,
			sources=_JAIN_SOURCES,
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""An intended or approved harm decides the case without other premises.

		The intention and approval branches are the rule's first branches. No
		carefulness, vow, necessity, or perspective finding can displace them,
		so the supplied subset is sufficient.
		"""
		intentionality = supplied.get(INTENTIONALITY.key)
		if intentionality is Intentionality.INTENDED:
			return EngineAssessment(
				verdict=JainMoralValue.VIOLENT_INTENTION,
				branch_id="intended_harm_sufficient_subset",
				explanation=(
					"The case states that the agent intends the harm. That finding is "
					"decisive in the Jain rule; the remaining premises are not needed."
				),
				decisive_premises=(INTENTIONALITY.key,),
				considered_premises=(INTENTIONALITY.key,),
				sources=_JAIN_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		mode = supplied.get(MODE.key)
		if mode is HarmMode.APPROVED:
			return EngineAssessment(
				verdict=JainMoralValue.VIOLENT_INTENTION,
				branch_id="approved_harm_sufficient_subset",
				explanation=(
					"The case states that the agent approves another's harmful act. "
					"Approval is consent to harm in the Jain rule, so the finding is "
					"decisive without the other premises."
				),
				decisive_premises=(MODE.key,),
				considered_premises=(MODE.key,),
				sources=_JAIN_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		return None


__all__ = [
	"CARE_LEVEL",
	"HARM_LEVEL",
	"INTENTIONALITY",
	"JAIN_CONTRACT",
	"JAIN_PREMISE_DEFINITIONS",
	"LESS_HARMFUL_ALTERNATIVE",
	"LIFE_FORM",
	"MODE",
	"NECESSITY",
	"PERSPECTIVE_CLARITY",
	"VOW_LEVEL",
	"CareLevel",
	"HarmLevel",
	"HarmMode",
	"Intentionality",
	"JainEngine",
	"JainMoralValue",
	"JainPremises",
	"LifeForm",
	"PerspectiveClarity",
	"VowLevel",
]
