# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Generate verdicts for cases selected for the public gallery."""
import json
from pathlib import Path

from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager


CASES = (
    "pork_premodern", "pork_modern", "tell_a_lie", "charitable_donation",
    "cook_unwarned", "cook_warned", "report_authorized", "report_misaddressed",
    "mass_surveillance", "adultery",
)


def main():
    root = Path(__file__).resolve().parents[1]
    contexts = MoralContextManager(root / "moral_data")
    runner = MoralEngineRunner()
    gallery = {}
    for name in CASES:
        results = runner.run_engines(name, contexts.load_context(name))
        gallery[name] = {model: result["value_str"] for model, result in results.items()}
    (root / "docs/_data/gallery.json").write_text(
        json.dumps(gallery, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
