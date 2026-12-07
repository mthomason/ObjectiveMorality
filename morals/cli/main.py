# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The one-shot command-line interface.

This module parses arguments and dispatches to small command functions. It is a
consumer of the engine, the schema validator, the result builder, and the replay
code; it does not re-implement any of them. Results go to standard output,
diagnostics go to standard error.

Exit codes: ``0`` for success (an unfavorable moral verdict is still success),
``1`` for a runtime error, and ``2`` for a usage error (argparse). Running the
console script ``morals`` and ``python -m morals`` behave identically.
"""

import argparse
import json
import os
import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from .._version import __version__
from ..adapters.batch import BatchItem, build_batch_document
from ..adapters.comparison import build_comparison_document
from ..adapters.schema import build_case_schema, build_case_template, validate_case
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
from ..philosophy.premises import MoralContext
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
		"run", help="Evaluate one case and print the eight verdicts."
	)
	_add_input_options(run_parser)
	run_parser.add_argument("--label", help="Name recorded for the case in the result.")
	_add_format_option(run_parser, reporting.FORMATS)
	_add_output_option(run_parser)

	validate_parser = subparsers.add_parser(
		"validate", help="Check a case's inputs without evaluating them."
	)
	_add_input_options(validate_parser)
	_add_format_option(validate_parser, ("text", "json"))
	_add_output_option(validate_parser)

	schema_parser = subparsers.add_parser("schema", help="Print the JSON Schema for a case input.")
	_add_output_option(schema_parser)

	replay_parser = subparsers.add_parser("replay", help="Replay and verify a saved audit record.")
	replay_parser.add_argument("path", metavar="FILE", help="Saved audit JSON file.")
	_add_format_option(replay_parser, reporting.FORMATS)
	_add_output_option(replay_parser)

	engines_parser = subparsers.add_parser(
		"engines", help="List the eight engines and their verdict values."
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
		"compare", help="Compare two cases, their premises, and their eight verdicts."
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


def _command_demo(args: argparse.Namespace) -> int:
	buffer = StringIO()
	with redirect_stdout(buffer):
		demo_main()
	_write_output(buffer.getvalue(), args.output, ())
	return 0


def _command_run(args: argparse.Namespace) -> int:
	label, data, input_path = _read_case_document(args, args.label)
	errors = validate_case(data)
	if errors:
		raise CommandError("The case is not valid.", errors)
	context = MoralContext.from_dict(data)
	runner = MoralEngineRunner()
	try:
		results = runner.run_engines(label, context)
	except ArithmeticError as error:
		# For example, an integer too large to convert to a float.
		raise CommandError(f"The case could not be evaluated: {error}") from error
	text = reporting.render_run(label, context, results, runner.consistency_log, args.format)
	_write_output(text, args.output, (input_path,))
	return 0


def _command_validate(args: argparse.Namespace) -> int:
	label, data, input_path = _read_case_document(args, None)
	errors = validate_case(data)
	text = reporting.render_validation(label, errors, args.format)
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
	return 0 if report.all_match else 1


def _command_engines(args: argparse.Namespace) -> int:
	_write_output(reporting.render_engines(args.format), args.output, ())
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
	try:
		document = build_comparison_document(
			contexts[0][0], contexts[0][1], contexts[1][0], contexts[1][1]
		)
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
	try:
		document = build_sweep_document(label, MoralContext.from_dict(data), args.premise, values)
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
	document = build_batch_document(items)
	text = reporting.render_batch(document, args.format)
	_write_output(text, args.output, tuple(input_paths))
	return 0 if document["summary"]["errors"] == 0 else 1


COMMANDS: dict[str, Callable[[argparse.Namespace], int]] = {
	"demo": _command_demo,
	"run": _command_run,
	"validate": _command_validate,
	"schema": _command_schema,
	"replay": _command_replay,
	"engines": _command_engines,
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
