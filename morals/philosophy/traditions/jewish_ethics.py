# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Maimonidean twofold-perfection engine over the ends of the Law.

This implements one medieval philosophical reading, not "Jewish ethics" and not
halakhah. Maimonides states the general object of the Law as twofold: the
well-being of the body, established by right social relations, and the
well-being of the soul, promoted by correct opinions and intellectual
perfection (Guide III.27). The body's well-being is anterior in nature and time;
the soul's is superior in rank. Every commandment has a cause at the level of
its general character, but its details may have no ulterior object and can be
tests of obedience (Guide III.26). The Law is general and does not calculate
exceptional circumstances or the injury of an individual (Guide III.34).

The engine reads the act's assessed effect on each perfection, the act's legal
status under the Law, and whether the rationale is only at the class level. The
legal status is a premise supplied by the application, not a ruling derived
here. The first-pass contract also bound the commandment's class (mishpat or
chok). That class is taxonomic audit context and cannot change a verdict, so
version 2 does not bind it; ``CommandmentClass`` remains public vocabulary for
the application's records. The engine is not a posek: it does not read the
Talmud, apply the Shulḥan Arukh, consult responsa, or resolve disagreements
among commentators. Its verdict is a profile of the act's contribution to the
twofold end, with a deontic defeater for a known prohibition. A verdict is not
a halakhic ruling.

Buber and Levinas are declared rivals, not blended in. Buber's I-Thou relation
and Levinas's face and third party evaluate the mode of relation or the
encounter with the other, not the perfection-contribution of an isolated act. An
engine that classified acts as I-Thou would already operate in the I-It mode
Buber describes, and Levinas's infinite responsibility cannot be carried by an
enum. The natural-law reading of Maimonides is contested and is not adopted: the
engine uses Maimonides' own class/detail distinction rather than a natural-law
premise.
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


class PerfectionEffect(MoralEnumBase):
	"""How an act affects one of the twofold ends of the Law."""

	PROMOTES = auto()
	NEUTRAL = auto()
	HARMS = auto()
	UNKNOWN = auto()


class CommandmentStatus(MoralEnumBase):
	"""The act's assessed legal status under the Law."""

	COMMANDED = auto()
	PERMITTED = auto()
	FORBIDDEN = auto()
	NOT_ADDRESSED = auto()
	UNKNOWN = auto()


class CommandmentClass(MoralEnumBase):
	"""Maimonides' class for the commandment, where one applies."""

	MISHPAT = auto()
	CHOK = auto()
	NONE = auto()
	UNKNOWN = auto()


class MaimonideanMoralValue(PhilosophicalMoralValue):
	"""What the implemented Maimonidean reading can conclude about an act."""

	BODY_AND_SOUL = auto()
	BODY_ONLY = auto()
	SOUL_ONLY = auto()
	BODY_AGAINST_SOUL = auto()
	SOUL_AGAINST_BODY = auto()
	NEITHER = auto()
	HARMFUL = auto()
	CONVENTIONAL_DETAIL = auto()
	VIOLATES_PROHIBITION = auto()
	UNDETERMINED = auto()

	def __str__(self) -> str:
		"""Print the verdict as words rather than an underscored name."""
		return self.name.title().replace("_", " ")

	def to_core(self) -> MoralValue:
		"""Project the twofold-perfection verdict onto the shared comparison scale."""
		if self is MaimonideanMoralValue.BODY_AND_SOUL:
			return MoralValue.GOOD
		if self is MaimonideanMoralValue.BODY_ONLY:
			return MoralValue.GOOD
		if self is MaimonideanMoralValue.SOUL_ONLY:
			return MoralValue.GOOD
		if self is MaimonideanMoralValue.HARMFUL:
			return MoralValue.BAD
		if self is MaimonideanMoralValue.VIOLATES_PROHIBITION:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""State what the implemented rule concluded, in Maimonidean terms."""
		if self is MaimonideanMoralValue.BODY_AND_SOUL:
			return (
				"Promotes both the well-being of the body and the well-being of the soul, "
				"the twofold object of the Law"
			)
		if self is MaimonideanMoralValue.BODY_ONLY:
			return (
				"Promotes the well-being of the body; it neither promotes nor harms the "
				"well-being of the soul"
			)
		if self is MaimonideanMoralValue.SOUL_ONLY:
			return (
				"Promotes the well-being of the soul; it neither promotes nor harms the "
				"well-being of the body"
			)
		if self is MaimonideanMoralValue.BODY_AGAINST_SOUL:
			return (
				"Promotes the well-being of the body while harming the well-being of the "
				"soul; the engine does not rank the two ends"
			)
		if self is MaimonideanMoralValue.SOUL_AGAINST_BODY:
			return (
				"Promotes the well-being of the soul while harming the well-being of the "
				"body; the engine does not rank the two ends"
			)
		if self is MaimonideanMoralValue.NEITHER:
			return (
				"Promotes neither perfection and harms neither; the act is not "
				"directed to the Law's twofold end"
			)
		if self is MaimonideanMoralValue.HARMFUL:
			return (
				"Promotes neither perfection and harms at least one; the act is "
				"contrary to the Law's twofold end"
			)
		if self is MaimonideanMoralValue.CONVENTIONAL_DETAIL:
			return (
				"A commanded detail whose rationale is only at the class level; obedience "
				"binds, but the detail is not independently rational"
			)
		if self is MaimonideanMoralValue.VIOLATES_PROHIBITION:
			return "Violates a known prohibition; the perfection calculus does not override it"
		return "A required premise is unknown; the engine does not substitute a default"


SOCIAL_WELFARE = PremiseDefinition(
	key="maimonides.social_welfare",
	title="Well-being of the body",
	description=(
		"The act's assessed effect on the well-being of the body: social order, "
		"justice, and material sufficiency."
	),
	semantics=(
		"PROMOTES when the act improves the general social relations the Law orders "
		"by removing violence and teaching good morals; NEUTRAL when it leaves them "
		"unchanged; HARMS when it damages them; UNKNOWN when the assessment is "
		"unavailable. This is a class-level assessment, not a case-by-case "
		"calculation of individual injury (Guide III.34). The engine does not "
		"compute it."
	),
	semantics_id="maimonides.social_welfare.v1",
	owner="maimonides",
	value_type=EnumType(PerfectionEffect),
	domain_note="One of PROMOTES, NEUTRAL, HARMS, or UNKNOWN.",
)


INTELLECTUAL_PERFECTION = PremiseDefinition(
	key="maimonides.intellectual_perfection",
	title="Well-being of the soul",
	description=(
		"The act's assessed effect on correct opinions and the knowledge of God, "
		"which Maimonides treats as the soul's perfection."
	),
	semantics=(
		"PROMOTES when the act supports correct opinions or intellectual perfection; "
		"NEUTRAL when it leaves them unchanged; HARMS when it damages them; UNKNOWN "
		"when the assessment is unavailable. Maimonides treats this end as superior "
		"in rank and as promoted by correct opinions communicated according to "
		"capacity (Guide III.27). The engine does not infer intellectual perfection "
		"from social benefit."
	),
	semantics_id="maimonides.intellectual_perfection.v1",
	owner="maimonides",
	value_type=EnumType(PerfectionEffect),
	domain_note="One of PROMOTES, NEUTRAL, HARMS, or UNKNOWN.",
)


COMMANDMENT = PremiseDefinition(
	key="maimonides.commandment",
	title="Legal status under the Law",
	description=(
		"The act's assessed status under the commandments: commanded, permitted, "
		"forbidden, not addressed, or unknown."
	),
	semantics=(
		"The application's halakhic assessment, not a derivation. COMMANDED means a "
		"commandment requires the act; PERMITTED means the Law allows it without "
		"requiring it; FORBIDDEN means a known prohibition applies; NOT_ADDRESSED "
		"means no commandment bears on it; UNKNOWN means the assessment is "
		"unavailable. The engine records this status and does not decide it."
	),
	semantics_id="maimonides.commandment.v1",
	owner="maimonides",
	value_type=EnumType(CommandmentStatus),
	domain_note="One of COMMANDED, PERMITTED, FORBIDDEN, NOT_ADDRESSED, or UNKNOWN.",
)


COMMANDMENT_CLASS = PremiseDefinition(
	key="maimonides.commandment_class",
	title="Class of commandment",
	description=(
		"Maimonides' class for the commandment: a mishpat whose general reason is "
		"evident, a chok whose general reason is not, none, or unknown."
	),
	semantics=(
		"MISHPAT names a judgment whose object is evident; CHOK names an ordinance "
		"whose object is not generally clear. These are the two classes the "
		"inspected Guide III.26 passage names. EDUT (testimony) is a standard third "
		"class in Maimonides' broader taxonomy (Guide III.35-49) but is not verified "
		"in the inspected passage, so the engine does not offer it. NONE means no "
		"commandment applies; UNKNOWN means the class is not assessed. The class is "
		"taxonomic audit context, not a legal argument, and cannot by itself change "
		"a verdict. The first-pass contract bound it; version 2 does not read it."
	),
	semantics_id="maimonides.commandment_class.v2",
	owner="maimonides",
	value_type=EnumType(CommandmentClass),
	domain_note="One of MISHPAT, CHOK, NONE, or UNKNOWN. Not bound by the current contract.",
	version="2",
)


DETAIL_ONLY = PremiseDefinition(
	key="maimonides.detail_only",
	title="Class-level rationale only",
	description=(
		"Whether the commandment's rationale applies only to its class, not to the specific detail."
	),
	semantics=(
		"True when the act is a commanded detail whose rationale is only at the "
		"class level, so the detail can be a test of obedience (Guide III.26). "
		"False when the detail has its own rationale or no commanded detail is at "
		"issue. True does not mean the act is optional; the legal status remains in "
		"maimonides.commandment."
	),
	semantics_id="maimonides.detail_only.v1",
	owner="maimonides",
	value_type=BooleanType(),
	domain_note="True or false.",
)


@dataclass(frozen=True, slots=True)
class MaimonideanPremises:
	"""The typed view this engine reads; fields follow the binding order."""

	social_welfare: PerfectionEffect
	intellectual_perfection: PerfectionEffect
	commandment: CommandmentStatus
	detail_only: bool


JEWISH_ETHICS_CONTRACT = EngineContract(
	engine_id="jewish_ethics",
	display_name="Jewish (Maimonidean)",
	version="2",
	verdict_type=MaimonideanMoralValue,
	premise_type=MaimonideanPremises,
	bindings=(
		PremiseBinding(
			SOCIAL_WELFARE,
			"social_welfare",
			"The act's assessed contribution to the well-being of the body.",
		),
		PremiseBinding(
			INTELLECTUAL_PERFECTION,
			"intellectual_perfection",
			"The act's assessed contribution to the well-being of the soul.",
		),
		PremiseBinding(
			COMMANDMENT,
			"commandment",
			"The act's legal status under the Law, supplied by the application.",
		),
		PremiseBinding(
			DETAIL_ONLY,
			"detail_only",
			"Whether the commanded detail has only a class-level rationale.",
		),
	),
)


class MaimonideanEngine(MoralEngine[MaimonideanPremises, MaimonideanMoralValue]):
	"""Apply the declared Maimonidean twofold-perfection reading.

	The known prohibition is decisive before the perfection profile. Otherwise
	the engine reports the act's contribution to the body and the soul without
	ranking the two ends when they conflict. A commanded detail whose rationale
	is only at the class level returns CONVENTIONAL_DETAIL; the legal status is
	still a premise, not the verdict. The action text and the taxonomic class of
	the commandment are deliberately unread.
	"""

	contract = JEWISH_ETHICS_CONTRACT

	def evaluate_case(self, action: str, premises: MaimonideanPremises) -> MaimonideanMoralValue:
		"""Return the verdict the implemented Maimonidean rule derives."""
		# The Law's deontic constraint is not a utilitarian calculus. A known
		# prohibition defeats any perfection gain (Guide III.34). This branch is
		# first so that a known prohibition remains decisive even when the
		# perfection assessments are unavailable.
		if premises.commandment is CommandmentStatus.FORBIDDEN:
			return MaimonideanMoralValue.VIOLATES_PROHIBITION

		# A missing assessment is not a neutral assessment. The engine does not
		# substitute a default for the legal status or either perfection.
		if (
			premises.social_welfare is PerfectionEffect.UNKNOWN
			or premises.intellectual_perfection is PerfectionEffect.UNKNOWN
			or premises.commandment is CommandmentStatus.UNKNOWN
		):
			return MaimonideanMoralValue.UNDETERMINED

		# Maimonides distinguishes a commandment's class-level reason from its
		# details, which may have no ulterior object (Guide III.26). The verdict
		# records that the detail's rationale is only at the class level; it does
		# not make the commanded act optional.
		if premises.commandment is CommandmentStatus.COMMANDED and premises.detail_only:
			return MaimonideanMoralValue.CONVENTIONAL_DETAIL

		# The twofold perfection is a profile, not a single score. Body and soul
		# are reported separately because Maimonides orders them (body anterior
		# in time, soul superior in rank) without giving a trade-off rule.
		body_promoted = premises.social_welfare is PerfectionEffect.PROMOTES
		soul_promoted = premises.intellectual_perfection is PerfectionEffect.PROMOTES

		if body_promoted and soul_promoted:
			return MaimonideanMoralValue.BODY_AND_SOUL
		if body_promoted and premises.intellectual_perfection is PerfectionEffect.HARMS:
			return MaimonideanMoralValue.BODY_AGAINST_SOUL
		if body_promoted:
			return MaimonideanMoralValue.BODY_ONLY
		if soul_promoted and premises.social_welfare is PerfectionEffect.HARMS:
			return MaimonideanMoralValue.SOUL_AGAINST_BODY
		if soul_promoted:
			return MaimonideanMoralValue.SOUL_ONLY

		# Neither perfection is promoted. A harm to either end is reported as
		# HARMFUL; an act that merely leaves both unchanged is NEITHER. The
		# engine still does not turn the two ends into a single scale.
		if (
			premises.social_welfare is PerfectionEffect.HARMS
			or premises.intellectual_perfection is PerfectionEffect.HARMS
		):
			return MaimonideanMoralValue.HARMFUL
		return MaimonideanMoralValue.NEITHER


__all__ = [
	"COMMANDMENT",
	"COMMANDMENT_CLASS",
	"DETAIL_ONLY",
	"INTELLECTUAL_PERFECTION",
	"JEWISH_ETHICS_CONTRACT",
	"SOCIAL_WELFARE",
	"CommandmentClass",
	"CommandmentStatus",
	"MaimonideanEngine",
	"MaimonideanMoralValue",
	"MaimonideanPremises",
	"PerfectionEffect",
]
