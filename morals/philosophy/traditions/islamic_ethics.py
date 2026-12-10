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

The verdict vocabulary is the five jurisprudential categories (aḥkām):
obligatory (farḍ/wājib), recommended (mustaḥabb), permitted (mubāḥ),
disapproved (makrūh), and forbidden (ḥarām), plus UNDETERMINED and the scope
marker INTERPRETIVE_CONFLICT. The categories are jurisprudential, not Qur'anic
vocabulary; the Qur'an is not a code.

The engine does not perform ijtihād. The application supplies the assessed
textual status and an independent reason judgment. The provenance of that
assessment was a first-pass binding that could not change the verdict; the
version-2 contract does not read it, and ``TextSource`` remains public
vocabulary for the application's audit metadata. The engine cannot grade
ḥadīth, inspect an isnād, decide abrogation or specification, consult a
madhhab, or weigh maṣlaḥa; those remain external. A verdict is not a fatwa.

The Muʿtazilī rationalist rival is declared, not blended in: on that view reason
can discern objective good and evil, revelation confirms what reason knows, and
God cannot command injustice. This engine never infers an obligation from
reason. When the supplied premises set a definitive text against an opposing
reason judgment, it returns INTERPRETIVE_CONFLICT rather than choose, because
reconciling them requires taʾwīl or juristic reasoning the engine cannot
perform. The Māturīdī middle position, falsafa, and Sufi virtue ethics are also
declared rivals, not implemented here.
"""

from dataclasses import dataclass
from enum import auto

from ..base import MoralEnumBase
from ..contracts import (
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class TextualStatus(MoralEnumBase):
	"""The assessed strength and polarity of the revealed text."""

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
			return "Required by a definitive revealed command (farḍ/wājib)"
		if self is IslamicMoralValue.RECOMMENDED:
			return "Recommended by a probable revealed command; it is not required (mustaḥabb)"
		if self is IslamicMoralValue.PERMITTED:
			return (
				"Permitted (mubāḥ): explicitly allowed, or left permitted because no "
				"revealed ruling applies; silence creates no obligation"
			)
		if self is IslamicMoralValue.DISAPPROVED:
			return "Disapproved by a probable revealed prohibition; it is not forbidden (makrūh)"
		if self is IslamicMoralValue.FORBIDDEN:
			return "Forbidden by a definitive revealed prohibition (ḥarām)"
		if self is IslamicMoralValue.INTERPRETIVE_CONFLICT:
			return (
				"A definitive revealed text and an opposing reason judgment are both "
				"supplied; the engine cannot perform the interpretation that would reconcile them"
			)
		return "A required premise is unknown; the engine does not substitute a default"


TEXT_STATUS = PremiseDefinition(
	key="islamic.text_status",
	title="Textual status",
	description=(
		"The assessed strength and polarity of the revealed text bearing on the "
		"action: definitive or probable command or prohibition, explicit "
		"permission, silence, or unknown."
	),
	semantics=(
		"DEFINITIVE_COMMAND means a definitive revealed text (qaṭʿī) requires the "
		"act; DEFINITIVE_PROHIBITION means one forbids it; PROBABLE_COMMAND means a "
		"probable text (ẓannī) recommends it; PROBABLE_PROHIBITION means one "
		"discourages it; EXPLICIT_PERMISSION means the text explicitly leaves it "
		"permitted; SILENT means no revealed text addresses it; UNKNOWN means the "
		"assessment is unavailable. This premise is the application's juristic "
		"assessment, not the text itself; the engine does not derive it."
	),
	semantics_id="islamic.text_status.v1",
	owner="islamic",
	value_type=EnumType(TextualStatus),
	domain_note=(
		"One of DEFINITIVE_COMMAND, DEFINITIVE_PROHIBITION, PROBABLE_COMMAND, "
		"PROBABLE_PROHIBITION, EXPLICIT_PERMISSION, SILENT, or UNKNOWN."
	),
)


TEXT_SOURCE = PremiseDefinition(
	key="islamic.text_source",
	title="Assessment source",
	description=(
		"The provenance of the textual assessment: Qur'an, mutawātir sunna, āḥād "
		"sunna, consensus, analogy, none, or unknown."
	),
	semantics=(
		"The source from which the application derived the textual status. It is "
		"application audit metadata, not a verdict input: the assessed status "
		"already carries the strength and polarity, so the source cannot change "
		"the jurisprudential category. The first-pass contract bound this premise; "
		"because that binding could not change a verdict, version 2 does not read "
		"it. The engine cannot verify the source, grade a ḥadīth, or inspect an "
		"isnād; those remain external."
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
		"an obligation. It is read only to detect an apparent conflict with a "
		"definitive text, which the engine refuses to resolve. The Muʿtazilī rival "
		"would treat reason as an independent source; this engine does not."
	),
	semantics_id="islamic.reason_judgment.v1",
	owner="islamic",
	value_type=EnumType(ReasonJudgment),
	domain_note="One of CONFIRMS, OPPOSES, SILENT, or UNKNOWN.",
)


@dataclass(frozen=True, slots=True)
class IslamicPremises:
	"""The typed view this engine reads; fields follow the binding order."""

	text_status: TextualStatus
	reason_judgment: ReasonJudgment


ISLAMIC_ETHICS_CONTRACT = EngineContract(
	engine_id="islamic_ethics",
	display_name="Islamic (Ashʿarī)",
	version="2",
	verdict_type=IslamicMoralValue,
	premise_type=IslamicPremises,
	bindings=(
		PremiseBinding(
			TEXT_STATUS,
			"text_status",
			(
				"The application's assessment of what the revealed text requires, "
				"forbids, permits, or leaves unaddressed."
			),
		),
		PremiseBinding(
			REASON_JUDGMENT,
			"reason_judgment",
			"What independent reason is assessed to deliver, used only to flag a definitive conflict.",
		),
	),
)


class AshariEngine(MoralEngine[IslamicPremises, IslamicMoralValue]):
	"""Apply the declared early Ashʿarī divine-command reading.

	The revealed assessment determines the jurisprudential category. Reason is
	not a second source of obligation. When a definitive text and an opposing
	reason judgment are both supplied, the engine returns a scope marker rather
	than adjudicate: the school would resolve the case in favor of revelation,
	but doing so here would require interpretation the engine cannot perform.
	The action text and the assessment's provenance are deliberately unread.
	"""

	contract = ISLAMIC_ETHICS_CONTRACT

	def evaluate_case(self, action: str, premises: IslamicPremises) -> IslamicMoralValue:
		"""Return the verdict the implemented Ashʿarī rule derives."""
		# Without an assessment the engine cannot classify the act. This is the
		# only branch that uses the verdict UNDETERMINED; a missing premise is
		# reported by the runner before the rule runs.
		if premises.text_status is TextualStatus.UNKNOWN:
			return IslamicMoralValue.UNDETERMINED

		# On this school a definitive text is decisive and reason does not
		# overturn it. The engine nevertheless refuses to manufacture the taʾwīl
		# or juristic reasoning that would reconcile an apparent contradiction,
		# so it marks the case as outside its interpretive scope.
		if premises.reason_judgment is ReasonJudgment.OPPOSES and premises.text_status in (
			TextualStatus.DEFINITIVE_COMMAND,
			TextualStatus.DEFINITIVE_PROHIBITION,
		):
			return IslamicMoralValue.INTERPRETIVE_CONFLICT

		# The five jurisprudential categories. Definitive texts yield obligation
		# or prohibition; probable texts yield recommendation or discouragement.
		if premises.text_status is TextualStatus.DEFINITIVE_COMMAND:
			return IslamicMoralValue.OBLIGATORY
		if premises.text_status is TextualStatus.DEFINITIVE_PROHIBITION:
			return IslamicMoralValue.FORBIDDEN
		if premises.text_status is TextualStatus.PROBABLE_COMMAND:
			return IslamicMoralValue.RECOMMENDED
		if premises.text_status is TextualStatus.PROBABLE_PROHIBITION:
			return IslamicMoralValue.DISAPPROVED

		# Explicit permission and silence both leave the act permitted. They are
		# not the same ruling: silence is the absence of a revealed ruling, and on
		# the Ashʿarī view it cannot generate an obligation (Q 17:15). The shared
		# verdict keeps the five-category vocabulary; the gloss records the
		# difference.
		if premises.text_status is TextualStatus.EXPLICIT_PERMISSION:
			return IslamicMoralValue.PERMITTED
		if premises.text_status is TextualStatus.SILENT:
			return IslamicMoralValue.PERMITTED

		# The enum is exhaustive; this is a defensive fallback for an unknown
		# member introduced by a future revision.
		return IslamicMoralValue.UNDETERMINED


__all__ = [
	"ISLAMIC_ETHICS_CONTRACT",
	"REASON_JUDGMENT",
	"TEXT_SOURCE",
	"TEXT_STATUS",
	"AshariEngine",
	"IslamicMoralValue",
	"IslamicPremises",
	"ReasonJudgment",
	"TextSource",
	"TextualStatus",
]
