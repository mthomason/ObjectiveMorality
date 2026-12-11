# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The authoritative evaluation report and its three presentation levels.

Every presentation form is derived from one ``EvaluationReport``. These tests
pin the semantic distinctions the report must preserve: a determinate verdict,
an inapplicability finding, an insufficient-information finding, a conflict
finding, an undetermined engine, and an execution failure all mean different
things. They also pin that no explanation is invented when an engine publishes
none.
"""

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
	RelationshipImpact,
	StoicConcern,
	StoicSelection,
	StoicValueJudgment,
)
from morals.application.evaluation_report import (
	PROJECTION_CAVEAT,
	PROJECTION_CAVEAT_SHORT,
	REPORT_DOCUMENT_KIND,
	REPORT_SCHEMA_VERSION,
	AnalysisReport,
	EvaluationReport,
	ReportSummary,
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


def _empty_default_report() -> EvaluationReport:
	"""Build a report over all 28 canonical engines with no premise supplied."""
	runner = MoralEngineRunner()
	case = AssessedCase.from_entries("empty_case", {}, _definitions_for(runner))
	return build_evaluation_report(runner.run_case("An action with no supplied premises.", case))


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
	assert report.summary.judgment_counts == (("determinate", 3),)
	assert all(engine.status is DecisionStatus.DETERMINED for engine in report.engines)

	kantian = report.engines[0]
	assert kantian.display_name == "Kantian"
	assert kantian.premises
	assert kantian.verdict is not None
	assert kantian.verdict.member
	assert kantian.verdict.judgment_status.value == "determinate"
	assert kantian.verdict.core_projection in ("GOOD", "BAD", "NEUTRAL")
	assert kantian.verdict.quality
	assert kantian.evaluand
	assert kantian.maturity
	# An explanation is carried only when the engine publishes one.
	assert kantian.explanation is None or kantian.explanation
	assert isinstance(kantian.sources, tuple)
	assert isinstance(kantian.public_sources, tuple)

	for engine in report.engines[1:]:
		assert engine.verdict is not None
		assert engine.verdict.member
		assert engine.verdict.core_projection in ("GOOD", "BAD", "NEUTRAL")

	grouped_engines = tuple(name for group in report.projection_groups for name in group.engines)
	assert set(grouped_engines) == {engine.display_name for engine in report.engines}
	assert report.projection_caveat == PROJECTION_CAVEAT
	assert report.divergence_notes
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
	assert report.summary.judgment_counts == (("determinate", 1), ("undetermined", 1))

	stoic = next(engine for engine in report.engines if engine.engine_id == "stoic")
	assert stoic.status is DecisionStatus.DETERMINED
	confucian = next(engine for engine in report.engines if engine.engine_id == "confucian")
	assert confucian.status is DecisionStatus.UNDETERMINED
	assert confucian.judgment_status.value == "undetermined"
	assert confucian.verdict is None
	assert "confucian.humane_concern" in confucian.missing
	assert confucian.constrained == ()
	assert confucian.inapplicable == ()
	assert confucian.explanation is None

	summary = render_text(report, "summary")
	assert "Outcome: 1 determinate, 1 undetermined." in summary
	assert "No verdict (1 engine; not a neutral verdict):" in summary
	assert "Not supplied: Confucian" in summary
	# The compact summary does not repeat every premise key.
	assert "confucian.humane_concern" not in summary

	standard = render_text(report, "standard")
	assert "Confucian: not a verdict - missing: confucian.humane_concern" in standard
	assert "Engine reasoning:" in standard

	document = report_document(report)
	confucian_document = next(
		entry for entry in document["engines"] if entry["engine_id"] == "confucian"
	)
	assert confucian_document["status"] == "undetermined"
	assert confucian_document["judgment_status"] == "undetermined"
	assert "verdict" not in confucian_document
	assert "core_projection" not in confucian_document
	assert confucian_document["missing"] == list(confucian.missing)
	assert confucian_document["inapplicable"] == []
	assert confucian_document["explanation"] is None


@dataclass(frozen=True, slots=True)
class FindingPremises:
	"""A test-only premise view for engines that report a non-verdict finding."""

	flag: bool


class FindingVerdict(PhilosophicalMoralValue):
	"""A test-only vocabulary with three distinct non-determinate findings."""

	CONFLICTING = auto()
	NOT_APPLICABLE = auto()
	INSUFFICIENT_INFORMATION = auto()

	def to_core(self) -> MoralValue:
		"""Project every finding onto the comparison scale without ranking it."""
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe the finding in the test vocabulary."""
		return f"The test tradition reports {self.name.replace('_', ' ').lower()}."


def _finding_definition(engine_id: str) -> PremiseDefinition:
	"""Build one test-only boolean premise for a finding engine."""
	return PremiseDefinition(
		key=f"{engine_id}.flag",
		title="Flag",
		description="A test-only premise.",
		semantics="The test case author sets a flag.",
		semantics_id=f"{engine_id}.flag.v1",
		owner="test",
		value_type=BooleanType(),
		domain_note="True or false.",
	)


def _finding_contract(
	engine_id: str,
	display_name: str,
	definition: PremiseDefinition,
) -> EngineContract:
	"""Build one test-only contract for a finding engine."""
	return EngineContract(
		engine_id=engine_id,
		display_name=display_name,
		version="1",
		verdict_type=FindingVerdict,
		premise_type=FindingPremises,
		bindings=(PremiseBinding(definition, "flag", "The test flag."),),
	)


CONFLICT_FINDING_DEFINITION = _finding_definition("conflict_finding")
INAPPLICABLE_FINDING_DEFINITION = _finding_definition("inapplicable_finding")
INSUFFICIENT_FINDING_DEFINITION = _finding_definition("insufficient_finding")

CONFLICT_FINDING_CONTRACT = _finding_contract(
	"conflict_finding",
	"Conflict Finding",
	CONFLICT_FINDING_DEFINITION,
)
INAPPLICABLE_FINDING_CONTRACT = _finding_contract(
	"inapplicable_finding",
	"Inapplicable Finding",
	INAPPLICABLE_FINDING_DEFINITION,
)
INSUFFICIENT_FINDING_CONTRACT = _finding_contract(
	"insufficient_finding",
	"Insufficient Finding",
	INSUFFICIENT_FINDING_DEFINITION,
)


class ConflictFindingEngine(MoralEngine[FindingPremises, FindingVerdict]):
	"""A test-only engine that reports a genuine conflict."""

	contract = CONFLICT_FINDING_CONTRACT

	def evaluate_case(self, action: str, premises: FindingPremises) -> FindingVerdict:
		"""Return the conflict finding regardless of the action text."""
		return FindingVerdict.CONFLICTING


class InapplicableFindingEngine(MoralEngine[FindingPremises, FindingVerdict]):
	"""A test-only engine that reports inapplicability as a finding."""

	contract = INAPPLICABLE_FINDING_CONTRACT

	def evaluate_case(self, action: str, premises: FindingPremises) -> FindingVerdict:
		"""Return the inapplicability finding regardless of the action text."""
		return FindingVerdict.NOT_APPLICABLE


class InsufficientFindingEngine(MoralEngine[FindingPremises, FindingVerdict]):
	"""A test-only engine that reports insufficient information as a finding."""

	contract = INSUFFICIENT_FINDING_CONTRACT

	def evaluate_case(self, action: str, premises: FindingPremises) -> FindingVerdict:
		"""Return the insufficient-information finding regardless of the action text."""
		return FindingVerdict.INSUFFICIENT_INFORMATION


def _finding_report() -> EvaluationReport:
	"""Build a report with one conflict, one inapplicable, one insufficient finding."""
	runner = MoralEngineRunner(
		engines={
			"Conflict Finding": ConflictFindingEngine(),
			"Inapplicable Finding": InapplicableFindingEngine(),
			"Insufficient Finding": InsufficientFindingEngine(),
		}
	)
	case = AssessedCase.from_entries(
		"findings",
		{
			"conflict_finding.flag": Assessment.exact(True),
			"inapplicable_finding.flag": Assessment.exact(True),
			"insufficient_finding.flag": Assessment.exact(True),
		},
		_definitions_for(runner),
	)
	return build_evaluation_report(runner.run_case("A case with three findings.", case))


def test_determined_finding_statuses_are_distinct() -> None:
	report = _finding_report()

	assert report.summary.determined == 3
	assert report.summary.undetermined == 0
	assert dict(report.summary.judgment_counts) == {
		"inapplicable": 1,
		"insufficient_information": 1,
		"conflict": 1,
	}
	assert all(engine.status is DecisionStatus.DETERMINED for engine in report.engines)
	assert all(engine.verdict is not None for engine in report.engines)
	# None of these findings is a determinate moral judgment, so none enters the
	# lossy projection comparison.
	assert report.projection_groups == ()
	assert report.divergence_notes[0].startswith("No engine reports a determinate judgment")

	summary = render_text(report, "summary")
	assert "Outcome: 1 inapplicable, 1 insufficient information, 1 conflict." in summary
	assert "Conflicting [conflict]" in summary
	assert "Not Applicable [inapplicable]" in summary
	assert "Insufficient Information [insufficient information]" in summary
	assert "Comparison projection (lossy): no determinate engine" in summary

	document = report_document(report)
	entries = {entry["engine_id"]: entry for entry in document["engines"]}
	assert entries["conflict_finding"]["judgment_status"] == "conflict"
	assert entries["inapplicable_finding"]["judgment_status"] == "inapplicable"
	assert entries["insufficient_finding"]["judgment_status"] == "insufficient_information"
	for entry in entries.values():
		assert entry["status"] == "determined"
		assert "verdict" in entry
		assert entry["core_projection"] == "NEUTRAL"


def test_undetermined_inapplicable_premise_is_distinct_from_missing() -> None:
	runner = MoralEngineRunner(engines={"Conflict Finding": ConflictFindingEngine()})
	case = AssessedCase.from_entries(
		"inapplicable_premise",
		{
			"conflict_finding.flag": Assessment.inapplicable(
				"The case author declares that no such duty applies."
			)
		},
		_definitions_for(runner),
	)
	report = build_evaluation_report(runner.run_case("An inapplicable premise.", case))
	engine = report.engines[0]

	assert engine.status is DecisionStatus.UNDETERMINED
	assert engine.verdict is None
	assert engine.judgment_status.value == "inapplicable"
	assert engine.missing == ()
	assert engine.constrained == ()
	assert engine.inapplicable == ("conflict_finding.flag",)

	summary = render_text(report, "summary")
	assert "No verdict (1 engine; not a neutral verdict):" in summary
	assert "Declared inapplicable: Conflict Finding" in summary
	assert "not supplied" not in summary

	standard = render_text(report, "standard")
	assert "Conflict Finding: not a verdict - inapplicable: conflict_finding.flag" in standard

	document = report_document(report)
	entry = document["engines"][0]
	assert entry["status"] == "undetermined"
	assert entry["judgment_status"] == "inapplicable"
	assert entry["missing"] == []
	assert entry["constrained"] == []
	assert entry["inapplicable"] == ["conflict_finding.flag"]
	assert "verdict" not in entry
	assert entry["explanation"] is None


def test_partial_basis_reports_what_decided_the_result() -> None:
	runner = MoralEngineRunner(select=["ethics_of_care"])
	case = AssessedCase.from_entries(
		"partial_care",
		{"trust_impact.impact_type": Assessment.exact((RelationshipImpact.EXPLOITS,))},
		_definitions_for(runner),
	)
	report = build_evaluation_report(
		runner.run_case("An assessor reports an exploited relationship.", case)
	)
	engine = report.engines[0]

	assert engine.status is DecisionStatus.DETERMINED
	assert engine.partial_basis is True
	assert engine.verdict is not None
	assert engine.verdict.label == "Uncaring"
	assert engine.decisive_premises == ("trust_impact.impact_type",)
	assert engine.considered_premises == ("trust_impact.impact_type",)
	assert engine.branch_id == "explicit_exploitation_sufficient_subset"
	assert engine.explanation is not None
	assert "EXPLOITS" in engine.explanation
	assert "trust_impact.relationships_affected" in engine.missing
	assert "consequences.individual_impact" in engine.missing

	summary = render_text(report, "summary")
	assert "Uncaring [partial basis]" in summary
	assert summary.count("Partial basis:") == 1
	assert "although not all declared premises were assessed" in " ".join(summary.split())

	standard = render_text(report, "standard")
	assert "Basis: partial basis; a sufficient supplied subset decided this result" in standard
	assert "Decisive premises: trust_impact.impact_type" in standard
	assert "Not needed for this result: missing:" in standard
	assert "Why: The assessor reports an explicit EXPLOITS relation." in standard

	markdown_summary = render_markdown(report, "summary")
	assert "Uncaring [partial basis]" in markdown_summary
	assert markdown_summary.count("Partial basis:") == 1

	document = report_document(report)
	entry = document["engines"][0]
	assert entry["partial_basis"] is True
	assert entry["decisive_premises"] == ["trust_impact.impact_type"]
	assert entry["considered_premises"] == ["trust_impact.impact_type"]
	assert entry["branch_id"] == "explicit_exploitation_sufficient_subset"
	assert entry["explanation"].startswith("The assessor reports an explicit EXPLOITS")
	assert "trust_impact.relationships_affected" in entry["missing"]
	assert entry["public_sources"]
	assert entry["evaluand"]
	assert entry["question"]
	assert entry["interpretation_id"]
	assert entry["maturity"] == "defensible-with-limitations"


def test_all_28_engines_are_reported_in_every_level() -> None:
	report = _empty_default_report()
	engine_names = [engine.display_name for engine in report.engines]

	assert report.summary.total == 28
	assert report.summary.determined == 0
	assert report.summary.undetermined == 28
	assert report.summary.judgment_counts == (("undetermined", 28),)
	assert len(set(engine_names)) == 28

	summary = render_text(report, "summary")
	standard = render_text(report, "standard")
	verbose = render_text(report, "verbose")
	for display_name in engine_names:
		assert display_name in summary
		assert display_name in standard
		assert display_name in verbose
	assert "No verdict (28 engines; not a neutral verdict):" in summary
	assert "Not supplied:" in summary
	assert "Engine detail:" not in summary
	assert "Engine detail:" in verbose
	assert "Supplied premises:" in verbose
	assert "Diagnostics:" in verbose
	assert "Report schema: 2" in verbose
	# Text levels use headings and lists, not one undifferentiated table.
	assert "---+---" not in summary
	assert "---+---" not in standard
	assert len(summary) < len(standard) < len(verbose)

	markdown_summary = render_markdown(report, "summary")
	markdown_standard = render_markdown(report, "standard")
	markdown_verbose = render_markdown(report, "verbose")
	assert "### Engine reasoning" not in markdown_summary
	assert "### Engine reasoning" in markdown_standard
	assert "### Engine detail" not in markdown_standard
	assert "### Engine detail" in markdown_verbose
	assert "### Supplied premises" in markdown_verbose
	assert "### Diagnostics" in markdown_verbose
	assert len(markdown_summary) < len(markdown_standard) < len(markdown_verbose)

	document = report_document(report)
	assert len(document["engines"]) == 28
	for entry in document["engines"]:
		assert entry["status"] == "undetermined"
		assert entry["judgment_status"] == "undetermined"
		assert entry["missing"]
		assert entry["constrained"] == []
		assert entry["inapplicable"] == []
		assert entry["explanation"] is None
		assert entry["branch_id"] is None
		assert entry["decisive_premises"] == []
		assert entry["considered_premises"] == []
		assert entry["sources"] == []
		assert isinstance(entry["public_sources"], list)
		assert entry["limitations"] == []
		assert "verdict" not in entry
		assert "core_projection" not in entry


def test_summary_standard_verbose_and_full_alias() -> None:
	report = _ordinary_report()
	summary = render_text(report, "summary")
	standard = render_text(report, "standard")
	verbose = render_text(report, "verbose")
	full = render_text(report, "full")

	assert summary.startswith("Evaluation report: ordinary_case")
	assert summary != standard != verbose
	assert full == verbose
	assert "Verdicts:" in summary
	assert "Engine reasoning:" not in summary
	assert "Divergence notes:" not in summary
	assert "Engine reasoning:" in standard
	assert "Divergence notes:" in standard
	assert "Supplied premises:" in standard
	assert "Engine detail:" not in standard
	assert "Supplied premises:" in verbose
	assert "Engine detail:" in verbose
	assert "Diagnostics:" in verbose
	assert len(verbose) > len(standard) > len(summary)
	assert "Kantian: Permissible From Duty" in summary
	assert "Kantian: Permissible From Duty" in verbose
	assert summary.count("Comparison projection (lossy):") == 1

	markdown_summary = render_markdown(report, "summary")
	markdown_standard = render_markdown(report, "standard")
	markdown_verbose = render_markdown(report, "verbose")
	markdown_full = render_markdown(report, "full")
	assert "## Evaluation report: ordinary_case" in markdown_summary
	assert "### Verdicts" in markdown_summary
	assert "### Engine reasoning" not in markdown_summary
	assert "### Engine reasoning" in markdown_standard
	assert "### Engine detail" not in markdown_standard
	assert "### Engine detail" in markdown_verbose
	assert "### Supplied premises" in markdown_verbose
	assert "#### Kantian" in markdown_verbose
	assert markdown_full == markdown_verbose
	assert len(markdown_verbose) > len(markdown_standard) > len(markdown_summary)

	with pytest.raises(ValueError):
		render_text(report, "bogus")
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

	assert "Outcome: 3 determinate." in summary
	assert "Outcome: 3 determinate." in summary
	assert "- **Outcome:** 3 determinate" in listing
	assert document["summary"] == {
		"total": 3,
		"determined": 3,
		"undetermined": 0,
		"engines_with_verdict": 3,
		"engines_without_verdict": 0,
		"determinate_judgments": 3,
		"non_determinate_judgments": 0,
		"judgment_counts": {"determinate": 3},
	}
	summary_flat = " ".join(summary.split())
	assert PROJECTION_CAVEAT_SHORT in summary_flat
	assert PROJECTION_CAVEAT in " ".join(render_text(report, "standard").split())
	assert PROJECTION_CAVEAT_SHORT in listing
	assert document["projection"]["caveat"] == PROJECTION_CAVEAT

	# The readable summary states the projection once; it does not repeat a
	# GOOD/BAD/NEUTRAL label on every engine line.
	assert summary.count("Comparison projection (lossy):") == 1
	assert "Core projection:" not in summary
	assert summary.count("GOOD") <= 3

	assert [entry["engine_id"] for entry in document["engines"]] == [
		engine.engine_id for engine in report.engines
	]
	assert [group["core"] for group in document["projection"]["groups"]] == [
		group.core for group in report.projection_groups
	]


def test_json_is_clean_deterministic_and_stable() -> None:
	first = report_document(_ordinary_report())
	second = report_document(_ordinary_report())
	assert first == second

	text = json.dumps(first, ensure_ascii=False)
	assert json.loads(text) == first
	assert "\x1b" not in text
	for forbidden in ("Running", "Loading", "Done"):
		assert forbidden not in text
	for key in ("progress", "stdout", "stderr", "status_line", "detail"):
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

	stable_fields = [
		"engine_id",
		"display_name",
		"contract_version",
		"implementation_id",
		"canonical",
		"status",
		"judgment_status",
		"partial_basis",
		"evaluand",
		"question",
		"interpretation_id",
		"maturity",
		"premises",
		"missing",
		"constrained",
		"inapplicable",
		"branch_id",
		"decisive_premises",
		"considered_premises",
		"explanation",
		"sources",
		"public_sources",
		"limitations",
	]
	for entry in first["engines"]:
		positions = [list(entry).index(field) for field in stable_fields]
		assert positions == sorted(positions)
		assert all(field in entry for field in stable_fields)
		assert isinstance(entry["missing"], list)
		assert isinstance(entry["considered_premises"], list)
		assert isinstance(entry["sources"], list)
		assert isinstance(entry["public_sources"], list)
		assert isinstance(entry["limitations"], list)


def test_summary_rejects_counts_that_do_not_match_the_engines() -> None:
	with pytest.raises(ValueError):
		ReportSummary(
			total=2,
			determined=1,
			undetermined=1,
			judgment_counts=(("determinate", 1),),
		)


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


def _reporting_report() -> EvaluationReport:
	"""Build a report for the test-only verdict that publishes reporting fields."""
	runner = MoralEngineRunner(engines={"Reporting Engine": ReportingEngine()})
	case = AssessedCase.from_entries(
		"reporting_case",
		{"reporting.score": Assessment.exact(3)},
		_definitions_for(runner),
	)
	return build_evaluation_report(runner.run_case("A reporting test.", case))


def test_optional_verdict_reporting_fields() -> None:
	report = _reporting_report()
	engine = report.engines[0]

	assert engine.decisive_premises == ("reporting.score",)
	assert engine.explanation == (
		"The score was present, so the test rule returned its reported verdict."
	)
	assert engine.sources == ("Test source, passage 1.",)
	assert engine.limitations == ("This is a test-only verdict.",)

	standard = render_text(report, "standard")
	assert "Engines that published an execution explanation:" in standard
	assert "Why: The score was present" in standard
	assert "Decisive premises: reporting.score" in standard
	assert "Test source, passage 1." in render_text(report, "verbose")
	assert "Test source, passage 1." not in standard
	assert "This is a test-only verdict." in render_text(report, "verbose")
	assert "This is a test-only verdict." not in standard

	verbose = render_text(report, "verbose")
	full = render_text(report, "full")
	assert verbose == full
	assert "Explanation: The score was present" in verbose
	assert "Sources:" in verbose

	markdown = render_markdown(report, "verbose")
	assert "**Decisive premises:** reporting.score" in markdown
	assert "**Explanation:** The score was present" in markdown
	assert "Test source, passage 1." in markdown
	assert "This is a test-only verdict." in markdown

	document = report_document(report)
	engine_document = document["engines"][0]
	assert engine_document["decisive_premises"] == ["reporting.score"]
	assert engine_document["explanation"].startswith("The score was present")
	assert engine_document["sources"] == ["Test source, passage 1."]
	assert engine_document["limitations"] == ["This is a test-only verdict."]


def test_no_explanation_is_invented_when_none_was_published() -> None:
	report = _finding_report()
	summary = render_text(report, "summary")
	standard = render_text(report, "standard")
	verbose = render_text(report, "verbose")
	document = report_document(report)

	assert all(engine.explanation is None for engine in report.engines)
	assert "Engines that published no execution explanation:" in standard
	assert "No reason is reconstructed for these engines" in standard
	assert "Why:" not in standard
	assert "Explanation: not published by this engine; none is inferred" in verbose
	# The compact summary still states the lossy-projection caveat.
	assert summary.count("Comparison projection (lossy):") == 1
	for entry in document["engines"]:
		assert entry["explanation"] is None
		assert entry["branch_id"] is None
		assert entry["decisive_premises"] == []
		assert entry["sources"] == []
		assert entry["limitations"] == []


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
	verbose = render_text(with_analysis, "verbose")
	assert "Analysis: Sample analysis (informational)" in summary
	assert "The section is supplied by the caller." in verbose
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


def test_report_rendering_does_not_mutate_the_report() -> None:
	report = _ordinary_report()
	before = report_document(report)
	render_text(report, "summary")
	render_text(report, "standard")
	render_text(report, "verbose")
	render_markdown(report, "verbose")
	after = report_document(report)
	assert before == after
	assert isinstance(before, dict) and before
	# The JSON document has no presentation instruction or detail marker.
	assert "detail" not in before


def test_engine_metadata_is_preserved_for_every_engine() -> None:
	report = _empty_default_report()
	for engine in report.engines:
		assert isinstance(engine.contract_version, str) and engine.contract_version
		assert isinstance(engine.implementation_id, str) and engine.implementation_id
		assert isinstance(engine.evaluand, str) and engine.evaluand
		assert isinstance(engine.question, str)
		assert isinstance(engine.interpretation_id, str)
		assert isinstance(engine.maturity, str) and engine.maturity
		assert isinstance(engine.public_sources, tuple)
		assert isinstance(engine.premises, tuple) and engine.premises
	document = report_document(report)
	entry = next(entry for entry in document["engines"] if entry["engine_id"] == "ethics_of_care")
	assert entry["evaluand"]
	assert entry["question"]
	assert entry["interpretation_id"]
	assert entry["maturity"]
	assert entry["public_sources"]
	assert isinstance(entry["canonical"], bool)
