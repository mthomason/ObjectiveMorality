# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Compare two evaluated cases and describe the observed differences.

This module is independent of the command-line interface, so an MCP server or a
web page can build the same comparison document. It reports facts: which
premises differ, each tradition's verdict on each case, and whether a verdict
changed. It never claims that one changed premise caused a changed verdict,
because a comparison may change several premises at once.

The comparison always works with *effective* premises: both cases are parsed
into a :class:`MoralContext` before comparison, so a missing optional field and
an explicit default are treated the same. Lists are compared as ordered
sequences with multiplicity. The Rossian and Nietzschean rules count duties,
virtues, and vices, so multiplicity is meaningful to them. The current Ethics of
Care implementation also accumulates floating-point relationship weights in list
order before truncating the total. Reordering identical entries can therefore
change its verdict. That is a numerical limitation of the implementation, not a
philosophical claim that the order of relationships carries moral weight; the
comparison preserves order so it faithfully reports the difference the engine
sees.
"""

from typing import Any, Literal, TypedDict

from .._version import __version__
from ..philosophy.premises import MoralContext
from ..philosophy.runner import MoralEngineRunner
from .revision import engine_revision

COMPARISON_SCHEMA_VERSION = "1"

DiffOperation = Literal["changed", "added", "removed"]


class PremiseDiff(TypedDict, total=False):
	"""One leaf-level difference between two effective premise documents.

	``changed`` entries carry both ``left`` and ``right``. An ``added`` entry
	carries only ``right`` (the value present on the right side). A ``removed``
	entry carries only ``left`` (the value that disappeared).
	"""

	path: str
	op: DiffOperation
	left: Any
	right: Any


def _compare_values(
	path: str,
	left: Any,
	right: Any,
	differences: list[PremiseDiff],
) -> None:
	"""Collect every leaf difference between two JSON-shaped values."""
	if isinstance(left, dict) and isinstance(right, dict):
		for key in sorted(set(left) | set(right)):
			child_path = f"{path}.{key}" if path else key
			if key not in left:
				differences.append({"path": child_path, "op": "added", "right": right[key]})
			elif key not in right:
				differences.append({"path": child_path, "op": "removed", "left": left[key]})
			else:
				_compare_values(child_path, left[key], right[key], differences)
		return

	if isinstance(left, list) and isinstance(right, list):
		# Order and multiplicity are significant, so this is a whole-list diff.
		if left != right:
			differences.append({"path": path, "op": "changed", "left": left, "right": right})
		return

	if left != right or type(left) is not type(right):
		differences.append({"path": path, "op": "changed", "left": left, "right": right})


def compare_premises(left: dict[str, Any], right: dict[str, Any]) -> list[PremiseDiff]:
	"""Return every leaf difference between two effective premise documents.

	Pass ``MoralContext.to_dict()`` for each case. Dictionaries are compared key
	by key, lists are compared as ordered sequences, and everything else is
	compared by value. The result is ordered by path so it is stable to test.
	"""
	differences: list[PremiseDiff] = []
	_compare_values("", left, right, differences)
	return differences


def _evaluate(label: str, context: MoralContext) -> tuple[dict[str, Any], list[str]]:
	"""Evaluate one case with its own runner and return results and log."""
	runner = MoralEngineRunner()
	results = runner.run_engines(label, context)
	return results, runner.consistency_log


def _verdict_entry(
	engine_name: str,
	left_result: dict[str, Any],
	right_result: dict[str, Any],
) -> dict[str, Any]:
	"""Build one side-by-side verdict entry for a single engine."""
	left_value = left_result["value_str"]
	right_value = right_result["value_str"]
	left_core = left_result["core"].name
	right_core = right_result["core"].name
	return {
		"engine": engine_name,
		"left": {
			"value": left_value,
			"core": left_core,
			"quality": left_result["quality"],
		},
		"right": {
			"value": right_value,
			"core": right_core,
			"quality": right_result["quality"],
		},
		"value_changed": left_value != right_value,
		"core_changed": left_core != right_core,
	}


def build_comparison_document(
	left_label: str,
	left_context: MoralContext,
	right_label: str,
	right_context: MoralContext,
) -> dict[str, Any]:
	"""Build the versioned, machine-readable comparison of two evaluated cases.

	The verdict order follows the runner registry, because it iterates the
	results the runner produced. The document records the effective premises of
	both cases and the engine version and source revision, so both evaluations
	can be reproduced.
	"""
	left_results, left_log = _evaluate(left_label, left_context)
	right_results, right_log = _evaluate(right_label, right_context)

	verdicts: list[dict[str, Any]] = []
	for engine_name, left_result in left_results.items():
		verdicts.append(_verdict_entry(engine_name, left_result, right_results[engine_name]))

	value_changed = sum(1 for entry in verdicts if entry["value_changed"])
	core_changed = sum(1 for entry in verdicts if entry["core_changed"])
	value_changed_only = sum(
		1 for entry in verdicts if entry["value_changed"] and not entry["core_changed"]
	)
	unchanged = sum(1 for entry in verdicts if not entry["value_changed"])

	return {
		"schema_version": COMPARISON_SCHEMA_VERSION,
		"cases": [
			{"name": left_label, "premises": left_context.to_dict()},
			{"name": right_label, "premises": right_context.to_dict()},
		],
		"premise_diff": compare_premises(left_context.to_dict(), right_context.to_dict()),
		"verdicts": verdicts,
		"summary": {
			"engines": len(verdicts),
			"value_changed": value_changed,
			"core_changed": core_changed,
			"value_changed_only": value_changed_only,
			"unchanged": unchanged,
		},
		"consistency": {"left": list(left_log), "right": list(right_log)},
		"engine": {"version": __version__, "revision": engine_revision()},
	}


__all__ = [
	"COMPARISON_SCHEMA_VERSION",
	"PremiseDiff",
	"build_comparison_document",
	"compare_premises",
]
