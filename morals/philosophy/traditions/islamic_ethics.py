# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""An Ashʿarī divine-command engine over the five jurisprudential categories.

This implements one school, not "Islamic ethics". It reads the early Ashʿarī
position as the St Andrews Encyclopaedia of Theology and the Stanford
Encyclopedia report it: unaided reason cannot determine good and evil or ground
obligation; the good is what God commands and the evil is what God prohibits;
God could have commanded otherwise; and there is no obligation (taklīf) without
prophecy and revealed law (sharʿ). The school's proof text is Q 17:15, "We never
punished until we had first sent an apostle."

**Epistemic strength is not a jurisprudential category.** The first pass
conflated the qaṭʿī/ẓannī distinction in the evidence with the wājib/mustaḥabb
distinction in the ruling: it mapped a probable command to RECOMMENDED and a
probable prohibition to DISAPPROVED. That is a category error. The third-pass
contract separates two premises. ``islamic.ruling_category`` reports the
assessed ruling: obligatory, recommended, permitted, disapproved, forbidden,
silent, or unknown. ``islamic.epistemic_strength`` reports whether the evidence
is definitive (qaṭʿī) or probable (ẓannī). A probable command is still
OBLIGATORY; the explanation reports that the evidence is probable rather than
definitive. The five categories remain the verdict vocabulary.

**Reason does not create an interpretive conflict on this school.** The first
pass returned INTERPRETIVE_CONFLICT when a definitive text met an opposing
reason judgment. That invented an Ashʿarī crisis: on the declared reading
reason has no independent authority to overturn revelation, so the revealed
category stands. The engine reports the category and notes the apparent
tension in its explanation and limitations. Reconciling the tension by taʾwīl
or juristic reasoning remains outside the engine. ``INTERPRETIVE_CONFLICT`` is
retained in the public vocabulary for compatibility but the corrected rule
does not produce it.

The verdict vocabulary is the five jurisprudential categories (aḥkām):
obligatory (farḍ/wājib), recommended (mustaḥabb), permitted (mubāḥ),
disapproved (makrūh), and forbidden (ḥarām), plus UNDETERMINED and the
retained scope marker INTERPRETIVE_CONFLICT. The categories are
jurisprudential, not Qur'anic vocabulary; the Qur'an is not a code.

The engine does not perform ijtihād. The application supplies the assessed
ruling and evidence strength. ``TextualStatus``, ``TextSource``, and their
premise definitions remain public vocabulary, but the version-3 contract does
not bind them: the combined strength-and-polarity status and the provenance of
the assessment cannot add a verdict the separated premises do not already
supply. The engine cannot grade ḥadīth, inspect an isnād, decide abrogation or
specification, consult a madhhab, or weigh maṣlaḥa; those remain external. A
verdict is not a fatwa.

The Muʿtazilī rationalist rival is declared, not blended in: on that view reason
can discern objective good and evil, revelation confirms what reason knows, and
God cannot command injustice. This engine never infers an obligation from
reason. The Māturīdī middle position, falsafa, and Sufi virtue ethics are also
declared rivals, not implemented here.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping, Optional

from ..base import MoralEnumBase
from ..contracts import (
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class RevealedRuling(MoralEnumBase):
	"""The assessed jurisprudential category of the revealed ruling.

	``SILENT`` means no revealed ruling addresses the act; it is not a sixth
	category. ``UNKNOWN`` means the assessment is unavailable.
	"""

	OBLIGATORY = auto()
	RECOMMENDED = auto()
	PERMITTED = auto()
	DISAPPROVED = auto()
	FORBIDDEN = auto()
	SILENT = auto()
	UNKNOWN = auto()


class EpistemicStrength(MoralEnumBase):
	"""The assessed strength of the evidence for a revealed ruling.

	``DEFINITIVE`` is qaṭʿī: the evidence admits no material doubt about its
	textual attribution and meaning. ``PROBABLE`` is ẓannī: the evidence is
	probabilistic. Strength qualifies confidence; it does not change the
	category the evidence is assessed to establish.
	"""

	DEFINITIVE = auto()
	PROBABLE = auto()
	UNKNOWN = auto()


class TextualStatus(MoralEnumBase):
	"""The combined strength and polarity of a revealed text.

	Retained public vocabulary for applications that record a combined
	assessment. The version-3 contract does not bind it; use
	``islamic.ruling_category`` and ``islamic.epistemic_strength`` separately.
	"""

	DEFINITIVE_COMMAND = auto()
	DEFINITIVE_PROHIBITION = auto()
	PROBABLE_COMMAND = auto()
	PROBABLE_PROHIBITION = auto()
	EXPLICIT_PERMISSION = auto()
	SILENT = auto()
	UNKNOWN = auto()


class TextSource(MoralEnumBase):
	"""The provenance of the textual assessment."""

	QURAN = auto()
	MUTAWATIR_SUNNA = auto()
	AHAD_SUNNA = auto()
	CONSENSUS = auto()
	ANALOGY = auto()
	NONE = auto()
	UNKNOWN = auto()


class ReasonJudgment(MoralEnumBase):
	"""What unaided human reason is assessed to deliver about the act."""

	CONFIRMS = auto()
	OPPOSES = auto()
	SILENT = auto()
	UNKNOWN = auto()


class IslamicMoralValue(PhilosophicalMoralValue):
	"""What the implemented Ashʿarī reading can conclude about an act."""

	OBLIGATORY = auto()
	RECOMMENDED = auto()
	PERMITTED = auto()
	DISAPPROVED = auto()
	FORBIDDEN = auto()
	INTERPRETIVE_CONFLICT = auto()
	UNDETERMINED = auto()

	def __str__(self) -> str:
		"""Print the verdict as words rather than an underscored name."""
		return self.name.title().replace("_", " ")

	def to_core(self) -> MoralValue:
		"""Project the jurisprudential verdict onto the shared comparison scale."""
		if self is IslamicMoralValue.OBLIGATORY:
			return MoralValue.GOOD
		if self is IslamicMoralValue.RECOMMENDED:
			return MoralValue.GOOD
		if self is IslamicMoralValue.FORBIDDEN:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""State what the implemented rule concluded, in jurisprudential terms."""
		if self is IslamicMoralValue.OBLIGATORY:
			return (
				"Required (farḍ/wājib) by the assessed revealed ruling; the "
				"epistemic strength of the evidence is reported separately"
			)
		if self is IslamicMoralValue.RECOMMENDED:
			return (
				"Recommended (mustaḥabb) by the assessed revealed ruling; it is not "
				"required, whatever the strength of the evidence"
			)
		if self is IslamicMoralValue.PERMITTED:
			return (
				"Permitted (mubāḥ): explicitly allowed, or left permitted because no "
				"revealed ruling applies; silence creates no obligation"
			)
		if self is IslamicMoralValue.DISAPPROVED:
			return (
				"Disapproved (makrūh) by the assessed revealed ruling; it is not "
				"forbidden, whatever the strength of the evidence"
			)
		if self is IslamicMoralValue.FORBIDDEN:
			return (
				"Forbidden (ḥarām) by the assessed revealed ruling; the epistemic "
				"strength of the evidence is reported separately"
			)
		if self is IslamicMoralValue.INTERPRETIVE_CONFLICT:
			return (
				"Retained public vocabulary for a scope marker; the corrected rule "
				"does not produce it, because an opposing reason judgment does not "
				"create an interpretive conflict on the declared Ashʿarī reading"
			)
		return "A required premise is unknown; the engine does not substitute a default"


RULING_CATEGORY = PremiseDefinition(
	key="islamic.ruling_category",
	title="Revealed ruling category",
	description=(
		"The assessed jurisprudential category of the revealed ruling: obligatory, "
		"recommended, permitted, disapproved, forbidden, silent, or unknown."
	),
	semantics=(
		"The application's juristic assessment of the category the revealed "
		"evidence establishes. OBLIGATORY is farḍ/wājib; RECOMMENDED is "
		"mustaḥabb; PERMITTED is mubāḥ; DISAPPROVED is makrūh; FORBIDDEN is "
		"ḥarām. SILENT means no revealed ruling addresses the act; it is the "
		"absence of a ruling, not a category inferred from reason. UNKNOWN means "
		"the assessment is unavailable. The category is separate from the "
		"strength of the evidence: a probable command can still establish an "
		"obligation with probable confidence."
	),
	semantics_id="islamic.ruling_category.v1",
	owner="islamic",
	value_type=EnumType(RevealedRuling),
	domain_note=(
		"One of OBLIGATORY, RECOMMENDED, PERMITTED, DISAPPROVED, FORBIDDEN, SILENT, or UNKNOWN."
	),
)


EPISTEMIC_STRENGTH = PremiseDefinition(
	key="islamic.epistemic_strength",
	title="Epistemic strength of the evidence",
	description=(
		"The assessed strength of the revealed evidence: definitive (qaṭʿī), "
		"probable (ẓannī), or unknown."
	),
	semantics=(
		"DEFINITIVE means the evidence admits no material doubt about its "
		"attribution and meaning; PROBABLE means the evidence is probabilistic; "
		"UNKNOWN means the assessment is unavailable. This premise qualifies the "
		"confidence of the ruling, not its category. It replaces the first-pass "
		"equation of qaṭʿī/ẓannī transmission with wājib/mustaḥabb. The engine "
		"cannot grade a ḥadīth or inspect an isnād; the application supplies the "
		"assessment."
	),
	semantics_id="islamic.epistemic_strength.v1",
	owner="islamic",
	value_type=EnumType(EpistemicStrength),
	domain_note="One of DEFINITIVE, PROBABLE, or UNKNOWN.",
)


TEXT_STATUS = PremiseDefinition(
	key="islamic.text_status",
	title="Textual status",
	description=(
		"The combined strength and polarity of the revealed text bearing on the "
		"action: definitive or probable command or prohibition, explicit "
		"permission, silence, or unknown."
	),
	semantics=(
		"Retained public vocabulary for a combined strength-and-polarity report. "
		"DEFINITIVE_COMMAND means a definitive revealed text (qaṭʿī) is assessed "
		"to require the act; DEFINITIVE_PROHIBITION means one forbids it; "
		"PROBABLE_COMMAND means a probable text (ẓannī) is assessed to require it; "
		"PROBABLE_PROHIBITION means one forbids it; EXPLICIT_PERMISSION means the "
		"text explicitly leaves it permitted; SILENT means no revealed text "
		"addresses it; UNKNOWN means the assessment is unavailable. The combined "
		"form encouraged the first-pass error of mapping probable commands to "
		"RECOMMENDED, so version 3 does not bind it. Use islamic.ruling_category "
		"and islamic.epistemic_strength separately."
	),
	semantics_id="islamic.text_status.v2",
	owner="islamic",
	value_type=EnumType(TextualStatus),
	domain_note=(
		"One of DEFINITIVE_COMMAND, DEFINITIVE_PROHIBITION, PROBABLE_COMMAND, "
		"PROBABLE_PROHIBITION, EXPLICIT_PERMISSION, SILENT, or UNKNOWN. Not bound "
		"by the current contract."
	),
	version="2",
)


TEXT_SOURCE = PremiseDefinition(
	key="islamic.text_source",
	title="Assessment source",
	description=(
		"The provenance of the textual assessment: Qur'an, mutawātir sunna, āḥād "
		"sunna, consensus, analogy, none, or unknown."
	),
	semantics=(
		"Application audit metadata for the provenance of the assessment. It is "
		"not a verdict input: the assessed category and epistemic strength carry "
		"what the rule reads, so the source cannot change the jurisprudential "
		"category. The first-pass contract bound this premise; because that "
		"binding could not change a verdict, version 2 removed it and version 3 "
		"keeps it unbound. The engine cannot verify the source, grade a ḥadīth, or "
		"inspect an isnād; those remain external."
	),
	semantics_id="islamic.text_source.v2",
	owner="islamic",
	value_type=EnumType(TextSource),
	domain_note=(
		"One of QURAN, MUTAWATIR_SUNNA, AHAD_SUNNA, CONSENSUS, ANALOGY, NONE, or "
		"UNKNOWN. Not bound by the current contract."
	),
	version="2",
)


REASON_JUDGMENT = PremiseDefinition(
	key="islamic.reason_judgment",
	title="Independent reason judgment",
	description=(
		"What unaided human reason is assessed to deliver about the act, apart "
		"from the revealed text: confirmation, opposition, silence, or unknown."
	),
	semantics=(
		"CONFIRMS means reason judges the act good; OPPOSES means it judges the act "
		"bad; SILENT means reason delivers no judgment; UNKNOWN means no assessment "
		"is available. On the Ashʿarī reading this premise does not ground or remove "
		"an obligation and does not overturn a revealed ruling. The corrected rule "
		"reads it only to report the apparent tension in the explanation and "
		"limitations; it does not return INTERPRETIVE_CONFLICT. The Muʿtazilī rival "
		"would treat reason as an independent source; this engine does not."
	),
	semantics_id="islamic.reason_judgment.v2",
	owner="islamic",
	value_type=EnumType(ReasonJudgment),
	domain_note="One of CONFIRMS, OPPOSES, SILENT, or UNKNOWN.",
	version="2",
)


@dataclass(frozen=True, slots=True)
class IslamicPremises:
	"""The typed view this engine reads; fields follow the binding order."""

	ruling_category: RevealedRuling
	epistemic_strength: EpistemicStrength
	reason_judgment: ReasonJudgment


ISLAMIC_ETHICS_CONTRACT = EngineContract(
	engine_id="islamic_ethics",
	display_name="Islamic (Ashʿarī)",
	version="3",
	verdict_type=IslamicMoralValue,
	premise_type=IslamicPremises,
	evaluand="an action's jurisprudential category under revealed law",
	question=(
		"What jurisprudential category does the assessed revealed ruling assign "
		"to the act, and with what epistemic strength, given the independent "
		"judgment of unaided reason?"
	),
	interpretation_id="islamic.ashari-five-categories.v3",
	maturity="preview",
	public_sources=(
		"Qur'an, trans. J. M. Rodwell (1861; Project Gutenberg #2800)",
		("Atif Khalil, 'Ethics in Islam', St Andrews Encyclopaedia of Theology (2025)"),
		("Frank Griffel, 'al-Ghazālī', Stanford Encyclopedia of Philosophy (rev. 2026)"),
		(
			"Fouad Ben Ahmed and Robert Pasnau, 'Ibn Rushd [Averroes]', Stanford "
			"Encyclopedia of Philosophy (rev. 2025)"
		),
		(
			"Ibn Rushd, The Philosophy and Theology of Averroes, trans. Mohammad "
			"Jamil-ur-Rahman (Baroda, 1921)"
		),
	),
	bindings=(
		PremiseBinding(
			RULING_CATEGORY,
			"ruling_category",
			"The assessed jurisprudential category of the revealed ruling.",
		),
		PremiseBinding(
			EPISTEMIC_STRENGTH,
			"epistemic_strength",
			"The assessed strength of the evidence for that ruling.",
		),
		PremiseBinding(
			REASON_JUDGMENT,
			"reason_judgment",
			"What unaided reason is assessed to deliver; reported, not authoritative.",
		),
	),
)

_CONSIDERED_PREMISES: tuple[str, ...] = (
	RULING_CATEGORY.key,
	EPISTEMIC_STRENGTH.key,
	REASON_JUDGMENT.key,
)

_REVELATION_SOURCES: tuple[str, ...] = (
	"Qur'an 17:15, trans. J. M. Rodwell (1861)",
	"Qur'an 16:90, trans. J. M. Rodwell (1861)",
	"Atif Khalil, 'Ethics in Islam', St Andrews Encyclopaedia of Theology (2025)",
)

_REASON_SOURCES: tuple[str, ...] = (
	"Atif Khalil, 'Ethics in Islam', St Andrews Encyclopaedia of Theology (2025)",
	"Ibn Rushd, The Philosophy and Theology of Averroes, trans. Mohammad "
	"Jamil-ur-Rahman (Baroda, 1921)",
)


def _strength_phrase(strength: EpistemicStrength) -> str:
	"""Return the human-readable strength phrase for an explanation."""
	if strength is EpistemicStrength.DEFINITIVE:
		return "definitive (qaṭʿī)"
	if strength is EpistemicStrength.PROBABLE:
		return "probable (ẓannī)"
	return "unknown"


def _reason_sentence(reason: ReasonJudgment) -> str:
	"""Return a case-specific sentence about the independent reason judgment."""
	if reason is ReasonJudgment.CONFIRMS:
		return (
			"Independent reason is assessed to concur with the ruling, but on this "
			"school reason does not ground or strengthen the obligation."
		)
	if reason is ReasonJudgment.OPPOSES:
		return (
			"Independent reason is assessed to oppose the ruling. On the Ashʿarī "
			"reading reason has no independent authority to overturn revelation, so "
			"the revealed category stands; reconciling the apparent tension by "
			"taʾwīl or juristic reasoning is outside this engine."
		)
	if reason is ReasonJudgment.SILENT:
		return "Independent reason is assessed to deliver no judgment about the act."
	return "The independent reason judgment is not reported."


class AshariEngine(MoralEngine[IslamicPremises, IslamicMoralValue]):
	"""Apply the declared early Ashʿarī divine-command reading.

	The revealed ruling category determines the jurisprudential category. The
	epistemic strength qualifies the explanation; it does not change the
	category. Reason is not a second source of obligation, and an opposing
	reason judgment does not create an interpretive conflict: the revealed
	category stands with a note that interpretation is outside the engine. The
	action text and the assessment's provenance are deliberately unread.
	"""

	contract = ISLAMIC_ETHICS_CONTRACT

	def assess_case(self, action: str, premises: IslamicPremises) -> EngineAssessment:
		"""Return the verdict the implemented Ashʿarī rule derives."""
		# Without a ruling assessment the engine cannot classify the act.
		if premises.ruling_category is RevealedRuling.UNKNOWN:
			return EngineAssessment(
				verdict=IslamicMoralValue.UNDETERMINED,
				branch_id="unknown_ruling_category",
				explanation=(
					"The application does not report which jurisprudential category "
					"the revealed evidence establishes. The engine does not substitute "
					"a default."
				),
				decisive_premises=(RULING_CATEGORY.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_REVELATION_SOURCES,
				limitations=("An unknown ruling is not permission.",),
			)

		# Silence is the absence of a revealed ruling, not a probable ruling.
		# It creates no obligation (Q 17:15) and does not depend on strength.
		if premises.ruling_category is RevealedRuling.SILENT:
			return EngineAssessment(
				verdict=IslamicMoralValue.PERMITTED,
				branch_id="silent_text_no_ruling",
				explanation=(
					"The assessed revealed ruling is SILENT: no revealed text "
					"addresses the act. On this school there is no obligation without "
					"revelation (Q 17:15), so the act is permitted. Silence is not a "
					"probable command. "
					f"{_reason_sentence(premises.reason_judgment)}"
				),
				decisive_premises=(RULING_CATEGORY.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(
					_REVELATION_SOURCES
					if premises.reason_judgment is not ReasonJudgment.OPPOSES
					else _REASON_SOURCES
				),
				limitations=self._limitations(premises),
			)

		# Explicit permission is a ruling, but it is still permission. Strength
		# qualifies the explanation; it cannot turn permission into obligation.
		if premises.ruling_category is RevealedRuling.PERMITTED:
			return EngineAssessment(
				verdict=IslamicMoralValue.PERMITTED,
				branch_id="permitted_ruling",
				explanation=(
					"The assessed revealed ruling permits the act (mubāḥ). "
					f"The evidence is {_strength_phrase(premises.epistemic_strength)}. "
					f"{_reason_sentence(premises.reason_judgment)}"
				),
				decisive_premises=(RULING_CATEGORY.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(
					_REVELATION_SOURCES
					if premises.reason_judgment is not ReasonJudgment.OPPOSES
					else _REASON_SOURCES
				),
				limitations=self._limitations(premises)
				+ ("Permission is not a recommendation; the comparison projection is neutral.",),
			)

		# The remaining categories depend on the strength assessment for their
		# confidence label, so an unreported strength leaves the case undetermined.
		if premises.epistemic_strength is EpistemicStrength.UNKNOWN:
			return EngineAssessment(
				verdict=IslamicMoralValue.UNDETERMINED,
				branch_id="unknown_epistemic_strength",
				explanation=(
					f"The assessed ruling is {premises.ruling_category.name}, but the "
					"application does not report whether the evidence is definitive "
					"(qaṭʿī) or probable (ẓannī). The category and its confidence "
					"cannot be reported together."
				),
				decisive_premises=(EPISTEMIC_STRENGTH.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_REVELATION_SOURCES,
				limitations=(
					"Unknown evidential strength is not a default; the engine does not "
					"assume definitive evidence.",
				),
			)

		verdict, branch_name = self._category_verdict(premises.ruling_category)
		strength = _strength_phrase(premises.epistemic_strength)
		return EngineAssessment(
			verdict=verdict,
			branch_id=f"{branch_name}_{premises.epistemic_strength.name.lower()}",
			explanation=(
				f"The assessed revealed ruling is {premises.ruling_category.name} "
				f"with {strength} evidence, so the jurisprudential category is "
				f"{verdict.name}. {_reason_sentence(premises.reason_judgment)}"
			),
			decisive_premises=(
				RULING_CATEGORY.key,
				EPISTEMIC_STRENGTH.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=(
				_REVELATION_SOURCES
				if premises.reason_judgment is not ReasonJudgment.OPPOSES
				else _REASON_SOURCES
			),
			limitations=self._limitations(premises),
		)

	def _category_verdict(self, category: RevealedRuling) -> tuple[IslamicMoralValue, str]:
		"""Map one revealed category to its verdict and branch name."""
		if category is RevealedRuling.OBLIGATORY:
			return (IslamicMoralValue.OBLIGATORY, "obligatory")
		if category is RevealedRuling.RECOMMENDED:
			return (IslamicMoralValue.RECOMMENDED, "recommended")
		if category is RevealedRuling.DISAPPROVED:
			return (IslamicMoralValue.DISAPPROVED, "disapproved")
		if category is RevealedRuling.FORBIDDEN:
			return (IslamicMoralValue.FORBIDDEN, "forbidden")
		# SILENT, PERMITTED, and UNKNOWN returned earlier; this is defensive.
		return (IslamicMoralValue.UNDETERMINED, "undetermined")

	def _limitations(self, premises: IslamicPremises) -> tuple[str, ...]:
		"""Return limitations that match the supplied reason judgment."""
		if premises.reason_judgment is ReasonJudgment.OPPOSES:
			return (
				"The engine does not perform the taʾwīl or juristic reasoning that "
				"might reconcile the apparent conflict between reason and revelation.",
				"The ruling category and evidence strength are supplied assessments; "
				"the engine does not grade the evidence.",
			)
		return (
			"The ruling category and evidence strength are supplied assessments; "
			"the engine does not grade the evidence.",
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict when the supplied subset already fixes the category."""
		category = supplied.get(RULING_CATEGORY.key)
		if not isinstance(category, RevealedRuling):
			return None
		if category is RevealedRuling.SILENT:
			return EngineAssessment(
				verdict=IslamicMoralValue.PERMITTED,
				branch_id="silent_text_no_ruling_sufficient_subset",
				explanation=(
					"The supplied ruling category is SILENT: no revealed text "
					"addresses the act. No obligation arises without revelation "
					"(Q 17:15), so the act is permitted."
				),
				decisive_premises=(RULING_CATEGORY.key,),
				considered_premises=(RULING_CATEGORY.key,),
				sources=_REVELATION_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		if category is RevealedRuling.PERMITTED:
			return EngineAssessment(
				verdict=IslamicMoralValue.PERMITTED,
				branch_id="permitted_ruling_sufficient_subset",
				explanation=(
					"The supplied ruling category permits the act. Permission is not "
					"obligation, and the missing strength assessment cannot change it."
				),
				decisive_premises=(RULING_CATEGORY.key,),
				considered_premises=(RULING_CATEGORY.key,),
				sources=_REVELATION_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		strength = supplied.get(EPISTEMIC_STRENGTH.key)
		if not isinstance(strength, EpistemicStrength):
			return None
		if strength is EpistemicStrength.UNKNOWN:
			return None
		verdict, branch_name = self._category_verdict(category)
		if verdict is IslamicMoralValue.UNDETERMINED:
			return None
		return EngineAssessment(
			verdict=verdict,
			branch_id=f"{branch_name}_{strength.name.lower()}_sufficient_subset",
			explanation=(
				f"The supplied ruling category is {category.name} with "
				f"{_strength_phrase(strength)} evidence. The category is fixed; any "
				"missing reason assessment cannot change it."
			),
			decisive_premises=(RULING_CATEGORY.key, EPISTEMIC_STRENGTH.key),
			considered_premises=tuple(key for key in _CONSIDERED_PREMISES if key in supplied),
			sources=_REVELATION_SOURCES,
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)


__all__ = [
	"EPISTEMIC_STRENGTH",
	"ISLAMIC_ETHICS_CONTRACT",
	"REASON_JUDGMENT",
	"RULING_CATEGORY",
	"TEXT_SOURCE",
	"TEXT_STATUS",
	"AshariEngine",
	"EpistemicStrength",
	"IslamicMoralValue",
	"IslamicPremises",
	"ReasonJudgment",
	"RevealedRuling",
	"TextSource",
	"TextualStatus",
]
