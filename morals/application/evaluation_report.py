# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""One authoritative evaluation report and its text, Markdown, and JSON forms.

The runner returns a :class:`~morals.philosophy.runner.ProfileResult`. This
module turns that result into one frozen :class:`EvaluationReport`, and every
presentation form is derived from the report rather than recomputed from the
runner. Text and Markdown have a readable ``summary`` mode and a ``full`` mode;
JSON is the versioned, deterministic :func:`report_document`.

The report is deliberately independent of any one tradition's vocabulary. It
reads the authoritative verdict through ``str(value)``, ``value.name``,
``value.moral_quality()``, and ``value.to_core()``, and it reads engine identity
and declared premises from the engine contract. The core value is labelled a
*lossy comparison projection*, never a consensus or a replacement verdict.

A verdict type may optionally publish additional reporting detail without this
module knowing the tradition. If the verdict object has an attribute or a
zero-argument method named ``decisive_premises``, ``explanation``, ``sources``,
or ``limitations``, the builder carries it into the report. The first-pass
engines do not publish these yet, so those fields are empty; a later judgment
record can fill them.
"""

import json
import textwrap
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping, Optional, Sequence, TypedDict

from .._version import __version__
from ..adapters.revision import engine_revision
from ..philosophy.assessment import AssessedCase, AssessmentKind, AssessmentSource
from ..philosophy.contracts import PREMISE_CONTRACT_VERSION
from ..philosophy.engine import DecisionStatus, EngineDecision
from ..philosophy.registry import EngineRegistration
from ..philosophy.runner import ProfileResult
from ..philosophy.values import PhilosophicalMoralValue

REPORT_SCHEMA_VERSION = "1"
REPORT_DOCUMENT_KIND = "evaluation-report"
REPORT_DETAIL_LEVELS = ("summary", "full")
CORE_VALUES = ("GOOD", "BAD", "NEUTRAL")

PROJECTION_CAVEAT = (
	"The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each "
	"tradition's own verdict. Equal core values do not show that engines agree, "
	"and different core values do not show that one engine is wrong. The "
	"authoritative verdict is the engine's own verdict."
)


def _require_non_empty_string(value: Any, name: str) -> None:
	"""Raise unless a field is a non-empty string."""
	if not isinstance(value, str) or not value:
		raise TypeError(f"{name} must be a non-empty string")


def _require_string_tuple(value: Any, name: str) -> None:
	"""Raise unless a field is a tuple of non-empty strings."""
	if not isinstance(value, tuple) or not all(isinstance(item, str) and item for item in value):
		raise TypeError(f"{name} must be a tuple of non-empty strings")


def _require_count(value: Any, name: str) -> None:
	"""Raise unless a field is a nonnegative integer that is not a boolean."""
	if isinstance(value, bool) or not isinstance(value, int) or value < 0:
		raise TypeError(f"{name} must be a nonnegative integer")


@dataclass(frozen=True)
class PremiseReport:
	"""One supplied premise, kept in the report's own typed form."""

	key: str
	title: str
	kind: AssessmentKind
	source: AssessmentSource
	value: Any = None
	constraint: Optional[Mapping[str, Any]] = None
	reason: Optional[str] = None

	def __post_init__(self) -> None:
		_require_non_empty_string(self.key, "key")
		_require_non_empty_string(self.title, "title")
		if not isinstance(self.kind, AssessmentKind):
			raise TypeError("kind must be an AssessmentKind")
		if not isinstance(self.source, AssessmentSource):
			raise TypeError("source must be an AssessmentSource")
		if self.kind is AssessmentKind.EXACT:
			if self.value is None:
				raise ValueError("an exact premise report needs a value")
			if self.constraint is not None or self.reason is not None:
				raise ValueError("an exact premise report cannot carry a constraint or reason")
		elif self.kind is AssessmentKind.CONSTRAINED:
			if self.constraint is None:
				raise ValueError("a constrained premise report needs a constraint")
			if self.value is not None or self.reason is not None:
				raise ValueError("a constrained premise report cannot carry a value or reason")
		else:
			if not isinstance(self.reason, str) or not self.reason:
				raise ValueError("an inapplicable premise report needs a reason")
			if self.value is not None or self.constraint is not None:
				raise ValueError(
					"an inapplicable premise report cannot carry a value or constraint"
				)


@dataclass(frozen=True)
class EngineVerdictReport:
	"""One determined engine's authoritative verdict and its comparison label."""

	label: str
	member: str
	verdict_type: str
	quality: str
	core_projection: str

	def __post_init__(self) -> None:
		_require_non_empty_string(self.label, "label")
		_require_non_empty_string(self.member, "member")
		_require_non_empty_string(self.verdict_type, "verdict_type")
		_require_non_empty_string(self.quality, "quality")
		_require_non_empty_string(self.core_projection, "core_projection")
		if self.core_projection not in CORE_VALUES:
			raise ValueError(
				f"core_projection must be one of {', '.join(CORE_VALUES)}; "
				f"got {self.core_projection!r}"
			)


@dataclass(frozen=True)
class EngineReport:
	"""One selected engine's entry in the evaluation report."""

	engine_id: str
	display_name: str
	contract_version: str
	implementation_id: str
	canonical: bool
	status: DecisionStatus
	premises: tuple[str, ...]
	missing: tuple[str, ...]
	constrained: tuple[str, ...]
	inapplicable: tuple[str, ...]
	verdict: Optional[EngineVerdictReport]
	decisive_premises: Optional[tuple[str, ...]]
	explanation: Optional[str]
	sources: tuple[str, ...]
	limitations: tuple[str, ...]

	def __post_init__(self) -> None:
		_require_non_empty_string(self.engine_id, "engine_id")
		_require_non_empty_string(self.display_name, "display_name")
		_require_non_empty_string(self.contract_version, "contract_version")
		_require_non_empty_string(self.implementation_id, "implementation_id")
		if not isinstance(self.canonical, bool):
			raise TypeError("canonical must be a boolean")
		if not isinstance(self.status, DecisionStatus):
			raise TypeError("status must be a DecisionStatus")
		_require_string_tuple(self.premises, "premises")
		_require_string_tuple(self.missing, "missing")
		_require_string_tuple(self.constrained, "constrained")
		_require_string_tuple(self.inapplicable, "inapplicable")
		_require_string_tuple(self.sources, "sources")
		_require_string_tuple(self.limitations, "limitations")
		if self.decisive_premises is not None:
			_require_string_tuple(self.decisive_premises, "decisive_premises")
			if not self.decisive_premises:
				raise ValueError("decisive_premises must be None or non-empty")
		if self.explanation is not None:
			_require_non_empty_string(self.explanation, "explanation")
		if self.status is DecisionStatus.DETERMINED:
			if self.verdict is None:
				raise ValueError("a determined engine report needs a verdict")
			if self.missing or self.constrained or self.inapplicable:
				raise ValueError("a determined engine report cannot carry unresolved premises")
		else:
			if self.verdict is not None:
				raise ValueError("an undetermined engine report cannot carry a verdict")
			if not (self.missing or self.constrained or self.inapplicable):
				raise ValueError("an undetermined engine report needs an unresolved premise")


@dataclass(frozen=True)
class CaseReport:
	"""The evaluated case's identity and supplied premises."""

	label: str
	action: str
	premises: tuple[PremiseReport, ...]

	def __post_init__(self) -> None:
		_require_non_empty_string(self.label, "label")
		_require_non_empty_string(self.action, "action")
		if not isinstance(self.premises, tuple) or not all(
			isinstance(premise, PremiseReport) for premise in self.premises
		):
			raise TypeError("premises must be a tuple of PremiseReport values")


@dataclass(frozen=True)
class ProfileReport:
	"""The selected profile's identity and premise surface."""

	contract_version: str
	engine_ids: tuple[str, ...]
	premise_keys: tuple[str, ...]

	def __post_init__(self) -> None:
		_require_non_empty_string(self.contract_version, "contract_version")
		_require_string_tuple(self.engine_ids, "engine_ids")
		if not self.engine_ids:
			raise ValueError("engine_ids must not be empty")
		_require_string_tuple(self.premise_keys, "premise_keys")


@dataclass(frozen=True)
class ReportSummary:
	"""Counts of determined and undetermined engines."""

	total: int
	determined: int
	undetermined: int

	def __post_init__(self) -> None:
		_require_count(self.total, "total")
		_require_count(self.determined, "determined")
		_require_count(self.undetermined, "undetermined")
		if self.total != self.determined + self.undetermined:
			raise ValueError("total must equal determined plus undetermined")


@dataclass(frozen=True)
class ProjectionGroup:
	"""The determined engines that share one lossy core projection."""

	core: str
	engines: tuple[str, ...]

	def __post_init__(self) -> None:
		_require_non_empty_string(self.core, "core")
		if self.core not in CORE_VALUES:
			raise ValueError(f"core must be one of {', '.join(CORE_VALUES)}; got {self.core!r}")
		_require_string_tuple(self.engines, "engines")
		if not self.engines:
			raise ValueError("a projection group needs at least one engine")


@dataclass(frozen=True)
class ConsistencyNoteReport:
	"""One cross-engine observation produced by the consistency pass."""

	check_id: str
	engine_ids: tuple[str, ...]
	scope: str
	message: str

	def __post_init__(self) -> None:
		_require_non_empty_string(self.check_id, "check_id")
		_require_string_tuple(self.engine_ids, "engine_ids")
		_require_non_empty_string(self.scope, "scope")
		_require_non_empty_string(self.message, "message")


@dataclass(frozen=True)
class SkippedCheckReport:
	"""Why one consistency check did not run."""

	check_id: str
	reason: str
	detail: str

	def __post_init__(self) -> None:
		_require_non_empty_string(self.check_id, "check_id")
		_require_non_empty_string(self.reason, "reason")
		if not isinstance(self.detail, str):
			raise TypeError("detail must be a string")


@dataclass(frozen=True)
class ConsistencyReport:
	"""Consistency checks that ran, checks that were skipped, and findings."""

	checks_run: tuple[str, ...]
	checks_skipped: tuple[SkippedCheckReport, ...]
	notes: tuple[ConsistencyNoteReport, ...]

	def __post_init__(self) -> None:
		_require_string_tuple(self.checks_run, "checks_run")
		if not isinstance(self.checks_skipped, tuple) or not all(
			isinstance(skipped, SkippedCheckReport) for skipped in self.checks_skipped
		):
			raise TypeError("checks_skipped must be a tuple of SkippedCheckReport values")
		if not isinstance(self.notes, tuple) or not all(
			isinstance(note, ConsistencyNoteReport) for note in self.notes
		):
			raise TypeError("notes must be a tuple of ConsistencyNoteReport values")


@dataclass(frozen=True)
class AnalysisReport:
	"""An optional analysis section supplied by another analysis layer.

	This module does not run a sufficiency or relevance analysis. A caller that
	has one can attach its public summary here; the report renders it without
	depending on the analysis module's document schema.
	"""

	title: str
	status: str
	summary: str
	details: tuple[str, ...] = ()

	def __post_init__(self) -> None:
		_require_non_empty_string(self.title, "title")
		_require_non_empty_string(self.status, "status")
		_require_non_empty_string(self.summary, "summary")
		_require_string_tuple(self.details, "details")


@dataclass(frozen=True)
class EvaluationReport:
	"""The authoritative report for one selected-profile evaluation."""

	schema_version: str
	case: CaseReport
	profile: ProfileReport
	engines: tuple[EngineReport, ...]
	summary: ReportSummary
	projection_groups: tuple[ProjectionGroup, ...]
	divergence_notes: tuple[str, ...]
	projection_caveat: str
	consistency: ConsistencyReport
	analysis: Optional[AnalysisReport]
	engine_version: str
	engine_revision: str

	def __post_init__(self) -> None:
		_require_non_empty_string(self.schema_version, "schema_version")
		if not isinstance(self.case, CaseReport):
			raise TypeError("case must be a CaseReport")
		if not isinstance(self.profile, ProfileReport):
			raise TypeError("profile must be a ProfileReport")
		if not isinstance(self.engines, tuple) or not self.engines:
			raise TypeError("engines must be a non-empty tuple of EngineReport values")
		if not all(isinstance(engine, EngineReport) for engine in self.engines):
			raise TypeError("engines must be a non-empty tuple of EngineReport values")
		if tuple(engine.engine_id for engine in self.engines) != self.profile.engine_ids:
			raise ValueError("engines must follow the profile's engine order")
		if not isinstance(self.summary, ReportSummary):
			raise TypeError("summary must be a ReportSummary")
		if self.summary.total != len(self.engines):
			raise ValueError("summary total must match the engine count")
		determined = sum(1 for engine in self.engines if engine.status is DecisionStatus.DETERMINED)
		if self.summary.determined != determined:
			raise ValueError("summary determined count must match the engine entries")
		if self.summary.undetermined != len(self.engines) - determined:
			raise ValueError("summary undetermined count must match the engine entries")
		if not isinstance(self.projection_groups, tuple) or not all(
			isinstance(group, ProjectionGroup) for group in self.projection_groups
		):
			raise TypeError("projection_groups must be a tuple of ProjectionGroup values")
		_require_string_tuple(self.divergence_notes, "divergence_notes")
		_require_non_empty_string(self.projection_caveat, "projection_caveat")
		if not isinstance(self.consistency, ConsistencyReport):
			raise TypeError("consistency must be a ConsistencyReport")
		if self.analysis is not None and not isinstance(self.analysis, AnalysisReport):
			raise TypeError("analysis must be an AnalysisReport or None")
		_require_non_empty_string(self.engine_version, "engine_version")
		_require_non_empty_string(self.engine_revision, "engine_revision")
		grouped: list[str] = []
		core_by_engine: dict[str, str] = {}
		for group in self.projection_groups:
			grouped.extend(group.engines)
			for display_name in group.engines:
				core_by_engine[display_name] = group.core
		if len(grouped) != len(set(grouped)):
			raise ValueError("an engine may appear in only one projection group")
		for engine in self.engines:
			if engine.status is not DecisionStatus.DETERMINED:
				continue
			if engine.verdict is None:
				raise ValueError("a determined engine report needs a verdict")
			if core_by_engine.get(engine.display_name) != engine.verdict.core_projection:
				raise ValueError(
					"projection groups must match each determined engine's core projection"
				)
		determined_names = {
			engine.display_name
			for engine in self.engines
			if engine.status is DecisionStatus.DETERMINED
		}
		if set(grouped) != determined_names:
			raise ValueError("projection groups must cover exactly the determined engines")


def _freeze_json(value: Any) -> Any:
	"""Freeze a JSON-ready value so the report cannot be changed through it."""
	if isinstance(value, Mapping):
		return MappingProxyType({str(key): _freeze_json(item) for key, item in value.items()})
	if isinstance(value, (list, tuple)):
		return tuple(_freeze_json(item) for item in value)
	return value


def _json_ready(value: Any) -> Any:
	"""Return the JSON-ready form of a frozen report value."""
	if isinstance(value, Mapping):
		return {str(key): _json_ready(item) for key, item in value.items()}
	if isinstance(value, tuple):
		return [_json_ready(item) for item in value]
	return value


def _presented_verdict_field(value: PhilosophicalMoralValue, name: str) -> Any:
	"""Read an optional reporting attribute or zero-argument method."""
	presented = getattr(value, name, None)
	if presented is None:
		return None
	if callable(presented):
		return presented()
	return presented


def _optional_verdict_strings(value: PhilosophicalMoralValue, name: str) -> tuple[str, ...]:
	"""Read an optional sequence of strings published by a verdict."""
	presented = _presented_verdict_field(value, name)
	if presented is None:
		return ()
	if not isinstance(presented, (tuple, list)):
		raise TypeError(f"{name} on {type(value).__name__} must be a sequence of strings")
	items = tuple(presented)
	if not all(isinstance(item, str) and item for item in items):
		raise TypeError(f"{name} on {type(value).__name__} must be a sequence of non-empty strings")
	return items


def _optional_verdict_text(value: PhilosophicalMoralValue, name: str) -> Optional[str]:
	"""Read an optional non-empty string published by a verdict."""
	presented = _presented_verdict_field(value, name)
	if presented is None:
		return None
	if not isinstance(presented, str) or not presented:
		raise TypeError(f"{name} on {type(value).__name__} must be a non-empty string")
	return presented


def _case_premises(case: AssessedCase) -> tuple[PremiseReport, ...]:
	"""Copy the case's supplied premises into report entries."""
	premises: list[PremiseReport] = []
	for key in case.assessed_keys():
		assessment = case.entries[key]
		definition = case.definitions[key]
		if assessment.kind is AssessmentKind.EXACT:
			premises.append(
				PremiseReport(
					key=key,
					title=definition.title,
					kind=assessment.kind,
					source=assessment.source,
					value=_freeze_json(definition.value_type.to_json_value(assessment.value)),
				)
			)
		elif assessment.kind is AssessmentKind.CONSTRAINED:
			constraint = assessment.constraint
			if constraint is None:  # Defensive; Assessment validates this.
				raise ValueError(f"constrained premise {key!r} has no constraint")
			premises.append(
				PremiseReport(
					key=key,
					title=definition.title,
					kind=assessment.kind,
					source=assessment.source,
					constraint=_freeze_json(constraint.to_document(definition.value_type)),
				)
			)
		else:
			reason = assessment.reason
			if reason is None:  # Defensive; Assessment validates this.
				raise ValueError(f"inapplicable premise {key!r} has no reason")
			premises.append(
				PremiseReport(
					key=key,
					title=definition.title,
					kind=assessment.kind,
					source=assessment.source,
					reason=reason,
				)
			)
	return tuple(premises)


def _engine_report(registration: EngineRegistration, decision: EngineDecision) -> EngineReport:
	"""Build one engine entry from a validated decision and its registration."""
	contract = registration.contract
	premises = tuple(binding.definition.key for binding in contract.bindings)
	verdict: Optional[EngineVerdictReport] = None
	decisive_premises: Optional[tuple[str, ...]] = None
	explanation: Optional[str] = None
	sources: tuple[str, ...] = ()
	limitations: tuple[str, ...] = ()
	if decision.status is DecisionStatus.DETERMINED:
		value = decision.value
		if value is None:  # Defensive; EngineDecision validates this.
			raise ValueError(f"determined decision for {decision.engine_id!r} has no value")
		# The enum member name is the stable machine identity; the label is a
		# presentation form for a reader. Replacing underscores keeps the
		# tradition's wording visible without exposing Python naming syntax.
		verdict = EngineVerdictReport(
			label=str(value).replace("_", " "),
			member=value.name,
			verdict_type=type(value).__name__,
			quality=value.moral_quality(),
			core_projection=value.to_core().name,
		)
		published = _optional_verdict_strings(value, "decisive_premises")
		decisive_premises = published or None
		explanation = _optional_verdict_text(value, "explanation")
		sources = _optional_verdict_strings(value, "sources")
		limitations = _optional_verdict_strings(value, "limitations")
	return EngineReport(
		engine_id=decision.engine_id,
		display_name=decision.display_name,
		contract_version=contract.version,
		implementation_id=registration.implementation_id,
		canonical=registration.canonical,
		status=decision.status,
		premises=premises,
		missing=decision.missing,
		constrained=decision.constrained,
		inapplicable=decision.inapplicable,
		verdict=verdict,
		decisive_premises=decisive_premises,
		explanation=explanation,
		sources=sources,
		limitations=limitations,
	)


def _projection_groups(engines: tuple[EngineReport, ...]) -> tuple[ProjectionGroup, ...]:
	"""Group determined engines by their lossy core projection."""
	grouped: dict[str, list[str]] = {}
	for engine in engines:
		if engine.status is not DecisionStatus.DETERMINED:
			continue
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		grouped.setdefault(engine.verdict.core_projection, []).append(engine.display_name)
	groups: list[ProjectionGroup] = []
	for core in CORE_VALUES:
		display_names = grouped.get(core)
		if display_names:
			groups.append(ProjectionGroup(core=core, engines=tuple(display_names)))
	return tuple(groups)


def _group_text(groups: tuple[ProjectionGroup, ...]) -> str:
	"""Render projection groups as ``CORE - engines`` segments."""
	return "; ".join(f"{group.core} - {', '.join(group.engines)}" for group in groups)


def _divergence_notes(
	engines: tuple[EngineReport, ...], groups: tuple[ProjectionGroup, ...]
) -> tuple[str, ...]:
	"""Describe projection differences without treating them as a decision."""
	determined = [engine for engine in engines if engine.status is DecisionStatus.DETERMINED]
	undetermined = [engine for engine in engines if engine.status is DecisionStatus.UNDETERMINED]
	notes: list[str] = []
	if not determined:
		notes.append("No engine is determined; there is no verdict to compare.")
	elif len(determined) == 1:
		notes.append(
			"Only one engine is determined; no cross-engine projection comparison is available."
		)
	elif len(groups) == 1:
		notes.append(
			f"All {len(determined)} determined engines project to {groups[0].core}; "
			"equal projection labels are not agreement in reasoning."
		)
	else:
		notes.append(
			f"Projected core values differ across {len(groups)} groups: "
			f"{_group_text(groups)}. The projection is lossy, and the traditions may "
			"be answering different questions."
		)
	if undetermined:
		names = ", ".join(engine.display_name for engine in undetermined)
		notes.append(
			f"{len(undetermined)} engine(s) are undetermined and excluded from the "
			f"projection comparison: {names}."
		)
	return tuple(notes)


def _consistency_report(result: ProfileResult) -> ConsistencyReport:
	"""Copy the runner's scoped consistency record."""
	notes = tuple(
		ConsistencyNoteReport(
			check_id=note.check_id,
			engine_ids=note.engine_ids,
			scope=note.scope,
			message=note.message,
		)
		for note in result.consistency_notes
	)
	skipped = tuple(
		SkippedCheckReport(
			check_id=check.check_id,
			reason=check.reason,
			detail=check.detail,
		)
		for check in result.consistency_scope.checks_skipped
	)
	return ConsistencyReport(
		checks_run=result.consistency_scope.checks_run,
		checks_skipped=skipped,
		notes=notes,
	)


def build_evaluation_report(
	result: ProfileResult,
	analysis: Optional[AnalysisReport] = None,
) -> EvaluationReport:
	"""Build the one authoritative report for a selected-profile result."""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	if analysis is not None and not isinstance(analysis, AnalysisReport):
		raise TypeError("analysis must be an AnalysisReport or None")
	registrations = {
		registration.contract.engine_id: registration for registration in result.registrations
	}
	engines = tuple(
		_engine_report(registrations[decision.engine_id], decision) for decision in result.decisions
	)
	determined = sum(1 for engine in engines if engine.status is DecisionStatus.DETERMINED)
	groups = _projection_groups(engines)
	return EvaluationReport(
		schema_version=REPORT_SCHEMA_VERSION,
		case=CaseReport(
			label=result.label,
			action=result.action,
			premises=_case_premises(result.case),
		),
		profile=ProfileReport(
			contract_version=PREMISE_CONTRACT_VERSION,
			engine_ids=tuple(engine.engine_id for engine in engines),
			premise_keys=tuple(premise.definition.key for premise in result.profile.premises),
		),
		engines=engines,
		summary=ReportSummary(
			total=len(engines),
			determined=determined,
			undetermined=len(engines) - determined,
		),
		projection_groups=groups,
		divergence_notes=_divergence_notes(engines, groups),
		projection_caveat=PROJECTION_CAVEAT,
		consistency=_consistency_report(result),
		analysis=analysis,
		engine_version=__version__,
		engine_revision=engine_revision(),
	)


def _require_report(report: EvaluationReport) -> None:
	"""Raise unless the argument is an evaluation report."""
	if not isinstance(report, EvaluationReport):
		raise TypeError("report must be an EvaluationReport")


def _require_detail(detail: str) -> None:
	"""Raise unless the detail level is supported."""
	if not isinstance(detail, str):
		raise TypeError("detail must be a string")
	if detail not in REPORT_DETAIL_LEVELS:
		raise ValueError(f"detail must be one of {', '.join(REPORT_DETAIL_LEVELS)}; got {detail!r}")


def _display_value(value: Any) -> str:
	"""Render one frozen JSON-ready value compactly."""
	if isinstance(value, str):
		return value
	return json.dumps(_json_ready(value), ensure_ascii=False)


def _wrapped_lines(prefix: str, text: str, width: int = 88) -> list[str]:
	"""Wrap one prose line with a hanging indent under its prefix."""
	return textwrap.wrap(
		prefix + text,
		width=width,
		subsequent_indent=" " * len(prefix),
		break_long_words=False,
		break_on_hyphens=False,
	)


def _unresolved_text(engine: EngineReport) -> str:
	"""Render an engine's unresolved premise groups."""
	parts: list[str] = []
	if engine.missing:
		parts.append(f"missing: {', '.join(engine.missing)}")
	if engine.constrained:
		parts.append(f"constrained: {', '.join(engine.constrained)}")
	if engine.inapplicable:
		parts.append(f"inapplicable: {', '.join(engine.inapplicable)}")
	return "; ".join(parts)


def _verdict_text(engine: EngineReport) -> str:
	"""Render one determined engine's authoritative verdict and meaning."""
	if engine.verdict is None:  # Defensive; EngineReport validates this.
		raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
	return f"{engine.verdict.label} - {engine.verdict.quality}"


def _projection_text(groups: tuple[ProjectionGroup, ...]) -> str:
	"""Render the projection line, or an honest absence."""
	if not groups:
		return "no determined engine"
	return _group_text(groups)


def _text_verdict_lines(report: EvaluationReport) -> list[str]:
	"""Render the summary verdict block for plain text."""
	determined = [engine for engine in report.engines if engine.status is DecisionStatus.DETERMINED]
	undetermined = [
		engine for engine in report.engines if engine.status is DecisionStatus.UNDETERMINED
	]
	lines = ["Verdicts:"]
	if determined:
		for engine in determined:
			lines.extend(_wrapped_lines(f"  {engine.display_name}: ", _verdict_text(engine)))
	else:
		lines.append("  none")
	if undetermined:
		lines.append("")
		lines.append("Undetermined (not a neutral verdict):")
		for engine in undetermined:
			lines.extend(
				_wrapped_lines(
					f"  {engine.display_name}: ",
					f"not a verdict - {_unresolved_text(engine)}",
				)
			)
	return lines


def _text_premise_line(premise: PremiseReport) -> str:
	"""Render one supplied premise for the full text report."""
	if premise.kind is AssessmentKind.EXACT:
		return f"{premise.key} = {_display_value(premise.value)} (source: {premise.source.value})"
	if premise.kind is AssessmentKind.CONSTRAINED:
		constraint = "{}" if premise.constraint is None else _display_value(premise.constraint)
		return f"{premise.key} in {constraint} (source: {premise.source.value})"
	return f"{premise.key} - inapplicable: {premise.reason} (source: {premise.source.value})"


def _text_engine_detail(engine: EngineReport) -> list[str]:
	"""Render one engine's full detail block."""
	canonical = "yes" if engine.canonical else "no"
	lines = [
		f"  {engine.display_name} ({engine.engine_id}; contract "
		f"{engine.contract_version}; canonical: {canonical})",
		f"    Implementation: {engine.implementation_id}",
	]
	lines.extend(_wrapped_lines("    Declared premises: ", ", ".join(engine.premises) or "none"))
	if engine.status is DecisionStatus.DETERMINED:
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		lines.extend(
			[
				"    Status: determined",
				f"    Verdict: {engine.verdict.label} "
				f"[{engine.verdict.member}] ({engine.verdict.verdict_type})",
			]
		)
		lines.extend(_wrapped_lines("    Meaning: ", engine.verdict.quality))
		lines.append(f"    Core projection: {engine.verdict.core_projection} (lossy)")
	else:
		lines.append("    Status: undetermined (not a verdict)")
		lines.extend(_wrapped_lines("    Unresolved: ", _unresolved_text(engine)))
	if engine.decisive_premises:
		lines.extend(_wrapped_lines("    Decisive premises: ", ", ".join(engine.decisive_premises)))
	if engine.explanation:
		lines.extend(_wrapped_lines("    Explanation: ", engine.explanation))
	if engine.sources:
		lines.extend(_wrapped_lines("    Sources: ", "; ".join(engine.sources)))
	if engine.limitations:
		lines.extend(_wrapped_lines("    Limitations: ", "; ".join(engine.limitations)))
	return lines


def _text_consistency_scope(report: ConsistencyReport) -> list[str]:
	"""Render the consistency scope and findings for plain text."""
	total = len(report.checks_run) + len(report.checks_skipped)
	lines = [
		f"Consistency scope: {len(report.checks_run)} of {total} checks ran; "
		f"{len(report.checks_skipped)} skipped."
	]
	for skipped in report.checks_skipped:
		detail = f" ({skipped.detail})" if skipped.detail else ""
		lines.append(f"  - {skipped.check_id}: {skipped.reason}{detail}")
	if report.notes:
		lines.append("Consistency notes:")
		for note in report.notes:
			lines.extend(_wrapped_lines("  - ", note.message))
	else:
		lines.append("Consistency notes: none.")
	return lines


def _text_full_lines(report: EvaluationReport) -> list[str]:
	"""Render the full-detail sections for plain text."""
	lines = ["", "Supplied premises:"]
	if report.case.premises:
		lines.extend(f"  {_text_premise_line(premise)}" for premise in report.case.premises)
	else:
		lines.append("  none")
	lines.extend(["", "Engine detail:"])
	for engine in report.engines:
		lines.extend(_text_engine_detail(engine))
	lines.append("")
	lines.extend(_text_consistency_scope(report.consistency))
	if report.analysis is not None:
		lines.append("")
		lines.append(f"Analysis: {report.analysis.title} ({report.analysis.status})")
		lines.extend(_wrapped_lines("  ", report.analysis.summary))
		for detail in report.analysis.details:
			lines.extend(_wrapped_lines("  - ", detail))
	return lines


def render_text(report: EvaluationReport, detail: str = "summary") -> str:
	"""Render the report as readable plain text in summary or full detail."""
	_require_report(report)
	_require_detail(detail)
	display_names = ", ".join(engine.display_name for engine in report.engines)
	lines: list[str] = [
		f"Evaluation report: {report.case.label}",
		f"Schema: {report.schema_version}",
	]
	lines.extend(_wrapped_lines("Action: ", report.case.action))
	lines.extend(
		[
			f"Profile: {len(report.engines)} engines: {display_names}",
			f"Supplied premises: {len(report.case.premises)}",
			"",
			f"Status: {report.summary.determined} determined, "
			f"{report.summary.undetermined} undetermined.",
			"",
		]
	)
	lines.extend(_text_verdict_lines(report))
	lines.append("")
	lines.extend(
		_wrapped_lines(
			"Comparison projection: ",
			_projection_text(report.projection_groups),
		)
	)
	lines.extend(_wrapped_lines("Caveat: ", report.projection_caveat))
	if report.analysis is not None:
		lines.append(f"Analysis: {report.analysis.title} ({report.analysis.status})")
	lines.append("Divergence notes:")
	for divergence in report.divergence_notes:
		lines.extend(_wrapped_lines("  - ", divergence))
	if report.consistency.notes:
		lines.append("Consistency notes:")
		for consistency_note in report.consistency.notes:
			lines.extend(_wrapped_lines("  - ", consistency_note.message))
	if detail == "full":
		lines.extend(_text_full_lines(report))
	lines.append("")
	lines.append(
		f"Engine: {report.engine_version} (revision {report.engine_revision}; "
		"built-in sources only; not an authentication signature)"
	)
	return "\n".join(lines).rstrip() + "\n"


def _markdown_cell(value: str) -> str:
	"""Escape a Markdown table cell."""
	return value.replace("|", "\\|").replace("\n", " ")


def _markdown_table(headers: tuple[str, ...], rows: Sequence[Sequence[str]]) -> str:
	"""Render a Markdown table with escaped cells."""
	lines = [
		"| " + " | ".join(_markdown_cell(header) for header in headers) + " |",
		"| " + " | ".join("---" for _header in headers) + " |",
	]
	for row in rows:
		lines.append("| " + " | ".join(_markdown_cell(cell) for cell in row) + " |")
	return "\n".join(lines) + "\n"


def _markdown_premise_value(premise: PremiseReport) -> str:
	"""Render one premise value or constraint for a Markdown table."""
	if premise.kind is AssessmentKind.EXACT:
		return _display_value(premise.value)
	if premise.kind is AssessmentKind.CONSTRAINED:
		return "{}" if premise.constraint is None else _display_value(premise.constraint)
	return f"inapplicable: {premise.reason}"


def _markdown_verdict_rows(
	report: EvaluationReport,
) -> list[tuple[str, ...]]:
	"""Return one row per engine for the Markdown verdict table."""
	rows: list[tuple[str, ...]] = []
	for engine in report.engines:
		if engine.status is DecisionStatus.DETERMINED:
			if engine.verdict is None:  # Defensive; EngineReport validates this.
				raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
			rows.append(
				(
					engine.display_name,
					"determined",
					engine.verdict.label,
					engine.verdict.quality,
				)
			)
		else:
			rows.append(
				(
					engine.display_name,
					"undetermined",
					"Not a verdict",
					_unresolved_text(engine),
				)
			)
	return rows


def _markdown_engine_detail(engine: EngineReport) -> list[str]:
	"""Render one engine's full detail block as Markdown."""
	canonical = "yes" if engine.canonical else "no"
	lines = [
		f"#### {engine.display_name}",
		"",
		f"- **Engine ID:** `{engine.engine_id}`",
		f"- **Contract version:** `{engine.contract_version}`",
		f"- **Implementation:** `{engine.implementation_id}`",
		f"- **Canonical:** {canonical}",
		f"- **Declared premises:** {', '.join(engine.premises) or 'none'}",
	]
	if engine.status is DecisionStatus.DETERMINED:
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		lines.extend(
			[
				"- **Status:** determined",
				f"- **Authoritative verdict:** {engine.verdict.label} "
				f"(`{engine.verdict.member}`, `{engine.verdict.verdict_type}`)",
				f"- **Meaning:** {engine.verdict.quality}",
				f"- **Core projection:** `{engine.verdict.core_projection}` (lossy)",
			]
		)
	else:
		lines.extend(
			[
				"- **Status:** undetermined (not a verdict)",
				f"- **Unresolved:** {_unresolved_text(engine)}",
			]
		)
	if engine.decisive_premises:
		lines.append(f"- **Decisive premises:** {', '.join(engine.decisive_premises)}")
	if engine.explanation:
		lines.append(f"- **Explanation:** {engine.explanation}")
	if engine.sources:
		lines.append(f"- **Sources:** {'; '.join(engine.sources)}")
	if engine.limitations:
		lines.append(f"- **Limitations:** {'; '.join(engine.limitations)}")
	lines.append("")
	return lines


def _markdown_consistency_lines(report: ConsistencyReport) -> list[str]:
	"""Render the consistency scope and findings as Markdown."""
	total = len(report.checks_run) + len(report.checks_skipped)
	lines = [
		"### Consistency",
		"",
		f"- Checks run: {len(report.checks_run)} of {total}",
		f"- Checks skipped: {len(report.checks_skipped)}",
	]
	for skipped in report.checks_skipped:
		detail = f" ({skipped.detail})" if skipped.detail else ""
		lines.append(f"- `{skipped.check_id}` skipped: {skipped.reason}{detail}")
	if report.notes:
		for note in report.notes:
			lines.append(f"- Note: {note.message}")
	else:
		lines.append("- Notes: none")
	lines.append("")
	return lines


def _markdown_full_lines(report: EvaluationReport) -> list[str]:
	"""Render the full-detail sections as Markdown."""
	lines = ["### Supplied premises", ""]
	if report.case.premises:
		rows = [
			(
				premise.key,
				premise.kind.value,
				_markdown_premise_value(premise),
				premise.source.value,
			)
			for premise in report.case.premises
		]
		lines.append(_markdown_table(("Premise", "Kind", "Value", "Source"), rows).rstrip())
	else:
		lines.append("None.")
	lines.extend(["", "### Engine detail", ""])
	for engine in report.engines:
		lines.extend(_markdown_engine_detail(engine))
	lines.extend(_markdown_consistency_lines(report.consistency))
	if report.analysis is not None:
		lines.extend(
			[
				"### Analysis",
				"",
				f"**{report.analysis.title}** ({report.analysis.status})",
				"",
				report.analysis.summary,
				"",
			]
		)
		lines.extend(f"- {detail}" for detail in report.analysis.details)
		lines.append("")
	return lines


def render_markdown(report: EvaluationReport, detail: str = "summary") -> str:
	"""Render the report as Markdown in summary or full detail."""
	_require_report(report)
	_require_detail(detail)
	display_names = ", ".join(engine.display_name for engine in report.engines)
	lines: list[str] = [
		f"## Evaluation report: {report.case.label}",
		"",
		f"- **Action:** {report.case.action}",
		f"- **Profile:** {len(report.engines)} engines: {display_names}",
		f"- **Supplied premises:** {len(report.case.premises)}",
		f"- **Status:** {report.summary.determined} determined, "
		f"{report.summary.undetermined} undetermined",
		"",
		"### Verdicts",
		"",
		_markdown_table(
			(
				"Engine",
				"Status",
				"Authoritative verdict",
				"Meaning or unresolved premises",
			),
			_markdown_verdict_rows(report),
		).rstrip(),
		"",
		f"**Comparison projection:** {_projection_text(report.projection_groups)}",
		"",
		f"> {report.projection_caveat}",
		"",
	]
	if report.analysis is not None:
		lines.extend(
			[
				f"**Analysis:** {report.analysis.title} ({report.analysis.status})",
				"",
			]
		)
	lines.extend(["### Divergence notes", ""])
	lines.extend(f"- {note}" for note in report.divergence_notes)
	if report.consistency.notes:
		lines.extend(["", "### Consistency notes", ""])
		lines.extend(f"- {note.message}" for note in report.consistency.notes)
	lines.append("")
	if detail == "full":
		lines.extend(_markdown_full_lines(report))
	lines.append(
		f"_Engine {report.engine_version}, revision `{report.engine_revision}`; "
		"built-in sources only, not an authentication signature._"
	)
	return "\n".join(lines).rstrip() + "\n"


class PremiseReportDocument(TypedDict, total=False):
	"""The JSON shape of one supplied premise."""

	key: str
	title: str
	kind: str
	source: str
	value: Any
	constraint: dict[str, Any]
	reason: str


class EngineVerdictDocument(TypedDict):
	"""The JSON shape of one determined engine's verdict."""

	label: str
	member: str
	verdict_type: str
	quality: str


class EngineReportDocument(TypedDict, total=False):
	"""The JSON shape of one engine entry."""

	engine_id: str
	display_name: str
	contract_version: str
	implementation_id: str
	canonical: bool
	status: str
	premises: list[str]
	verdict: EngineVerdictDocument
	core_projection: str
	missing: list[str]
	constrained: list[str]
	inapplicable: list[str]
	decisive_premises: list[str]
	explanation: str
	sources: list[str]
	limitations: list[str]


class ProjectionGroupDocument(TypedDict):
	"""The JSON shape of one core projection group."""

	core: str
	engines: list[str]


class ConsistencyNoteDocument(TypedDict):
	"""The JSON shape of one consistency finding."""

	check_id: str
	engine_ids: list[str]
	scope: str
	message: str


class SkippedCheckDocument(TypedDict):
	"""The JSON shape of one skipped consistency check."""

	check_id: str
	reason: str
	detail: str


def _premise_document(premise: PremiseReport) -> PremiseReportDocument:
	"""Return the JSON entry for one supplied premise."""
	document: PremiseReportDocument = {
		"key": premise.key,
		"title": premise.title,
		"kind": premise.kind.value,
		"source": premise.source.value,
	}
	if premise.kind is AssessmentKind.EXACT:
		document["value"] = _json_ready(premise.value)
	elif premise.kind is AssessmentKind.CONSTRAINED:
		document["constraint"] = _json_ready(premise.constraint)
	else:
		if premise.reason is None:  # Defensive; PremiseReport validates this.
			raise ValueError(f"inapplicable premise {premise.key!r} has no reason")
		document["reason"] = premise.reason
	return document


def _engine_document(engine: EngineReport) -> EngineReportDocument:
	"""Return the JSON entry for one selected engine."""
	document: EngineReportDocument = {
		"engine_id": engine.engine_id,
		"display_name": engine.display_name,
		"contract_version": engine.contract_version,
		"implementation_id": engine.implementation_id,
		"canonical": engine.canonical,
		"status": engine.status.value,
		"premises": list(engine.premises),
	}
	if engine.status is DecisionStatus.DETERMINED:
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		document["verdict"] = {
			"label": engine.verdict.label,
			"member": engine.verdict.member,
			"verdict_type": engine.verdict.verdict_type,
			"quality": engine.verdict.quality,
		}
		document["core_projection"] = engine.verdict.core_projection
	else:
		document["missing"] = list(engine.missing)
		document["constrained"] = list(engine.constrained)
		document["inapplicable"] = list(engine.inapplicable)
	if engine.decisive_premises:
		document["decisive_premises"] = list(engine.decisive_premises)
	if engine.explanation:
		document["explanation"] = engine.explanation
	if engine.sources:
		document["sources"] = list(engine.sources)
	if engine.limitations:
		document["limitations"] = list(engine.limitations)
	return document


def report_document(report: EvaluationReport) -> dict[str, Any]:
	"""Return the deterministic, versioned JSON document for the report.

	Optional engine fields are omitted rather than written as ``null``. The
	document contains structured evaluation data only; no progress or
	presentation text is added here.
	"""
	_require_report(report)
	document: dict[str, Any] = {
		"schema_version": report.schema_version,
		"document": REPORT_DOCUMENT_KIND,
		"case": {
			"label": report.case.label,
			"action": report.case.action,
			"premises": [_premise_document(premise) for premise in report.case.premises],
		},
		"profile": {
			"contract_version": report.profile.contract_version,
			"engine_ids": list(report.profile.engine_ids),
			"premise_keys": list(report.profile.premise_keys),
		},
		"summary": {
			"total": report.summary.total,
			"determined": report.summary.determined,
			"undetermined": report.summary.undetermined,
		},
		"engines": [_engine_document(engine) for engine in report.engines],
		"projection": {
			"scale": "GOOD/BAD/NEUTRAL",
			"groups": [
				ProjectionGroupDocument(
					core=group.core,
					engines=list(group.engines),
				)
				for group in report.projection_groups
			],
			"caveat": report.projection_caveat,
		},
		"divergence_notes": list(report.divergence_notes),
		"consistency": {
			"checks_run": list(report.consistency.checks_run),
			"checks_skipped": [
				SkippedCheckDocument(
					check_id=skipped.check_id,
					reason=skipped.reason,
					detail=skipped.detail,
				)
				for skipped in report.consistency.checks_skipped
			],
			"notes": [
				ConsistencyNoteDocument(
					check_id=note.check_id,
					engine_ids=list(note.engine_ids),
					scope=note.scope,
					message=note.message,
				)
				for note in report.consistency.notes
			],
		},
		"engine": {
			"version": report.engine_version,
			"revision": report.engine_revision,
			"revision_scope": "builtin_engine_sources_only",
			"revision_authentication": False,
			"premise_contract_version": report.profile.contract_version,
		},
	}
	if report.analysis is not None:
		document["analysis"] = {
			"title": report.analysis.title,
			"status": report.analysis.status,
			"summary": report.analysis.summary,
			"details": list(report.analysis.details),
		}
	return document


__all__ = [
	"CORE_VALUES",
	"PROJECTION_CAVEAT",
	"REPORT_DETAIL_LEVELS",
	"REPORT_DOCUMENT_KIND",
	"REPORT_SCHEMA_VERSION",
	"AnalysisReport",
	"CaseReport",
	"ConsistencyNoteReport",
	"ConsistencyReport",
	"EngineReport",
	"EngineVerdictReport",
	"EvaluationReport",
	"PremiseReport",
	"ProfileReport",
	"ProjectionGroup",
	"ReportSummary",
	"SkippedCheckReport",
	"build_evaluation_report",
	"render_markdown",
	"render_text",
	"report_document",
]
