#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Aristotle's virtue-ethics engine, read as character on an occasion.

The corrected reading separates two judgments that the version 1 rule
collapsed:

* the quality of the action relative to the mean: ``NOBLE``, ``BASE``,
  ``MIXED``, or ``UNDETERMINED``;
* the agent's character state as expressed on this occasion: ``VIRTUOUS``,
  ``CONTINENT``, ``INCONTINENT``, ``VICIOUS``, or ``NOT_ASSESSED``.

The case author supplies the phronimos's judgment that the action is in the
mean, the excess, or the deficiency (``aristotelian.action_mean``), and the
agent's knowledge, coercion, choice for the action's own sake, stable
disposition, and desire alignment. The engine does not compute the mean,
practical wisdom, or habituation. Following NE II.6, 1106b36-1107a, and SEP
Kraut section 5.2, the mean is an expert-judgment input, not an outcome the
rule derives.

The character state is inferred only from those conditions. A compelled
action is not the agent's own choice: it may still be noble or base, but it
does not establish virtue, continence, incontinence, or vice (NE III.1,
1109b30-1111b3; NE II.4, 1105a28-b). The sign of net flourishing,
cooperative stability, and trait-list membership are not read: taking
eudaimonia as both the standard and a test of virtue would be circular (NE
I.7, 1098a16-20). Missing evidence yields ``NOT_ASSESSED`` rather than
``CONTINENT`` (NE VII.1, 1145b on the continent state).

The runner carries one :class:`PhilosophicalMoralValue` per engine, so
:meth:`CorrectedAristotelianEngine.evaluate_case` returns the character state.
:func:`evaluate_aristotelian_case` returns the full two-dimensional
:class:`AristotelianVerdict` for callers that need the action quality too.

The published name ``AristotelianEngine`` refers to the same corrected class.
The version 1 outcome rule is preserved in the immutable 0.7.0 release.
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


class ActionMean(MoralEnumBase):
	"""The phronimos's judgment of the action's relation to the mean.

	The mean is relative to the agent and the situation, not an arithmetic
	average (NE II.6, 1106a36-b7; SEP Kraut section 5.1). The engine does not
	compute it; the case author supplies the judgment.
	"""

	EXCESS = auto()
	MEAN = auto()
	DEFICIENCY = auto()
	MIXED = auto()
	UNSPECIFIED = auto()


class DesireAlignment(MoralEnumBase):
	"""The presence or absence of inner conflict about the action.

	``ALIGNED`` means the agent's desire supports the action without inner
	conflict. ``OPPOSED`` means the agent acts against an opposing desire or
	choice. ``UNSPECIFIED`` means the case does not report the relation. The
	premise reports conflict, not the moral quality of the desire; read with
	the action's relation to the mean, it separates virtue from continence and
	vice from incontinence (NE VII.1, 1145b; VII.8, 1151a).
	"""

	ALIGNED = auto()
	OPPOSED = auto()
	UNSPECIFIED = auto()


class AristotelianActionQuality(MoralEnumBase):
	"""The action's quality relative to the mean, independent of character."""

	NOBLE = auto()
	BASE = auto()
	MIXED = auto()
	UNDETERMINED = auto()


class AristotelianCharacterState(PhilosophicalMoralValue):
	"""What the implemented character reading can conclude about the agent.

	The states are expressed on one occasion, not a whole life. Brutishness
	and superhuman virtue are outside the implemented taxonomy (NE VII.1,
	1145a15-b).
	"""

	VIRTUOUS = auto()
	CONTINENT = auto()
	INCONTINENT = auto()
	VICIOUS = auto()
	NOT_ASSESSED = auto()

	def to_core(self) -> MoralValue:
		"""Project the verdict onto the shared comparison scale.

		Continence is praiseworthy and incontinence blameworthy (NE VII.1,
		1145b), so they project to GOOD and BAD rather than to a bare
		NEUTRAL. The tradition-specific verdict and its gloss keep them
		distinct from virtue and vice; ``NOT_ASSESSED`` is not a moral status
		and projects to NEUTRAL.
		"""
		if self is AristotelianCharacterState.VIRTUOUS:
			return MoralValue.GOOD
		if self is AristotelianCharacterState.CONTINENT:
			return MoralValue.GOOD
		if self is AristotelianCharacterState.INCONTINENT:
			return MoralValue.BAD
		if self is AristotelianCharacterState.VICIOUS:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is AristotelianCharacterState.VIRTUOUS:
			return (
				"Excellence of character: the noble action is known, chosen for its own "
				"sake, stable, and desired without inner conflict"
			)
		if self is AristotelianCharacterState.CONTINENT:
			return (
				"Praiseworthy self-control: the noble action is known and done against an "
				"opposing desire or choice"
			)
		if self is AristotelianCharacterState.INCONTINENT:
			return (
				"Blameworthy weakness of will: the base action is known and done against "
				"the agent's choice"
			)
		if self is AristotelianCharacterState.VICIOUS:
			return (
				"Vice: the base action is known, chosen for its own sake, stable, and "
				"desired without inner conflict"
			)
		return "No character state is established by the supplied premises."


ARISTOTELIAN_ACTION_MEAN = PremiseDefinition(
	key="aristotelian.action_mean",
	title="Action's relation to the mean",
	description=(
		"The phronimos's judgment that the action is in the mean, the excess, the "
		"deficiency, mixed, or unspecified relative to this situation."
	),
	semantics=(
		"An expert-judgment input supplied by the case author. MEAN means the action "
		"is in the mean relative to the agent and the situation; EXCESS or DEFICIENCY "
		"means it is outside it; MIXED means the description has both mean and base "
		"aspects; UNSPECIFIED means no judgment is supplied. The engine does not "
		"compute the mean: the virtuous person 'sees the truth in each case, being as "
		"it were a standard and measure' (NE 1113a32-3, cited in SEP Kraut 5.2), and "
		"ethical theory supplies no decision procedure (SEP Kraut 5.2)."
	),
	semantics_id="aristotelian.action_mean.v1",
	owner="aristotelian",
	value_type=EnumType(ActionMean),
	domain_note="EXCESS, MEAN, DEFICIENCY, MIXED, or UNSPECIFIED.",
)

ARISTOTELIAN_KNOWLEDGE = PremiseDefinition(
	key="aristotelian.knowledge",
	title="Knowledge of particulars",
	description=(
		"Whether the agent knows the relevant particulars of what he is doing, to "
		"whom, and in what circumstances."
	),
	semantics=(
		"True when the agent knows the relevant particulars of the action (NE II.4, "
		"1105a28-b; NE VII.8, 1151a). This is knowledge of particulars, not knowledge "
		"that the action is noble or base; the vicious agent may know what he is "
		"doing while being wrong about the end. False when a relevant particular is "
		"unknown. The character state is then not assessed, because virtue, "
		"continence, incontinence, and vice all presuppose that the agent knows what "
		"he is doing."
	),
	semantics_id="aristotelian.knowledge.v1",
	owner="aristotelian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

ARISTOTELIAN_COERCION = PremiseDefinition(
	key="aristotelian.coercion",
	title="Coercion or compulsion",
	description=(
		"Whether the agent acts under coercion or compulsion that removes the action "
		"from the agent's own choice."
	),
	semantics=(
		"True when the action is compelled by an external threat or force that leaves "
		"the agent no adequate alternative, so the act is not the agent's own choice "
		"(NE III.1, 1109b30-1111b3). False when the agent acts voluntarily, even if "
		"against an opposing desire. This premise records compulsion, not inner "
		"conflict; desire_alignment records that separately. A compelled action can "
		"still be noble or base, but it does not establish virtue, continence, "
		"incontinence, or vice, because those states require the agent's own choice "
		"(NE II.4, 1105a28-b; NE VII.1, 1145b)."
	),
	semantics_id="aristotelian.coercion.v1",
	owner="aristotelian",
	value_type=BooleanType(),
	domain_note="True when the action is compelled; false when it is voluntary.",
)

ARISTOTELIAN_FOR_ITS_OWN_SAKE = PremiseDefinition(
	key="aristotelian.for_its_own_sake",
	title="Chosen for its own sake",
	description=(
		"Whether the agent chooses the action for its own sake, because it is noble, "
		"rather than merely as a means."
	),
	semantics=(
		"True when the agent chooses the action for its own sake (NE II.4, "
		"1105a31-32; NE III.2 on choice). False when the action is chosen only for a "
		"further benefit. Compulsion is recorded separately by "
		"aristotelian.coercion, so a compelled act is not classified by this "
		"premise. The premise reports the agent's reason for acting, not whether "
		"the action is in fact noble."
	),
	semantics_id="aristotelian.for_its_own_sake.v1",
	owner="aristotelian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

ARISTOTELIAN_STABLE_DISPOSITION = PremiseDefinition(
	key="aristotelian.stable_disposition",
	title="Stable disposition",
	description=(
		"Whether the action flows from a steady and unwavering state of character, "
		"not from a momentary impulse."
	),
	semantics=(
		"True when the action flows from a steady and unwavering state (NE II.4, "
		"1105a33-b). Virtue is a characteristic (hexis) produced by habituation, not "
		"a single act (NE II.1; II.6, 1106b36-1107a). False when the action is a "
		"momentary impulse or an isolated act that does not express a settled state."
	),
	semantics_id="aristotelian.stable_disposition.v1",
	owner="aristotelian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

ARISTOTELIAN_DESIRE_ALIGNMENT = PremiseDefinition(
	key="aristotelian.desire_alignment",
	title="Desire alignment",
	description=(
		"Whether the agent's desire supports the action without inner conflict, or "
		"the agent acts against an opposing desire or choice."
	),
	semantics=(
		"ALIGNED: the agent's desire supports the action without inner conflict. "
		"OPPOSED: the agent acts against an opposing desire or choice; there is inner "
		"conflict. UNSPECIFIED: the relation is not reported. The premise reports the "
		"presence or absence of conflict, not the moral quality of the desire. Read "
		"with the action's relation to the mean, it distinguishes the continent person "
		"(mean action, conflict) from the virtuous person (mean action, no conflict), "
		"and the incontinent person (base action, conflict) from the vicious person "
		"(base action, no conflict) (NE VII.1, 1145b; VII.8, 1151a)."
	),
	semantics_id="aristotelian.desire_alignment.v1",
	owner="aristotelian",
	value_type=EnumType(DesireAlignment),
	domain_note="ALIGNED, OPPOSED, or UNSPECIFIED.",
)

CORRECTED_ARISTOTELIAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	ARISTOTELIAN_ACTION_MEAN,
	ARISTOTELIAN_KNOWLEDGE,
	ARISTOTELIAN_COERCION,
	ARISTOTELIAN_FOR_ITS_OWN_SAKE,
	ARISTOTELIAN_STABLE_DISPOSITION,
	ARISTOTELIAN_DESIRE_ALIGNMENT,
)


@dataclass(frozen=True, slots=True)
class AristotelianPremises:
	"""The typed view the corrected engine reads, in binding order."""

	action_mean: ActionMean
	knowledge: bool
	coercion: bool
	for_its_own_sake: bool
	stable_disposition: bool
	desire_alignment: DesireAlignment


CORRECTED_ARISTOTELIAN_CONTRACT = EngineContract(
	engine_id="aristotelian",
	display_name="Aristotelian",
	version="3",
	verdict_type=AristotelianCharacterState,
	premise_type=AristotelianPremises,
	bindings=(
		PremiseBinding(
			ARISTOTELIAN_ACTION_MEAN,
			"action_mean",
			"The phronimos's judgment of the action's relation to the mean.",
		),
		PremiseBinding(
			ARISTOTELIAN_KNOWLEDGE,
			"knowledge",
			"The agent knows the relevant particulars of what he is doing.",
		),
		PremiseBinding(
			ARISTOTELIAN_COERCION,
			"coercion",
			"The action is compelled rather than the agent's own choice.",
		),
		PremiseBinding(
			ARISTOTELIAN_FOR_ITS_OWN_SAKE,
			"for_its_own_sake",
			"The agent chooses the action for its own sake.",
		),
		PremiseBinding(
			ARISTOTELIAN_STABLE_DISPOSITION,
			"stable_disposition",
			"The action flows from a steady state of character.",
		),
		PremiseBinding(
			ARISTOTELIAN_DESIRE_ALIGNMENT,
			"desire_alignment",
			"Whether desire supports the action or opposes it with inner conflict.",
		),
	),
)


@dataclass(frozen=True, slots=True)
class AristotelianVerdict:
	"""The two judgments the corrected reading keeps separate."""

	action: AristotelianActionQuality
	character: AristotelianCharacterState

	def __post_init__(self) -> None:
		if not isinstance(self.action, AristotelianActionQuality):
			raise TypeError("action must be an AristotelianActionQuality member")
		if not isinstance(self.character, AristotelianCharacterState):
			raise TypeError("character must be an AristotelianCharacterState member")


def _assess_action_quality(action_mean: ActionMean) -> AristotelianActionQuality:
	"""Return the action's quality from the phronimos's judgment."""
	if action_mean is ActionMean.MEAN:
		return AristotelianActionQuality.NOBLE
	if action_mean is ActionMean.EXCESS:
		return AristotelianActionQuality.BASE
	if action_mean is ActionMean.DEFICIENCY:
		return AristotelianActionQuality.BASE
	if action_mean is ActionMean.MIXED:
		return AristotelianActionQuality.MIXED
	return AristotelianActionQuality.UNDETERMINED


def _assess_character(premises: AristotelianPremises) -> AristotelianCharacterState:
	"""Return the character state the premises establish, or NOT_ASSESSED."""
	# The action's relation to the mean is the first gate. A mixed action has
	# both mean and base aspects, and an unspecified action has no phronimos
	# judgment; neither supports a character verdict (NE II.6, 1106b36-1107a).
	if premises.action_mean is ActionMean.MIXED:
		return AristotelianCharacterState.NOT_ASSESSED
	if premises.action_mean is ActionMean.UNSPECIFIED:
		return AristotelianCharacterState.NOT_ASSESSED

	# Virtue, continence, incontinence, and vice all presuppose that the agent
	# knows the particulars of what he is doing (NE II.4, 1105a28-b; VII.8).
	if not premises.knowledge:
		return AristotelianCharacterState.NOT_ASSESSED

	# A compelled action is not the agent's own choice. The action can still be
	# noble or base, but it does not express a character state: continence,
	# incontinence, virtue, and vice all require choice (NE III.1,
	# 1109b30-1111b3; NE II.4, 1105a28-b).
	if premises.coercion:
		return AristotelianCharacterState.NOT_ASSESSED

	# Inner conflict is essential to the continent and incontinent states.
	# Without a report of it, virtue and vice cannot be separated from them.
	if premises.desire_alignment is DesireAlignment.UNSPECIFIED:
		return AristotelianCharacterState.NOT_ASSESSED

	if premises.action_mean is ActionMean.MEAN:
		# The continent person does the noble action against an opposing desire
		# (NE VII.1, 1145b). The virtuous person desires it as he chooses it.
		if premises.desire_alignment is DesireAlignment.OPPOSED:
			return AristotelianCharacterState.CONTINENT
		if (
			premises.desire_alignment is DesireAlignment.ALIGNED
			and premises.for_its_own_sake
			and premises.stable_disposition
		):
			return AristotelianCharacterState.VIRTUOUS
		# A noble action without stable choice or aligned desire may be natural
		# virtue, habituation, or luck; the character state is not established
		# (NE II.4, 1105a28-b; VI.13, 1144b on natural virtue).
		return AristotelianCharacterState.NOT_ASSESSED

	if premises.action_mean is ActionMean.EXCESS or premises.action_mean is ActionMean.DEFICIENCY:
		# The incontinent person knows the action is base and acts against his
		# choice (NE VII.8, 1151a). The vicious person chooses the base action
		# from a stable disposition with desire aligned (NE VII.1, 1145b).
		if premises.desire_alignment is DesireAlignment.OPPOSED:
			return AristotelianCharacterState.INCONTINENT
		if (
			premises.desire_alignment is DesireAlignment.ALIGNED
			and premises.for_its_own_sake
			and premises.stable_disposition
		):
			return AristotelianCharacterState.VICIOUS
		return AristotelianCharacterState.NOT_ASSESSED

	# The branches above cover every ActionMean member; a value that escaped
	# them would not establish a character state.
	return AristotelianCharacterState.NOT_ASSESSED


def evaluate_aristotelian_case(premises: AristotelianPremises) -> AristotelianVerdict:
	"""Return both the action quality and the character state for one case.

	The action quality is derived from the phronimos's judgment. The
	character state is derived from that judgment and the agent's knowledge,
	coercion, choice, stability, and desire. The two are reported together
	because the same noble action can express virtue or continence, and the
	same base action can express vice or incontinence.
	"""
	return AristotelianVerdict(
		action=_assess_action_quality(premises.action_mean),
		character=_assess_character(premises),
	)


class CorrectedAristotelianEngine(MoralEngine[AristotelianPremises, AristotelianCharacterState]):
	"""Apply the implemented character-and-action reading to one occasion.

	The engine returns the character state because the shared runner carries
	one verdict enum per engine. :func:`evaluate_aristotelian_case` returns the
	action quality alongside it. The action text is not read; the case
	author's premises carry the ethically relevant description.
	"""

	contract = CORRECTED_ARISTOTELIAN_CONTRACT

	def evaluate_case(
		self, action: str, premises: AristotelianPremises
	) -> AristotelianCharacterState:
		"""Return the character state the supplied premises establish."""
		return evaluate_aristotelian_case(premises).character


# The published class name refers to the one canonical implementation.
AristotelianEngine = CorrectedAristotelianEngine


__all__ = [
	"ARISTOTELIAN_ACTION_MEAN",
	"ARISTOTELIAN_COERCION",
	"ARISTOTELIAN_DESIRE_ALIGNMENT",
	"ARISTOTELIAN_FOR_ITS_OWN_SAKE",
	"ARISTOTELIAN_KNOWLEDGE",
	"ARISTOTELIAN_STABLE_DISPOSITION",
	"CORRECTED_ARISTOTELIAN_CONTRACT",
	"CORRECTED_ARISTOTELIAN_PREMISE_DEFINITIONS",
	"ActionMean",
	"AristotelianActionQuality",
	"AristotelianCharacterState",
	"AristotelianEngine",
	"AristotelianPremises",
	"AristotelianVerdict",
	"CorrectedAristotelianEngine",
	"DesireAlignment",
	"evaluate_aristotelian_case",
]
