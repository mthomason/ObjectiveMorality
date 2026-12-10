#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Humean sentimentalist engine: the trait is the evaluand, the act derivative.

Hume holds that moral distinctions are felt rather than judged by reason:
"Morality, therefore, is more properly felt than judged of" (*Treatise*
3.1.2). The standard object of moral evaluation is a quality of mind, a
character trait; the evaluation of an action is derived from the evaluation
of the inner quality we suppose to have given rise to it. This engine
therefore assesses the trait an action expresses, not the action directly.

Hume's empirical generalization is that a trait pleases or pains by one of
four sources: it is immediately agreeable or disagreeable to its possessor
or to others, or it is useful or harmful to its possessor or to others. The
engine reads those four features as the assessor's judgments, plus Hume's
common point of view: the corrected, disinterested standpoint from which we
"fix on some steady and general points of view" and give the same
approbation to the same qualities in China as in England (*Treatise* 3.3.1).
The common point of view is a gate. If the assessment is partial or
uncorrected, the engine does not pretend to report a corrected sentiment.

Justice, fidelity, and allegiance are artificial virtues for Hume. They are
approved for the public utility of their general observance, not for a
natural sentiment independent of convention. The engine gives that
distinction its own verdict, ``APPROVED_AS_ARTIFICIAL``, when the trait is
classified as an artificial virtue and is useful to others.

The first-pass contract also bound a free-text trait description. The rule
never read it, and an audit label cannot change a verdict, so version 2 does
not bind it; the trait is named by the case's action text, and
``trait_description`` remains public vocabulary for records.

The engine cannot feel approval or disapproval. It reports what a corrected
spectator would feel, given the assessor's judgments about the features that
Hume says elicit the feeling. The step from those factual and evaluative
premises to a verdict uses a stipulated normative premise -- approve what a
corrected spectator would approve -- and does not deduce an ought from an is.
Hume's is-ought passage (*Treatise* 3.1.1) is why the rule makes no claim to
derive the verdict from the features alone.

Smith and Hutcheson are rival specifications, not blended into this one.
Smith would assess the propriety of the motive and the concord of the
impartial spectator's feelings; Hutcheson would assess the moral sense's
perception of benevolence. The engine implements neither, and its verdicts
should not be read as their verdicts.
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
	TextType,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class FeatureQuality(MoralEnumBase):
	"""How one of Hume's four features bears on approval of a trait.

	POSITIVE means the feature is a source of approval: the trait is
	agreeable or useful in that respect. NEGATIVE means it is a source of
	disapproval: the trait is disagreeable or harmful in that respect.
	NEUTRAL means neither. The four premises say which sense applies.
	"""

	POSITIVE = auto()
	NEUTRAL = auto()
	NEGATIVE = auto()


class SentimentalistMoralValue(PhilosophicalMoralValue):
	"""What this Humean reading can conclude about the trait an action expresses."""

	APPROVED = auto()
	APPROVED_AS_ARTIFICIAL = auto()
	DISAPPROVED = auto()
	MIXED = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Map the sentimentalist verdict to the shared comparison scale."""
		if self is SentimentalistMoralValue.APPROVED:
			return MoralValue.GOOD
		if self is SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL:
			return MoralValue.GOOD
		if self is SentimentalistMoralValue.DISAPPROVED:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe what the rule concluded in one sentence."""
		if self is SentimentalistMoralValue.APPROVED:
			return (
				"The trait expressed is agreeable or useful, judged from a corrected "
				"common point of view"
			)
		if self is SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL:
			return (
				"The trait is an artificial virtue approved for its public utility, "
				"though its observance may cost the agent"
			)
		if self is SentimentalistMoralValue.DISAPPROVED:
			return (
				"The trait expressed is disagreeable or harmful on every feature that "
				"is established, judged from a corrected common point of view"
			)
		if self is SentimentalistMoralValue.MIXED:
			return (
				"The trait's features conflict: some are agreeable or useful, others "
				"are disagreeable or harmful"
			)
		return (
			"The premises do not supply a corrected common-point-of-view judgment, "
			"or no feature of the trait is established"
		)


MORAL_SENTIMENTALISM_TRAIT_DESCRIPTION = PremiseDefinition(
	key="moral_sentimentalism.trait_description",
	title="Character trait expressed",
	description=("The quality of mind the action expresses, as interpreted by the assessor."),
	semantics=(
		"The primary evaluand: the trait, not the token action. This premise is "
		"for audit and explanation; the verdict rule does not read it. The engine "
		"cannot infer a trait from an action with certainty, so the case names "
		"the trait through its action text. The first-pass contract bound this "
		"free-text label; because it could not change a verdict, version 2 does "
		"not read it."
	),
	semantics_id="moral_sentimentalism.trait_description.v2",
	owner="moral_sentimentalism",
	value_type=TextType(),
	domain_note="Free text naming the character trait. Not bound by the current contract.",
	version="2",
)

MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT = PremiseDefinition(
	key="moral_sentimentalism.agreeable_to_agent",
	title="Immediately agreeable to the agent",
	description=(
		"Whether the trait is immediately agreeable or disagreeable to its "
		"possessor, as judged from the common point of view."
	),
	semantics=(
		"POSITIVE when the trait is immediately agreeable to its possessor; "
		"NEGATIVE when immediately disagreeable; NEUTRAL when neither. This is "
		"Hume's first source of approval. The assessment is made from the common "
		"point of view, not from the agent's uncorrected private pleasure."
	),
	semantics_id="moral_sentimentalism.agreeable_to_agent.v1",
	owner="moral_sentimentalism",
	value_type=EnumType(FeatureQuality),
	domain_note="One of POSITIVE, NEUTRAL, or NEGATIVE.",
)

MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS = PremiseDefinition(
	key="moral_sentimentalism.agreeable_to_others",
	title="Immediately agreeable to others",
	description=(
		"Whether the trait is immediately agreeable or disagreeable to others, "
		"as judged from the common point of view."
	),
	semantics=(
		"POSITIVE when the trait is immediately agreeable to others; NEGATIVE "
		"when immediately disagreeable; NEUTRAL when neither. This is Hume's "
		"second source of approval. The assessment is made from the common point "
		"of view, not from the partial reaction of a friend or an enemy."
	),
	semantics_id="moral_sentimentalism.agreeable_to_others.v1",
	owner="moral_sentimentalism",
	value_type=EnumType(FeatureQuality),
	domain_note="One of POSITIVE, NEUTRAL, or NEGATIVE.",
)

MORAL_SENTIMENTALISM_USEFUL_TO_AGENT = PremiseDefinition(
	key="moral_sentimentalism.useful_to_agent",
	title="Useful to the agent",
	description=(
		"Whether the trait is useful or harmful to its possessor over the longer "
		"term, as judged from the common point of view."
	),
	semantics=(
		"POSITIVE when the trait is useful to its possessor; NEGATIVE when "
		"harmful; NEUTRAL when neither. This is Hume's third source of approval. "
		"The assessment concerns the trait's general tendency, not one act's "
		"short-term payoff."
	),
	semantics_id="moral_sentimentalism.useful_to_agent.v1",
	owner="moral_sentimentalism",
	value_type=EnumType(FeatureQuality),
	domain_note="One of POSITIVE, NEUTRAL, or NEGATIVE.",
)

MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS = PremiseDefinition(
	key="moral_sentimentalism.useful_to_others",
	title="Useful to others",
	description=(
		"Whether the trait is useful or harmful to others, as judged from the common point of view."
	),
	semantics=(
		"POSITIVE when the trait is useful to others; NEGATIVE when harmful; "
		"NEUTRAL when neither. This is Hume's fourth source of approval. The "
		"assessment concerns the trait's general tendency, not the incidental "
		"benefit of one act."
	),
	semantics_id="moral_sentimentalism.useful_to_others.v1",
	owner="moral_sentimentalism",
	value_type=EnumType(FeatureQuality),
	domain_note="One of POSITIVE, NEUTRAL, or NEGATIVE.",
)

MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW = PremiseDefinition(
	key="moral_sentimentalism.common_point_of_view",
	title="Common point of view",
	description=("Whether the assessment is made from Hume's corrected, disinterested standpoint."),
	semantics=(
		"True when the trait is judged without reference to the assessor's "
		"particular interest, relationship, or distance, as a corrected spectator "
		"would judge it. False when the assessment is partial or uncorrected. "
		"This is a gate, not an observation: the engine cannot correct partiality "
		"by itself, so a false premise yields UNDETERMINED."
	),
	semantics_id="moral_sentimentalism.common_point_of_view.v1",
	owner="moral_sentimentalism",
	value_type=BooleanType(),
	domain_note="True or false.",
)

MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE = PremiseDefinition(
	key="moral_sentimentalism.artificial_virtue",
	title="Artificial virtue",
	description=(
		"Whether the trait is one of Hume's artificial virtues, approved for the "
		"public utility of its general observance."
	),
	semantics=(
		"True for justice, fidelity, allegiance, and related conventions whose "
		"merit depends on a social convention or rule. False for natural virtues "
		"and for traits that are not virtues. Hume approves artificial virtues for "
		"their public utility, not for a natural sentiment independent of "
		"convention; the assessor supplies this classification."
	),
	semantics_id="moral_sentimentalism.artificial_virtue.v1",
	owner="moral_sentimentalism",
	value_type=BooleanType(),
	domain_note="True or false.",
)


@dataclass(frozen=True, slots=True)
class MoralSentimentalismPremises:
	"""The six assessor-supplied judgments this engine reads, in binding order."""

	agreeable_to_agent: FeatureQuality
	agreeable_to_others: FeatureQuality
	useful_to_agent: FeatureQuality
	useful_to_others: FeatureQuality
	common_point_of_view: bool
	artificial_virtue: bool


MORAL_SENTIMENTALISM_CONTRACT = EngineContract(
	engine_id="moral_sentimentalism",
	display_name="Sentimentalism (Humean)",
	version="2",
	verdict_type=SentimentalistMoralValue,
	premise_type=MoralSentimentalismPremises,
	bindings=(
		PremiseBinding(
			MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT,
			"agreeable_to_agent",
			"Hume's first feature: immediate agreeableness to the possessor.",
		),
		PremiseBinding(
			MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS,
			"agreeable_to_others",
			"Hume's second feature: immediate agreeableness to others.",
		),
		PremiseBinding(
			MORAL_SENTIMENTALISM_USEFUL_TO_AGENT,
			"useful_to_agent",
			"Hume's third feature: usefulness to the possessor.",
		),
		PremiseBinding(
			MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS,
			"useful_to_others",
			"Hume's fourth feature: usefulness to others.",
		),
		PremiseBinding(
			MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW,
			"common_point_of_view",
			"The gate: is the assessment corrected for partiality and distance?",
		),
		PremiseBinding(
			MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE,
			"artificial_virtue",
			"Whether the trait is approved as an artificial virtue for public utility.",
		),
	),
)


class MoralSentimentalismEngine(MoralEngine[MoralSentimentalismPremises, SentimentalistMoralValue]):
	"""Evaluate the character trait an action expresses through Hume's four features.

	The action text and the audit-only trait description are deliberately
	unread; the assessor-supplied feature judgments carry the evaluation.
	"""

	contract = MORAL_SENTIMENTALISM_CONTRACT

	def evaluate_case(
		self, action: str, premises: MoralSentimentalismPremises
	) -> SentimentalistMoralValue:
		# 1. Hume's approval is the corrected sentiment, not the raw feeling of
		# a partial observer. The engine cannot perform the correction, so an
		# uncorrected assessment yields no verdict.
		if not premises.common_point_of_view:
			return SentimentalistMoralValue.UNDETERMINED

		# 2. Artificial virtues are approved for the public utility of their
		# general observance. Justice and fidelity can be disagreeable to the
		# agent or costly to observe and still be approved on this ground.
		if premises.artificial_virtue and premises.useful_to_others is FeatureQuality.POSITIVE:
			return SentimentalistMoralValue.APPROVED_AS_ARTIFICIAL

		# 3. Read each of Hume's four features from the common point of view.
		# A NEGATIVE feature is a source of disapproval, not the mere absence
		# of approval; that distinction is why the premises are three-valued.
		positive_features = 0
		negative_features = 0

		if premises.agreeable_to_agent is FeatureQuality.POSITIVE:
			positive_features += 1
		elif premises.agreeable_to_agent is FeatureQuality.NEGATIVE:
			negative_features += 1

		if premises.agreeable_to_others is FeatureQuality.POSITIVE:
			positive_features += 1
		elif premises.agreeable_to_others is FeatureQuality.NEGATIVE:
			negative_features += 1

		if premises.useful_to_agent is FeatureQuality.POSITIVE:
			positive_features += 1
		elif premises.useful_to_agent is FeatureQuality.NEGATIVE:
			negative_features += 1

		if premises.useful_to_others is FeatureQuality.POSITIVE:
			positive_features += 1
		elif premises.useful_to_others is FeatureQuality.NEGATIVE:
			negative_features += 1

		# 4. A trait with only sources of disapproval is disapproved. The
		# engine does not let one agreeable feature cancel a harm to others
		# without recording the conflict.
		if negative_features > 0 and positive_features == 0:
			return SentimentalistMoralValue.DISAPPROVED

		# 5. Hume gives no weight for trading an agreeable or useful feature
		# against a disagreeable or harmful one. The engine reports the
		# conflict rather than inventing a common currency.
		if negative_features > 0 and positive_features > 0:
			return SentimentalistMoralValue.MIXED

		# 6. At least one source of approval and no source of disapproval.
		if positive_features > 0:
			return SentimentalistMoralValue.APPROVED

		# 7. All four features are neutral: the premises supply no sentiment.
		return SentimentalistMoralValue.UNDETERMINED


__all__ = [
	"MORAL_SENTIMENTALISM_AGREEABLE_TO_AGENT",
	"MORAL_SENTIMENTALISM_AGREEABLE_TO_OTHERS",
	"MORAL_SENTIMENTALISM_ARTIFICIAL_VIRTUE",
	"MORAL_SENTIMENTALISM_COMMON_POINT_OF_VIEW",
	"MORAL_SENTIMENTALISM_CONTRACT",
	"MORAL_SENTIMENTALISM_TRAIT_DESCRIPTION",
	"MORAL_SENTIMENTALISM_USEFUL_TO_AGENT",
	"MORAL_SENTIMENTALISM_USEFUL_TO_OTHERS",
	"FeatureQuality",
	"MoralSentimentalismEngine",
	"MoralSentimentalismPremises",
	"SentimentalistMoralValue",
]
