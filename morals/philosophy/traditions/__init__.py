#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The canonical ethical traditions. Each module is one tradition's engine."""

from .aristotelian import AristotelianEngine
from .buddhist import BuddhistEngine
from .confucian import ConfucianEngine
from .contractualist import ContractualistEngine
from .ethics_of_care import EthicsOfCareEngine, EthicsOfCareEngineBasic
from .kantian import CorrectedKantianEngine, KantianEngine
from .mohist import MohistEngine
from .natural_law import NaturalLawEngine
from .nietzschean import NietzscheanEngine
from .rawlsian import RawlsianEngine, RawlsianJusticeAsFairnessEngine
from .rossian import RossianEngine
from .stoic import StoicEngine
from .ubuntu import UbuntuEngine
from .utilitarian import UtilitarianEngine

__all__ = [
	"AristotelianEngine",
	"BuddhistEngine",
	"ConfucianEngine",
	"ContractualistEngine",
	"CorrectedKantianEngine",
	"EthicsOfCareEngine",
	"EthicsOfCareEngineBasic",
	"KantianEngine",
	"MohistEngine",
	"NaturalLawEngine",
	"NietzscheanEngine",
	"RawlsianEngine",
	"RawlsianJusticeAsFairnessEngine",
	"RossianEngine",
	"StoicEngine",
	"UbuntuEngine",
	"UtilitarianEngine",
]
