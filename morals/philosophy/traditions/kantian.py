#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Kant's categorical imperative, read as a test of the agent's maxim.

The corrected engine implements two formulations of the categorical
imperative and keeps them distinct:

* the **Formula of Universal Law**: the maxim must be universalizable
  without a contradiction in conception (a perfect duty) or a
  contradiction in the will (an imperfect duty);
* the **Formula of Humanity**: humanity must never be treated merely as
  a means (a perfect duty), and the agent's maxim must adopt humanity's
  objective ends, its own perfection and the happiness of others (an
  imperfect duty).

A maxim that fails either formulation fails duty. The failure that is
found first determines whether the duty is perfect or imperfect. The
engine treats the two formulations as convergent in practice, not as
analytically identical; the rival readings are recorded in the research
dossier and the public research page.

A perfect-duty failure is a prohibition of the action. An imperfect-duty
failure is different: an imperfect duty is wide, it requires adopting an end
sometimes and to some extent, and it leaves the particular act or omission to
judgment. The engine therefore reports a failed contradiction-in-will test or a
failure to adopt humanity's obligatory ends as a **policy-level** finding. The
verdict member ``IMPERMISSIBLE_IMPERFECT_DUTY`` records that the maxim or
policy fails the duty while the particular act remains permitted; its
comparison projection is ``NEUTRAL``, not ``BAD``. A perfect-duty prohibition
still projects ``BAD``.

The case supplies facts about the maxim and its tests, not the verdict.
``maxim_fails_conception`` and ``maxim_fails_will`` are claims about the
universalized maxim; ``humanity_used_merely_as_means`` and
``humanity_end_adopted`` are claims about how the action and the maxim
treat rational nature. None of them is a deontic conclusion.

``CorrectedKantianEngine`` is the 0.8 implementation. The published name
``KantianEngine`` refers to the same class, so existing imports keep working
without a second rule.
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


class KantianMotive(MoralEnumBase):
	"""The incentive on which the agent acts.

	Kant distinguishes acting *from duty* from acting merely in
	*accordance with duty*. Only the former has moral worth. The enum is
	deliberately coarse: it does not represent mixed motives.
	"""

	DUTY = auto()
	INCLINATION = auto()
	SELF_INTEREST = auto()


class KantianMoralVerdict(PhilosophicalMoralValue):
	"""What the corrected maxim test can conclude about an action.

	The members combine two dimensions that the v1 engine collapsed: the
	action's deontic status (forbidden, required, or neither) and, for
	required and permitted actions, the reported motive (duty, inclination,
	or self-interest). The names compress the two dimensions, so the quality
	text says which dimension each gloss reports.

	The enum cannot carry a separate Kantian moral-worth verdict. A motive
	premise reports the incentive on which the agent acts; it does not
	establish that the agent's action has moral worth in Kant's full sense.
	The shared runner also returns one member per case, so the action status
	and the motive must travel together. ``PERMISSIBLE_FROM_DUTY`` therefore
	does not mean that Kant would call the act morally worthy; it means the
	act is neither required nor forbidden and the reported motive is duty.
	``PERMISSIBLE_FROM_INCLINATION`` also covers self-interest.
	"""

	IMPERMISSIBLE_PERFECT_DUTY = auto()
	IMPERMISSIBLE_IMPERFECT_DUTY = auto()
	OBLIGATORY_FROM_DUTY = auto()
	OBLIGATORY_WITHOUT_MORAL_WORTH = auto()
	PERMISSIBLE_FROM_DUTY = auto()
	PERMISSIBLE_FROM_INCLINATION = auto()

	def to_core(self) -> MoralValue:
		"""Map the Kantian verdict to the shared comparison scale.

		The projection reports the action's deontic status only: forbidden
		maps to BAD, required to GOOD, and neither required nor forbidden to
		NEUTRAL. The reported motive does not change the projection. A required
		act done without moral worth is still required, and a permitted act
		done from duty is still permitted. The member and its gloss carry the
		motive; the shared scale cannot carry both dimensions, and it must not
		be read as a verdict of Kantian moral worth.

		The imperfect-duty member projects NEUTRAL because an imperfect duty is
		wide: the maxim or policy fails the duty, but the particular act or
		omission may still be permitted. The member and its gloss carry the
		policy-level failure; the shared scale carries the act-level status.
		"""
		if self is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY:
			return MoralValue.BAD
		if self is KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY:
			return MoralValue.NEUTRAL
		if self is KantianMoralVerdict.OBLIGATORY_FROM_DUTY:
			return MoralValue.GOOD
		if self is KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH:
			return MoralValue.GOOD
		if self is KantianMoralVerdict.PERMISSIBLE_FROM_DUTY:
			return MoralValue.NEUTRAL
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the action status and the reported motive in Kantian terms."""
		if self is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY:
			return (
				"Forbidden by a perfect duty: the maxim cannot be conceived as universal "
				"law, or humanity is treated merely as a means"
			)
		if self is KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY:
			return (
				"The maxim or policy fails an imperfect duty: it cannot be willed as "
				"universal law, or humanity's obligatory ends are not adopted. The "
				"failure is at the level of the maxim. An imperfect duty is wide, so "
				"the particular act or omission may still be permitted; this verdict "
				"records the policy-level failure, not an act-level prohibition."
			)
		if self is KantianMoralVerdict.OBLIGATORY_FROM_DUTY:
			return (
				"Required by a perfect duty; the reported motive is duty. The projection "
				"records the required act, not a separate verdict of moral worth."
			)
		if self is KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH:
			return (
				"Required by a perfect duty; the reported motive is inclination or "
				"self-interest, so the act is legal but lacks moral worth. The projection "
				"records the required act, not the motive."
			)
		if self is KantianMoralVerdict.PERMISSIBLE_FROM_DUTY:
			return (
				"Neither required nor forbidden; the reported motive is duty. The engine "
				"records the motive, not a full verdict of moral worth."
			)
		return (
			"Neither required nor forbidden; the reported motive is inclination or "
			"self-interest, so the act is legal but lacks moral worth."
		)


MAXIM_FAILS_CONCEPTION = PremiseDefinition(
	key="kantian.maxim_fails_conception",
	title="Maxim fails contradiction in conception",
	description=(
		"The maxim of the action cannot be conceived as a universal law of nature "
		"without contradiction."
	),
	semantics=(
		"True when universalizing the maxim destroys the practice or condition the "
		"maxim depends on. Kant's lying promise is the example: universal deception "
		"would destroy the practice of promising on which the lying promise depends. "
		"This is the Formula of Universal Law test for a perfect duty. It is a fact "
		"about the universalized maxim, not a verdict about the action."
	),
	semantics_id="kantian.maxim_fails_conception.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

MAXIM_FAILS_WILL = PremiseDefinition(
	key="kantian.maxim_fails_will",
	title="Maxim fails contradiction in will",
	description=(
		"The maxim can be conceived as universal law, but a rational agent cannot "
		"will that everyone act on it."
	),
	semantics=(
		"True when the universalized maxim would deprive the agent of an end or means "
		"that, as a rational agent, it must will. Kant's example is a policy of never "
		"helping others: the agent can conceive a world of non-helpers but cannot "
		"rationally will to be without aid when in need. This is the Formula of "
		"Universal Law test for an imperfect duty. It is a fact about willing, not a "
		"verdict."
	),
	semantics_id="kantian.maxim_fails_will.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

OMISSION_FAILS_CONCEPTION = PremiseDefinition(
	key="kantian.omission_fails_conception",
	title="Omission fails contradiction in conception",
	description=(
		"The maxim of omitting the action cannot be conceived as universal law "
		"without contradiction."
	),
	semantics=(
		"True when universalizing the maxim of not performing this action is "
		"self-undermining. For example, the maxim of breaking a promise cannot be "
		"universalized, so keeping the promise is a perfect duty of commission. This "
		"makes the action obligatory, not merely permitted. It is a fact about the "
		"omission's universalized maxim, not a verdict."
	),
	semantics_id="kantian.omission_fails_conception.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

HUMANITY_USED_MERELY_AS_MEANS = PremiseDefinition(
	key="kantian.humanity_used_merely_as_means",
	title="Humanity used merely as a means",
	description=(
		"The action treats the humanity of some rational being merely as a means, "
		"not also as an end in itself."
	),
	semantics=(
		"True when the action bypasses or overrides the rational agency of someone "
		"affected, so that the person cannot share in the end of the action. Kant's "
		"examples are a lying promise and an attack on freedom or property. Using a "
		"person as a means is permitted; using a person merely as a means is not. "
		"This is the Formula of Humanity test for a perfect duty, not a verdict."
	),
	semantics_id="kantian.humanity_used_merely_as_means.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

HUMANITY_END_ADOPTED = PremiseDefinition(
	key="kantian.humanity_end_adopted",
	title="Humanity's ends adopted",
	description=(
		"The agent's maxim adopts humanity's objective ends: the agent's own "
		"perfection and the happiness of others."
	),
	semantics=(
		"True when the agent's maxim treats these ends as ends to be promoted "
		"sometimes and to some extent. False when the maxim is a policy of neglecting "
		"one's talents or refusing all aid to others. This is the Formula of Humanity "
		"test for an imperfect duty. It is a fact about the maxim's adopted ends, not "
		"a verdict, and it does not require this particular action to promote them."
	),
	semantics_id="kantian.humanity_end_adopted.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

MOTIVE = PremiseDefinition(
	key="kantian.motive",
	title="Motive",
	description="The incentive on which the agent acts.",
	semantics=(
		"DUTY when the agent acts from respect for the moral law; INCLINATION when "
		"from sympathy, affection, or another feeling; SELF_INTEREST when from "
		"prudence or advantage. Moral worth requires DUTY. The other motives can "
		"still produce an action that is legally permitted or required, but not one "
		"with moral worth."
	),
	semantics_id="kantian.motive.v1",
	owner="kantian",
	value_type=EnumType(KantianMotive),
	domain_note="DUTY, INCLINATION, or SELF_INTEREST.",
)

CORRECTED_KANTIAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	MAXIM_FAILS_CONCEPTION,
	MAXIM_FAILS_WILL,
	OMISSION_FAILS_CONCEPTION,
	HUMANITY_USED_MERELY_AS_MEANS,
	HUMANITY_END_ADOPTED,
	MOTIVE,
)


@dataclass(frozen=True, slots=True)
class KantianPremises:
	"""The maxim facts the corrected Kantian rule reads.

	The action description in the case states the maxim. These fields are
	the independently assessable tests of that maxim, not the verdict.
	"""

	maxim_fails_conception: bool
	maxim_fails_will: bool
	omission_fails_conception: bool
	humanity_used_merely_as_means: bool
	humanity_end_adopted: bool
	motive: KantianMotive


CORRECTED_KANTIAN_CONTRACT = EngineContract(
	engine_id="kantian",
	display_name="Kantian",
	version="2",
	verdict_type=KantianMoralVerdict,
	premise_type=KantianPremises,
	evaluand=(
		"an action assessed through the maxim or policy on which the agent acts; "
		"the action's deontic status and the reported motive are separate "
		"dimensions, and an imperfect-duty failure is a policy-level finding"
	),
	question=(
		"Is the agent's maxim universalizable without a contradiction in conception "
		"or in the will, and does the action treat humanity as an end and never "
		"merely as a means?"
	),
	interpretation_id="kantian.dual-formulation-practical.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Kant, Groundwork of the Metaphysics of Morals, trans. T. K. Abbott, "
		"Project Gutenberg #5682 (AA IV 397-400, 421-424, 429-430)",
		"Kant, Critique of Practical Reason, trans. T. K. Abbott, "
		"Project Gutenberg #5683 (AA V 69-72)",
		"Stanford Encyclopedia of Philosophy: 'Kant's Moral Philosophy' (2025)",
		"Hope, 'Perfect and Imperfect Duty', Kantian Review 28(1) (2022/23)",
	),
	bindings=(
		PremiseBinding(
			MAXIM_FAILS_CONCEPTION,
			"maxim_fails_conception",
			"Formula of Universal Law test for a perfect duty.",
		),
		PremiseBinding(
			MAXIM_FAILS_WILL,
			"maxim_fails_will",
			"Formula of Universal Law test for an imperfect duty.",
		),
		PremiseBinding(
			OMISSION_FAILS_CONCEPTION,
			"omission_fails_conception",
			"True when omitting the action cannot be universalized, making the action obligatory.",
		),
		PremiseBinding(
			HUMANITY_USED_MERELY_AS_MEANS,
			"humanity_used_merely_as_means",
			"Formula of Humanity test for a perfect duty.",
		),
		PremiseBinding(
			HUMANITY_END_ADOPTED,
			"humanity_end_adopted",
			"Formula of Humanity test for an imperfect duty.",
		),
		PremiseBinding(
			MOTIVE,
			"motive",
			"Whether the agent acts from duty, inclination, or self-interest.",
		),
	),
)


_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	binding.definition.key for binding in CORRECTED_KANTIAN_CONTRACT.bindings
)


def _motive_description(motive: KantianMotive) -> str:
	"""Return a motive in plain words for an explanation."""
	if motive is KantianMotive.DUTY:
		return "duty"
	if motive is KantianMotive.INCLINATION:
		return "inclination"
	return "self-interest"


def _join_reasons(reasons: list[str]) -> str:
	"""Join the failed tests of one duty level into one phrase."""
	if len(reasons) == 1:
		return reasons[0]
	return " and ".join(reasons)


class CorrectedKantianEngine(MoralEngine[KantianPremises, KantianMoralVerdict]):
	"""Apply the categorical imperative to the maxim facts of a case.

	The rule asks, in order:

	1. Does the action's maxim fail the contradiction-in-conception test, or
	   does the action treat humanity merely as a means? Then the action is
	   impermissible as a perfect-duty violation.
	2. Would omitting the action fail the contradiction-in-conception test?
	   Then the action is obligatory: a perfect duty requires it.
	3. Does the maxim fail the contradiction-in-will test, or does the maxim
	   fail to adopt humanity's obligatory ends? Then the maxim or policy
	   fails an imperfect duty. The failure is policy-level: the particular
	   act remains permitted, so the verdict projects ``NEUTRAL``.
	4. Otherwise the action is permitted. Its moral worth depends on the
	   motive.

	The order is part of the reading. A perfect duty takes priority over an
	imperfect one, and a prohibition takes priority over a requirement when
	a case supplies both. The engine does not resolve genuine duty conflicts;
	see the research page.
	"""

	contract = CORRECTED_KANTIAN_CONTRACT

	def assess_case(self, action: str, premises: KantianPremises) -> EngineAssessment:
		"""Apply the categorical imperative and explain the branch taken.

		The action text is the case narrative that states the maxim. The rule
		reads the maxim facts only, never keywords in the action text.
		"""
		perfect_failures: list[str] = []
		perfect_reasons: list[str] = []
		if premises.maxim_fails_conception:
			perfect_failures.append(MAXIM_FAILS_CONCEPTION.key)
			perfect_reasons.append(
				"the maxim cannot be conceived as universal law without contradiction"
			)
		if premises.humanity_used_merely_as_means:
			perfect_failures.append(HUMANITY_USED_MERELY_AS_MEANS.key)
			perfect_reasons.append("the action treats humanity merely as a means")
		if perfect_failures:
			return EngineAssessment(
				verdict=KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY,
				branch_id="perfect_duty_prohibition",
				explanation=(
					f"The action is forbidden by a perfect duty because "
					f"{_join_reasons(perfect_reasons)}. A perfect-duty failure is an "
					"act-level prohibition: the remaining maxim facts cannot make this "
					"act permissible."
				),
				decisive_premises=tuple(perfect_failures),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Kant, Groundwork 4:421-424, 4:429-430 (Abbott trans.)",),
				limitations=(
					"The test facts are supplied by the case author; the engine does not "
					"construct or universalize the maxim.",
					"The priority order is a modeling choice, not a theory of genuine "
					"duty conflict.",
				),
			)

		if premises.omission_fails_conception:
			motive = premises.motive
			if motive is KantianMotive.DUTY:
				motive_finding = (
					"The reported motive is duty, so the act is required and done from duty."
				)
			else:
				motive_finding = (
					f"The reported motive is {_motive_description(motive)}, so the act "
					"is required but lacks moral worth; the projection records the "
					"required act, not the motive."
				)
			return EngineAssessment(
				verdict=self._obligatory_verdict(motive),
				branch_id="perfect_duty_obligation",
				explanation=(
					"Universalizing the maxim of omitting this action is "
					f"self-undermining, so a perfect duty requires the action. "
					f"{motive_finding}"
				),
				decisive_premises=(OMISSION_FAILS_CONCEPTION.key, MOTIVE.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(
					"Kant, Groundwork 4:421-424 (Abbott trans.)",
					"Kant, Groundwork 4:397-400; Critique of Practical Reason 5:71-72 "
					"(Abbott trans.)",
				),
				limitations=(
					"The obligation is a fact about the omission's universalized maxim, "
					"supplied by the case author.",
					"The motive premise is coarse; mixed motives are not represented.",
				),
			)

		policy_failures: list[str] = []
		policy_reasons: list[str] = []
		if premises.maxim_fails_will:
			policy_failures.append(MAXIM_FAILS_WILL.key)
			policy_reasons.append(
				"the maxim can be conceived as universal law but a rational agent cannot will it"
			)
		if not premises.humanity_end_adopted:
			policy_failures.append(HUMANITY_END_ADOPTED.key)
			policy_reasons.append("the agent's maxim does not adopt humanity's obligatory ends")
		if policy_failures:
			return EngineAssessment(
				verdict=KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY,
				branch_id="policy_fails_imperfect_duty",
				explanation=(
					f"The maxim or policy fails an imperfect duty because "
					f"{_join_reasons(policy_reasons)}. An imperfect duty is wide: it "
					"requires adopting the end sometimes and to some extent, and it "
					"leaves the particular act or omission to judgment. The engine "
					"therefore records a policy-level failure, not an act-level "
					"prohibition; the particular act remains permitted and the "
					"comparison projection is NEUTRAL, not BAD."
				),
				decisive_premises=tuple(policy_failures),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Kant, Groundwork 4:421-424, 4:429-430 (Abbott trans.)",),
				limitations=(
					"The faulty maxim or policy is supplied by the case author; the "
					"engine does not derive it from the action text.",
					"An imperfect-duty verdict does not forbid this particular act or omission.",
				),
			)

		motive = premises.motive
		if motive is KantianMotive.DUTY:
			motive_finding = (
				"The reported motive is duty, and the projection still records only "
				"that the act is permitted."
			)
		else:
			motive_finding = (
				f"The reported motive is {_motive_description(motive)}; the act is "
				"legally permitted but lacks moral worth. The projection records "
				"permission, not the motive."
			)
		return EngineAssessment(
			verdict=self._permissible_verdict(motive),
			branch_id="permitted_without_duty_failure",
			explanation=(
				"No supplied perfect or imperfect duty test fails, so the action is "
				f"neither required nor forbidden. {motive_finding}"
			),
			decisive_premises=(MOTIVE.key,),
			considered_premises=_CONSIDERED_PREMISES,
			sources=(
				"Kant, Groundwork 4:397-400 (Abbott trans.)",
				"Kant, Critique of Practical Reason 5:71-72 (Abbott trans.)",
			),
			limitations=(
				"Permission is the absence of a supplied duty failure, not a proof that "
				"no duty applies.",
				"The motive premise is coarse; mixed motives are not represented.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return the perfect-duty prohibition fixed by a supplied test, if any.

		A perfect-duty failure is lexically prior in this rule: once the maxim
		cannot be conceived as universal law, or the action treats humanity
		merely as a means, no remaining maxim fact can restore permission.
		"""
		triggered: list[str] = []
		if supplied.get(MAXIM_FAILS_CONCEPTION.key) is True:
			triggered.append(MAXIM_FAILS_CONCEPTION.key)
		if supplied.get(HUMANITY_USED_MERELY_AS_MEANS.key) is True:
			triggered.append(HUMANITY_USED_MERELY_AS_MEANS.key)
		if not triggered:
			return None
		return EngineAssessment(
			verdict=KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY,
			branch_id="perfect_duty_prohibition_sufficient_subset",
			explanation=(
				"A supplied maxim fact establishes a perfect-duty failure. That "
				"failure is lexically prior in the implemented rule, so the remaining "
				"maxim facts cannot make the action permissible."
			),
			decisive_premises=tuple(triggered),
			considered_premises=tuple(triggered),
			sources=("Kant, Groundwork 4:421-424, 4:429-430 (Abbott trans.)",),
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)

	def _obligatory_verdict(self, motive: KantianMotive) -> KantianMoralVerdict:
		"""Return the verdict for an action a perfect duty requires."""
		if motive is KantianMotive.DUTY:
			return KantianMoralVerdict.OBLIGATORY_FROM_DUTY
		return KantianMoralVerdict.OBLIGATORY_WITHOUT_MORAL_WORTH

	def _permissible_verdict(self, motive: KantianMotive) -> KantianMoralVerdict:
		"""Return the verdict for an action no duty forbids or requires."""
		if motive is KantianMotive.DUTY:
			return KantianMoralVerdict.PERMISSIBLE_FROM_DUTY
		return KantianMoralVerdict.PERMISSIBLE_FROM_INCLINATION


# The published class name refers to the one canonical implementation. The
# v0.7 two-boolean rule is preserved in the immutable 0.7.0 release.
KantianEngine = CorrectedKantianEngine


__all__ = [
	"CORRECTED_KANTIAN_CONTRACT",
	"CORRECTED_KANTIAN_PREMISE_DEFINITIONS",
	"CorrectedKantianEngine",
	"HUMANITY_END_ADOPTED",
	"HUMANITY_USED_MERELY_AS_MEANS",
	"KantianEngine",
	"KantianMoralVerdict",
	"KantianMotive",
	"KantianPremises",
	"MAXIM_FAILS_CONCEPTION",
	"MAXIM_FAILS_WILL",
	"MOTIVE",
	"OMISSION_FAILS_CONCEPTION",
]
