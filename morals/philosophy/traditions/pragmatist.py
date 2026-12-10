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

The engine follows the inquiry through eight supplied premises:

* Is there a genuine problematic situation?
* Did the agent conduct inquiry rather than act from unreflective habit?
* Is the judgment held fallibly?
* Does the action foreclose future inquiry or growth?
* Does the action face a conflict of plural demands?
* Does it resolve that conflict inclusively?
* Have the consequences been observed or tested?
* Is the evidence available before acting adequate to warrant the decision?

Observed consequences and adequate available evidence are distinct. A
prospective decision can be warranted when inquiry has gathered and weighed
the evidence that is available now, even though the action's own consequences
remain unobserved; the action is then the experiment that will test the
judgment. ``INQUIRY_INCOMPLETE`` is reserved for a decision that has neither
observed consequences nor adequate evidence for acting yet.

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
from typing import Mapping, Optional

from ..contracts import (
	BooleanType,
	EngineContract,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
from ..values import JudgmentStatus, MoralValue, PhilosophicalMoralValue


class PragmatistMoralValue(PhilosophicalMoralValue):
	"""What the implemented Deweyan inquiry assessment can conclude."""

	WARRANTED_EXPERIMENT = auto()
	UNREFLECTIVE_HABIT = auto()
	DOGMATIC_FIXATION = auto()
	INQUIRY_FORECLOSED = auto()
	PLURAL_DEMANDS_UNRESOLVED = auto()
	INQUIRY_INCOMPLETE = auto()
	NO_PROBLEM = auto()

	def judgment_status(self) -> JudgmentStatus:
		"""Classify the inquiry verdict without treating every outcome as a finding.

		NO_PROBLEM is a non-application of the inquiry rule, not a moral
		endorsement. INQUIRY_INCOMPLETE reports that the evidence is not yet
		adequate, and PLURAL_DEMANDS_UNRESOLVED reports a conflict that the
		engine declines to sum.
		"""
		if self is PragmatistMoralValue.NO_PROBLEM:
			return JudgmentStatus.INAPPLICABLE
		if self is PragmatistMoralValue.INQUIRY_INCOMPLETE:
			return JudgmentStatus.INSUFFICIENT_INFORMATION
		if self is PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED:
			return JudgmentStatus.CONFLICT
		return JudgmentStatus.DETERMINATE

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
				"A fallible, warranted experimental response to a problematic situation "
				"that leaves inquiry open and inclusively resolves plural demands, with "
				"consequences tested or adequate available evidence for acting"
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
			return (
				"Inquiry is underway and fallibly held, but the consequences are not yet "
				"observed and the available evidence is not adequate to warrant acting"
			)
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
		"consequences; the case author supplies the test status. This premise "
		"records observation of the action's own results, not the adequacy of the "
		"evidence available before acting."
	),
	semantics_id="pragmatist.consequences_tested.v1",
	owner="pragmatist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


PRAGMATIST_ADEQUATE_EVIDENCE = PremiseDefinition(
	key="pragmatist.adequate_evidence",
	title="Adequate available evidence",
	description=(
		"Whether the evidence available before acting is adequate to warrant a "
		"prospective decision, even though the action's own consequences are not "
		"yet observed."
	),
	semantics=(
		"True when inquiry has gathered and weighed the evidence that is available "
		"now -- comparable cases, the best current understanding, and the results "
		"of the inquiry so far -- and that evidence is adequate to act "
		"provisionally. False when the evidence is too thin, contested, or "
		"unavailable to warrant acting yet. The premise is distinct from "
		"consequences_tested: it records the epistemic warrant for a prospective "
		"decision, not observation of this action's results. Dewey's judgment "
		"remains fallible and experimental; acting on adequate evidence is how the "
		"experiment begins."
	),
	semantics_id="pragmatist.adequate_evidence.v1",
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
	PRAGMATIST_ADEQUATE_EVIDENCE,
)

_PRAGMATIST_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in PRAGMATIST_PREMISE_DEFINITIONS
)

_PRAGMATIST_SOURCES: tuple[str, ...] = (
	"Peirce, 'The Fixation of Belief', in Chance, Love, and Logic (1923)",
	"James, 'The Moral Philosopher and the Moral Life', in The Will to Believe (1897)",
	"Dewey, Human Nature and Conduct (1922)",
	"Anderson, 'Dewey's Moral Philosophy', Stanford Encyclopedia of Philosophy, rev. 2023",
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
	adequate_evidence: bool


PRAGMATIST_CONTRACT = EngineContract(
	engine_id="pragmatist",
	display_name="Pragmatist (Dewey)",
	version="2",
	verdict_type=PragmatistMoralValue,
	premise_type=PragmatistPremises,
	evaluand="the quality of inquiry and practice behind an action",
	question=(
		"Is the action a fallible, adequately evidenced response to a problematic "
		"situation that remains open to review?"
	),
	interpretation_id="pragmatist.deweyan-inquiry.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Peirce, 'The Fixation of Belief', in Chance, Love, and Logic (1923)",
		"James, 'The Moral Philosopher and the Moral Life', in The Will to Believe (1897)",
		"Dewey, Human Nature and Conduct (1922)",
		"Anderson, 'Dewey's Moral Philosophy', Stanford Encyclopedia of Philosophy, rev. 2023",
	),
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
		PremiseBinding(
			PRAGMATIST_ADEQUATE_EVIDENCE,
			"adequate_evidence",
			"The available evidence is adequate to warrant a prospective decision.",
		),
	),
)


class PragmatistEngine(MoralEngine[PragmatistPremises, PragmatistMoralValue]):
	"""Apply the implemented Deweyan inquiry assessment.

	The rule checks the conditions in the order in which a pragmatist failure
	defeats the claim to warranted inquiry. It does not weigh consequences,
	compare the magnitude of demands, or decide whether the act is morally
	right. Observed consequences and adequate available evidence are separate
	paths to a warranted prospective decision.
	"""

	contract = PRAGMATIST_CONTRACT

	def assess_case(self, action: str, premises: PragmatistPremises) -> EngineAssessment:
		"""Assess the practice described by the typed premises.

		The action text is deliberately unread. The premises record the case
		author's description of the inquiry, not the engine's own investigation.
		"""
		# Without a problem there is no inquiry to assess. NO_PROBLEM is a
		# neutral non-applicability verdict, not a moral endorsement.
		if not premises.problematic_situation:
			return EngineAssessment(
				verdict=PragmatistMoralValue.NO_PROBLEM,
				branch_id="no_problematic_situation",
				explanation=(
					"The case supplies no genuine doubt, obstacle, or indeterminate "
					"situation. There is no inquiry for the pragmatist rule to assess; "
					"this is non-applicability, not a moral endorsement."
				),
				decisive_premises=(PRAGMATIST_PROBLEMATIC_SITUATION.key,),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
			)

		# Habit without inquiry is the first pragmatist failure: the agent has
		# not struggled with doubt at all (Peirce, p. 16; Dewey and Tufts,
		# Ethics, pp. 8-10).
		if not premises.inquiry_conducted:
			return EngineAssessment(
				verdict=PragmatistMoralValue.UNREFLECTIVE_HABIT,
				branch_id="unreflective_habit",
				explanation=(
					"The action issues from unreflective habit or impulse. The agent has "
					"not conducted inquiry into the problematic situation, so the response "
					"is not a deliberated experiment."
				),
				decisive_premises=(
					PRAGMATIST_PROBLEMATIC_SITUATION.key,
					PRAGMATIST_INQUIRY_CONDUCTED.key,
				),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
			)

		# Inquiry that is not held fallibly is dogmatic. This is Peirce's
		# authority and a priori fixation and James's "dogmatically made up in
		# advance" (James, p. 184; Peirce, pp. 15-16).
		if not premises.fallibly_held:
			return EngineAssessment(
				verdict=PragmatistMoralValue.DOGMATIC_FIXATION,
				branch_id="dogmatic_fixation",
				explanation=(
					"Inquiry was conducted, but the judgment is held dogmatically rather "
					"than as a working hypothesis open to revision. The fallibility "
					"condition of the pragmatist rule fails."
				),
				decisive_premises=(
					PRAGMATIST_INQUIRY_CONDUCTED.key,
					PRAGMATIST_FALLIBLY_HELD.key,
				),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
			)

		# An action that forecloses future inquiry is a failure even if it
		# resolves the immediate problem; Dewey's growth requires revisability
		# (Human Nature and Conduct, p. 56; Dewey and Tufts, Ethics, p. 10).
		if premises.forecloses_future_inquiry:
			return EngineAssessment(
				verdict=PragmatistMoralValue.INQUIRY_FORECLOSED,
				branch_id="forecloses_future_inquiry",
				explanation=(
					"The action prevents future inquiry, review, or growth. Dewey's "
					"growth requires revisability, so resolving the immediate problem "
					"does not make a foreclosing action a warranted experiment."
				),
				decisive_premises=(PRAGMATIST_FORECLOSES_FUTURE_INQUIRY.key,),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
			)

		# James's pluralism: conflicting demands that are not inclusively
		# resolved are reported as unresolved, not summed into a balance.
		if premises.demand_conflict and not premises.inclusive_resolution:
			return EngineAssessment(
				verdict=PragmatistMoralValue.PLURAL_DEMANDS_UNRESOLVED,
				branch_id="plural_demands_unresolved",
				explanation=(
					"The action faces a conflict among the demands of affected parties "
					"and does not accommodate them inclusively. James's pluralism reports "
					"the unresolved conflict rather than summing the demands into a "
					"balance."
				),
				decisive_premises=(
					PRAGMATIST_DEMAND_CONFLICT.key,
					PRAGMATIST_INCLUSIVE_RESOLUTION.key,
				),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
			)

		# A decision with neither observed consequences nor adequate available
		# evidence is not yet warranted. This is the honest verdict for a pilot
		# whose outcomes cannot be observed and whose evidence base is too thin.
		if not premises.consequences_tested and not premises.adequate_evidence:
			return EngineAssessment(
				verdict=PragmatistMoralValue.INQUIRY_INCOMPLETE,
				branch_id="inquiry_incomplete",
				explanation=(
					"Inquiry is underway and held fallibly, but the action's consequences "
					"are not yet observed and the evidence available before acting is not "
					"adequate to warrant the prospective decision. The inquiry remains "
					"incomplete rather than warranted or unwarranted."
				),
				decisive_premises=(
					PRAGMATIST_CONSEQUENCES_TESTED.key,
					PRAGMATIST_ADEQUATE_EVIDENCE.key,
				),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
			)

		# The action's own consequences were observed or tested. This is the
		# paradigm warranted experiment.
		if premises.consequences_tested:
			return EngineAssessment(
				verdict=PragmatistMoralValue.WARRANTED_EXPERIMENT,
				branch_id="warranted_after_consequence_testing",
				explanation=(
					"The action is a fallible response to a problematic situation that "
					"stays open to review, and its consequences were observed or tested. "
					"The judgment is warranted as an experiment and remains provisional."
				),
				decisive_premises=(PRAGMATIST_CONSEQUENCES_TESTED.key,),
				considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
				sources=_PRAGMATIST_SOURCES,
				limitations=(
					"A warranted experiment can fail badly; the verdict assesses inquiry "
					"quality, not the outcome.",
				),
			)

		# The action's own consequences are not observed, but the evidence
		# available before acting is adequate. A prospective decision can be
		# warranted as the experiment that will test it.
		return EngineAssessment(
			verdict=PragmatistMoralValue.WARRANTED_EXPERIMENT,
			branch_id="warranted_by_adequate_available_evidence",
			explanation=(
				"The action is a fallible response to a problematic situation that "
				"stays open to review. Its own consequences are not yet observed, but "
				"the evidence available before acting is adequate to warrant the "
				"prospective decision; acting is the experiment that will test it."
			),
			decisive_premises=(
				PRAGMATIST_CONSEQUENCES_TESTED.key,
				PRAGMATIST_ADEQUATE_EVIDENCE.key,
			),
			considered_premises=_PRAGMATIST_CONSIDERED_PREMISES,
			sources=_PRAGMATIST_SOURCES,
			limitations=(
				"The sufficiency of the evidence is assessor-supplied; the engine has no "
				"probability model or independent verification.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""The absence of a problem or of inquiry decides the early branches.

		Both findings are lexically prior to every later condition. The habit
		branch also needs a supplied problematic situation, because a case with
		no problem takes the earlier ``NO_PROBLEM`` branch.
		"""
		problem = supplied.get(PRAGMATIST_PROBLEMATIC_SITUATION.key)
		if problem is False:
			return EngineAssessment(
				verdict=PragmatistMoralValue.NO_PROBLEM,
				branch_id="no_problem_sufficient_subset",
				explanation=(
					"The case states that no problematic situation calls for inquiry. "
					"That finding is the first branch of the pragmatist rule; the "
					"remaining premises are not needed."
				),
				decisive_premises=(PRAGMATIST_PROBLEMATIC_SITUATION.key,),
				considered_premises=(PRAGMATIST_PROBLEMATIC_SITUATION.key,),
				sources=_PRAGMATIST_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		inquiry = supplied.get(PRAGMATIST_INQUIRY_CONDUCTED.key)
		if problem is True and inquiry is False:
			return EngineAssessment(
				verdict=PragmatistMoralValue.UNREFLECTIVE_HABIT,
				branch_id="unreflective_habit_sufficient_subset",
				explanation=(
					"The case states a genuine problematic situation and no inquiry by "
					"the agent. Habit without inquiry is the first pragmatist failure, so "
					"the finding is decisive without the remaining premises."
				),
				decisive_premises=(
					PRAGMATIST_PROBLEMATIC_SITUATION.key,
					PRAGMATIST_INQUIRY_CONDUCTED.key,
				),
				considered_premises=(
					PRAGMATIST_PROBLEMATIC_SITUATION.key,
					PRAGMATIST_INQUIRY_CONDUCTED.key,
				),
				sources=_PRAGMATIST_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		return None


__all__ = [
	"PRAGMATIST_ADEQUATE_EVIDENCE",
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
