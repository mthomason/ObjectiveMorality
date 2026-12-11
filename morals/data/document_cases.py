#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Read the bundled 0.8 keyed-premise case documents.

The documents live at ``morals/data/cases_v2`` and travel with an installed
wheel. Every public name is listed explicitly in
:data:`BUNDLED_DOCUMENT_CASES`, and the regression-only suicide reconstruction
is listed separately in :data:`NONPUBLIC_DOCUMENT_CASES`; the loader never
globs the directory, so adding a document is a deliberate editorial decision.
A name is checked against those catalogs and a strict snake-case pattern before
any resource is opened, so a caller cannot use the loader to read an arbitrary
file or traverse out of the package.

The canonical profile is composed from :data:`CANONICAL_ENGINE_REGISTRY`.
A case document supplies only assessed premises; an absent premise remains
unknown and no default is substituted.
"""

import difflib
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

# Ordered deliberately: the multi-tradition cases first, then the focused cases,
# then the 0.8 keyed reconstructions of the 0.7 historical bundled cases.
BUNDLED_DOCUMENT_CASES: Final[tuple[str, ...]] = (
	"trolley_multitradition",
	"trolley_bridge_multitradition",
	"trolley_incomplete",
	"rawlsian_out_of_scope",
	"contractualist_coerced_agreement",
	"rossian_judgment_required",
	"rossian_insufficient_information",
	# 0.7 historical reconstructions, in the old catalog's order.
	"adultery",
	"charitable_donation",
	"cook_unwarned",
	"cook_warned",
	"library_shift",
	"library_shift_released",
	"mass_surveillance",
	"pork_modern",
	"pork_premodern",
	"report_authorized",
	"report_misaddressed",
	"tell_a_lie",
	"trolley_fat_man",
	"trolley_switch",
	# 0.8 case library: source-grounded hypothetical cases for the canonical
	# traditions, after the historical reconstructions. The confidentiality
	# documents are a controlled pair and stay adjacent.
	"medical_ventilator_triage",
	"medical_triage_incomplete",
	"confidentiality_disclosure_without_consent",
	"confidentiality_disclosure_with_consent",
	"wetland_restoration",
	"software_privacy_update",
	"religious_tithe",
	"institutional_inclusion_policy",
	"rawlsian_fair_value_failure",
	"discourse_fair_compromise",
	"care_home_photo_visit",
	"press_privacy_priority",
	"conflicting_medical_records",
	"office_renaming_inapplicable",
)

# The suicide reconstruction is catalogued for regression only. It is kept out
# of every public inventory, gallery, CLI listing, and public page, matching the
# 0.7 catalog's treatment of the case. It is still an explicit name, never a
# directory glob.
NONPUBLIC_DOCUMENT_CASES: Final[tuple[str, ...]] = ("suicide",)

# The loader accepts both tuples. This union is internal; the public package
# exports only BUNDLED_DOCUMENT_CASES.
ALL_DOCUMENT_CASES: Final[tuple[str, ...]] = BUNDLED_DOCUMENT_CASES + NONPUBLIC_DOCUMENT_CASES

# The canonical profile declares every premise key a bundled document may use.
CANONICAL_DOCUMENT_PROFILE: Final[ProfileContract] = compose_engine_contracts(
	tuple(registration.contract for registration in CANONICAL_ENGINE_REGISTRY)
)

# Documentation categories. They describe why a case exists; they do not
# change its assessment or its public selection.
_DEMONSTRATION_CASES: Final[frozenset[str]] = frozenset(
	{
		"trolley_multitradition",
		"trolley_bridge_multitradition",
		"trolley_incomplete",
		"rawlsian_out_of_scope",
		"contractualist_coerced_agreement",
		"rossian_judgment_required",
		"rossian_insufficient_information",
	}
)

_HISTORICAL_CASES: Final[frozenset[str]] = frozenset(
	{
		"adultery",
		"charitable_donation",
		"cook_unwarned",
		"cook_warned",
		"library_shift",
		"library_shift_released",
		"mass_surveillance",
		"pork_modern",
		"pork_premodern",
		"report_authorized",
		"report_misaddressed",
		"tell_a_lie",
		"trolley_fat_man",
		"trolley_switch",
	}
)


def document_case_kind(name: str) -> str:
	"""Return a short documentation category for one bundled case name."""
	if name in _DEMONSTRATION_CASES:
		return "demonstration"
	if name in _HISTORICAL_CASES:
		return "historical reconstruction"
	return "case library"


def public_document_case_names() -> tuple[str, ...]:
	"""Return the public bundled case names in catalog order.

	The nonpublic suicide reconstruction is never included. This is the one
	public selector shared by every command.
	"""
	return BUNDLED_DOCUMENT_CASES


def suggest_document_case_names(name: str, limit: int = 3) -> tuple[str, ...]:
	"""Return close public case names for a mistaken selector, never the catalog."""
	if not isinstance(name, str) or not name:
		return ()
	return tuple(difflib.get_close_matches(name, BUNDLED_DOCUMENT_CASES, n=limit, cutoff=0.55))


def load_public_document_case(name: str) -> LoadedCase:
	"""Load one public bundled case by name.

	This is the shared ``--case`` resolver. It rejects the nonpublic regression
	document just as every public inventory does.
	"""
	if name not in BUNDLED_DOCUMENT_CASES:
		raise ValueError(f"{name!r} is not a public bundled case name.")
	return load_bundled_document_case(name)


def _document_directory() -> Any:
	"""Return the bundled document directory as an importlib resource path."""
	return resources.files("morals").joinpath("data").joinpath("cases_v2")


def load_bundled_document_case(
	name: str,
	profile: Optional[ProfileContract] = None,
) -> LoadedCase:
	"""Load one bundled keyed-premise document by name.

	Only names in :data:`BUNDLED_DOCUMENT_CASES` or
	:data:`NONPUBLIC_DOCUMENT_CASES` are accepted. A path, a name with a path
	separator or dot, and any name outside those catalogs raise
	:class:`ValueError`. The document is validated against ``profile``, or
	against the canonical profile when no profile is supplied. Callers that
	build a public listing must use :data:`BUNDLED_DOCUMENT_CASES`; the loader
	accepts the nonpublic names for regression tests only.

	If a catalogued document is missing from the installed package, that is a
	packaging error and raises :class:`FileNotFoundError`.
	"""
	if (
		not isinstance(name, str)
		or not DOCUMENT_CASE_NAME_PATTERN.match(name)
		or name not in ALL_DOCUMENT_CASES
	):
		raise ValueError(f"{name!r} is not a bundled case name.")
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
	"ALL_DOCUMENT_CASES",
	"BUNDLED_DOCUMENT_CASES",
	"CANONICAL_DOCUMENT_PROFILE",
	"DOCUMENT_CASE_NAME_PATTERN",
	"DOCUMENT_CASE_SUFFIX",
	"NONPUBLIC_DOCUMENT_CASES",
	"document_case_kind",
	"load_bundled_document_case",
	"load_public_document_case",
	"public_document_case_names",
	"suggest_document_case_names",
]
