# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A small engine written against a typed premise view.

The engine reads one boolean. Its contract binds that boolean to a custom
premise definition, and the runner builds the typed view from a keyed case.
The engine never reads the case document or a complete v1 context directly.
"""

from dataclasses import dataclass, fields
from enum import auto

from morals import (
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


class ControlVerdict(PhilosophicalMoralValue):
	"""What this illustrative engine can conclude."""

	WITHIN_CONTROL = auto()
	OUTSIDE_CONTROL = auto()

	def to_core(self) -> MoralValue:
		if self is ControlVerdict.WITHIN_CONTROL:
			return MoralValue.GOOD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self is ControlVerdict.WITHIN_CONTROL:
			return "The relevant outcome depends on the agent's own choice"
		return "The relevant outcome is outside the agent's control"


WITHIN_CONTROL = PremiseDefinition(
	key="custom.within_control",
	title="Within the agent's control",
	description="Whether the relevant outcome depends on the agent's own choice.",
	semantics="True when the outcome is within the agent's control.",
	semantics_id="custom.within_control.v1",
	owner="control_floor",
	value_type=BooleanType(),
	domain_note="A boolean.",
)


@dataclass(frozen=True)
class ControlPremises:
	"""The only premise this engine reads."""

	within_control: bool


CONTROL_CONTRACT = EngineContract(
	engine_id="control_floor",
	display_name="Control Floor",
	version="1",
	verdict_type=ControlVerdict,
	premise_type=ControlPremises,
	bindings=(
		PremiseBinding(
			WITHIN_CONTROL,
			"within_control",
			"Whether the outcome depends on the agent's choice.",
		),
	),
)


class ControlFloorEngine(MoralEngine[ControlPremises, ControlVerdict]):
	"""A deliberately simple rule over its typed premise view."""

	contract = CONTROL_CONTRACT

	def evaluate_case(self, action: str, premises: ControlPremises) -> ControlVerdict:
		if premises.within_control:
			return ControlVerdict.WITHIN_CONTROL
		return ControlVerdict.OUTSIDE_CONTROL


DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "chose_to_act",
	"action": "The agent chose the action without external compulsion.",
	"premises": {"custom.within_control": {"value": True}},
}


def main() -> None:
	"""Register the engine, evaluate a keyed case, and show the view fields."""
	runner = MoralEngineRunner()
	runner.register_engine("Control Floor", ControlFloorEngine())
	runner.select(["control_floor"])

	loaded = parse_case_document(DOCUMENT, runner.profile)
	report = build_evaluation_report(runner.run_case(loaded.action, loaded.case))

	field_names = ", ".join(field.name for field in fields(ControlPremises))
	premise_keys = ", ".join(binding.definition.key for binding in CONTROL_CONTRACT.bindings)
	print("View fields:", field_names)
	print("Contract premises:", premise_keys)
	print(render_text(report, "summary"))

	engine = ControlFloorEngine()
	direct = engine.evaluate_case("probe", ControlPremises(within_control=False))
	print("Direct evaluate_case:", direct)


if __name__ == "__main__":
	main()
