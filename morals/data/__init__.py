# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Bundled cases and the explicit catalog that selects them.

The JSON case files ship as package data, so they are available from an installed
wheel regardless of the working directory. Import the public helpers from the
``morals`` package root (``load_bundled_case``, ``bundled_case_names``) rather than
from this module.
"""
