# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Divine Command engine: a restricted modified theory of obligation.

This module implements one declared reading of Robert Merrihew Adams's
modified divine command theory: only obligation-family status is grounded in
an actual demand of a loving God, not goodness, virtue, or the whole of
morality. The engine is conditional. It does not assert that God exists,
identify God's will, verify a revelation, or decide why a claimed source has
authority. The application supplies those premises and owns that risk.

Four things stay separate:

* ``command_status`` is the content the agent takes the purported command to
  have: commanded, forbidden, neither, or unknown.
* ``source`` is the authority the application claims for the speech act. Only
  a stipulated command of a loving God can bind under this contract; the
  engine cannot verify the stipulation.
* ``actual_demand`` records Adams's condition that an obligation requires a
  demand actually made, not an unexpressed divine wish.
* ``content`` is a supplied love-consistency filter. It can block a command to
  cruelty for its own sake, but it is not a theory of love and does not settle
  hard cases.

**A non-binding command does not erase the prior status.** The second pass
fixed a first-pass error in which a human authority's purported command to
murder returned ``NOT_BINDING`` and projected to neutral, while the same act
with no command returned ``WRONG``. The corrected rule reports the supplied
prior status whenever the purported command does not bind: a known prior
prohibition remains ``WRONG``, a known prior requirement remains
``OBLIGATORY``, and a prior supererogatory status remains ``SUPEREROGATORY``.
``NOT_BINDING`` is now reserved for the cases in which the prior status is
permitted (the act remains permitted) or unknown (the engine declines to
infer permission from silence).

``PERMITTED`` projects to the shared ``NEUTRAL`` comparison value. A permitted
act is not a good act in this engine; it is an act the obligation-family rule
leaves free. The projection keeps the permitted result comparable with the
other traditions' neutral results.

The engine also reads the act's prior status, the kind of normative change the
command is claimed to make, and whether God wills the act without commanding
it. The last premise lets the engine distinguish supererogation from
obligation, following Adams's command/will distinction.

The Euthyphro question is represented, not solved. A command whose
``change_type`` is ``INFORMATION`` tells the agent what was already required
and leaves the prior status unchanged; a command whose ``change_type`` is
``CONSTITUTIVE`` is claimed to constitute the status. The engine can run either
branch, but it does not justify either horn. A classical doctrine of divine
simplicity, on which God is identical with God's goodness and God's willing,
cannot be represented by these distinct premises; the engine is a model, not a
metaphysics.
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


class CommandStatus(MoralEnumBase):
	"""The content the agent takes the purported command to have."""

	COMMANDED = auto()
	FORBIDDEN = auto()
	NEITHER = auto()
	UNKNOWN = auto()


class CommandSource(MoralEnumBase):
	"""The authority the application claims for the purported command."""

	LOVING_GOD = auto()
	HUMAN_AUTHORITY = auto()
	UNAUTHORIZED = auto()
	NONE = auto()
	UNKNOWN = auto()


class CommandContent(MoralEnumBase):
	"""The supplied love-consistency judgment on the command's content."""

	CONSISTENT_WITH_LOVE = auto()
	CRUEL_FOR_ITS_OWN_SAKE = auto()
	UNKNOWN = auto()


class PriorStatus(MoralEnumBase):
	"""The act's obligation-family status on pre-command considerations."""

	REQUIRED = auto()
	PERMITTED = auto()
	FORBIDDEN = auto()
	SUPEREROGATORY = auto()
	UNKNOWN = auto()


class ChangeType(MoralEnumBase):
	"""How the command is claimed to change the act's status."""

	CONSTITUTIVE = auto()
	INFORMATION = auto()
	COORDINATION = auto()
	RIGHTS_TRANSFER = auto()
	PERFECTING = auto()
	STRINGENCY = auto()
	ALLOCATION = auto()
	CONFLICT_RESOLUTION = auto()
	UNKNOWN = auto()


class DivineWill(MoralEnumBase):
	"""Whether God wills the act without commanding it."""

	WILLED = auto()
	NOT_WILLED = auto()
	UNKNOWN = auto()


class DivineCommandMoralValue(PhilosophicalMoralValue):
	"""What the implemented modified divine-command reading can conclude."""

	OBLIGATORY = auto()
	WRONG = auto()
	PERMITTED = auto()
	SUPEREROGATORY = auto()
	NOT_BINDING = auto()
	CONFLICT = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the obligation verdict onto the shared comparison scale.

		The projection is coarse on purpose. ``PERMITTED`` is neutral because
		permission is not goodness. ``NOT_BINDING``, ``CONFLICT``, and
		``UNDETERMINED`` are verdicts about what the supplied premises establish,
		not claims that the act is morally neutral.
		"""
		if self is DivineCommandMoralValue.OBLIGATORY:
			return MoralValue.GOOD
		if self is DivineCommandMoralValue.WRONG:
			return MoralValue.BAD
		if self is DivineCommandMoralValue.PERMITTED:
			return MoralValue.NEUTRAL
		if self is DivineCommandMoralValue.SUPEREROGATORY:
			return MoralValue.GOOD
		if self is DivineCommandMoralValue.NOT_BINDING:
			return MoralValue.NEUTRAL
		if self is DivineCommandMoralValue.CONFLICT:
			return MoralValue.NEUTRAL
		if self is DivineCommandMoralValue.UNDETERMINED:
			return MoralValue.NEUTRAL
		raise ValueError(f"Unknown Divine Command value: {self}")

	def moral_quality(self) -> str:
		"""State what the implemented rule concluded, in one sentence."""
		if self is DivineCommandMoralValue.OBLIGATORY:
			return (
				"An authoritative, love-consistent, actually addressed command "
				"requires this act, conditional on the supplied theological premises"
			)
		if self is DivineCommandMoralValue.WRONG:
			return (
				"An authoritative, love-consistent, actually addressed command "
				"forbids this act, or a non-binding command leaves a known prior "
				"prohibition in place"
			)
		if self is DivineCommandMoralValue.PERMITTED:
			return (
				"No binding divine command bears on this act; the supplied prior "
				"status is permitted, which is neutral for comparison rather than good"
			)
		if self is DivineCommandMoralValue.SUPEREROGATORY:
			return (
				"God wills the act without commanding it, or a non-binding command "
				"leaves a prior supererogatory status in place; doing it is beyond "
				"obligation on the supplied premises"
			)
		if self is DivineCommandMoralValue.NOT_BINDING:
			return (
				"The purported command does not create an obligation and the supplied "
				"prior status is permitted or unknown; the verdict does not make the "
				"act good"
			)
		if self is DivineCommandMoralValue.CONFLICT:
			return (
				"A binding command conflicts with a supplied prior obligation and "
				"names no recognized change mechanism; the model refuses to rank them"
			)
		if self is DivineCommandMoralValue.UNDETERMINED:
			return (
				"The supplied premises do not determine a divine-command verdict; "
				"unknown is not permission"
			)
		raise ValueError(f"Unknown Divine Command value: {self}")


DIVINE_COMMAND_COMMAND_STATUS = PremiseDefinition(
	key="divine_command.command_status",
	title="Command status",
	description=(
		"The content the agent takes the purported command to have: commanded, "
		"forbidden, neither, or unknown."
	),
	semantics=(
		"COMMANDED means the application reports a purported command to perform "
		"the act; FORBIDDEN means a purported command not to perform it; NEITHER "
		"means no purported command is reported; UNKNOWN means the content cannot "
		"be identified. This is a report of the command content, not a verdict. A "
		"command from an unauthorized source is still a command in this sense; "
		"authority is recorded separately."
	),
	semantics_id="divine_command.command_status.v1",
	owner="divine_command",
	value_type=EnumType(CommandStatus),
	domain_note="COMMANDED, FORBIDDEN, NEITHER, or UNKNOWN.",
)


DIVINE_COMMAND_SOURCE = PremiseDefinition(
	key="divine_command.source",
	title="Command source",
	description="The authority the application claims for the purported command.",
	semantics=(
		"LOVING_GOD means the application stipulates that the command is an actual "
		"demand of a loving God, the only source that can bind under this contract. "
		"HUMAN_AUTHORITY and UNAUTHORIZED mean the speech act is not a demand of a "
		"loving God for this engine; NONE means no source is claimed; UNKNOWN means "
		"the source cannot be identified. The engine cannot verify a revelation, a "
		"prophet, or a religious community's claim. The premise records what remains "
		"external to the engine."
	),
	semantics_id="divine_command.source.v1",
	owner="divine_command",
	value_type=EnumType(CommandSource),
	domain_note="LOVING_GOD, HUMAN_AUTHORITY, UNAUTHORIZED, NONE, or UNKNOWN.",
)


DIVINE_COMMAND_ACTUAL_DEMAND = PremiseDefinition(
	key="divine_command.actual_demand",
	title="Actual demand",
	description="Whether the command was actually addressed to the agent or community.",
	semantics=(
		"True when the demand was actually made to the addressee, not merely "
		"inferred from an unexpressed divine wish or a general intention. Adams "
		"holds that obligations arise from demands actually made within a social "
		"relationship; an unexpressed wish does not create guilt. The premise is "
		"supplied by the application and does not distinguish an individual, a "
		"community, or humanity as the addressee."
	),
	semantics_id="divine_command.actual_demand.v1",
	owner="divine_command",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DIVINE_COMMAND_CONTENT = PremiseDefinition(
	key="divine_command.content",
	title="Love consistency",
	description=("Whether the purported command's content is consistent with the love of God."),
	semantics=(
		"CONSISTENT_WITH_LOVE means the application judges that the command is not "
		"cruelty for its own sake and is compatible with a loving God's demand. "
		"CRUEL_FOR_ITS_OWN_SAKE is the modified-DCT defeater: a command to cruelty "
		"for its own sake is not treated as a genuine command of a loving God. "
		"UNKNOWN means the application cannot make that judgment; the engine then "
		"returns UNDETERMINED. This is a filter, not a theory of love, and it does "
		"not settle hard cases such as killing in war, lying, or ritual violence."
	),
	semantics_id="divine_command.content.v1",
	owner="divine_command",
	value_type=EnumType(CommandContent),
	domain_note="CONSISTENT_WITH_LOVE, CRUEL_FOR_ITS_OWN_SAKE, or UNKNOWN.",
)


DIVINE_COMMAND_PRIOR_STATUS = PremiseDefinition(
	key="divine_command.prior_status",
	title="Prior status",
	description=(
		"The act's obligation-family status on considerations independent of the purported command."
	),
	semantics=(
		"REQUIRED, PERMITTED, FORBIDDEN, or SUPEREROGATORY as supplied by the "
		"application from considerations independent of the purported command; "
		"UNKNOWN when those considerations are contested or absent. The value is "
		"not a default: UNKNOWN is not permission. The engine uses it to report the "
		"independent status when no command binds, to preserve a known prohibition "
		"when a purported command is not binding, to detect a conflict with a "
		"binding command, and to interpret an informational command."
	),
	semantics_id="divine_command.prior_status.v2",
	owner="divine_command",
	value_type=EnumType(PriorStatus),
	domain_note="REQUIRED, PERMITTED, FORBIDDEN, SUPEREROGATORY, or UNKNOWN.",
	version="2",
)


DIVINE_COMMAND_CHANGE_TYPE = PremiseDefinition(
	key="divine_command.change_type",
	title="Change type",
	description="How the purported command is claimed to change the act's status.",
	semantics=(
		"CONSTITUTIVE means the command itself is claimed to constitute the "
		"obligation, with no further mechanism. INFORMATION means the speech act "
		"informs or reminds the agent of a status that already obtains; it changes "
		"belief or blame, not objective status. COORDINATION, RIGHTS_TRANSFER, "
		"PERFECTING, STRINGENCY, ALLOCATION, and CONFLICT_RESOLUTION name the "
		"recognized ways a command can make a normative difference in Shaw's "
		"taxonomy. UNKNOWN means the claimed mechanism cannot be identified. The "
		"engine does not derive these mechanisms; the application supplies them."
	),
	semantics_id="divine_command.change_type.v1",
	owner="divine_command",
	value_type=EnumType(ChangeType),
	domain_note=(
		"CONSTITUTIVE, INFORMATION, COORDINATION, RIGHTS_TRANSFER, PERFECTING, "
		"STRINGENCY, ALLOCATION, CONFLICT_RESOLUTION, or UNKNOWN."
	),
)


DIVINE_COMMAND_DIVINE_WILL = PremiseDefinition(
	key="divine_command.divine_will",
	title="Divine will without command",
	description="Whether God wills the act without commanding it.",
	semantics=(
		"WILLED means the application stipulates that God wills the act but does "
		"not command it; NOT_WILLED means God neither wills nor commands it; "
		"UNKNOWN means the divine will is not supplied. Adams distinguishes command "
		"from will and uses the distinction to explain supererogation: an act God "
		"wills but does not command is good to do but not required. This engine uses "
		"the premise only when no command is reported; it does not treat an "
		"unexpressed will as an obligation."
	),
	semantics_id="divine_command.divine_will.v1",
	owner="divine_command",
	value_type=EnumType(DivineWill),
	domain_note="WILLED, NOT_WILLED, or UNKNOWN.",
)


DIVINE_COMMAND_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	DIVINE_COMMAND_COMMAND_STATUS,
	DIVINE_COMMAND_SOURCE,
	DIVINE_COMMAND_ACTUAL_DEMAND,
	DIVINE_COMMAND_CONTENT,
	DIVINE_COMMAND_PRIOR_STATUS,
	DIVINE_COMMAND_CHANGE_TYPE,
	DIVINE_COMMAND_DIVINE_WILL,
)


@dataclass(frozen=True, slots=True)
class DivineCommandPremises:
	"""The typed premise view this engine reads, in binding order."""

	command_status: CommandStatus
	source: CommandSource
	actual_demand: bool
	content: CommandContent
	prior_status: PriorStatus
	change_type: ChangeType
	divine_will: DivineWill


DIVINE_COMMAND_CONTRACT = EngineContract(
	engine_id="divine_command",
	display_name="Divine Command (Adams)",
	version="2",
	verdict_type=DivineCommandMoralValue,
	premise_type=DivineCommandPremises,
	evaluand="an action's obligation-family status under a purported divine command",
	question=(
		"Does an authoritative, love-consistent, actually addressed command of a "
		"loving God require or forbid the act, and if no command binds, what is "
		"the act's supplied prior status?"
	),
	interpretation_id="divine_command.adams-restricted-command.v2",
	maturity="preview",
	public_sources=(
		"Plato, Euthyphro, trans. Benjamin Jowett (Project Gutenberg #1642)",
		(
			"Mark C. Murphy, 'Theological Voluntarism', Stanford Encyclopedia of "
			"Philosophy (rev. 2025)"
		),
		("Joseph Shaw, 'The Application of Divine Commands', Religious Studies 35 (1999): 307-321"),
		(
			"Robert Merrihew Adams, Finite and Infinite Goods (Oxford, 1999), as "
			"reported in Murphy's SEP entry"
		),
	),
	bindings=(
		PremiseBinding(
			DIVINE_COMMAND_COMMAND_STATUS,
			"command_status",
			"The content the agent takes the purported command to have.",
		),
		PremiseBinding(
			DIVINE_COMMAND_SOURCE,
			"source",
			"The authority the application claims for the purported command.",
		),
		PremiseBinding(
			DIVINE_COMMAND_ACTUAL_DEMAND,
			"actual_demand",
			"Whether the command was actually addressed to the agent.",
		),
		PremiseBinding(
			DIVINE_COMMAND_CONTENT,
			"content",
			"Whether the command's content is consistent with the love of God.",
		),
		PremiseBinding(
			DIVINE_COMMAND_PRIOR_STATUS,
			"prior_status",
			"The act's independent obligation-family status.",
		),
		PremiseBinding(
			DIVINE_COMMAND_CHANGE_TYPE,
			"change_type",
			"How the command is claimed to change the act's status.",
		),
		PremiseBinding(
			DIVINE_COMMAND_DIVINE_WILL,
			"divine_will",
			"Whether God wills the act without commanding it.",
		),
	),
)

_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	binding.definition.key for binding in DIVINE_COMMAND_CONTRACT.bindings
)

_CORE_SOURCES: tuple[str, ...] = (
	("Mark C. Murphy, 'Theological Voluntarism', Stanford Encyclopedia of Philosophy (rev. 2025)"),
	(
		"Robert Merrihew Adams, Finite and Infinite Goods (Oxford, 1999), as "
		"reported in Murphy's SEP entry"
	),
)

_AUTHORITY_SOURCES: tuple[str, ...] = (
	("Joseph Shaw, 'The Application of Divine Commands', Religious Studies 35 (1999): 307-321"),
	("Mark C. Murphy, 'Theological Voluntarism', Stanford Encyclopedia of Philosophy (rev. 2025)"),
)

_LOVE_SOURCES: tuple[str, ...] = (
	("Mark C. Murphy, 'Theological Voluntarism', Stanford Encyclopedia of Philosophy (rev. 2025)"),
)


class DivineCommandEngine(MoralEngine[DivineCommandPremises, DivineCommandMoralValue]):
	"""Apply the implemented restricted modified divine-command reading.

	The rule is a small ordered decision tree. The action text is deliberately
	unread: the case author carries the command, authority, love-consistency,
	prior status, and change mechanism in the premises. When a purported
	command is not binding, the rule reports the supplied prior status instead
	of discarding it.
	"""

	contract = DIVINE_COMMAND_CONTRACT

	def assess_case(self, action: str, premises: DivineCommandPremises) -> EngineAssessment:
		"""Return the obligation-family verdict for the supplied premises."""
		if premises.command_status is CommandStatus.UNKNOWN:
			return EngineAssessment(
				verdict=DivineCommandMoralValue.UNDETERMINED,
				branch_id="unknown_command_status",
				explanation=(
					"The application does not report whether the act is purported to "
					"be commanded, forbidden, or neither. The engine cannot apply the "
					"rule without the command content."
				),
				decisive_premises=(DIVINE_COMMAND_COMMAND_STATUS.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_CORE_SOURCES,
				limitations=("Unknown command content is not permission.",),
			)

		# No purported command. Report the supplied independent status, and let
		# a divine will that is not a command make an otherwise permitted act
		# supererogatory (Adams's command/will distinction).
		if premises.command_status is CommandStatus.NEITHER:
			return self._assessment_without_command(premises)

		# A purported command needs an identifiable authority. The engine cannot
		# verify the application's claim, but it can refuse to treat an
		# unauthorized, human, or missing source as a divine command.
		if premises.source is CommandSource.UNKNOWN:
			return EngineAssessment(
				verdict=DivineCommandMoralValue.UNDETERMINED,
				branch_id="unknown_command_source",
				explanation=(
					"A purported command is reported, but the application does not "
					"identify the authority claimed for it. The engine cannot decide "
					"whether a divine demand is at issue."
				),
				decisive_premises=(DIVINE_COMMAND_SOURCE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_AUTHORITY_SOURCES,
				limitations=("The engine cannot verify a revelation or a prophet.",),
			)
		if premises.source is not CommandSource.LOVING_GOD:
			return self._not_binding_assessment(
				premises,
				reason=(
					f"the claimed source is {premises.source.name}, not a stipulated "
					"demand of a loving God"
				),
				branch_id="non_divine_source",
			)

		# Adams: an unexpressed wish is not an actual demand, so it does not
		# create an obligation for the addressee.
		if not premises.actual_demand:
			return self._not_binding_assessment(
				premises,
				reason="the demand is not reported as actually addressed to the addressee",
				branch_id="no_actual_demand",
			)

		# The love filter is a supplied defeater, not a love calculus. Unknown
		# content cannot certify a command of a loving God; cruelty for its own
		# sake is not treated as such a command.
		if premises.content is CommandContent.UNKNOWN:
			return EngineAssessment(
				verdict=DivineCommandMoralValue.UNDETERMINED,
				branch_id="unknown_love_consistency",
				explanation=(
					"The application cannot say whether the purported command's "
					"content is consistent with the love of God. The engine will not "
					"certify a command through an unknown love filter."
				),
				decisive_premises=(DIVINE_COMMAND_CONTENT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_LOVE_SOURCES,
				limitations=("The love filter is a supplied judgment, not a theory of love.",),
			)
		if premises.content is CommandContent.CRUEL_FOR_ITS_OWN_SAKE:
			return self._not_binding_assessment(
				premises,
				reason=(
					"the purported command's content is cruelty for its own sake, "
					"which the love filter refuses to treat as a command of a loving God"
				),
				branch_id="cruel_content",
			)

		# The claimed change mechanism must be identifiable. Information leaves
		# the objective status alone; a constitutive command is the pure
		# divine-command branch.
		if premises.change_type is ChangeType.UNKNOWN:
			return EngineAssessment(
				verdict=DivineCommandMoralValue.UNDETERMINED,
				branch_id="unknown_change_type",
				explanation=(
					"A binding purported command is reported, but the application "
					"does not identify how it is claimed to change the act's status. "
					"The engine cannot tell information from constitution."
				),
				decisive_premises=(DIVINE_COMMAND_CHANGE_TYPE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_CORE_SOURCES,
				limitations=(
					"The change mechanism is supplied by the application; the engine "
					"does not derive it from the command.",
				),
			)
		if premises.change_type is ChangeType.INFORMATION:
			return self._assessment_for_prior_status(
				premises,
				branch_prefix="informational_command",
				reason=(
					"The command is claimed to inform or remind the agent of a "
					"status that already obtains, so it changes belief or blame, not "
					"the objective status."
				),
			)

		if premises.command_status is CommandStatus.COMMANDED:
			# A bare constitutive command does not silently override a known
			# prior prohibition. The application must name a recognized
			# mechanism for the reversal, or the model reports the conflict.
			if (
				premises.prior_status is PriorStatus.FORBIDDEN
				and premises.change_type is ChangeType.CONSTITUTIVE
			):
				return EngineAssessment(
					verdict=DivineCommandMoralValue.CONFLICT,
					branch_id="constitutive_command_conflicts_with_prohibition",
					explanation=(
						"A binding command is claimed to constitute an obligation to "
						"do an act that the supplied independent considerations mark "
						"as FORBIDDEN. A bare constitutive command names no recognized "
						"mechanism for reversing the prohibition, so the model refuses "
						"to rank the command and the prior obligation."
					),
					decisive_premises=(
						DIVINE_COMMAND_COMMAND_STATUS.key,
						DIVINE_COMMAND_PRIOR_STATUS.key,
						DIVINE_COMMAND_CHANGE_TYPE.key,
					),
					considered_premises=_CONSIDERED_PREMISES,
					sources=_CORE_SOURCES,
					limitations=(
						"The conflict is a modelling limit; the engine does not "
						"decide whether the command or the prior prohibition wins.",
					),
				)
			return EngineAssessment(
				verdict=DivineCommandMoralValue.OBLIGATORY,
				branch_id="binding_command_obligates",
				explanation=(
					"A stipulated command of a loving God is actually addressed to "
					"the addressee, passes the supplied love filter, and is claimed "
					f"to change the act's status by {premises.change_type.name}. The "
					"supplied prior status is "
					f"{premises.prior_status.name}. On these conditional premises the "
					"act is obligatory."
				),
				decisive_premises=(
					DIVINE_COMMAND_SOURCE.key,
					DIVINE_COMMAND_ACTUAL_DEMAND.key,
					DIVINE_COMMAND_CONTENT.key,
					DIVINE_COMMAND_CHANGE_TYPE.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_CORE_SOURCES,
				limitations=(
					"The command's authority and content are supplied; the engine "
					"does not verify them.",
				),
			)

		# The remaining command status is FORBIDDEN. The symmetric conflict
		# case is a bare prohibition of an act that is independently required.
		if (
			premises.prior_status is PriorStatus.REQUIRED
			and premises.change_type is ChangeType.CONSTITUTIVE
		):
			return EngineAssessment(
				verdict=DivineCommandMoralValue.CONFLICT,
				branch_id="constitutive_prohibition_conflicts_with_requirement",
				explanation=(
					"A binding command is claimed to constitute a prohibition of an "
					"act that the supplied independent considerations mark as "
					"REQUIRED. A bare constitutive prohibition names no recognized "
					"mechanism for reversing the requirement, so the model refuses to "
					"rank the prohibition and the prior obligation."
				),
				decisive_premises=(
					DIVINE_COMMAND_COMMAND_STATUS.key,
					DIVINE_COMMAND_PRIOR_STATUS.key,
					DIVINE_COMMAND_CHANGE_TYPE.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_CORE_SOURCES,
				limitations=(
					"The conflict is a modelling limit; the engine does not decide "
					"whether the prohibition or the prior requirement wins.",
				),
			)
		return EngineAssessment(
			verdict=DivineCommandMoralValue.WRONG,
			branch_id="binding_prohibition_forbids",
			explanation=(
				"A stipulated command of a loving God is actually addressed to the "
				"addressee, passes the supplied love filter, and is claimed to "
				f"change the act's status by {premises.change_type.name}. The act is "
				"forbidden on these conditional premises."
			),
			decisive_premises=(
				DIVINE_COMMAND_SOURCE.key,
				DIVINE_COMMAND_ACTUAL_DEMAND.key,
				DIVINE_COMMAND_CONTENT.key,
				DIVINE_COMMAND_CHANGE_TYPE.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_CORE_SOURCES,
			limitations=(
				"The command's authority and content are supplied; the engine does "
				"not verify them.",
			),
		)

	def _assessment_without_command(self, premises: DivineCommandPremises) -> EngineAssessment:
		"""Return the status when no purported command is reported.

		A divine will that is not a command does not obligate. It can make an
		otherwise permitted act supererogatory, following Adams's distinction
		between command and will.
		"""
		if (
			premises.divine_will is DivineWill.WILLED
			and premises.prior_status is PriorStatus.PERMITTED
		):
			return EngineAssessment(
				verdict=DivineCommandMoralValue.SUPEREROGATORY,
				branch_id="no_command_divine_will_supererogatory",
				explanation=(
					"No purported command is reported, but the application stipulates "
					"that God wills the act without commanding it. The supplied prior "
					"status is PERMITTED, so doing the act is good beyond obligation "
					"on Adams's command/will distinction."
				),
				decisive_premises=(
					DIVINE_COMMAND_COMMAND_STATUS.key,
					DIVINE_COMMAND_DIVINE_WILL.key,
					DIVINE_COMMAND_PRIOR_STATUS.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_CORE_SOURCES,
				limitations=("An unexpressed divine will is not treated as an obligation.",),
			)
		return self._assessment_for_prior_status(
			premises,
			branch_prefix="no_command",
			reason=(
				"No purported command is reported, so the act's supplied independent status stands."
			),
		)

	def _not_binding_assessment(
		self,
		premises: DivineCommandPremises,
		*,
		reason: str,
		branch_id: str,
	) -> EngineAssessment:
		"""Report the prior status when a purported command does not bind.

		The second pass found that discarding ``prior_status`` let a human
		command to do a forbidden act return ``NOT_BINDING``, which projects to
		neutral, while the same act without a command returned ``WRONG``. The
		non-binding conclusion therefore reports the known prior status.
		"""
		if premises.prior_status is PriorStatus.FORBIDDEN:
			verdict = DivineCommandMoralValue.WRONG
			consequence = (
				"Because the supplied prior status is FORBIDDEN, the known "
				"prohibition remains in force; the non-binding command does not make "
				"the act neutral."
			)
		elif premises.prior_status is PriorStatus.REQUIRED:
			verdict = DivineCommandMoralValue.OBLIGATORY
			consequence = (
				"Because the supplied prior status is REQUIRED, the act remains "
				"obligatory on the independent considerations; the non-binding "
				"command adds nothing."
			)
		elif premises.prior_status is PriorStatus.SUPEREROGATORY:
			verdict = DivineCommandMoralValue.SUPEREROGATORY
			consequence = (
				"Because the supplied prior status is SUPEREROGATORY, the act "
				"remains beyond obligation on the independent considerations."
			)
		elif premises.prior_status is PriorStatus.PERMITTED:
			verdict = DivineCommandMoralValue.NOT_BINDING
			consequence = (
				"Because the supplied prior status is PERMITTED, the act remains "
				"permitted and the non-binding command creates no obligation. The "
				"permitted result is neutral for comparison, not good."
			)
		else:
			verdict = DivineCommandMoralValue.NOT_BINDING
			consequence = (
				"The supplied prior status is UNKNOWN, so this verdict does not "
				"determine whether the act is permitted; unknown is not permission."
			)
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=(f"The purported command does not bind because {reason}. {consequence}"),
			decisive_premises=(
				DIVINE_COMMAND_SOURCE.key,
				DIVINE_COMMAND_PRIOR_STATUS.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_AUTHORITY_SOURCES,
			limitations=(
				"The engine cannot verify whether the claimed source has authority; "
				"it only records that the supplied source does not bind here.",
			),
		)

	def _assessment_for_prior_status(
		self,
		premises: DivineCommandPremises,
		*,
		branch_prefix: str,
		reason: str,
	) -> EngineAssessment:
		"""Project the supplied independent status onto the verdicts."""
		if premises.prior_status is PriorStatus.REQUIRED:
			verdict = DivineCommandMoralValue.OBLIGATORY
		elif premises.prior_status is PriorStatus.PERMITTED:
			verdict = DivineCommandMoralValue.PERMITTED
		elif premises.prior_status is PriorStatus.FORBIDDEN:
			verdict = DivineCommandMoralValue.WRONG
		elif premises.prior_status is PriorStatus.SUPEREROGATORY:
			verdict = DivineCommandMoralValue.SUPEREROGATORY
		else:
			return EngineAssessment(
				verdict=DivineCommandMoralValue.UNDETERMINED,
				branch_id=f"{branch_prefix}_unknown_prior_status",
				explanation=(
					f"{reason} The supplied prior status is UNKNOWN, so the engine "
					"cannot determine the act's obligation-family status; unknown is "
					"not permission."
				),
				decisive_premises=(
					DIVINE_COMMAND_COMMAND_STATUS.key,
					DIVINE_COMMAND_PRIOR_STATUS.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_CORE_SOURCES,
				limitations=("The prior status is a supplied assessment, not a derivation.",),
			)
		return EngineAssessment(
			verdict=verdict,
			branch_id=f"{branch_prefix}_{premises.prior_status.name.lower()}",
			explanation=(
				f"{reason} The supplied prior status is "
				f"{premises.prior_status.name}, so the act's obligation-family "
				"status is unchanged."
			),
			decisive_premises=(
				DIVINE_COMMAND_COMMAND_STATUS.key,
				DIVINE_COMMAND_PRIOR_STATUS.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_CORE_SOURCES,
			limitations=("The prior status is a supplied assessment, not a derivation.",),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict when a supplied subset already decides the case."""
		command_status = supplied.get(DIVINE_COMMAND_COMMAND_STATUS.key)
		prior_status = supplied.get(DIVINE_COMMAND_PRIOR_STATUS.key)
		if not isinstance(prior_status, PriorStatus):
			return None
		if command_status is CommandStatus.NEITHER:
			divine_will = supplied.get(DIVINE_COMMAND_DIVINE_WILL.key)
			if prior_status is PriorStatus.PERMITTED:
				# Without the divine-will premise the missing value could be
				# WILLED, which would make the act supererogatory, so the subset
				# is not yet sufficient.
				if not isinstance(divine_will, DivineWill):
					return None
				if divine_will is DivineWill.WILLED:
					return EngineAssessment(
						verdict=DivineCommandMoralValue.SUPEREROGATORY,
						branch_id="no_command_divine_will_sufficient_subset",
						explanation=(
							"No purported command is supplied, the supplied prior "
							"status is PERMITTED, and the supplied divine will is "
							"WILLED. On Adams's command/will distinction the act is "
							"good beyond obligation."
						),
						decisive_premises=(
							DIVINE_COMMAND_COMMAND_STATUS.key,
							DIVINE_COMMAND_DIVINE_WILL.key,
							DIVINE_COMMAND_PRIOR_STATUS.key,
						),
						considered_premises=tuple(
							key for key in _CONSIDERED_PREMISES if key in supplied
						),
						sources=_CORE_SOURCES,
						limitations=(
							"The remaining premises were not supplied and were not assessed.",
						),
					)
				return EngineAssessment(
					verdict=DivineCommandMoralValue.PERMITTED,
					branch_id="no_command_prior_permitted_sufficient_subset",
					explanation=(
						"No purported command is supplied, the supplied prior status "
						"is PERMITTED, and the supplied divine will is "
						f"{divine_will.name}. The act is permitted on the independent "
						"considerations."
					),
					decisive_premises=(
						DIVINE_COMMAND_COMMAND_STATUS.key,
						DIVINE_COMMAND_DIVINE_WILL.key,
						DIVINE_COMMAND_PRIOR_STATUS.key,
					),
					considered_premises=tuple(
						key for key in _CONSIDERED_PREMISES if key in supplied
					),
					sources=_CORE_SOURCES,
					limitations=(
						"The remaining premises were not supplied and were not assessed.",
					),
				)
			if prior_status is PriorStatus.REQUIRED:
				return self._partial_prior_status(
					verdict=DivineCommandMoralValue.OBLIGATORY,
					prior_status=prior_status,
				)
			if prior_status is PriorStatus.FORBIDDEN:
				return self._partial_prior_status(
					verdict=DivineCommandMoralValue.WRONG,
					prior_status=prior_status,
				)
			if prior_status is PriorStatus.SUPEREROGATORY:
				return self._partial_prior_status(
					verdict=DivineCommandMoralValue.SUPEREROGATORY,
					prior_status=prior_status,
				)
			return None
		if command_status not in (CommandStatus.COMMANDED, CommandStatus.FORBIDDEN):
			return None
		source = supplied.get(DIVINE_COMMAND_SOURCE.key)
		if not isinstance(source, CommandSource) or source is CommandSource.UNKNOWN:
			return None
		if source is CommandSource.LOVING_GOD:
			return None
		if prior_status is PriorStatus.FORBIDDEN:
			verdict = DivineCommandMoralValue.WRONG
		elif prior_status is PriorStatus.REQUIRED:
			verdict = DivineCommandMoralValue.OBLIGATORY
		elif prior_status is PriorStatus.SUPEREROGATORY:
			verdict = DivineCommandMoralValue.SUPEREROGATORY
		else:
			verdict = DivineCommandMoralValue.NOT_BINDING
		return EngineAssessment(
			verdict=verdict,
			branch_id="non_divine_source_sufficient_subset",
			explanation=(
				f"The supplied source is {source.name}, which cannot bind under this "
				f"contract. The supplied prior status is {prior_status.name}; the "
				"engine therefore reports that independent status rather than "
				"discarding it."
			),
			decisive_premises=(
				DIVINE_COMMAND_SOURCE.key,
				DIVINE_COMMAND_PRIOR_STATUS.key,
			),
			considered_premises=tuple(key for key in _CONSIDERED_PREMISES if key in supplied),
			sources=_AUTHORITY_SOURCES,
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)

	def _partial_prior_status(
		self,
		*,
		verdict: DivineCommandMoralValue,
		prior_status: PriorStatus,
	) -> EngineAssessment:
		"""Return a no-command partial assessment for a known prior status."""
		return EngineAssessment(
			verdict=verdict,
			branch_id="no_command_sufficient_subset",
			explanation=(
				"No purported command is supplied, and the supplied prior status is "
				f"{prior_status.name}. The act's status therefore follows the "
				"independent considerations."
			),
			decisive_premises=(
				DIVINE_COMMAND_COMMAND_STATUS.key,
				DIVINE_COMMAND_PRIOR_STATUS.key,
			),
			considered_premises=(
				DIVINE_COMMAND_COMMAND_STATUS.key,
				DIVINE_COMMAND_PRIOR_STATUS.key,
			),
			sources=_CORE_SOURCES,
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)


__all__ = [
	"DIVINE_COMMAND_ACTUAL_DEMAND",
	"DIVINE_COMMAND_CHANGE_TYPE",
	"DIVINE_COMMAND_COMMAND_STATUS",
	"DIVINE_COMMAND_CONTRACT",
	"DIVINE_COMMAND_CONTENT",
	"DIVINE_COMMAND_DIVINE_WILL",
	"DIVINE_COMMAND_PREMISE_DEFINITIONS",
	"DIVINE_COMMAND_PRIOR_STATUS",
	"DIVINE_COMMAND_SOURCE",
	"ChangeType",
	"CommandContent",
	"CommandSource",
	"CommandStatus",
	"DivineCommandEngine",
	"DivineCommandMoralValue",
	"DivineCommandPremises",
	"DivineWill",
	"PriorStatus",
]
