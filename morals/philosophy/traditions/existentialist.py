# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Existentialist engine: a situated-freedom reading of Beauvoir and Sartre.

The evaluand is the agent's mode of existence in a situation, not an isolated
act. The engine reports the mode the case expresses and projects one freedom
judgment for comparison. It does not return a conventional act-permission
verdict.

Three strands stay separate:

* Beauvoir's ethics of ambiguity supplies the normative core: freedom is the
  primary value, evil resides in the denial of freedom (mine and others), and
  we are responsible for the conditions of freedom.
* Sartre's bad faith is diagnostic: it is the exclusive affirmation of
  facticity or transcendence, or a motivated oscillation between them. The
  engine infers a bad-faith pattern from a claim of no choice under low or
  moderate constraint, or from a role-identification or serious mode that does
  not own the agent's freedom. It does not equate bad faith with a grade for
  the act, and it does not claim a stable authentic/inauthentic criterion.
* Kierkegaard's existence-spheres are declared public vocabulary, not a gate
  on this engine. The second pass let ``sphere`` and
  ``public_account_available`` make a complete Sartrean case undetermined.
  That was a category mistake: a Kierkegaardian report cannot decide a
  Beauvoir/Sartre freedom judgment. The third-pass contract does not bind
  either premise. ``ExistenceSphere`` and the two definitions remain public
  vocabulary for applications that also report a Kierkegaardian strand, but
  the engine does not read them.

**Every mode is verdict-relevant.** The second pass used only
``ROLE_IDENTIFICATION`` and ``SERIOUS`` in the rule; the nihilist, adventurer,
passionate, and critical figures were inert reports. The corrected rule gives
each figure a role:

* ``ROLE_IDENTIFICATION`` and ``SERIOUS`` are bad-faith markers when the agent
  does not own the freedom the mode leaves.
* ``NIHILIST`` supports a denial of freedom when the agent does not affirm
  their own freedom; the refusal of value is not a neutral report.
* ``ADVENTURER`` and ``PASSIONATE`` can affirm their own freedom, but without
  an affirmation of others' freedom their project is reported as ambiguous
  rather than as a clean affirmation. The adventurer treats freedom as
  caprice; the passionate figure can will an end absolutely.
* ``CRITICAL`` assumes freedom and ambiguity and can affirm freedom even when
  the action has no direct effect on others.

The verdicts are ``FREEDOM_AFFIRMED``, ``FREEDOM_DENIED``, ``AMBIGUOUS``, and
``UNDETERMINED``. The GOOD/BAD/NEUTRAL mapping in ``to_core`` is a comparison
device, not Sartre's ethics. The engine cannot measure freedom, introspect the
agent's motives, or assess a religious relation.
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


class ModeReported(MoralEnumBase):
	"""The mode of existence the case expresses; a report, not a moral grade."""

	ROLE_IDENTIFICATION = auto()
	SERIOUS = auto()
	NIHILIST = auto()
	ADVENTURER = auto()
	PASSIONATE = auto()
	CRITICAL = auto()
	UNKNOWN = auto()


class FacticityConstraint(MoralEnumBase):
	"""How much the situation limits the agent's options."""

	LOW = auto()
	MODERATE = auto()
	HIGH = auto()
	UNKNOWN = auto()


class OthersFreedom(MoralEnumBase):
	"""The action's effect on others' conditions of freedom."""

	AFFIRMS = auto()
	DENIES = auto()
	NOT_AFFECTED = auto()
	UNKNOWN = auto()


class ExistenceSphere(MoralEnumBase):
	"""The Kierkegaardian sphere the case reports; reported, never ranked.

	Retained public vocabulary. The corrected Beauvoir/Sartre contract does not
	bind this premise.
	"""

	AESTHETIC = auto()
	ETHICAL = auto()
	RELIGIOUS = auto()
	UNKNOWN = auto()


class ExistentialistMoralValue(PhilosophicalMoralValue):
	"""What the implemented situated-freedom reading can project."""

	FREEDOM_AFFIRMED = auto()
	FREEDOM_DENIED = auto()
	AMBIGUOUS = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the freedom judgment onto the shared comparison scale.

		The mapping is a comparison device. It does not claim that Sartre or
		Beauvoir endorses a GOOD/BAD calculus, and it does not turn a mode of
		existence into an act-permission verdict.
		"""
		if self is ExistentialistMoralValue.FREEDOM_AFFIRMED:
			return MoralValue.GOOD
		if self is ExistentialistMoralValue.FREEDOM_DENIED:
			return MoralValue.BAD
		if self is ExistentialistMoralValue.AMBIGUOUS:
			return MoralValue.NEUTRAL
		if self is ExistentialistMoralValue.UNDETERMINED:
			return MoralValue.NEUTRAL
		raise ValueError(f"Unknown Existentialist value: {self}")

	def moral_quality(self) -> str:
		"""State what the implemented rule concluded, in one sentence."""
		if self is ExistentialistMoralValue.FREEDOM_AFFIRMED:
			return (
				"The mode affirms the agent's freedom and others' freedom, or the "
				"critical figure owns a limited project without denying either, "
				"while acknowledging the situation's ambiguity"
			)
		if self is ExistentialistMoralValue.FREEDOM_DENIED:
			return (
				"The mode denies a freedom that is actually the agent's or another's; "
				"under low or moderate constraint this is the pattern Sartre calls "
				"bad faith"
			)
		if self is ExistentialistMoralValue.AMBIGUOUS:
			return (
				"The situation is genuinely constrained, the agent refuses ambiguity, "
				"or a self-regarding mode does not affirm others' freedom; the "
				"tradition's judgment is not a clean endorsement or condemnation"
			)
		if self is ExistentialistMoralValue.UNDETERMINED:
			return (
				"The supplied premises do not settle the freedom judgment; the engine "
				"does not infer bad faith from a mode report alone"
			)
		raise ValueError(f"Unknown Existentialist value: {self}")


EXISTENTIALIST_MODE_REPORTED = PremiseDefinition(
	key="existentialist.mode_reported",
	title="Mode of existence reported",
	description="The mode of existence the case expresses, as the case author reports it.",
	semantics=(
		"ROLE_IDENTIFICATION means the agent treats a social role as the whole "
		"self; SERIOUS means the agent submits to ready-made values and external "
		"authority. Both are bad-faith markers only when the agent does not affirm "
		"their own freedom and the constraint is not high. NIHILIST names the "
		"refusal of value; when the agent does not affirm their own freedom, the "
		"mode supports a denial under low or moderate constraint. ADVENTURER "
		"treats freedom as caprice and PASSIONATE wills an absolute end; either "
		"can affirm its own freedom, but without affirming others' freedom the "
		"project is ambiguous rather than a clean affirmation. CRITICAL names the "
		"figure who assumes freedom and ambiguity and can affirm freedom even "
		"without a direct effect on others. These are reports, not grades. The "
		"engine does not infer bad faith from a role or a way of life alone."
	),
	semantics_id="existentialist.mode_reported.v2",
	owner="existentialist",
	value_type=EnumType(ModeReported),
	domain_note=(
		"ROLE_IDENTIFICATION, SERIOUS, NIHILIST, ADVENTURER, PASSIONATE, CRITICAL, or UNKNOWN."
	),
	version="2",
)


EXISTENTIALIST_FACTICITY_CONSTRAINT = PremiseDefinition(
	key="existentialist.facticity_constraint",
	title="Facticity constraint",
	description=(
		"How much the situation limits the agent's options through coercion, "
		"deprivation, or oppression."
	),
	semantics=(
		"LOW, MODERATE, or HIGH constraint. HIGH mitigates the agent's culpability "
		"but does not erase agency; Beauvoir says submission under exploitation, "
		"enslavement, or terror is not bad faith. The fact of constraint is "
		"recorded separately from the agent's claim that no choice was possible."
	),
	semantics_id="existentialist.facticity_constraint.v1",
	owner="existentialist",
	value_type=EnumType(FacticityConstraint),
	domain_note="LOW, MODERATE, HIGH, or UNKNOWN.",
)


EXISTENTIALIST_CLAIMS_NO_CHOICE = PremiseDefinition(
	key="existentialist.claims_no_choice",
	title="Claims no choice",
	description="Whether the agent claims the situation left no choice.",
	semantics=(
		"True when the agent says the situation erased their agency. This is the "
		"bad-faith excuse Sartre diagnoses, not the fact of constraint; the fact "
		"is recorded separately. The engine treats the claim as a diagnostic "
		"marker only when constraint is not HIGH."
	),
	semantics_id="existentialist.claims_no_choice.v1",
	owner="existentialist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


EXISTENTIALIST_AFFIRMS_OWN_FREEDOM = PremiseDefinition(
	key="existentialist.affirms_own_freedom",
	title="Affirms own freedom",
	description="Whether the action or project is owned as the agent's own.",
	semantics=(
		"True when the agent assumes the action as their project rather than "
		"attributing it wholly to role, nature, or external authority. It is a "
		"supplied judgment about the mode of existence, not a measure of inner "
		"sincerity."
	),
	semantics_id="existentialist.affirms_own_freedom.v1",
	owner="existentialist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM = PremiseDefinition(
	key="existentialist.affects_others_freedom",
	title="Effect on others' freedom",
	description="The action's effect on others' conditions of freedom.",
	semantics=(
		"AFFIRMS supports others' material and political conditions of freedom; "
		"DENIES blocks them; NOT_AFFECTED means no direct effect is claimed; "
		"UNKNOWN means the effect cannot be assessed. It is not a sum of "
		"preferences, and the engine does not aggregate it with the agent's own "
		"freedom."
	),
	semantics_id="existentialist.affects_others_freedom.v1",
	owner="existentialist",
	value_type=EnumType(OthersFreedom),
	domain_note="AFFIRMS, DENIES, NOT_AFFECTED, or UNKNOWN.",
)


EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED = PremiseDefinition(
	key="existentialist.ambiguity_acknowledged",
	title="Ambiguity acknowledged",
	description="Whether the agent acknowledges the situation's ambiguity.",
	semantics=(
		"True when the agent acts without pretending that the situation is "
		"unambiguous, that freedom is unlimited, or that failure is avoidable. "
		"Beauvoir's ethics requires assuming ambiguity; a refusal to acknowledge "
		"it prevents a clean affirmation."
	),
	semantics_id="existentialist.ambiguity_acknowledged.v1",
	owner="existentialist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE = PremiseDefinition(
	key="existentialist.public_account_available",
	title="Public account available",
	description="Whether the action can be justified in public, shareable terms.",
	semantics=(
		"Retained public vocabulary for a Kierkegaardian report: whether the act "
		"can be explained in terms others can assess. Kierkegaard's tragic hero "
		"can explain himself; Abraham cannot. The second pass used this premise to "
		"make a religious mode without a public account undetermined. That gate "
		"belongs to a Kierkegaardian report, not to a Beauvoir/Sartre freedom "
		"judgment, so the corrected contract does not bind it. The engine does not "
		"rank the religious sphere."
	),
	semantics_id="existentialist.public_account_available.v2",
	owner="existentialist",
	value_type=BooleanType(),
	domain_note="True or false. Not bound by the current contract.",
	version="2",
)


EXISTENTIALIST_SPHERE = PremiseDefinition(
	key="existentialist.sphere",
	title="Existence-sphere",
	description="The existence-sphere the case reports.",
	semantics=(
		"AESTHETIC, ETHICAL, or RELIGIOUS, following Kierkegaard's spheres. The "
		"sphere is reported, never ranked: the engine does not treat the ethical "
		"as higher than the aesthetic or the religious as higher than the ethical. "
		"The second pass used the sphere as a gate on a Beauvoir/Sartre engine, "
		"which made a complete Sartrean case with an unknown sphere undetermined. "
		"The corrected contract does not bind it; a Kierkegaardian report does not "
		"decide a freedom judgment."
	),
	semantics_id="existentialist.sphere.v2",
	owner="existentialist",
	value_type=EnumType(ExistenceSphere),
	domain_note="AESTHETIC, ETHICAL, RELIGIOUS, or UNKNOWN. Not bound by the current contract.",
	version="2",
)


EXISTENTIALIST_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	EXISTENTIALIST_MODE_REPORTED,
	EXISTENTIALIST_FACTICITY_CONSTRAINT,
	EXISTENTIALIST_CLAIMS_NO_CHOICE,
	EXISTENTIALIST_AFFIRMS_OWN_FREEDOM,
	EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM,
	EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED,
	EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE,
	EXISTENTIALIST_SPHERE,
)


@dataclass(frozen=True, slots=True)
class ExistentialistPremises:
	"""The typed premise view this engine reads, in binding order."""

	mode_reported: ModeReported
	facticity_constraint: FacticityConstraint
	claims_no_choice: bool
	affirms_own_freedom: bool
	affects_others_freedom: OthersFreedom
	ambiguity_acknowledged: bool


EXISTENTIALIST_CONTRACT = EngineContract(
	engine_id="existentialist",
	display_name="Existentialist (Beauvoir/Sartre)",
	version="2",
	verdict_type=ExistentialistMoralValue,
	premise_type=ExistentialistPremises,
	evaluand="the agent's mode of existence in a situation",
	question=(
		"Does the mode of existence affirm the agent's freedom and others' "
		"freedom under the situation's constraints and ambiguity?"
	),
	interpretation_id="existentialist.beauvoir-sartre-situated-freedom.v2",
	maturity="preview",
	public_sources=(
		(
			"Jack Reynolds and Pierre-Jean Renaudie, 'Jean-Paul Sartre', Stanford "
			"Encyclopedia of Philosophy (rev. 2026)"
		),
		(
			"Debra Bergoffen and Megan Burke, 'Simone de Beauvoir', Stanford "
			"Encyclopedia of Philosophy (rev. 2023)"
		),
		(
			"Mark A. Wrathall and Wanda von Knobelsdorff, 'A Perpetually "
			"Disintegrating Synthesis: Sartre on Bad Faith, Good Faith, and the "
			"Projects of Selfhood', European Journal of Philosophy (2026)"
		),
		("Susan M. Bredlau, 'Simone de Beauvoir's Apprenticeship of Freedom' (2011)"),
	),
	bindings=(
		PremiseBinding(
			EXISTENTIALIST_MODE_REPORTED,
			"mode_reported",
			"The mode of existence the case expresses.",
		),
		PremiseBinding(
			EXISTENTIALIST_FACTICITY_CONSTRAINT,
			"facticity_constraint",
			"How much the situation limits the agent's options.",
		),
		PremiseBinding(
			EXISTENTIALIST_CLAIMS_NO_CHOICE,
			"claims_no_choice",
			"Whether the agent claims the situation left no choice.",
		),
		PremiseBinding(
			EXISTENTIALIST_AFFIRMS_OWN_FREEDOM,
			"affirms_own_freedom",
			"Whether the action is owned as the agent's own project.",
		),
		PremiseBinding(
			EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM,
			"affects_others_freedom",
			"The action's effect on others' conditions of freedom.",
		),
		PremiseBinding(
			EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED,
			"ambiguity_acknowledged",
			"Whether the agent acknowledges the situation's ambiguity.",
		),
	),
)

_CONSIDERED_PREMISES: tuple[str, ...] = (
	EXISTENTIALIST_MODE_REPORTED.key,
	EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
	EXISTENTIALIST_CLAIMS_NO_CHOICE.key,
	EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
	EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
	EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
)

_CORE_SOURCES: tuple[str, ...] = (
	(
		"Jack Reynolds and Pierre-Jean Renaudie, 'Jean-Paul Sartre', Stanford "
		"Encyclopedia of Philosophy (rev. 2026)"
	),
	(
		"Debra Bergoffen and Megan Burke, 'Simone de Beauvoir', Stanford "
		"Encyclopedia of Philosophy (rev. 2023)"
	),
)

_BAD_FAITH_SOURCES: tuple[str, ...] = (
	(
		"Jack Reynolds and Pierre-Jean Renaudie, 'Jean-Paul Sartre', Stanford "
		"Encyclopedia of Philosophy (rev. 2026)"
	),
	(
		"Mark A. Wrathall and Wanda von Knobelsdorff, 'A Perpetually "
		"Disintegrating Synthesis: Sartre on Bad Faith, Good Faith, and the "
		"Projects of Selfhood', European Journal of Philosophy (2026)"
	),
)


class ExistentialistEngine(MoralEngine[ExistentialistPremises, ExistentialistMoralValue]):
	"""Apply the implemented situated-freedom reading of Beauvoir and Sartre.

	The rule reports a mode of existence and projects one freedom judgment. It
	does not read the action text, measure freedom, score a life, or gate a
	Sartrean case on a Kierkegaardian sphere.
	"""

	contract = EXISTENTIALIST_CONTRACT

	def assess_case(self, action: str, premises: ExistentialistPremises) -> EngineAssessment:
		"""Return the freedom judgment for one mode of existence in a situation."""
		mode = premises.mode_reported
		constraint = premises.facticity_constraint
		claims_no_choice = premises.claims_no_choice
		affirms_own_freedom = premises.affirms_own_freedom
		affects_others = premises.affects_others_freedom
		ambiguity_acknowledged = premises.ambiguity_acknowledged

		# The report must be complete enough to say which mode and situation the
		# engine is judging. An unknown report is not a neutral report.
		if mode is ModeReported.UNKNOWN:
			return self._assessment(
				verdict=ExistentialistMoralValue.UNDETERMINED,
				branch_id="unknown_mode_reported",
				explanation=(
					"The case does not report which mode of existence it expresses. "
					"The engine does not treat an unknown mode as a neutral mode."
				),
				decisive_premises=(EXISTENTIALIST_MODE_REPORTED.key,),
				sources=_CORE_SOURCES,
				limitations=("The mode is a supplied report; the engine cannot infer it.",),
			)
		if constraint is FacticityConstraint.UNKNOWN:
			return self._assessment(
				verdict=ExistentialistMoralValue.UNDETERMINED,
				branch_id="unknown_facticity_constraint",
				explanation=(
					"The case does not report how much the situation limits the "
					"agent's options. High constraint changes a denial or a bad-faith "
					"claim into an ambiguous judgment, so the engine cannot decide "
					"without it."
				),
				decisive_premises=(EXISTENTIALIST_FACTICITY_CONSTRAINT.key,),
				sources=_CORE_SOURCES,
				limitations=("Constraint is an ordinal supplied judgment, not a measurement.",),
			)
		if affects_others is OthersFreedom.UNKNOWN:
			return self._assessment(
				verdict=ExistentialistMoralValue.UNDETERMINED,
				branch_id="unknown_effect_on_others",
				explanation=(
					"The case does not report the action's effect on others' "
					"conditions of freedom. Beauvoir's core judgment cannot be made "
					"without it."
				),
				decisive_premises=(EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,),
				sources=_CORE_SOURCES,
				limitations=("The effect is a supplied judgment about conditions of freedom.",),
			)

		# Beauvoir's normative core: evil is the denial of freedom, mine and
		# others'. High constraint mitigates the agent's culpability, but the
		# denial is still real, so the judgment is ambiguous rather than clean.
		if affects_others is OthersFreedom.DENIES:
			if constraint is FacticityConstraint.HIGH:
				return self._assessment(
					verdict=ExistentialistMoralValue.AMBIGUOUS,
					branch_id="denial_under_high_constraint",
					explanation=(
						f"The mode is {mode.name}, and the action denies others' "
						"conditions of freedom. The facticity constraint is HIGH, so "
						"Beauvoir's mitigation keeps the denial from being a clean "
						"condemnation, but it does not make the denial neutral."
					),
					decisive_premises=(
						EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
						EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
					),
					sources=_CORE_SOURCES,
					limitations=(
						"High constraint mitigates culpability; it does not erase the denial.",
					),
				)
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_DENIED,
				branch_id="denial_of_others_freedom",
				explanation=(
					f"The mode is {mode.name}, and the action is assessed to deny "
					"others' conditions of freedom under a "
					f"{constraint.name} constraint. Beauvoir's core judgment is that "
					"the denial of freedom is the central evil."
				),
				decisive_premises=(EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,),
				sources=_CORE_SOURCES,
				limitations=("The effect on others' freedom is a supplied judgment.",),
			)

		# Sartre's diagnostic: claiming no choice where choice remains is bad
		# faith. Beauvoir says submission under exploitation, enslavement, or
		# terror is not bad faith, so HIGH constraint is excluded here.
		if claims_no_choice and constraint is not FacticityConstraint.HIGH:
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_DENIED,
				branch_id="claims_no_choice_under_available_choice",
				explanation=(
					f"The agent claims the situation left no choice while the "
					f"constraint is {constraint.name}. This is the bad-faith excuse "
					"Sartre diagnoses: the claim denies a freedom the agent still has."
				),
				decisive_premises=(
					EXISTENTIALIST_CLAIMS_NO_CHOICE.key,
					EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
				),
				sources=_BAD_FAITH_SOURCES,
				limitations=(
					"The premise records the agent's claim, not the agent's inner "
					"state; the inference is defeasible.",
				),
			)

		# The nihilist refuses value. When the agent does not affirm their own
		# freedom, that refusal is a denial of freedom rather than a neutral
		# report. High constraint mitigates it to ambiguity.
		if mode is ModeReported.NIHILIST and not affirms_own_freedom:
			if constraint is FacticityConstraint.HIGH:
				return self._assessment(
					verdict=ExistentialistMoralValue.AMBIGUOUS,
					branch_id="nihilist_under_high_constraint",
					explanation=(
						"The mode is NIHILIST and the agent does not affirm their own "
						"freedom. The high constraint mitigates the refusal, so the "
						"judgment is ambiguous rather than a clean denial."
					),
					decisive_premises=(
						EXISTENTIALIST_MODE_REPORTED.key,
						EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
						EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
					),
					sources=_CORE_SOURCES,
					limitations=("The nihilist figure is a supplied mode report.",),
				)
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_DENIED,
				branch_id="nihilist_refuses_freedom",
				explanation=(
					"The mode is NIHILIST and the agent does not affirm their own "
					f"freedom under a {constraint.name} constraint. The refusal of "
					"value is a denial of freedom, not a neutral report."
				),
				decisive_premises=(
					EXISTENTIALIST_MODE_REPORTED.key,
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
				),
				sources=_CORE_SOURCES,
				limitations=("The nihilist figure is a supplied mode report.",),
			)

		# Role identification and the serious mode treat facticity as the whole
		# self or submit to ready-made values. They are bad-faith markers only
		# when the agent does not own the freedom the mode leaves, and only when
		# the constraint is not already high enough to mitigate the judgment.
		if mode is ModeReported.ROLE_IDENTIFICATION or mode is ModeReported.SERIOUS:
			if not affirms_own_freedom and constraint is not FacticityConstraint.HIGH:
				return self._assessment(
					verdict=ExistentialistMoralValue.FREEDOM_DENIED,
					branch_id="role_or_serious_mode_without_owned_freedom",
					explanation=(
						f"The mode is {mode.name}, the agent does not affirm their own "
						f"freedom, and the constraint is {constraint.name}. The mode "
						"treats facticity or ready-made values as the whole self, so "
						"it denies a freedom the agent still has."
					),
					decisive_premises=(
						EXISTENTIALIST_MODE_REPORTED.key,
						EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
					),
					sources=_BAD_FAITH_SOURCES,
					limitations=(
						"A role or serious mode is not bad faith by itself; the "
						"non-affirmation is required.",
					),
				)

		# The critical figure assumes freedom and ambiguity and can affirm
		# freedom even when the action has no direct effect on others.
		if mode is ModeReported.CRITICAL and affirms_own_freedom and ambiguity_acknowledged:
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_AFFIRMED,
				branch_id="critical_mode_affirms_freedom",
				explanation=(
					"The mode is CRITICAL, the agent affirms their own freedom, and "
					"the situation's ambiguity is acknowledged. The critical figure "
					"assumes freedom without requiring a direct effect on others."
				),
				decisive_premises=(
					EXISTENTIALIST_MODE_REPORTED.key,
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
					EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
				),
				sources=_CORE_SOURCES,
				limitations=(
					"The critical mode is a supplied report, not a measure of character.",
				),
			)

		# The adventurer treats freedom as caprice and the passionate figure
		# wills an absolute end. Either can affirm its own freedom, but without
		# affirming others' freedom the project is not a clean affirmation.
		if (
			(mode is ModeReported.ADVENTURER or mode is ModeReported.PASSIONATE)
			and affirms_own_freedom
			and ambiguity_acknowledged
		):
			if affects_others is OthersFreedom.AFFIRMS:
				return self._assessment(
					verdict=ExistentialistMoralValue.FREEDOM_AFFIRMED,
					branch_id="self_regarding_mode_affirms_others",
					explanation=(
						f"The mode is {mode.name}, the agent affirms their own "
						"freedom, the action affirms others' conditions of freedom, "
						"and the situation's ambiguity is acknowledged. The figure's "
						"self-regard is joined to an affirmation of others."
					),
					decisive_premises=(
						EXISTENTIALIST_MODE_REPORTED.key,
						EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
						EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
						EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
					),
					sources=_CORE_SOURCES,
					limitations=(
						"The affirmation is a supplied judgment about the mode, not a "
						"measure of authenticity.",
					),
				)
			return self._assessment(
				verdict=ExistentialistMoralValue.AMBIGUOUS,
				branch_id="self_regarding_mode_without_affirming_others",
				explanation=(
					f"The mode is {mode.name}, the agent affirms their own freedom, "
					"and the situation's ambiguity is acknowledged, but the action "
					f"is assessed as {affects_others.name} for others' freedom. The "
					"figure's freedom remains self-regarding or capricious, so the "
					"judgment is ambiguous rather than a clean affirmation."
				),
				decisive_premises=(
					EXISTENTIALIST_MODE_REPORTED.key,
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
					EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
				),
				sources=_CORE_SOURCES,
				limitations=(
					"The engine does not infer bad faith from the mode alone; the "
					"self-regarding project is reported as ambiguous.",
				),
			)

		# Freedom is affirmed, others' freedom is affirmed or unaffected, and
		# the situation's ambiguity is acknowledged: a clean affirmation.
		if (
			affirms_own_freedom
			and affects_others in (OthersFreedom.AFFIRMS, OthersFreedom.NOT_AFFECTED)
			and ambiguity_acknowledged
		):
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_AFFIRMED,
				branch_id="owned_project_affirms_freedom",
				explanation=(
					f"The mode is {mode.name}, the agent affirms their own freedom, "
					f"the action is assessed as {affects_others.name} for others' "
					"freedom, and the situation's ambiguity is acknowledged."
				),
				decisive_premises=(
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
					EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
				),
				sources=_CORE_SOURCES,
				limitations=(
					"The affirmation is a comparison projection, not a claim of "
					"stable authenticity.",
				),
			)

		# An affirmation that refuses ambiguity is not a clean affirmation.
		if affirms_own_freedom and not ambiguity_acknowledged:
			return self._assessment(
				verdict=ExistentialistMoralValue.AMBIGUOUS,
				branch_id="affirmation_refuses_ambiguity",
				explanation=(
					f"The mode is {mode.name} and the agent affirms their own "
					"freedom, but the situation's ambiguity is not acknowledged. "
					"Beauvoir's ethics requires assuming ambiguity, so the "
					"affirmation is not clean."
				),
				decisive_premises=(
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
					EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED.key,
				),
				sources=_CORE_SOURCES,
				limitations=("Ambiguity is a supplied Boolean proxy for Beauvoir's lucidity.",),
			)

		# Genuine constraint without a denial of others' freedom leaves the
		# judgment ambiguous; it is not evidence of bad faith by itself.
		if constraint is FacticityConstraint.HIGH:
			return self._assessment(
				verdict=ExistentialistMoralValue.AMBIGUOUS,
				branch_id="high_constraint_without_denial",
				explanation=(
					"The facticity constraint is HIGH and the premises report no "
					"denial of others' freedom, no bad-faith claim, and no owned "
					"affirmation. The situation's constraint leaves the judgment "
					"ambiguous rather than clean."
				),
				decisive_premises=(EXISTENTIALIST_FACTICITY_CONSTRAINT.key,),
				sources=_CORE_SOURCES,
				limitations=("High constraint mitigates; it does not erase agency.",),
			)

		# The premises report neither a denial nor an affirmation. The engine
		# does not infer bad faith from an absence of commitment alone.
		return self._assessment(
			verdict=ExistentialistMoralValue.UNDETERMINED,
			branch_id="no_established_freedom_judgment",
			explanation=(
				f"The mode is {mode.name}, the constraint is {constraint.name}, and "
				"the premises report neither an affirmation nor a denial of freedom. "
				"The engine does not infer bad faith from an absence of commitment "
				"alone."
			),
			decisive_premises=(
				EXISTENTIALIST_MODE_REPORTED.key,
				EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
				EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
			),
			sources=_CORE_SOURCES,
			limitations=("An absence of reported commitment is not a moral finding.",),
		)

	def _assessment(
		self,
		*,
		verdict: ExistentialistMoralValue,
		branch_id: str,
		explanation: str,
		decisive_premises: tuple[str, ...],
		sources: tuple[str, ...],
		limitations: tuple[str, ...],
	) -> EngineAssessment:
		"""Return one assessment with the engine's shared considered premises."""
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=explanation,
			decisive_premises=decisive_premises,
			considered_premises=_CONSIDERED_PREMISES,
			sources=sources,
			limitations=limitations,
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict when a supplied subset already decides the case."""
		mode = supplied.get(EXISTENTIALIST_MODE_REPORTED.key)
		affects_others = supplied.get(EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key)
		constraint = supplied.get(EXISTENTIALIST_FACTICITY_CONSTRAINT.key)
		# The full rule checks the mode first, so a missing mode would leave the
		# case undetermined before any of the decisive branches below.
		mode_known = isinstance(mode, ModeReported) and mode is not ModeReported.UNKNOWN
		if (
			mode_known
			and affects_others is OthersFreedom.DENIES
			and isinstance(constraint, FacticityConstraint)
			and constraint is not FacticityConstraint.UNKNOWN
		):
			if constraint is FacticityConstraint.HIGH:
				return self._assessment(
					verdict=ExistentialistMoralValue.AMBIGUOUS,
					branch_id="denial_under_high_constraint_sufficient_subset",
					explanation=(
						"The supplied premises report that the action denies others' "
						"conditions of freedom under a HIGH constraint. High constraint "
						"mitigates the denial to an ambiguous judgment; the missing "
						"premises cannot make the denial clean."
					),
					decisive_premises=(
						EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
						EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
					),
					sources=_CORE_SOURCES,
					limitations=(
						"The remaining premises were not supplied and were not assessed.",
					),
				)
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_DENIED,
				branch_id="denial_of_others_freedom_sufficient_subset",
				explanation=(
					"The supplied premises report that the action denies others' "
					f"conditions of freedom under a {constraint.name} constraint. "
					"That denial is decisive; the missing premises cannot turn it "
					"into an affirmation."
				),
				decisive_premises=(
					EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM.key,
					EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
				),
				sources=_CORE_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		# The missing effect on others could itself be UNKNOWN, which would make
		# the full rule undetermined before these branches, so require it.
		other_effect_known = (
			isinstance(affects_others, OthersFreedom)
			and affects_others is not OthersFreedom.UNKNOWN
		)
		claims_no_choice = supplied.get(EXISTENTIALIST_CLAIMS_NO_CHOICE.key)
		if (
			claims_no_choice is True
			and other_effect_known
			and isinstance(constraint, FacticityConstraint)
			and constraint in (FacticityConstraint.LOW, FacticityConstraint.MODERATE)
		):
			return self._assessment(
				verdict=ExistentialistMoralValue.FREEDOM_DENIED,
				branch_id="claims_no_choice_sufficient_subset",
				explanation=(
					"The supplied premises report that the agent claims the situation "
					f"left no choice while the constraint is {constraint.name}. That "
					"bad-faith claim is decisive; the missing premises cannot supply a "
					"choice the agent denies."
				),
				decisive_premises=(
					EXISTENTIALIST_CLAIMS_NO_CHOICE.key,
					EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
				),
				sources=_BAD_FAITH_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		affirms = supplied.get(EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key)
		if (
			mode is ModeReported.NIHILIST
			and affirms is False
			and other_effect_known
			and isinstance(constraint, FacticityConstraint)
			and constraint is not FacticityConstraint.UNKNOWN
		):
			verdict = (
				ExistentialistMoralValue.AMBIGUOUS
				if constraint is FacticityConstraint.HIGH
				else ExistentialistMoralValue.FREEDOM_DENIED
			)
			return self._assessment(
				verdict=verdict,
				branch_id="nihilist_refuses_freedom_sufficient_subset",
				explanation=(
					"The supplied premises report a NIHILIST mode and no affirmation "
					f"of the agent's own freedom under a {constraint.name} "
					"constraint. The refusal of value denies freedom unless high "
					"constraint mitigates it to ambiguity."
				),
				decisive_premises=(
					EXISTENTIALIST_MODE_REPORTED.key,
					EXISTENTIALIST_AFFIRMS_OWN_FREEDOM.key,
					EXISTENTIALIST_FACTICITY_CONSTRAINT.key,
				),
				sources=_CORE_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		return None


__all__ = [
	"EXISTENTIALIST_AFFECTS_OTHERS_FREEDOM",
	"EXISTENTIALIST_AFFIRMS_OWN_FREEDOM",
	"EXISTENTIALIST_AMBIGUITY_ACKNOWLEDGED",
	"EXISTENTIALIST_CLAIMS_NO_CHOICE",
	"EXISTENTIALIST_CONTRACT",
	"EXISTENTIALIST_FACTICITY_CONSTRAINT",
	"EXISTENTIALIST_MODE_REPORTED",
	"EXISTENTIALIST_PREMISE_DEFINITIONS",
	"EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE",
	"EXISTENTIALIST_SPHERE",
	"ExistenceSphere",
	"ExistentialistEngine",
	"ExistentialistMoralValue",
	"ExistentialistPremises",
	"FacticityConstraint",
	"ModeReported",
	"OthersFreedom",
]
