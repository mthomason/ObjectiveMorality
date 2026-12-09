# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The one-shot command-line interface.

This module parses arguments and dispatches to small command functions. It is a
consumer of the engine, the schema validator, the result builder, and the replay
code; it does not re-implement any of them. Results go to standard output,
diagnostics go to standard error.

Exit codes: ``0`` for a valid evaluation (an unfavorable moral verdict or an
undetermined decision is still a valid outcome), ``1`` for invalid input or a
runtime error, and ``2`` for a usage error (argparse). Running the console
script ``morals`` and ``python -m morals`` behave identically.
"""

import argparse
import json
import os
import sys
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path
from typing import Any, Callable, Mapping, Optional, Sequence

from .._version import __version__
from ..adapters.assessment import (
	ASSESSMENT_FORMAT,
	ASSESSMENT_SCHEMA_VERSION,
	assessment_document_from_case,
	load_assessment_document,
	validate_assessment_for,
)
from ..adapters.batch import BatchItem, build_batch_document
from ..adapters.comparison import build_comparison_document
from ..adapters.declared_domains import FiniteDomainSource
from ..adapters.schema import build_case_schema, build_case_template, validate_case
from ..adapters.sufficiency import TerminationKind, analyze_sufficiency
from ..adapters.sufficiency_document import build_sufficiency_document
from ..adapters.sufficiency_inputs import (
	build_cost_model,
	build_explicit_domain_declarations,
	build_prior,
	build_research_preset_declarations,
	parse_budget_overrides,
)
from ..adapters.sweep import (
	SWEEP_MAX_EVALUATIONS,
	build_sweep_document,
	coerce_sweep_scalar,
	integer_sweep_values,
	sweep_leaf_kind,
)
from ..application.guardrail import replay_audit_file
from ..data.cases import load_bundled_case
from ..data.catalog import BUNDLED_CASES, PUBLIC_CASES
from ..philosophy.assessment import AssessedCase
from ..philosophy.contracts import EngineContract
from ..philosophy.engine import DecisionStatus
from ..philosophy.premises import MoralContext
from ..philosophy.registry import EngineSelectionError
from ..philosophy.runner import MoralEngineRunner
from . import reporting
from .demo import main as demo_main

# The packaged case directory is writable in an editable install. ``morals new``
# must never overwrite a case that ships with the package.
BUNDLED_CASES_DIRECTORY = Path(__file__).resolve().parents[1] / "data" / "cases"

# The default ceiling for a single sweep, smaller than the adapter's hard limit.
# A user can raise it with --max up to SWEEP_MAX_EVALUATIONS.
SWEEP_DEFAULT_MAX = 500


class UsageError(Exception):
	"""The arguments cannot be interpreted; this exits with code 2."""


class CommandError(Exception):
	"""A runtime failure; this exits with code 1 and carries optional details."""

	def __init__(self, message: str, errors: Optional[list[str]] = None) -> None:
		super().__init__(message)
		self.errors = errors


def _add_format_option(subparser: argparse.ArgumentParser, formats: tuple[str, ...]) -> None:
	subparser.add_argument(
		"-f",
		"--format",
		choices=formats,
		default="text",
		help="Output format (default: text).",
	)


def _add_output_option(subparser: argparse.ArgumentParser) -> None:
	subparser.add_argument(
		"-o",
		"--output",
		metavar="FILE",
		help="Write output to FILE instead of standard output.",
	)


def _add_engine_option(subparser: argparse.ArgumentParser) -> None:
	subparser.add_argument(
		"--engine",
		action="append",
		default=[],
		metavar="ID",
		help=(
			"Select an engine by stable ID or exact display name. "
			"Repeat the flag or use a comma-separated list."
		),
	)


def _add_input_options(subparser: argparse.ArgumentParser) -> None:
	subparser.add_argument(
		"input",
		nargs="?",
		metavar="INPUT",
		help="Case JSON file, or '-' for standard input.",
	)
	subparser.add_argument(
		"--case",
		metavar="NAME",
		help="Use a bundled public case by name (see 'morals cases').",
	)


def build_parser() -> argparse.ArgumentParser:
	"""Build the top-level parser and its subcommands."""
	parser = argparse.ArgumentParser(
		prog="morals",
		description=(
			"Evaluate a moral case with eight ethical traditions. "
			"Run 'morals --help' to list the commands."
		),
	)
	parser.add_argument(
		"--version",
		action="version",
		version=__version__,
		help="Show the installed version and exit.",
	)
	subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

	demo_parser = subparsers.add_parser("demo", help="Run the original nine demonstration cases.")
	_add_output_option(demo_parser)

	run_parser = subparsers.add_parser(
		"run",
		help="Evaluate one complete case or assessment document.",
		description=(
			"Evaluate a complete case or an assessment document. Without --engine, "
			"a complete case keeps the canonical eight-engine result document. "
			"--engine or an assessment document emits the profile-result document. "
			"An undetermined decision is a valid outcome and exits 0."
		),
	)
	_add_input_options(run_parser)
	run_parser.add_argument("--label", help="Name recorded for the case in the result.")
	_add_engine_option(run_parser)
	run_parser.add_argument(
		"--require-determined",
		action="store_true",
		help=(
			"Exit 1 if any selected engine is undetermined. The result document is "
			"still written. The default exits 0 for a valid evaluation."
		),
	)
	_add_format_option(run_parser, reporting.FORMATS)
	_add_output_option(run_parser)

	analyze_parser = subparsers.add_parser(
		"analyze",
		help=(
			"Run a finite sufficiency analysis with optional reasons, foil, and an "
			"explicit prior/cost model."
		),
		description=(
			"Analyse a complete case or an assessment document over declared finite "
			"premise domains. Without --domain or --preset, no unbounded slice is "
			"invented: engines whose premises have no finite contract domain are "
			"reported UNSUPPORTED. --reason computes sufficient reasons. --foil names "
			"the verdict to exclude (not a target) and implies reasons. --prior with "
			"--costs adds expected-cost evidence from that explicit model. An "
			"unsupported, inconsistent, conditional, or counterexample result is "
			"documented and exits 0 unless --require-determined is unmet or the shared "
			"budget terminates hard."
		),
	)
	_add_input_options(analyze_parser)
	analyze_parser.add_argument("--label", help="Name recorded as the action in the analysis.")
	_add_engine_option(analyze_parser)
	analyze_parser.add_argument(
		"--reason",
		action="store_true",
		help="Compute sufficient reason sets for a sole witnessed verdict.",
	)
	analyze_parser.add_argument(
		"--foil",
		metavar="VERDICT",
		help=(
			"Exclude this verdict and report foil reasons; names the foil to exclude, "
			"not a target. Requires one selected engine, implies --reason, and accepts "
			"the verdict values shown by 'morals engines'."
		),
	)
	domain_group = analyze_parser.add_mutually_exclusive_group()
	domain_group.add_argument(
		"--domain",
		metavar="FILE",
		help="Explicit finite-domain declaration JSON file.",
	)
	domain_group.add_argument(
		"--preset",
		choices=("research",),
		help="Use the labelled experimental research presets (never implicit).",
	)
	analyze_parser.add_argument(
		"--prior",
		metavar="FILE",
		help="Explicit prior document for expected cost (requires --costs and one engine).",
	)
	analyze_parser.add_argument(
		"--costs",
		metavar="FILE",
		help="Explicit query-cost document for expected cost (requires --prior and one engine).",
	)
	analyze_parser.add_argument(
		"--budget",
		action="append",
		default=[],
		metavar="NAME=VALUE",
		help=(
			"Override one resource cap; repeatable. Pools: completions, evaluations, "
			"validations, states, scans, candidates, reasons, forks, profile_evaluations."
		),
	)
	analyze_parser.add_argument(
		"--require-determined",
		action="store_true",
		help=(
			"Exit 1 unless every selected engine is unconditionally determined. The "
			"document is still written."
		),
	)
	_add_format_option(analyze_parser, reporting.FORMATS)
	_add_output_option(analyze_parser)

	validate_parser = subparsers.add_parser(
		"validate",
		help="Check a complete case or assessment without evaluating it.",
		description=(
			"Check structural validity and, with --engine or an assessment "
			"document, report each selected engine's readiness. A valid partial "
			"assessment may leave selected engines undetermined and still exit 0."
		),
	)
	_add_input_options(validate_parser)
	_add_engine_option(validate_parser)
	_add_format_option(validate_parser, ("text", "json"))
	_add_output_option(validate_parser)

	schema_parser = subparsers.add_parser("schema", help="Print the JSON Schema for a case input.")
	_add_output_option(schema_parser)

	requirements_parser = subparsers.add_parser(
		"requirements",
		help="Show the selected profile's premise requirements and interpretations.",
		description=(
			"Show the premises each selected engine reads, their types, domains, "
			"versions, semantic identities, and interpretations. Without --engine, "
			"the canonical eight-engine profile is shown. A declared requirement is "
			"not a claim of logical sufficiency."
		),
	)
	_add_engine_option(requirements_parser)
	_add_format_option(requirements_parser, reporting.FORMATS)
	_add_output_option(requirements_parser)

	replay_parser = subparsers.add_parser("replay", help="Replay and verify a saved audit record.")
	replay_parser.add_argument("path", metavar="FILE", help="Saved audit JSON file.")
	replay_parser.add_argument(
		"--allow-semantic-match",
		action="store_true",
		help=(
			"Accept matching verdicts, decision, profile, and policy when package "
			"version, source revision, or contract metadata has drifted. Strict "
			"matching remains the default."
		),
	)
	_add_format_option(replay_parser, reporting.FORMATS)
	_add_output_option(replay_parser)

	engines_parser = subparsers.add_parser(
		"engines", help="List canonical engines, identities, and premise counts."
	)
	_add_format_option(engines_parser, reporting.FORMATS)
	_add_output_option(engines_parser)

	cases_parser = subparsers.add_parser("cases", help="List the public bundled cases.")
	_add_format_option(cases_parser, reporting.FORMATS)
	_add_output_option(cases_parser)

	new_parser = subparsers.add_parser(
		"new", help="Write an editable case template or export a bundled case."
	)
	new_parser.add_argument(
		"--case",
		metavar="NAME",
		help="Start from a bundled public case (see 'morals cases').",
	)
	_add_output_option(new_parser)
	new_parser.add_argument(
		"--force",
		action="store_true",
		help="Replace an existing output file.",
	)

	compare_parser = subparsers.add_parser(
		"compare", help="Compare two cases, their premises, and their verdicts."
	)
	compare_parser.add_argument(
		"inputs",
		nargs="*",
		metavar="INPUT",
		help="Two case JSON files, or '-' for standard input.",
	)
	compare_parser.add_argument(
		"--case",
		dest="cases",
		action="append",
		default=[],
		metavar="NAME",
		help="Use a bundled public case; give it twice to compare two bundled cases.",
	)
	compare_parser.add_argument(
		"--label",
		dest="labels",
		action="append",
		default=[],
		metavar="TEXT",
		help="Label the left and right case, in that order.",
	)
	_add_engine_option(compare_parser)
	_add_format_option(compare_parser, reporting.FORMATS)
	_add_output_option(compare_parser)

	sweep_parser = subparsers.add_parser(
		"sweep", help="Vary one premise and report verdict stability across the tested values."
	)
	_add_input_options(sweep_parser)
	sweep_parser.add_argument(
		"--premise",
		required=True,
		metavar="PATH",
		help="Dotted premise path, e.g. consequences.net_utility.",
	)
	sweep_parser.add_argument(
		"--from",
		dest="from_value",
		type=int,
		metavar="N",
		help="Inclusive integer range start (use with --to and --step).",
	)
	sweep_parser.add_argument("--to", type=int, metavar="N", help="Inclusive integer range end.")
	sweep_parser.add_argument(
		"--step", type=int, metavar="N", help="Integer range step (a positive integer)."
	)
	sweep_parser.add_argument(
		"--values",
		metavar="LIST",
		help=(
			"Comma-separated values, e.g. false,true or SHORT,MEDIUM,LONG. "
			"For negative numbers use the form --values=-5,0,5."
		),
	)
	sweep_parser.add_argument("--label", help="Name recorded for the case in the result.")
	sweep_parser.add_argument(
		"--max",
		dest="max_evaluations",
		type=int,
		metavar="N",
		help=f"Evaluation cap (default {SWEEP_DEFAULT_MAX}, hard limit {SWEEP_MAX_EVALUATIONS}).",
	)
	_add_engine_option(sweep_parser)
	_add_format_option(sweep_parser, reporting.FORMATS)
	_add_output_option(sweep_parser)

	batch_parser = subparsers.add_parser(
		"batch", help="Evaluate many cases and aggregate the verdicts."
	)
	batch_parser.add_argument(
		"inputs",
		nargs="*",
		metavar="INPUT",
		help="Case JSON files, or '-' for standard input (at most once).",
	)
	batch_parser.add_argument(
		"--case",
		dest="cases",
		action="append",
		default=[],
		metavar="NAME",
		help="Add a bundled public case; repeatable.",
	)
	batch_parser.add_argument(
		"--bundled",
		action="store_true",
		help="Evaluate every bundled public case.",
	)
	_add_engine_option(batch_parser)
	_add_format_option(batch_parser, reporting.FORMATS)
	_add_output_option(batch_parser)

	return parser


def _paths_collide(first: Path, second: Path) -> bool:
	"""Return whether two paths refer to the same file, following aliases."""
	try:
		if first.resolve() == second.resolve():
			return True
	except OSError:
		pass
	try:
		return first.exists() and second.exists() and os.path.samefile(first, second)
	except OSError:
		return False


def _refuse_packaged_overwrite(output_path: Path) -> None:
	"""Refuse an output path that would replace a case shipped with the package."""
	conflict = _packaged_case_conflict(output_path)
	if conflict is not None:
		raise CommandError(f"Refusing to overwrite the packaged case {conflict}.")


def _write_output(text: str, output: Optional[str], input_paths: Sequence[Optional[Path]]) -> None:
	"""Write rendered output to standard output or to a guarded file.

	Every input path is protected, not only the first, so a two-input command
	cannot overwrite either source. A packaged case is protected from every
	output-producing command, not only ``morals new``.
	"""
	if output is None:
		sys.stdout.write(text)
		return
	output_path = Path(output)
	for input_path in input_paths:
		if input_path is not None and _paths_collide(output_path, input_path):
			raise CommandError(
				f"Refusing to overwrite the input file {input_path}; choose another --output."
			)
	_refuse_packaged_overwrite(output_path)
	try:
		output_path.write_text(text, encoding="utf-8")
	except OSError as error:
		raise CommandError(f"Could not write {output_path}: {error}") from error


def _parse_json(text: str, source: str) -> Any:
	"""Parse JSON text, turning a parse error into a clear runtime error."""
	try:
		return json.loads(text)
	except json.JSONDecodeError as error:
		raise CommandError(
			f"{source}: invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}"
		) from error
	except RecursionError as error:
		raise CommandError(f"{source}: the input is nested too deeply to parse.") from error
	except ValueError as error:
		# On Python 3.11 and later, json.loads raises ValueError when an integer
		# literal has more digits than the interpreter will convert. Catch it so
		# the command reports a parse error instead of a traceback.
		raise CommandError(f"{source}: a number is too large to parse.") from error


def _read_standard_input() -> str:
	"""Read standard input as strict UTF-8, turning decode errors into a message."""
	binary_buffer = getattr(sys.stdin, "buffer", None)
	if binary_buffer is not None:
		try:
			raw: bytes = binary_buffer.read()
		except OSError as error:
			raise CommandError(f"Could not read standard input: {error}") from error
		try:
			return raw.decode("utf-8")
		except UnicodeDecodeError as error:
			raise CommandError(f"standard input is not valid UTF-8: {error}") from error
	try:
		return sys.stdin.read()
	except UnicodeDecodeError as error:
		raise CommandError(f"standard input is not valid UTF-8: {error}") from error
	except OSError as error:
		raise CommandError(f"Could not read standard input: {error}") from error


def _load_file_input(source: str) -> tuple[str, Any, Optional[Path]]:
	"""Read one file or standard input and return its default label, data, and path."""
	if source == "-":
		return "stdin", _parse_json(_read_standard_input(), "standard input"), None
	input_path = Path(source)
	if not input_path.is_file():
		raise CommandError(f"Input file not found: {input_path}")
	try:
		text = input_path.read_text(encoding="utf-8")
	except UnicodeDecodeError as error:
		raise CommandError(f"{input_path} is not valid UTF-8: {error}") from error
	except OSError as error:
		raise CommandError(f"Could not read {input_path}: {error}") from error
	return input_path.stem, _parse_json(text, str(input_path)), input_path


def _read_case_document(
	args: argparse.Namespace, label_override: Optional[str]
) -> tuple[str, Any, Optional[Path]]:
	"""Resolve exactly one input source and return its label, data, and path."""
	if args.case is not None and args.input is not None:
		raise UsageError("Provide either an INPUT file or --case, not both.")
	if args.case is not None:
		if args.case not in PUBLIC_CASES:
			available = ", ".join(PUBLIC_CASES)
			raise CommandError(f"Unknown public case {args.case!r}. Available cases: {available}")
		label = label_override or args.case
		return label, load_bundled_case(args.case).to_dict(), None
	if args.input is None:
		raise UsageError(
			"A case input is required: give a JSON file, '-' for standard input, or --case NAME."
		)
	default_label, data, input_path = _load_file_input(args.input)
	label = label_override or default_label
	return label, data, input_path


def _engine_tokens(values: Sequence[str]) -> list[str]:
	"""Expand repeatable and comma-separated --engine values."""
	tokens: list[str] = []
	for value in values:
		for part in value.split(","):
			token = part.strip()
			if not token:
				raise UsageError("--engine values must not be empty.")
			tokens.append(token)
	return tokens


def _runner_for(tokens: Sequence[str]) -> MoralEngineRunner:
	"""Build a runner for the selected profile, or the default eight."""
	try:
		if tokens:
			return MoralEngineRunner(select=tokens)
		return MoralEngineRunner()
	except EngineSelectionError as error:
		raise CommandError(str(error)) from error
	except ValueError as error:
		# Premise contract conflicts and invalid selection inputs are user errors.
		raise CommandError(str(error)) from error


def _document_family(data: Any, source: str) -> str:
	"""Return 'assessment' or 'complete' without falling back silently."""
	if not isinstance(data, dict):
		return "complete"
	if "format" in data:
		if data.get("format") != ASSESSMENT_FORMAT:
			raise CommandError(
				f"{source}: unsupported document format {data.get('format')!r}; "
				f"expected {ASSESSMENT_FORMAT!r}."
			)
		if data.get("version") != ASSESSMENT_SCHEMA_VERSION:
			raise CommandError(
				f"{source}: unsupported assessment document version "
				f"{data.get('version')!r}; expected {ASSESSMENT_SCHEMA_VERSION!r}."
			)
		return "assessment"
	if "premises" in data:
		raise CommandError(
			f"{source}: a document with a 'premises' field must declare "
			f"format {ASSESSMENT_FORMAT!r} and version {ASSESSMENT_SCHEMA_VERSION!r}; "
			"refusing to treat it as a complete case."
		)
	return "complete"


def _source_name(input_path: Optional[Path]) -> str:
	return "standard input" if input_path is None else str(input_path)


def _read_side_document(source: str, option: str) -> tuple[Any, Path]:
	"""Read one analysis input document and return its parsed data and path."""
	if source == "-":
		raise UsageError(f"{option} takes a JSON file path, not standard input.")
	input_path = Path(source)
	if not input_path.is_file():
		raise CommandError(f"{option} file not found: {input_path}")
	try:
		text = input_path.read_text(encoding="utf-8")
	except UnicodeDecodeError as error:
		raise CommandError(f"{input_path} is not valid UTF-8: {error}") from error
	except OSError as error:
		raise CommandError(f"Could not read {input_path}: {error}") from error
	return _parse_json(text, str(input_path)), input_path


def _selected_engine_ids(tokens: Sequence[str], runner: MoralEngineRunner) -> list[str]:
	"""Resolve selected engine identities while preserving the caller's order.

	``MoralEngineRunner`` keeps its selection in registry order, but the analysis
	document preserves the order the caller gave. Default selection stays in
	canonical registry order because the caller gave no tokens.
	"""
	if not tokens:
		return list(runner.selected_engine_ids)
	identity_to_engine_id: dict[str, str] = {}
	for registration in runner.registrations:
		contract = registration.contract
		identity_to_engine_id[contract.engine_id] = contract.engine_id
		identity_to_engine_id[contract.display_name] = contract.engine_id
	selected: list[str] = []
	for token in tokens:
		engine_id = identity_to_engine_id.get(token)
		if engine_id is None:
			available = ", ".join(
				f"{registration.contract.engine_id} ({registration.contract.display_name})"
				for registration in runner.registrations
			)
			raise CommandError(
				f"Unknown engine {token!r}; available IDs (display names): {available}"
			)
		if engine_id in selected:
			raise CommandError(f"Engine {engine_id!r} is selected more than once.")
		selected.append(engine_id)
	return selected


def _contracts_for_selected(
	runner: MoralEngineRunner, engine_ids: Sequence[str]
) -> dict[str, EngineContract]:
	"""Return each selected engine's contract in selected order."""
	by_id = {
		registration.contract.engine_id: registration.contract
		for registration in runner.registrations
	}
	return {engine_id: by_id[engine_id] for engine_id in engine_ids}


def _result_exit_code(args: argparse.Namespace, result: Any) -> int:
	"""Return 1 only when strict determination was requested and is unmet."""
	if not args.require_determined:
		return 0
	undetermined = [
		decision.display_name
		for decision in result.decisions
		if decision.status is DecisionStatus.UNDETERMINED
	]
	return 1 if undetermined else 0


def _command_demo(args: argparse.Namespace) -> int:
	buffer = StringIO()
	with redirect_stdout(buffer):
		demo_main()
	_write_output(buffer.getvalue(), args.output, ())
	return 0


def _command_run(args: argparse.Namespace) -> int:
	label, data, input_path = _read_case_document(args, args.label)
	tokens = _engine_tokens(args.engine)
	family = _document_family(data, _source_name(input_path))
	if family == "complete":
		errors = validate_case(data)
		if errors:
			raise CommandError("The case is not valid.", errors)
		context = MoralContext.from_dict(data)
		if not tokens:
			runner = MoralEngineRunner()
			try:
				results = runner.run_engines(label, context)
			except ArithmeticError as error:
				# For example, an integer too large to convert to a float.
				raise CommandError(f"The case could not be evaluated: {error}") from error
			text = reporting.render_run(
				label, context, results, runner.consistency_log, args.format
			)
			_write_output(text, args.output, (input_path,))
			return 0
		runner = _runner_for(tokens)
		case = AssessedCase.from_context(context, label=label)
		try:
			result = runner.run_case(label, case)
		except ArithmeticError as error:
			raise CommandError(f"The case could not be evaluated: {error}") from error
		text = reporting.render_profile_result(result, args.format)
		_write_output(text, args.output, (input_path,))
		return _result_exit_code(args, result)

	runner = _runner_for(tokens)
	try:
		case = load_assessment_document(data, runner.profile)
	except (KeyError, TypeError, ValueError) as error:
		raise CommandError("The assessment document is not valid.", [str(error)]) from error
	actual_label = args.label or case.label or label
	if case.label != actual_label:
		case = replace(case, label=actual_label)
	try:
		result = runner.run_case(actual_label, case)
	except ArithmeticError as error:
		raise CommandError(f"The assessment could not be evaluated: {error}") from error
	text = reporting.render_profile_result(result, args.format)
	_write_output(text, args.output, (input_path,))
	return _result_exit_code(args, result)


def _load_analyzed_case(
	args: argparse.Namespace,
	family: str,
	label: str,
	data: Any,
	runner: MoralEngineRunner,
) -> tuple[str, AssessedCase]:
	"""Resolve the analysis action label and assessed case from either family."""
	if family == "complete":
		errors = validate_case(data)
		if errors:
			raise CommandError("The case is not valid.", errors)
		context = MoralContext.from_dict(data)
		action = args.label or label
		return action, AssessedCase.from_context(context, label=action)
	try:
		case = load_assessment_document(data, runner.profile)
	except (KeyError, TypeError, ValueError) as error:
		raise CommandError("The assessment document is not valid.", [str(error)]) from error
	action = args.label or case.label or label
	if case.label != action:
		case = replace(case, label=action)
	return action, case


def _command_analyze(args: argparse.Namespace) -> int:
	default_label, data, input_path = _read_case_document(args, None)
	tokens = _engine_tokens(args.engine)
	runner = _runner_for(tokens)
	engine_ids = _selected_engine_ids(tokens, runner)
	family = _document_family(data, _source_name(input_path))

	if (args.prior is None) != (args.costs is None):
		raise UsageError("--prior and --costs must be given together.")
	if (args.prior is not None or args.costs is not None) and len(engine_ids) != 1:
		raise UsageError("--prior and --costs require exactly one selected engine.")
	if args.foil is not None and len(engine_ids) != 1:
		raise UsageError("--foil requires exactly one selected engine.")
	try:
		budget = parse_budget_overrides(args.budget)
	except (TypeError, ValueError) as error:
		raise UsageError(str(error)) from error

	contracts = _contracts_for_selected(runner, engine_ids)
	declarations: Optional[Mapping[str, FiniteDomainSource]] = None
	domain_path: Optional[Path] = None
	prior_path: Optional[Path] = None
	costs_path: Optional[Path] = None
	if args.domain is not None:
		domain_document, domain_path = _read_side_document(args.domain, "--domain")
		try:
			declarations = build_explicit_domain_declarations(domain_document, contracts)
		except (TypeError, ValueError) as error:
			raise CommandError("The domain declaration is not valid.", [str(error)]) from error
	elif args.preset is not None:
		try:
			declarations = build_research_preset_declarations(engine_ids)
		except (TypeError, ValueError) as error:
			raise CommandError("The research preset is not available.", [str(error)]) from error

	prior = None
	cost_model = None
	if args.prior is not None and args.costs is not None:
		prior_document, prior_path = _read_side_document(args.prior, "--prior")
		cost_document, costs_path = _read_side_document(args.costs, "--costs")
		contract = contracts[engine_ids[0]]
		try:
			prior = build_prior(prior_document, contract)
		except (TypeError, ValueError) as error:
			raise CommandError("The prior document is not valid.", [str(error)]) from error
		try:
			cost_model = build_cost_model(cost_document, contract)
		except (TypeError, ValueError) as error:
			raise CommandError("The cost document is not valid.", [str(error)]) from error

	action, case = _load_analyzed_case(args, family, default_label, data, runner)
	try:
		analysis = analyze_sufficiency(
			action,
			case,
			engine_ids=engine_ids,
			declarations=declarations,
			include_reasons=bool(args.reason) or args.foil is not None,
			foil=args.foil,
			prior=prior,
			cost_model=cost_model,
			budget=budget,
		)
	except (KeyError, TypeError, ValueError) as error:
		raise CommandError(f"The sufficiency analysis could not be built: {error}") from error
	except ArithmeticError as error:
		raise CommandError(f"The sufficiency analysis could not be evaluated: {error}") from error

	document = build_sufficiency_document(analysis)
	text = reporting.render_analyze(analysis, document, args.format)
	_write_output(
		text,
		args.output,
		(input_path, domain_path, prior_path, costs_path),
	)
	if analysis.termination_kind is TerminationKind.HARD:
		return 1
	if args.require_determined and not analysis.strictly_determined:
		return 1
	return 0


def _command_validate(args: argparse.Namespace) -> int:
	label, data, input_path = _read_case_document(args, None)
	tokens = _engine_tokens(args.engine)
	family = _document_family(data, _source_name(input_path))
	if family == "complete" and not tokens:
		errors = validate_case(data)
		text = reporting.render_validation(label, errors, args.format)
		_write_output(text, args.output, (input_path,))
		return 0 if not errors else 1

	runner = _runner_for(tokens)
	if family == "complete":
		structural_errors = validate_case(data)
		if structural_errors:
			text = reporting.render_validation(
				label,
				structural_errors,
				args.format,
				document_family="complete-case",
				readiness={},
			)
			_write_output(text, args.output, (input_path,))
			return 1
		context = MoralContext.from_dict(data)
		document = assessment_document_from_case(AssessedCase.from_context(context, label=label))
		actual_label = label
	else:
		document = data
		document_label = data.get("label") if isinstance(data, dict) else None
		actual_label = (
			document_label if isinstance(document_label, str) and document_label else label
		)
	report = validate_assessment_for(
		document,
		list(runner.selected_engine_ids),
		contracts=runner.profile,
	)
	errors = report["errors"]
	text = reporting.render_validation(
		actual_label,
		errors,
		args.format,
		document_family=("complete-case" if family == "complete" else "assessment"),
		readiness=report["readiness"],
	)
	_write_output(text, args.output, (input_path,))
	return 0 if not errors else 1


def _command_schema(args: argparse.Namespace) -> int:
	text = reporting.render_json(build_case_schema())
	_write_output(text, args.output, ())
	return 0


def _command_replay(args: argparse.Namespace) -> int:
	audit_path = Path(args.path)
	if not audit_path.is_file():
		raise CommandError(f"Audit file not found: {audit_path}")
	try:
		report = replay_audit_file(str(audit_path))
	except (OSError, ValueError, KeyError, TypeError, ArithmeticError, RecursionError) as error:
		raise CommandError(f"Could not replay {audit_path}: {error}") from error
	text = reporting.render_replay(report, args.format)
	_write_output(text, args.output, (audit_path,))
	if report.strict_match:
		return 0
	if args.allow_semantic_match and report.semantic_match:
		sys.stderr.write(
			"warning: semantic match only; package version, source revision, or "
			"contract metadata has drifted from the record.\n"
		)
		return 0
	return 1


def _command_engines(args: argparse.Namespace) -> int:
	_write_output(reporting.render_engines(args.format), args.output, ())
	return 0


def _command_requirements(args: argparse.Namespace) -> int:
	tokens = _engine_tokens(args.engine)
	runner = _runner_for(tokens)
	text = reporting.render_requirements(runner.profile, args.format)
	_write_output(text, args.output, ())
	return 0


def _command_cases(args: argparse.Namespace) -> int:
	_write_output(reporting.render_cases(args.format), args.output, ())
	return 0


def _public_case_document(name: str) -> dict[str, Any]:
	"""Load one bundled public case as a JSON-ready dict."""
	if name not in PUBLIC_CASES:
		available = ", ".join(PUBLIC_CASES)
		raise CommandError(f"Unknown public case {name!r}. Available cases: {available}")
	return load_bundled_case(name).to_dict()


def _packaged_case_conflict(output_path: Path) -> Optional[Path]:
	"""Return the packaged case an output path would overwrite, if any.

	An editable install puts the case files in a writable directory, so a plain
	exclusive-create is not enough. Resolve aliases and compare with
	``os.path.samefile`` so a symbolic or hard link to a packaged case is caught.
	"""
	bundled_directory = BUNDLED_CASES_DIRECTORY.resolve()
	try:
		resolved_output = output_path.resolve()
	except OSError:
		resolved_output = output_path
	if resolved_output.parent == bundled_directory:
		return resolved_output
	if output_path.exists():
		for case_name in BUNDLED_CASES:
			case_path = BUNDLED_CASES_DIRECTORY / f"{case_name}.json"
			try:
				if case_path.exists() and os.path.samefile(output_path, case_path):
					return case_path
			except OSError:
				continue
	return None


def _command_new(args: argparse.Namespace) -> int:
	if args.case is not None:
		document = _public_case_document(args.case)
	else:
		document = build_case_template()
	text = reporting.render_json(document)
	if args.output is None:
		sys.stdout.write(text)
		return 0
	output_path = Path(args.output)
	_refuse_packaged_overwrite(output_path)
	try:
		if args.force:
			output_path.write_text(text, encoding="utf-8")
		else:
			# Exclusive creation refuses an existing file without a check-then-write
			# race, so the user's file is never clobbered by accident.
			with open(output_path, "x", encoding="utf-8") as handle:
				handle.write(text)
	except FileExistsError as error:
		raise CommandError(
			f"Refusing to overwrite existing file {output_path}; use --force to replace it."
		) from error
	except OSError as error:
		raise CommandError(f"Could not write {output_path}: {error}") from error
	return 0


def _read_comparison_inputs(
	args: argparse.Namespace,
) -> list[tuple[str, Any, Optional[Path]]]:
	"""Resolve the two comparison inputs to (label, data, path) entries.

	Exactly one form is accepted: two file inputs (with at most one standard
	input) or two bundled case names. Mixing them is a usage error, so the left
	and right sides are never ambiguous.
	"""
	file_inputs: list[str] = args.inputs
	case_inputs: list[str] = args.cases
	if file_inputs and case_inputs:
		raise UsageError("compare takes either two file inputs or two --case names, not a mixture.")
	if len(file_inputs) + len(case_inputs) != 2:
		raise UsageError("compare needs exactly two inputs: two files, or two --case names.")
	if len(args.labels) > 2:
		raise UsageError("compare accepts at most two --label values.")
	if file_inputs.count("-") > 1:
		raise UsageError("compare can read standard input for at most one input.")

	entries: list[tuple[str, Any, Optional[Path]]] = []
	if case_inputs:
		for name in case_inputs:
			entries.append((name, _public_case_document(name), None))
	else:
		for source in file_inputs:
			entries.append(_load_file_input(source))

	for index, label in enumerate(args.labels):
		default_label, data, input_path = entries[index]
		entries[index] = (label, data, input_path)
	return entries


def _command_compare(args: argparse.Namespace) -> int:
	entries = _read_comparison_inputs(args)
	contexts: list[tuple[str, MoralContext]] = []
	input_paths: list[Optional[Path]] = []
	for label, data, input_path in entries:
		errors = validate_case(data)
		if errors:
			raise CommandError(f"The case {label!r} is not valid.", errors)
		contexts.append((label, MoralContext.from_dict(data)))
		input_paths.append(input_path)
	tokens = _engine_tokens(args.engine)
	try:
		document = build_comparison_document(
			contexts[0][0],
			contexts[0][1],
			contexts[1][0],
			contexts[1][1],
			tokens or None,
		)
	except ValueError as error:
		raise CommandError(f"The comparison could not be built: {error}") from error
	except ArithmeticError as error:
		raise CommandError(f"The cases could not be evaluated: {error}") from error
	text = reporting.render_compare(document, args.format)
	_write_output(text, args.output, tuple(input_paths))
	return 0


def _resolve_sweep_values(args: argparse.Namespace, kind: str, cap: int) -> list[Any]:
	"""Turn the sweep flags into the ordered tested domain, enforcing the cap."""
	has_range = args.from_value is not None or args.to is not None or args.step is not None
	if args.values is not None:
		if has_range:
			raise UsageError("Give either --values or --from/--to/--step, not both.")
		tokens = args.values.split(",")
		if any(token.strip() == "" for token in tokens):
			raise UsageError("--values must be a comma-separated list with no empty entries.")
		values: list[Any] = []
		for token in tokens:
			try:
				values.append(coerce_sweep_scalar(kind, token))
			except ValueError as error:
				raise UsageError(str(error)) from error
		if len(values) > cap:
			raise UsageError(
				f"This sweep would run {len(values)} evaluations; the cap is {cap}. "
				f"Narrow the domain or raise --max."
			)
		return values

	if kind != "integer":
		raise UsageError(
			f"{kind} premises need --values; --from/--to/--step apply only to integers."
		)
	if args.from_value is None or args.to is None or args.step is None:
		raise UsageError("An integer sweep needs --from, --to, and --step, or --values.")
	if args.step <= 0:
		raise UsageError("--step must be a positive integer.")
	if args.from_value > args.to:
		raise UsageError("--from must be less than or equal to --to.")
	# Compute the size arithmetically; len(range(...)) can overflow for huge ranges.
	count = (args.to - args.from_value) // args.step + 1
	if count > cap:
		raise UsageError(
			f"This sweep would run {count} evaluations; the cap is {cap}. "
			f"Narrow the range, raise --step, or raise --max."
		)
	try:
		return integer_sweep_values(args.from_value, args.to, args.step)
	except ValueError as error:
		raise UsageError(str(error)) from error


def _command_sweep(args: argparse.Namespace) -> int:
	label, data, input_path = _read_case_document(args, args.label)
	errors = validate_case(data)
	if errors:
		raise CommandError("The case is not valid.", errors)
	try:
		kind = sweep_leaf_kind(args.premise)
	except ValueError as error:
		raise CommandError(str(error)) from error
	cap = args.max_evaluations if args.max_evaluations is not None else SWEEP_DEFAULT_MAX
	if cap < 1 or cap > SWEEP_MAX_EVALUATIONS:
		raise UsageError(f"--max must be between 1 and {SWEEP_MAX_EVALUATIONS}.")
	values = _resolve_sweep_values(args, kind, cap)
	tokens = _engine_tokens(args.engine)
	try:
		document = build_sweep_document(
			label,
			MoralContext.from_dict(data),
			args.premise,
			values,
			tokens or None,
		)
	except ValueError as error:
		raise CommandError(f"The sweep could not be built: {error}") from error
	except ArithmeticError as error:
		raise CommandError(f"The cases could not be evaluated: {error}") from error
	text = reporting.render_sweep(document, args.format)
	_write_output(text, args.output, (input_path,))
	return 0


def _validated_batch_item(label: str, source: str, data: Any) -> BatchItem:
	"""Validate one resolved case and return a batch item."""
	errors = validate_case(data)
	if errors:
		return {"label": label, "source": source, "errors": errors}
	return {"label": label, "source": source, "context": MoralContext.from_dict(data)}


def _read_batch_inputs(
	args: argparse.Namespace,
) -> tuple[list[BatchItem], list[Optional[Path]]]:
	"""Resolve every batch input into an item and collect the paths to protect."""
	bundled_names = list(PUBLIC_CASES) if args.bundled else []
	case_names = list(args.cases)
	file_sources = list(args.inputs)
	if not bundled_names and not case_names and not file_sources:
		raise UsageError(
			"batch needs at least one input: files, '-' for standard input, "
			"--case NAME, or --bundled."
		)
	if file_sources.count("-") > 1:
		raise UsageError("batch can read standard input for at most one input.")

	items: list[BatchItem] = []
	input_paths: list[Optional[Path]] = []
	available = ", ".join(PUBLIC_CASES)
	for name in bundled_names + case_names:
		if name not in PUBLIC_CASES:
			items.append(
				{
					"label": name,
					"source": name,
					"errors": [f"Unknown public case {name!r}. Available cases: {available}"],
				}
			)
			input_paths.append(None)
			continue
		items.append(_validated_batch_item(name, name, load_bundled_case(name).to_dict()))
		input_paths.append(None)

	for source in file_sources:
		if source == "-":
			try:
				label, data, _ = _load_file_input("-")
			except CommandError as error:
				items.append({"label": "stdin", "source": "stdin", "errors": [str(error)]})
			else:
				items.append(_validated_batch_item(label, "stdin", data))
			input_paths.append(None)
			continue
		path = Path(source)
		input_paths.append(path)
		try:
			label, data, _ = _load_file_input(source)
		except CommandError as error:
			items.append({"label": path.stem, "source": source, "errors": [str(error)]})
			continue
		items.append(_validated_batch_item(label, source, data))
	return items, input_paths


def _command_batch(args: argparse.Namespace) -> int:
	items, input_paths = _read_batch_inputs(args)
	tokens = _engine_tokens(args.engine)
	try:
		document = build_batch_document(items, tokens or None)
	except ValueError as error:
		raise CommandError(f"The batch could not be built: {error}") from error
	text = reporting.render_batch(document, args.format)
	_write_output(text, args.output, tuple(input_paths))
	summary = document["summary"]
	return 0 if summary["errors"] == 0 and summary.get("undetermined", 0) == 0 else 1


COMMANDS: dict[str, Callable[[argparse.Namespace], int]] = {
	"demo": _command_demo,
	"run": _command_run,
	"analyze": _command_analyze,
	"validate": _command_validate,
	"schema": _command_schema,
	"replay": _command_replay,
	"engines": _command_engines,
	"requirements": _command_requirements,
	"cases": _command_cases,
	"new": _command_new,
	"compare": _command_compare,
	"sweep": _command_sweep,
	"batch": _command_batch,
}


def _emit_error(args: argparse.Namespace, error: CommandError) -> None:
	"""Write a runtime error to standard error, as JSON when asked."""
	if getattr(args, "format", "text") == "json":
		document: dict[str, object] = {"error": str(error)}
		if error.errors:
			document["errors"] = error.errors
		sys.stderr.write(reporting.render_json(document))
	else:
		sys.stderr.write(f"error: {error}\n")
		for item in error.errors or []:
			sys.stderr.write(f"  - {item}\n")


def main(argv: Optional[list[str]] = None) -> int:
	"""Run the CLI and return a process exit code."""
	parser = build_parser()
	args = parser.parse_args(argv)
	if args.command is None:
		parser.print_help()
		return 0
	try:
		return COMMANDS[args.command](args)
	except UsageError as error:
		parser.error(str(error))
	except CommandError as error:
		_emit_error(args, error)
		return 1


if __name__ == "__main__":
	raise SystemExit(main())
