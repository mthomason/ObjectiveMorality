#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A complete classic case converts to the keyed-premise document."""

import json

import pytest

from morals import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	MoralEngineRunner,
	TimeHorizon,
	case_document_from_bundled_case,
	parse_case_document,
	write_case_document,
)


def test_bundled_case_converts_to_a_keyed_document() -> None:
	"""Every built-in leaf becomes an explicit exact entry."""
	document = case_document_from_bundled_case("trolley_switch")
	assert document["format"] == CASE_DOCUMENT_FORMAT
	assert document["version"] == CASE_DOCUMENT_VERSION
	assert document["label"] == "trolley_switch"
	assert isinstance(document["action"], str) and document["action"].strip()
	premises = document["premises"]
	assert isinstance(premises, dict)
	assert len(premises) == 18
	assert premises["consequences.net_utility"] == {"value": 4}
	assert premises["consequences.time_horizon"] == {"value": "LONG"}


def test_converted_document_loads_against_the_default_profile() -> None:
	"""The conversion and the loader agree on values and types."""
	document = case_document_from_bundled_case("trolley_switch")
	runner = MoralEngineRunner()
	loaded = parse_case_document(document, runner.profile)
	assert loaded.case.label == "trolley_switch"
	assert loaded.case.exact_value("consequences.net_utility") == 4
	assert loaded.case.exact_value("consequences.time_horizon") is TimeHorizon.LONG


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
