#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Nietzsche's diagnostic of the valuation an action expresses.

The evaluand is a valuation, a practice, or an agent's mode of valuing, not
the deontic status of an act. BGE 260 says the designations of moral value
were "at first applied to MEN; and were only derivatively and at a later
period applied to ACTIONS." The engine therefore asks what type of valuation
an action expresses, and separately whether that valuation affirms or denies
life:

* ``NOBLE_VALUATION``: self-reverent and creative, without ressentiment, herd
  conformity, or life-denial. It may honor rank and it may appropriate.
* ``SLAVE_VALUATION``: reactive, ressentiment-driven, herd-conforming, and
  life-denying. Its "no" is its creative deed (GM I:10).
* ``MIXED_VALUATION``: noble and slave elements are both present. BGE 260 says
  the two moralities can be confused "even in the same man, within one soul."
* ``UNDIAGNOSED``: the supplied indicators do not establish a type. This is
  not a moral verdict and not a default slave label.

Rank order is reported as its own field in the full diagnosis. It reinforces a
type but does not by itself determine it: a denial of rank beside otherwise full
noble evidence is recorded as a tension in the diagnosis, not converted into a
``MIXED_VALUATION`` label that would claim slave elements the case does not
supply. Appropriation is likewise reported and is not a moral defect.

The life-affirmation dimension is reported separately because the same
valuation type can affirm life in one respect and deny it in another. The
engine does not return a deontic verdict. Its ``to_core()`` mapping is a
declared, lossy comparison projection, not a claim that an act is permitted
or forbidden.

Nietzsche is an anti-realist about value (SEP), so the diagnosis is not
objective moral truth. The engine does not model his genealogy as a method,
the agent's psychology or history, the Übermensch, the eternal recurrence,
the full typology of the ascetic ideal, or his politics.

``NietzscheanDiagnosticEngine`` is the corrected 0.8 rule and is the
canonical ``nietzschean`` registration. The published name
``NietzscheanEngine`` refers to the same class. The v1 act classifier is
preserved in the immutable 0.7.0 release. The complete-context compatibility
path cannot supply the corrected premises, so those calls report the engine
undetermined until the case migration supplies assessed indicators.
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

ANTI_REALIST_CAVEAT = (
	"This is a perspective-indexed diagnostic, not objective moral truth. The SEP "
	"records that Nietzsche is an anti-realist about value: he takes neither his "
	"positive vision nor the critique that depends upon it to have any special "
	"epistemic status."
)

CORE_PROJECTION_CAVEAT = (
	"to_core() is a lossy comparison device. For the valuation type it maps "
	"NOBLE_VALUATION to GOOD, SLAVE_VALUATION to BAD, and MIXED_VALUATION and "
	"UNDIAGNOSED to NEUTRAL; for the life-affirmation dimension it maps AFFIRMING "
	"to GOOD, DENYING to BAD, and AMBIVALENT and UNSPECIFIED to NEUTRAL. Neither "
	"mapping asserts that any act is permissible or impermissible, and the "
	"valuation mapping erases the perspective index that the master/slave "
	"distinction is about."
)

NOT_MODELED = (
	"Nietzsche's genealogy as a method (GM Preface 6)",
	"the agent's psychology, history, and social position",
	"the Übermensch (overman)",
	"the eternal recurrence (GS 341; Zarathustra, The Convalescent)",
	"the full typology of the ascetic ideal",
	"Nietzsche's politics and the reception of rank and slavery",
	"the posthumous Will to Power compilation",
)


class IndicatorAssessment(MoralEnumBase):
	"""Whether a case affirms, denies, or leaves unassessed one indicator.

	``UNSPECIFIED`` is not the same as ``ABSENT``. A case author who has not
	assessed an indicator says so, and the engine returns an undiagnosed
	result rather than guessing.
	"""

	PRESENT = auto()
	ABSENT = auto()
	UNSPECIFIED = auto()


class RankOrder(MoralEnumBase):
	"""How a valuation orders persons and values by rank.

	BGE 260 makes the order of rank internal to noble valuation: the noble
	type separates himself from those in whom the opposite disposition
	displays itself, honors what he recognizes in himself, and has duties
	only to his equals. Slave morality denies that rank. The enum is
	deliberately coarse and does not represent a political order.
	"""

	AFFIRMS_RANK = auto()
	DENIES_RANK = auto()
	INDIFFERENT = auto()
	UNSPECIFIED = auto()


class NietzscheanLifeAffirmation(MoralEnumBase):
	"""The separately reported life-affirmation dimension.

	This dimension asks whether a valuation says yes to life, including
	suffering and struggle, or condemns life, the body, and the highest types.
	It is not the same question as the noble/slave typology, and the engine
	reports the two separately.
	"""

	AFFIRMING = auto()
	DENYING = auto()
	AMBIVALENT = auto()
	UNSPECIFIED = auto()

	def to_core(self) -> MoralValue:
		"""Project the dimension for comparison, through a declared lossy device."""
		if self is NietzscheanLifeAffirmation.AFFIRMING:
			return MoralValue.GOOD
		if self is NietzscheanLifeAffirmation.DENYING:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the dimension in one sentence."""
		if self is NietzscheanLifeAffirmation.AFFIRMING:
			return (
				"Life-affirming: the valuation says yes to life, including struggle, "
				"from self-reverence or creative overflow"
			)
		if self is NietzscheanLifeAffirmation.DENYING:
			return (
				"Life-denying: the valuation condemns life, the body, suffering, or the "
				"highest types, or expresses ressentiment and herd conformity"
			)
		if self is NietzscheanLifeAffirmation.AMBIVALENT:
			return (
				"Ambivalent: the valuation contains both life-affirming and life-denying "
				"elements at once"
			)
		return "Life-affirmation not specified: the supplied indicators do not establish it"


class NietzscheanValuation(PhilosophicalMoralValue):
	"""The corrected verdict: a diagnostic type, not a deontic act grade.

	The members name the origin and direction of a valuation. They do not
	name a permission, an obligation, or a single all-things-considered moral
	grade. ``MIXED_VALUATION`` and ``UNDIAGNOSED`` are substantive outcomes,
	not fallbacks to a slave label.
	"""

	NOBLE_VALUATION = auto()
	SLAVE_VALUATION = auto()
	MIXED_VALUATION = auto()
	UNDIAGNOSED = auto()

	def to_core(self) -> MoralValue:
		"""Map the diagnostic to the shared scale through the declared lossy projection.

		The mapping is for the comparison table only. See
		``CORE_PROJECTION_CAVEAT``.
		"""
		if self is NietzscheanValuation.NOBLE_VALUATION:
			return MoralValue.GOOD
		if self is NietzscheanValuation.SLAVE_VALUATION:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe what the diagnostic concluded, without presenting it as moral truth."""
		if self is NietzscheanValuation.NOBLE_VALUATION:
			return (
				"Diagnostic: a noble, self-reverent valuation that creates from overflow. "
				"This is a lossy comparison projection, not a deontic verdict or objective "
				"moral grade"
			)
		if self is NietzscheanValuation.SLAVE_VALUATION:
			return (
				"Diagnostic: a slave valuation whose reactive 'no' and ressentiment give "
				"birth to values. This is a lossy comparison projection, not a deontic "
				"verdict or objective moral grade"
			)
		if self is NietzscheanValuation.MIXED_VALUATION:
			return (
				"Diagnostic: a mixed valuation with both noble and slave elements; BGE 260 "
				"says the two can coexist in one soul. This is a lossy comparison "
				"projection, not a deontic verdict"
			)
		return (
			"Diagnostic: the supplied indicators do not establish a valuation type. This "
			"is not a moral verdict and not a default slave label"
		)


SELF_REVERENCE = PremiseDefinition(
	key="nietzschean.self_reverence",
	title="Self-reverence",
	description=(
		"The valuation treats the agent's own standards as authoritative rather than "
		"seeking external approval."
	),
	semantics=(
		"PRESENT when the valuation 'regards HIMSELF as a determiner of values' and "
		"does not require to be approved of (BGE 260); ABSENT when it measures itself "
		"by external, herd, or divine approval; UNSPECIFIED when the case does not "
		"assess it. This is an indicator of a mode of valuing, not the verdict."
	),
	semantics_id="nietzschean.self_reverence.v1",
	owner="nietzschean",
	value_type=EnumType(IndicatorAssessment),
	domain_note="PRESENT, ABSENT, or UNSPECIFIED.",
)

CREATIVE_OVERFLOW = PremiseDefinition(
	key="nietzschean.creative_overflow",
	title="Creative overflow",
	description=(
		"The valuation creates, gives, expands, or incorporates from abundance rather "
		"than merely reacting, conserving, or compensating."
	),
	semantics=(
		"PRESENT when the valuation springs from the 'feeling of plenitude, of power, "
		"which seeks to overflow' and bestows from super-abundance (BGE 260), or when "
		"it acts and grows spontaneously rather than reacting (GM I:10); ABSENT when "
		"it only reacts, conserves, or compensates; UNSPECIFIED when the case does not "
		"assess it."
	),
	semantics_id="nietzschean.creative_overflow.v1",
	owner="nietzschean",
	value_type=EnumType(IndicatorAssessment),
	domain_note="PRESENT, ABSENT, or UNSPECIFIED.",
)

RESSENTIMENT = PremiseDefinition(
	key="nietzschean.ressentiment",
	title="Ressentiment",
	description=(
		"The valuation's purpose is imaginary revenge, compensation, leveling, or "
		"making the strong weak."
	),
	semantics=(
		"PRESENT when the valuation begins from the reactive desire for imaginary "
		"revenge or compensation, and its 'no' is its creative deed (GM I:10; GM "
		"I:13); ABSENT when no such reactive purpose is present; UNSPECIFIED when the "
		"case does not assess it. Ressentiment is a technical term, not ordinary "
		"resentment."
	),
	semantics_id="nietzschean.ressentiment.v1",
	owner="nietzschean",
	value_type=EnumType(IndicatorAssessment),
	domain_note="PRESENT, ABSENT, or UNSPECIFIED.",
)

HERD_CONFORMITY = PremiseDefinition(
	key="nietzschean.herd_conformity",
	title="Herd conformity",
	description=(
		"The valuation adopts the herd's 'good' because it is approved or safe, or "
		"from fear of the neighbor."
	),
	semantics=(
		"PRESENT when the valuation is 'essentially the morality of utility' and "
		"honors sympathy, patience, humility, and friendliness because they alleviate "
		"suffering and win approval (BGE 260), or when it is 'the prudence of the "
		"lowest order' (GM I:13); ABSENT when approval and safety are not its ground; "
		"UNSPECIFIED when the case does not assess it."
	),
	semantics_id="nietzschean.herd_conformity.v1",
	owner="nietzschean",
	value_type=EnumType(IndicatorAssessment),
	domain_note="PRESENT, ABSENT, or UNSPECIFIED.",
)

LIFE_DENIAL = PremiseDefinition(
	key="nietzschean.life_denial",
	title="Life-denial",
	description=(
		"The valuation condemns life, suffering, the body, or the highest types; it "
		"expresses the ascetic ideal or a will to the denial of life."
	),
	semantics=(
		"PRESENT when the valuation treats life, the body, or struggle as something to "
		"be condemned, escaped, or suppressed, or when it is 'a Will to the DENIAL of "
		"life' (BGE 259; GM Preface 6); ABSENT when it affirms life, including "
		"suffering and struggle; UNSPECIFIED when the case does not assess it."
	),
	semantics_id="nietzschean.life_denial.v1",
	owner="nietzschean",
	value_type=EnumType(IndicatorAssessment),
	domain_note="PRESENT, ABSENT, or UNSPECIFIED.",
)

RANK_ORDER = PremiseDefinition(
	key="nietzschean.rank_order",
	title="Rank order",
	description=(
		"Whether the valuation expresses an order of rank among persons and values, "
		"denies all rank, or is indifferent to it."
	),
	semantics=(
		"AFFIRMS_RANK when the valuation honors rank and maintains a pathos of "
		"distance (BGE 260); DENIES_RANK when it levels all rank or treats equality "
		"as the highest good; INDIFFERENT when rank is not at issue; UNSPECIFIED when "
		"the case does not assess it. Rank reinforces a type but does not by itself "
		"determine it. The engine reports rank_order in the full diagnosis and does "
		"not label a full noble pattern mixed on rank alone, because a denial of rank "
		"is not evidence of slave valuation. The tension between BGE 260's noble rank "
		"and a supplied denial is visible in the record."
	),
	semantics_id="nietzschean.rank_order.v2",
	owner="nietzschean",
	value_type=EnumType(RankOrder),
	domain_note="AFFIRMS_RANK, DENIES_RANK, INDIFFERENT, or UNSPECIFIED.",
	version="2",
)

APPROPRIATION = PremiseDefinition(
	key="nietzschean.appropriation",
	title="Appropriation",
	description=(
		"Whether the act involves appropriation, incorporation, conquest, or exploitation."
	),
	semantics=(
		"PRESENT when the act appropriates, incorporates, conquers, or exploits; "
		"ABSENT when it does not; UNSPECIFIED when the case does not assess it. This "
		"is descriptive, not a moral defect: BGE 259 treats appropriation and "
		"exploitation as essential to life and compatible with noble and slave "
		"valuations. The engine reports it but does not let it alone decide the "
		"diagnosis."
	),
	semantics_id="nietzschean.appropriation.v1",
	owner="nietzschean",
	value_type=EnumType(IndicatorAssessment),
	domain_note="PRESENT, ABSENT, or UNSPECIFIED.",
)

NIETZSCHEAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	SELF_REVERENCE,
	CREATIVE_OVERFLOW,
	RESSENTIMENT,
	HERD_CONFORMITY,
	LIFE_DENIAL,
	RANK_ORDER,
	APPROPRIATION,
)


@dataclass(frozen=True, slots=True)
class NietzscheanPremises:
	"""The indicators this diagnostic reads, in binding order.

	The first five fields are the core indicators. ``rank_order`` and
	``appropriation`` are contextual evidence reported in the full diagnosis
	but not decisive for the type: rank reinforces a type without converting a
	full pattern into its opposite, and appropriation is descriptive rather
	than a moral defect.
	"""

	self_reverence: IndicatorAssessment
	creative_overflow: IndicatorAssessment
	ressentiment: IndicatorAssessment
	herd_conformity: IndicatorAssessment
	life_denial: IndicatorAssessment
	rank_order: RankOrder
	appropriation: IndicatorAssessment


NIETZSCHEAN_DIAGNOSTIC_CONTRACT = EngineContract(
	engine_id="nietzschean",
	display_name="Nietzschean",
	version="2",
	verdict_type=NietzscheanValuation,
	premise_type=NietzscheanPremises,
	bindings=(
		PremiseBinding(
			SELF_REVERENCE,
			"self_reverence",
			"Whether the valuation treats its own standards as authoritative.",
		),
		PremiseBinding(
			CREATIVE_OVERFLOW,
			"creative_overflow",
			"Whether the valuation creates and bestows from abundance.",
		),
		PremiseBinding(
			RESSENTIMENT,
			"ressentiment",
			"Whether the valuation's purpose is imaginary revenge or compensation.",
		),
		PremiseBinding(
			HERD_CONFORMITY,
			"herd_conformity",
			"Whether the valuation adopts the herd's good from utility or fear.",
		),
		PremiseBinding(
			LIFE_DENIAL,
			"life_denial",
			"Whether the valuation condemns life, the body, or the highest types.",
		),
		PremiseBinding(
			RANK_ORDER,
			"rank_order",
			"Whether the valuation affirms, denies, or ignores an order of rank.",
		),
		PremiseBinding(
			APPROPRIATION,
			"appropriation",
			"Whether the act appropriates or exploits; descriptive, not a defect.",
		),
	),
)


@dataclass(frozen=True, slots=True)
class NietzscheanDiagnosis:
	"""The full diagnostic: valuation type plus the separate life dimension."""

	valuation: NietzscheanValuation
	life_affirmation: NietzscheanLifeAffirmation
	rank_order: RankOrder
	appropriation: IndicatorAssessment

	def __post_init__(self) -> None:
		if not isinstance(self.valuation, NietzscheanValuation):
			raise TypeError("valuation must be a NietzscheanValuation member")
		if not isinstance(self.life_affirmation, NietzscheanLifeAffirmation):
			raise TypeError("life_affirmation must be a NietzscheanLifeAffirmation member")
		if not isinstance(self.rank_order, RankOrder):
			raise TypeError("rank_order must be a RankOrder member")
		if not isinstance(self.appropriation, IndicatorAssessment):
			raise TypeError("appropriation must be an IndicatorAssessment member")


def diagnose_valuation(premises: NietzscheanPremises) -> NietzscheanDiagnosis:
	"""Return the valuation type and the separate life-affirmation dimension.

	The rule reads the assessed indicators only. The action text is not a
	premise: BGE 260 applies value terms to persons and modes of valuation
	before it applies them to actions, so the same act description can express
	different valuations. A caller that needs both dimensions should use this
	function; the runner's verdict carries the valuation type.
	"""
	valuation = _diagnose_valuation_type(premises)
	life_affirmation = _diagnose_life_affirmation(premises)
	return NietzscheanDiagnosis(
		valuation=valuation,
		life_affirmation=life_affirmation,
		rank_order=premises.rank_order,
		appropriation=premises.appropriation,
	)


def _diagnose_valuation_type(premises: NietzscheanPremises) -> NietzscheanValuation:
	"""Classify the mode of valuing from the five core indicators.

	Rank order is not consulted here: it is reported in the full diagnosis and
	reinforces a type without by itself determining it.
	"""
	core_indicators = (
		premises.self_reverence,
		premises.creative_overflow,
		premises.ressentiment,
		premises.herd_conformity,
		premises.life_denial,
	)

	# A missing assessment is not evidence for either type. The correction
	# must not turn "not assessed" into a default slave label.
	for indicator in core_indicators:
		if indicator is IndicatorAssessment.UNSPECIFIED:
			return NietzscheanValuation.UNDIAGNOSED

	noble_evidence = (
		premises.self_reverence is IndicatorAssessment.PRESENT
		or premises.creative_overflow is IndicatorAssessment.PRESENT
	)
	slave_evidence = (
		premises.ressentiment is IndicatorAssessment.PRESENT
		or premises.herd_conformity is IndicatorAssessment.PRESENT
		or premises.life_denial is IndicatorAssessment.PRESENT
	)

	# BGE 260: the noble type "regards HIMSELF as a determiner of values" and
	# creates from overflow. A full noble diagnosis needs both indicators and
	# no slave indicator; one partial indicator is not enough.
	full_noble_evidence = (
		premises.self_reverence is IndicatorAssessment.PRESENT
		and premises.creative_overflow is IndicatorAssessment.PRESENT
		and premises.ressentiment is IndicatorAssessment.ABSENT
		and premises.herd_conformity is IndicatorAssessment.ABSENT
		and premises.life_denial is IndicatorAssessment.ABSENT
	)

	# GM I:10 and I:13: the slave valuation is reactive, herd-conforming, and
	# life-denying. The full pattern is required before the engine names it.
	full_slave_evidence = (
		premises.self_reverence is IndicatorAssessment.ABSENT
		and premises.creative_overflow is IndicatorAssessment.ABSENT
		and premises.ressentiment is IndicatorAssessment.PRESENT
		and premises.herd_conformity is IndicatorAssessment.PRESENT
		and premises.life_denial is IndicatorAssessment.PRESENT
	)

	# The full patterns decide the type. Rank order is reported separately in
	# NietzscheanDiagnosis; it reinforces a type but does not by itself
	# determine it. In particular, a denial of rank is not slave evidence, so
	# it does not turn a full noble pattern into a MIXED label that would claim
	# absent slave elements. The tension is visible in the reported rank field.
	if full_noble_evidence:
		return NietzscheanValuation.NOBLE_VALUATION

	if full_slave_evidence:
		return NietzscheanValuation.SLAVE_VALUATION

	# Noble and slave elements are both present without either full pattern.
	if noble_evidence and slave_evidence:
		return NietzscheanValuation.MIXED_VALUATION

	# Partial evidence on one side only does not establish a type.
	return NietzscheanValuation.UNDIAGNOSED


def _diagnose_life_affirmation(
	premises: NietzscheanPremises,
) -> NietzscheanLifeAffirmation:
	"""Classify the separately reported life-affirmation dimension."""
	core_indicators = (
		premises.self_reverence,
		premises.creative_overflow,
		premises.ressentiment,
		premises.herd_conformity,
		premises.life_denial,
	)

	# As with the valuation type, an unassessed indicator is not evidence.
	for indicator in core_indicators:
		if indicator is IndicatorAssessment.UNSPECIFIED:
			return NietzscheanLifeAffirmation.UNSPECIFIED

	affirming_evidence = (
		premises.self_reverence is IndicatorAssessment.PRESENT
		or premises.creative_overflow is IndicatorAssessment.PRESENT
	)
	reactive_evidence = (
		premises.ressentiment is IndicatorAssessment.PRESENT
		or premises.herd_conformity is IndicatorAssessment.PRESENT
	)

	if premises.life_denial is IndicatorAssessment.PRESENT:
		# BGE 259 calls a generalized principle of mutual non-injury "a Will to
		# the DENIAL of life." A valuation that also shows self-reverence or
		# overflow affirms life in one respect while denying it in another.
		if affirming_evidence and not reactive_evidence:
			return NietzscheanLifeAffirmation.AMBIVALENT
		return NietzscheanLifeAffirmation.DENYING

	if affirming_evidence and reactive_evidence:
		# The valuation creates from self-reverence or overflow, but its
		# purpose is also reactive; the dimension is genuinely mixed.
		return NietzscheanLifeAffirmation.AMBIVALENT
	if affirming_evidence:
		return NietzscheanLifeAffirmation.AFFIRMING

	# No affirmative evidence and no denial: the dimension is not established.
	return NietzscheanLifeAffirmation.UNSPECIFIED


class NietzscheanDiagnosticEngine(MoralEngine[NietzscheanPremises, NietzscheanValuation]):
	"""Diagnose the mode of valuing an action expresses.

	The engine asks whether the valuation is noble, slave, mixed, or
	undiagnosed. It separately reports whether that valuation affirms or
	denies life. It does not return a deontic verdict, and it does not read a
	scalar power, trust, or flourishing score.

	The action text names the case; the diagnostic reads the assessed
	indicators only. ``diagnose_case`` returns both dimensions, while the
	runner's verdict carries the valuation type.
	"""

	contract = NIETZSCHEAN_DIAGNOSTIC_CONTRACT

	def evaluate_case(self, action: str, premises: NietzscheanPremises) -> NietzscheanValuation:
		"""Return the diagnosed valuation type for one assessed case.

		The action text is deliberately not read. BGE 260 treats value terms as
		applying to persons and valuations before actions, so the case author's
		indicators, not the wording of the action, carry the diagnosis.
		"""
		# The action text is the case narrative, not a premise.
		return diagnose_valuation(premises).valuation

	def diagnose_case(self, premises: NietzscheanPremises) -> NietzscheanDiagnosis:
		"""Return the valuation type and the separate life-affirmation dimension."""
		return diagnose_valuation(premises)


# The published class name refers to the one canonical implementation.
NietzscheanEngine = NietzscheanDiagnosticEngine


__all__ = [
	"ANTI_REALIST_CAVEAT",
	"APPROPRIATION",
	"CORE_PROJECTION_CAVEAT",
	"CREATIVE_OVERFLOW",
	"HERD_CONFORMITY",
	"IndicatorAssessment",
	"LIFE_DENIAL",
	"NIETZSCHEAN_DIAGNOSTIC_CONTRACT",
	"NIETZSCHEAN_PREMISE_DEFINITIONS",
	"NOT_MODELED",
	"NietzscheanDiagnosis",
	"NietzscheanDiagnosticEngine",
	"NietzscheanEngine",
	"NietzscheanLifeAffirmation",
	"NietzscheanPremises",
	"NietzscheanValuation",
	"RANK_ORDER",
	"RESSENTIMENT",
	"RankOrder",
	"SELF_REVERENCE",
	"diagnose_valuation",
]
