#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Plain-language guidance for setting premises by hand.

The interactive authoring flow must not ask a student to choose between bare
enum identifiers such as ``BENEFICENCE`` or ``SLIGHT``. This module turns the
premise contracts' own titles, descriptions, and enum members into the short
question, label, and explanation the interface shows.

The data is keyed by stable enum class name and member name, not by a
translated string, so a future localization layer can add locale entries
without changing the philosophical contracts. The descriptions state what the
implemented interpretation means; they do not add a philosophical rule.

This module has no terminal or third-party dependency.
"""

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass
from enum import Enum
from typing import Mapping

from ..philosophy.contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	ListType,
	MappingType,
	PremiseDefinition,
	PremiseValueType,
	TextType,
)

# ---------------------------------------------------------------------------
# Enum member labels and descriptions
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EnumMemberGuidance:
	"""The display label and short explanation for one enum member."""

	label: str
	description: str

	def __post_init__(self) -> None:
		if not isinstance(self.label, str) or not self.label.strip():
			raise TypeError("label must be a non-empty string")
		if not isinstance(self.description, str) or not self.description.strip():
			raise TypeError("description must be a non-empty string")


def _guidance(label: str, description: str) -> EnumMemberGuidance:
	return EnumMemberGuidance(label=label, description=description)


# Labels that read badly when a member name is simply lowercased and spaced.
_MEMBER_LABEL_OVERRIDES: Mapping[str, Mapping[str, str]] = {
	"ImpactSubject": {
		"PERSON_ON_SIDE_TRACK": "Person on the side track",
	},
	"CentralCapability": {
		"SENSES_IMAGINATION_AND_THOUGHT": "Senses, imagination, and thought",
		"CONTROL_OVER_ONES_ENVIRONMENT": "Control over one's environment",
	},
	"Acceptability": {
		"ALL_ACCEPT_COMPROMISE": "All accept a fair compromise",
		"SOME_REJECT_WITH_GENERALIZABLE_REASON": "Some reject with a generalizable reason",
		"SOME_REJECT_WITH_REASON": "Some reject with a reason",
		"SOME_REJECT_NO_REASON": "Some reject without a reason",
	},
	"DutyType": {
		"FIDELITY": "Fidelity",
		"REPARATION": "Reparation",
		"GRATITUDE": "Gratitude",
		"JUSTICE": "Justice",
		"BENEFICENCE": "Beneficence",
		"SELF_IMPROVEMENT": "Self-improvement",
		"NON_MALEFICENCE": "Non-maleficence",
	},
	"KantianMotive": {
		"DUTY": "Duty",
		"INCLINATION": "Inclination",
		"SELF_INTEREST": "Self-interest",
	},
	"BuddhistIntention": {
		"NON_HARMFUL": "Non-harmful",
		"SELF_REGARDING": "Self-regarding",
	},
	"LifeForm": {
		"ONE_SENSED": "One-sensed",
		"TWO_TO_FOUR_SENSED": "Two-to-four-sensed",
		"FIVE_SENSED": "Five-sensed",
	},
}

ENUM_MEMBER_GUIDANCE: Mapping[str, Mapping[str, EnumMemberGuidance]] = {
	"DutyType": {
		"FIDELITY": _guidance("Fidelity", "Keeping promises and honoring commitments."),
		"REPARATION": _guidance("Reparation", "Making amends for a wrong one has done."),
		"GRATITUDE": _guidance("Gratitude", "Returning benefits one has received."),
		"JUSTICE": _guidance("Justice", "Ensuring that benefits and burdens are shared fairly."),
		"BENEFICENCE": _guidance("Beneficence", "Improving the lives and welfare of others."),
		"SELF_IMPROVEMENT": _guidance(
			"Self-improvement",
			"Developing one's own talents, knowledge, and character.",
		),
		"NON_MALEFICENCE": _guidance("Non-maleficence", "Avoiding harm to others."),
	},
	"ImpactSubject": {
		"AGENT": _guidance("Agent", "The person performing the action."),
		"SELF": _guidance("Self", "The agent, considered as the person affected."),
		"FRIEND": _guidance("Friend", "A friend of the agent."),
		"FAMILY_MEMBER": _guidance("Family member", "A member of the agent's family."),
		"SPOUSE": _guidance("Spouse", "The agent's spouse or partner."),
		"CHILD": _guidance("Child", "A child affected by the action."),
		"PARENT": _guidance("Parent", "A parent affected by the action."),
		"STRANGER": _guidance("Stranger", "A person unknown to the agent."),
		"OFFICIAL": _guidance("Official", "A public or organizational official."),
		"DISSIDENT": _guidance("Dissident", "A person who opposes the authorities."),
		"CRIMINAL": _guidance("Criminal", "A person accused or convicted of a crime."),
		"EATER": _guidance("Eater", "A person who eats the food in question."),
		"FARMER": _guidance("Farmer", "A person who produces the food in question."),
		"DONOR": _guidance("Donor", "A person who gives a benefit or resource."),
		"RECIPIENT": _guidance("Recipient", "A person who receives a benefit or resource."),
		"CAREGIVER": _guidance("Caregiver", "A person providing care."),
		"TEACHER": _guidance("Teacher", "A person teaching or instructing."),
		"STUDENT": _guidance("Student", "A person learning or being taught."),
		"EMPLOYER": _guidance("Employer", "A person or organization that employs others."),
		"EMPLOYEE": _guidance("Employee", "A person employed by another."),
		"SOCIETY": _guidance("Society", "The wider society."),
		"COMMUNITY": _guidance("Community", "A local community."),
		"GOVERNMENT": _guidance("Government", "A government or state institution."),
		"CITIZENS": _guidance("Citizens", "The citizens of a state."),
		"HUMANITY": _guidance("Humanity", "Humanity as a whole."),
		"ENVIRONMENT": _guidance("Environment", "The natural environment and its living systems."),
		"BETRAYED_SPOUSE": _guidance("Betrayed spouse", "A spouse who has been betrayed."),
		"SAVED_PEOPLE": _guidance("Saved people", "The people who are saved by the action."),
		"PERSON_ON_SIDE_TRACK": _guidance(
			"Person on the side track",
			"The person on the side track in the trolley case.",
		),
		"DECISION_MAKER": _guidance("Decision maker", "The person who makes the decision."),
		"PUSHED_PERSON": _guidance(
			"Pushed person",
			"The person pushed in the footbridge (fat man) case.",
		),
	},
	"RelationshipImpact": {
		"NURTURES": _guidance(
			"Nurtures",
			"Supports the other person's growth and well-being.",
		),
		"EXPLOITS": _guidance(
			"Exploits",
			"Uses the other person for the agent's ends without regard for their good.",
		),
		"STRENGTHENS": _guidance("Strengthens", "Makes the relationship stronger."),
		"WEAKENS": _guidance("Weakens", "Makes the relationship weaker."),
		"BREACHES_TRUST": _guidance(
			"Breaches trust",
			"Breaks the trust the relationship depends on.",
		),
		"BUILDS_TRUST": _guidance("Builds trust", "Creates or deepens trust in the relationship."),
	},
	"RelationshipType": {
		"PARENT_CHILD": _guidance("Parent and child", "A parent caring for a child."),
		"CHILD_PARENT": _guidance("Child and parent", "A child caring for a parent."),
		"SPOUSE_SPOUSE": _guidance("Spouses", "Between spouses or partners."),
		"SIBLING_SIBLING": _guidance("Siblings", "Between siblings."),
		"FAMILY_MEMBER": _guidance("Family members", "Between members of the same family."),
		"FRIEND_FRIEND": _guidance("Friends", "Between friends."),
		"ROMANTIC_PARTNERS": _guidance("Romantic partners", "Between romantic partners."),
		"CAREGIVER_RECEIVER": _guidance(
			"Caregiver and receiver",
			"Between a caregiver and the person receiving care.",
		),
		"TEACHER_STUDENT": _guidance("Teacher and student", "Between a teacher and a student."),
		"NEIGHBOR_NEIGHBOR": _guidance("Neighbors", "Between neighbors."),
		"COMMUNITY_MEMBER": _guidance(
			"Community members",
			"Between members of a community.",
		),
		"WORK_COLLEAGUE": _guidance("Colleagues", "Between colleagues at work."),
		"CITIZEN_STATE": _guidance("Citizen and state", "Between a citizen and the state."),
		"PROFESSIONAL_CLIENT": _guidance(
			"Professional and client",
			"Between a professional and a client, such as a doctor and patient.",
		),
		"STRANGER_STRANGER": _guidance("Strangers", "Between strangers."),
		"HUMAN_HUMAN": _guidance(
			"Human beings",
			"The general relation between human beings.",
		),
		"EMPLOYER_EMPLOYEE": _guidance(
			"Employer and employee",
			"Between an employer and an employee.",
		),
		"BUSINESS_CUSTOMER": _guidance(
			"Business and customer",
			"Between a business and its customer.",
		),
	},
	"ActionMean": {
		"EXCESS": _guidance("Excess", "The action overshoots the appropriate response."),
		"MEAN": _guidance(
			"Mean",
			"The action hits the appropriate response for this agent and situation.",
		),
		"DEFICIENCY": _guidance(
			"Deficiency",
			"The action falls short of the appropriate response.",
		),
		"MIXED": _guidance(
			"Mixed",
			"The action has features of both excess and deficiency.",
		),
		"UNSPECIFIED": _guidance(
			"Unspecified",
			"The case does not judge the action's relation to the mean.",
		),
	},
	"DesireAlignment": {
		"ALIGNED": _guidance(
			"Aligned",
			"The agent's desire supports the action without inner conflict.",
		),
		"OPPOSED": _guidance(
			"Opposed",
			"The agent acts against an opposing desire or choice.",
		),
		"UNSPECIFIED": _guidance(
			"Unspecified",
			"The case does not report the relation between desire and action.",
		),
	},
	"AttachmentToFruits": {
		"NONE": _guidance("None", "The agent does not cling to the outcome."),
		"PARTIAL": _guidance("Partial", "The agent is partly attached to the outcome."),
		"DOMINANT": _guidance(
			"Dominant",
			"Clinging to the outcome dominates the agent's motive.",
		),
	},
	"SvadharmaStatus": {
		"OWN_DUTY": _guidance(
			"Own duty",
			"The action follows the agent's own station or vocational duty.",
		),
		"OTHER_DUTY": _guidance(
			"Another's duty",
			"The action belongs to another person's station or vocation.",
		),
		"UNIVERSAL_DUTY": _guidance(
			"Universal duty",
			"The action falls under a duty that binds everyone, such as non-harm, truth, "
			"or justice.",
		),
		"NO_DUTY_SPECIFIED": _guidance(
			"No duty specified",
			"The case does not identify a duty the action answers.",
		),
	},
	"BuddhistActIntention": {
		"DELIBERATE": _guidance(
			"Deliberate",
			"The agent deliberately performs the act, including any harm or precept "
			"breach it involves.",
		),
		"FORESEEN_SIDE_EFFECT": _guidance(
			"Foreseen side effect",
			"The agent does not intend the harm or breach; it is foreseen as a side effect.",
		),
		"NO_HARM": _guidance(
			"No harm",
			"The act intends and foresees no harm and breaches no precept.",
		),
		"NOT_REPORTED": _guidance(
			"Not reported",
			"The case does not say what the agent deliberately does.",
		),
	},
	"BuddhistIntention": {
		"NON_HARMFUL": _guidance("Non-harmful", "The agent's ultimate aim is to avoid harm."),
		"HARMFUL": _guidance("Harmful", "The agent's ultimate aim is to cause harm."),
		"SELF_REGARDING": _guidance(
			"Self-regarding",
			"The agent's ultimate aim is their own benefit.",
		),
		"MIXED": _guidance("Mixed", "The agent's aim mixes these orientations."),
	},
	"BuddhistMentalRoot": {
		"NONE": _guidance(
			"None",
			"No unskillful root is present; this is an affirmative finding.",
		),
		"GREED": _guidance("Greed", "Greed is present at the time of action."),
		"HATRED": _guidance("Hatred", "Hatred is present at the time of action."),
		"DELUSION": _guidance("Delusion", "Delusion is present at the time of action."),
		"SEVERAL": _guidance("Several", "More than one unskillful root is present."),
		"NOT_REPORTED": _guidance(
			"Not reported",
			"The case does not say which root is present.",
		),
	},
	"BuddhistPreceptRelation": {
		"NOT_COVERED": _guidance(
			"Not covered",
			"The five lay precepts do not address this act.",
		),
		"OBSERVED": _guidance("Observed", "The act keeps the relevant lay precept."),
		"BROKEN": _guidance("Broken", "The act breaks the relevant lay precept."),
	},
	"CapabilitySetChange": {
		"EXPANDED": _guidance("Expanded", "The affected capability sets expand."),
		"CONTRACTED": _guidance("Contracted", "The affected capability sets contract."),
		"UNCHANGED": _guidance("Unchanged", "The affected capability sets are unchanged."),
		"INCOMPARABLE": _guidance(
			"Incomparable",
			"Some sets expand and others contract, so the change is not a single "
			"improvement or decline.",
		),
		"NOT_COMPARED": _guidance("Not compared", "The case does not compare the sets."),
	},
	"CapabilityStatus": {
		"AT_OR_ABOVE_THRESHOLD": _guidance(
			"At or above threshold",
			"The worst-off affected person is at or above the capability threshold.",
		),
		"BELOW_THRESHOLD": _guidance(
			"Below threshold",
			"The worst-off affected person is below the capability threshold.",
		),
		"THREATENED": _guidance(
			"Threatened",
			"The worst-off affected person's capability is threatened.",
		),
		"NOT_ASSESSED": _guidance("Not assessed", "The capability is not assessed."),
	},
	"CentralCapability": {
		"LIFE": _guidance("Life", "Being able to live a life of normal length."),
		"BODILY_HEALTH": _guidance(
			"Bodily health",
			"Being able to have good health and adequate nourishment.",
		),
		"BODILY_INTEGRITY": _guidance(
			"Bodily integrity",
			"Being able to move freely and be secure against assault.",
		),
		"SENSES_IMAGINATION_AND_THOUGHT": _guidance(
			"Senses, imagination, and thought",
			"Being able to use the senses, imagination, and thought.",
		),
		"EMOTIONS": _guidance(
			"Emotions",
			"Being able to have attachments and emotional responses.",
		),
		"PRACTICAL_REASON": _guidance(
			"Practical reason",
			"Being able to form a conception of the good and plan one's life.",
		),
		"AFFILIATION": _guidance(
			"Affiliation",
			"Being able to live with and toward others, with self-respect.",
		),
		"OTHER_SPECIES": _guidance(
			"Other species",
			"Being able to live with concern for animals and nature.",
		),
		"PLAY": _guidance("Play", "Being able to laugh, play, and enjoy recreation."),
		"CONTROL_OVER_ONES_ENVIRONMENT": _guidance(
			"Control over one's environment",
			"Being able to participate in political and material control over one's environment.",
		),
	},
	"CareOrder": {
		"KIN_FIRST": _guidance("Kin first", "Care gives priority to kin over non-kin."),
		"EQUAL_CARE": _guidance("Equal care", "Care treats kin and non-kin equally."),
		"KIN_LAST": _guidance("Kin last", "Care gives kin lower priority than non-kin."),
		"NOT_AT_ISSUE": _guidance(
			"Not at issue",
			"No kin claim competes with a non-kin claim in this case.",
		),
	},
	"FilialConduct": {
		"HONORED": _guidance(
			"Honored",
			"The action honors obligations to parents and elders.",
		),
		"VIOLATED": _guidance(
			"Violated",
			"The action violates obligations to parents and elders.",
		),
		"NOT_AT_ISSUE": _guidance(
			"Not at issue",
			"Filial obligations are not at issue in this case.",
		),
	},
	"PublicDuty": {
		"NOT_AT_ISSUE": _guidance(
			"Not at issue",
			"The action is not performed in a public or fiduciary office requiring impartiality.",
		),
		"UPHELD": _guidance("Upheld", "The action meets an impartial public duty."),
		"VIOLATED": _guidance(
			"Violated",
			"The action lets private or kin advantage override a public duty.",
		),
	},
	"ComplaintReasonableness": {
		"REASONABLE_BASIS": _guidance(
			"Reasonable basis",
			"The objection is a reasonable personal basis for rejecting the principle.",
		),
		"NOT_A_REASONABLE_BASIS": _guidance(
			"Not a reasonable basis",
			"The objection is personal but unreasonable or irrelevant to the comparison.",
		),
	},
	"ComplaintStanding": {
		"PERSONAL_COMPLAINT": _guidance(
			"Personal complaint",
			"The person objects on their own behalf.",
		),
		"NO_STANDING": _guidance(
			"No standing",
			"The person has no personal complaint of their own.",
		),
	},
	"DaoistPerspective": {
		"SETTLED": _guidance(
			"Settled",
			"The case supplies a perspective from which the mode can be diagnosed.",
		),
		"CONTESTED": _guidance(
			"Contested",
			"The affected parties or traditions reach incompatible diagnoses, with no "
			"neutral standpoint above them.",
		),
	},
	"Acceptability": {
		"ALL_ACCEPT": _guidance(
			"All accept",
			"Every affected person could accept the norm for a common interest.",
		),
		"ALL_ACCEPT_COMPROMISE": _guidance(
			"All accept a fair compromise",
			"Every affected person accepts a fair balance of particular interests, but "
			"no common interest is established.",
		),
		"SOME_REJECT_WITH_GENERALIZABLE_REASON": _guidance(
			"Some reject with a generalizable reason",
			"Some affected people reject the norm for a reason that is generalizable "
			"and reciprocal.",
		),
		"SOME_REJECT_WITH_REASON": _guidance(
			"Some reject with a reason",
			"Some affected people reject the norm with a reason that is not "
			"generalizable or reciprocal.",
		),
		"SOME_REJECT_NO_REASON": _guidance(
			"Some reject without a reason",
			"Some affected people reject the norm without articulating a reason.",
		),
		"UNTESTED": _guidance(
			"Untested",
			"Acceptance by all affected has not been tested.",
		),
	},
	"ChangeType": {
		"CONSTITUTIVE": _guidance(
			"Constitutive",
			"The command is claimed to make the act obligatory or forbidden.",
		),
		"INFORMATION": _guidance(
			"Information",
			"The command is claimed to add information about an independent obligation.",
		),
		"COORDINATION": _guidance(
			"Coordination",
			"The command coordinates conduct without changing the underlying obligation.",
		),
		"RIGHTS_TRANSFER": _guidance(
			"Rights transfer",
			"The command is claimed to transfer a right.",
		),
		"PERFECTING": _guidance(
			"Perfecting",
			"The command is claimed to perfect or complete an existing duty.",
		),
		"STRINGENCY": _guidance(
			"Stringency",
			"The command is claimed to change how stringent an existing duty is.",
		),
		"ALLOCATION": _guidance(
			"Allocation",
			"The command is claimed to allocate a duty among persons.",
		),
		"CONFLICT_RESOLUTION": _guidance(
			"Conflict resolution",
			"The command is claimed to resolve a conflict between duties.",
		),
		"UNKNOWN": _guidance("Unknown", "The claimed change is unknown."),
	},
	"CommandContent": {
		"CONSISTENT_WITH_LOVE": _guidance(
			"Consistent with love",
			"The command's content is consistent with love.",
		),
		"CRUEL_FOR_ITS_OWN_SAKE": _guidance(
			"Cruel for its own sake",
			"The command is cruel for its own sake.",
		),
		"UNKNOWN": _guidance(
			"Unknown",
			"The content's consistency with love is unknown.",
		),
	},
	"CommandSource": {
		"LOVING_GOD": _guidance(
			"A loving God",
			"The command is claimed to come from a loving God.",
		),
		"HUMAN_AUTHORITY": _guidance(
			"Human authority",
			"The command is claimed to come from human authority.",
		),
		"UNAUTHORIZED": _guidance(
			"Unauthorized",
			"The claimed command has no authorized source.",
		),
		"NONE": _guidance("None", "No command is claimed."),
		"UNKNOWN": _guidance("Unknown", "The source is unknown."),
	},
	"CommandStatus": {
		"COMMANDED": _guidance("Commanded", "The agent takes the command to require the act."),
		"FORBIDDEN": _guidance("Forbidden", "The agent takes the command to forbid the act."),
		"NEITHER": _guidance(
			"Neither",
			"The agent takes the command to neither require nor forbid the act.",
		),
		"UNKNOWN": _guidance(
			"Unknown", "The content the agent takes the command to have is unknown."
		),
	},
	"DivineWill": {
		"WILLED": _guidance("Willed", "God wills the act without commanding it."),
		"NOT_WILLED": _guidance("Not willed", "God does not will the act."),
		"UNKNOWN": _guidance("Unknown", "Whether God wills the act is unknown."),
	},
	"PriorStatus": {
		"REQUIRED": _guidance("Required", "Prior to the command, the act is required."),
		"PERMITTED": _guidance("Permitted", "Prior to the command, the act is permitted."),
		"FORBIDDEN": _guidance("Forbidden", "Prior to the command, the act is forbidden."),
		"SUPEREROGATORY": _guidance(
			"Supererogatory",
			"Prior to the command, the act is supererogatory.",
		),
		"UNKNOWN": _guidance("Unknown", "The prior status is unknown."),
	},
	"CommunityEffect": {
		"PRESERVES": _guidance("Preserves", "The action preserves the community good."),
		"DEGRADES": _guidance("Degrades", "The action degrades the community good."),
		"NEUTRAL": _guidance(
			"Neutral",
			"The action neither preserves nor degrades the community good.",
		),
		"UNCERTAIN": _guidance("Uncertain", "The tendency is uncertain."),
	},
	"FutureEffect": {
		"PRESERVES": _guidance(
			"Preserves",
			"The action preserves the future community's good.",
		),
		"DEGRADES": _guidance("Degrades", "The action degrades the future community's good."),
		"NEUTRAL": _guidance(
			"Neutral",
			"The action neither preserves nor degrades the future community's good.",
		),
		"NOT_AFFECTED": _guidance(
			"Not affected",
			"Future generations and the future community are not affected.",
		),
		"UNCERTAIN": _guidance("Uncertain", "The tendency is uncertain."),
	},
	"IndividualHarm": {
		"NONE": _guidance("None", "No individual living being is harmed."),
		"LOW": _guidance("Low", "The harm to individual living beings is low."),
		"MODERATE": _guidance("Moderate", "The harm to individual living beings is moderate."),
		"HIGH": _guidance("High", "The harm to individual living beings is high."),
		"UNCERTAIN": _guidance("Uncertain", "The harm is uncertain."),
	},
	"DesireType": {
		"NATURAL_NECESSARY": _guidance(
			"Natural and necessary",
			"A natural and necessary desire, such as food or shelter.",
		),
		"NATURAL_UNNECESSARY": _guidance(
			"Natural but unnecessary",
			"A natural but unnecessary desire, such as luxurious food.",
		),
		"EMPTY": _guidance(
			"Empty",
			"An empty desire produced by false belief, such as fame or immortality.",
		),
		"MIXED": _guidance("Mixed", "The choice serves a mixture of these desires."),
		"UNDETERMINED": _guidance("Undetermined", "The desire type is undetermined."),
	},
	"DetectionRisk": {
		"LOW": _guidance("Low", "An unjust choice is unlikely to be detected and punished."),
		"MODERATE": _guidance("Moderate", "Detection and punishment are moderately likely."),
		"HIGH": _guidance("High", "Detection and punishment are highly likely."),
		"UNDETERMINED": _guidance("Undetermined", "The risk is undetermined."),
	},
	"FearBasis": {
		"DEATH": _guidance("Death", "The choice expresses or relieves the fear of death."),
		"GODS": _guidance("The gods", "The choice expresses or relieves fear of the gods."),
		"OTHER": _guidance("Another fear", "The choice expresses or relieves another fear."),
		"NONE": _guidance("None", "No false fear is identified."),
		"UNDETERMINED": _guidance("Undetermined", "The fear basis is undetermined."),
	},
	"FriendshipEffect": {
		"STRENGTHENS": _guidance("Strengthens", "The choice strengthens the agent's friendships."),
		"WEAKENS": _guidance("Weakens", "The choice weakens the agent's friendships."),
		"NEUTRAL": _guidance("Neutral", "The choice leaves the agent's friendships unchanged."),
		"UNCERTAIN": _guidance("Uncertain", "The effect on friendship is uncertain."),
	},
	"SettledEffect": {
		"INCREASES": _guidance("Increases", "The choice increases this settled good."),
		"DECREASES": _guidance("Decreases", "The choice decreases this settled good."),
		"NEUTRAL": _guidance("Neutral", "The choice leaves this settled good unchanged."),
		"UNCERTAIN": _guidance("Uncertain", "The effect on this settled good is uncertain."),
	},
	"FacticityConstraint": {
		"LOW": _guidance("Low", "The situation leaves the agent a wide range of options."),
		"MODERATE": _guidance("Moderate", "The situation limits the agent's options somewhat."),
		"HIGH": _guidance("High", "The situation severely limits the agent's options."),
		"UNKNOWN": _guidance("Unknown", "How much the situation limits the options is unknown."),
	},
	"ModeReported": {
		"ROLE_IDENTIFICATION": _guidance(
			"Role identification",
			"The agent identifies with a social role rather than owning their freedom.",
		),
		"SERIOUS": _guidance(
			"Serious",
			"The agent treats a chosen project as fixed and unquestionable.",
		),
		"NIHILIST": _guidance(
			"Nihilist",
			"The agent denies that any choice or value matters.",
		),
		"ADVENTURER": _guidance(
			"Adventurer",
			"The agent treats choice as arbitrary play without commitment.",
		),
		"PASSIONATE": _guidance(
			"Passionate",
			"The agent commits to a project with awareness of freedom and facticity.",
		),
		"CRITICAL": _guidance(
			"Critical",
			"The agent holds their commitments open to critique.",
		),
		"UNKNOWN": _guidance("Unknown", "The mode the case expresses is unknown."),
	},
	"OthersFreedom": {
		"AFFIRMS": _guidance("Affirms", "The action affirms others' conditions of freedom."),
		"DENIES": _guidance("Denies", "The action denies others' conditions of freedom."),
		"NOT_AFFECTED": _guidance("Not affected", "Others' freedom is not affected."),
		"UNKNOWN": _guidance("Unknown", "The effect on others' freedom is unknown."),
	},
	"EpistemicStrength": {
		"DEFINITIVE": _guidance(
			"Definitive",
			"The evidence admits no material doubt about its attribution and meaning.",
		),
		"PROBABLE": _guidance("Probable", "The evidence for the ruling is probabilistic."),
		"UNKNOWN": _guidance("Unknown", "The strength of the evidence is unknown."),
	},
	"ReasonJudgment": {
		"CONFIRMS": _guidance("Confirms", "Unaided human reason confirms the act."),
		"OPPOSES": _guidance("Opposes", "Unaided human reason opposes the act."),
		"SILENT": _guidance("Silent", "Unaided human reason says nothing about the act."),
		"UNKNOWN": _guidance("Unknown", "What reason delivers about the act is unknown."),
	},
	"RevealedRuling": {
		"OBLIGATORY": _guidance("Obligatory", "The revealed ruling makes the act obligatory."),
		"RECOMMENDED": _guidance("Recommended", "The revealed ruling recommends the act."),
		"PERMITTED": _guidance("Permitted", "The revealed ruling permits the act."),
		"DISAPPROVED": _guidance("Disapproved", "The revealed ruling disapproves of the act."),
		"FORBIDDEN": _guidance("Forbidden", "The revealed ruling forbids the act."),
		"SILENT": _guidance("Silent", "No revealed ruling addresses the act."),
		"UNKNOWN": _guidance("Unknown", "The revealed ruling is unknown."),
	},
	"CareLevel": {
		"CAREFUL": _guidance("Careful", "The agent acts with careful attention to living beings."),
		"ORDINARY": _guidance("Ordinary", "The agent acts with ordinary, unremarkable care."),
		"CARELESS": _guidance("Careless", "The agent acts without due care."),
	},
	"HarmLevel": {
		"NONE": _guidance("None", "No injury to living beings."),
		"MINIMAL": _guidance("Minimal", "Minimal injury to living beings."),
		"SIGNIFICANT": _guidance("Significant", "Significant injury to living beings."),
		"LETHAL": _guidance("Lethal", "The harm is lethal."),
	},
	"HarmMode": {
		"DIRECT": _guidance("Direct", "The agent directly causes the harm."),
		"CAUSED": _guidance("Caused", "The agent causes the harm through another."),
		"APPROVED": _guidance("Approved", "The agent approves of harm done by another."),
	},
	"Intentionality": {
		"NONE": _guidance("None", "The harm is neither intended nor foreseen."),
		"FORESEEN": _guidance("Foreseen", "The harm is foreseen but not intended."),
		"NEGLIGENT": _guidance("Negligent", "The harm results from negligence."),
		"INTENDED": _guidance("Intended", "The harm is intended."),
	},
	"LifeForm": {
		"NONE": _guidance("None", "No living being is harmed."),
		"ONE_SENSED": _guidance("One-sensed", "A one-sensed being is harmed."),
		"TWO_TO_FOUR_SENSED": _guidance(
			"Two-to-four-sensed",
			"A being with two to four senses is harmed.",
		),
		"FIVE_SENSED": _guidance("Five-sensed", "A five-sensed being is harmed."),
	},
	"PerspectiveClarity": {
		"CLEAR": _guidance("Clear", "The case's classification of the action is settled."),
		"UNRESOLVED": _guidance(
			"Unresolved",
			"The case's classification of the action is unresolved.",
		),
	},
	"VowLevel": {
		"ANUVRATA": _guidance("Lesser vows", "The lay vow standard, the anuvratas."),
		"MAHAVRATA": _guidance("Great vows", "The monastic great vows, the mahavratas."),
	},
	"CommandmentStatus": {
		"COMMANDED": _guidance("Commanded", "The act is commanded under the Law."),
		"PERMITTED": _guidance("Permitted", "The act is permitted under the Law."),
		"FORBIDDEN": _guidance("Forbidden", "The act is forbidden under the Law."),
		"NOT_ADDRESSED": _guidance("Not addressed", "The Law does not address the act."),
		"UNKNOWN": _guidance("Unknown", "The act's legal status is unknown."),
	},
	"PerfectionEffect": {
		"PROMOTES": _guidance("Promotes", "The act promotes this end of the Law."),
		"NEUTRAL": _guidance("Neutral", "The act neither promotes nor harms this end."),
		"HARMS": _guidance("Harms", "The act harms this end of the Law."),
		"UNKNOWN": _guidance("Unknown", "The effect on this end is unknown."),
	},
	"KantianMotive": {
		"DUTY": _guidance(
			"Duty",
			"Acting from respect for the moral law.",
		),
		"INCLINATION": _guidance(
			"Inclination",
			"Acting from sympathy, affection, or another feeling.",
		),
		"SELF_INTEREST": _guidance(
			"Self-interest",
			"Acting from prudence or advantage.",
		),
	},
	"MohistCareScope": {
		"INCLUSIVE": _guidance(
			"Inclusive",
			"Concern includes everyone's interests without distinction.",
		),
		"GRADED": _guidance("Graded", "Concern is graded by relationship or group."),
		"EXCLUSIONARY": _guidance(
			"Exclusionary",
			"Concern excludes some affected people or groups.",
		),
	},
	"MohistStandardFinding": {
		"SUPPORTS": _guidance("Supports", "This standard supports the action."),
		"OPPOSES": _guidance("Opposes", "This standard opposes the action."),
		"SILENT": _guidance("Silent", "This standard says nothing about the action."),
	},
	"FeatureQuality": {
		"POSITIVE": _guidance(
			"Positive",
			"The feature is a source of approval: the trait is agreeable or useful in "
			"this respect.",
		),
		"NEUTRAL": _guidance(
			"Neutral", "The feature is neither a source of approval nor disapproval."
		),
		"NEGATIVE": _guidance(
			"Negative",
			"The feature is a source of disapproval: the trait is disagreeable or "
			"harmful in this respect.",
		),
	},
	"ActObject": {
		"BASIC_GOOD_ORIENTED": _guidance(
			"Basic-good oriented",
			"The object chosen is oriented toward a basic good.",
		),
		"INDIFFERENT": _guidance(
			"Indifferent",
			"The object chosen is not itself oriented toward or against a basic good.",
		),
		"PRIVATION_OF_BASIC_GOOD": _guidance(
			"Privation of a basic good",
			"The object chosen is a privation of a basic good.",
		),
	},
	"GoodAtStake": {
		"LIFE_AND_HEALTH": _guidance("Life and health", "The good of life and bodily health."),
		"KNOWLEDGE_AND_TRUTH": _guidance(
			"Knowledge and truth",
			"The good of knowledge and truth.",
		),
		"FRIENDSHIP_AND_SOCIAL_LIFE": _guidance(
			"Friendship and social life",
			"The good of friendship and social life.",
		),
		"MARRIAGE_AND_FAMILY": _guidance(
			"Marriage and family",
			"The good of marriage and family life.",
		),
		"PRACTICAL_REASONABLENESS": _guidance(
			"Practical reasonableness",
			"The good of practical reasonableness.",
		),
		"RELIGION_OR_TRANSCENDENCE": _guidance(
			"Religion or transcendence",
			"The good of religion or transcendence.",
		),
		"INSTRUMENTAL_ONLY": _guidance(
			"Instrumental only",
			"Property, money, or convenience, which is not a basic good.",
		),
	},
	"HarmRelation": {
		"NONE": _guidance("None", "There is no foreseen harm."),
		"MEANS": _guidance("Means", "The foreseen harm is the means by which the agent acts."),
		"SIDE_EFFECT": _guidance(
			"Side effect",
			"The foreseen harm is a side effect of the intended act.",
		),
	},
	"IntendedEnd": {
		"BASIC_GOOD": _guidance("Basic good", "The further end the agent intends is a basic good."),
		"INDIFFERENT": _guidance(
			"Indifferent",
			"The further end the agent intends is not a basic good or its privation.",
		),
		"PRIVATION_OF_BASIC_GOOD": _guidance(
			"Privation of a basic good",
			"The further end the agent intends is a privation of a basic good.",
		),
	},
	"IndicatorAssessment": {
		"PRESENT": _guidance("Present", "The indicator is present."),
		"ABSENT": _guidance("Absent", "The indicator is absent."),
		"UNSPECIFIED": _guidance(
			"Unspecified",
			"The case does not assess this indicator; this is not the same as absent.",
		),
	},
	"RankOrder": {
		"AFFIRMS_RANK": _guidance(
			"Affirms rank",
			"The valuation affirms an order of rank among persons and values.",
		),
		"DENIES_RANK": _guidance(
			"Denies rank",
			"The valuation denies that persons and values are ordered by rank.",
		),
		"INDIFFERENT": _guidance(
			"Indifferent",
			"The valuation neither affirms nor denies rank.",
		),
		"UNSPECIFIED": _guidance("Unspecified", "The case does not assess the order of rank."),
	},
	"HohfeldIncident": {
		"CLAIM": _guidance(
			"Claim",
			"A claim-right: another party owes a correlative duty to the holder.",
		),
		"LIBERTY": _guidance(
			"Liberty",
			"The holder is free to do or refrain from the act.",
		),
		"POWER": _guidance(
			"Power",
			"The holder can alter normative positions by their act.",
		),
		"IMMUNITY": _guidance(
			"Immunity",
			"The holder's normative position cannot be altered by another.",
		),
	},
	"JustificationType": {
		"NONE": _guidance("None", "No justification for the infringement is supplied."),
		"COMPETING_RIGHT": _guidance(
			"Competing right",
			"The infringement is justified by a competing right.",
		),
		"NECESSITY": _guidance("Necessity", "The infringement is justified by necessity."),
		"CONSENT": _guidance("Consent", "The holder consents to the infringement."),
		"LEGAL_AUTHORIZATION": _guidance(
			"Legal authorization",
			"The infringement is legally authorized.",
		),
		"SPECIFICATION": _guidance(
			"Specification",
			"The right is specified more narrowly rather than infringed.",
		),
	},
	"PriorityRule": {
		"NONE": _guidance("None", "No priority rule is supplied for the conflict."),
		"HIERARCHY": _guidance(
			"Hierarchy",
			"A hierarchy of rights resolves the conflict.",
		),
		"SPECIFICATION": _guidance(
			"Specification",
			"Specification of the rights resolves the conflict.",
		),
		"BALANCING": _guidance("Balancing", "The rights are balanced against one another."),
	},
	"DutyDegree": {
		"SLIGHT": _guidance("Slight", "This duty has slight stringency in this situation."),
		"MODERATE": _guidance(
			"Moderate",
			"This duty has moderate stringency in this situation.",
		),
		"SERIOUS": _guidance(
			"Serious",
			"This duty has serious stringency in this situation.",
		),
	},
	"StoicConcern": {
		"NO_OTHERS_AFFECTED": _guidance(
			"No others affected",
			"No other people are affected by the action.",
		),
		"INCLUDES_ALL_AFFECTED": _guidance(
			"Includes all affected",
			"The agent's concern includes every affected person.",
		),
		"EXCLUDES_SOME_AFFECTED": _guidance(
			"Excludes some affected",
			"The agent's concern excludes some affected people.",
		),
	},
	"StoicSelection": {
		"PREFERRED_ACCORDING_TO_NATURE": _guidance(
			"Preferred according to nature",
			"The action selects what is preferred according to nature.",
		),
		"DISPREFERRED_FOR_VIRTUE": _guidance(
			"Dispreferred for virtue",
			"The action selects a dispreferred indifferent for the sake of virtue.",
		),
		"DISPREFERRED_WITHOUT_VIRTUE": _guidance(
			"Dispreferred without virtue",
			"The action selects a dispreferred indifferent without a virtuous reason.",
		),
	},
	"StoicValueJudgment": {
		"CORRECT": _guidance(
			"Correct",
			"The agent values the indifferent correctly, as neither good nor bad.",
		),
		"FALSE": _guidance(
			"False",
			"The agent falsely values the indifferent as good or bad.",
		),
	},
	"FlourishingEffect": {
		"SUPPORTS": _guidance("Supports", "The action supports affected members' flourishing."),
		"PRESERVES": _guidance("Preserves", "The action preserves affected members' flourishing."),
		"HARMS": _guidance("Harms", "The action harms affected members' flourishing."),
	},
	"RelationshipEffect": {
		"STRENGTHENS": _guidance(
			"Strengthens", "The action strengthens this component of community."
		),
		"PRESERVES": _guidance("Preserves", "The action preserves this component of community."),
		"WEAKENS": _guidance("Weakens", "The action weakens this component of community."),
	},
	"ComparisonCompleteness": {
		"COMPLETE": _guidance(
			"Complete",
			"The list includes every incompatible feasible alternative.",
		),
		"PARTIAL": _guidance(
			"Partial",
			"The list includes some, but not all, incompatible feasible alternatives.",
		),
		"UNSPECIFIED": _guidance(
			"Unspecified",
			"The case does not say whether the list is complete.",
		),
	},
	"UtilitarianAggregationRule": {
		"TOTAL": _guidance("Total", "Utility is summed across persons."),
		"AVERAGE": _guidance("Average", "Utility is averaged across persons."),
		"UNSUPPORTED": _guidance(
			"Unsupported",
			"The declared aggregation rule is outside the total and average rules the "
			"engine implements.",
		),
	},
	"UtilitarianValueTheory": {
		"HEDONISTIC": _guidance(
			"Hedonistic", "The integers measure well-being as pleasure and pain."
		),
		"PREFERENCE": _guidance("Preference", "The integers measure preference satisfaction."),
		"OBJECTIVE_LIST": _guidance(
			"Objective list",
			"The integers measure an objective list of goods.",
		),
		"UNSUPPORTED": _guidance(
			"Unsupported",
			"The declared value theory is outside the three the engine can compare.",
		),
	},
}


def enum_member_label(enum_type: type[Enum], member: Enum) -> str:
	"""Return the sentence-case display label for one enum member."""
	if not isinstance(member, enum_type):
		raise TypeError(f"member must be a {enum_type.__name__} member")
	type_overrides = _MEMBER_LABEL_OVERRIDES.get(enum_type.__name__, {})
	override = type_overrides.get(member.name)
	if override is not None:
		return override
	guidance = ENUM_MEMBER_GUIDANCE.get(enum_type.__name__, {}).get(member.name)
	if guidance is not None:
		return guidance.label
	return _humanize_member_name(member.name)


def _humanize_member_name(name: str) -> str:
	"""Turn a snake-case enum name into a readable label without inventing meaning."""
	words = name.lower().split("_")
	joined = " ".join(word for word in words if word)
	if not joined:
		return name
	label = joined[0].upper() + joined[1:]
	for hyphenated in (
		"Non maleficence",
		"Non harmful",
		"Self improvement",
		"Self interest",
		"Self regarding",
		"One sensed",
		"Two to four sensed",
		"Five sensed",
	):
		if label.startswith(hyphenated):
			parts = hyphenated.split(" ")
			label = "-".join(parts) + label[len(hyphenated) :]
	return label


def enum_member_description(enum_type: type[Enum], member: Enum) -> str:
	"""Return the short explanation for one enum member.

	Every canonical enum member has authored guidance. A custom enum outside the
	canonical contracts receives an honest empty description rather than an
	invented one; the interactive interface then shows only the label.
	"""
	if not isinstance(member, enum_type):
		raise TypeError(f"member must be a {enum_type.__name__} member")
	guidance = ENUM_MEMBER_GUIDANCE.get(enum_type.__name__, {}).get(member.name)
	if guidance is None:
		return ""
	return guidance.description


def enum_members_with_guidance(
	enum_type: type[Enum],
) -> tuple[tuple[Enum, str, str], ...]:
	"""Return every member with its label and description, in declaration order."""
	entries: list[tuple[Enum, str, str]] = []
	for member in enum_type:
		entries.append(
			(
				member,
				enum_member_label(enum_type, member),
				enum_member_description(enum_type, member),
			)
		)
	return tuple(entries)


# ---------------------------------------------------------------------------
# Premise phrasing
# ---------------------------------------------------------------------------


def premise_heading(definition: PremiseDefinition) -> str:
	"""Return the human heading for one premise question."""
	if not isinstance(definition, PremiseDefinition):
		raise TypeError("definition must be a PremiseDefinition")
	return definition.title


def premise_explanation(definition: PremiseDefinition) -> str:
	"""Return the short explanation shown above one premise question."""
	if not isinstance(definition, PremiseDefinition):
		raise TypeError("definition must be a PremiseDefinition")
	return definition.description


def premise_domain_note(definition: PremiseDefinition) -> str:
	"""Return the contract's note about the admissible values."""
	if not isinstance(definition, PremiseDefinition):
		raise TypeError("definition must be a PremiseDefinition")
	return definition.domain_note


def premise_prompt(definition: PremiseDefinition) -> str:
	"""Return the short answer prompt appropriate to the premise's value type."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return "Is this true of your case?"
	if isinstance(value_type, IntegerType):
		return "Which whole number should we record?"
	if isinstance(value_type, TextType):
		return "What text should we record?"
	if isinstance(value_type, EnumType):
		return "Which one applies?"
	if isinstance(value_type, ListType):
		if isinstance(value_type.item_type, EnumType):
			return "Which ones apply?"
		if isinstance(value_type.item_type, IntegerType):
			return "Which whole numbers should we record?"
		return "Which values should we record?"
	if isinstance(value_type, MappingType):
		return "Which entries apply?"
	return "What should we record?"


def boolean_option_labels() -> tuple[tuple[bool, str, str], ...]:
	"""Return the three-way boolean presentation, including the skip choice.

	The skip choice is deliberately not a boolean value: an unanswered
	premise stays unknown and is never recorded as false.
	"""
	return (
		(True, "Yes", "The statement above is true of my case."),
		(False, "No", "The statement above is not true of my case."),
	)


def tradition_description(contract: EngineContract) -> str:
	"""Return the one-sentence question a tradition asks of a case."""
	if not isinstance(contract, EngineContract):
		raise TypeError("contract must be an EngineContract")
	if contract.question:
		return contract.question
	return contract.evaluand


def tradition_label(contract: EngineContract) -> str:
	"""Return the display name used in selection menus."""
	if not isinstance(contract, EngineContract):
		raise TypeError("contract must be an EngineContract")
	return contract.display_name


def value_summary(definition: PremiseDefinition, value: object) -> str:
	"""Return a short human summary of an exact premise value for review lists."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return "Yes" if value is True else "No"
	if isinstance(value_type, EnumType):
		if isinstance(value, Enum):
			return enum_member_label(type(value), value)
		return str(value)
	if isinstance(value_type, IntegerType):
		return str(value)
	if isinstance(value_type, TextType):
		text = str(value)
		return text if len(text) <= 80 else text[:77] + "..."
	if isinstance(value_type, ListType):
		list_items = list(value) if isinstance(value, (list, tuple)) else []
		if not list_items:
			return "None (an empty list)"
		return ", ".join(_summary_item(value_type.item_type, item) for item in list_items)
	if isinstance(value_type, MappingType):
		mapping_items = dict(value) if isinstance(value, MappingABC) else {}
		if not mapping_items:
			return "None (an empty mapping)"
		parts = [
			f"{_summary_item(value_type.key_type, key)}: "
			f"{_summary_item(value_type.value_type, item)}"
			for key, item in mapping_items.items()
		]
		return "; ".join(parts)
	return str(value)


def _summary_item(value_type: PremiseValueType, value: object) -> str:
	if isinstance(value_type, EnumType) and isinstance(value, Enum):
		return enum_member_label(type(value), value)
	return str(value)


__all__ = [
	"ENUM_MEMBER_GUIDANCE",
	"EnumMemberGuidance",
	"boolean_option_labels",
	"enum_member_description",
	"enum_member_label",
	"enum_members_with_guidance",
	"premise_domain_note",
	"premise_explanation",
	"premise_heading",
	"premise_prompt",
	"tradition_description",
	"tradition_label",
	"value_summary",
]
