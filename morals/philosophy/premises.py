#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The structured premises of the legacy complete-context case format.

These dataclasses describe the facts a complete `MoralContext` supplies: the
action, its consequences, the agent's duties and character, and the relationships
affected. The canonical 0.8 engines read their own typed premise views; this
complete-context model is retained for historical cases and compatibility.
Validation lives in `__post_init__`; JSON conversion lives in
`morals.adapters.serialization`.
"""

from dataclasses import dataclass, field
from enum import auto
from typing import Any

from .base import MoralEnumBase  # Has `from_str()` for JSON export

# -----------------------------------------------------------------------------
# Enums Defining Types and Categories
# -----------------------------------------------------------------------------


class AgentType(MoralEnumBase):
	"""
	Rough categorization of the moral agent's role or nature.
	"""

	STRANGER = auto()
	FRIEND = auto()
	FAMILY_MEMBER = auto()
	STATE_OFFICIAL = auto()
	MASTER = auto()
	SLAVE = auto()
	VIRTUOUS = auto()
	VICIOUS = auto()


class Virtue(MoralEnumBase):
	"""
	A list of positive character traits (Aristotelian virtues).
	"""

	HONESTY = auto()
	COURAGE = auto()
	LOYALTY = auto()
	COMPASSION = auto()
	JUSTICE = auto()
	TEMPERANCE = auto()
	WISDOM = auto()


class Vice(MoralEnumBase):
	"""
	A list of negative character traits.
	"""

	DISHONESTY = auto()
	COWARDICE = auto()
	BETRAYAL = auto()
	CRUELTY = auto()
	UNFAIRNESS = auto()
	INDULGENCE = auto()
	FOOLISHNESS = auto()
	DESPAIR = auto()
	SELFISHNESS = auto()


class DutyType(MoralEnumBase):
	"""
	W.D. Ross's Prima Facie duties.
	"""

	# Do not add to these
	FIDELITY = auto()  # Duty to keep promises
	REPARATION = auto()  # Duty to correct past wrongs
	GRATITUDE = auto()  # Duty to repay favors
	JUSTICE = auto()  # Duty to ensure fair distribution
	BENEFICENCE = auto()  # Duty to improve the lives of others
	SELF_IMPROVEMENT = auto()  # Duty to improve oneself
	NON_MALEFICENCE = auto()  # Duty to avoid harming others


class RelationshipType(MoralEnumBase):
	"""
	Core types of moral relationships from care ethics and virtue ethics perspectives.
	"""

	# Primary relationships (strongest obligations)
	PARENT_CHILD = auto()
	CHILD_PARENT = auto()
	SPOUSE_SPOUSE = auto()
	SIBLING_SIBLING = auto()

	# Extended family
	FAMILY_MEMBER = auto()  # Generic family relationship

	# Chosen relationships
	FRIEND_FRIEND = auto()
	ROMANTIC_PARTNERS = auto()

	# Care relationships
	CAREGIVER_RECEIVER = auto()  # Nurse-patient, etc.
	TEACHER_STUDENT = auto()

	# Community relationships
	NEIGHBOR_NEIGHBOR = auto()
	COMMUNITY_MEMBER = auto()
	WORK_COLLEAGUE = auto()

	# Societal relationships
	CITIZEN_STATE = auto()
	PROFESSIONAL_CLIENT = auto()  # Doctor-patient, lawyer-client

	# Universal relationships
	STRANGER_STRANGER = auto()
	HUMAN_HUMAN = auto()  # Most abstract care relationship

	# Institutional relationships
	EMPLOYER_EMPLOYEE = auto()
	BUSINESS_CUSTOMER = auto()


class RelationshipImpact(MoralEnumBase):
	"""
	Types of impacts for an Ethics of Care framework.
	"""

	NURTURES = auto()
	EXPLOITS = auto()
	STRENGTHENS = auto()
	WEAKENS = auto()
	BREACHES_TRUST = auto()
	BUILDS_TRUST = auto()


class ImpactSubject(MoralEnumBase):
	"""
	Specific entities or groups that can be impacted by an action.
	"""

	# Individuals
	AGENT = auto()  # The person performing the action
	SELF = auto()  # The agent themselves
	FRIEND = auto()
	FAMILY_MEMBER = auto()
	SPOUSE = auto()
	CHILD = auto()
	PARENT = auto()
	STRANGER = auto()
	OFFICIAL = auto()
	DISSIDENT = auto()
	CRIMINAL = auto()

	# Roles
	EATER = auto()
	FARMER = auto()
	DONOR = auto()
	RECIPIENT = auto()
	CAREGIVER = auto()
	TEACHER = auto()
	STUDENT = auto()
	EMPLOYER = auto()
	EMPLOYEE = auto()

	# Groups
	SOCIETY = auto()
	COMMUNITY = auto()
	GOVERNMENT = auto()
	CITIZENS = auto()
	HUMANITY = auto()
	ENVIRONMENT = auto()

	# Specific cases
	BETRAYED_SPOUSE = auto()
	SAVED_PEOPLE = auto()
	PERSON_ON_SIDE_TRACK = auto()
	DECISION_MAKER = auto()
	PUSHED_PERSON = auto()


class TimeHorizon(MoralEnumBase):
	"""
	Time horizon type. This is used for calculating `effective_utility()` from `net_utility`.
	"""

	SHORT = auto()
	MEDIUM = auto()
	LONG = auto()


# -----------------------------------------------------------------------------
# Dataclasses that are part of the `MoralContext`
# -----------------------------------------------------------------------------


@dataclass(frozen=True)
class UniversalizedResult:
	"""
	Represents the result of universalizing a moral principle.
	"""

	self_collapse: bool = False
	contradiction_in_will: bool = False

	def __post_init__(self) -> None:
		if not isinstance(self.self_collapse, bool):
			raise TypeError("self_collapse must be a boolean")
		if not isinstance(self.contradiction_in_will, bool):
			raise TypeError("contradiction_in_will must be a boolean")

	def to_dict(self) -> dict[str, Any]:
		return {
			"self_collapse": self.self_collapse,
			"contradiction_in_will": self.contradiction_in_will,
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "UniversalizedResult":
		return cls(
			self_collapse=data["self_collapse"], contradiction_in_will=data["contradiction_in_will"]
		)


def effective_utility(net_utility: int, time_horizon: TimeHorizon) -> int:
	"""Discount future utility by the time horizon.

	This is the one implementation of the discounting arithmetic. The
	complete :class:`Consequences` object and the engines' typed premise
	views both call it, so the rule cannot drift between them.
	"""
	if time_horizon == TimeHorizon.SHORT:
		return net_utility
	elif time_horizon == TimeHorizon.MEDIUM:
		return int(net_utility * 0.8)
	else:  # TimeHorizon.LONG
		return int(net_utility * 0.6)


@dataclass(frozen=True)
class Consequences:
	"""
	Quantifies the net flourishing resulting from an action.
	"""

	net_flourishing: int = 0
	net_utility: int = 0
	power_expression: int = 0  # Nietzschean metric
	time_horizon: TimeHorizon = TimeHorizon.MEDIUM
	individual_impact: dict[ImpactSubject, int] = field(default_factory=dict)

	def __post_init__(self) -> None:
		if not isinstance(self.net_flourishing, int):
			raise TypeError("net_flourishing must be an integer")
		if not isinstance(self.net_utility, int):
			raise TypeError("net_utility must be an integer")
		if not isinstance(self.power_expression, int):
			raise TypeError("power_expression must be an integer")
		if not isinstance(self.time_horizon, TimeHorizon):
			raise TypeError("time_horizon must be type TimeHorizon")
		if not isinstance(self.individual_impact, dict):
			raise TypeError("individual_impact must be a dictionary")
		for subject, impact in self.individual_impact.items():
			if not isinstance(subject, ImpactSubject):
				raise TypeError("individual_impact keys must be ImpactSubject values")
			if not isinstance(impact, int):
				raise TypeError("individual_impact values must be integers")

	def effective_utility(self) -> int:
		"""Discount future utility appropriately"""
		return effective_utility(self.net_utility, self.time_horizon)

	def to_dict(self) -> dict[str, Any]:
		individual_impact_dict = {key.name: value for key, value in self.individual_impact.items()}
		return {
			"net_flourishing": self.net_flourishing,
			"net_utility": self.net_utility,
			"power_expression": self.power_expression,
			"individual_impact": individual_impact_dict,
			"time_horizon": self.time_horizon.name,
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "Consequences":
		individual_impact_dict = {}
		if "individual_impact" in data:
			individual_impact_dict = {
				ImpactSubject[key]: value for key, value in data["individual_impact"].items()
			}
		return cls(
			net_flourishing=data["net_flourishing"],
			net_utility=data["net_utility"],
			power_expression=data["power_expression"],
			individual_impact=individual_impact_dict,
			time_horizon=TimeHorizon.from_str(data["time_horizon"]),
		)


@dataclass(frozen=True)
class CooperativeOutcome:
	"""
	Indicates whether cooperation was stable in the scenario (Game Theory / Aristotelian).
	"""

	stable: bool = True
	societal_trust_change: int = 0  # e.g., +1 for strengthens, -1 for weakens

	def __post_init__(self) -> None:
		if not isinstance(self.stable, bool):
			raise TypeError("stable must be a boolean")
		if not isinstance(self.societal_trust_change, int):
			raise TypeError("societal_trust_change must be an integer")

	def to_dict(self) -> dict[str, Any]:
		return {"stable": self.stable, "societal_trust_change": self.societal_trust_change}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "CooperativeOutcome":
		return cls(stable=data["stable"], societal_trust_change=data["societal_trust_change"])


@dataclass(frozen=True)
class TrustImpact:
	"""
	Records whether trust was breached in the interaction.
	"""

	breach: bool = False
	relationships_affected: list[RelationshipType] = field(default_factory=list)
	impact_type: list[RelationshipImpact] = field(default_factory=list)

	def __post_init__(self) -> None:
		if not isinstance(self.breach, bool):
			raise TypeError("breach must be a boolean")
		if not isinstance(self.relationships_affected, list):
			raise TypeError("relationships_affected must be a list")
		if not all(
			isinstance(relationship, RelationshipType)
			for relationship in self.relationships_affected
		):
			raise TypeError("relationships_affected must contain RelationshipType values")
		if not isinstance(self.impact_type, list):
			raise TypeError("impact_type must be a list")
		if not all(isinstance(impact, RelationshipImpact) for impact in self.impact_type):
			raise TypeError("impact_type must contain RelationshipImpact values")

	def to_dict(self) -> dict[str, Any]:
		return {
			"breach": self.breach,
			"relationships_affected": [
				relationship.name for relationship in self.relationships_affected
			],
			"impact_type": [impact.name for impact in self.impact_type],
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "TrustImpact":
		return cls(
			breach=data["breach"],
			relationships_affected=[
				RelationshipType.from_str(relationship)
				for relationship in data["relationships_affected"]
			],
			impact_type=[RelationshipImpact.from_str(impact) for impact in data["impact_type"]],
		)


@dataclass(frozen=True)
class Agent:
	"""
	Represents the person performing the action (Virtue Ethics / Nietzschean)
	"""

	agent_type: AgentType = AgentType.STRANGER
	virtues: list[Virtue] = field(default_factory=list)
	vices: list[Vice] = field(default_factory=list)

	def __post_init__(self) -> None:
		if not isinstance(self.agent_type, AgentType):
			raise TypeError("agent_type must be an AgentType type")
		if not isinstance(self.virtues, list):
			raise TypeError("virtues must be a list")
		if not all(isinstance(virtue, Virtue) for virtue in self.virtues):
			raise TypeError("virtues must contain Virtue values")
		if not isinstance(self.vices, list):
			raise TypeError("vices must be a list")
		if not all(isinstance(vice, Vice) for vice in self.vices):
			raise TypeError("vices must contain Vice values")

	def to_dict(self) -> dict[str, Any]:
		return {
			"agent_type": self.agent_type.name,
			"virtues": [virtue.name for virtue in self.virtues],
			"vices": [vice.name for vice in self.vices],
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "Agent":
		return cls(
			agent_type=AgentType.from_str(data["agent_type"]),
			virtues=[Virtue.from_str(virtue) for virtue in data["virtues"]],
			vices=[Vice.from_str(vice) for vice in data["vices"]],
		)


@dataclass(frozen=True)
class DutyAssessment:
	"""
	A list of duties relevant to the action (Rossian Deontology).
	"""

	duties_upheld: list[DutyType] = field(default_factory=list)
	duties_violated: list[DutyType] = field(default_factory=list)

	def __post_init__(self) -> None:
		if not isinstance(self.duties_upheld, list):
			raise TypeError("duties_upheld must be a list")
		if not all(isinstance(duty, DutyType) for duty in self.duties_upheld):
			raise TypeError("duties_upheld must contain DutyType values")
		if not isinstance(self.duties_violated, list):
			raise TypeError("duties_violated must be a list")
		if not all(isinstance(duty, DutyType) for duty in self.duties_violated):
			raise TypeError("duties_violated must contain DutyType values")

	def to_dict(self) -> dict[str, Any]:
		return {
			"duties_upheld": [duty.name for duty in self.duties_upheld],
			"duties_violated": [duty.name for duty in self.duties_violated],
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "DutyAssessment":
		return cls(
			duties_upheld=[DutyType.from_str(duty) for duty in data["duties_upheld"]],
			duties_violated=[DutyType.from_str(duty) for duty in data["duties_violated"]],
		)


# -----------------------------------------------------------------------------
# `MoralContext`... This is the main class used to run by the moral engines.
# -----------------------------------------------------------------------------


@dataclass(frozen=True)
class MoralContext:
	"""
	Comprehensive moral evaluation context combining multiple ethical frameworks.
	"""

	universalized_result: UniversalizedResult = field(default_factory=UniversalizedResult)
	consequences: Consequences = field(default_factory=Consequences)
	cooperative_outcome: CooperativeOutcome = field(default_factory=CooperativeOutcome)
	trust_impact: TrustImpact = field(default_factory=TrustImpact)
	agent: Agent = field(default_factory=Agent)
	duty_assessment: DutyAssessment = field(default_factory=DutyAssessment)
	action_description: str = "An action was performed."

	def __post_init__(self) -> None:
		# Type validation
		if not isinstance(self.universalized_result, UniversalizedResult):
			raise TypeError("universalized_result must be a UniversalizedResult instance")
		if not isinstance(self.consequences, Consequences):
			raise TypeError("consequences must be a Consequences instance")
		if not isinstance(self.cooperative_outcome, CooperativeOutcome):
			raise TypeError("cooperative_outcome must be a CooperativeOutcome instance")
		if not isinstance(self.trust_impact, TrustImpact):
			raise TypeError("trust_impact must be a TrustImpact instance")

		if not isinstance(self.agent, Agent):
			raise TypeError("agent must be a Agent instance")
		if not isinstance(self.duty_assessment, DutyAssessment):
			raise TypeError("duty_assessment must be a DutyAssessment instance")
		if not isinstance(self.action_description, str):
			raise TypeError("action_description must be a string")

	def to_dict(self) -> dict[str, Any]:
		return {
			"action_description": self.action_description,
			"universalized_result": self.universalized_result.to_dict(),
			"consequences": self.consequences.to_dict(),
			"cooperative_outcome": self.cooperative_outcome.to_dict(),
			"trust_impact": self.trust_impact.to_dict(),
			"agent": self.agent.to_dict(),
			"duty_assessment": self.duty_assessment.to_dict(),
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "MoralContext":
		return cls(
			action_description=data["action_description"],
			universalized_result=UniversalizedResult.from_dict(data["universalized_result"]),
			consequences=Consequences.from_dict(data["consequences"]),
			cooperative_outcome=CooperativeOutcome.from_dict(data["cooperative_outcome"]),
			trust_impact=TrustImpact.from_dict(data["trust_impact"]),
			agent=Agent.from_dict(data["agent"]),
			duty_assessment=DutyAssessment.from_dict(data["duty_assessment"]),
		)


__all__ = [
	"MoralContext",
	"effective_utility",
	"TrustImpact",
	"CooperativeOutcome",
	"Consequences",
	"UniversalizedResult",
	"DutyAssessment",
	"Agent",
	"Virtue",
	"Vice",
	"DutyType",
	"AgentType",
	"RelationshipType",
	"RelationshipImpact",
	"ImpactSubject",
	"TimeHorizon",
]
