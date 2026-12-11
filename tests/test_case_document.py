#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The keyed-premise case document loads into an assessed case."""

import json

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	AssessmentKind,
	CaseDocumentError,
	ComparisonCompleteness,
	MoralEngineRunner,
	load_case_document,
	parse_case_document,
)


def _document() -> dict[str, object]:
	return {
		"format": CASE_DOCUMENT_FORMAT,
		"version": CASE_DOCUMENT_VERSION,
		"label": "document_case",
		"action": "A person keeps a promise at some cost.",
		"premises": {
			"consequences.net_utility": {"value": 7},
			"utilitarian.comparison_completeness": {"value": "COMPLETE"},
			"rawlsian.least_advantaged_position": {
				"inapplicable": "No basic-structure distribution is assessed."
			},
		},
	}


def test_exact_enum_and_inapplicable_entries() -> None:
	"""Exact values are converted through the definition's JSON form."""
	runner = MoralEngineRunner()
	loaded = parse_case_document(_document(), runner.profile)
	assert loaded.action == "A person keeps a promise at some cost."
	assert loaded.case.label == "document_case"
	assert loaded.case.exact_value("consequences.net_utility") == 7
	assert (
		loaded.case.exact_value("utilitarian.comparison_completeness")
		is ComparisonCompleteness.COMPLETE
	)
	breach = loaded.case.entry("rawlsian.least_advantaged_position")
	assert breach is not None
	assert breach.kind is AssessmentKind.INAPPLICABLE


def test_integer_range_constraint() -> None:
	"""A constrained entry remains constrained and is validated by its definition."""
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["consequences.net_utility"] = {
		"constraint": {"kind": "integer_range", "minimum": 0, "maximum": 10}
	}
	runner = MoralEngineRunner()
	loaded = parse_case_document(document, runner.profile)
	entry = loaded.case.entry("consequences.net_utility")
	assert entry is not None
	assert entry.kind is AssessmentKind.CONSTRAINED
	assert entry.constraint is not None
	assert entry.constraint.allows(5)
	assert not entry.constraint.allows(11)


def test_a_schema_valid_but_unconstructible_range_names_the_premise() -> None:
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["consequences.net_utility"] = {
		"constraint": {"kind": "integer_range", "minimum": 1, "maximum": 0}
	}
	runner = MoralEngineRunner()
	with pytest.raises(CaseDocumentError, match="consequences.net_utility"):
		parse_case_document(document, runner.profile)


def test_a_wrong_constraint_kind_names_the_premise_and_type() -> None:
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["utilitarian.comparison_completeness"] = {
		"constraint": {"kind": "integer_range", "minimum": 0}
	}
	runner = MoralEngineRunner()
	with pytest.raises(
		CaseDocumentError,
		match="utilitarian.comparison_completeness: an integer_range is not valid",
	):
		parse_case_document(document, runner.profile)


def test_value_set_constraint_converts_enum_names() -> None:
	"""A value set converts its JSON names through the premise's enum type."""
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["utilitarian.comparison_completeness"] = {
		"constraint": {"kind": "value_set", "values": ["COMPLETE", "PARTIAL"]}
	}
	runner = MoralEngineRunner()
	loaded = parse_case_document(document, runner.profile)
	entry = loaded.case.entry("utilitarian.comparison_completeness")
	assert entry is not None
	assert entry.kind is AssessmentKind.CONSTRAINED
	assert entry.constraint is not None
	assert entry.constraint.allows(ComparisonCompleteness.COMPLETE)
	assert not entry.constraint.allows(ComparisonCompleteness.UNSPECIFIED)


def test_unknown_premise_is_rejected() -> None:
	"""A case may not invent a premise the selected profile does not declare."""
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["unknown.premise"] = {"value": True}
	runner = MoralEngineRunner()
	with pytest.raises(CaseDocumentError, match="unknown.premise"):
		parse_case_document(document, runner.profile)


def test_entry_needs_exactly_one_form() -> None:
	"""An entry cannot be both exact and inapplicable."""
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["consequences.net_utility"] = {
		"value": 3,
		"inapplicable": "This is ambiguous.",
	}
	runner = MoralEngineRunner()
	with pytest.raises(CaseDocumentError, match="exactly one"):
		parse_case_document(document, runner.profile)


def test_bad_enum_name_is_rejected() -> None:
	"""An unknown enum name is an understandable error, not a default."""
	document = _document()
	premises = document["premises"]
	assert isinstance(premises, dict)
	premises["utilitarian.comparison_completeness"] = {"value": "NEVER"}
	runner = MoralEngineRunner()
	with pytest.raises(CaseDocumentError, match="NEVER"):
		parse_case_document(document, runner.profile)


def test_missing_format_is_rejected() -> None:
	"""The document format is explicit; a bare premise map is not a case document."""
	document = _document()
	del document["format"]
	runner = MoralEngineRunner()
	with pytest.raises(CaseDocumentError, match="format"):
		parse_case_document(document, runner.profile)


def test_citation_for_unknown_premise_is_rejected() -> None:
	"""Citations must refer to an assessed premise."""
	document = _document()
	document["citations"] = {"consequences.net_utility": ["source.example"]}
	runner = MoralEngineRunner()
	loaded = parse_case_document(document, runner.profile)
	assert loaded.citations["consequences.net_utility"] == ("source.example",)
	document["citations"] = {"missing.premise": ["source.example"]}
	with pytest.raises(CaseDocumentError, match="missing.premise"):
		parse_case_document(document, runner.profile)


def test_load_case_document_from_a_file(tmp_path: object) -> None:
	"""The file loader reads the same document the mapping parser accepts."""
	path = str(tmp_path) + "/case with a space.json"
	with open(path, "w", encoding="utf-8") as file:
		json.dump(_document(), file)
	runner = MoralEngineRunner()
	loaded = load_case_document(path, runner.profile)
	assert loaded.case.label == "document_case"
