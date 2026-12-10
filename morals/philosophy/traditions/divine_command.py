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

		The projection is coarse on purpose. ``NOT_BINDING``, ``CONFLICT``, and
		``UNDETERMINED`` are verdicts about what the supplied premises establish,
		not claims that the act is morally neutral.
		"""
		if self is DivineCommandMoralValue.OBLIGATORY:
			return MoralValue.GOOD
		if self is DivineCommandMoralValue.WRONG:
			return MoralValue.BAD
		if self is DivineCommandMoralValue.PERMITTED:
			return MoralValue.GOOD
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
				"forbids this act, conditional on the supplied theological premises"
			)
		if self is DivineCommandMoralValue.PERMITTED:
			return (
				"No binding divine command bears on this act; the supplied prior "
				"status is permitted"
			)
		if self is DivineCommandMoralValue.SUPEREROGATORY:
			return (
				"God wills the act without commanding it; doing it is beyond "
				"obligation on the supplied premises"
			)
		if self is DivineCommandMoralValue.NOT_BINDING:
			return (
				"The purported command does not create an obligation on the supplied "
				"premises; this verdict does not determine the act's prior status"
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
		"independent status when no command binds, to detect a conflict with a "
		"command, and to interpret an informational command."
	),
	semantics_id="divine_command.prior_status.v1",
	owner="divine_command",
	value_type=EnumType(PriorStatus),
	domain_note="REQUIRED, PERMITTED, FORBIDDEN, SUPEREROGATORY, or UNKNOWN.",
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
	version="1",
	verdict_type=DivineCommandMoralValue,
	premise_type=DivineCommandPremises,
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


class DivineCommandEngine(MoralEngine[DivineCommandPremises, DivineCommandMoralValue]):
	"""Apply the implemented restricted modified divine-command reading.

	The rule is a small ordered decision tree. The action text is deliberately
	unread: the case author carries the command, authority, love-consistency,
	prior status, and change mechanism in the premises.
	"""

	contract = DIVINE_COMMAND_CONTRACT

	def evaluate_case(
		self, action: str, premises: DivineCommandPremises
	) -> DivineCommandMoralValue:
		"""Return the obligation-family verdict for the supplied premises."""
		if premises.command_status is CommandStatus.UNKNOWN:
			return DivineCommandMoralValue.UNDETERMINED

		# No purported command. Report the supplied independent status, and let
		# a divine will that is not a command make an otherwise permitted act
		# supererogatory (Adams's command/will distinction).
		if premises.command_status is CommandStatus.NEITHER:
			return self._verdict_without_command(premises)

		# A purported command needs an identifiable authority. The engine cannot
		# verify the application's claim, but it can refuse to treat an
		# unauthorized, human, or missing source as a divine command.
		if premises.source is CommandSource.UNKNOWN:
			return DivineCommandMoralValue.UNDETERMINED
		if premises.source is not CommandSource.LOVING_GOD:
			return DivineCommandMoralValue.NOT_BINDING

		# Adams: an unexpressed wish is not an actual demand, so it does not
		# create an obligation for the addressee.
		if not premises.actual_demand:
			return DivineCommandMoralValue.NOT_BINDING

		# The love filter is a supplied defeater, not a love calculus. Unknown
		# content cannot certify a command of a loving God; cruelty for its own
		# sake is not treated as such a command.
		if premises.content is CommandContent.UNKNOWN:
			return DivineCommandMoralValue.UNDETERMINED
		if premises.content is CommandContent.CRUEL_FOR_ITS_OWN_SAKE:
			return DivineCommandMoralValue.NOT_BINDING

		# The claimed change mechanism must be identifiable. Information leaves
		# the objective status alone; a constitutive command is the pure
		# divine-command branch.
		if premises.change_type is ChangeType.UNKNOWN:
			return DivineCommandMoralValue.UNDETERMINED
		if premises.change_type is ChangeType.INFORMATION:
			return self._verdict_for_prior_status(premises.prior_status)

		if premises.command_status is CommandStatus.COMMANDED:
			# A bare constitutive command does not silently override a known
			# prior prohibition. The application must name a recognized
			# mechanism for the reversal, or the model reports the conflict.
			if (
				premises.prior_status is PriorStatus.FORBIDDEN
				and premises.change_type is ChangeType.CONSTITUTIVE
			):
				return DivineCommandMoralValue.CONFLICT
			return DivineCommandMoralValue.OBLIGATORY

		# The remaining command status is FORBIDDEN. The symmetric conflict
		# case is a bare prohibition of an act that is independently required.
		if (
			premises.prior_status is PriorStatus.REQUIRED
			and premises.change_type is ChangeType.CONSTITUTIVE
		):
			return DivineCommandMoralValue.CONFLICT
		return DivineCommandMoralValue.WRONG

	def _verdict_without_command(self, premises: DivineCommandPremises) -> DivineCommandMoralValue:
		"""Return the status when no purported command is reported.

		A divine will that is not a command does not obligate. It can make an
		otherwise permitted act supererogatory, following Adams's distinction
		between command and will.
		"""
		if premises.divine_will is DivineWill.WILLED:
			if premises.prior_status is PriorStatus.PERMITTED:
				return DivineCommandMoralValue.SUPEREROGATORY
			if premises.prior_status is PriorStatus.UNKNOWN:
				return DivineCommandMoralValue.UNDETERMINED
		return self._verdict_for_prior_status(premises.prior_status)

	@staticmethod
	def _verdict_for_prior_status(prior_status: PriorStatus) -> DivineCommandMoralValue:
		"""Project a supplied independent status onto the obligation verdicts."""
		if prior_status is PriorStatus.REQUIRED:
			return DivineCommandMoralValue.OBLIGATORY
		if prior_status is PriorStatus.PERMITTED:
			return DivineCommandMoralValue.PERMITTED
		if prior_status is PriorStatus.FORBIDDEN:
			return DivineCommandMoralValue.WRONG
		if prior_status is PriorStatus.SUPEREROGATORY:
			return DivineCommandMoralValue.SUPEREROGATORY
		return DivineCommandMoralValue.UNDETERMINED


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
