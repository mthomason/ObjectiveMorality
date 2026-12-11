# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""End-to-end checks for the ``morals analyze`` command."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

from morals import DEFAULT_ENGINE_REGISTRY

ROOT = Path(__file__).resolve().parents[1]

_SELF_COLLAPSE = "kantian.maxim_fails_conception"
_CONTRADICTION = "kantian.maxim_fails_will"
_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_RAWLSIAN_ENGINE = "rawlsian"
_RAWLSIAN_LEAST_ADVANTAGED = "rawlsian.least_advantaged_position"


def _run(
	arguments: list[str],
	stdin: Optional[str] = None,
	cwd: Optional[Path] = None,
) -> subprocess.CompletedProcess[str]:
	# These tests exercise the retained evidence sections. The command default
	# is now the concise summary, so ask for standard detail on text/Markdown
	# invocations unless the test chooses a format or detail explicitly.
	is_json = "json" in arguments and ("-f" in arguments or "--format" in arguments)
	if arguments and arguments[0] == "analyze" and not is_json and "--detail" not in arguments:
		arguments = [*arguments, "--detail", "standard"]
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	return subprocess.run(
		[sys.executable, "-m", "morals", *arguments],
		input=stdin,
		capture_output=True,
		text=True,
		cwd=str(cwd) if cwd is not None else None,
		env=environment,
		check=False,
	)


def _write(directory: Path, name: str, document: Any) -> Path:
	path = directory / name
	path.write_text(json.dumps(document), encoding="utf-8")
	return path


def _assessment(
	premises: dict[str, Any],
	label: str = "partial",
) -> dict[str, Any]:
	return {
		"format": "objective-morality-assessment",
		"version": "1",
		"label": label,
		"premises": premises,
	}


def _exact(value: Any) -> dict[str, Any]:
	return {"value": value}


def _domain_document(
	values: dict[str, Any],
	note: str = "",
) -> dict[str, Any]:
	return {
		"format": "objective-morality-domain",
		"version": "1",
		"values": values,
		"note": note,
		"order_sensitive": [],
	}


def _uniform_prior_document() -> dict[str, Any]:
	return {
		"format": "objective-morality-prior",
		"version": "1",
		"kind": "uniform",
	}


def _unit_cost_document() -> dict[str, Any]:
	return {
		"format": "objective-morality-costs",
		"version": "1",
		"kind": "unit",
	}


def _partial_kantian(directory: Path) -> Path:
	return _write(
		directory,
		"partial.json",
		_assessment({_SELF_COLLAPSE: _exact(True)}, label="partial kantian"),
	)


def _finite_kantian_domain(directory: Path) -> Path:
	return _write(
		directory,
		"domain.json",
		_domain_document(
			{
				_SELF_COLLAPSE: [True],
				_CONTRADICTION: [False, True],
			},
			note="kantian slice",
		),
	)


def test_default_engines_and_json_document_contract() -> None:
	completed = _run(["analyze", "--case", "trolley_switch", "-f", "json"])
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["document"] == "sufficiency"
	assert document["schema_version"] == "2"
	assert "trolley_switch" in document["action"]
	assert document["action"] != "trolley_switch"
	expected_ids = [registration.contract.engine_id for registration in DEFAULT_ENGINE_REGISTRY]
	assert document["selection"]["engine_ids"] == expected_ids
	assert [engine["id"] for engine in document["engines"]] == expected_ids
	assert len(document["engines"]) == len(expected_ids)
	assert any(engine["status"] == "supported" for engine in document["engines"])
	assert any(engine["status"] == "unsupported" for engine in document["engines"])
	assert document["budget"]["terminated"] is False


def test_assessment_label_and_caller_engine_order_are_preserved(tmp_path: Path) -> None:
	assessment = _write(
		tmp_path,
		"partial.json",
		_assessment({_SELF_COLLAPSE: _exact(True)}, label="assessment label"),
	)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"rawlsian",
			"--engine",
			"kantian",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["action"] == "assessment label"
	assert document["case"]["name"] == "assessment label"
	assert document["selection"]["engine_ids"] == ["rawlsian", "kantian"]
	assert [engine["id"] for engine in document["engines"]] == ["rawlsian", "kantian"]
	assert document["engines"][0]["status"] == "unsupported"
	assert document["engines"][1]["status"] == "supported"

	overridden = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--label",
			"override label",
			"-f",
			"json",
		]
	)
	assert overridden.returncode == 0, overridden.stderr
	assert json.loads(overridden.stdout)["action"] == "override label"


def test_combined_engine_tokens_preserve_caller_order(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian,rawlsian",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["selection"]["engine_ids"] == ["kantian", "rawlsian"]


def test_text_output_has_every_required_section(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	completed = _run(["analyze", str(assessment), "--engine", "kantian", "--reason"])
	assert completed.returncode == 0, completed.stderr
	text = completed.stdout
	required = (
		"Finite determination",
		"Declared reads:",
		"Completions:",
		"Failures:",
		"Witnessed verdicts",
		"Upper bound:",
		"Claim strength:",
		"Finite-scope caveat:",
		"Determined verdict:",
		"Implemented-rule gloss:",
		"Relevance",
		"Reasons",
		"established_constraint",
		"compatible_completion",
		"Foil",
		"Permissive",
		"Acquisition and expected cost",
		"Model: model-free minimax acquisition",
		"Expected cost:",
		"Symbolic proof",
		"Conclusion",
		"computationally determined",
		"Strict determination (--require-determined): met",
		"Status: supported (finite domain constructed",
		"Search outcome:",
		"Budget",
		"operation counts",
		"Profile",
		"not a consensus",
	)
	for phrase in required:
		assert phrase in text, phrase


def test_markdown_output_is_deterministic_and_labelled(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	completed = _run(
		["analyze", str(assessment), "--engine", "kantian", "--reason", "-f", "markdown"]
	)
	assert completed.returncode == 0, completed.stderr
	markdown = completed.stdout
	assert markdown.startswith("## Moral sufficiency analysis: partial kantian\n")
	assert "### Conclusion" in markdown
	assert "| Engine | Determination, judgment, and result |" in markdown
	assert "| Kantian | computationally determined" in markdown
	assert "**Strict determination (--require-determined): met" in markdown
	assert "### Engine: Kantian (`kantian`)" in markdown
	assert "#### Finite determination" in markdown
	assert "#### Verdict" in markdown
	assert "- Implemented-rule gloss:" in markdown
	assert "#### Reasons" in markdown
	assert "#### Foil" in markdown
	assert "#### Permissive" in markdown
	assert "#### Acquisition and expected cost" in markdown
	assert "#### Symbolic proof" in markdown
	assert "### Profile" in markdown
	assert "### Budget" in markdown
	assert "#### Budget" not in markdown
	second = _run(["analyze", str(assessment), "--engine", "kantian", "--reason", "-f", "markdown"])
	assert second.returncode == 0
	assert second.stdout == markdown


def test_json_is_the_full_versioned_document(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	completed = _run(["analyze", str(assessment), "--engine", "kantian", "-f", "json"])
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["document"] == "sufficiency"
	assert document["schema_version"] == "2"
	assert document["case"]["assessment"]["format"] == "objective-morality-assessment"
	assert document["engines"][0]["id"] == "kantian"
	assert "budget_usage" in document["engines"][0]
	assert "notes" in document
	assert document["strict_determination"]["satisfied"] is True
	assert document["strict_determination"]["undetermined_engine_ids"] == []


def test_explicit_domain_is_recorded_in_the_document(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	domain = _finite_kantian_domain(tmp_path)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(domain),
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	engine = json.loads(completed.stdout)["engines"][0]
	assert engine["domain"]["strategy"] == "explicit_finite"
	assert engine["domain"]["note"].startswith("kantian slice")
	assert engine["domain"]["values"] == {
		_SELF_COLLAPSE: [True],
		_CONTRADICTION: [False, True],
		"kantian.omission_fails_conception": [False, True],
		"kantian.humanity_used_merely_as_means": [False, True],
		"kantian.humanity_end_adopted": [False, True],
		"kantian.motive": ["DUTY", "INCLINATION", "SELF_INTEREST"],
	}
	assert engine["determination"] == "unconditional"

	text = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(domain),
		]
	)
	assert text.returncode == 0, text.stderr
	assert "Domain strategy: explicit_finite" in text.stdout
	assert "Declared finite values:" in text.stdout


def test_research_preset_is_selected_explicitly(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--preset",
			"research",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	engine = json.loads(completed.stdout)["engines"][0]
	assert engine["domain"]["strategy"] == "experimental_preset"
	assert "Experimental research preset" in engine["domain"]["note"]
	assert engine["domain"]["values"] is None
	assert engine["domain"]["sizes"][_SELF_COLLAPSE] == 2
	assert engine["domain"]["sizes"]["kantian.motive"] == 3
	assert engine["determination"] == "unconditional"


def test_research_preset_is_refused_for_an_engine_without_one() -> None:
	completed = _run(
		[
			"analyze",
			"--case",
			"trolley_switch",
			"--engine",
			"ethics_of_care",
			"--preset",
			"research",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 1
	assert "no research preset" in completed.stderr
	assert "explicit finite declaration" in completed.stderr


def test_prior_and_costs_add_expected_cost_evidence(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	prior = _write(tmp_path, "prior.json", _uniform_prior_document())
	costs = _write(tmp_path, "costs.json", _unit_cost_document())
	arguments = [
		"analyze",
		str(assessment),
		"--engine",
		"kantian",
		"--prior",
		str(prior),
		"--costs",
		str(costs),
	]
	completed = _run([*arguments, "-f", "json"])
	assert completed.returncode == 0, completed.stderr
	engine = json.loads(completed.stdout)["engines"][0]
	assert engine["expected_cost"] is not None
	assert engine["expected_cost_model"]["prior_implementation"] == "uniform"
	assert engine["expected_cost_model"]["cost_implementation"] == "unit"
	assert "probability_one_under_model" in engine["expected_cost"]
	assert "unconditional_over_admissible" in engine["expected_cost"]

	text = _run(arguments)
	assert text.returncode == 0, text.stderr
	assert "Expected cost model: explicit supplied prior and cost model." in text.stdout
	assert "Probability one under model:" in text.stdout
	assert "Probability caveat:" in text.stdout


def test_factorized_prior_document_runs_and_correlated_is_deferred(
	tmp_path: Path,
) -> None:
	assessment = _partial_kantian(tmp_path)
	costs = _write(
		tmp_path,
		"per_leaf_costs.json",
		{
			"format": "objective-morality-costs",
			"version": "1",
			"kind": "per_leaf",
			"costs": {
				_SELF_COLLAPSE: 1,
				_CONTRADICTION: 2,
				"kantian.omission_fails_conception": 1,
				"kantian.humanity_used_merely_as_means": 1,
				"kantian.humanity_end_adopted": 1,
				"kantian.motive": 1,
			},
		},
	)
	factorized = _write(
		tmp_path,
		"factorized.json",
		{
			"format": "objective-morality-prior",
			"version": "1",
			"kind": "factorized",
			"per_leaf": {
				_SELF_COLLAPSE: [{"value": True, "weight": 1}],
				_CONTRADICTION: [
					{"value": False, "weight": 1},
					{"value": True, "weight": 1},
				],
				"kantian.omission_fails_conception": [
					{"value": False, "weight": 1},
					{"value": True, "weight": 1},
				],
				"kantian.humanity_used_merely_as_means": [
					{"value": False, "weight": 1},
					{"value": True, "weight": 1},
				],
				"kantian.humanity_end_adopted": [
					{"value": False, "weight": 1},
					{"value": True, "weight": 1},
				],
				"kantian.motive": [
					{"value": "DUTY", "weight": 1},
					{"value": "INCLINATION", "weight": 1},
					{"value": "SELF_INTEREST", "weight": 1},
				],
			},
		},
	)
	factorized_result = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--prior",
			str(factorized),
			"--costs",
			str(costs),
			"-f",
			"json",
		]
	)
	assert factorized_result.returncode == 0, factorized_result.stderr
	factorized_engine = json.loads(factorized_result.stdout)["engines"][0]
	assert factorized_engine["expected_cost"] is not None
	assert factorized_engine["expected_cost_model"]["prior_implementation"] == "factorized"
	assert factorized_engine["expected_cost_model"]["cost_implementation"] == "per_leaf"

	correlated = _write(
		tmp_path,
		"correlated.json",
		{
			"format": "objective-morality-prior",
			"version": "1",
			"kind": "correlated",
			"leaves": [_SELF_COLLAPSE, _CONTRADICTION],
			"rows": [
				{
					"assignment": {_SELF_COLLAPSE: True, _CONTRADICTION: False},
					"weight": 1,
				},
				{
					"assignment": {_SELF_COLLAPSE: True, _CONTRADICTION: True},
					"weight": 1,
				},
			],
		},
	)
	correlated_result = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--prior",
			str(correlated),
			"--costs",
			str(costs),
			"-f",
			"json",
		]
	)
	assert correlated_result.returncode == 1
	assert "deferred to 0.8" in correlated_result.stderr
	assert correlated_result.stdout == ""


def test_budget_overrides_soft_hard_and_caps(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	soft = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--budget",
			"evaluations=0",
			"-f",
			"json",
		]
	)
	assert soft.returncode == 0, soft.stderr
	soft_document = json.loads(soft.stdout)
	assert soft_document["budget"]["terminated"] is True
	assert soft_document["budget"]["termination_kind"] == "soft"
	assert soft_document["budget"]["termination_reason"] == "evaluations"
	assert len(soft_document["engines"]) == 1
	soft_scan = soft_document["engines"][0]["scan"]
	assert soft_scan is not None
	assert soft_scan["status"] == "exhausted"
	assert soft_scan["evaluations"] == 0

	hard = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--budget",
			"completions=0",
			"-f",
			"json",
		]
	)
	assert hard.returncode == 1
	hard_document = json.loads(hard.stdout)
	assert hard_document["budget"]["terminated"] is True
	assert hard_document["budget"]["termination_kind"] == "hard"
	assert hard_document["not_examined_engine_ids"] == ["kantian"]

	capped = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--budget",
			"states=1000000",
			"-f",
			"json",
		]
	)
	assert capped.returncode == 0, capped.stderr
	assert json.loads(capped.stdout)["budget"]["caps"]["max_states"] == 1000000


def test_reason_and_foil_results_are_documented(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	reasons = _run(["analyze", str(assessment), "--engine", "kantian", "--reason", "-f", "json"])
	assert reasons.returncode == 0, reasons.stderr
	engine = json.loads(reasons.stdout)["engines"][0]
	establishments = {reason_set["establishment"] for reason_set in engine["sufficient_reasons"]}
	assert establishments == {"established_constraint", "compatible_completion"}

	partial_foil = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--foil",
			"IMPERMISSIBLE_PERFECT_DUTY",
			"-f",
			"json",
		]
	)
	assert partial_foil.returncode == 0, partial_foil.stderr
	engine = json.loads(partial_foil.stdout)["engines"][0]
	assert engine["foil_excluding"] is None
	assert engine["foil_note"] == (
		"Foil reasoning requires a complete point case; this assessment is partial."
	)

	text = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--foil",
			"IMPERMISSIBLE_PERFECT_DUTY",
		]
	)
	assert text.returncode == 0, text.stderr
	assert "Foil: unavailable for this result" in text.stdout


def test_invalid_foil_lists_the_available_verdicts(tmp_path: Path) -> None:
	help_text = _run(["analyze", "--help"])
	assert help_text.returncode == 0
	assert "the foil to exclude" in help_text.stdout
	assessment = _partial_kantian(tmp_path)
	completed = _run(["analyze", str(assessment), "--engine", "kantian", "--foil", "NOT_A_VERDICT"])
	assert completed.returncode == 1
	assert "expected one of:" in completed.stderr
	assert "IMPERMISSIBLE_PERFECT_DUTY" in completed.stderr
	assert "PERMISSIBLE_FROM_DUTY" in completed.stderr


def test_unreachable_and_unsupported_foils_do_not_crash(tmp_path: Path) -> None:
	both_false = _write(
		tmp_path,
		"both_false.json",
		_assessment(
			{
				_SELF_COLLAPSE: _exact(False),
				_CONTRADICTION: _exact(False),
				"kantian.omission_fails_conception": _exact(False),
				"kantian.humanity_used_merely_as_means": _exact(False),
				"kantian.humanity_end_adopted": _exact(True),
				"kantian.motive": _exact("DUTY"),
			},
			label="both false",
		),
	)
	domain = _write(
		tmp_path,
		"only_permissible.json",
		_domain_document(
			{
				_SELF_COLLAPSE: [False],
				_CONTRADICTION: [False],
				"kantian.omission_fails_conception": [False],
				"kantian.humanity_used_merely_as_means": [False],
				"kantian.humanity_end_adopted": [True],
				"kantian.motive": ["DUTY"],
			},
			note="only permissible",
		),
	)
	unreachable = _run(
		[
			"analyze",
			str(both_false),
			"--engine",
			"kantian",
			"--domain",
			str(domain),
			"--foil",
			"IMPERMISSIBLE_PERFECT_DUTY",
			"-f",
			"json",
		]
	)
	assert unreachable.returncode == 0, unreachable.stderr
	engine = json.loads(unreachable.stdout)["engines"][0]
	assert engine["foil_excluding"] is None
	assert "unreachable" in engine["foil_note"]

	empty = _write(
		tmp_path,
		"empty_rawlsian.json",
		_assessment({}, label="empty rawlsian"),
	)
	unsupported = _run(
		[
			"analyze",
			str(empty),
			"--engine",
			"rawlsian",
			"--foil",
			"VIOLATES_EQUAL_BASIC_LIBERTIES",
			"-f",
			"json",
		]
	)
	assert unsupported.returncode == 0, unsupported.stderr
	engine = json.loads(unsupported.stdout)["engines"][0]
	assert engine["status"] == "unsupported"
	assert engine["foil_excluding"] is None
	assert engine["foil_note"] is not None


def test_conclusions_cover_refused_symbolic_and_undetermined_cases(tmp_path: Path) -> None:
	symbolic = _write(
		tmp_path,
		"symbolic_conclusion.json",
		_assessment(
			{_RAWLSIAN_LEAST_ADVANTAGED: {"constraint": {"kind": "integer_range", "minimum": 0}}},
			label="symbolic conclusion",
		),
	)
	symbolic_text = _run(["analyze", str(symbolic), "--engine", _RAWLSIAN_ENGINE])
	assert symbolic_text.returncode == 0, symbolic_text.stderr
	assert "not determined; no finite analysis is available" in symbolic_text.stdout
	assert "Finite analysis unsupported" in symbolic_text.stdout
	assert "Strict determination (--require-determined): not met" in symbolic_text.stdout
	assert "by a complete symbolic proof" not in symbolic_text.stdout

	empty = _write(
		tmp_path,
		"undetermined_conclusion.json",
		_assessment({}, label="undetermined conclusion"),
	)
	undetermined_text = _run(["analyze", str(empty), "--engine", "kantian", "--reason"])
	assert undetermined_text.returncode == 0, undetermined_text.stderr
	assert "not determined; no unconditional verdict is established" in undetermined_text.stdout
	assert "Remaining uncertainty:" in undetermined_text.stdout
	assert "next model-free minimax question" in undetermined_text.stdout
	assert "Strict determination (--require-determined): not met" in undetermined_text.stdout


def test_require_determined_finite_symbolic_and_unmet(tmp_path: Path) -> None:
	finite_case = _write(
		tmp_path,
		"finite_rawlsian.json",
		_assessment(
			{
				"rawlsian.equal_basic_liberties": _exact(True),
				"rawlsian.fair_value_of_political_liberties": _exact(True),
				"rawlsian.fair_equality_of_opportunity": _exact(True),
				_RAWLSIAN_LEAST_ADVANTAGED: _exact(5),
				"rawlsian.best_alternative_least_advantaged_position": _exact(5),
			},
			label="finite rawlsian",
		),
	)
	finite = _run(
		[
			"analyze",
			str(finite_case),
			"--engine",
			_RAWLSIAN_ENGINE,
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert finite.returncode == 0, finite.stderr

	symbolic = _write(
		tmp_path,
		"symbolic.json",
		_assessment(
			{_RAWLSIAN_LEAST_ADVANTAGED: {"constraint": {"kind": "integer_range", "minimum": 0}}},
			label="symbolic rawlsian",
		),
	)
	symbolic_result = _run(
		[
			"analyze",
			str(symbolic),
			"--engine",
			_RAWLSIAN_ENGINE,
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert symbolic_result.returncode == 1
	symbolic_engine = json.loads(symbolic_result.stdout)["engines"][0]
	assert symbolic_engine["status"] == "unsupported"
	assert symbolic_engine["symbolic"] is None
	assert symbolic_engine["determination"] is None

	unmet = _run(
		[
			"analyze",
			str(_write(tmp_path, "empty.json", _assessment({}, label="empty kantian"))),
			"--engine",
			"kantian",
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert unmet.returncode == 1
	document = json.loads(unmet.stdout)
	assert document["document"] == "sufficiency"
	assert document["engines"][0]["determination"] == "not_determined"


def test_require_determined_rejects_a_symbolic_proof_outside_the_declared_domain(
	tmp_path: Path,
) -> None:
	assessment = _write(
		tmp_path,
		"exact_rawlsian.json",
		_assessment(
			{_RAWLSIAN_LEAST_ADVANTAGED: _exact(1)},
			label="exact rawlsian",
		),
	)
	domain = _write(
		tmp_path,
		"outside_domain.json",
		_domain_document(
			{_RAWLSIAN_LEAST_ADVANTAGED: [0, 2, 3]},
			note="incompatible exact value",
		),
	)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			_RAWLSIAN_ENGINE,
			"--domain",
			str(domain),
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 1
	engine = json.loads(completed.stdout)["engines"][0]
	assert engine["status"] == "unsupported"
	assert "outside the declared finite domain" in engine["reason"]
	assert engine["symbolic"] is None


def test_require_determined_rejects_a_symbolic_proof_with_an_empty_intersection(
	tmp_path: Path,
) -> None:
	assessment = _write(
		tmp_path,
		"constrained_rawlsian.json",
		_assessment(
			{_RAWLSIAN_LEAST_ADVANTAGED: {"constraint": {"kind": "integer_range", "minimum": 10}}},
			label="constrained rawlsian",
		),
	)
	domain = _write(
		tmp_path,
		"empty_domain.json",
		_domain_document(
			{_RAWLSIAN_LEAST_ADVANTAGED: [0, 1, 2]},
			note="empty intersection",
		),
	)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			_RAWLSIAN_ENGINE,
			"--domain",
			str(domain),
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 1
	engine = json.loads(completed.stdout)["engines"][0]
	assert engine["status"] == "inconsistent"
	assert "admits no value" in engine["reason"]
	assert engine["symbolic"] is None


def test_require_determined_rejects_an_incomplete_finite_scope(
	tmp_path: Path,
) -> None:
	assessment = _write(
		tmp_path,
		"compatible_rawlsian.json",
		_assessment(
			{_RAWLSIAN_LEAST_ADVANTAGED: _exact(1)},
			label="compatible rawlsian",
		),
	)
	domain = _write(
		tmp_path,
		"compatible_domain.json",
		_domain_document(
			{_RAWLSIAN_LEAST_ADVANTAGED: [0, 1, 2]},
			note="compatible values",
		),
	)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			_RAWLSIAN_ENGINE,
			"--domain",
			str(domain),
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 1
	engine = json.loads(completed.stdout)["engines"][0]
	assert engine["status"] == "unsupported"
	assert engine["symbolic"] is None
	assert engine["determination"] is None


def test_unsupported_analysis_is_documented_in_text(tmp_path: Path) -> None:
	empty = _write(
		tmp_path,
		"empty_rawlsian.json",
		_assessment({}, label="empty rawlsian"),
	)
	completed = _run(["analyze", str(empty), "--engine", "rawlsian"])
	assert completed.returncode == 0, completed.stderr
	text = completed.stdout
	assert "Status: unsupported" in text
	assert "No finite verdict" in text
	assert "not a verdict" in text
	assert "Remedy:" in text


def test_usage_errors_exit_two(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	domain = _finite_kantian_domain(tmp_path)
	prior = _write(tmp_path, "prior.json", _uniform_prior_document())
	costs = _write(tmp_path, "costs.json", _unit_cost_document())

	both_forms = _run(["analyze", str(assessment), "--case", "trolley_switch"])
	assert both_forms.returncode == 2

	domain_and_preset = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(domain),
			"--preset",
			"research",
		]
	)
	assert domain_and_preset.returncode == 2

	prior_only = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--prior",
			str(prior),
		]
	)
	assert prior_only.returncode == 2

	model_with_two = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"--prior",
			str(prior),
			"--costs",
			str(costs),
		]
	)
	assert model_with_two.returncode == 2

	foil_with_two = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--engine",
			"rawlsian",
			"--foil",
			"PERMISSIBLE_FROM_DUTY",
		]
	)
	assert foil_with_two.returncode == 2

	empty_engine = _run(["analyze", str(assessment), "--engine", ""])
	assert empty_engine.returncode == 2

	unknown_budget = _run(["analyze", str(assessment), "--engine", "kantian", "--budget", "nope=1"])
	assert unknown_budget.returncode == 2
	negative_budget = _run(
		["analyze", str(assessment), "--engine", "kantian", "--budget", "states=-1"]
	)
	assert negative_budget.returncode == 2
	duplicate_budget = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--budget",
			"states=1",
			"--budget",
			"states=2",
		]
	)
	assert duplicate_budget.returncode == 2
	unknown_preset = _run(["analyze", str(assessment), "--engine", "kantian", "--preset", "other"])
	assert unknown_preset.returncode == 2


def test_runtime_errors_exit_one(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	unknown_engine = _run(["analyze", str(assessment), "--engine", "not_an_engine"])
	assert unknown_engine.returncode == 1
	assert "Unknown engine" in unknown_engine.stderr

	unknown_case = _run(["analyze", "--case", "not_a_case"])
	assert unknown_case.returncode == 1

	invalid_assessment = _write(
		tmp_path,
		"invalid.json",
		{"format": "objective-morality-assessment", "version": "1", "premises": []},
	)
	invalid = _run(["analyze", str(invalid_assessment), "--engine", "kantian"])
	assert invalid.returncode == 1
	assert "not valid" in invalid.stderr

	bad_domain = _write(tmp_path, "bad_domain.json", {"format": "wrong"})
	bad_domain_result = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(bad_domain),
		]
	)
	assert bad_domain_result.returncode == 1
	assert "domain document" in bad_domain_result.stderr

	bad_prior = _write(tmp_path, "bad_prior.json", {"format": "wrong"})
	bad_prior_result = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--prior",
			str(bad_prior),
			"--costs",
			str(_write(tmp_path, "unit.json", _unit_cost_document())),
		]
	)
	assert bad_prior_result.returncode == 1
	assert "prior document" in bad_prior_result.stderr

	bad_costs = _write(tmp_path, "bad_costs.json", {"format": "wrong"})
	bad_cost_result = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--prior",
			str(_write(tmp_path, "uniform.json", _uniform_prior_document())),
			"--costs",
			str(bad_costs),
		]
	)
	assert bad_cost_result.returncode == 1
	assert "cost document" in bad_cost_result.stderr

	missing_output = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"-o",
			str(tmp_path / "missing" / "out.txt"),
		]
	)
	assert missing_output.returncode == 1
	assert "Could not write" in missing_output.stderr


def test_json_errors_use_the_existing_error_document(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	bad_domain = _write(tmp_path, "bad_domain.json", {"format": "wrong"})
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(bad_domain),
			"-f",
			"json",
		]
	)
	assert completed.returncode == 1
	error = json.loads(completed.stderr)
	assert error["error"] == "The domain declaration is not valid."
	assert error["errors"]


def test_output_cannot_overwrite_inputs_or_packaged_cases(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	domain = _finite_kantian_domain(tmp_path)
	overwrite_input = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(domain),
			"-o",
			str(assessment),
		]
	)
	assert overwrite_input.returncode == 1
	assert "Refusing to overwrite the input file" in overwrite_input.stderr

	overwrite_domain = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--domain",
			str(domain),
			"-o",
			str(domain),
		]
	)
	assert overwrite_domain.returncode == 1
	assert "Refusing to overwrite the input file" in overwrite_domain.stderr

	overwrite_packaged = _run(
		[
			"analyze",
			"--case",
			"trolley_switch",
			"--engine",
			"kantian",
			"-o",
			str(ROOT / "morals" / "data" / "cases_v2" / "trolley_switch.json"),
		]
	)
	assert overwrite_packaged.returncode == 1
	assert "Refusing to overwrite the packaged case" in overwrite_packaged.stderr


def test_output_file_receives_the_document(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	output = tmp_path / "analysis.json"
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"-f",
			"json",
			"-o",
			str(output),
		]
	)
	assert completed.returncode == 0, completed.stderr
	assert completed.stdout == ""
	document = json.loads(output.read_text(encoding="utf-8"))
	assert document["action"] == "partial kantian"


def test_non_determinate_not_assessed_is_not_a_determinate_judgment() -> None:
	"""A finite proof of NOT_ASSESSED is computational, not philosophical, determination."""
	completed = _run(
		[
			"analyze",
			"--case",
			"trolley_bridge_multitradition",
			"--engine",
			"aristotelian",
			"--preset",
			"research",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	engine = document["engines"][0]
	assert engine["determination"] == "unconditional"
	assert engine["established_verdict"] == "NOT_ASSESSED"
	assert engine["judgment_status"] == "insufficient_information"
	assert engine["judgment_determinate"] is False
	strict = document["strict_determination"]
	assert strict["satisfied"] is False
	assert strict["computational_satisfied"] is True
	assert strict["determinate_judgment_satisfied"] is False
	assert strict["non_determinate_judgment_engine_ids"] == ["aristotelian"]

	text = _run(
		[
			"analyze",
			"--case",
			"trolley_bridge_multitradition",
			"--engine",
			"aristotelian",
			"--preset",
			"research",
		]
	)
	assert text.returncode == 0
	assert "computationally determined NOT_ASSESSED" in text.stdout
	assert "not a determinate moral judgment" in text.stdout
	assert "Strict determination (--require-determined): not met" in text.stdout

	strict = _run(
		[
			"analyze",
			"--case",
			"trolley_bridge_multitradition",
			"--engine",
			"aristotelian",
			"--preset",
			"research",
			"--require-determined",
			"-f",
			"json",
		]
	)
	assert strict.returncode == 1
	error = json.loads(strict.stderr)
	assert error["error_type"] == "strict_determination"
	assert "aristotelian" in error["error"]
	assert json.loads(strict.stdout)["strict_determination"]["satisfied"] is False


def test_the_elementary_research_foil_completes_with_default_budgets() -> None:
	"""The documented Kantian foil example fits the bounded default caps."""
	completed = _run(
		[
			"analyze",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian",
			"--preset",
			"research",
			"--foil",
			"PERMISSIBLE_FROM_DUTY",
			"-f",
			"json",
		]
	)
	assert completed.returncode == 0, completed.stderr
	document = json.loads(completed.stdout)
	assert document["budget"]["terminated"] is False
	assert document["engines"][0]["foil_excluding"]["foil"] == "PERMISSIBLE_FROM_DUTY"
	assert document["budget"]["usage"]["candidates"] < document["budget"]["caps"]["max_candidates"]
	assert document["budget"]["usage"]["scans"] < document["budget"]["caps"]["max_scans"]

	exhausted = _run(
		[
			"analyze",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian",
			"--preset",
			"research",
			"--foil",
			"PERMISSIBLE_FROM_DUTY",
			"--budget",
			"candidates=1",
		]
	)
	assert exhausted.returncode == 0
	assert "--budget candidates=" in exhausted.stdout


def test_summary_shows_explicitly_requested_reasons(tmp_path: Path) -> None:
	assessment = _partial_kantian(tmp_path)
	completed = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--reason",
			"--detail",
			"summary",
		]
	)
	assert completed.returncode == 0, completed.stderr
	flat = " ".join(completed.stdout.split())
	assert "Reasons (--reason)" in completed.stdout
	assert (
		"sufficient reason (proven inclusion-minimal; established; unconditional;"
		" exhaustive over the declared finite domain)" in flat
	)
	assert "kantian.maxim_fails_conception = true" in completed.stdout
	assert "1 more reason family not shown; full evidence: --detail standard." in flat

	markdown = _run(
		[
			"analyze",
			str(assessment),
			"--engine",
			"kantian",
			"--reason",
			"--detail",
			"summary",
			"-f",
			"markdown",
		]
	)
	assert markdown.returncode == 0, markdown.stderr
	assert "### Reasons (`--reason`)" in markdown.stdout
	assert "kantian.maxim_fails_conception = true" in markdown.stdout


def test_summary_shows_requested_foil_without_implying_reasons_were_requested() -> None:
	completed = _run(
		[
			"analyze",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian",
			"--preset",
			"research",
			"--foil",
			"PERMISSIBLE_FROM_DUTY",
			"--detail",
			"summary",
		]
	)
	assert completed.returncode == 0, completed.stderr
	flat = " ".join(completed.stdout.split())
	assert "Foil (--foil)" in completed.stdout
	assert "Reasons (--reason)" not in completed.stdout
	assert "foil PERMISSIBLE_FROM_DUTY; reachability reachable (witnessed)" in flat
	assert (
		"foil-excluding reason (proven inclusion-minimal; excludes foil unconditionally;"
		" exhaustive over the declared finite domain)" in flat
	)
	assert "kantian.humanity_used_merely_as_means = true" in completed.stdout
	assert "1 more foil-excluding reason not shown; full evidence: --detail standard." in flat


def test_summary_without_requested_reasons_or_foil_has_no_requested_sections() -> None:
	completed = _run(
		[
			"analyze",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian",
			"--preset",
			"research",
			"--detail",
			"summary",
		]
	)
	assert completed.returncode == 0, completed.stderr
	assert "Reasons (--reason)" not in completed.stdout
	assert "Foil (--foil)" not in completed.stdout


def test_requested_summary_does_not_invent_reasons_for_unsupported_or_partial_search(
	tmp_path: Path,
) -> None:
	unsupported = _run(
		[
			"analyze",
			"--case",
			"rawlsian_out_of_scope",
			"--engine",
			"rawlsian",
			"--preset",
			"research",
			"--reason",
			"--detail",
			"summary",
		]
	)
	assert unsupported.returncode == 0, unsupported.stderr
	flat = " ".join(unsupported.stdout.split())
	assert "finite analysis is unsupported; no reasons were established" in flat
	assert "sufficient reason (" not in unsupported.stdout

	budget_limited = _run(
		[
			"analyze",
			"--case",
			"trolley_fat_man",
			"--engine",
			"kantian",
			"--preset",
			"research",
			"--reason",
			"--budget",
			"evaluations=0",
			"--detail",
			"summary",
		]
	)
	assert budget_limited.returncode == 0, budget_limited.stderr
	flat = " ".join(budget_limited.stdout.split())
	assert "no sufficient reason was retained" in flat
	assert "not reached before termination" in flat

	foil_unavailable = _run(
		[
			"analyze",
			str(_partial_kantian(tmp_path)),
			"--engine",
			"kantian",
			"--foil",
			"IMPERMISSIBLE_PERFECT_DUTY",
			"--detail",
			"summary",
		]
	)
	assert foil_unavailable.returncode == 0, foil_unavailable.stderr
	assert "unavailable" in foil_unavailable.stdout


def test_requested_analysis_json_is_identical_across_detail_levels() -> None:
	for operation in (["--reason"], ["--foil", "PERMISSIBLE_FROM_DUTY"]):
		documents: list[str] = []
		for detail in ("summary", "standard", "verbose"):
			completed = _run(
				[
					"analyze",
					"--case",
					"trolley_fat_man",
					"--engine",
					"kantian",
					"--preset",
					"research",
					*operation,
					"-f",
					"json",
					"--detail",
					detail,
				]
			)
			assert completed.returncode == 0, completed.stderr
			documents.append(completed.stdout)
		assert documents[0] == documents[1] == documents[2]
