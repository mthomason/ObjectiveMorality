# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Add a typed custom engine to one runner.

This illustrative engine is not the canonical Stoic tradition. It reuses the
shared net-utility definition, adds one custom boolean premise, and reads a
small frozen premise view. Registration changes one runner, not the package
registry.
"""

from dataclasses import dataclass
from enum import auto

from morals import (
	PREMISE_NET_UTILITY,
	BooleanType,
	EngineContract,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
	build_evaluation_report,
	parse_case_document,
	render_text,
)


class ControlMoralValue(PhilosophicalMoralValue):
	"""A small verdict type for the illustrative engine."""

	VIRTUOUS = auto()
	VICIOUS = auto()
	INDIFFERENT = auto()

	def to_core(self) -> MoralValue:
		if self is ControlMoralValue.VIRTUOUS:
			return MoralValue.GOOD
		if self is ControlMoralValue.VICIOUS:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self is ControlMoralValue.VIRTUOUS:
			return "Acts within the agent's control and supports flourishing"
		if self is ControlMoralValue.VICIOUS:
			return "Acts within the agent's control and harms flourishing"
		return "Outside the agent's control; morally indifferent"


CONTROL = PremiseDefinition(
	key="custom.stoic_control",
	title="Within the agent's control",
	description="Whether the relevant outcome depends on the agent's own choice.",
	semantics="True when the outcome is within the agent's control.",
	semantics_id="custom.stoic_control.v1",
	owner="stoic_control",
	value_type=BooleanType(),
	domain_note="A boolean.",
)


@dataclass(frozen=True)
class ControlPremises:
	"""The two leaves this engine reads, in contract binding order."""

	net_utility: int
	within_control: bool


CONTROL_CONTRACT = EngineContract(
	engine_id="stoic_control",
	display_name="Stoic Control",
	version="1",
	verdict_type=ControlMoralValue,
	premise_type=ControlPremises,
	bindings=(
		PremiseBinding(
			PREMISE_NET_UTILITY,
			"net_utility",
			"The action's total net utility as the case author assesses it.",
		),
		PremiseBinding(
			CONTROL,
			"within_control",
			"Whether the outcome depends on the agent's own choice.",
		),
	),
)


class StoicControlEngine(MoralEngine[ControlPremises, ControlMoralValue]):
	"""A deliberately simple engine over its typed premise view."""

	contract = CONTROL_CONTRACT

	def evaluate_case(self, action: str, premises: ControlPremises) -> ControlMoralValue:
		if not premises.within_control:
			return ControlMoralValue.INDIFFERENT
		if premises.net_utility < 0:
			return ControlMoralValue.VICIOUS
		if premises.net_utility > 0:
			return ControlMoralValue.VIRTUOUS
		return ControlMoralValue.INDIFFERENT


DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "returned_wallet",
	"action": "Returned a lost wallet with the cash still inside.",
	"premises": {
		"consequences.net_utility": {"value": 3},
		"custom.stoic_control": {"value": True},
	},
}


def main() -> None:
	"""Register the engine on one runner, select it, and evaluate a case."""
	runner = MoralEngineRunner()
	runner.register_engine("Stoic Control", StoicControlEngine())
	runner.select(["stoic_control"])

	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)
	print(render_text(report, "summary"))

	engine = report.engines[0]
	print("Implementation:", engine.implementation_id)
	print("Canonical:", engine.canonical)


if __name__ == "__main__":
	main()
