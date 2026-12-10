# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Pragmatist engine: an assessment of inquiry and practice after Dewey.

The evaluand is the **quality of inquiry**, not the moral rightness of an
isolated act. Peirce defines inquiry as the struggle to replace doubt with
settled belief: "The irritation of doubt causes a struggle to attain a state of
belief. I shall term this struggle inquiry" ("The Fixation of Belief," p. 16).
Dewey treats a value judgment as an instrument for resolving a problematic
situation and insists that even the best-confirmed judgment "can hold only
provisionally" (SEP, "Dewey's Moral Philosophy," §2.4). James denies that there
is "an ethical philosophy dogmatically made up in advance" and denies final
truth in ethics ("The Moral Philosopher and the Moral Life," p. 184), while his
pluralism treats demands as many and conflicting rather than as a single sum
(pp. 205-206).

The engine follows the inquiry through seven supplied premises:

* Is there a genuine problematic situation?
* Did the agent conduct inquiry rather than act from unreflective habit?
* Is the judgment held fallibly?
* Does the action foreclose future inquiry or growth?
* Does the action face a conflict of plural demands?
* Does it resolve that conflict inclusively?
* Have the consequences been tested?

The verdict describes the practice. ``WARRANTED_EXPERIMENT`` means "a
warranted experimental response", not "a morally right act". A carefully tested
intervention can fail badly and still be warranted; a dogmatic act can succeed
and still be a failure of inquiry. The ``to_core()`` mapping is only a coarse
comparison projection, and the public page says so.

The engine implements one selection from a plural tradition: Peirce's inquiry,
Dewey's experimentalism, and James's pluralism. It does not implement James's
act-level demand-maximization formula, a Deweyan "growth" metric, Peirce's
four methods as a classification, or a Rortyan refusal to adjudicate. Every
premise is supplied by the case author; the engine has no causal model, no
probability, no aggregate demand score, and no way to verify that the agent
actually inquired.
"""

from dataclasses import dataclass
from enum import auto

from ..contracts import (
	BooleanType,
	EngineContract,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class PragmatistMoralValue(PhilosophicalMoralValue):
	"""What the implemented Deweyan inquiry assessment can conclude."""

	WARRANTED_EXPERIMENT = auto()
	UNREFLECTIVE_HABIT = auto()
	DOGMATIC_FIXATION = auto()
	INQUIRY_FORECLOSED = auto()
	PLURAL_DEMANDS_UNRESOLVED = auto()
	INQUIRY_INCOMPLETE = auto()
	NO_PROBLEM = auto()

	def to_core(self) -> MoralValue:
		"""Project the inquiry verdict onto the shared comparison scale.

		A bad inquiry practice is not automatically an immoral act. The
		projection records the practice quality, and the gloss says what the
		engine concluded; it does not say "right" or "wrong".
		"""
		if self is PragmatistMoralValue.WARRANTED_EXPERIMENT:
			return MoralValue.GOOD
		if self is PragmatistMoralValue.UNREFLECTIVE_HABIT:
			return MoralValue.BAD
		if self is PragmatistMoralValue.DOGMATIC_FIXATION:
			return MoralValue.BAD
		if self is PragmatistMoralValue.INQUIRY_FORECLOSED:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this inquiry verdict."""
		if self is PragmatistMoralValue.WARRANTED_EXPERIMENT:
			return (
				"A fallible, tested experimental response to a problematic situation "
				"that leaves inquiry open and inclusively resolves plural demands"
			)
		if self is PragmatistMoralValue.UNREFLECTIVE_HABIT:
			return "Acts from unreflective habit or impulse without conducting inquiry"
		if self is PragmatistMoralValue.DOGMATIC_FIXATION:
			return (
				"Holds the judgment dogmatically, without fallible revision in light "
				"of consequences"
			)
		if self is PragmatistMoralValue.INQUIRY_FORECLOSED:
			return (
				"Prevents future inquiry, review, or growth, even if it resolves the "
				"immediate problem"
			)
		if self is PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED:
			return (
				"Responds to conflicting demands without an inclusive resolution; the "
				"conflict is reported, not summed"
			)
		if self is PragmatistMoralValue.INQUIRY_INCOMPLETE:
			return "Inquiry is underway and fallibly held, but its consequences are not yet tested"
		return "No problematic situation calls for inquiry; the engine has nothing to assess"


PRAGMATIST_PROBLEMATIC_SITUATION = PremiseDefinition(
	key="pragmatist.problematic_situation",
	title="Problematic situation",
	description=(
		"Whether the action responds to a genuine doubt, obstacle, conflict, or "
		"indeterminate situation."
	),
	semantics=(
		"True when the agent faces a real problem that calls for inquiry. Peirce "
		"says inquiry begins with 'the irritation of doubt' ('The Fixation of "
		"Belief,' p. 16); Dewey says a value judgment responds to an interrupted, "
		"problematic situation (SEP, 'Dewey's Moral Philosophy,' §2.3). False "
		"means there is nothing for the pragmatist assessment to assess; the "
		"verdict is NO_PROBLEM, not a moral endorsement. The premise is supplied "
		"by the case author."
	),
	semantics_id="pragmatist.problematic_situation.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_INQUIRY_CONDUCTED = PremiseDefinition(
	key="pragmatist.inquiry_conducted",
	title="Inquiry conducted",
	description=(
		"Whether the agent deliberated, investigated, or experimented rather than "
		"acting from unreflective habit or impulse."
	),
	semantics=(
		"True when the agent's process included deliberation, investigation, or "
		"experiment rather than unreflective habit. Peirce treats inquiry as the "
		"struggle to settle belief (p. 16); Dewey and Tufts describe conduct "
		"moving from habit through deliberation to new habit (Ethics, pp. 8-10). "
		"The premise records the process, not the outcome, and the engine cannot "
		"verify it."
	),
	semantics_id="pragmatist.inquiry_conducted.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_FALLIBLY_HELD = PremiseDefinition(
	key="pragmatist.fallibly_held",
	title="Fallibly held",
	description=(
		"Whether the judgment is held provisionally and open to revision in light "
		"of further consequences."
	),
	semantics=(
		"True when the judgment is held as a working hypothesis open to revision. "
		"James denies that there is 'an ethical philosophy dogmatically made up "
		"in advance' ('The Moral Philosopher and the Moral Life,' p. 184) and "
		"says there is 'nothing final in any actually given equilibrium of human "
		"ideals' (p. 206). Dewey says even the best-confirmed value judgments "
		"'can hold only provisionally' (SEP, 'Dewey's Moral Philosophy,' §2.4). "
		"False marks a dogmatic fixation."
	),
	semantics_id="pragmatist.fallibly_held.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_FORECLOSES_FUTURE_INQUIRY = PremiseDefinition(
	key="pragmatist.forecloses_future_inquiry",
	title="Forecloses future inquiry",
	description="Whether the action prevents future review, revision, or growth.",
	semantics=(
		"True when the action blocks future inquiry, review, revision, or growth. "
		"Dewey insists that in a changing world 'any such change can be only "
		"experimental' and that anticipation is 'a working hypothesis corrected "
		"and developed by events as action proceeds' (Human Nature and Conduct, "
		"p. 56); Dewey and Tufts say new conditions require 'new choices and new "
		"valuations' (Ethics, p. 10). The premise is a thin proxy for Dewey's "
		"growth, not a measure of it."
	),
	semantics_id="pragmatist.forecloses_future_inquiry.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_DEMAND_CONFLICT = PremiseDefinition(
	key="pragmatist.demand_conflict",
	title="Demand conflict",
	description=(
		"Whether the action responds to a conflict among the demands of affected parties."
	),
	semantics=(
		"True when the action responds to a conflict among the demands of "
		"affected parties. James treats obligations as created by demands and "
		"holds that demands are many, conflicting, and not guaranteed a final "
		"equilibrium ('The Moral Philosopher and the Moral Life,' pp. 205-206). "
		"The premise is a boolean, not a count or a weight; the engine does not "
		"assume demands are commensurable."
	),
	semantics_id="pragmatist.demand_conflict.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_INCLUSIVE_RESOLUTION = PremiseDefinition(
	key="pragmatist.inclusive_resolution",
	title="Inclusive resolution",
	description=(
		"Whether the action resolves the demand conflict by accommodating the "
		"conflicting demands as far as the situation allows."
	),
	semantics=(
		"True when the action accommodates the conflicting demands as far as the "
		"situation allows. James prays for 'the more inclusive side' and asks us "
		"to 'invent some manner of realizing your own ideals which will also "
		"satisfy the alien demands' ('The Moral Philosopher and the Moral Life,' "
		"p. 205). This is a qualitative check, not a sum of satisfied demands; "
		"the engine reports an unresolved conflict rather than inventing a "
		"balance."
	),
	semantics_id="pragmatist.inclusive_resolution.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_CONSEQUENCES_TESTED = PremiseDefinition(
	key="pragmatist.consequences_tested",
	title="Consequences tested",
	description=(
		"Whether the anticipated consequences were observed or tested, and the "
		"judgment corrected in light of them."
	),
	semantics=(
		"True when the agent observed or tested the consequences of acting on the "
		"judgment. Dewey says value judgments are tested 'by acting on them and "
		"seeing if we value the consequences in the way the judgment predicted' "
		"(SEP, 'Dewey's Moral Philosophy,' §2.4). The engine does not compute "
		"consequences; the case author supplies the test status."
	),
	semantics_id="pragmatist.consequences_tested.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	PRAGMATIST_PROBLEMATIC_SITUATION,
	PRAGMATIST_INQUIRY_CONDUCTED,
	PRAGMATIST_FALLIBLY_HELD,
	PRAGMATIST_FORECLOSES_FUTURE_INQUIRY,
	PRAGMATIST_DEMAND_CONFLICT,
	PRAGMATIST_INCLUSIVE_RESOLUTION,
	PRAGMATIST_CONSEQUENCES_TESTED,
)


@dataclass(frozen=True, slots=True)
class PragmatistPremises:
	"""The typed premise view this engine reads, in binding order."""

	problematic_situation: bool
	inquiry_conducted: bool
	fallibly_held: bool
	forecloses_future_inquiry: bool
	demand_conflict: bool
	inclusive_resolution: bool
	consequences_tested: bool


PRAGMATIST_CONTRACT = EngineContract(
	engine_id="pragmatist",
	display_name="Pragmatist (Dewey)",
	version="1",
	verdict_type=PragmatistMoralValue,
	premise_type=PragmatistPremises,
	bindings=(
		PremiseBinding(
			PRAGMATIST_PROBLEMATIC_SITUATION,
			"problematic_situation",
			"A genuine doubt, obstacle, or indeterminate situation.",
		),
		PremiseBinding(
			PRAGMATIST_INQUIRY_CONDUCTED,
			"inquiry_conducted",
			"Deliberation, investigation, or experiment rather than habit.",
		),
		PremiseBinding(
			PRAGMATIST_FALLIBLY_HELD,
			"fallibly_held",
			"The judgment is provisional and open to revision.",
		),
		PremiseBinding(
			PRAGMATIST_FORECLOSES_FUTURE_INQUIRY,
			"forecloses_future_inquiry",
			"The action blocks future review, revision, or growth.",
		),
		PremiseBinding(
			PRAGMATIST_DEMAND_CONFLICT,
			"demand_conflict",
			"Conflicting demands of affected parties bear on the action.",
		),
		PremiseBinding(
			PRAGMATIST_INCLUSIVE_RESOLUTION,
			"inclusive_resolution",
			"The action accommodates the conflicting demands as far as it can.",
		),
		PremiseBinding(
			PRAGMATIST_CONSEQUENCES_TESTED,
			"consequences_tested",
			"Anticipated consequences were observed or tested.",
		),
	),
)


class PragmatistEngine(MoralEngine[PragmatistPremises, PragmatistMoralValue]):
	"""Apply the implemented Deweyan inquiry assessment.

	The rule checks the conditions in the order in which a pragmatist failure
	defeats the claim to warranted inquiry. It does not weigh consequences,
	compare the magnitude of demands, or decide whether the act is morally
	right.
	"""

	contract = PRAGMATIST_CONTRACT

	def evaluate_case(self, action: str, premises: PragmatistPremises) -> PragmatistMoralValue:
		"""Assess the practice described by the typed premises.

		The action text is deliberately unread. The premises record the case
		author's description of the inquiry, not the engine's own investigation.
		"""
		# Without a problem there is no inquiry to assess. NO_PROBLEM is a
		# neutral non-applicability verdict, not a moral endorsement.
		if not premises.problematic_situation:
			return PragmatistMoralValue.NO_PROBLEM

		# Habit without inquiry is the first pragmatist failure: the agent has
		# not struggled with doubt at all (Peirce, p. 16; Dewey and Tufts,
		# Ethics, pp. 8-10).
		if not premises.inquiry_conducted:
			return PragmatistMoralValue.UNREFLECTIVE_HABIT

		# Inquiry that is not held fallibly is dogmatic. This is Peirce's
		# authority and a priori fixation and James's "dogmatically made up in
		# advance" (James, p. 184; Peirce, pp. 15-16).
		if not premises.fallibly_held:
			return PragmatistMoralValue.DOGMATIC_FIXATION

		# An action that forecloses future inquiry is a failure even if it
		# resolves the immediate problem; Dewey's growth requires revisability
		# (Human Nature and Conduct, p. 56; Dewey and Tufts, Ethics, p. 10).
		if premises.forecloses_future_inquiry:
			return PragmatistMoralValue.INQUIRY_FORECLOSED

		# James's pluralism: conflicting demands that are not inclusively
		# resolved are reported as unresolved, not summed into a balance.
		if premises.demand_conflict and not premises.inclusive_resolution:
			return PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED

		# Inquiry that is still open, with consequences not yet testable, is
		# incomplete rather than warranted. This is the honest verdict for a
		# pilot program or an ongoing experiment (Dewey, p. 56).
		if not premises.consequences_tested:
			return PragmatistMoralValue.INQUIRY_INCOMPLETE

		return PragmatistMoralValue.WARRANTED_EXPERIMENT


__all__ = [
	"PRAGMATIST_CONSEQUENCES_TESTED",
	"PRAGMATIST_CONTRACT",
	"PRAGMATIST_DEMAND_CONFLICT",
	"PRAGMATIST_FALLIBLY_HELD",
	"PRAGMATIST_FORECLOSES_FUTURE_INQUIRY",
	"PRAGMATIST_INCLUSIVE_RESOLUTION",
	"PRAGMATIST_INQUIRY_CONDUCTED",
	"PRAGMATIST_PREMISE_DEFINITIONS",
	"PRAGMATIST_PROBLEMATIC_SITUATION",
	"PragmatistEngine",
	"PragmatistMoralValue",
	"PragmatistPremises",
]
