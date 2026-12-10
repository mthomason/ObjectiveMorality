#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read the bundled 0.8 keyed-premise case documents.

The documents live at ``morals/data/cases_v2`` and travel with an installed
wheel. Every name is listed explicitly in :data:`BUNDLED_DOCUMENT_CASES`; the
loader never globs the directory, so adding a document is a deliberate
editorial decision. A name is checked against the catalog and a strict
snake-case pattern before any resource is opened, so a caller cannot use the
loader to read an arbitrary file or traverse out of the package.

The canonical profile is composed from :data:`CANONICAL_ENGINE_REGISTRY`.
A case document supplies only assessed premises; an absent premise remains
unknown and no default is substituted.
"""

import json
import re
from importlib import resources
from typing import Any, Final, Mapping, Optional

from ..adapters.case_document import CaseDocumentError, LoadedCase, parse_case_document
from ..philosophy.canonical import CANONICAL_ENGINE_REGISTRY
from ..philosophy.contracts import ProfileContract, compose_engine_contracts

DOCUMENT_CASE_SUFFIX: Final[str] = ".json"

# A document name is a lowercase snake-case stem. This rejects path separators,
# dots, absolute paths, and traversal before the name is used to build a path.
DOCUMENT_CASE_NAME_PATTERN: Final[re.Pattern[str]] = re.compile(r"\A[a-z][a-z0-9_]*\Z")

# Ordered deliberately: the multi-tradition case first, then the focused cases.
BUNDLED_DOCUMENT_CASES: Final[tuple[str, ...]] = (
	"trolley_multitradition",
	"trolley_bridge_multitradition",
	"trolley_incomplete",
	"rawlsian_out_of_scope",
	"contractualist_coerced_agreement",
	"rossian_judgment_required",
	"rossian_insufficient_information",
)

# The canonical profile declares every premise key a bundled document may use.
CANONICAL_DOCUMENT_PROFILE: Final[ProfileContract] = compose_engine_contracts(
	tuple(registration.contract for registration in CANONICAL_ENGINE_REGISTRY)
)


def _document_directory() -> Any:
	"""Return the bundled document directory as an importlib resource path."""
	return resources.files("morals").joinpath("data").joinpath("cases_v2")


def load_bundled_document_case(
	name: str,
	profile: Optional[ProfileContract] = None,
) -> LoadedCase:
	"""Load one bundled keyed-premise document by name.

	Only names in :data:`BUNDLED_DOCUMENT_CASES` are accepted. A path, a name
	with a path separator or dot, and any name outside the catalog raise
	:class:`ValueError`. The document is validated against ``profile``, or
	against the canonical profile when no profile is supplied.

	If a catalogued document is missing from the installed package, that is a
	packaging error and raises :class:`FileNotFoundError`.
	"""
	if (
		not isinstance(name, str)
		or not DOCUMENT_CASE_NAME_PATTERN.match(name)
		or name not in BUNDLED_DOCUMENT_CASES
	):
		available = ", ".join(BUNDLED_DOCUMENT_CASES)
		raise ValueError(
			f"{name!r} is not a bundled document case name. Available documents: {available}"
		)
	if profile is not None and not isinstance(profile, ProfileContract):
		raise TypeError("profile must be a ProfileContract or None")
	document_file = _document_directory().joinpath(f"{name}{DOCUMENT_CASE_SUFFIX}")
	if not document_file.is_file():
		raise FileNotFoundError(
			f"Bundled document case {name!r} is in the catalog but missing from the package."
		)
	try:
		document: Any = json.loads(document_file.read_text(encoding="utf-8"))
	except json.JSONDecodeError as error:
		raise CaseDocumentError(f"{name}: invalid JSON: {error}") from None
	if not isinstance(document, Mapping):
		raise CaseDocumentError(f"{name}: the case document must be a JSON object")
	selected_profile = CANONICAL_DOCUMENT_PROFILE if profile is None else profile
	return parse_case_document(document, selected_profile)


__all__ = [
	"BUNDLED_DOCUMENT_CASES",
	"CANONICAL_DOCUMENT_PROFILE",
	"DOCUMENT_CASE_NAME_PATTERN",
	"DOCUMENT_CASE_SUFFIX",
	"load_bundled_document_case",
]
