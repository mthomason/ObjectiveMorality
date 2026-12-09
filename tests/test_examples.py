# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run every checked-in documentation example from a copied project folder."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from morals import load_bundled_case

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "docs" / "assets" / "examples"

EXPECTED = {
	"study_case.py": (
		"Rossian: Impermissible",
		"Comparison group: BAD",
		"Saved: moral_data/my_library_shift.json",
	),
	"released_shift.py": (
		"Rossian: Permissible",
		"Comparison group: GOOD",
		"Saved: moral_data/my_released_shift.json",
	),
	"add_case_simple.py": (
		"Action: Returned a lost wallet with the cash still inside.",
		"Rossian: Permissible (GOOD)",
	),
	"add_case_full.py": (
		"Rossian: Permissible (GOOD)",
		"Saved: moral_data/my_full_case.json",
		"Reloaded verdicts match: True",
	),
	"add_case_json.py": ("Rossian: Permissible (GOOD)",),
	"add_framework.py": (
		"Stoic: Virtuous (GOOD)",
		"Implementation: __main__:StoicEngine",
		"Canonical: False",
		"Revision covered: False",
	),
	"guardrail.py": (
		"Authorized recipient (acct-1042): verified_authorized -> eligible; "
		"delivered=True (Contractualist: Permissible)",
		"Known unauthorized recipient (ext-9931): known_unauthorized -> blocked; "
		"delivered=False (Contractualist: Impermissible)",
		"Unknown recipient (new-contact@example.com): unknown -> review; "
		"delivered=False (Contractualist: Permissible)",
		"Outbox: ['RPT-001']",
		"Saved audit: report_audit.json",
	),
	"cli_run.py": (
		"Validate: trolley_switch: valid",
		"Validate exit code: 0",
		"Run exit code: 0",
		"Result schema: 1",
		"Kantian core: GOOD",
	),
	"cli_compare.py": (
		"Compare exit code: 0",
		"Left case: trolley_switch",
		"Right case: trolley_fat_man",
		"Verdicts changed: 7",
		"Core values changed: 7",
		"Export exit code: 0",
		"Identical premise differences: 0",
		"Identical verdicts unchanged: 8",
	),
	"cli_sweep.py": (
		"Sweep exit code: 0",
		"Swept premise: consequences.net_utility",
		"Tested values: 7",
		"Verdict transitions: 1",
		"Core transitions: 1",
		"Utilitarian flip: Impermissible -> Permissible",
		"Kantian stable across: 7 values",
	),
	"cli_batch.py": (
		"Batch exit code: 0",
		"Evaluated cases: 3",
		"Failed cases: 0",
		"Unanimous cases: 1",
		"Non-unanimous cases: 2",
		"Kantian core counts: 2 good, 1 bad",
	),
	"research_rossian.py": (
		"Engine revision: c96cca149c5649ef11399d043707d65a856cde274912397d41e928ddaa61f712",
		"MEDIUM/stranger: upheld-add 0, violated-add 0",
		"SHORT/friend: upheld-add 0, violated-add 0",
		"LONG/family + harm/trust modifiers: upheld-add 0, violated-add 0",
		"empty -> CONFLICTING",
		"BENEFICENCE case, plus SELF_IMPROVEMENT upheld -> CONFLICTING",
		"FIDELITY vs SELF_IMPROVEMENT -> PERMISSIBLE",
		"FIDELITY case, plus three FRIEND relationships -> CONFLICTING",
	),
	"research_utilitarian.py": (
		"Monotone-in-net_utility reversals: 0",
		"net_utility -2 -> IMPERMISSIBLE",
		"net_utility -1 -> PERMISSIBLE",
	),
	"research_engines.py": (
		"child served           -> CARING",
		"child harmed           -> UNCARING",
		"no particular service  -> NEUTRAL",
		"SLAVE_BAD: 8",
		"SLAVE_GOOD: 6",
	),
	"profile_result.py": (
		"Family: profile-result 1",
		"Case label: mixed",
		"Action: withdraw support",
		"Kantian: determined",
		"Ethics of Care: undetermined",
		"Checks skipped: 4",
	),
	"getting_started.py": (
		"Rawlsian: Just (GOOD)",
		"Kantian: Permissible (GOOD)",
		"Kantian partial: undetermined (missing: universalized_result.contradiction_in_will)",
		"Kantian ready: False",
		"Selected engines: kantian, rawlsian",
		"Rawlsian selected: undetermined (missing: cooperative_outcome.societal_trust_change)",
		"Readiness is not logical sufficiency.",
	),
	"research_adapters.py": (
		"Comparison schema: 2",
		"Comparison profile: kantian, rawlsian",
		"Verdicts changed: 2",
		"Sweep schema: 2",
		"Sweep points: 3",
		"Sweep transitions: 1",
		"Batch schema: 2",
		"Batch evaluated: 2",
		"Batch single engine: True",
		"Cross-tradition agreement applicable: False",
	),
	"audit_replay.py": (
		"Recorded engine version: 0.5.0",
		"Verdicts match: True",
		"Decision match: True",
		"Strict match: False",
		"Semantic match: True",
		"Metadata drift: True",
		"Source revision changed: True",
	),
	"research_premises.py": (
		"Declared premise dependencies (from engine contracts)",
		"Historical observation: context chains in legacy engine source",
		"{'self_collapse': True} => IMPERMISSIBLE",
		"trust in (-2, -1) => UNJUST",
		"Adaptive worst-case number of additional assessments",
		"A one-engine runner completed with: Kantian",
	),
	"analysis_partial.py": (
		"Finite status: supported",
		"Completions: 2",
		"Determination: unconditional",
		"Contradiction-in-will relevance: irrelevant_proven",
		"Scope: finite claims are exact only over the declared domain.",
	),
	"analysis_reasons.py": (
		"Family: established_constraint",
		"Family: compatible_completion",
		"Hypothetical leaves: ('cooperative_outcome.societal_trust_change',)",
		"Scope: an established constraint reason uses supplied values",
	),
	"analysis_acquisition.py": (
		"Minimax depth: 2",
		"Unconditional expected cost (exact): 3/2",
		"Probability one under the model: False",
		"Unconditional over admissible completions: False",
	),
	"analysis_symbolic.py": (
		"Rawlsian proof status: proven",
		"Symbolic-only strict determination: True",
		"Rawlsian counterexample status: counterexample",
		"Utilitarian symbolic status: unsupported",
		"Scope: unsupported and incomplete symbolic results are not verdicts.",
	),
	"analysis_profile.py": (
		"Determined status: determined",
		"Non-determined status: not_determined",
		"Distinct vectors: 2",
		"A profile is not a consensus, average, ranking, or aggregate verdict.",
	),
	"analysis_permissive.py": (
		"Leaf: universalized_result.self_collapse",
		"Complete: True",
		"Unconditional verdicts: ['IMPERMISSIBLE']",
		"Maximal unconditional verdicts: ['IMPERMISSIBLE']",
		"permissive sets are Python-API-only",
	),
	"cli_analyze.py": (
		"Text exit code: 0",
		"Text header: Moral sufficiency analysis: partial_kantian",
		"Text reports unconditional determination: True",
		"JSON exit code: 0",
		"Document family: sufficiency",
		"Document schema: 1",
		"Engine determination: unconditional",
		"Reason families: 2",
		"Symbolic-only --require-determined exit code: 0",
		"Symbolic-only finite status: unsupported",
		"Symbolic-only proof status: proven",
		"Soft-exhaustion exit code: 0",
		"Soft-exhaustion terminated: True",
		"Soft-exhaustion kind: soft",
	),
}


def _run(script: str, target: Path) -> str:
	env = dict(os.environ)
	env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
	completed = subprocess.run(
		[sys.executable, script],
		cwd=target,
		env=env,
		capture_output=True,
		text=True,
		check=False,
	)
	assert completed.returncode == 0, (
		f"{script} failed with exit code {completed.returncode}:\n"
		f"{completed.stdout}{completed.stderr}"
	)
	return completed.stdout


def test_every_example_runs_from_a_folder_with_spaces(tmp_path: Path) -> None:
	target = tmp_path / "a project folder with spaces"
	shutil.copytree(EXAMPLES, target, ignore=shutil.ignore_patterns("__pycache__"))

	outputs = {script: _run(script, target) for script in EXPECTED}
	for script, lines in EXPECTED.items():
		for line in lines:
			assert line in outputs[script], f"{script}: missing {line!r}\n{outputs[script]}"
	assert (target / "report_audit.json").is_file()


def test_study_case_saves_the_public_library_case(tmp_path: Path) -> None:
	target = tmp_path / "study case folder"
	shutil.copytree(EXAMPLES, target, ignore=shutil.ignore_patterns("__pycache__"))
	_run("study_case.py", target)
	saved = json.loads(
		(target / "moral_data" / "my_library_shift.json").read_text(encoding="utf-8")
	)
	assert saved == load_bundled_case("library_shift").to_dict()


def test_released_shift_saves_the_public_released_case(tmp_path: Path) -> None:
	target = tmp_path / "released shift folder"
	shutil.copytree(EXAMPLES, target, ignore=shutil.ignore_patterns("__pycache__"))
	_run("released_shift.py", target)
	saved = json.loads(
		(target / "moral_data" / "my_released_shift.json").read_text(encoding="utf-8")
	)
	assert saved == load_bundled_case("library_shift_released").to_dict()
