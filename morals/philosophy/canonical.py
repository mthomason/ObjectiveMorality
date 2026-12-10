#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The canonical 0.8 engine registry: one implementation per tradition.

The classic eight-engine registry is retired as a separate default. Each
tradition appears once, with the corrected implementation where the 0.8
research replaced the first-pass rule. The engine order is the public profile
order and the order used by the CLI and generated inventories.
"""

from typing import Any

from .contracts import ETHICS_OF_CARE_CONTRACT, EngineContract
from .engine import MoralEngine
from .registry import EngineRegistration
from .traditions.aristotelian import (
	CORRECTED_ARISTOTELIAN_CONTRACT,
	CorrectedAristotelianEngine,
)
from .traditions.bhagavad_gita import BHAGAVAD_GITA_CONTRACT, BhagavadGitaEngine
from .traditions.buddhist import BUDDHIST_CONTRACT, BuddhistEngine
from .traditions.capabilities import CAPABILITIES_CONTRACT, CapabilitiesEngine
from .traditions.confucian import CONFUCIAN_CONTRACT, ConfucianEngine
from .traditions.contractualist import CONTRACTUALIST_CONTRACT, ContractualistEngine
from .traditions.daoist import DAOIST_CONTRACT, DaoistEngine
from .traditions.discourse_ethics import DISCOURSE_ETHICS_CONTRACT, DiscourseEthicsEngine
from .traditions.divine_command import DIVINE_COMMAND_CONTRACT, DivineCommandEngine
from .traditions.environmental_ethics import ENVIRONMENTAL_CONTRACT, EnvironmentalEngine
from .traditions.epicurean import EPICUREAN_CONTRACT, EpicureanEngine
from .traditions.ethics_of_care import EthicsOfCareEngine
from .traditions.existentialist import EXISTENTIALIST_CONTRACT, ExistentialistEngine
from .traditions.islamic_ethics import ISLAMIC_ETHICS_CONTRACT, AshariEngine
from .traditions.jain import JAIN_CONTRACT, JainEngine
from .traditions.jewish_ethics import JEWISH_ETHICS_CONTRACT, MaimonideanEngine
from .traditions.kantian import CORRECTED_KANTIAN_CONTRACT, CorrectedKantianEngine
from .traditions.mohist import MOHIST_CONTRACT, MohistEngine
from .traditions.moral_sentimentalism import (
	MORAL_SENTIMENTALISM_CONTRACT,
	MoralSentimentalismEngine,
)
from .traditions.natural_law import NATURAL_LAW_CONTRACT, NaturalLawEngine
from .traditions.nietzschean import NIETZSCHEAN_DIAGNOSTIC_CONTRACT, NietzscheanDiagnosticEngine
from .traditions.pragmatist import PRAGMATIST_CONTRACT, PragmatistEngine
from .traditions.rawlsian import (
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	RawlsianJusticeAsFairnessEngine,
)
from .traditions.rights_based import RIGHTS_CONTRACT, RightsEngine
from .traditions.rossian import CORRECTED_ROSSIAN_CONTRACT, CorrectedRossianEngine
from .traditions.stoic import STOIC_CONTRACT, StoicEngine
from .traditions.ubuntu import UBUNTU_CONTRACT, UbuntuEngine
from .traditions.utilitarian import UTILITARIAN_CONTRACT, UtilitarianEngine


def _registration(
	contract: EngineContract,
	module: str,
	engine_type: type[MoralEngine[Any, Any]],
) -> EngineRegistration:
	"""Build one canonical registration with a stable implementation identity."""
	return EngineRegistration(
		contract,
		f"morals.philosophy.traditions.{module}:{engine_type.__name__}",
		engine_type,
	)


CANONICAL_ENGINE_REGISTRY: tuple[EngineRegistration, ...] = (
	_registration(CORRECTED_KANTIAN_CONTRACT, "kantian", CorrectedKantianEngine),
	_registration(UTILITARIAN_CONTRACT, "utilitarian", UtilitarianEngine),
	_registration(
		CORRECTED_ARISTOTELIAN_CONTRACT,
		"aristotelian",
		CorrectedAristotelianEngine,
	),
	_registration(CONTRACTUALIST_CONTRACT, "contractualist", ContractualistEngine),
	_registration(CORRECTED_ROSSIAN_CONTRACT, "rossian", CorrectedRossianEngine),
	_registration(
		NIETZSCHEAN_DIAGNOSTIC_CONTRACT,
		"nietzschean",
		NietzscheanDiagnosticEngine,
	),
	_registration(ETHICS_OF_CARE_CONTRACT, "ethics_of_care", EthicsOfCareEngine),
	_registration(
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
		"rawlsian",
		RawlsianJusticeAsFairnessEngine,
	),
	_registration(BUDDHIST_CONTRACT, "buddhist", BuddhistEngine),
	_registration(CONFUCIAN_CONTRACT, "confucian", ConfucianEngine),
	_registration(MOHIST_CONTRACT, "mohist", MohistEngine),
	_registration(NATURAL_LAW_CONTRACT, "natural_law", NaturalLawEngine),
	_registration(STOIC_CONTRACT, "stoic", StoicEngine),
	_registration(UBUNTU_CONTRACT, "ubuntu", UbuntuEngine),
	_registration(DIVINE_COMMAND_CONTRACT, "divine_command", DivineCommandEngine),
	_registration(EXISTENTIALIST_CONTRACT, "existentialist", ExistentialistEngine),
	_registration(ISLAMIC_ETHICS_CONTRACT, "islamic_ethics", AshariEngine),
	_registration(JEWISH_ETHICS_CONTRACT, "jewish_ethics", MaimonideanEngine),
	_registration(BHAGAVAD_GITA_CONTRACT, "bhagavad_gita", BhagavadGitaEngine),
	_registration(JAIN_CONTRACT, "jain", JainEngine),
	_registration(DAOIST_CONTRACT, "daoist", DaoistEngine),
	_registration(PRAGMATIST_CONTRACT, "pragmatist", PragmatistEngine),
	_registration(CAPABILITIES_CONTRACT, "capabilities", CapabilitiesEngine),
	_registration(RIGHTS_CONTRACT, "rights_based", RightsEngine),
	_registration(DISCOURSE_ETHICS_CONTRACT, "discourse_ethics", DiscourseEthicsEngine),
	_registration(
		MORAL_SENTIMENTALISM_CONTRACT,
		"moral_sentimentalism",
		MoralSentimentalismEngine,
	),
	_registration(ENVIRONMENTAL_CONTRACT, "environmental_ethics", EnvironmentalEngine),
	_registration(EPICUREAN_CONTRACT, "epicurean", EpicureanEngine),
)

CANONICAL_ENGINE_IDS: tuple[str, ...] = tuple(
	registration.contract.engine_id for registration in CANONICAL_ENGINE_REGISTRY
)
CANONICAL_DISPLAY_NAMES: tuple[str, ...] = tuple(
	registration.contract.display_name for registration in CANONICAL_ENGINE_REGISTRY
)


__all__ = [
	"CANONICAL_DISPLAY_NAMES",
	"CANONICAL_ENGINE_IDS",
	"CANONICAL_ENGINE_REGISTRY",
]
