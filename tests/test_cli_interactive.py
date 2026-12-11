# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The interactive authoring flow, driven in process by a scripted prompter."""

import json
import os
import sys
from pathlib import Path
from typing import Any, Sequence

import pytest
from scripted_prompting import ScriptedPrompter, check_all, choose

from morals.cli import interactive as interaction
from morals.cli.interactive import (
	EXIT_CANCELLED,
	InteractiveError,
	InteractiveOptions,
	run_interactive,
)
from morals.cli.main import main
from morals.cli.prompting import (
	MISSING_QUESTIONARY_MESSAGE,
	NON_TTY_MESSAGE,
	Choice,
	InteractiveCancelled,
	PlainPrompter,
	QuestionaryPrompter,
	build_prompter,
	questionary_importable,
	validate_integer_text,
)

PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def _work_directory(tmp_path: Path) -> Path:
	directory = tmp_path / "case folder with a space"
	directory.mkdir()
	return directory


def _read_json(path: Path) -> dict[str, Any]:
	data = json.loads(path.read_text(encoding="utf-8"))
	assert isinstance(data, dict)
	return data


def test_a_complete_interactive_session_saves_case_and_report(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "lying_case.json"
	script = ScriptedPrompter(
		[
			"A doctor considers lying to a patient to obtain consent.",
			"lying_case",
			choose("true"),
			choose(interaction.ACTION_SAVE),
			choose("yes"),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["format"] == "objective-morality-case"
	assert document["profile"] == "interactive:kantian"
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": True}
	report_path = work / "lying_case.report.md"
	assert report_path.is_file()
	report = report_path.read_text(encoding="utf-8")
	assert "Evaluation report: lying_case" in report
	assert "Impermissible Perfect Duty" in report
	assert any("Saved case:" in notice for notice in script.notices)


def test_answering_no_records_false_rather_than_true(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "false_case.json"
	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"false_case",
			choose("false"),
			choose(interaction.ACTION_FINISH),
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": False}


def test_back_navigation_revises_the_previous_answer(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "utilitarian_case.json"
	script = ScriptedPrompter(
		[
			"An administrator chooses between two policies.",
			"utilitarian_case",
			choose("COMPLETE"),
			choose(interaction.ACTION_BACK),
			choose("PARTIAL"),
			choose("TOTAL"),
			choose(interaction.ACTION_SKIP),
			choose(interaction.ACTION_ANSWER),
			0,
			choose(interaction.ACTION_SKIP),
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(
		output=str(case_path),
		engine_tokens=("utilitarian",),
	)
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["premises"]["utilitarian.comparison_completeness"] == {"value": "PARTIAL"}
	assert document["premises"]["utilitarian.aggregation_rule"] == {"value": "TOTAL"}
	assert document["premises"]["consequences.net_utility"] == {"value": 0}
	assert "utilitarian.value_theory" not in document["premises"]
	assert "utilitarian.alternative_utilities" not in document["premises"]


def test_text_and_integer_list_controls_are_recorded(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "contractualist_case.json"
	script = ScriptedPrompter(
		[
			"An agency considers a policy that benefits the agent but burdens others.",
			"contractualist_case",
			choose("true"),
			choose("true"),
			choose("true"),
			choose(interaction.ACTION_ANSWER),
			"Permit the action whenever it benefits the agent.",
			choose(interaction.ACTION_ANSWER),
			"Permit the action only with the affected people's consent.",
			choose(interaction.ACTION_ADD),
			2,
			choose(interaction.ACTION_ADD),
			3,
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_ADD),
			1,
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_CHOOSE),
			check_all("PERSONAL_COMPLAINT"),
			choose(interaction.ACTION_CHOOSE),
			check_all("REASONABLE_BASIS"),
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(
		output=str(case_path),
		engine_tokens=("contractualist",),
	)
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["premises"]["contractualist.principle"] == {
		"value": "Permit the action whenever it benefits the agent."
	}
	assert document["premises"]["contractualist.objection_burdens"] == {"value": [2, 3]}
	assert document["premises"]["contractualist.alternative_burdens"] == {"value": [1]}
	assert document["premises"]["contractualist.standing"] == {"value": ["PERSONAL_COMPLAINT"]}


def test_mapping_and_enum_list_controls_are_recorded(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "rossian_mapping.json"
	script = ScriptedPrompter(
		[
			"A friend asks for help while a promise is due.",
			"rossian_mapping",
			choose(interaction.ACTION_CHOOSE),
			check_all("FIDELITY"),
			choose(interaction.ACTION_CHOOSE),
			check_all("BENEFICENCE"),
			choose(interaction.ACTION_ADD),
			choose("FIDELITY"),
			choose("MODERATE"),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_ADD),
			choose("BENEFICENCE"),
			choose("MODERATE"),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("rossian",))
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["premises"]["duty_assessment.duties_upheld"] == {"value": ["FIDELITY"]}
	assert document["premises"]["rossian.upheld_degrees"] == {"value": {"FIDELITY": "MODERATE"}}
	assert document["premises"]["rossian.violated_degrees"] == {
		"value": {"BENEFICENCE": "MODERATE"}
	}


def test_a_non_determinate_result_is_not_presented_as_a_determinate_judgment(
	tmp_path: Path,
) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "rossian_empty.json"
	script = ScriptedPrompter(
		[
			"A case with no duties and no degrees.",
			"rossian_empty",
			choose(interaction.ACTION_EMPTY),
			choose(interaction.ACTION_EMPTY),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_EMPTY),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_EMPTY),
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("rossian",))
	assert run_interactive(options, script) == 0
	status = " ".join("\n".join(script.notices).split())
	assert "non-determinate result" in status
	assert "Insufficient Information" in status or "insufficient information" in status


def test_constrained_range_and_inapplicable_reason_are_recorded(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "rawlsian_case.json"
	script = ScriptedPrompter(
		[
			"A city chooses between two school-funding rules.",
			"rawlsian_case",
			choose("true"),
			choose("true"),
			choose("true"),
			choose(interaction.ACTION_RANGE),
			10,
			20,
			choose(interaction.ACTION_INAPPLICABLE),
			"There is no feasible alternative arrangement in this case.",
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("rawlsian",))
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["premises"]["rawlsian.least_advantaged_position"] == {
		"constraint": {"kind": "integer_range", "minimum": 10, "maximum": 20}
	}
	assert document["premises"]["rawlsian.best_alternative_least_advantaged_position"] == {
		"inapplicable": "There is no feasible alternative arrangement in this case."
	}


def test_review_answers_lists_recorded_and_skipped_premises(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "review_case.json"
	script = ScriptedPrompter(
		[
			"A neighbour considers breaking a promise.",
			"review_case",
			choose("true"),
			choose(interaction.ACTION_REVIEW),
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	review = "\n".join(script.notices)
	assert "Recorded answers (1)" in review
	assert "Maxim fails contradiction in conception - Yes" in review
	assert "kantian.maxim_fails_conception" in review


def test_review_shows_a_constrained_answer_as_a_range(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "range_review.json"
	script = ScriptedPrompter(
		[
			"A city chooses a school-funding rule.",
			"range_review",
			choose("true"),
			choose("true"),
			choose("true"),
			choose(interaction.ACTION_RANGE),
			10,
			20,
			choose(interaction.ACTION_FINISH),
			choose(interaction.ACTION_REVIEW),
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("rawlsian",))
	assert run_interactive(options, script) == 0
	review = "\n".join(script.notices)
	assert "any integer from 10 to 20" in review


def test_unanswered_boolean_and_enum_questions_highlight_skip() -> None:
	boolean_script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"boolean_default",
			InteractiveCancelled(),
		]
	)
	assert (
		run_interactive(
			InteractiveOptions(engine_tokens=("kantian",)),
			boolean_script,
		)
		== EXIT_CANCELLED
	)
	assert boolean_script.select_defaults[0] == interaction.ACTION_SKIP

	enum_script = ScriptedPrompter(
		[
			"An administrator chooses between two policies.",
			"enum_default",
			InteractiveCancelled(),
		]
	)
	assert (
		run_interactive(
			InteractiveOptions(engine_tokens=("utilitarian",)),
			enum_script,
		)
		== EXIT_CANCELLED
	)
	assert enum_script.select_defaults[0] == interaction.ACTION_SKIP


def test_revising_an_exact_answer_highlights_the_current_value() -> None:
	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"revise_default",
			choose("true"),
			choose(interaction.ACTION_REVISE),
			choose("kantian.maxim_fails_conception"),
			choose("false"),
			choose(interaction.ACTION_QUIT),
		]
	)
	assert (
		run_interactive(
			InteractiveOptions(engine_tokens=("kantian",)),
			script,
		)
		== 0
	)
	assert script.select_defaults[3] == "true"


def test_revising_an_inapplicable_answer_reuses_the_reason(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	reason = "The case does not report the agent's motive."
	case_path = work / "inapplicable_default.json"
	case_path.write_text(
		json.dumps(
			{
				"format": "objective-morality-case",
				"version": "1",
				"label": "inapplicable_default",
				"action": "A case with no reported motive.",
				"premises": {
					"kantian.maxim_fails_conception": {"value": False},
					"kantian.maxim_fails_will": {"value": False},
					"kantian.omission_fails_conception": {"value": False},
					"kantian.humanity_used_merely_as_means": {"value": False},
					"kantian.humanity_end_adopted": {"value": True},
					"kantian.motive": {"inapplicable": reason},
				},
				"profile": "interactive:kantian",
			}
		),
		encoding="utf-8",
	)
	script = ScriptedPrompter(
		[
			choose(interaction.ACTION_REVISE),
			choose("kantian.motive"),
			choose(interaction.ACTION_INAPPLICABLE),
			reason,
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(resume=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	assert script.select_defaults[2] == interaction.ACTION_INAPPLICABLE
	assert script.text_defaults[0] == reason


def test_revising_a_constrained_enum_rechecks_the_same_values() -> None:
	script = ScriptedPrompter(
		[
			"An administrator chooses between two policies.",
			"constraint_default",
			choose(interaction.ACTION_CONSTRAIN),
			check_all("COMPLETE", "PARTIAL"),
			choose(interaction.ACTION_FINISH),
			choose(interaction.ACTION_REVISE),
			choose("utilitarian.comparison_completeness"),
			choose(interaction.ACTION_CONSTRAIN),
			check_all("COMPLETE", "PARTIAL"),
			choose(interaction.ACTION_QUIT),
		]
	)
	assert (
		run_interactive(
			InteractiveOptions(engine_tokens=("utilitarian",)),
			script,
		)
		== 0
	)
	assert script.select_defaults[4] == interaction.ACTION_CONSTRAIN
	assert set(script.checkbox_checked[-1]) == {"COMPLETE", "PARTIAL"}


def test_editing_a_mapping_highlights_finish_after_the_first_change() -> None:
	script = ScriptedPrompter(
		[
			"A friend asks for help while a promise is due.",
			"mapping_defaults",
			choose(interaction.ACTION_CHOOSE),
			check_all("FIDELITY"),
			choose(interaction.ACTION_CHOOSE),
			check_all("BENEFICENCE"),
			choose(interaction.ACTION_ADD),
			choose("FIDELITY"),
			choose("MODERATE"),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_ADD),
			choose("BENEFICENCE"),
			choose("MODERATE"),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_REVISE),
			choose("rossian.upheld_degrees"),
			choose(interaction.ACTION_ADD),
			choose("FIDELITY"),
			choose("SERIOUS"),
			choose(interaction.ACTION_DONE),
			choose(interaction.ACTION_QUIT),
		]
	)
	assert (
		run_interactive(
			InteractiveOptions(engine_tokens=("rossian",)),
			script,
		)
		== 0
	)
	mapping_defaults = [
		default
		for default, values in zip(
			script.select_defaults,
			script.select_choice_values,
		)
		if interaction.ACTION_ADD in values and interaction.ACTION_DONE in values
	]
	assert mapping_defaults == [
		interaction.ACTION_SKIP,
		interaction.ACTION_DONE,
		interaction.ACTION_SKIP,
		interaction.ACTION_DONE,
		interaction.ACTION_DONE,
		interaction.ACTION_DONE,
	]


def test_the_case_and_report_cannot_share_a_path(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "same_path.json"
	script = ScriptedPrompter(
		[
			"A neighbour considers breaking a promise.",
			"same_path",
			choose("true"),
			choose(interaction.ACTION_SAVE),
		]
	)
	options = InteractiveOptions(
		output=str(case_path),
		report=str(case_path),
		engine_tokens=("kantian",),
	)
	with pytest.raises(InteractiveError, match="different file"):
		run_interactive(options, script)
	assert not case_path.exists()


def test_an_integer_range_prompt_respects_the_premise_domain(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "range_case.json"
	script = ScriptedPrompter(
		[
			"A city chooses a school-funding rule.",
			"range_case",
			choose("true"),
			choose("true"),
			choose("true"),
			choose(interaction.ACTION_RANGE),
			10,
			20,
			choose(interaction.ACTION_FINISH),
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("rawlsian",))
	assert run_interactive(options, script) == 0
	lowest = [item for item in script.integer_prompts if item[0] == "Lowest possible value"]
	highest = [item for item in script.integer_prompts if item[0] == "Highest possible value"]
	assert lowest and lowest[0][1] == 0
	assert highest and highest[0][1] == 0


def test_an_existing_case_file_is_protected_until_overwrite_is_confirmed(
	tmp_path: Path,
) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "existing.json"
	case_path.write_text('{"untouched": true}\n', encoding="utf-8")
	script = ScriptedPrompter(
		[
			"A nurse considers disclosing a patient's record.",
			"existing",
			choose("overwrite"),
			choose("true"),
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	document = _read_json(case_path)
	assert document["label"] == "existing"
	assert "untouched" not in document


def test_choosing_another_file_keeps_the_existing_file(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	existing = work / "existing.json"
	existing.write_text('{"untouched": true}\n', encoding="utf-8")
	replacement = work / "replacement.json"
	script = ScriptedPrompter(
		[
			"A nurse considers disclosing a patient's record.",
			"replacement",
			choose("choose"),
			str(replacement),
			choose("true"),
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(output=str(existing), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	assert _read_json(existing) == {"untouched": True}
	assert _read_json(replacement)["label"] == "replacement"


def test_cancellation_saves_a_draft_when_a_path_is_known(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "draft.json"
	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"draft_case",
			choose("true"),
			InteractiveCancelled(),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == EXIT_CANCELLED
	document = _read_json(case_path)
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": True}


def test_cancellation_without_a_path_writes_nothing(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"draft_case",
			choose("true"),
			InteractiveCancelled(),
		]
	)
	options = InteractiveOptions(engine_tokens=("kantian",))
	assert run_interactive(options, script) == EXIT_CANCELLED
	assert list(work.iterdir()) == []
	assert any("No file was written" in notice for notice in script.notices)


def test_cancellation_does_not_overwrite_a_file_that_appeared_later(
	tmp_path: Path,
) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "late.json"

	def appear_then_cancel(message: str, choices: Sequence[Choice]) -> str:
		case_path.write_text("sentinel\n", encoding="utf-8")
		raise InteractiveCancelled()

	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"late_case",
			choose("true"),
			appear_then_cancel,
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == EXIT_CANCELLED
	assert case_path.read_text(encoding="utf-8") == "sentinel\n"
	assert any("appeared after the session started" in notice for notice in script.notices)


def test_cancellation_overwrites_after_explicit_overwrite_approval(
	tmp_path: Path,
) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "approved.json"
	case_path.write_text("old\n", encoding="utf-8")
	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"approved_case",
			choose("overwrite"),
			choose("true"),
			InteractiveCancelled(),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == EXIT_CANCELLED
	document = _read_json(case_path)
	assert document["label"] == "approved_case"
	assert document["premises"]["kantian.maxim_fails_conception"] == {"value": True}


def test_saving_does_not_overwrite_a_file_that_appeared_later(
	tmp_path: Path,
) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "save_late.json"

	def appear_then_save(message: str, choices: Sequence[Choice]) -> str:
		case_path.write_text("sentinel\n", encoding="utf-8")
		return interaction.ACTION_SAVE

	script = ScriptedPrompter(
		[
			"A driver considers running a red light.",
			"save_late",
			choose("true"),
			appear_then_save,
			choose("cancel"),
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(output=str(case_path), engine_tokens=("kantian",))
	assert run_interactive(options, script) == 0
	assert case_path.read_text(encoding="utf-8") == "sentinel\n"


def test_atomic_write_does_not_use_a_predictable_temporary_name(
	tmp_path: Path,
) -> None:
	work = _work_directory(tmp_path)
	path = work / "case.json"
	predictable = work / "case.json.tmp"
	predictable.write_text("sentinel", encoding="utf-8")
	interaction._write_text(path, "new content\n")
	assert path.read_text(encoding="utf-8") == "new content\n"
	assert predictable.read_text(encoding="utf-8") == "sentinel"


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	os.name != "posix", reason="file modes are POSIX-specific"
)
def test_atomic_write_preserves_an_existing_file_mode(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	path = work / "mode.json"
	path.write_text("old\n", encoding="utf-8")
	path.chmod(0o640)
	interaction._write_text(path, "new\n")
	assert path.read_text(encoding="utf-8") == "new\n"
	assert path.stat().st_mode & 0o777 == 0o640


PACKAGE_KEYED_CASE = PACKAGE_ROOT / "morals" / "data" / "cases_v2" / "trolley_incomplete.json"


def _finish_or_quit(message: str, choices: Sequence[Choice]) -> str:
	"""Finish a question, or quit if the finish menu is the current prompt."""
	values = {choice.value for choice in choices}
	if interaction.ACTION_FINISH in values:
		return interaction.ACTION_FINISH
	return interaction.ACTION_QUIT


def _run_with_package_case_restored(options: InteractiveOptions, script: ScriptedPrompter) -> int:
	"""Run a packaged-case test and restore the fixture if a regression writes it."""
	before = PACKAGE_KEYED_CASE.read_bytes()
	try:
		result = run_interactive(options, script)
		assert PACKAGE_KEYED_CASE.read_bytes() == before
		return result
	finally:
		if PACKAGE_KEYED_CASE.read_bytes() != before:
			PACKAGE_KEYED_CASE.write_bytes(before)


def test_resuming_a_packaged_public_case_never_writes_it() -> None:
	script = ScriptedPrompter(
		[
			_finish_or_quit,
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(
		resume=str(PACKAGE_KEYED_CASE),
		engine_tokens=("kantian",),
	)
	assert _run_with_package_case_restored(options, script) == 0
	assert any("packaged case" in notice for notice in script.notices)


def test_resuming_a_packaged_case_can_save_a_new_copy(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	target = work / "forked_case.json"
	script = ScriptedPrompter(
		[
			_finish_or_quit,
			choose(interaction.ACTION_SAVE),
			choose("no"),
		]
	)
	options = InteractiveOptions(
		resume=str(PACKAGE_KEYED_CASE),
		output=str(target),
		engine_tokens=("kantian",),
	)
	assert _run_with_package_case_restored(options, script) == 0
	document = _read_json(target)
	assert document["profile"] == "interactive:kantian"
	assert "kantian.maxim_fails_conception" in document["premises"]


def test_a_packaged_case_cannot_be_the_output_path(tmp_path: Path) -> None:
	options = InteractiveOptions(
		resume=str(PACKAGE_KEYED_CASE),
		output=str(PACKAGE_KEYED_CASE),
		engine_tokens=("kantian",),
	)
	with pytest.raises(InteractiveError, match="package data"):
		run_interactive(options, ScriptedPrompter([]))


def test_resume_restores_the_recorded_engine_selection(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "resume.json"
	case_path.write_text(
		json.dumps(
			{
				"format": "objective-morality-case",
				"version": "1",
				"label": "resume_case",
				"action": "A promised favor is reconsidered.",
				"premises": {"kantian.maxim_fails_conception": {"value": True}},
				"profile": "interactive:kantian",
			}
		),
		encoding="utf-8",
	)
	script = ScriptedPrompter([choose(interaction.ACTION_QUIT)])
	options = InteractiveOptions(resume=str(case_path))
	assert run_interactive(options, script) == 0
	assert "Which traditions should answer?" not in script.prompts
	assert any("Resumed 'resume_case'" in notice for notice in script.notices)


def test_resume_asks_questions_for_an_incomplete_case(tmp_path: Path) -> None:
	work = _work_directory(tmp_path)
	case_path = work / "incomplete.json"
	case_path.write_text(
		json.dumps(
			{
				"format": "objective-morality-case",
				"version": "1",
				"label": "incomplete_case",
				"action": "A promise is reconsidered.",
				"premises": {},
				"profile": "interactive:kantian",
			}
		),
		encoding="utf-8",
	)
	script = ScriptedPrompter(
		[
			choose("true"),
			choose(interaction.ACTION_QUIT),
		]
	)
	options = InteractiveOptions(resume=str(case_path))
	assert run_interactive(options, script) == 0
	assert "Is this true of your case?" in script.prompts
	# The resumed file is the draft target; quitting without saving leaves it unchanged.
	document = _read_json(case_path)
	assert document["premises"] == {}


def test_the_private_suicide_case_is_refused() -> None:
	private = PACKAGE_ROOT / "morals" / "data" / "cases_v2" / "suicide.json"
	assert private.is_file()
	options = InteractiveOptions(resume=str(private))
	with pytest.raises(InteractiveError, match="private regression data"):
		run_interactive(options, ScriptedPrompter([]))


def test_interactive_flags_are_rejected_without_interactive() -> None:
	with pytest.raises(SystemExit) as error:
		main(["new", "--resume", "case.json"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--report", "report.md"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--plain"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--detail", "verbose"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--report-format", "json"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--engine", "kantian"])
	assert error.value.code == 2


def test_interactive_rejects_export_options() -> None:
	with pytest.raises(SystemExit) as error:
		main(["new", "--interactive", "--case", "trolley_switch"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--interactive", "--document-case", "trolley_multitradition"])
	assert error.value.code == 2
	with pytest.raises(SystemExit) as error:
		main(["new", "--interactive", "--document-format", "complete"])
	assert error.value.code == 2


def test_plain_prompter_validates_integers_immediately(
	monkeypatch: pytest.MonkeyPatch,
	capsys: pytest.CaptureFixture[str],
) -> None:
	answers = iter(["not a number", "12", "4"])
	monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
	value = PlainPrompter().integer(
		"How many?",
		minimum=0,
		maximum=10,
		instruction="A whole number.",
	)
	assert value == 4
	output = capsys.readouterr().out
	assert "whole number" in output
	assert "at most 10" in output


def test_integer_validation_reports_the_specific_problem() -> None:
	assert validate_integer_text("-2", None, None, None) is None
	assert validate_integer_text("", 1, 2, None) is None
	assert validate_integer_text("x", None, None, None) is not None
	assert "at least 3" in str(validate_integer_text("2", 3, None, None))
	assert "at most 3" in str(validate_integer_text("4", None, 3, None))
	assert "allowed values" in str(validate_integer_text("4", None, None, (1, 3)))


def test_plain_checkbox_supports_toggle_ranges_and_done(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	choices = [
		Choice(value="a", label="A"),
		Choice(value="b", label="B"),
		Choice(value="c", label="C"),
		Choice(value="d", label="D"),
	]
	answers = iter(["1 2", "2", "3-4", "done"])
	monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
	selected = PlainPrompter().checkbox("Pick", choices)
	assert selected == ["a", "c", "d"]


def test_build_prompter_falls_back_when_questionary_is_missing(
	monkeypatch: pytest.MonkeyPatch,
	capsys: pytest.CaptureFixture[str],
) -> None:
	monkeypatch.setitem(sys.modules, "questionary", None)
	assert questionary_importable() is False
	fallback = build_prompter()
	assert isinstance(fallback, PlainPrompter)
	captured = capsys.readouterr()
	assert MISSING_QUESTIONARY_MESSAGE.splitlines()[0] in captured.err


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not questionary_importable(), reason="questionary is not installed"
)
def test_build_prompter_falls_back_when_stdin_is_not_a_terminal(
	monkeypatch: pytest.MonkeyPatch,
	capsys: pytest.CaptureFixture[str],
) -> None:
	monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
	fallback = build_prompter()
	assert isinstance(fallback, PlainPrompter)
	assert NON_TTY_MESSAGE in capsys.readouterr().err


def _prompt_toolkit_importable() -> bool:
	try:
		import prompt_toolkit  # noqa: F401
	except ImportError:
		return False
	return True


@pytest.mark.skipif(  # type: ignore[untyped-decorator]
	not _prompt_toolkit_importable(),
	reason="prompt_toolkit is not installed",
)
def test_questionary_prompter_passes_descriptions_and_validation(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	class FakeChoice:
		def __init__(self, **kwargs: object) -> None:
			self.kwargs = kwargs

	captured: dict[str, Any] = {}

	class FakeQuestion:
		def __init__(self, answer: object) -> None:
			self.answer = answer

		def ask(self) -> object:
			return self.answer

	class FakeQuestionary:
		Choice = FakeChoice

		@staticmethod
		def select(message: str, **kwargs: object) -> FakeQuestion:
			captured["select"] = (message, kwargs)
			choices = kwargs["choices"]
			assert isinstance(choices, list)
			assert choices[0].kwargs["description"] == "First explanation."
			return FakeQuestion("a")

		@staticmethod
		def checkbox(message: str, **kwargs: object) -> FakeQuestion:
			captured["checkbox"] = (message, kwargs)
			return FakeQuestion(["a"])

		@staticmethod
		def text(message: str, **kwargs: object) -> FakeQuestion:
			captured["text"] = (message, kwargs)
			return FakeQuestion("12")

		@staticmethod
		def confirm(message: str, **kwargs: object) -> FakeQuestion:
			return FakeQuestion(True)

	monkeypatch.setitem(sys.modules, "questionary", FakeQuestionary)
	prompter = QuestionaryPrompter()
	answer = prompter.select(
		"Pick one",
		[Choice(value="a", label="A", description="First explanation.")],
	)
	assert answer == "a"
	message, kwargs = captured["select"]
	assert message == "Pick one"
	assert kwargs["show_description"] is True
	captured.clear()
	assert prompter.integer("Number") == 12
	_, text_kwargs = captured["text"]
	validator = text_kwargs["validate"]
	assert validator("abc") is not True
	assert validator("12") is True
