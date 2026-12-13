# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Exit successfully when the running interpreter is Python 3.11 or later."""

import sys

MINIMUM = (3, 11)

raise SystemExit(0 if sys.version_info[:2] >= MINIMUM else 1)
