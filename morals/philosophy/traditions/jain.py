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
   constitute an intent to harm (Donaldson 2019; Granoff 1992).
3. **Harm is graded.** The case grades the harm by life-form, by level, by mode
   (doing, causing, approving), by vow level (the full *mahāvrata* or the lay
   *aṇuvrata*), and by necessity and available alternatives. The engine does not
   compute a karma score; karma is the causal-soteriological mechanism, not a
   metric. The verdict vocabulary names the moral quality of the action.
4. **Anekāntavāda is epistemic humility, not permissiveness.** The doctrine of
   perspectives treats an action as classifiable from more than one standpoint.
   The engine records whether the classification is unresolved and defers only
   the otherwise careful, non-intentional case. Clear intention, carelessness,
   and a full-vow violation are not deferred; the perspective premise cannot
   license violence.
5. **Role differentiates the standard.** The lay *aṇuvratas* permit necessary,
   careful, foreseen harm; the monastic *mahāvrata* requires abstention and
   treats every harm to a sentient animal, and every significant or avoidable
   harm, as a violation. The one exception is the minimal, unavoidable harm to
   one-sensed life that remains within careful embodied action; the tradition's
   graded ascetic practice (Ācārāṅga I.4.4.1, as read by Donaldson 2019) is
   modeled as the residue of carefulness, not as a permission.

The engine is Śvetāmbara-leaning because the inspected canon is SBE 22 and SBE
45, with the Tattvārthasūtra in Jaini's translation. It does not model
*sallekhanā*, the monastic-medicine dispute, or the full karma doctrine. Those
are recorded as limitations on the public page. The corpus is thinner than the
Gītā's, and this is a first-pass reading, not a claim to represent all Jain
traditions.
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
				"A harm foreseen under the full vows, even when carefully "
				"performed; the mahāvrata requires abstention"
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
		"grade to distinguish the monastic residue from a full-vow violation, not "
		"to compute a karma score."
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
		"ANUVRATA is the layperson's partial vow, which permits necessary, "
		"careful, foreseen harm; MAHAVRATA is the monastic full vow, which "
		"requires abstention from injury. The vow level is a role premise supplied "
		"by the case; the engine does not infer it from a person's status."
	),
	semantics_id="jain.vow_level.v1",
	owner="jain",
	value_type=EnumType(VowLevel),
	domain_note="A VowLevel member name.",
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

LESS_HARMFUL_ALTERNATIVE = PremiseDefinition(
	key="jain.less_harmful_alternative_available",
	title="Less harmful alternative available",
	description=("Whether the agent could have achieved the same legitimate end with less harm."),
	semantics=(
		"True when a less harmful alternative was available; false when the harm "
		"was unavoidable for the legitimate end. This is an applied Jain "
		"carefulness condition: the agent must minimize harm within the given "
		"context."
	),
	semantics_id="jain.less_harmful_alternative_available.v1",
	owner="jain",
	value_type=BooleanType(),
	domain_note="True or false.",
)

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
	version="1",
	verdict_type=JainMoralValue,
	premise_type=JainPremises,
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
			"Whether a less harmful alternative was available.",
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
	can excuse an intended or approved harm. Completed harm is then assessed
	under the vow standard: the full vow admits only the minimal, unavoidable
	one-sensed residue of careful embodied action, while any harm to sentient
	animals or any significant or avoidable harm is a violation. Negligence and
	insufficient care are careless harm. An unresolved perspective defers only
	the otherwise careful, non-intentional case. A careful, foreseen harm that
	is necessary and has no less harmful alternative is a graded harm: permitted
	under the lay standard but still karmically imperfect.
	"""

	contract = JAIN_CONTRACT

	def evaluate_case(self, action: str, premises: JainPremises) -> JainMoralValue:
		"""Return the verdict the implemented care-sensitive rule derives."""
		# 1. Intended harm is the paradigm violation, and approving another's
		# harm is consent to it (Ācārāṅga I.1.3--4; Sūtrakṛtāṅga 1.1.1.3).
		# Neither care nor an unresolved perspective can excuse it.
		if premises.intentionality is Intentionality.INTENDED or premises.mode is HarmMode.APPROVED:
			return JainMoralValue.VIOLENT_INTENTION

		# 2. No harm means no violation of ahiṃsā, whatever the agent's other
		# qualities. A careless near-miss is not a harm verdict.
		if premises.harm_level is HarmLevel.NONE:
			return JainMoralValue.CAREFUL_NONHARM

		# 3. The full vow requires abstention. Harm to a sentient animal, any
		# significant or lethal harm, or an avoidable or unnecessary harm is a
		# violation. Only the minimal, unavoidable one-sensed residue of careful
		# embodied action falls through to the graded layer. The graded ascetic
		# practice is documented in the public page; the stricter reading that
		# treats every harm as a violation is a rival.
		if premises.vow_level is VowLevel.MAHAVRATA:
			if premises.life_form in (LifeForm.TWO_TO_FOUR_SENSED, LifeForm.FIVE_SENSED):
				return JainMoralValue.VOW_VIOLATION
			if premises.harm_level in (HarmLevel.SIGNIFICANT, HarmLevel.LETHAL):
				return JainMoralValue.VOW_VIOLATION
			if premises.less_harmful_alternative_available or not premises.necessity:
				return JainMoralValue.VOW_VIOLATION

		# 4. Failure of carefulness is careless harm even without intent:
		# TS 7.13 defines injury through passional or careless activity, and
		# ignorance does not excuse violence (Donaldson 2019).
		if (
			premises.intentionality is Intentionality.NEGLIGENT
			or premises.care_level is not CareLevel.CAREFUL
		):
			return JainMoralValue.CARELESS_HARM

		# 5. A genuinely unresolved perspective defers only the otherwise
		# careful, non-intentional case. It does not reach the clear intention,
		# full-vow, or careless branches above.
		if premises.perspective_clarity is PerspectiveClarity.UNRESOLVED:
			return JainMoralValue.PERSPECTIVE_UNDETERMINED

		# 6. A careful agent who neither intended nor foresaw the harm has not
		# violated the care standard, even though harm occurred.
		if premises.intentionality is Intentionality.NONE:
			return JainMoralValue.CAREFUL_NONHARM

		# 7. Foreseen harm that is unnecessary or avoidable fails the applied
		# condition that the agent minimize harm within the given context.
		if not premises.necessity or premises.less_harmful_alternative_available:
			return JainMoralValue.CARELESS_HARM

		# 8. A foreseen, necessary, carefully minimized harm under the lay
		# standard (or the monastic one-sensed residue) is graded harm: not
		# pure, not a violation of the lay vow, and still karmically imperfect.
		return JainMoralValue.GRADED_HARM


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
