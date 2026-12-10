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

**The rank is reported, and contradictions become a conflict.** The second pass
reported ``BODY_AGAINST_SOUL`` and ``SOUL_AGAINST_BODY`` as equally neutral and
let a commanded act that harmed both perfections return ``HARMFUL``, ignoring
the legal status that required it. The third pass encodes Maimonides' rank in
the comparison projection: harming the superior soul for the inferior body is
bad, while promoting the superior soul at the body's expense is good. It also
adds ``CONFLICT``. A commanded act that is assessed to harm a perfection is a
contradiction between the supplied legal status and the perfection profile;
the engine reports that conflict rather than silently overruling the command or
the harm. A commanded detail whose rationale is only at the class level is
``CONVENTIONAL_DETAIL`` only when no harm is reported; reported harm cannot be
ignored by the class/detail distinction. A known prohibition still defeats any
perfection gain, which is an explicit resolution rather than an unacknowledged
contradiction.

The engine reads the act's assessed effect on each perfection, the act's legal
status under the Law, and whether the rationale is only at the class level. The
legal status is a premise supplied by the application, not a ruling derived
here. The first-pass contract also bound the commandment's class (mishpat or
chok). That class is taxonomic audit context and cannot change a verdict, so
version 2 does not bind it; ``CommandmentClass`` remains public vocabulary for
the application's records. The engine is not a posek: it does not read the
Talmud, apply the Shulḥan Arukh, consult responsa, or resolve disagreements
among commentators. Its verdict is a profile of the act's contribution to the
twofold end, with a deontic defeater for a known prohibition and a conflict
verdict when the legal status and the profile contradict. A verdict is not a
halakhic ruling.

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
	CONFLICT = auto()
	UNDETERMINED = auto()

	def __str__(self) -> str:
		"""Print the verdict as words rather than an underscored name."""
		return self.name.title().replace("_", " ")

	def to_core(self) -> MoralValue:
		"""Project the twofold-perfection verdict onto the shared comparison scale.

		The projection encodes Maimonides' rank (Guide III.27). Harming the
		superior soul for the inferior body is bad; promoting the superior soul
		at the body's expense is good. The profile is not a single score, and the
		mapping remains a comparison device.
		"""
		if self is MaimonideanMoralValue.BODY_AND_SOUL:
			return MoralValue.GOOD
		if self is MaimonideanMoralValue.BODY_ONLY:
			return MoralValue.GOOD
		if self is MaimonideanMoralValue.SOUL_ONLY:
			return MoralValue.GOOD
		if self is MaimonideanMoralValue.BODY_AGAINST_SOUL:
			return MoralValue.BAD
		if self is MaimonideanMoralValue.SOUL_AGAINST_BODY:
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
				"Promotes both the well-being of the body and the well-being of the "
				"soul, the twofold object of the Law; the soul is superior in rank"
			)
		if self is MaimonideanMoralValue.BODY_ONLY:
			return (
				"Promotes the well-being of the body, which is anterior in time but "
				"inferior in rank; it neither promotes nor harms the soul"
			)
		if self is MaimonideanMoralValue.SOUL_ONLY:
			return (
				"Promotes the well-being of the soul, which Guide III.27 ranks "
				"superior; it neither promotes nor harms the body"
			)
		if self is MaimonideanMoralValue.BODY_AGAINST_SOUL:
			return (
				"Promotes the inferior well-being of the body while harming the "
				"superior well-being of the soul; because Guide III.27 ranks the "
				"soul superior, the engine reports this as bad"
			)
		if self is MaimonideanMoralValue.SOUL_AGAINST_BODY:
			return (
				"Promotes the superior well-being of the soul while harming the "
				"inferior well-being of the body; because Guide III.27 ranks the "
				"soul superior, the engine reports this as good"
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
				"A commanded detail whose rationale is only at the class level, with "
				"no reported harm to either perfection; obedience binds, but the "
				"detail is not independently rational"
			)
		if self is MaimonideanMoralValue.VIOLATES_PROHIBITION:
			return "Violates a known prohibition; the perfection calculus does not override it"
		if self is MaimonideanMoralValue.CONFLICT:
			return (
				"The supplied legal status and the perfection profile contradict: a "
				"commanded act is assessed to harm at least one perfection; the "
				"engine reports the conflict rather than overrule either"
			)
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
		"compute it. The body is anterior in time but inferior in rank to the soul "
		"(Guide III.27)."
	),
	semantics_id="maimonides.social_welfare.v2",
	owner="maimonides",
	value_type=EnumType(PerfectionEffect),
	domain_note="One of PROMOTES, NEUTRAL, HARMS, or UNKNOWN.",
	version="2",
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
	semantics_id="maimonides.intellectual_perfection.v2",
	owner="maimonides",
	value_type=EnumType(PerfectionEffect),
	domain_note="One of PROMOTES, NEUTRAL, HARMS, or UNKNOWN.",
	version="2",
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
		"unavailable. The engine records this status and does not decide it. A "
		"commanded act assessed to harm a perfection is reported as a conflict, "
		"not silently ranked."
	),
	semantics_id="maimonides.commandment.v2",
	owner="maimonides",
	value_type=EnumType(CommandmentStatus),
	domain_note="One of COMMANDED, PERMITTED, FORBIDDEN, NOT_ADDRESSED, or UNKNOWN.",
	version="2",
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
		"maimonides.commandment. True also does not let the engine ignore a "
		"reported harm to either perfection: the corrected rule returns CONFLICT "
		"when a commanded detail is assessed to harm."
	),
	semantics_id="maimonides.detail_only.v2",
	owner="maimonides",
	value_type=BooleanType(),
	domain_note="True or false.",
	version="2",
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
	version="3",
	verdict_type=MaimonideanMoralValue,
	premise_type=MaimonideanPremises,
	evaluand="an action's contribution to the twofold end of the Law",
	question=(
		"Does the act promote the well-being of the body and the well-being of the "
		"soul, and does its supplied legal status agree with that perfection "
		"profile?"
	),
	interpretation_id="maimonides.twofold-perfection.v3",
	maturity="defensible-with-limitations",
	public_sources=(
		(
			"Moses Maimonides, The Guide of the Perplexed, trans. M. Friedländer "
			"(London, 1910; Project Gutenberg #73584)"
		),
		("Kenneth Seeskin, 'Maimonides', Stanford Encyclopedia of Philosophy (rev. 2024)"),
		"Eugene Korn, 'Jewish Ethics', St Andrews Encyclopaedia of Theology (2024)",
	),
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

_CONSIDERED_PREMISES: tuple[str, ...] = (
	SOCIAL_WELFARE.key,
	INTELLECTUAL_PERFECTION.key,
	COMMANDMENT.key,
	DETAIL_ONLY.key,
)

_LEGAL_SOURCES: tuple[str, ...] = (
	(
		"Moses Maimonides, The Guide of the Perplexed, trans. M. Friedländer "
		"(London, 1910; Project Gutenberg #73584), III.34"
	),
	("Kenneth Seeskin, 'Maimonides', Stanford Encyclopedia of Philosophy (rev. 2024)"),
)

_RANK_SOURCES: tuple[str, ...] = (
	(
		"Moses Maimonides, The Guide of the Perplexed, trans. M. Friedländer "
		"(London, 1910; Project Gutenberg #73584), III.27"
	),
)

_DETAIL_SOURCES: tuple[str, ...] = (
	(
		"Moses Maimonides, The Guide of the Perplexed, trans. M. Friedländer "
		"(London, 1910; Project Gutenberg #73584), III.26"
	),
)


class MaimonideanEngine(MoralEngine[MaimonideanPremises, MaimonideanMoralValue]):
	"""Apply the declared Maimonidean twofold-perfection reading.

	The known prohibition is decisive before the perfection profile. A commanded
	act that is assessed to harm a perfection returns CONFLICT rather than a
	profile that silently contradicts the legal status. A commanded detail whose
	rationale is only at the class level returns CONVENTIONAL_DETAIL only when
	no harm is reported. Otherwise the engine reports the act's contribution to
	the body and the soul, encoding Maimonides' rank when the ends conflict. The
	action text and the taxonomic class of the commandment are deliberately
	unread.
	"""

	contract = JEWISH_ETHICS_CONTRACT

	def assess_case(self, action: str, premises: MaimonideanPremises) -> EngineAssessment:
		"""Return the verdict the implemented Maimonidean rule derives."""
		# The Law's deontic constraint is not a utilitarian calculus. A known
		# prohibition defeats any perfection gain (Guide III.34). This branch is
		# first so that a known prohibition remains decisive even when the
		# perfection assessments are unavailable.
		if premises.commandment is CommandmentStatus.FORBIDDEN:
			return EngineAssessment(
				verdict=MaimonideanMoralValue.VIOLATES_PROHIBITION,
				branch_id="known_prohibition",
				explanation=(
					"The application assesses the act as FORBIDDEN under the Law. A "
					"known prohibition is decisive before the perfection profile: the "
					"body may be assessed as "
					f"{premises.social_welfare.name} and the soul as "
					f"{premises.intellectual_perfection.name}, but the prohibition is "
					"not overridden by a perfection gain."
				),
				decisive_premises=(COMMANDMENT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_LEGAL_SOURCES,
				limitations=(
					"The prohibition is a supplied halakhic assessment; the engine "
					"does not decide whether it is correct or whether an exception "
					"applies.",
				),
			)

		# A missing assessment is not a neutral assessment. The engine does not
		# substitute a default for the legal status or either perfection.
		if (
			premises.social_welfare is PerfectionEffect.UNKNOWN
			or premises.intellectual_perfection is PerfectionEffect.UNKNOWN
			or premises.commandment is CommandmentStatus.UNKNOWN
		):
			return EngineAssessment(
				verdict=MaimonideanMoralValue.UNDETERMINED,
				branch_id="unknown_legal_or_perfection_status",
				explanation=(
					"At least one required assessment is UNKNOWN: the legal status is "
					f"{premises.commandment.name}, the body is "
					f"{premises.social_welfare.name}, and the soul is "
					f"{premises.intellectual_perfection.name}. A missing assessment "
					"is not a neutral assessment."
				),
				decisive_premises=tuple(
					key
					for key, unknown in (
						(COMMANDMENT.key, premises.commandment is CommandmentStatus.UNKNOWN),
						(
							SOCIAL_WELFARE.key,
							premises.social_welfare is PerfectionEffect.UNKNOWN,
						),
						(
							INTELLECTUAL_PERFECTION.key,
							premises.intellectual_perfection is PerfectionEffect.UNKNOWN,
						),
					)
					if unknown
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_LEGAL_SOURCES,
				limitations=(
					"The engine does not substitute NEITHER or PERMITTED for a missing assessment.",
				),
			)

		# A commanded act assessed to harm a perfection contradicts the supplied
		# legal status. The first pass returned HARMFUL (BAD) for both harms and
		# let detail_only ignore harm; the corrected rule reports the conflict.
		if premises.commandment is CommandmentStatus.COMMANDED and (
			premises.social_welfare is PerfectionEffect.HARMS
			or premises.intellectual_perfection is PerfectionEffect.HARMS
		):
			detail_note = ""
			if premises.detail_only:
				detail_note = (
					" The act is also a commanded detail whose rationale is only at "
					"the class level, but that distinction cannot ignore the "
					"reported harm."
				)
			return EngineAssessment(
				verdict=MaimonideanMoralValue.CONFLICT,
				branch_id="commanded_act_harms_a_perfection",
				explanation=(
					"The application assesses the act as COMMANDED, while the "
					f"perfection profile reports the body as "
					f"{premises.social_welfare.name} and the soul as "
					f"{premises.intellectual_perfection.name}. The legal status and "
					"the perfection profile therefore contradict: the engine reports "
					"the conflict rather than overrule the command or the harm."
					f"{detail_note}"
				),
				decisive_premises=(
					COMMANDMENT.key,
					SOCIAL_WELFARE.key,
					INTELLECTUAL_PERFECTION.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_RANK_SOURCES,
				limitations=(
					"The engine does not decide whether the command, the harm "
					"assessment, or an unmodelled exception is mistaken.",
				),
			)

		# Maimonides distinguishes a commandment's class-level reason from its
		# details, which may have no ulterior object (Guide III.26). With no
		# reported harm, the verdict records that the detail's rationale is only
		# at the class level; it does not make the commanded act optional.
		if premises.commandment is CommandmentStatus.COMMANDED and premises.detail_only:
			return EngineAssessment(
				verdict=MaimonideanMoralValue.CONVENTIONAL_DETAIL,
				branch_id="commanded_class_level_detail",
				explanation=(
					"The application assesses the act as COMMANDED and reports that "
					"its rationale is only at the class level (detail_only=True). "
					"The body is "
					f"{premises.social_welfare.name} and the soul is "
					f"{premises.intellectual_perfection.name}; with no reported harm, "
					"the detail is a conventional form of obedience rather than an "
					"independently rational requirement."
				),
				decisive_premises=(COMMANDMENT.key, DETAIL_ONLY.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_DETAIL_SOURCES,
				limitations=(
					"The class/detail distinction is a supplied interpretative "
					"premise, not a legal fact.",
				),
			)

		# The twofold perfection is a profile, not a single score. Body and soul
		# are reported separately because Maimonides orders them (body anterior
		# in time, soul superior in rank) without giving a trade-off rule.
		body_promoted = premises.social_welfare is PerfectionEffect.PROMOTES
		soul_promoted = premises.intellectual_perfection is PerfectionEffect.PROMOTES
		body_harmed = premises.social_welfare is PerfectionEffect.HARMS
		soul_harmed = premises.intellectual_perfection is PerfectionEffect.HARMS

		if body_promoted and soul_promoted:
			return self._profile_assessment(
				premises,
				verdict=MaimonideanMoralValue.BODY_AND_SOUL,
				branch_id="body_and_soul_promoted",
				explanation=(
					"The act promotes both the well-being of the body and the "
					"well-being of the soul, the twofold object of the Law. The soul "
					"is superior in rank."
				),
			)
		if body_promoted and soul_harmed:
			return self._profile_assessment(
				premises,
				verdict=MaimonideanMoralValue.BODY_AGAINST_SOUL,
				branch_id="body_promoted_soul_harmed",
				explanation=(
					"The act promotes the well-being of the body while harming the "
					"well-being of the soul. Guide III.27 ranks the soul superior, so "
					"the engine reports the act as bad: it trades the higher end for "
					"the lower."
				),
			)
		if body_promoted:
			return self._profile_assessment(
				premises,
				verdict=MaimonideanMoralValue.BODY_ONLY,
				branch_id="body_only_promoted",
				explanation=(
					"The act promotes the well-being of the body and neither promotes "
					"nor harms the well-being of the soul. The body is anterior in "
					"time but inferior in rank."
				),
			)
		if soul_promoted and body_harmed:
			return self._profile_assessment(
				premises,
				verdict=MaimonideanMoralValue.SOUL_AGAINST_BODY,
				branch_id="soul_promoted_body_harmed",
				explanation=(
					"The act promotes the well-being of the soul while harming the "
					"well-being of the body. Guide III.27 ranks the soul superior, so "
					"the engine reports the act as good: it serves the higher end at "
					"the lower's expense."
				),
			)
		if soul_promoted:
			return self._profile_assessment(
				premises,
				verdict=MaimonideanMoralValue.SOUL_ONLY,
				branch_id="soul_only_promoted",
				explanation=(
					"The act promotes the well-being of the soul and neither promotes "
					"nor harms the well-being of the body. Guide III.27 ranks the soul "
					"superior."
				),
			)
		# Neither perfection is promoted. A harm to either end is reported as
		# HARMFUL; an act that merely leaves both unchanged is NEITHER. The
		# engine still does not turn the two ends into a single scale.
		if body_harmed or soul_harmed:
			return self._profile_assessment(
				premises,
				verdict=MaimonideanMoralValue.HARMFUL,
				branch_id="neither_promoted_harm",
				explanation=(
					"The act promotes neither perfection and harms at least one: the "
					f"body is {premises.social_welfare.name} and the soul is "
					f"{premises.intellectual_perfection.name}. The profile is contrary "
					"to the Law's twofold end."
				),
			)
		return self._profile_assessment(
			premises,
			verdict=MaimonideanMoralValue.NEITHER,
			branch_id="neither_promoted_no_harm",
			explanation=(
				"The act promotes neither perfection and harms neither: the body is "
				f"{premises.social_welfare.name} and the soul is "
				f"{premises.intellectual_perfection.name}. The profile is not "
				"directed to the Law's twofold end."
			),
		)

	def _profile_assessment(
		self,
		premises: MaimonideanPremises,
		*,
		verdict: MaimonideanMoralValue,
		branch_id: str,
		explanation: str,
	) -> EngineAssessment:
		"""Return one perfection-profile assessment with its shared metadata."""
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=explanation,
			decisive_premises=(SOCIAL_WELFARE.key, INTELLECTUAL_PERFECTION.key),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_RANK_SOURCES,
			limitations=(
				"The perfection effects are supplied class-level assessments; the "
				"engine does not calculate individual injury.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict when the supplied subset already decides the case."""
		commandment = supplied.get(COMMANDMENT.key)
		if commandment is CommandmentStatus.FORBIDDEN:
			return EngineAssessment(
				verdict=MaimonideanMoralValue.VIOLATES_PROHIBITION,
				branch_id="known_prohibition_sufficient_subset",
				explanation=(
					"The supplied legal status is FORBIDDEN. A known prohibition is "
					"decisive in this reading; the missing perfection assessments "
					"cannot override it."
				),
				decisive_premises=(COMMANDMENT.key,),
				considered_premises=(COMMANDMENT.key,),
				sources=_LEGAL_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		if commandment is CommandmentStatus.COMMANDED:
			social = supplied.get(SOCIAL_WELFARE.key)
			intellectual = supplied.get(INTELLECTUAL_PERFECTION.key)
			# Both perfection assessments must be supplied and known: a missing
			# or UNKNOWN effect would make the full rule undetermined before the
			# conflict branch runs.
			perfection_known = (
				isinstance(social, PerfectionEffect)
				and social is not PerfectionEffect.UNKNOWN
				and isinstance(intellectual, PerfectionEffect)
				and intellectual is not PerfectionEffect.UNKNOWN
			)
			if perfection_known and (
				social is PerfectionEffect.HARMS or intellectual is PerfectionEffect.HARMS
			):
				return EngineAssessment(
					verdict=MaimonideanMoralValue.CONFLICT,
					branch_id="commanded_act_harms_a_perfection_sufficient_subset",
					explanation=(
						"The supplied legal status is COMMANDED, while at least one "
						"supplied perfection assessment is HARMS. The legal status and "
						"the perfection profile contradict, so the engine reports the "
						"conflict; the missing premises cannot remove the contradiction."
					),
					decisive_premises=(
						COMMANDMENT.key,
						SOCIAL_WELFARE.key,
						INTELLECTUAL_PERFECTION.key,
					),
					considered_premises=tuple(
						key for key in _CONSIDERED_PREMISES if key in supplied
					),
					sources=_RANK_SOURCES,
					limitations=(
						"The remaining premises were not supplied and were not assessed.",
					),
				)
		return None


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
