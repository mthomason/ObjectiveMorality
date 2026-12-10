#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Aristotle's virtue-ethics engine, read as character on an occasion.

The evaluand is an agent's character as expressed on one described occasion.
Action quality is a separate dimension: the same noble action can express
virtue or continence, and the same base action can express vice or
incontinence. The corrected reading keeps the two judgments apart:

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

The choice-for-its-own-sake premise reports the structure of the agent's
choice, not the action's actual value. The vicious agent chooses a base
action for its own sake under a corrupted conception of the end: the action
appears good or noble to him (NE VII.8, 1151a; NE III.4 on the apparent
good). Without that reading the virtue and vice branches would not use the
same premise, and ``VICIOUS`` would be unreachable for a base action.

The character state is inferred only from those conditions. A compelled
action is not the agent's own choice: it may still be noble or base, but it
does not establish virtue, continence, incontinence, or vice (NE III.1,
1109b30-1111b3; NE II.4, 1105a28-b). The sign of net flourishing,
cooperative stability, and trait-list membership are not read: taking
eudaimonia as both the standard and a test of virtue would be circular (NE
I.7, 1098a16-20). Missing evidence yields ``NOT_ASSESSED`` rather than
``CONTINENT`` (NE VII.1, 1145b on the continent state).

The runner carries one :class:`PhilosophicalMoralValue` per engine, so the
engine's verdict is the character state. :meth:`assess_case` reports the
branch, explanation, and premise basis; :func:`evaluate_aristotelian_case`
returns the full two-dimensional :class:`AristotelianVerdict` for callers
that need the action quality too.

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
from ..engine import EngineAssessment, MoralEngine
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
				"Vice: the base action is known, chosen for its own sake as the agent "
				"conceives the good, stable, and desired without inner conflict"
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
		"Whether the agent chooses the action for its own sake, as he conceives it to "
		"be good or noble, rather than merely as a means."
	),
	semantics=(
		"True when the agent chooses the action for its own sake (NE II.4, "
		"1105a31-32; NE III.2 on choice) under his own conception of value. The "
		"premise reports the structure of choice, not the action's actual value: the "
		"vicious agent chooses a base action for its own sake because it appears good "
		"or noble to him under a corrupted conception of the end (NE VII.8, 1151a; "
		"NE III.4 on the apparent good). False when the action is chosen only for a "
		"further benefit. Compulsion is recorded separately by "
		"aristotelian.coercion, so a compelled act is not classified by this "
		"premise. The premise does not assert that the action is in fact noble."
	),
	semantics_id="aristotelian.for_its_own_sake.v2",
	owner="aristotelian",
	value_type=BooleanType(),
	domain_note="True or false.",
	version="2",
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
	version="4",
	verdict_type=AristotelianCharacterState,
	premise_type=AristotelianPremises,
	evaluand=(
		"an agent's character as expressed on one occasion; action quality is a separate dimension"
	),
	question=(
		"What state of character does the action express on this occasion, given the "
		"phronimos's judgment of the action and the agent's knowledge, coercion, "
		"choice, stability, and desire?"
	),
	interpretation_id="aristotelian.character-on-an-occasion.v4",
	maturity="defensible-with-limitations",
	public_sources=(
		"Aristotle, Nicomachean Ethics, trans. Bartlett and Collins (2011)",
		"Aristotle, Eudemian Ethics, trans. Solomon, in The Works of Aristotle IX (1915)",
		"Aristotle, Magna Moralia, trans. Stock, in The Works of Aristotle IX (1915)",
		"Stanford Encyclopedia of Philosophy: Kraut, 'Aristotle's Ethics'",
	),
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


_ARISTOTELIAN_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in CORRECTED_ARISTOTELIAN_PREMISE_DEFINITIONS
)

_ARISTOTELIAN_SOURCES: tuple[str, ...] = (
	"Aristotle, Nicomachean Ethics, trans. Bartlett and Collins (2011)",
	"Aristotle, Eudemian Ethics, trans. Solomon, in The Works of Aristotle IX (1915)",
	"Aristotle, Magna Moralia, trans. Stock, in The Works of Aristotle IX (1915)",
	"Stanford Encyclopedia of Philosophy: Kraut, 'Aristotle's Ethics'",
)

_ARISTOTELIAN_LIMITATIONS: tuple[str, ...] = (
	"The character state is inferred for one described occasion, not a whole life; a "
	"single act can at most express a stable disposition (NE II.1).",
	"The mean is the phronimos's supplied judgment, not a value the engine computes "
	"(NE II.6, 1106b36-1107a; SEP Kraut 5.2).",
	"The runner carries the character state; the action quality is a separate dimension "
	"returned by evaluate_aristotelian_case().",
	"Choosing a base action for its own sake means choosing it as the agent conceives "
	"the good, not that the agent values base action as base.",
)

_ARISTOTELIAN_BRANCH_DECISIVE_PREMISES: tuple[str, ...] = (
	ARISTOTELIAN_ACTION_MEAN.key,
	ARISTOTELIAN_KNOWLEDGE.key,
	ARISTOTELIAN_COERCION.key,
	ARISTOTELIAN_FOR_ITS_OWN_SAKE.key,
	ARISTOTELIAN_STABLE_DISPOSITION.key,
	ARISTOTELIAN_DESIRE_ALIGNMENT.key,
)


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


@dataclass(frozen=True, slots=True)
class _CharacterBranch:
	"""A character verdict with the branch and explanation that produced it."""

	branch_id: str
	state: AristotelianCharacterState
	explanation: str
	decisive_premises: tuple[str, ...]


def _action_quality_phrase(action_mean: ActionMean) -> str:
	"""Return a readable phrase for the action's relation to the mean."""
	if action_mean is ActionMean.MEAN:
		return "in the mean (NOBLE)"
	if action_mean is ActionMean.EXCESS:
		return "in the excess (BASE)"
	if action_mean is ActionMean.DEFICIENCY:
		return "in the deficiency (BASE)"
	if action_mean is ActionMean.MIXED:
		return "mixed between the mean and the base (MIXED)"
	return "without a supplied judgment (UNDETERMINED)"


def _missing_choice_conditions(premises: AristotelianPremises) -> str:
	"""Return the choice conditions a noble or base branch did not establish."""
	missing: list[str] = []
	if not premises.for_its_own_sake:
		missing.append("choosing the action for its own sake")
	if not premises.stable_disposition:
		missing.append("a stable disposition")
	return " or ".join(missing)


def _classify_character(premises: AristotelianPremises) -> _CharacterBranch:
	"""Return the character verdict and the gate or choice that established it."""
	# The action's relation to the mean is the first gate. A mixed action has
	# both mean and base aspects, and an unspecified action has no phronimos
	# judgment; neither supports a character verdict (NE II.6, 1106b36-1107a).
	if premises.action_mean is ActionMean.MIXED:
		return _CharacterBranch(
			branch_id="mixed_action_mean",
			state=AristotelianCharacterState.NOT_ASSESSED,
			explanation=(
				"The phronimos's judgment is that the action has both mean and base "
				"aspects. The action quality is MIXED, and a mixed action does not "
				"establish the agent's relation to the mean, so no character state is "
				"assessed."
			),
			decisive_premises=(ARISTOTELIAN_ACTION_MEAN.key,),
		)
	if premises.action_mean is ActionMean.UNSPECIFIED:
		return _CharacterBranch(
			branch_id="unspecified_action_mean",
			state=AristotelianCharacterState.NOT_ASSESSED,
			explanation=(
				"No phronimos judgment of the action's relation to the mean is supplied. "
				"The action quality is UNDETERMINED, and no character state can be "
				"assessed."
			),
			decisive_premises=(ARISTOTELIAN_ACTION_MEAN.key,),
		)

	# Virtue, continence, incontinence, and vice all presuppose that the agent
	# knows the particulars of what he is doing (NE II.4, 1105a28-b; VII.8).
	if not premises.knowledge:
		return _CharacterBranch(
			branch_id="unknown_particulars",
			state=AristotelianCharacterState.NOT_ASSESSED,
			explanation=(
				"The action is "
				+ _action_quality_phrase(premises.action_mean)
				+ ", but the agent does not know the relevant particulars of what he is "
				"doing. Virtue, continence, incontinence, and vice all presuppose that "
				"knowledge, so no character state is assessed (NE II.4, 1105a28-b)."
			),
			decisive_premises=(ARISTOTELIAN_KNOWLEDGE.key,),
		)

	# A compelled action is not the agent's own choice. The action can still be
	# noble or base, but it does not express a character state: continence,
	# incontinence, virtue, and vice all require choice (NE III.1,
	# 1109b30-1111b3; NE II.4, 1105a28-b).
	if premises.coercion:
		return _CharacterBranch(
			branch_id="compelled_action",
			state=AristotelianCharacterState.NOT_ASSESSED,
			explanation=(
				"The action is "
				+ _action_quality_phrase(premises.action_mean)
				+ ", but it is compelled rather than the agent's own choice. The action "
				"keeps its quality, and no character state is assessed (NE III.1, "
				"1109b30-1111b3)."
			),
			decisive_premises=(ARISTOTELIAN_COERCION.key,),
		)

	# Inner conflict is essential to the continent and incontinent states.
	# Without a report of it, virtue and vice cannot be separated from them.
	if premises.desire_alignment is DesireAlignment.UNSPECIFIED:
		return _CharacterBranch(
			branch_id="desire_alignment_unspecified",
			state=AristotelianCharacterState.NOT_ASSESSED,
			explanation=(
				"The action is "
				+ _action_quality_phrase(premises.action_mean)
				+ ", but the case does not report whether desire supports it or opposes "
				"it. Without that report, virtue and vice cannot be separated from "
				"continence and incontinence, so no character state is assessed."
			),
			decisive_premises=(ARISTOTELIAN_DESIRE_ALIGNMENT.key,),
		)

	if premises.action_mean is ActionMean.MEAN:
		# The continent person does the noble action against an opposing desire
		# (NE VII.1, 1145b). The virtuous person desires it as he chooses it.
		if premises.desire_alignment is DesireAlignment.OPPOSED:
			return _CharacterBranch(
				branch_id="noble_action_opposed_desire",
				state=AristotelianCharacterState.CONTINENT,
				explanation=(
					"The action is in the mean (NOBLE). The agent knows the particulars "
					"and acts voluntarily, but against an opposing desire. The noble "
					"action done against desire is CONTINENT self-control (NE VII.1, "
					"1145b)."
				),
				decisive_premises=(
					ARISTOTELIAN_ACTION_MEAN.key,
					ARISTOTELIAN_KNOWLEDGE.key,
					ARISTOTELIAN_COERCION.key,
					ARISTOTELIAN_DESIRE_ALIGNMENT.key,
				),
			)
		if premises.for_its_own_sake and premises.stable_disposition:
			return _CharacterBranch(
				branch_id="noble_action_chosen_for_its_own_sake",
				state=AristotelianCharacterState.VIRTUOUS,
				explanation=(
					"The action is in the mean (NOBLE). The agent knows the particulars, "
					"acts voluntarily, chooses the action for its own sake, acts from a "
					"stable disposition, and desires it without inner conflict. On those "
					"conditions the occasion expresses VIRTUOUS character (NE II.4, "
					"1105a28-b; NE VII.1, 1145b)."
				),
				decisive_premises=_ARISTOTELIAN_BRANCH_DECISIVE_PREMISES,
			)
		# A noble action without a stable choice for its own sake may be natural
		# virtue, habituation, or luck; the character state is not established
		# (NE II.4, 1105a28-b; VI.13, 1144b on natural virtue).
		missing_conditions = _missing_choice_conditions(premises)
		return _CharacterBranch(
			branch_id="noble_action_without_stable_choice",
			state=AristotelianCharacterState.NOT_ASSESSED,
			explanation=(
				"The action is in the mean (NOBLE), and the agent knows the particulars "
				"and is not compelled, but the premises do not establish "
				+ missing_conditions
				+ ". The occasion may express natural virtue, habituation, or luck, so "
				"no character state is assessed (NE II.4, 1105a28-b; NE VI.13, 1144b)."
			),
			decisive_premises=_ARISTOTELIAN_BRANCH_DECISIVE_PREMISES,
		)

	# The incontinent person knows the action is base and acts against his
	# choice (NE VII.8, 1151a). The vicious person chooses the base action
	# from a stable disposition with desire aligned (NE VII.1, 1145b).
	if premises.desire_alignment is DesireAlignment.OPPOSED:
		return _CharacterBranch(
			branch_id="base_action_opposed_desire",
			state=AristotelianCharacterState.INCONTINENT,
			explanation=(
				"The action is "
				+ _action_quality_phrase(premises.action_mean)
				+ ". The agent knows the particulars and acts voluntarily, but against "
				"his own choice. The base action done against choice is INCONTINENT "
				"weakness of will (NE VII.8, 1151a)."
			),
			decisive_premises=(
				ARISTOTELIAN_ACTION_MEAN.key,
				ARISTOTELIAN_KNOWLEDGE.key,
				ARISTOTELIAN_COERCION.key,
				ARISTOTELIAN_DESIRE_ALIGNMENT.key,
			),
		)
	if premises.for_its_own_sake and premises.stable_disposition:
		return _CharacterBranch(
			branch_id="base_action_chosen_for_its_own_sake",
			state=AristotelianCharacterState.VICIOUS,
			explanation=(
				"The action is "
				+ _action_quality_phrase(premises.action_mean)
				+ ". The agent knows the particulars, acts voluntarily, chooses the "
				"action for its own sake as he conceives the good, acts from a stable "
				"disposition, and desires it without inner conflict. A base action "
				"chosen from a stable disposition expresses VICIOUS character; the "
				"corrupted conception of the end is the agent's own (NE VII.8, 1151a)."
			),
			decisive_premises=_ARISTOTELIAN_BRANCH_DECISIVE_PREMISES,
		)
	missing_conditions = _missing_choice_conditions(premises)
	return _CharacterBranch(
		branch_id="base_action_without_stable_choice",
		state=AristotelianCharacterState.NOT_ASSESSED,
		explanation=(
			"The action is "
			+ _action_quality_phrase(premises.action_mean)
			+ ", and the agent knows the particulars and is not compelled, but the "
			"premises do not establish "
			+ missing_conditions
			+ ". The premises establish neither a stable vicious choice nor an "
			"incontinent conflict, so no character state is assessed."
		),
		decisive_premises=_ARISTOTELIAN_BRANCH_DECISIVE_PREMISES,
	)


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
		character=_classify_character(premises).state,
	)


class CorrectedAristotelianEngine(MoralEngine[AristotelianPremises, AristotelianCharacterState]):
	"""Apply the implemented character-and-action reading to one occasion.

	The engine returns the character state because the shared runner carries
	one verdict enum per engine. :func:`evaluate_aristotelian_case` returns the
	action quality alongside it. The action text is not read; the case
	author's premises carry the ethically relevant description.
	"""

	contract = CORRECTED_ARISTOTELIAN_CONTRACT

	def assess_case(self, action: str, premises: AristotelianPremises) -> EngineAssessment:
		"""Return the character verdict and the branch that established it."""
		branch = _classify_character(premises)
		return EngineAssessment(
			verdict=branch.state,
			branch_id=branch.branch_id,
			explanation=branch.explanation,
			decisive_premises=branch.decisive_premises,
			considered_premises=_ARISTOTELIAN_CONSIDERED_PREMISES,
			sources=_ARISTOTELIAN_SOURCES,
			limitations=_ARISTOTELIAN_LIMITATIONS,
		)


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
