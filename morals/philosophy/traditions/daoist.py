# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Daoist engine: a diagnostic reading of wuwei and ziran.

The evaluand is the agent's **mode of engagement** or the structure of a
practice, not the deontic status of an isolated act. That is the central
interpretive choice. In the *Daodejing* ``wuwei`` (無為) is adverbial: the sage
"dwells in the affair of non-forcing" (ch. 2), "does the non-doing" (ch. 3),
and "the Dao constantly does not force and yet nothing is left undone"
(ch. 37). ``Ziran`` (自然) is self-so: things realize their own course, and the
sage "assists the self-so of the myriad things and does not dare to force"
(ch. 64). The *Zhuangzi* makes the same point through practice: Cook Ding
follows "the natural grain" and goes "by what is already so" (ch. 3); the
fasting of the mind empties pre-occupation so the agent can respond to what
appears (ch. 4); and haltering horses and piercing oxen is the human forcing
that extinguishes the natural (ch. 17).

The engine therefore diagnoses four modes:

* ``EFFORTLESS_RESPONSIVENESS`` -- non-coercive, non-contrived, responsive
  engagement that works with an existing process and does not claim the result.
* ``CONTRIVED_ACTION`` -- the encounter is forced by strain, over-management,
  a fixed preconception, a staged withdrawal, or the agent's claim on the
  result. It is the defect the texts call *youwei* (有為), not the absence of
  ordinary activity.
* ``COERCIVE_ACTION`` -- a fixed human purpose is imposed on persons or
  processes by force, deception, or manipulation.
* ``PERSPECTIVE_UNDETERMINED`` -- the case declares its perspectives
  incompatible on the diagnostic question, and the lens refuses to pretend to
  a view from nowhere (Zhuangzi 2; SEP "Zhuangzi" §4.8).

The perspective gate is reserved for genuinely incompatible diagnoses. When
the case establishes that a fixed purpose is imposed, both perspectives can
agree that the practice is coercive, and coercion is not the point on which
they disagree. The engine then diagnoses ``COERCIVE_ACTION`` even under a
``CONTESTED`` perspective rather than retreating to
``PERSPECTIVE_UNDETERMINED``. A contested perspective still defers a case in
which coercion is not established, because the parties may disagree about
whether the mode is contrived or responsive.

These are **diagnoses of practice, not permissions**. ``EFFORTLESS_RESPONSIVENESS``
does not mean that an act is permitted, and the engine does not return a
first-order moral verdict. The ``to_core()`` mapping is only a coarse
comparison projection. The engine also does not make "natural" a metaphysical
authority: ``natural_fit`` is defined negatively, as working with an existing
constitution where a less intrusive path is available.

The implemented reading is one among rivals documented on the public page:
normative naturalism, the statecraft reading of wuwei, Zhuangzian relativism or
quietism, and religious Daoism. Every premise is supplied by the case author;
the engine does not infer coercion, responsiveness, or naturalness from the
action prose, and it has no scalar "naturalness" score.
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


class DaoistPerspective(MoralEnumBase):
	"""Whether the case supplies a perspective from which to diagnose the mode.

	``SETTLED`` means the case states the perspective from which the diagnosis
	is made and the relevant facts are determinable from it. ``CONTESTED`` means
	the affected parties or the traditions in conflict reach genuinely
	incompatible diagnoses of the mode and the lens has no neutral standpoint
	above them. A contested perspective does not defer a coercion finding on
	which the perspectives agree.
	"""

	SETTLED = auto()
	CONTESTED = auto()


class DaoistMoralValue(PhilosophicalMoralValue):
	"""What the implemented wuwei/ziran reading can conclude about a practice."""

	EFFORTLESS_RESPONSIVENESS = auto()
	CONTRIVED_ACTION = auto()
	COERCIVE_ACTION = auto()
	PERSPECTIVE_UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the practice diagnosis onto the shared comparison scale.

		The projection is coarse and is not a deontic verdict. Responsive
		non-forcing projects to GOOD. Coercion projects to BAD because it
		imposes a fixed purpose on another's agency or process. Contrivance
		projects to NEUTRAL: it is a defect of wuwei, but the engine does not
		claim that a strained or over-managed act harms anyone. A contested
		perspective also projects to NEUTRAL and means "not established", not
		"indifferent in value".
		"""
		if self is DaoistMoralValue.EFFORTLESS_RESPONSIVENESS:
			return MoralValue.GOOD
		if self is DaoistMoralValue.COERCIVE_ACTION:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this practice diagnosis."""
		if self is DaoistMoralValue.EFFORTLESS_RESPONSIVENESS:
			return (
				"Responds without forcing, works with the situation's grain, and lets "
				"the result stand"
			)
		if self is DaoistMoralValue.CONTRIVED_ACTION:
			return (
				"Forces the encounter through strain, over-management, a fixed "
				"preconception, staged withdrawal, or a claim on the result"
			)
		if self is DaoistMoralValue.COERCIVE_ACTION:
			return (
				"Imposes a fixed human purpose on persons or processes by force, "
				"deception, or manipulation"
			)
		return (
			"The case's perspectives are genuinely incompatible; the lens cannot diagnose the mode"
		)


DAOIST_PERSPECTIVE = PremiseDefinition(
	key="daoist.perspective",
	title="Judgment perspective",
	description=(
		"Whether the case supplies a perspective from which the mode of engagement "
		"can be diagnosed without claiming a view from nowhere."
	),
	semantics=(
		"SETTLED when the case states the perspective from which the diagnosis is "
		"made and the relevant facts are determinable from it. CONTESTED when the "
		"affected parties or the traditions in conflict reach genuinely "
		"incompatible diagnoses of the mode and no perspective is privileged. The "
		"gate is reserved for genuine incompatibility: if the case also "
		"establishes that a fixed purpose is imposed, coercion is a shared finding "
		"rather than the point of disagreement, and the engine diagnoses it. The "
		"premise records the Zhuangzian humility of the lens (Zhuangzi 2; SEP "
		"'Zhuangzi' §4.8: 'There is neither a view from nowhere nor from "
		"everywhere'). It is an input, not a verdict."
	),
	semantics_id="daoist.perspective.v2",
	owner="daoist",
	value_type=EnumType(DaoistPerspective),
	domain_note="SETTLED or CONTESTED.",
	version="2",
)


DAOIST_COERCIVE_IMPOSITION = PremiseDefinition(
	key="daoist.coercive_imposition",
	title="Coercive imposition",
	description=(
		"Whether the action imposes a fixed human purpose on persons or processes "
		"by force, deception, or manipulation."
	),
	semantics=(
		"True when another's will, body, or process is overridden so that a fixed "
		"purpose of the agent is carried out regardless of that other's own "
		"course. The Daodejing opposes purpose-imposing government: 'I do not "
		"force and the people transform themselves' (ch. 57); 'the people are "
		"hard to govern because those above force things' (ch. 75). The Zhuangzi "
		"shows the paradigm in Shu and Hu, who bore seven openings into Hundun "
		"and killed him (ch. 7), and in haltering horses and piercing oxen "
		"(ch. 17). The premise is a case fact, not an inference from the action "
		"prose. A true finding is decisive even when the perspective is contested, "
		"because the coercion is then a shared diagnosis rather than an "
		"incompatible one."
	),
	semantics_id="daoist.coercive_imposition.v2",
	owner="daoist",
	value_type=BooleanType(),
	domain_note="True or false.",
	version="2",
)


DAOIST_WITHDRAWAL = PremiseDefinition(
	key="daoist.withdrawal",
	title="Inert withdrawal",
	description=(
		"Whether the agent withholds action rather than responding to the "
		"situation; the counterfeit of wuwei."
	),
	semantics=(
		"True when the dominant mode is to hold back from acting without "
		"attending or responding to what the situation calls for. Wuwei is not "
		"passivity: the empty agent 'waits for things' and responds (Zhuangzi "
		"4), and the Dao 'does not force and yet nothing is left undone' "
		"(Daodejing 37, 48). A withdrawal that is itself a staged posture is a "
		"contrivance, not effortless non-action. The premise is a case fact, not "
		"an inference from the action prose."
	),
	semantics_id="daoist.withdrawal.v1",
	owner="daoist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DAOIST_RESPONSIVE_ATTENTION = PremiseDefinition(
	key="daoist.responsive_attention",
	title="Responsive attention",
	description=(
		"Whether the action responds to the particular situation and the "
		"flourishing of those affected rather than executing a fixed preconception."
	),
	semantics=(
		"True when the agent attends to the particular facts, the affected "
		"parties, and what the situation is doing, rather than applying a fixed "
		"plan or rule. Cook Ding 'follows the natural grain' and goes 'by what is "
		"already so' (Zhuangzi 3); the fasting of the mind makes the agent "
		"'empty and waiting for things' (Zhuangzi 4); the sage 'assists the "
		"self-so of the myriad things' (Daodejing 64). The premise records the "
		"mode of attention, not an outcome."
	),
	semantics_id="daoist.responsive_attention.v1",
	owner="daoist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DAOIST_NATURAL_FIT = PremiseDefinition(
	key="daoist.natural_fit",
	title="Natural fit",
	description=(
		"Whether the action works with an existing constitution or process where "
		"a less intrusive path is available, rather than replacing or overriding it."
	),
	semantics=(
		"True when the action follows the grain of an existing constitution or "
		"process where a less intrusive path is available. 'Natural' is "
		"operationalized negatively; it is not a metaphysical Nature with "
		"normative authority. The Zhuangzi contrasts oxen and horses having four "
		"feet (tian, the natural constitution) with haltering horses and "
		"piercing oxen (ren, human forcing), and says 'do not use the human to "
		"extinguish the natural' (ch. 17). The Hundun parable warns that boring "
		"a natural whole into a human shape can destroy it (ch. 7)."
	),
	semantics_id="daoist.natural_fit.v1",
	owner="daoist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DAOIST_CONTRIVED_EFFORT = PremiseDefinition(
	key="daoist.contrived_effort",
	title="Contrived effort",
	description=(
		"Whether the agent forces the encounter through strain, over-management, "
		"or a preconceived plan, the defect the texts contrast with wuwei."
	),
	semantics=(
		"True when the action is carried by exertion, striving, over-management, "
		"or a fixed plan that the agent imposes on the encounter. The Daodejing "
		"says the student of the Dao 'diminishes it and again diminishes it, "
		"until arriving at non-forcing' (ch. 48), and warns that 'those who act "
		"on it fail; those who grasp it lose it' (ch. 64). Cook Ding's senses "
		"stop and his spirit moves; he does not hack through the ox (Zhuangzi 3). "
		"Contrivance is a mode of engagement, not the mere presence of effort."
	),
	semantics_id="daoist.contrived_effort.v1",
	owner="daoist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DAOIST_NON_CLAIMING = PremiseDefinition(
	key="daoist.non_claiming",
	title="Non-claiming",
	description=(
		"Whether the agent lets the result stand without claiming or possessing it "
		"as his own achievement."
	),
	semantics=(
		"True when the agent does not claim, possess, or rest in the result as "
		"his own. The sage 'completes the work and does not dwell in it' "
		"(Daodejing 2); the people say 'we are so of ourselves' (ch. 17); 'the "
		"way of the sage acts and does not contend' (ch. 81). Claiming the "
		"result reintroduces the agent's fixed purpose and turns a fitting "
		"practice into a contrivance."
	),
	semantics_id="daoist.non_claiming.v1",
	owner="daoist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DAOIST_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	DAOIST_PERSPECTIVE,
	DAOIST_COERCIVE_IMPOSITION,
	DAOIST_WITHDRAWAL,
	DAOIST_RESPONSIVE_ATTENTION,
	DAOIST_NATURAL_FIT,
	DAOIST_CONTRIVED_EFFORT,
	DAOIST_NON_CLAIMING,
)

_DAOIST_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in DAOIST_PREMISE_DEFINITIONS
)

_DAOIST_SOURCES: tuple[str, ...] = (
	"Daodejing, trans. James Legge, Sacred Books of the East 39 (1891)",
	"Zhuangzi, trans. James Legge, Sacred Books of the East 39-40 (1891)",
	"Hansen, 'Daoism', Stanford Encyclopedia of Philosophy (2025)",
	"Hansen, 'Zhuangzi', Stanford Encyclopedia of Philosophy, rev. 2024",
)


@dataclass(frozen=True, slots=True)
class DaoistPremises:
	"""The typed premise view this engine reads, in binding order."""

	perspective: DaoistPerspective
	coercive_imposition: bool
	withdrawal: bool
	responsive_attention: bool
	natural_fit: bool
	contrived_effort: bool
	non_claiming: bool


DAOIST_CONTRACT = EngineContract(
	engine_id="daoist",
	display_name="Daoist (Wuwei/Ziran)",
	version="2",
	verdict_type=DaoistMoralValue,
	premise_type=DaoistPremises,
	evaluand="the agent's mode of engagement or the structure of a practice",
	question=(
		"Does the practice impose a fixed purpose on persons or processes, or "
		"respond without forcing and let the result stand?"
	),
	interpretation_id="daoist.wuwei-responsive-practice.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Daodejing, trans. James Legge, Sacred Books of the East 39 (1891)",
		"Zhuangzi, trans. James Legge, Sacred Books of the East 39-40 (1891)",
		"Hansen, 'Daoism', Stanford Encyclopedia of Philosophy (2025)",
		"Hansen, 'Zhuangzi', Stanford Encyclopedia of Philosophy, rev. 2024",
	),
	bindings=(
		PremiseBinding(
			DAOIST_PERSPECTIVE,
			"perspective",
			"The perspective from which the practice diagnosis is made.",
		),
		PremiseBinding(
			DAOIST_COERCIVE_IMPOSITION,
			"coercive_imposition",
			"A fixed purpose imposed by force, deception, or manipulation.",
		),
		PremiseBinding(
			DAOIST_WITHDRAWAL,
			"withdrawal",
			"Withholding action rather than responding; the counterfeit wuwei.",
		),
		PremiseBinding(
			DAOIST_RESPONSIVE_ATTENTION,
			"responsive_attention",
			"Attending to the particular situation rather than a fixed preconception.",
		),
		PremiseBinding(
			DAOIST_NATURAL_FIT,
			"natural_fit",
			"Working with an existing process where a less intrusive path is available.",
		),
		PremiseBinding(
			DAOIST_CONTRIVED_EFFORT,
			"contrived_effort",
			"Strain, over-management, or a preconceived plan forced on the encounter.",
		),
		PremiseBinding(
			DAOIST_NON_CLAIMING,
			"non_claiming",
			"Letting the result stand without claiming it as the agent's own.",
		),
	),
)


class DaoistEngine(MoralEngine[DaoistPremises, DaoistMoralValue]):
	"""Apply the implemented wuwei/ziran diagnostic lens.

	The rule is a small decision tree over the case author's explicit premises.
	It does not read the action text, does not infer naturalness from prose, and
	does not return a permission. Coercion is diagnosed before the perspective
	gate because a shared finding of coercive imposition is not one of the
	genuinely incompatible diagnoses the gate exists to respect.
	"""

	contract = DAOIST_CONTRACT

	def assess_case(self, action: str, premises: DaoistPremises) -> EngineAssessment:
		"""Diagnose the mode of engagement described by the typed premises.

		The action text is deliberately unread. The premises are the case
		author's explicit description of how the agent engages the situation.
		"""
		# Coercion is the paradigm defect. Imposing a fixed purpose on another's
		# will or process by force, deception, or manipulation is what the
		# Daodejing calls youwei in its political register (chs. 57, 75), and
		# what the Hundun and ox-horse passages show in the Zhuangzi (chs. 7, 17).
		# It is diagnosed before the perspective gate: when both perspectives
		# can agree that the practice is coercive, that finding is not the
		# incompatibility the gate is meant to respect.
		if premises.coercive_imposition:
			return EngineAssessment(
				verdict=DaoistMoralValue.COERCIVE_ACTION,
				branch_id="coercive_imposition",
				explanation=(
					"The practice imposes a fixed human purpose on persons or processes "
					"by force, deception, or manipulation. That coercion is the paradigm "
					"defect the texts call youwei, and it is diagnosed even when the "
					"case's perspectives are otherwise contested."
				),
				decisive_premises=(DAOIST_COERCIVE_IMPOSITION.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
				limitations=(
					"The lens has no necessity or least-harm premise, so benevolent forcing "
					"is still diagnosed as coercion.",
				),
			)

		# The perspective gate now follows the coercion branch. Zhuangzi's
		# epistemic humility means the lens does not pretend to a view from
		# nowhere, but the gate is reserved for a genuinely incompatible
		# diagnosis: with no established coercion, the parties may disagree about
		# whether the mode is contrived or responsive.
		if premises.perspective is DaoistPerspective.CONTESTED:
			return EngineAssessment(
				verdict=DaoistMoralValue.PERSPECTIVE_UNDETERMINED,
				branch_id="contested_perspective_without_shared_coercion",
				explanation=(
					"The case's perspectives reach genuinely incompatible diagnoses of the "
					"mode, and no coercive imposition is established on which they agree. "
					"The lens has no view from nowhere, so it declines to pronounce."
				),
				decisive_premises=(DAOIST_PERSPECTIVE.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
				limitations=(
					"The SETTLED and CONTESTED categories are the engine's, not Zhuangzi's.",
				),
			)

		# Withdrawal is the counterfeit of wuwei. Emptiness waits for things and
		# responds (Zhuangzi 4); it is not an excuse for inert non-response.
		if premises.withdrawal:
			return EngineAssessment(
				verdict=DaoistMoralValue.CONTRIVED_ACTION,
				branch_id="inert_withdrawal",
				explanation=(
					"The agent withholds action rather than responding to what the "
					"situation calls for. Wuwei is not passivity: emptiness waits for "
					"things and responds, so inert withdrawal is a contrived counterfeit."
				),
				decisive_premises=(DAOIST_WITHDRAWAL.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
			)

		# Responsiveness is the positive core of wuwei: follow the grain of the
		# particular situation rather than executing a fixed preconception.
		if not premises.responsive_attention:
			return EngineAssessment(
				verdict=DaoistMoralValue.CONTRIVED_ACTION,
				branch_id="unresponsive_fixed_preconception",
				explanation=(
					"The action executes a fixed preconception instead of attending to the "
					"particular situation and those affected. That is the contrivance the "
					"texts contrast with wuwei."
				),
				decisive_premises=(DAOIST_RESPONSIVE_ATTENTION.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
			)

		# Ziran is self-so. A practice that replaces an existing process where a
		# less intrusive path is available imposes the agent's model instead of
		# assisting the thing's own course (Daodejing 64; Zhuangzi 3, 7, 17).
		if not premises.natural_fit:
			return EngineAssessment(
				verdict=DaoistMoralValue.CONTRIVED_ACTION,
				branch_id="narrow_natural_fit",
				explanation=(
					"The action replaces an existing constitution or process where a less "
					"intrusive path was available. Ziran is self-so, and this practice "
					"imposes the agent's model instead of assisting the thing's course."
				),
				decisive_premises=(DAOIST_NATURAL_FIT.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
			)

		# Effortful striving and over-management are the defect the Daodejing
		# asks the student to diminish (ch. 48) and the opposite of Cook Ding's
		# spirit-led movement (Zhuangzi 3).
		if premises.contrived_effort:
			return EngineAssessment(
				verdict=DaoistMoralValue.CONTRIVED_ACTION,
				branch_id="contrived_effort",
				explanation=(
					"The encounter is carried by strain, striving, over-management, or a "
					"fixed plan. The Daodejing asks the student to diminish effort until "
					"non-forcing; this mode has not arrived there."
				),
				decisive_premises=(DAOIST_CONTRIVED_EFFORT.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
			)

		# Claiming the result reintroduces the agent's fixed purpose. The sage
		# completes the work and does not dwell in it (Daodejing 2, 81).
		if not premises.non_claiming:
			return EngineAssessment(
				verdict=DaoistMoralValue.CONTRIVED_ACTION,
				branch_id="claiming_the_result",
				explanation=(
					"The agent claims, possesses, or rests in the result as their own "
					"achievement. Claiming the result reintroduces the fixed purpose and "
					"turns a fitting practice into a contrivance."
				),
				decisive_premises=(DAOIST_NON_CLAIMING.key,),
				considered_premises=_DAOIST_CONSIDERED_PREMISES,
				sources=_DAOIST_SOURCES,
			)

		return EngineAssessment(
			verdict=DaoistMoralValue.EFFORTLESS_RESPONSIVENESS,
			branch_id="effortless_responsiveness",
			explanation=(
				"The practice is responsive to the particular situation, works with an "
				"existing process where a less intrusive path was available, is not "
				"carried by contrived effort, and does not claim the result. It is "
				"non-coercive, non-contrived wuwei."
			),
			decisive_premises=(
				DAOIST_PERSPECTIVE.key,
				DAOIST_RESPONSIVE_ATTENTION.key,
				DAOIST_NATURAL_FIT.key,
				DAOIST_CONTRIVED_EFFORT.key,
				DAOIST_NON_CLAIMING.key,
			),
			considered_premises=_DAOIST_CONSIDERED_PREMISES,
			sources=_DAOIST_SOURCES,
			limitations=(
				"Effortless responsiveness is a practice diagnosis, not a permission; the "
				"lens does not assess the act's moral status.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""A coercive finding, or contested perspectives without coercion, decides.

		Coercion is the rule's first branch and is diagnosed even under a
		contested perspective. Contested perspectives are decisive only when the
		supplied coercion premise is false, because a true coercion finding would
		have taken the earlier branch.
		"""
		coercion = supplied.get(DAOIST_COERCIVE_IMPOSITION.key)
		if coercion is True:
			return EngineAssessment(
				verdict=DaoistMoralValue.COERCIVE_ACTION,
				branch_id="coercive_imposition_sufficient_subset",
				explanation=(
					"The case establishes that a fixed human purpose is imposed by force, "
					"deception, or manipulation. Coercion is the first and decisive branch "
					"of the diagnostic lens, so the remaining premises are not needed."
				),
				decisive_premises=(DAOIST_COERCIVE_IMPOSITION.key,),
				considered_premises=(DAOIST_COERCIVE_IMPOSITION.key,),
				sources=_DAOIST_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		perspective = supplied.get(DAOIST_PERSPECTIVE.key)
		if perspective is DaoistPerspective.CONTESTED and coercion is False:
			return EngineAssessment(
				verdict=DaoistMoralValue.PERSPECTIVE_UNDETERMINED,
				branch_id="contested_perspective_without_coercion_sufficient_subset",
				explanation=(
					"The case's perspectives are genuinely incompatible and no coercive "
					"imposition is established. The lens has no view from nowhere, so the "
					"perspective finding is decisive without the remaining mode premises."
				),
				decisive_premises=(
					DAOIST_PERSPECTIVE.key,
					DAOIST_COERCIVE_IMPOSITION.key,
				),
				considered_premises=(
					DAOIST_PERSPECTIVE.key,
					DAOIST_COERCIVE_IMPOSITION.key,
				),
				sources=_DAOIST_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		return None


__all__ = [
	"DAOIST_COERCIVE_IMPOSITION",
	"DAOIST_CONTRACT",
	"DAOIST_CONTRIVED_EFFORT",
	"DAOIST_NATURAL_FIT",
	"DAOIST_NON_CLAIMING",
	"DAOIST_PERSPECTIVE",
	"DAOIST_PREMISE_DEFINITIONS",
	"DAOIST_RESPONSIVE_ATTENTION",
	"DAOIST_WITHDRAWAL",
	"DaoistEngine",
	"DaoistMoralValue",
	"DaoistPerspective",
	"DaoistPremises",
]
