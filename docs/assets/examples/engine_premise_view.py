# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A small engine written against a typed premise view.

The engine reads one integer. Its contract binds that integer to the shared
societal-trust definition, and the inherited `evaluate` method projects the
same view from a complete `MoralContext`.
"""

from dataclasses import dataclass, fields

from morals import (
	PREMISE_SOCIETAL_TRUST_CHANGE,
	CooperativeOutcome,
	EngineContract,
	MoralContext,
	MoralEngine,
	PremiseBinding,
	RawlsianMoralValue,
)


@dataclass(frozen=True)
class TrustPremises:
	"""The only premise this engine reads."""

	societal_trust_change: int


TRUST_CONTRACT = EngineContract(
	engine_id="trust_floor",
	display_name="Trust Floor",
	version="1",
	verdict_type=RawlsianMoralValue,
	premise_type=TrustPremises,
	bindings=(
		PremiseBinding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"A drop below minus five is treated as a serious injustice.",
		),
	),
)


class TrustFloorEngine(MoralEngine[TrustPremises, RawlsianMoralValue]):
	"""An illustrative rule, not one of the eight traditions."""

	contract = TRUST_CONTRACT

	def evaluate_case(self, action: str, premises: TrustPremises) -> RawlsianMoralValue:
		if premises.societal_trust_change < -5:
			return RawlsianMoralValue.UNJUST
		return RawlsianMoralValue.JUST


context = MoralContext(cooperative_outcome=CooperativeOutcome(societal_trust_change=-6))
engine = TrustFloorEngine()
premises = TRUST_CONTRACT.premise_from_context(context)

print("View fields:", ", ".join(field.name for field in fields(TrustPremises)))
print("Projected trust change:", premises.societal_trust_change)
print("evaluate_case:", engine.evaluate_case("withdraw support", premises))
print("evaluate (complete context):", engine.evaluate("withdraw support", context))
