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
* Kierkegaard's existence-spheres are reported, not ranked. The sphere is a
  premise; the engine uses it only to mark a religious mode without a public
  account as not publicly assessable.

The verdicts are ``FREEDOM_AFFIRMED``, ``FREEDOM_DENIED``, ``AMBIGUOUS``, and
``UNDETERMINED``. The GOOD/BAD/NEUTRAL mapping in ``to_core`` is a comparison
device, not Sartre's ethics. The engine cannot measure freedom, introspect the
agent's motives, or assess a religious relation that has no public account.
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
	"""The Kierkegaardian sphere the case reports; reported, never ranked."""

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
				"The mode affirms the agent's freedom and others' freedom, or owns "
				"a limited project without denying either, while acknowledging the "
				"situation's ambiguity"
			)
		if self is ExistentialistMoralValue.FREEDOM_DENIED:
			return (
				"The mode denies a freedom that is actually the agent's or another's; "
				"under low or moderate constraint this is the pattern Sartre calls "
				"bad faith"
			)
		if self is ExistentialistMoralValue.AMBIGUOUS:
			return (
				"The situation is genuinely constrained or its ambiguity is not "
				"acknowledged; the tradition's judgment is not a clean endorsement "
				"or condemnation"
			)
		if self is ExistentialistMoralValue.UNDETERMINED:
			return (
				"The supplied premises do not settle the freedom judgment; the engine "
				"does not infer bad faith from a mode report alone, and it does not "
				"publicly assess a religious mode that has no public account"
			)
		raise ValueError(f"Unknown Existentialist value: {self}")


EXISTENTIALIST_MODE_REPORTED = PremiseDefinition(
	key="existentialist.mode_reported",
	title="Mode of existence reported",
	description="The mode of existence the case expresses, as the case author reports it.",
	semantics=(
		"ROLE_IDENTIFICATION means the agent treats a social role as the whole "
		"self; SERIOUS means the agent submits to ready-made values and external "
		"authority; NIHILIST, ADVENTURER, and PASSIONATE name Beauvoir's figures "
		"of freedom misused or refused; CRITICAL means the agent owns the project "
		"and its limits. These are reports, not grades. The engine uses "
		"ROLE_IDENTIFICATION and SERIOUS as bad-faith markers only when the agent "
		"does not affirm their freedom; it does not infer bad faith from a role "
		"or a way of life alone."
	),
	semantics_id="existentialist.mode_reported.v1",
	owner="existentialist",
	value_type=EnumType(ModeReported),
	domain_note=(
		"ROLE_IDENTIFICATION, SERIOUS, NIHILIST, ADVENTURER, PASSIONATE, CRITICAL, or UNKNOWN."
	),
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
		"True when the action can be explained in terms others can assess. "
		"Kierkegaard's tragic hero can explain himself; Abraham cannot. The "
		"engine uses this premise only to mark a religious mode without a public "
		"account as not publicly assessable; it does not rank the religious "
		"sphere."
	),
	semantics_id="existentialist.public_account_available.v1",
	owner="existentialist",
	value_type=BooleanType(),
	domain_note="True or false.",
)


EXISTENTIALIST_SPHERE = PremiseDefinition(
	key="existentialist.sphere",
	title="Existence-sphere",
	description="The existence-sphere the case reports.",
	semantics=(
		"AESTHETIC, ETHICAL, or RELIGIOUS, following Kierkegaard's spheres. The "
		"sphere is reported, never ranked: the engine does not treat the ethical "
		"as higher than the aesthetic or the religious as higher than the ethical. "
		"It uses the sphere only for the religious gate, where a mode without a "
		"public account is not publicly assessable."
	),
	semantics_id="existentialist.sphere.v1",
	owner="existentialist",
	value_type=EnumType(ExistenceSphere),
	domain_note="AESTHETIC, ETHICAL, RELIGIOUS, or UNKNOWN.",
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
	public_account_available: bool
	sphere: ExistenceSphere


EXISTENTIALIST_CONTRACT = EngineContract(
	engine_id="existentialist",
	display_name="Existentialist (Beauvoir/Sartre)",
	version="1",
	verdict_type=ExistentialistMoralValue,
	premise_type=ExistentialistPremises,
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
		PremiseBinding(
			EXISTENTIALIST_PUBLIC_ACCOUNT_AVAILABLE,
			"public_account_available",
			"Whether the action can be justified in public, shareable terms.",
		),
		PremiseBinding(
			EXISTENTIALIST_SPHERE,
			"sphere",
			"The existence-sphere the case reports; never ranked.",
		),
	),
)


class ExistentialistEngine(MoralEngine[ExistentialistPremises, ExistentialistMoralValue]):
	"""Apply the implemented situated-freedom reading of Beauvoir and Sartre.

	The rule reports a mode of existence and projects one freedom judgment. It
	does not read the action text, measure freedom, or score a life.
	"""

	contract = EXISTENTIALIST_CONTRACT

	def evaluate_case(
		self, action: str, premises: ExistentialistPremises
	) -> ExistentialistMoralValue:
		"""Return the freedom judgment for one mode of existence in a situation."""
		# The report must be complete enough to say which mode and situation the
		# engine is judging. An unknown report is not a neutral report.
		if premises.mode_reported is ModeReported.UNKNOWN:
			return ExistentialistMoralValue.UNDETERMINED
		if premises.sphere is ExistenceSphere.UNKNOWN:
			return ExistentialistMoralValue.UNDETERMINED
		if premises.facticity_constraint is FacticityConstraint.UNKNOWN:
			return ExistentialistMoralValue.UNDETERMINED
		if premises.affects_others_freedom is OthersFreedom.UNKNOWN:
			return ExistentialistMoralValue.UNDETERMINED

		# Kierkegaard's religious relation is not publicly adjudicable when it
		# has no public account. The engine reports the sphere; it does not rank
		# it and does not pretend to assess faith.
		if premises.sphere is ExistenceSphere.RELIGIOUS and not premises.public_account_available:
			return ExistentialistMoralValue.UNDETERMINED

		# Beauvoir's normative core: evil is the denial of freedom, mine and
		# others'. High constraint mitigates the agent's culpability, but the
		# denial is still real, so the judgment is ambiguous rather than clean.
		if premises.affects_others_freedom is OthersFreedom.DENIES:
			if premises.facticity_constraint is FacticityConstraint.HIGH:
				return ExistentialistMoralValue.AMBIGUOUS
			return ExistentialistMoralValue.FREEDOM_DENIED

		# Sartre's diagnostic: claiming no choice where choice remains is bad
		# faith. Beauvoir says submission under exploitation, enslavement, or
		# terror is not bad faith, so HIGH constraint is excluded here.
		if (
			premises.claims_no_choice
			and premises.facticity_constraint is not FacticityConstraint.HIGH
		):
			return ExistentialistMoralValue.FREEDOM_DENIED

		# Role identification and the serious mode treat facticity as the whole
		# self or submit to ready-made values. They are bad-faith markers only
		# when the agent does not own the freedom the mode leaves, and only when
		# the constraint is not already high enough to mitigate the judgment.
		if (
			premises.mode_reported is ModeReported.ROLE_IDENTIFICATION
			or premises.mode_reported is ModeReported.SERIOUS
		):
			if (
				not premises.affirms_own_freedom
				and premises.facticity_constraint is not FacticityConstraint.HIGH
			):
				return ExistentialistMoralValue.FREEDOM_DENIED

		# Freedom is affirmed, others' freedom is affirmed or unaffected, and
		# the situation's ambiguity is acknowledged: a clean affirmation.
		if (
			premises.affirms_own_freedom
			and premises.affects_others_freedom is OthersFreedom.AFFIRMS
			and premises.ambiguity_acknowledged
		):
			return ExistentialistMoralValue.FREEDOM_AFFIRMED
		if (
			premises.affirms_own_freedom
			and premises.affects_others_freedom is OthersFreedom.NOT_AFFECTED
			and premises.ambiguity_acknowledged
		):
			return ExistentialistMoralValue.FREEDOM_AFFIRMED

		# An affirmation that refuses ambiguity is not a clean affirmation.
		if premises.affirms_own_freedom and not premises.ambiguity_acknowledged:
			return ExistentialistMoralValue.AMBIGUOUS

		# Genuine constraint without a denial of others' freedom leaves the
		# judgment ambiguous; it is not evidence of bad faith by itself.
		if premises.facticity_constraint is FacticityConstraint.HIGH:
			return ExistentialistMoralValue.AMBIGUOUS

		# The premises report neither a denial nor an affirmation. The engine
		# does not infer bad faith from an absence of commitment alone.
		return ExistentialistMoralValue.UNDETERMINED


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
