# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The authoritative evaluation report and its three presentation forms."""

import json
from dataclasses import dataclass
from enum import auto

import pytest

from morals import (
	AssessedCase,
	Assessment,
	BooleanType,
	DecisionStatus,
	EngineContract,
	FlourishingEffect,
	IntegerType,
	KantianMotive,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseDefinition,
	RelationshipEffect,
	StoicConcern,
	StoicEngine,
	StoicSelection,
	StoicValueJudgment,
)
from morals.application.evaluation_report import (
	PROJECTION_CAVEAT,
	REPORT_DOCUMENT_KIND,
	REPORT_SCHEMA_VERSION,
	AnalysisReport,
	EvaluationReport,
	build_evaluation_report,
	render_markdown,
	render_text,
	report_document,
)


def _definitions_for(runner: MoralEngineRunner) -> tuple[PremiseDefinition, ...]:
	"""Collect the selected profile's premise definitions without duplicates."""
	by_key: dict[str, PremiseDefinition] = {}
	for contract in runner.profile.engines:
		for binding in contract.bindings:
			by_key.setdefault(binding.definition.key, binding.definition)
	return tuple(by_key.values())


def _kantian_entries() -> dict[str, Assessment]:
	"""A permitted action done from duty under the corrected Kantian rule."""
	return {
		"kantian.maxim_fails_conception": Assessment.exact(False),
		"kantian.maxim_fails_will": Assessment.exact(False),
		"kantian.omission_fails_conception": Assessment.exact(False),
		"kantian.humanity_used_merely_as_means": Assessment.exact(False),
		"kantian.humanity_end_adopted": Assessment.exact(True),
		"kantian.motive": Assessment.exact(KantianMotive.DUTY),
	}


def _stoic_entries() -> dict[str, Assessment]:
	"""A fitting use of an indifferent without full reservation: appropriate."""
	return {
		"stoic.action_within_control": Assessment.exact(True),
		"stoic.value_judgment": Assessment.exact(StoicValueJudgment.CORRECT),
		"stoic.selection": Assessment.exact(StoicSelection.PREFERRED_ACCORDING_TO_NATURE),
		"stoic.reservation": Assessment.exact(False),
		"stoic.perfect_understanding": Assessment.exact(False),
		"stoic.concern": Assessment.exact(StoicConcern.INCLUDES_ALL_AFFECTED),
	}


def _ubuntu_entries() -> dict[str, Assessment]:
	"""Full Metz harmony in the implemented Ubuntu reading."""
	return {
		"ubuntu.shared_identity_effect": Assessment.exact(RelationshipEffect.STRENGTHENS),
		"ubuntu.goodwill_effect": Assessment.exact(RelationshipEffect.STRENGTHENS),
		"ubuntu.persons_recognized": Assessment.exact(True),
		"ubuntu.flourishing_effect": Assessment.exact(FlourishingEffect.SUPPORTS),
	}


def _ordinary_report() -> EvaluationReport:
	"""Build one ordinary multi-engine report over stable canonical engines."""
	runner = MoralEngineRunner(select=["kantian", "stoic", "ubuntu"])
	entries: dict[str, Assessment] = {}
	entries.update(_kantian_entries())
	entries.update(_stoic_entries())
	entries.update(_ubuntu_entries())
	case = AssessedCase.from_entries(
		"ordinary_case",
		entries,
		_definitions_for(runner),
	)
	result = runner.run_case("A nurse shares surplus doses without authorization.", case)
	return build_evaluation_report(result)


def test_ordinary_multi_engine_report() -> None:
	report = _ordinary_report()

	assert isinstance(report, EvaluationReport)
	assert report.schema_version == REPORT_SCHEMA_VERSION
	assert report.case.label == "ordinary_case"
	assert report.case.action == "A nurse shares surplus doses without authorization."
	assert len(report.case.premises) == 16
	assert report.profile.engine_ids == ("kantian", "stoic", "ubuntu")
	assert [engine.engine_id for engine in report.engines] == [
		"kantian",
		"stoic",
		"ubuntu",
	]
	assert report.summary.total == 3
	assert report.summary.determined == 3
	assert report.summary.undetermined == 0
	assert all(engine.status is DecisionStatus.DETERMINED for engine in report.engines)

	kantian = report.engines[0]
	assert kantian.display_name == "Kantian"
	assert kantian.premises
	assert kantian.verdict is not None
	assert kantian.verdict.member == "PERMISSIBLE_FROM_DUTY"
	# The corrected projection records the action status (neither required nor
	# forbidden), not the motive's moral worth.
	assert kantian.verdict.core_projection == "NEUTRAL"
	assert kantian.verdict.quality

	stoic = report.engines[1]
	assert stoic.verdict is not None
	assert stoic.verdict.member == "APPROPRIATE_ACTION"
	assert stoic.verdict.core_projection == "NEUTRAL"

	ubuntu = report.engines[2]
	assert ubuntu.verdict is not None
	assert ubuntu.verdict.member == "HARMONIOUS"
	assert ubuntu.verdict.core_projection == "GOOD"

	assert [group.core for group in report.projection_groups] == ["GOOD", "NEUTRAL"]
	assert report.projection_groups[0].engines == ("Ubuntu",)
	assert report.projection_groups[1].engines == ("Kantian", "Stoic")
	assert report.projection_caveat == PROJECTION_CAVEAT
	assert len(report.divergence_notes) == 1
	assert "2 groups" in report.divergence_notes[0]
	assert report.consistency.checks_run == ()
	assert len(report.consistency.checks_skipped) == 4


def test_incomplete_case_is_undetermined_not_neutral() -> None:
	runner = MoralEngineRunner(select=["stoic", "confucian"])
	case = AssessedCase.from_entries(
		"incomplete_case",
		_stoic_entries(),
		_definitions_for(runner),
	)
	result = runner.run_case("A fitting use of an indifferent without reservation.", case)
	report = build_evaluation_report(result)

	assert report.summary.determined == 1
	assert report.summary.undetermined == 1
	stoic = next(engine for engine in report.engines if engine.engine_id == "stoic")
	assert stoic.status is DecisionStatus.DETERMINED
	confucian = next(engine for engine in report.engines if engine.engine_id == "confucian")
	assert confucian.engine_id == "confucian"
	assert confucian.status is DecisionStatus.UNDETERMINED
	assert confucian.verdict is None
	assert confucian.missing == (
		"confucian.humane_concern",
		"confucian.ritual_fit",
		"confucian.rightness_over_advantage",
		"confucian.filial_conduct",
		"confucian.care_order",
	)
	assert confucian.inapplicable == ()

	summary = render_text(report, "summary")
	assert "1 determined, 1 undetermined" in summary
	assert "Undetermined (not a neutral verdict):" in summary
	assert "Confucian: not a verdict - missing: confucian.humane_concern" in summary
	assert "1 engine(s) are undetermined and excluded" in summary

	document = report_document(report)
	confucian_document = next(
		entry for entry in document["engines"] if entry["engine_id"] == "confucian"
	)
	assert confucian_document["status"] == "undetermined"
	assert "verdict" not in confucian_document
	assert "core_projection" not in confucian_document
	assert confucian_document["missing"] == list(confucian.missing)


@dataclass(frozen=True, slots=True)
class ConflictPremises:
	"""A test-only premise view for a tradition that reports a conflict."""

	duty_present: bool


CONFLICT_DEFINITION = PremiseDefinition(
	key="conflict.duty_present",
	title="Duty present",
	description="A test-only premise for the conflict verdict.",
	semantics="The test case author reports a duty in conflict.",
	semantics_id="conflict.duty_present.v1",
	owner="test",
	value_type=BooleanType(),
	domain_note="True or false.",
)


class ConflictVerdict(PhilosophicalMoralValue):
	"""A test-only verdict vocabulary with an explicit conflict member."""

	CONFLICTING = auto()

	def to_core(self) -> MoralValue:
		"""Project the unresolved conflict onto the comparison scale."""
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the tradition's own unresolved conflict."""
		return "The tradition's own duties conflict and no rule resolves them."


CONFLICT_CONTRACT = EngineContract(
	engine_id="conflict_engine",
	display_name="Conflict Engine",
	version="1",
	verdict_type=ConflictVerdict,
	premise_type=ConflictPremises,
	bindings=(
		PremiseBinding(
			CONFLICT_DEFINITION,
			"duty_present",
			"The test case author reports a duty in conflict.",
		),
	),
)


class ConflictEngine(MoralEngine[ConflictPremises, ConflictVerdict]):
	"""A test-only engine that always returns its conflict verdict."""

	contract = CONFLICT_CONTRACT

	def evaluate_case(self, action: str, premises: ConflictPremises) -> ConflictVerdict:
		"""Return the conflict verdict regardless of the action text."""
		return ConflictVerdict.CONFLICTING


def test_inapplicable_and_conflicting_are_distinct() -> None:
	runner = MoralEngineRunner(
		engines={
			"Stoic": StoicEngine(),
			"Conflict Engine": ConflictEngine(),
		}
	)
	entries: dict[str, Assessment] = dict(_stoic_entries())
	entries["stoic.reservation"] = Assessment.inapplicable(
		"No report of whether the selection was made with reservation."
	)
	entries["conflict.duty_present"] = Assessment.exact(True)
	case = AssessedCase.from_entries(
		"inapplicable_and_conflicting",
		entries,
		_definitions_for(runner),
	)
	result = runner.run_case("A case with an inapplicable premise and a conflict.", case)
	report = build_evaluation_report(result)

	assert report.summary.determined == 1
	assert report.summary.undetermined == 1
	stoic = report.engines[0]
	assert stoic.engine_id == "stoic"
	assert stoic.status is DecisionStatus.UNDETERMINED
	assert stoic.verdict is None
	assert stoic.inapplicable == ("stoic.reservation",)
	assert stoic.missing == ()
	assert stoic.constrained == ()

	conflict = report.engines[1]
	assert conflict.engine_id == "conflict_engine"
	assert conflict.status is DecisionStatus.DETERMINED
	assert conflict.verdict is not None
	assert conflict.verdict.member == "CONFLICTING"
	assert conflict.verdict.core_projection == "NEUTRAL"
	assert conflict.missing == ()

	full_text = render_text(report, "full")
	assert "Stoic" in full_text
	assert "Status: undetermined (not a verdict)" in full_text
	assert "Inapplicable: stoic.reservation" not in full_text
	assert "inapplicable: stoic.reservation" in full_text
	assert "Conflict Engine" in full_text
	assert "Status: determined" in full_text
	assert "Verdict: Conflicting [CONFLICTING]" in full_text

	document = report_document(report)
	conflict_document = document["engines"][1]
	assert conflict_document["status"] == "determined"
	assert conflict_document["verdict"]["member"] == "CONFLICTING"
	assert conflict_document["core_projection"] == "NEUTRAL"
	assert document["engines"][0]["inapplicable"] == ["stoic.reservation"]


def test_summary_and_full_detail() -> None:
	report = _ordinary_report()
	summary = render_text(report, "summary")
	full = render_text(report, "full")

	assert summary.startswith("Evaluation report: ordinary_case")
	assert full.startswith("Evaluation report: ordinary_case")
	assert "Verdicts:" in summary
	assert "Engine detail:" not in summary
	assert "Declared premises:" not in summary
	assert "Engine detail:" in full
	assert "Declared premises:" in full
	assert "Supplied premises:" in full
	assert "Kantian: Permissible From Duty" in summary
	assert "Kantian: Permissible From Duty" in full
	assert len(full) > len(summary)

	markdown_summary = render_markdown(report, "summary")
	markdown_full = render_markdown(report, "full")
	assert "## Evaluation report: ordinary_case" in markdown_summary
	assert "### Verdicts" in markdown_summary
	assert "### Engine detail" not in markdown_summary
	assert "### Engine detail" in markdown_full
	assert "### Supplied premises" in markdown_full
	assert "#### Kantian" in markdown_full
	assert len(markdown_full) > len(markdown_summary)

	with pytest.raises(ValueError):
		render_text(report, "verbose")
	with pytest.raises(ValueError):
		render_markdown(report, "verbose")
	with pytest.raises(TypeError):
		render_text(report, 1)  # type: ignore[arg-type]
	with pytest.raises(TypeError):
		render_markdown("not a report")  # type: ignore[arg-type]


def test_text_markdown_and_json_agree() -> None:
	report = _ordinary_report()
	summary = render_text(report, "summary")
	listing = render_markdown(report, "summary")
	document = report_document(report)
	document_text = json.dumps(document, ensure_ascii=False)

	for engine in report.engines:
		assert engine.verdict is not None
		assert engine.display_name in summary
		assert engine.display_name in listing
		assert engine.display_name in document_text
		assert engine.verdict.label in summary
		assert engine.verdict.label in listing
		assert engine.verdict.label in document_text
		assert engine.verdict.member in document_text

	assert "3 determined, 0 undetermined" in summary
	assert "3 determined, 0 undetermined" in listing
	assert document["summary"] == {
		"total": 3,
		"determined": 3,
		"undetermined": 0,
	}
	summary_flat = " ".join(summary.split())
	assert PROJECTION_CAVEAT in summary_flat
	assert PROJECTION_CAVEAT in listing
	assert document["projection"]["caveat"] == PROJECTION_CAVEAT

	# The readable summary states the projection once; it does not repeat a
	# GOOD/BAD/NEUTRAL label on every engine line.
	assert summary.count("Comparison projection:") == 1
	assert "Core projection:" not in summary
	assert summary.count("GOOD") <= 3

	assert [entry["engine_id"] for entry in document["engines"]] == [
		engine.engine_id for engine in report.engines
	]
	assert [group["core"] for group in document["projection"]["groups"]] == [
		group.core for group in report.projection_groups
	]


def test_json_is_clean_and_deterministic() -> None:
	first = report_document(_ordinary_report())
	second = report_document(_ordinary_report())
	assert first == second

	text = json.dumps(first, ensure_ascii=False)
	assert json.loads(text) == first
	assert "\x1b" not in text
	for forbidden in ("Running", "Loading", "Done"):
		assert forbidden not in text
	for key in ("progress", "stdout", "stderr", "status_line"):
		assert key not in first

	assert list(first) == [
		"schema_version",
		"document",
		"case",
		"profile",
		"summary",
		"engines",
		"projection",
		"divergence_notes",
		"consistency",
		"engine",
	]
	assert first["schema_version"] == REPORT_SCHEMA_VERSION
	assert first["document"] == REPORT_DOCUMENT_KIND
	assert first["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert first["engine"]["revision_authentication"] is False
	assert isinstance(first["summary"]["total"], int)
	assert isinstance(first["engines"][0]["canonical"], bool)
	for entry in first["engines"]:
		assert "decisive_premises" not in entry
		assert "explanation" not in entry
		assert "sources" not in entry
		assert "limitations" not in entry


@dataclass(frozen=True, slots=True)
class ReportingPremises:
	"""A test-only premise view for a verdict with reporting detail."""

	score: int


REPORTING_DEFINITION = PremiseDefinition(
	key="reporting.score",
	title="Score",
	description="A test-only score.",
	semantics="A test-only score.",
	semantics_id="reporting.score.v1",
	owner="test",
	value_type=IntegerType(),
	domain_note="Any integer.",
)


class ReportingVerdict(PhilosophicalMoralValue):
	"""A test-only verdict that publishes the optional reporting fields."""

	REPORTED = auto()

	def to_core(self) -> MoralValue:
		"""Project the test verdict onto the comparison scale."""
		return MoralValue.GOOD

	def moral_quality(self) -> str:
		"""Describe the test verdict."""
		return "The test rule reports its reasoning."

	def decisive_premises(self) -> tuple[str, ...]:
		"""Return the premise that decided the test verdict."""
		return ("reporting.score",)

	def explanation(self) -> str:
		"""Return an executed-reasoning explanation."""
		return "The score was present, so the test rule returned its reported verdict."

	def sources(self) -> tuple[str, ...]:
		"""Return the test source."""
		return ("Test source, passage 1.",)

	def limitations(self) -> tuple[str, ...]:
		"""Return the test limitation."""
		return ("This is a test-only verdict.",)


REPORTING_CONTRACT = EngineContract(
	engine_id="reporting_engine",
	display_name="Reporting Engine",
	version="1",
	verdict_type=ReportingVerdict,
	premise_type=ReportingPremises,
	bindings=(PremiseBinding(REPORTING_DEFINITION, "score", "The test score."),),
)


class ReportingEngine(MoralEngine[ReportingPremises, ReportingVerdict]):
	"""A test-only engine that returns the reporting verdict."""

	contract = REPORTING_CONTRACT

	def evaluate_case(self, action: str, premises: ReportingPremises) -> ReportingVerdict:
		"""Return the reporting verdict."""
		return ReportingVerdict.REPORTED


def test_optional_verdict_reporting_fields() -> None:
	runner = MoralEngineRunner(engines={"Reporting Engine": ReportingEngine()})
	case = AssessedCase.from_entries(
		"reporting_case",
		{"reporting.score": Assessment.exact(3)},
		_definitions_for(runner),
	)
	result = runner.run_case("A reporting test.", case)
	report = build_evaluation_report(result)

	engine = report.engines[0]
	assert engine.decisive_premises == ("reporting.score",)
	assert engine.explanation == (
		"The score was present, so the test rule returned its reported verdict."
	)
	assert engine.sources == ("Test source, passage 1.",)
	assert engine.limitations == ("This is a test-only verdict.",)

	full_text = render_text(report, "full")
	assert "Decisive premises: reporting.score" in full_text
	assert "Explanation: The score was present" in full_text
	assert "Sources: Test source, passage 1." in full_text
	assert "Limitations: This is a test-only verdict." in full_text

	full_markdown = render_markdown(report, "full")
	assert "**Decisive premises:** reporting.score" in full_markdown
	assert "**Explanation:** The score was present" in full_markdown
	assert "**Sources:** Test source, passage 1." in full_markdown
	assert "**Limitations:** This is a test-only verdict." in full_markdown

	document = report_document(report)
	engine_document = document["engines"][0]
	assert engine_document["decisive_premises"] == ["reporting.score"]
	assert engine_document["explanation"].startswith("The score was present")
	assert engine_document["sources"] == ["Test source, passage 1."]
	assert engine_document["limitations"] == ["This is a test-only verdict."]


def test_optional_analysis_section() -> None:
	report = _ordinary_report()
	analysis = AnalysisReport(
		title="Sample analysis",
		status="informational",
		summary="This sample does not assert logical sufficiency.",
		details=("The section is supplied by the caller.",),
	)
	runner = MoralEngineRunner(select=["kantian", "stoic", "ubuntu"])
	case = AssessedCase.from_entries(
		"ordinary_case",
		{
			**_kantian_entries(),
			**_stoic_entries(),
			**_ubuntu_entries(),
		},
		_definitions_for(runner),
	)
	result = runner.run_case(report.case.action, case)
	with_analysis = build_evaluation_report(result, analysis)

	summary = render_text(with_analysis, "summary")
	full = render_text(with_analysis, "full")
	assert "Analysis: Sample analysis (informational)" in summary
	assert "The section is supplied by the caller." in full
	document = report_document(with_analysis)
	assert document["analysis"] == {
		"title": "Sample analysis",
		"status": "informational",
		"summary": "This sample does not assert logical sufficiency.",
		"details": ["The section is supplied by the caller."],
	}
	assert "analysis" not in report_document(report)


def test_invalid_inputs_are_rejected() -> None:
	with pytest.raises(TypeError):
		build_evaluation_report("not a result")  # type: ignore[arg-type]
	with pytest.raises(TypeError):
		build_evaluation_report(_ordinary_report(), "not an analysis")  # type: ignore[arg-type]
	with pytest.raises(TypeError):
		report_document("not a report")  # type: ignore[arg-type]
