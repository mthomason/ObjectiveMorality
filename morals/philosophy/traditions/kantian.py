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

		The imperfect-duty member projects BAD because the maxim or policy is
		impermissible; the gloss records that a particular omission may still
		be permitted. That is a maxim-level failure, not necessarily an
		act-level prohibition.
		"""
		if self is KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY:
			return MoralValue.BAD
		if self is KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY:
			return MoralValue.BAD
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
				"failure is at the level of the maxim; a particular omission may still "
				"be permitted."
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


class CorrectedKantianEngine(MoralEngine[KantianPremises, KantianMoralVerdict]):
	"""Apply the categorical imperative to the maxim facts of a case.

	The rule asks, in order:

	1. Does the action's maxim fail the contradiction-in-conception test, or
	   does the action treat humanity merely as a means? Then the action is
	   impermissible as a perfect-duty violation.
	2. Would omitting the action fail the contradiction-in-conception test?
	   Then the action is obligatory: a perfect duty requires it.
	3. Does the maxim fail the contradiction-in-will test, or does the maxim
	   fail to adopt humanity's obligatory ends? Then it is impermissible as
	   an imperfect-duty failure.
	4. Otherwise the action is permitted. Its moral worth depends on the
	   motive.

	The order is part of the reading. A perfect duty takes priority over an
	imperfect one, and a prohibition takes priority over a requirement when
	a case supplies both. The engine does not resolve genuine duty conflicts;
	see the research page.
	"""

	contract = CORRECTED_KANTIAN_CONTRACT

	def evaluate_case(self, action: str, premises: KantianPremises) -> KantianMoralVerdict:
		# The action text is the case narrative that states the maxim. The
		# rule reads the maxim facts only, never keywords in the action text.
		if premises.maxim_fails_conception or premises.humanity_used_merely_as_means:
			return KantianMoralVerdict.IMPERMISSIBLE_PERFECT_DUTY
		if premises.omission_fails_conception:
			return self._obligatory_verdict(premises.motive)
		if premises.maxim_fails_will or not premises.humanity_end_adopted:
			return KantianMoralVerdict.IMPERMISSIBLE_IMPERFECT_DUTY
		return self._permissible_verdict(premises.motive)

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
