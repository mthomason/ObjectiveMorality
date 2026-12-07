#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run every engine against one context and record cross-engine tensions."""

from typing import Any, Optional

from .engine import EngineResult, MoralEngine
from .premises import AgentType, MoralContext
from .traditions import (
	AristotelianEngine,
	ContractualistEngine,
	EthicsOfCareEngine,
	KantianEngine,
	NietzscheanEngine,
	RawlsianEngine,
	RossianEngine,
	UtilitarianEngine,
)
from .values import AristotelianMoralValue, CareMoralValue, MoralValue, RossianMoralValue


class MoralEngineRunner:
	consistency_log: list[str]
	engines: dict[str, MoralEngine[Any, Any]] = {
		"Kantian": KantianEngine(),
		"Utilitarian": UtilitarianEngine(),
		"Aristotelian": AristotelianEngine(),
		"Contractualist": ContractualistEngine(),
		"Rossian": RossianEngine(),
		"Nietzschean": NietzscheanEngine(),
		"Ethics of Care": EthicsOfCareEngine(),
		"Rawlsian": RawlsianEngine(),
	}

	def __init__(self, engines: Optional[dict[str, MoralEngine[Any, Any]]] = None) -> None:
		self.engines = dict(engines) if engines is not None else dict(MoralEngineRunner.engines)
		self.consistency_log = []

	def register_engine(self, name: str, engine: MoralEngine[Any, Any]) -> None:
		"""Add a custom engine to this runner without changing the global default."""
		if name in self.engines:
			raise ValueError(f"Engine '{name}' is already registered")
		self.engines[name] = engine

	def run_engines(self, action: str, context: MoralContext) -> dict[str, EngineResult]:
		results: dict[str, EngineResult] = {}
		for name, engine in self.engines.items():
			moral_value = engine.evaluate(action, context)
			results[name] = {
				"value_obj": moral_value,  # Store the actual enum object
				"value_str": str(moral_value),
				"quality": moral_value.moral_quality(),
				"core": moral_value.to_core(),  # Store the MoralValue enum, not string
			}

		# Perform consistency checks after all engines have evaluated
		self._perform_consistency_checks(action, context, results)
		return results

	def _perform_consistency_checks(
		self, action: str, context: MoralContext, results: dict[str, EngineResult]
	) -> None:
		"""Check for logical inconsistencies between engine evaluations"""

		# Check 1: Kantian vs Contractualist (both deontological)
		kantian = results["Kantian"]["core"]
		contractualist = results["Contractualist"]["core"]
		if kantian != contractualist and abs(context.cooperative_outcome.societal_trust_change) < 5:
			self.consistency_log.append(
				f"Kantian-Contractualist divergence: {kantian.name} vs {contractualist.name} "
				f"for action '{action}' with low trust impact"
			)

		# Check 2: Utilitarian vs Rawlsian (consequentialist vs justice-focused)
		utilitarian = results["Utilitarian"]["core"]
		rawlsian = results["Rawlsian"]["core"]
		if utilitarian == MoralValue.GOOD and rawlsian == MoralValue.BAD:
			# Utility gained through unjust means
			self.consistency_log.append(
				f"Utilitarian-Rawlsian tension: Utility achieved through unjust distribution "
				f"in action '{action}' (net utility: {context.consequences.net_utility})"
			)

		# Check 3: Aristotle vs Care Ethics (virtue vs relationship focus)
		aristotelian = results["Aristotelian"]["value_obj"]
		care = results["Ethics of Care"]["value_obj"]
		if (
			aristotelian == AristotelianMoralValue.VIRTUOUS
			and care == CareMoralValue.UNCARING
			and context.agent.agent_type in [AgentType.FRIEND, AgentType.FAMILY_MEMBER]
		):
			self.consistency_log.append(
				f"Virtue-Care divergence: Virtuous action harms relationships "
				f"for action '{action}' involving close relations"
			)

		# Check 4: Rossian conflicting vs other clear verdicts
		rossian = results["Rossian"]["value_obj"]
		if (
			rossian == RossianMoralValue.CONFLICTING
			and sum(1 for r in results.values() if r["core"] != MoralValue.NEUTRAL) >= 5
		):
			# Most engines agree but Rossian sees conflict
			self.consistency_log.append(
				f"Rossian uncertainty: Clear consensus among other engines but "
				f"Rossian detects duty conflict for action '{action}'"
			)


__all__ = ["MoralEngineRunner"]
