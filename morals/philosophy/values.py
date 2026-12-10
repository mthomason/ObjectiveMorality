#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Verdict types: the shared scale and each tradition's own vocabulary.

`MoralValue` is the GOOD/BAD/NEUTRAL scale used to compare traditions. Each
tradition also has a more precise verdict type with a short explanation of its
moral quality. Both are defined here so the comparison table stays in one place.
"""

from abc import ABC, abstractmethod
from enum import Enum, auto

from .base import AbcEnumMeta


class MoralValue(Enum):
	"""
	The fundamental, shared moral valuations for cross-philosophical comparison.
	"""

	GOOD = auto()  # Good, excellent, permissible, righteous
	BAD = auto()  # Bad, impermissible, vicious, corrupt
	NEUTRAL = auto()  # Permissible... the continent state

	def is_positive(self) -> bool:
		return self == MoralValue.GOOD

	def is_negative(self) -> bool:
		return self == MoralValue.BAD

	def is_neutral(self) -> bool:
		return self == MoralValue.NEUTRAL

	def to_core(self) -> "MoralValue":
		"""Maps any MoralValue to itself. This is the foundation."""
		return self

	def __str__(self) -> str:
		"""Pretty print value."""
		return self.name.title()


class JudgmentStatus(Enum):
	"""What kind of outcome a verdict represents.

	This is not a second moral verdict. It records whether the tradition's own
	vocabulary reports a determine judgment, an inapplicability finding,
	insufficient information, a genuine conflict, or an undetermined result.
	Execution failure is separate and belongs to the runner.
	"""

	DETERMINATE = "determinate"
	INAPPLICABLE = "inapplicable"
	INSUFFICIENT_INFORMATION = "insufficient_information"
	CONFLICT = "conflict"
	UNDETERMINED = "undetermined"


class PhilosophicalMoralValue(ABC, Enum, metaclass=AbcEnumMeta):
	"""
	Abstract base class for all philosophical moral value enum types.
	"""

	@abstractmethod
	def to_core(self) -> MoralValue:
		"""Maps this specific philosophical value to the universal MoralValue."""
		pass

	@abstractmethod
	def moral_quality(self) -> str:
		pass

	def judgment_status(self) -> JudgmentStatus:
		"""Classify the verdict without inventing a second moral judgment.

		The convention is visible in the member name so a reader can audit it:
		``NOT_APPLICABLE`` is inapplicability; ``INSUFFICIENT_INFORMATION`` and
		``NOT_ASSESSED`` are insufficient information; ``JUDGMENT_REQUIRED`` and
		``CONFLICT`` members report genuine conflict; ``UNDETERMINED``,
		``UNDIAGNOSED``, ``UNESTABLISHED``, and ``UNSPECIFIED`` report no
		established judgment. An engine may override this method when its own
		vocabulary needs a different classification.
		"""
		name = self.name
		if "NOT_APPLICABLE" in name:
			return JudgmentStatus.INAPPLICABLE
		if "INSUFFICIENT_INFORMATION" in name or "NOT_ASSESSED" in name:
			return JudgmentStatus.INSUFFICIENT_INFORMATION
		if "JUDGMENT_REQUIRED" in name or "CONFLICT" in name:
			return JudgmentStatus.CONFLICT
		if any(
			marker in name
			for marker in ("UNDETERMINED", "UNDIAGNOSED", "UNESTABLISHED", "UNSPECIFIED", "UNKNOWN")
		):
			return JudgmentStatus.UNDETERMINED
		return JudgmentStatus.DETERMINATE

	def is_determinate(self) -> bool:
		"""Return whether this verdict reports a determinate judgment."""
		return self.judgment_status() is JudgmentStatus.DETERMINATE

	def __str__(self) -> str:
		"""Pretty print value."""
		return self.name.title()


class RossianMoralValue(PhilosophicalMoralValue):
	"""
	A Rossian moral state.
	"""

	PERMISSIBLE = auto()
	IMPERMISSIBLE = auto()
	CONFLICTING = auto()

	def to_core(self) -> MoralValue:
		"""Map Rossian evaluation to core moral values."""
		if self == RossianMoralValue.PERMISSIBLE:
			return MoralValue.GOOD
		elif self == RossianMoralValue.IMPERMISSIBLE:
			return MoralValue.BAD
		else:
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self == RossianMoralValue.PERMISSIBLE:
			return "All-things-considered duty fulfilled: The balance of prima facie duties favors this action"
		elif self == RossianMoralValue.IMPERMISSIBLE:
			return "All-things-considered duty violated: The balance of prima facie duties prohibits this action"
		else:
			return "Genuine moral dilemma: Competing prima facie duties are too closely balanced to determine an all-things-considered duty"


class UtilitarianMoralValue(PhilosophicalMoralValue):
	"""
	A utilitarian moral state.
	"""

	PERMISSIBLE = auto()
	IMPERMISSIBLE = auto()
	NEUTRAL = auto()

	def to_core(self) -> MoralValue:
		"""Map utilitarian evaluation to core moral values."""
		if self == UtilitarianMoralValue.PERMISSIBLE:
			return MoralValue.GOOD
		elif self == UtilitarianMoralValue.IMPERMISSIBLE:
			return MoralValue.BAD
		else:
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self == UtilitarianMoralValue.PERMISSIBLE:
			return "Produces net positive utility/consequences"
		elif self == UtilitarianMoralValue.IMPERMISSIBLE:
			return "Produces net negative utility/consequences"
		else:
			return "Neutral impact on overall utility"


class AristotelianMoralValue(PhilosophicalMoralValue):
	"""
	Aristotle's four character states from Nicomachean Ethics.
	"""

	VIRTUOUS = auto()  # Excellence (ἀρετή): right action + right desire
	VICIOUS = auto()  # Corruption (κακία): wrong action + wrong desire
	CONTINENT = auto()  # Self-control (ἐγκράτεια): right action + wrong desire
	INCONTINENT = auto()  # Weakness (ἀκρασία): wrong action + right desire

	def to_core(self) -> MoralValue:
		"""Map Aristotle's nuanced evaluation to core moral values."""
		if self == AristotelianMoralValue.VIRTUOUS:
			return MoralValue.GOOD
		elif self == AristotelianMoralValue.VICIOUS:
			return MoralValue.BAD
		else:  # CONTINENT or INCONTINENT
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the moral quality in Aristotelian terms."""
		if self == AristotelianMoralValue.VIRTUOUS:
			return "Excellence of character (right action + right desire)"
		elif self == AristotelianMoralValue.VICIOUS:
			return "Corruption of character (wrong action + wrong desire)"
		elif self == AristotelianMoralValue.CONTINENT:
			return "Self-control (right action + wrong desire)"
		elif self == AristotelianMoralValue.INCONTINENT:
			return "Weakness of will (wrong action + right desire)"
		else:
			raise ValueError(f"Unknown value: {self}")


class NietzscheanMoralValue(PhilosophicalMoralValue):
	"""
	Nietzsche's moral valuations based on master vs. slave morality and will to power.
	"""

	MASTER_GOOD = auto()  # Life-affirming, noble, powerful (for the exceptional)
	MASTER_BAD = auto()  # Life-denying, contemptible, weak (for the exceptional)
	SLAVE_GOOD = auto()  # Meek, humble, pious (from perspective of slave morality)
	SLAVE_BAD = auto()  # Proud, powerful, selfish (from perspective of slave morality)
	# DESCRIPTIVE_SLAVE_GOOD = auto()	# "This is considered good in slave morality"
	# EVALUATIVE_SLAVE_BAD = auto()		# "But I critique it as life-denying"

	def to_core(self) -> MoralValue:
		"""Map Nietzsche's evaluation to core moral values."""
		if self == NietzscheanMoralValue.MASTER_GOOD:
			return MoralValue.GOOD  # From the master perspective
		elif self == NietzscheanMoralValue.SLAVE_GOOD:
			return MoralValue.GOOD  # From the slave perspective
		else:
			return MoralValue.BAD

	def moral_quality(self) -> str:
		"""Describe the moral quality in Nietzschean terms."""
		if self == NietzscheanMoralValue.MASTER_GOOD:
			return "Life-affirming master virtue (noble, powerful)"
		elif self == NietzscheanMoralValue.MASTER_BAD:
			return "Life-denying master vice (contemptible, weak)"
		elif self == NietzscheanMoralValue.SLAVE_GOOD:
			return "Slave virtue (meek, humble, pious)"
		elif self == NietzscheanMoralValue.SLAVE_BAD:
			return "Slave vice (proud, powerful, 'evil')"
		else:
			raise ValueError(f"Unknown value: {self}")

	def __str__(self) -> str:
		"""Pretty print value with underscore removed."""
		return self.name.title().replace("_", " ")


class CareMoralValue(PhilosophicalMoralValue):
	"""
	Ethics of Care moral valuations focused on relational nurturing.
	"""

	CARING = auto()  # Nurtures, maintains, or strengthens relationships
	UNCARING = auto()  # Harms, exploits, or weakens relationships
	NEUTRAL = auto()  # Established non-service; no harm or response found
	INSUFFICIENT_INFORMATION = auto()  # At least one cared-for impact is unknown

	def to_core(self) -> MoralValue:
		"""Map care ethics evaluation to core moral values."""
		if self == CareMoralValue.CARING:
			return MoralValue.GOOD
		elif self == CareMoralValue.UNCARING:
			return MoralValue.BAD
		else:
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the moral quality in care ethics terms."""
		if self == CareMoralValue.CARING:
			return "Nurtures and maintains caring relationships"
		elif self == CareMoralValue.UNCARING:
			return "Harms or exploits relationships"
		elif self == CareMoralValue.INSUFFICIENT_INFORMATION:
			return (
				"The case does not say what happened to at least one affected "
				"cared-for person, and no harm or exploitation is established; this is "
				"not a neutral verdict"
			)
		else:
			return (
				"No response, harm, or exploitation is established: every affected "
				"relation's cared-for has a recorded zero impact, or no relationship "
				"is affected. This is a determined non-service finding, not unknown "
				"information"
			)


class RawlsianMoralValue(PhilosophicalMoralValue):
	"""
	Rawls' moral valuations focused on justice and fairness from behind the veil of ignorance.
	"""

	JUST = auto()  # Promotes fairness, especially for least advantaged
	UNJUST = auto()  # Creates or exacerbates unfair inequality
	NEUTRAL = auto()  # No significant impact on social justice

	def to_core(self) -> MoralValue:
		"""Map Rawlsian evaluation to core moral values."""
		if self == RawlsianMoralValue.JUST:
			return MoralValue.GOOD
		elif self == RawlsianMoralValue.UNJUST:
			return MoralValue.BAD
		else:
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the moral quality in Rawlsian terms."""
		if self == RawlsianMoralValue.JUST:
			return "Promotes fair social arrangements (just)"
		elif self == RawlsianMoralValue.UNJUST:
			return "Creates or maintains unfair inequality (unjust)"
		else:
			return "Neutral impact on social justice"


class KantianMoralValue(PhilosophicalMoralValue):
	"""
	A Kantian deontological moral state.
	"""

	PERMISSIBLE = auto()
	IMPERMISSIBLE = auto()

	def to_core(self) -> MoralValue:
		"""Map Kantian evaluation to core moral values."""
		if self == KantianMoralValue.PERMISSIBLE:
			return MoralValue.GOOD
		elif self == KantianMoralValue.IMPERMISSIBLE:
			return MoralValue.BAD
		else:
			# Should not get here...
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self == KantianMoralValue.PERMISSIBLE:
			return "Passes the categorical imperative test (universalizable without contradiction)"
		elif self == KantianMoralValue.IMPERMISSIBLE:
			return "Fails the categorical imperative test (cannot be universalized without contradiction)"
		else:
			# Should not get here...
			return "No clear violation or adherence to moral law"


class ContractualistMoralValue(PhilosophicalMoralValue):
	"""
	A Contractualist moral state (Scanlon-style).
	"""

	PERMISSIBLE = auto()
	IMPERMISSIBLE = auto()

	def to_core(self) -> MoralValue:
		"""Map Contractualist evaluation to core moral values."""
		if self == ContractualistMoralValue.PERMISSIBLE:
			return MoralValue.GOOD
		elif self == ContractualistMoralValue.IMPERMISSIBLE:
			return MoralValue.BAD
		else:
			# Should not get here...
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self == ContractualistMoralValue.PERMISSIBLE:
			return "Reasonable persons could not reject this principle"
		elif self == ContractualistMoralValue.IMPERMISSIBLE:
			return "Reasonable persons would reject this principle"
		else:
			# Should not get here...
			return "No clear agreement among reasonable persons"


__all__ = [
	"MoralValue",
	"PhilosophicalMoralValue",
	"AristotelianMoralValue",
	"UtilitarianMoralValue",
	"RossianMoralValue",
	"NietzscheanMoralValue",
	"CareMoralValue",
	"RawlsianMoralValue",
	"KantianMoralValue",
	"ContractualistMoralValue",
]
