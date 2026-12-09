#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The canonical ethical traditions. Each module is one tradition's engine."""

from .aristotelian import AristotelianEngine
from .buddhist import BuddhistEngine
from .contractualist import ContractualistEngine
from .ethics_of_care import EthicsOfCareEngine, EthicsOfCareEngineBasic
from .kantian import KantianEngine
from .nietzschean import NietzscheanEngine
from .rawlsian import RawlsianEngine
from .rossian import RossianEngine
from .utilitarian import UtilitarianEngine

__all__ = [
	"AristotelianEngine",
	"BuddhistEngine",
	"ContractualistEngine",
	"EthicsOfCareEngine",
	"EthicsOfCareEngineBasic",
	"KantianEngine",
	"NietzscheanEngine",
	"RawlsianEngine",
	"RossianEngine",
	"UtilitarianEngine",
]
