# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Add a typed Stoic engine with one shared and one custom premise."""

from dataclasses import dataclass
from enum import auto

from morals import (
	PREMISE_NET_FLOURISHING,
	AssessedCase,
	Assessment,
	BooleanType,
	EngineContract,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
	build_profile_result_document,
)


class StoicMoralValue(PhilosophicalMoralValue):
	"""A small verdict type for the example engine."""

	VIRTUOUS = auto()
	VICIOUS = auto()
	INDIFFERENT = auto()

	def to_core(self) -> MoralValue:
		if self is StoicMoralValue.VIRTUOUS:
			return MoralValue.GOOD
		if self is StoicMoralValue.VICIOUS:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self is StoicMoralValue.VIRTUOUS:
			return "Acts within the agent's control and supports flourishing"
		if self is StoicMoralValue.VICIOUS:
			return "Acts within the agent's control and harms flourishing"
		return "Outside the agent's control; morally indifferent"


CONTROL = PremiseDefinition(
	key="custom.stoic_control",
	title="Within the agent's control",
	description="Whether the relevant outcome depends on the agent's own choice.",
	semantics="True when the outcome is within the agent's control.",
	semantics_id="custom.stoic_control.v1",
	owner="stoic",
	value_type=BooleanType(),
	domain_note="A boolean.",
)


@dataclass(frozen=True)
class StoicPremises:
	"""The two leaves this engine reads."""

	net_flourishing: int
	within_control: bool


STOIC_CONTRACT = EngineContract(
	engine_id="stoic",
	display_name="Stoic",
	version="1",
	verdict_type=StoicMoralValue,
	premise_type=StoicPremises,
	bindings=(
		PremiseBinding(
			PREMISE_NET_FLOURISHING,
			"net_flourishing",
			"Whether the action supports flourishing.",
		),
		PremiseBinding(
			CONTROL,
			"within_control",
			"Whether the outcome depends on the agent's choice.",
		),
	),
)


class StoicEngine(MoralEngine[StoicPremises, StoicMoralValue]):
	"""A deliberately simple engine over its typed premise view."""

	contract = STOIC_CONTRACT

	def evaluate_case(self, action: str, premises: StoicPremises) -> StoicMoralValue:
		if not premises.within_control:
			return StoicMoralValue.INDIFFERENT
		if premises.net_flourishing < 0:
			return StoicMoralValue.VICIOUS
		if premises.net_flourishing > 0:
			return StoicMoralValue.VIRTUOUS
		return StoicMoralValue.INDIFFERENT


def main() -> None:
	"""Register the engine, select it, and evaluate one assessed case."""
	case = AssessedCase.from_entries(
		"returned_wallet",
		{
			"consequences.net_flourishing": Assessment.exact(1),
			"custom.stoic_control": Assessment.exact(True),
		},
		[PREMISE_NET_FLOURISHING, CONTROL],
	)
	runner = MoralEngineRunner()
	runner.register_engine("Stoic", StoicEngine())
	runner.select(["stoic"])
	result = runner.run_case("returned_wallet", case)
	decision = result.decision("stoic")
	if decision.value is None:
		raise RuntimeError("the example case should be determined")
	print("Stoic:", f"{decision.value} ({decision.value.to_core().name})")

	document = build_profile_result_document(result)
	engine = document["profile"]["engines"][0]
	print("Implementation:", engine["implementation_id"])
	print("Canonical:", engine["canonical"])
	print("Revision covered:", engine["revision_covered"])


if __name__ == "__main__":
	main()
