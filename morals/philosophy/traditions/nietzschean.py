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

Rank order is reported as its own field in the full diagnosis. BGE 260 makes
the order of rank internal to noble valuation, and slave morality denies rank.
A rank order that contradicts a complete pattern therefore leaves the valuation
``UNDIAGNOSED`` rather than converting it into the opposite type or a
``MIXED_VALUATION`` label: a full noble pattern with ``DENIES_RANK``, and a
full slave pattern with ``AFFIRMS_RANK``, each supply conflicting evidence
about a constitutive feature. A rank order that is consistent, indifferent, or
unassessed does not block a full pattern. Appropriation is likewise reported
and is not a moral defect.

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
from ..engine import EngineAssessment, MoralEngine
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
		"the case does not assess it. BGE 260 makes the order of rank internal to "
		"noble valuation, and slave morality denies rank. A rank order that "
		"contradicts a complete pattern therefore leaves the valuation undiagnosed: "
		"a full noble pattern with DENIES_RANK, or a full slave pattern with "
		"AFFIRMS_RANK, supplies conflicting evidence about a constitutive feature. "
		"INDIFFERENT and UNSPECIFIED do not contradict a full pattern."
	),
	semantics_id="nietzschean.rank_order.v3",
	owner="nietzschean",
	value_type=EnumType(RankOrder),
	domain_note="AFFIRMS_RANK, DENIES_RANK, INDIFFERENT, or UNSPECIFIED.",
	version="3",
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
	version="3",
	verdict_type=NietzscheanValuation,
	premise_type=NietzscheanPremises,
	evaluand="a valuation, practice, or mode of valuing expressed by the assessed action",
	question=(
		"What type of valuation does the assessed action express -- noble, slave, "
		"mixed, or undiagnosed -- and does its reported rank order cohere with a "
		"complete pattern?"
	),
	interpretation_id="nietzschean.valuation-diagnostic.v3",
	maturity="defensible-with-limitations",
	public_sources=(
		"Nietzsche, Beyond Good and Evil, trans. Zimmern (Project Gutenberg #4363)",
		"Nietzsche, On the Genealogy of Morals, trans. Kennedy and Samuel "
		"(Project Gutenberg #52319)",
		"Nietzsche, Thus Spake Zarathustra, trans. Common (Project Gutenberg #1998)",
		"Stanford Encyclopedia of Philosophy: Nietzsche's Moral and Political "
		"Philosophy (revision 2024)",
	),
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


_NIETZSCHEAN_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in NIETZSCHEAN_PREMISE_DEFINITIONS
)

_NIETZSCHEAN_SOURCES: tuple[str, ...] = (
	"Nietzsche, Beyond Good and Evil, trans. Zimmern (Project Gutenberg #4363)",
	"Nietzsche, On the Genealogy of Morals, trans. Kennedy and Samuel (Project Gutenberg #52319)",
	"Nietzsche, Thus Spake Zarathustra, trans. Common (Project Gutenberg #1998)",
	"Stanford Encyclopedia of Philosophy: Nietzsche's Moral and Political Philosophy "
	"(revision 2024)",
)

_NIETZSCHEAN_LIMITATIONS: tuple[str, ...] = (
	"The indicators are author-supplied judgments, not measurements; the engine cannot "
	"verify them from the action text (BGE 260).",
	"Rank order is coarse. A rank order that contradicts a complete pattern leaves the "
	"valuation undiagnosed rather than naming the opposite type.",
	"The runner carries the valuation type only; the separate life-affirmation "
	"dimension is returned by diagnose_valuation().",
)


@dataclass(frozen=True, slots=True)
class _ValuationBranch:
	"""A valuation verdict with the branch and explanation that produced it."""

	branch_id: str
	valuation: NietzscheanValuation
	explanation: str
	decisive_premises: tuple[str, ...]


def _join_labels(labels: list[str]) -> str:
	"""Join indicator labels in readable English."""
	if len(labels) == 1:
		return labels[0]
	if len(labels) == 2:
		return labels[0] + " and " + labels[1]
	return ", ".join(labels[:-1]) + ", and " + labels[-1]


def _rank_order_phrase(rank_order: RankOrder) -> str:
	"""Return a readable phrase for a supplied rank order."""
	if rank_order is RankOrder.AFFIRMS_RANK:
		return "affirms rank"
	if rank_order is RankOrder.DENIES_RANK:
		return "denies rank"
	if rank_order is RankOrder.INDIFFERENT:
		return "is indifferent to rank"
	return "is unspecified"


def _present_indicator_labels(premises: NietzscheanPremises) -> list[str]:
	"""Return the labels of the core indicators assessed as present."""
	labels: list[str] = []
	if premises.self_reverence is IndicatorAssessment.PRESENT:
		labels.append("self-reverence")
	if premises.creative_overflow is IndicatorAssessment.PRESENT:
		labels.append("creative overflow")
	if premises.ressentiment is IndicatorAssessment.PRESENT:
		labels.append("ressentiment")
	if premises.herd_conformity is IndicatorAssessment.PRESENT:
		labels.append("herd conformity")
	if premises.life_denial is IndicatorAssessment.PRESENT:
		labels.append("life-denial")
	return labels


def _classify_valuation(premises: NietzscheanPremises) -> _ValuationBranch:
	"""Classify the mode of valuing from the five core indicators and rank order."""
	unspecified_labels: list[str] = []
	unspecified_keys: list[str] = []
	if premises.self_reverence is IndicatorAssessment.UNSPECIFIED:
		unspecified_labels.append("self-reverence")
		unspecified_keys.append(SELF_REVERENCE.key)
	if premises.creative_overflow is IndicatorAssessment.UNSPECIFIED:
		unspecified_labels.append("creative overflow")
		unspecified_keys.append(CREATIVE_OVERFLOW.key)
	if premises.ressentiment is IndicatorAssessment.UNSPECIFIED:
		unspecified_labels.append("ressentiment")
		unspecified_keys.append(RESSENTIMENT.key)
	if premises.herd_conformity is IndicatorAssessment.UNSPECIFIED:
		unspecified_labels.append("herd conformity")
		unspecified_keys.append(HERD_CONFORMITY.key)
	if premises.life_denial is IndicatorAssessment.UNSPECIFIED:
		unspecified_labels.append("life-denial")
		unspecified_keys.append(LIFE_DENIAL.key)

	# A missing assessment is not evidence for either type. The correction
	# must not turn "not assessed" into a default slave label.
	if unspecified_labels:
		return _ValuationBranch(
			branch_id="core_indicator_unspecified",
			valuation=NietzscheanValuation.UNDIAGNOSED,
			explanation=(
				"The case leaves "
				+ _join_labels(unspecified_labels)
				+ " unassessed. An unassessed indicator is not evidence for either "
				"type, so no valuation type is established."
			),
			decisive_premises=tuple(unspecified_keys),
		)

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

	# BGE 260 makes the order of rank internal to noble valuation, and slave
	# morality denies rank. A rank order that contradicts a complete pattern
	# conflicts with a constitutive feature, so the type is not established.
	if full_noble_evidence and premises.rank_order is RankOrder.DENIES_RANK:
		return _ValuationBranch(
			branch_id="noble_pattern_with_rank_denial",
			valuation=NietzscheanValuation.UNDIAGNOSED,
			explanation=(
				"The five core indicators form the full noble pattern: self-reverence "
				"and creative overflow are present, and ressentiment, herd conformity, "
				"and life-denial are absent. The case also reports that the valuation "
				"denies the order of rank, while BGE 260 makes the order of rank "
				"internal to noble valuation. The indicators conflict on a constitutive "
				"feature, so no valuation type is established. This is a rank tension, "
				"not a slave diagnosis."
			),
			decisive_premises=(
				SELF_REVERENCE.key,
				CREATIVE_OVERFLOW.key,
				RESSENTIMENT.key,
				HERD_CONFORMITY.key,
				LIFE_DENIAL.key,
				RANK_ORDER.key,
			),
		)
	if full_slave_evidence and premises.rank_order is RankOrder.AFFIRMS_RANK:
		return _ValuationBranch(
			branch_id="slave_pattern_with_rank_affirmation",
			valuation=NietzscheanValuation.UNDIAGNOSED,
			explanation=(
				"The five core indicators form the full slave pattern: self-reverence "
				"and creative overflow are absent, and ressentiment, herd conformity, "
				"and life-denial are present. The case also reports that the valuation "
				"affirms the order of rank, while slave morality denies rank (BGE 260). "
				"The indicators conflict on a constitutive feature, so no valuation type "
				"is established. This is a rank tension, not a noble diagnosis."
			),
			decisive_premises=(
				SELF_REVERENCE.key,
				CREATIVE_OVERFLOW.key,
				RESSENTIMENT.key,
				HERD_CONFORMITY.key,
				LIFE_DENIAL.key,
				RANK_ORDER.key,
			),
		)

	if full_noble_evidence:
		return _ValuationBranch(
			branch_id="full_noble_pattern",
			valuation=NietzscheanValuation.NOBLE_VALUATION,
			explanation=(
				"The five core indicators form the full noble pattern: self-reverence "
				"and creative overflow are present, and ressentiment, herd conformity, "
				"and life-denial are absent. The reported rank order "
				+ _rank_order_phrase(premises.rank_order)
				+ ", which is consistent with or not evidence against the noble type."
			),
			decisive_premises=(
				SELF_REVERENCE.key,
				CREATIVE_OVERFLOW.key,
				RESSENTIMENT.key,
				HERD_CONFORMITY.key,
				LIFE_DENIAL.key,
			),
		)
	if full_slave_evidence:
		return _ValuationBranch(
			branch_id="full_slave_pattern",
			valuation=NietzscheanValuation.SLAVE_VALUATION,
			explanation=(
				"The five core indicators form the full slave pattern: self-reverence "
				"and creative overflow are absent, and ressentiment, herd conformity, "
				"and life-denial are present. The reported rank order "
				+ _rank_order_phrase(premises.rank_order)
				+ ", which is consistent with or not evidence against the slave type."
			),
			decisive_premises=(
				SELF_REVERENCE.key,
				CREATIVE_OVERFLOW.key,
				RESSENTIMENT.key,
				HERD_CONFORMITY.key,
				LIFE_DENIAL.key,
			),
		)

	# Noble and slave elements are both present without either full pattern.
	if noble_evidence and slave_evidence:
		return _ValuationBranch(
			branch_id="noble_and_slave_elements",
			valuation=NietzscheanValuation.MIXED_VALUATION,
			explanation=(
				"Both noble and slave evidence are present ("
				+ _join_labels(_present_indicator_labels(premises))
				+ "), but neither full pattern is met. BGE 260 says the two moralities "
				"can coexist in one soul, so the valuation is MIXED_VALUATION."
			),
			decisive_premises=(
				SELF_REVERENCE.key,
				CREATIVE_OVERFLOW.key,
				RESSENTIMENT.key,
				HERD_CONFORMITY.key,
				LIFE_DENIAL.key,
			),
		)

	# Partial evidence on one side only does not establish a type.
	present_labels = _present_indicator_labels(premises)
	if present_labels:
		evidence = "present: " + _join_labels(present_labels)
	else:
		evidence = "no core indicator is present"
	return _ValuationBranch(
		branch_id="partial_evidence_only",
		valuation=NietzscheanValuation.UNDIAGNOSED,
		explanation=(
			"Neither the full noble nor the full slave pattern is met (core evidence "
			+ evidence
			+ "). Partial evidence on one side does not establish a type, so the "
			"valuation is UNDIAGNOSED. This is not a default slave label."
		),
		decisive_premises=(
			SELF_REVERENCE.key,
			CREATIVE_OVERFLOW.key,
			RESSENTIMENT.key,
			HERD_CONFORMITY.key,
			LIFE_DENIAL.key,
		),
	)


def diagnose_valuation(premises: NietzscheanPremises) -> NietzscheanDiagnosis:
	"""Return the valuation type and the separate life-affirmation dimension.

	The rule reads the assessed indicators only. The action text is not a
	premise: BGE 260 applies value terms to persons and modes of valuation
	before it applies them to actions, so the same act description can express
	different valuations. A caller that needs both dimensions should use this
	function; the runner's verdict carries the valuation type.
	"""
	valuation = _classify_valuation(premises).valuation
	life_affirmation = _diagnose_life_affirmation(premises)
	return NietzscheanDiagnosis(
		valuation=valuation,
		life_affirmation=life_affirmation,
		rank_order=premises.rank_order,
		appropriation=premises.appropriation,
	)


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

	def assess_case(self, action: str, premises: NietzscheanPremises) -> EngineAssessment:
		"""Return the diagnosed valuation type and the branch that produced it.

		The action text is deliberately not read. BGE 260 treats value terms as
		applying to persons and valuations before actions, so the case author's
		indicators, not the wording of the action, carry the diagnosis.
		"""
		branch = _classify_valuation(premises)
		return EngineAssessment(
			verdict=branch.valuation,
			branch_id=branch.branch_id,
			explanation=branch.explanation,
			decisive_premises=branch.decisive_premises,
			considered_premises=_NIETZSCHEAN_CONSIDERED_PREMISES,
			sources=_NIETZSCHEAN_SOURCES,
			limitations=_NIETZSCHEAN_LIMITATIONS,
		)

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
