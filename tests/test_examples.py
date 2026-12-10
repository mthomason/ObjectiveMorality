# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run every checked-in documentation example from a copied project folder."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from morals import MoralEngineRunner, __version__, parse_case_document

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "docs" / "assets" / "examples"

# One tuple of stable lines for each runnable example. A version number is
# read from the package instead of frozen here, and a source revision is not
# asserted because it changes whenever an engine changes.
EXPECTED: dict[str, tuple[str, ...]] = {
	"add_case_full.py": (
		"Evaluation report: my_full_case",
		"Kantian: Permissible From Duty",
		"Comparison projection: NEUTRAL - Kantian",
		"Saved: my_full_case.json",
		"Reloaded report matches: True",
	),
	"add_case_json.py": (
		"Loaded: my_case.json",
		"Evaluation report: just_institution",
		"Rawlsian: Just Basic Structure",
		"Comparison projection: GOOD - Rawlsian",
	),
	"add_case_simple.py": (
		"Action: Returned a lost wallet with the cash still inside.",
		"Rossian: Not Overridden",
		"Comparison projection: GOOD - Rossian",
	),
	"add_framework.py": (
		"Evaluation report: returned_wallet",
		"Stoic Control: Virtuous",
		"Implementation: __main__:StoicControlEngine",
		"Canonical: False",
	),
	"analysis_acquisition.py": (
		"Minimax status: determined",
		"Minimax depth: 6",
		"Unconditional expected cost (exact): 67/32",
		"Probability one under the model: False",
		"Unconditional over admissible completions: False",
		"Scope: expected cost exists only under the named prior and cost model.",
	),
	"analysis_partial.py": (
		"Finite status: supported",
		"Completions: 48",
		"Determination: unconditional",
		"Claim strength: exhaustive_declared_domain",
		"Contradiction-in-will relevance: irrelevant_proven",
		"Scope: finite claims are exact only over the declared domain.",
	),
	"analysis_permissive.py": (
		"Leaf: kantian.maxim_fails_conception",
		"Complete: True",
		"Unconditional verdicts: ['IMPERMISSIBLE_PERFECT_DUTY']",
		"Maximal unconditional verdicts: ['IMPERMISSIBLE_PERFECT_DUTY']",
		"Scope: permissive sets cover the finite declared domain; maximality is "
		"claimed only when the examination completed.",
	),
	"analysis_profile.py": (
		"Determined status: determined",
		"Non-determined status: not_determined",
		"Distinct vectors: 2",
		"A profile is not a consensus, average, ranking, or aggregate verdict.",
	),
	"analysis_reasons.py": (
		"Reason target: IMPERMISSIBLE_PERFECT_DUTY",
		"Family: established_constraint",
		"Family: compatible_completion",
		"Hypothetical leaves: (none)",
		"Hypothetical leaves: kantian.motive",
		"Minimality: proven_minimal",
		"Scope: an established constraint reason uses supplied values; "
		"a compatible completion is hypothetical.",
	),
	"analysis_symbolic.py": (
		"Rawlsian finite status: supported",
		"Rawlsian symbolic status: unsupported",
		"Rawlsian proof complete: False",
		"Rawlsian claim strength: None",
		"Rawlsian unsupported reason: engine 'rawlsian' has no audited symbolic fragment",
		"Rawlsian strict determination: False",
		"Contractualist symbolic status: unsupported",
		"Contractualist unsupported reason: engine 'contractualist' has no audited "
		"symbolic fragment",
		"Scope: unsupported symbolic requests are not verdicts or proofs.",
	),
	"audit_replay.py": (
		f"Recorded engine version: {__version__}",
		"Fresh status match: True",
		"Fresh verdicts match: True",
		"Fresh strict match: True",
		"Edited status match: True",
		"Edited verdicts match: False",
		"Edited semantic match: False",
		"Scope: replay is reproducibility, not authentication.",
	),
	"cli_analyze.py": (
		"Text exit code: 0",
		"Text header: Moral sufficiency analysis: Historical reconstruction (hypothetical) "
		"of the 0.7 bundled case 'trolley_switch'",
		"Text reports unconditional determination: True",
		"JSON exit code: 0",
		"Document family: sufficiency",
		"Document schema: 1",
		"Engine determination: unconditional",
		"Reason families: 1",
		"Strict --require-determined exit code: 0",
		"Symbolic proof status: unsupported",
		"Symbolic unsupported reason: engine 'kantian' has no audited symbolic fragment",
		"Soft-exhaustion exit code: 0",
		"Soft-exhaustion terminated: True",
		"Soft-exhaustion kind: soft",
		"Scope: finite claims cover only the declared domain; symbolic claims cover "
		"only an audited fragment; budget counts are operations.",
	),
	"cli_batch.py": (
		"Export exit code: 0",
		"Batch exit code: 0",
		"Batch schema: 4",
		"Document family: keyed-batch",
		"Evaluated cases: 2",
		"Groups: 1",
		"Determined in group: 2",
		"Contractualist values: {'Unjustifiable': 1}",
	),
	"cli_compare.py": (
		"Export exit code: 0",
		"Compare exit code: 0",
		"Text header: Keyed comparison (schema version 4)",
		"Comparison schema: 4",
		"Document family: keyed-comparison",
		"Left case: coerced",
		"Right case: unforced",
		"Premise differences: 1",
		"Verdicts changed: 0",
		"Contractualist: Not_Applicable -> Unjustifiable",
	),
	"cli_run.py": (
		"Validate: contractualist_coerced_agreement: valid",
		"Validate exit code: 0",
		"Run exit code: 0",
		"Report schema: 2",
		"Document family: evaluation-report",
		"Case: contractualist_coerced_agreement",
		"Summary: 1 determined, 0 undetermined",
		"Contractualist: determined (Not Applicable)",
	),
	"cli_sweep.py": (
		"Sweep exit code: 0",
		"Sweep schema: 4",
		"Document family: keyed-sweep",
		"Swept premise: kantian.maxim_fails_conception",
		"Tested values: 2",
		"Verdict transitions: 1",
		"Core transitions: 1",
		"Conception false: Permissible_From_Inclination",
		"Conception true: Impermissible_Perfect_Duty",
		"Stable runs: 2",
	),
	"interactive_session.py": (
		"Interactive exit code: 0",
		"Question: Maxim fails contradiction in conception",
		"Recorded Maxim fails contradiction in conception: True",
		"Evaluation report: lying_case",
		"Kantian: Impermissible Perfect Duty",
		"Comparison projection: BAD - Kantian",
		"Saved case: interactive_case.json",
		"Saved report: interactive_case.report.md",
		"Saved profile: interactive:kantian",
		"Recorded premises: 1",
		"Run exit code: 0",
	),
	"engine_premise_view.py": (
		"View fields: within_control",
		"Contract premises: custom.within_control",
		"Evaluation report: chose_to_act",
		"Control Floor: Within Control",
		"Direct evaluate_case: Outside_Control",
	),
	"getting_started.py": (
		"Evaluation report: trolley_incomplete",
		"Ethics of Care: Uncaring - Harms or exploits relationships",
		"Not supplied (2 engines): Kantian, Rawlsian",
		"Scope case: rawlsian_out_of_scope",
		"Rawlsian status: undetermined",
		"Inapplicable premises: rawlsian.equal_basic_liberties",
		"Undetermined is not a neutral verdict.",
		"Readiness is not logical sufficiency.",
	),
	"guardrail.py": (
		"Authorized recipient (acct-1042): verified_authorized -> eligible; "
		"delivered=True (Rossian: Not Overridden)",
		"Known unauthorized recipient (ext-9931): known_unauthorized -> blocked; "
		"delivered=False (Rossian: Prima Facie Overridden)",
		"Unknown recipient (new-contact@example.com): unknown -> review; "
		"delivered=False (Rossian: Judgment Required)",
		"Outbox: ['RPT-001']",
		"Saved audit: report_audit.json",
	),
	"premise_contract.py": (
		"Case: trolley_incomplete",
		"kantian.maxim_fails_conception: exact",
		"Profile: kantian, rawlsian",
		"kantian.humanity_used_merely_as_means | required by: kantian",
		"rawlsian.best_alternative_least_advantaged_position | required by: rawlsian",
		"Absent premises remain unknown; no default is substituted.",
	),
	"profile_result.py": (
		"Family: profile-result 2",
		"Case label: trolley_incomplete",
		"Action: A bystander pulls a railway switch to divert a runaway trolley away "
		"from five people and onto a side track where it will kill one person.",
		"Ready (kantian): False",
		"Ready (ethics_of_care): True",
		"Kantian: undetermined (not a neutral verdict)",
		"Ethics of Care: determined (Uncaring)",
		"Rawlsian: undetermined (not a neutral verdict)",
		"Checks skipped: 4",
	),
	"released_shift.py": (
		"=== library_shift ===",
		"=== library_shift_released ===",
		"Rossian: Prima Facie Overridden",
		"Rossian: Not Overridden",
		"Comparison projection: BAD - Rossian",
		"Comparison projection: GOOD - Rossian",
	),
	"report_demo.py": (
		"=== Summary text ===",
		"Evaluation report: vaccine_share",
		"Kantian: Permissible From Duty",
		"Ubuntu: Harmonious",
		"Not supplied (1 engine): Confucian",
		"Stoic: Appropriate Action",
		"Comparison projection: GOOD - Stoic, Ubuntu; NEUTRAL - Kantian",
		"=== Full text ===",
		"Implementation: morals.philosophy.traditions.kantian:CorrectedKantianEngine",
		"=== Markdown (summary) ===",
		"## Evaluation report: vaccine_share",
		"=== JSON ===",
		'"document": "evaluation-report"',
	),
	"research_adapters.py": (
		"Comparison schema: 4",
		"Document family: keyed-comparison",
		"Selected engines: contractualist",
		"Premise differences: 1",
		"Verdicts changed: 0",
		"Judgment statuses: 1",
		"Sweep schema: 4",
		"Sweep points: 2",
		"Sweep status transitions: 1",
		"Sweep judgment statuses: inapplicable, determinate",
		"Batch schema: 4",
		"Batch evaluated: 2",
		"Batch groups: 1",
		"Batch determined: 2",
		"Batch non-determinate: 1",
	),
	"research_engines.py": (
		f"Engine version: {__version__}",
		"Ethics of Care: particular impact on the cared-for child:",
		"child served: CARING",
		"child harmed: UNCARING",
		"no impact entry: INSUFFICIENT_INFORMATION",
		"recorded zero impact: NEUTRAL",
		"Rawlsian: institutional basic-structure probes:",
		"just institution: JUST_BASIC_STRUCTURE",
		"difference-principle violation: VIOLATES_DIFFERENCE_PRINCIPLE",
		"outside the basic structure: undetermined",
		"noble indicators: NOBLE_VALUATION",
		"slave indicators: SLAVE_VALUATION",
		"unassessed indicators: undetermined",
		"undetermined: 28",
		"Scope: an undetermined engine is not a neutral verdict.",
	),
	"research_premises.py": (
		"Declared premise dependencies (canonical engine contracts):",
		"kantian: kantian.maxim_fails_conception",
		"rawlsian: rawlsian.equal_basic_liberties",
		"stoic: stoic.action_within_control",
		"Empty case over an explicit finite domain:",
		"completions: 96",
		"witnessed verdicts: IMPERMISSIBLE_IMPERFECT_DUTY, IMPERMISSIBLE_PERFECT_DUTY,",
		"Partial Kantian case (maxim fails conception) with reasons:",
		"determination: unconditional",
		"established_constraint: 1 reason(s)",
		"compatible_completion: 0 reason(s)",
		"Empty document under the canonical profile:",
		"Scope: a declared read set is not a sufficiency proof.",
	),
	"research_rossian.py": (
		f"Engine version: {__version__}",
		"empty duty lists: INSUFFICIENT_INFORMATION",
		"beneficence vs non-maleficence: PRIMA_FACIE_OVERRIDDEN",
		"fidelity vs self-improvement: NOT_OVERRIDDEN",
		"non-maleficence vs fidelity: JUDGMENT_REQUIRED",
		"missing violated degree: INSUFFICIENT_INFORMATION",
		"JUDGMENT_REQUIRED: 252",
		"NOT_OVERRIDDEN: 63",
		"PRIMA_FACIE_OVERRIDDEN: 63",
		"total: 378",
		"Overridden -> not overridden reversals: 0",
		"Scope: an unranked conflict is JUDGMENT_REQUIRED, not a moral tie.",
	),
	"research_utilitarian.py": (
		f"Engine version: {__version__}",
		"act 0, alternatives [-1], complete: OPTIMAL",
		"act 5, alternatives [6], partial: SUBOPTIMAL",
		"act 5, alternatives [4], partial: UNDETERMINED",
		"act 5, no alternatives, unspecified: UNDETERMINED",
		"Reversals as act utility rises: 0",
		"consequences.net_utility",
		"Scope: time horizon and net flourishing are not read by this rule.",
	),
	"study_case.py": (
		"Evaluation report: library_shift",
		"Rossian: Prima Facie Overridden",
		"Comparison projection: BAD - Rossian",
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


def test_every_python_example_has_expected_output() -> None:
	scripts = sorted(path.name for path in EXAMPLES.glob("*.py"))
	assert set(scripts) == set(EXPECTED), "A runnable example is missing from EXPECTED"


def test_every_example_runs_from_a_folder_with_spaces(tmp_path: Path) -> None:
	target = tmp_path / "a project folder with spaces"
	shutil.copytree(EXAMPLES, target, ignore=shutil.ignore_patterns("__pycache__"))

	outputs = {script: _run(script, target) for script in EXPECTED}
	for script, lines in EXPECTED.items():
		for line in lines:
			assert line in outputs[script], f"{script}: missing {line!r}\n{outputs[script]}"

	assert (target / "my_full_case.json").is_file()
	assert (target / "my_case.json").is_file()
	audit = json.loads((target / "report_audit.json").read_text(encoding="utf-8"))
	assert audit["schema_version"] == "4"
	assert audit["document"] == "keyed-audit"


def test_add_case_full_writes_a_reloadable_keyed_document(tmp_path: Path) -> None:
	target = tmp_path / "full case folder"
	shutil.copytree(EXAMPLES, target, ignore=shutil.ignore_patterns("__pycache__"))
	_run("add_case_full.py", target)
	saved = json.loads((target / "my_full_case.json").read_text(encoding="utf-8"))
	assert saved["format"] == "objective-morality-case"
	assert saved["version"] == "1"

	runner = MoralEngineRunner(select=["kantian"])
	loaded = parse_case_document(saved, runner.profile)
	assert loaded.case.label == "my_full_case"
	assert loaded.action == saved["action"]
	assert loaded.case.to_document()["premises"] == saved["premises"]
