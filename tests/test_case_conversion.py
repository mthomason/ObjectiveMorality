#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A complete classic case converts to the keyed-premise document."""

import json

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	case_document_from_bundled_case,
	case_document_from_context,
	load_bundled_case,
	parse_case_document,
	write_case_document,
)
from morals.data.document_cases import CANONICAL_DOCUMENT_PROFILE


def test_bundled_case_converts_to_a_keyed_document() -> None:
	"""Only leaves a canonical engine declares become exact entries."""
	document = case_document_from_bundled_case("trolley_switch")
	assert document["format"] == CASE_DOCUMENT_FORMAT
	assert document["version"] == CASE_DOCUMENT_VERSION
	assert document["label"] == "trolley_switch"
	assert isinstance(document["action"], str) and document["action"].strip()
	premises = document["premises"]
	assert isinstance(premises, dict)
	assert set(premises) == {
		"consequences.net_utility",
		"consequences.individual_impact",
		"trust_impact.relationships_affected",
		"trust_impact.impact_type",
		"duty_assessment.duties_upheld",
		"duty_assessment.duties_violated",
	}
	assert premises["consequences.net_utility"] == {"value": 4}
	assert "action_description" not in premises
	assert "consequences.time_horizon" not in premises


def test_converted_document_loads_against_the_canonical_profile() -> None:
	"""The one-way conversion drops legacy-only leaves and loads canonically."""
	document = case_document_from_bundled_case("trolley_switch")
	loaded = parse_case_document(document, CANONICAL_DOCUMENT_PROFILE)
	assert loaded.case.label == "trolley_switch"
	assert loaded.case.exact_value("consequences.net_utility") == 4
	assert "consequences.time_horizon" not in loaded.case.assessed_keys()
	assert "action_description" not in loaded.case.assessed_keys()


def test_write_case_document_round_trips(tmp_path: object) -> None:
	"""The written document is readable JSON with a trailing newline."""
	document = case_document_from_bundled_case("trolley_switch")
	path = str(tmp_path) + "/case with a space.json"
	write_case_document(path, document)
	with open(path, encoding="utf-8") as file:
		text = file.read()
	assert text.endswith("\n")
	assert json.loads(text) == document


def test_unknown_bundled_case_is_rejected() -> None:
	"""The conversion uses the catalog-backed loader, not a path."""
	with pytest.raises(ValueError):
		case_document_from_bundled_case("not_a_case")


def test_a_direct_context_conversion_is_canonically_parseable() -> None:
	"""The migration helper drops legacy-only leaves without a separate filter."""
	context = load_bundled_case("trolley_switch")
	document = case_document_from_context(context, label="direct")
	assert "action_description" not in document["premises"]
	loaded = parse_case_document(document, CANONICAL_DOCUMENT_PROFILE)
	assert loaded.case.label == "direct"
