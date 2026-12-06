# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Structured evaluation results shared by the CLI and other consumers.

This module is deliberately independent of the command-line interface. A future
MCP server or web page can build the same result document and read the same
verdict summary keys as the CLI and the audit record.

The verdict summary uses ``value`` / ``core`` / ``quality``. Those are the keys
the audit record already uses, so one structured document and an audit record
describe a verdict the same way.
"""

from typing import Any

from .._version import __version__
from ..philosophy.engine import EngineResult
from ..philosophy.premises import MoralContext
from .revision import engine_revision

RESULT_SCHEMA_VERSION = "1"


def verdict_summary(results: dict[str, EngineResult]) -> dict[str, dict[str, str]]:
	"""Summarize engine results as JSON-friendly value/core/quality strings.

	Keys are the engine registry names, in the order the runner produced them.
	"""
	summary: dict[str, dict[str, str]] = {}
	for engine_name, result in results.items():
		summary[engine_name] = {
			"value": result["value_str"],
			"core": result["core"].name,
			"quality": result["quality"],
		}
	return summary


def build_result_document(
	label: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	consistency_log: list[str],
) -> dict[str, Any]:
	"""Build the versioned, machine-readable result document for one case.

	The document echoes the effective input premises and records the package
	version and engine source revision, so a reader can reproduce the run.
	"""
	return {
		"schema_version": RESULT_SCHEMA_VERSION,
		"case": {
			"name": label,
			"premises": context.to_dict(),
		},
		"engine": {
			"version": __version__,
			"revision": engine_revision(),
		},
		"verdicts": verdict_summary(results),
		"consistency": list(consistency_log),
	}


__all__ = [
	"RESULT_SCHEMA_VERSION",
	"build_result_document",
	"verdict_summary",
]
