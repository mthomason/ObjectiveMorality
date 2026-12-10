#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The ethical traditions. Each module is one tradition's engine.

The canonical 0.8 registry uses one implementation per tradition. The published
first-pass engine names remain as aliases to the canonical classes; they are
not second rules.
"""

from .aristotelian import AristotelianEngine, CorrectedAristotelianEngine
from .bhagavad_gita import BhagavadGitaEngine
from .buddhist import BuddhistEngine
from .capabilities import CapabilitiesEngine
from .confucian import ConfucianEngine
from .contractualist import ContractualistEngine
from .daoist import DaoistEngine
from .discourse_ethics import DiscourseEthicsEngine
from .divine_command import DivineCommandEngine
from .environmental_ethics import EnvironmentalEngine
from .epicurean import EpicureanEngine
from .ethics_of_care import EthicsOfCareEngine, EthicsOfCareEngineBasic
from .existentialist import ExistentialistEngine
from .islamic_ethics import AshariEngine
from .jain import JainEngine
from .jewish_ethics import MaimonideanEngine
from .kantian import CorrectedKantianEngine, KantianEngine
from .mohist import MohistEngine
from .moral_sentimentalism import MoralSentimentalismEngine
from .natural_law import NaturalLawEngine
from .nietzschean import NietzscheanDiagnosticEngine, NietzscheanEngine
from .pragmatist import PragmatistEngine
from .rawlsian import RawlsianEngine, RawlsianJusticeAsFairnessEngine
from .rights_based import RightsEngine
from .rossian import CorrectedRossianEngine, RossianEngine
from .stoic import StoicEngine
from .ubuntu import UbuntuEngine
from .utilitarian import UtilitarianEngine

__all__ = [
	"AshariEngine",
	"AristotelianEngine",
	"BhagavadGitaEngine",
	"BuddhistEngine",
	"CapabilitiesEngine",
	"ConfucianEngine",
	"ContractualistEngine",
	"CorrectedAristotelianEngine",
	"CorrectedKantianEngine",
	"CorrectedRossianEngine",
	"DaoistEngine",
	"DiscourseEthicsEngine",
	"DivineCommandEngine",
	"EnvironmentalEngine",
	"EpicureanEngine",
	"EthicsOfCareEngine",
	"EthicsOfCareEngineBasic",
	"ExistentialistEngine",
	"JainEngine",
	"KantianEngine",
	"MaimonideanEngine",
	"MohistEngine",
	"MoralSentimentalismEngine",
	"NaturalLawEngine",
	"NietzscheanDiagnosticEngine",
	"NietzscheanEngine",
	"PragmatistEngine",
	"RawlsianEngine",
	"RawlsianJusticeAsFairnessEngine",
	"RightsEngine",
	"RossianEngine",
	"StoicEngine",
	"UbuntuEngine",
	"UtilitarianEngine",
]
