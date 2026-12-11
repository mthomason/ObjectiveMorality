# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Bundled keyed case documents and the explicit catalog that selects them.

The JSON documents ship as package data, so they are available from an
installed wheel regardless of the working directory. Import the public helpers
from the ``morals`` package root (``BUNDLED_DOCUMENT_CASES`` and
``load_bundled_document_case``) rather than from this module.

The legacy complete-case files were retired from the package in 0.9.0. They
remain archived under ``tests/fixtures/legacy_cases`` for regression coverage
and are still accepted as ordinary complete-case input documents.
"""
