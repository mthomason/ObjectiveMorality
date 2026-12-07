# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Reproduce the Utilitarian truncation and fallback boundary behavior.

Run from a checkout, or with the package installed::

    python3 research_utilitarian.py

The printed transcript backs Finding 4 of ``docs/research/experiments.md``:
the verdict is monotone in ``net_utility`` for a fixed flourishing, but
truncation to zero substitutes the flourishing sign.
"""

from morals import (
	Consequences,
	MoralContext,
	MoralEngineRunner,
	TimeHorizon,
	UtilitarianEngine,
	build_result_document,
)

HORIZONS = (TimeHorizon.SHORT, TimeHorizon.MEDIUM, TimeHorizon.LONG)
RANK = {"IMPERMISSIBLE": 0, "NEUTRAL": 1, "PERMISSIBLE": 2}
ENGINE = UtilitarianEngine()


def verdict(net_flourishing: int, net_utility: int, horizon: TimeHorizon) -> str:
	"""Return the Utilitarian verdict name for one consequences block."""
	context = MoralContext(
		consequences=Consequences(
			net_flourishing=net_flourishing,
			net_utility=net_utility,
			time_horizon=horizon,
		)
	)
	return ENGINE.evaluate("probe", context).name


def effective(net_flourishing: int, net_utility: int, horizon: TimeHorizon) -> int:
	"""Return the discounted utility the engine actually sees."""
	context = MoralContext(
		consequences=Consequences(
			net_flourishing=net_flourishing,
			net_utility=net_utility,
			time_horizon=horizon,
		)
	)
	return context.consequences.effective_utility()


def print_identity() -> None:
	"""Print the package version and engine revision under test."""
	runner = MoralEngineRunner()
	results = runner.run_engines("probe", MoralContext())
	document = build_result_document("probe", MoralContext(), results, runner.consistency_log)
	print("Engine version:", document["engine"]["version"])
	print("Engine revision:", document["engine"]["revision"])


def count_monotonicity_violations() -> int:
	"""Count reversals of the verdict as net_utility rises, per fixed flourishing."""
	violations = 0
	for net_flourishing in (-6, 0, 6):
		for horizon in HORIZONS:
			sequence = [verdict(net_flourishing, utility, horizon) for utility in range(-8, 9)]
			for index in range(len(sequence) - 1):
				if RANK[sequence[index + 1]] < RANK[sequence[index]]:
					violations += 1
	return violations


def main() -> None:
	"""Print the identity, the boundary table, and the monotonicity count."""
	print_identity()
	print()
	print("net_utility[effective_utility]:verdict")
	for net_flourishing in (-6, 0, 6):
		for horizon in HORIZONS:
			cells = [
				"{}[{}]:{}".format(
					utility,
					effective(net_flourishing, utility, horizon),
					verdict(net_flourishing, utility, horizon),
				)
				for utility in range(-2, 3)
			]
			print(
				"  flourishing {:>2}, {:6}: {}".format(
					net_flourishing, horizon.name, "  ".join(cells)
				)
			)
	print()
	print("Monotone-in-net_utility reversals:", count_monotonicity_violations())
	print("trolley_switch shape (flourishing 4, LONG):")
	for utility in (-2, -1):
		print("  net_utility {} -> {}".format(utility, verdict(4, utility, TimeHorizon.LONG)))


if __name__ == "__main__":
	main()
