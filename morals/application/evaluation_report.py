# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""One authoritative evaluation report and its text, Markdown, and JSON forms.

The runner returns a :class:`~morals.philosophy.runner.ProfileResult`. This
module turns that result into one frozen :class:`EvaluationReport`, and every
presentation form is derived from the report rather than recomputed from the
runner. Text and Markdown have three levels:

* ``summary`` gives the case, the selected traditions, the results, the
  judgment statuses, and the lossy comparison projection.
* ``standard``, the default, adds the per-engine execution explanations,
  decisive and considered premises, unresolved information, sources,
  significant limitations, and divergence observations.
* ``verbose`` adds every supplied premise with its assessment state, engine
  metadata, full engine detail, the consistency scope, and diagnostics.

``full`` remains accepted as an alias for ``verbose``. Detail is independent of
format: JSON is always the complete versioned :func:`report_document` and never
changes with the requested level. Verbose reveals information; it performs no
new reasoning and invents no explanation.

The report is deliberately independent of any one tradition's vocabulary. It
reads the authoritative verdict through ``str(value)``, ``value.name``,
``value.moral_quality()``, and ``value.to_core()``, and it reads engine identity
and declared premises from the engine contract. The core value is labelled a
*lossy comparison projection*, never a consensus or a replacement verdict.

An engine publishes its execution basis through
:class:`~morals.philosophy.engine.EngineAssessment`. A verdict type that still
uses the older optional reporting methods (``decisive_premises``,
``explanation``, ``sources``, and ``limitations``) is also carried into the
report. When neither form publishes an explanation, the report records that no
explanation was published; it does not reconstruct one.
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
from ..philosophy.values import JudgmentStatus, PhilosophicalMoralValue
from .presentation import Presentation

REPORT_SCHEMA_VERSION = "2"
REPORT_DOCUMENT_KIND = "evaluation-report"
REPORT_DETAIL_LEVELS = ("summary", "standard", "verbose")
REPORT_DETAIL_ALIASES = {"full": "verbose"}
CORE_VALUES = ("GOOD", "BAD", "NEUTRAL")

PROJECTION_CAVEAT = (
	"The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each "
	"tradition's own verdict. Equal core values do not show that engines agree, "
	"and different core values do not show that one engine is wrong. The "
	"authoritative verdict is the engine's own verdict."
)

PROJECTION_CAVEAT_SHORT = (
	"GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a replacement verdict."
)

PARTIAL_BASIS_NOTE = (
	"Partial basis: the supplied premises were sufficient for this result, "
	"although not all declared premises were assessed."
)

# Presentation names. The machine document keeps the stable JudgmentStatus
# values (for example "insufficient_information"); these labels are for people.
JUDGMENT_STATUS_LABELS = {
	"determinate": "determinate",
	"inapplicable": "inapplicable",
	"insufficient_information": "insufficient information",
	"conflict": "conflict",
	"undetermined": "undetermined",
}


def _judgment_label(status: JudgmentStatus) -> str:
	"""Return the human-readable label for one judgment status."""
	return JUDGMENT_STATUS_LABELS[status.value]


def _counted(count: int, singular: str, plural: str) -> str:
	"""Render a count with a correctly chosen singular or plural noun."""
	return f"{count} {singular if count == 1 else plural}"


def _judgment_status_text(report: "EvaluationReport") -> str:
	"""Render every engine's judgment-status count in stable status order."""
	return ", ".join(
		f"{count} {_judgment_label(JudgmentStatus(status))}"
		for status, count in report.summary.judgment_counts
	)


def _engine_status_tag(engine: "EngineReport") -> str:
	"""Name a non-determinate judgment status without inventing a second verdict."""
	if engine.judgment_status is JudgmentStatus.DETERMINATE:
		return ""
	return f" [{_judgment_label(engine.judgment_status)}]"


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
	judgment_status: JudgmentStatus = JudgmentStatus.DETERMINATE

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
		if not isinstance(self.judgment_status, JudgmentStatus):
			raise TypeError("judgment_status must be a JudgmentStatus")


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
	evaluand: str = "action"
	question: str = ""
	interpretation_id: str = ""
	maturity: str = "preview"
	public_sources: tuple[str, ...] = ()
	judgment_status: JudgmentStatus = JudgmentStatus.UNDETERMINED
	partial_basis: bool = False
	branch_id: Optional[str] = None
	considered_premises: tuple[str, ...] = ()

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
		_require_string_tuple(self.public_sources, "public_sources")
		_require_string_tuple(self.considered_premises, "considered_premises")
		for name in ("evaluand", "question", "interpretation_id", "maturity"):
			if not isinstance(getattr(self, name), str):
				raise TypeError(f"{name} must be a string")
		if not isinstance(self.judgment_status, JudgmentStatus):
			raise TypeError("judgment_status must be a JudgmentStatus")
		if not isinstance(self.partial_basis, bool):
			raise TypeError("partial_basis must be a boolean")
		if self.branch_id is not None:
			_require_non_empty_string(self.branch_id, "branch_id")
		if self.decisive_premises is not None:
			_require_string_tuple(self.decisive_premises, "decisive_premises")
			if not self.decisive_premises:
				raise ValueError("decisive_premises must be None or non-empty")
		if self.explanation is not None:
			_require_non_empty_string(self.explanation, "explanation")
		if self.status is DecisionStatus.DETERMINED:
			if self.verdict is None:
				raise ValueError("a determined engine report needs a verdict")
			if self.verdict.judgment_status is not self.judgment_status:
				raise ValueError("the report's judgment status must match the verdict")
			if (self.missing or self.constrained or self.inapplicable) and not (
				self.partial_basis and self.decisive_premises
			):
				raise ValueError(
					"a determined engine report cannot carry unresolved premises unless "
					"it reports a partial basis"
				)
		else:
			if self.verdict is not None:
				raise ValueError("an undetermined engine report cannot carry a verdict")
			if not (self.missing or self.constrained or self.inapplicable):
				raise ValueError("an undetermined engine report needs an unresolved premise")
			if self.judgment_status not in (
				JudgmentStatus.UNDETERMINED,
				JudgmentStatus.INAPPLICABLE,
			):
				raise ValueError(
					"an undetermined engine report needs an undetermined or inapplicable status"
				)
			if self.judgment_status is JudgmentStatus.INAPPLICABLE and (
				self.missing or self.constrained or not self.inapplicable
			):
				raise ValueError(
					"an inapplicable no-verdict needs only declared inapplicable premises"
				)
			if self.partial_basis:
				raise ValueError("an undetermined engine report cannot claim a partial basis")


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
	"""Counts of engine outcomes and the judgment statuses behind them.

	``determined`` counts engines that returned a verdict-like result;
	``undetermined`` counts engines that returned no verdict. ``judgment_counts``
	groups every engine by its judgment status, so an inapplicable no-verdict is
	not silently merged into a generic undetermined count.
	"""

	total: int
	determined: int
	undetermined: int
	judgment_counts: tuple[tuple[str, int], ...] = ()

	def __post_init__(self) -> None:
		_require_count(self.total, "total")
		_require_count(self.determined, "determined")
		_require_count(self.undetermined, "undetermined")
		if self.total != self.determined + self.undetermined:
			raise ValueError("total must equal determined plus undetermined")
		if not isinstance(self.judgment_counts, tuple):
			raise TypeError("judgment_counts must be a tuple")
		seen: set[str] = set()
		for entry in self.judgment_counts:
			if (
				not isinstance(entry, tuple)
				or len(entry) != 2
				or not isinstance(entry[0], str)
				or not entry[0]
			):
				raise TypeError("judgment_counts entries must be (status, count) pairs")
			if entry[0] in seen:
				raise ValueError(f"duplicate judgment status {entry[0]!r}")
			try:
				JudgmentStatus(entry[0])
			except ValueError:
				raise ValueError(f"unknown judgment status {entry[0]!r}") from None
			seen.add(entry[0])
			_require_count(entry[1], f"judgment_counts[{entry[0]}]")
		if (
			self.judgment_counts
			and sum(count for _status, count in self.judgment_counts) != self.total
		):
			raise ValueError("judgment_counts must sum to the total engine count")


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
		if self.summary.judgment_counts:
			actual_counts: dict[str, int] = {}
			for engine in self.engines:
				key = engine.judgment_status.value
				actual_counts[key] = actual_counts.get(key, 0) + 1
			if dict(self.summary.judgment_counts) != actual_counts:
				raise ValueError("summary judgment_counts must match the engine entries")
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
			if engine.judgment_status is not JudgmentStatus.DETERMINATE:
				continue
			if core_by_engine.get(engine.display_name) != engine.verdict.core_projection:
				raise ValueError(
					"projection groups must match each determinate engine's core projection"
				)
		determinate_names = {
			engine.display_name
			for engine in self.engines
			if engine.status is DecisionStatus.DETERMINED
			and engine.judgment_status is JudgmentStatus.DETERMINATE
		}
		if set(grouped) != determinate_names:
			raise ValueError("projection groups must cover exactly the determinate engines")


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
	branch_id: Optional[str] = None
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
			judgment_status=decision.judgment_status or value.judgment_status(),
		)
		legacy_basis = decision.branch_id == "unavailable"
		published = decision.decisive_premises or _optional_verdict_strings(
			value, "decisive_premises"
		)
		decisive_premises = published or None
		if legacy_basis:
			explanation = _optional_verdict_text(value, "explanation")
			branch_id = None
			sources = _optional_verdict_strings(value, "sources")
			limitations = _optional_verdict_strings(value, "limitations")
		else:
			explanation = decision.explanation
			branch_id = decision.branch_id
			sources = decision.sources
			limitations = decision.limitations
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
		evaluand=contract.evaluand,
		question=contract.question,
		interpretation_id=contract.interpretation_id,
		maturity=contract.maturity,
		public_sources=contract.public_sources,
		judgment_status=decision.judgment_status or JudgmentStatus.UNDETERMINED,
		partial_basis=decision.partial_basis,
		branch_id=branch_id,
		considered_premises=decision.considered_premises,
	)


def _projection_groups(engines: tuple[EngineReport, ...]) -> tuple[ProjectionGroup, ...]:
	"""Group determined engines by their lossy core projection."""
	grouped: dict[str, list[str]] = {}
	for engine in engines:
		if engine.status is not DecisionStatus.DETERMINED:
			continue
		if engine.judgment_status is not JudgmentStatus.DETERMINATE:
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
	determinate = [
		engine
		for engine in engines
		if engine.status is DecisionStatus.DETERMINED
		and engine.judgment_status is JudgmentStatus.DETERMINATE
	]
	undetermined = [engine for engine in engines if engine.status is DecisionStatus.UNDETERMINED]
	non_determinate = [
		engine
		for engine in engines
		if engine.status is DecisionStatus.DETERMINED
		and engine.judgment_status is not JudgmentStatus.DETERMINATE
	]
	notes: list[str] = []
	if not determinate:
		notes.append("No engine reports a determinate judgment; there is no projection to compare.")
	elif len(determinate) == 1:
		notes.append(
			"Only one engine reports a determinate judgment; no cross-engine projection "
			"comparison is available."
		)
	elif len(groups) == 1:
		notes.append(
			f"All {len(determinate)} determinate engines project to {groups[0].core}; "
			"equal projection labels are not agreement in reasoning."
		)
	else:
		notes.append(
			f"Projected core values differ across {len(groups)} groups: "
			f"{_group_text(groups)}. The projection is lossy, and the traditions may "
			"be answering different questions."
		)
	if non_determinate:
		names = ", ".join(
			f"{engine.display_name} ({_judgment_label(engine.judgment_status)})"
			for engine in non_determinate
		)
		if len(non_determinate) == 1:
			notes.append(
				"1 engine returned a non-determinate judgment and is excluded from the "
				f"projection comparison: {names}."
			)
		else:
			notes.append(
				f"{len(non_determinate)} engines returned non-determinate judgments and are "
				f"excluded from the projection comparison: {names}."
			)
	if undetermined:
		names = ", ".join(engine.display_name for engine in undetermined)
		if len(undetermined) == 1:
			notes.append(
				f"1 engine is undetermined and is excluded from the projection comparison: {names}."
			)
		else:
			notes.append(
				f"{len(undetermined)} engines are undetermined and are excluded from the "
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
	judgment_counts: dict[str, int] = {}
	for engine in engines:
		key = engine.judgment_status.value
		judgment_counts[key] = judgment_counts.get(key, 0) + 1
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
			judgment_counts=tuple(
				(status.value, judgment_counts[status.value])
				for status in JudgmentStatus
				if status.value in judgment_counts
			),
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


def _normalize_detail(detail: str) -> str:
	"""Return a supported detail level, accepting ``full`` as ``verbose``."""
	if not isinstance(detail, str):
		raise TypeError("detail must be a string")
	normalized = REPORT_DETAIL_ALIASES.get(detail, detail)
	if normalized not in REPORT_DETAIL_LEVELS:
		raise ValueError(
			f"detail must be one of {', '.join(REPORT_DETAIL_LEVELS)} (or 'full'); got {detail!r}"
		)
	return normalized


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
		return "no determinate engine"
	return _group_text(groups)


def _projection_count_text(groups: tuple[ProjectionGroup, ...]) -> str:
	"""Render projection counts without repeating every engine name."""
	if not groups:
		return "no determinate engine"
	counts = {core: 0 for core in CORE_VALUES}
	for group in groups:
		counts[group.core] += len(group.engines)
	return ", ".join(f"{core} {counts[core]}" for core in CORE_VALUES)


def _concise_action(action: str) -> str:
	"""Strip the historical reconstruction preamble for a compact summary."""
	marker = "Historical reconstruction (hypothetical) of the 0.7 bundled case"
	if action.startswith(marker):
		_separator, found, remainder = action.partition(": ")
		if found and remainder:
			return remainder.strip()
	return action.strip()


def _unresolved_group_label(engine: EngineReport) -> str:
	"""Name the combination of unresolved premise categories for one engine."""
	labels: list[str] = []
	if engine.missing:
		labels.append("not supplied")
	if engine.constrained:
		labels.append("constrained")
	if engine.inapplicable:
		labels.append("declared inapplicable")
	return " and ".join(labels).capitalize()


def _undetermined_groups(
	report: EvaluationReport,
) -> tuple[tuple[str, tuple[str, ...]], ...]:
	"""Group undetermined engines by why they have no verdict, in profile order."""
	grouped: dict[str, list[str]] = {}
	for engine in report.engines:
		if engine.status is not DecisionStatus.UNDETERMINED:
			continue
		label = _unresolved_group_label(engine)
		grouped.setdefault(label, []).append(engine.display_name)
	return tuple((label, tuple(names)) for label, names in grouped.items())


def _wrap_names(
	names: Sequence[str],
	initial: str,
	subsequent: str,
	width: int,
) -> list[str]:
	"""Wrap a comma-separated engine list without splitting one display name."""
	lines: list[str] = []
	current = initial
	for index, name in enumerate(names):
		piece = name + (", " if index + 1 < len(names) else "")
		if len(current) + len(piece) > width and current != initial:
			lines.append(current.rstrip())
			current = subsequent + piece
		else:
			current += piece
	lines.append(current.rstrip())
	return lines


def _text_verdict_lines(
	report: EvaluationReport,
	detail: str,
	presentation: Presentation,
) -> list[str]:
	"""Render the result and no-verdict blocks for plain text.

	Summary gives one line per determined engine, naming the authoritative
	verdict and any non-determinate judgment status. Standard adds the verdict's
	meaning and the full unresolved premise keys.
	"""
	determined = [engine for engine in report.engines if engine.status is DecisionStatus.DETERMINED]
	undetermined = [
		engine for engine in report.engines if engine.status is DecisionStatus.UNDETERMINED
	]
	lines = [presentation.heading("Verdicts:")]
	if determined:
		for engine in determined:
			if engine.verdict is None:  # Defensive; EngineReport validates this.
				raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
			tag = _engine_status_tag(engine)
			if detail == "summary":
				basis_tag = " [partial basis]" if engine.partial_basis else ""
				wrapped = presentation.wrap(
					engine.verdict.label + tag + basis_tag,
					initial=f"  {engine.display_name}: ",
					subsequent="    ",
				)
				lines.extend(
					presentation.core(line, engine.verdict.core_projection) for line in wrapped
				)
			else:
				lines.extend(
					presentation.wrap(
						engine.verdict.label + " - " + engine.verdict.quality,
						initial=f"  {engine.display_name}{tag}: ",
						subsequent="    ",
					)
				)
	else:
		lines.append("  none")
	if detail == "summary" and any(engine.partial_basis for engine in determined):
		lines.append("")
		lines.extend(presentation.wrap(PARTIAL_BASIS_NOTE))
	if undetermined:
		lines.append("")
		lines.append(
			presentation.heading("No verdict")
			+ f" ({_counted(len(undetermined), 'engine', 'engines')}; not a neutral verdict):"
		)
		if detail == "summary":
			for label, names in _undetermined_groups(report):
				lines.extend(
					_wrap_names(
						names,
						initial=f"  {label}: ",
						subsequent="    ",
						width=presentation.width,
					)
				)
		else:
			for engine in undetermined:
				lines.extend(
					presentation.wrap(
						f"not a verdict - {_unresolved_text(engine)}",
						initial=f"  {engine.display_name}: ",
						subsequent="    ",
					)
				)
	return lines


def _text_premise_line(premise: PremiseReport) -> str:
	"""Render one supplied premise with its assessment state for verbose text."""
	if premise.kind is AssessmentKind.EXACT:
		return (
			f"{premise.key} = {_display_value(premise.value)} "
			f"[exact; source: {premise.source.value}]"
		)
	if premise.kind is AssessmentKind.CONSTRAINED:
		constraint = "{}" if premise.constraint is None else _display_value(premise.constraint)
		return f"{premise.key} in {constraint} [constrained; source: {premise.source.value}]"
	return (
		f"{premise.key} - declared inapplicable: {premise.reason} [source: {premise.source.value}]"
	)


def _published_text(value: tuple[str, ...], separator: str) -> str:
	"""Render a published sequence, or an explicit absence."""
	return separator.join(value) if value else "not published by this engine"


def _text_published_items(prefix: str, items: tuple[str, ...], width: int) -> list[str]:
	"""Render one published citation list, or an explicit absence."""
	if not items:
		return [prefix + "not published by this engine"]
	lines = [prefix.rstrip()]
	for item in items:
		lines.extend(_wrapped_lines("      - ", item, width))
	return lines


def _text_engine_detail(engine: EngineReport, width: int) -> list[str]:
	"""Render one engine's full detail block for verbose text."""

	def _wrap_width(prefix: str, text: str) -> list[str]:
		return _wrapped_lines(prefix, text, width)

	canonical = "yes" if engine.canonical else "no"
	lines = [f"  {engine.display_name} ({engine.engine_id})"]
	lines.extend(
		_wrap_width(
			"    Contract: ",
			f"{engine.contract_version}; canonical: {canonical}",
		)
	)
	lines.extend(_wrap_width("    Implementation: ", engine.implementation_id))
	lines.extend(_wrap_width("    Declared premises: ", ", ".join(engine.premises) or "none"))
	lines.extend(_wrap_width("    Evaluand: ", engine.evaluand))
	lines.extend(_wrap_width("    Question: ", engine.question or "not declared"))
	lines.extend(_wrap_width("    Interpretation: ", engine.interpretation_id or "not declared"))
	lines.extend(_wrap_width("    Maturity: ", engine.maturity))
	if engine.status is DecisionStatus.DETERMINED:
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		lines.append("    Status: determined")
		lines.extend(_wrap_width("    Judgment status: ", _judgment_label(engine.judgment_status)))
		lines.extend(
			_wrap_width(
				"    Verdict: ",
				f"{engine.verdict.label} [{engine.verdict.member}] ({engine.verdict.verdict_type})",
			)
		)
		lines.extend(_wrap_width("    Meaning: ", engine.verdict.quality))
		lines.append(f"    Core projection: {engine.verdict.core_projection} (lossy)")
		if engine.partial_basis:
			lines.extend(
				_wrap_width(
					"    Basis: ",
					"partial basis; a sufficient supplied subset decided this result",
				)
			)
	else:
		lines.append("    Status: undetermined (no verdict)")
		if engine.judgment_status is JudgmentStatus.INAPPLICABLE:
			lines.extend(
				_wrap_width(
					"    Judgment status: ",
					"inapplicable (no verdict, because the required premises were "
					"declared inapplicable)",
				)
			)
		else:
			lines.extend(
				_wrap_width(
					"    Judgment status: ",
					"undetermined (no verdict, because required premises were not "
					"supplied or were constrained)",
				)
			)
		lines.extend(_wrap_width("    Unresolved: ", _unresolved_text(engine)))
	lines.extend(
		_wrap_width(
			"    Branch: ",
			engine.branch_id or "not published by this engine",
		)
	)
	lines.extend(
		_wrap_width(
			"    Decisive premises: ",
			_published_text(engine.decisive_premises or (), ", "),
		)
	)
	lines.extend(
		_wrap_width(
			"    Considered premises: ",
			_published_text(engine.considered_premises, ", "),
		)
	)
	lines.extend(
		_wrap_width(
			"    Explanation: ",
			engine.explanation or "not published by this engine; none is inferred",
		)
	)
	lines.extend(_text_published_items("    Sources: ", engine.sources, width))
	lines.extend(_text_published_items("    Public sources: ", engine.public_sources, width))
	lines.extend(_text_published_items("    Limitations: ", engine.limitations, width))
	return lines


def _text_consistency_scope(report: ConsistencyReport, width: int) -> list[str]:
	"""Render the consistency scope and findings for plain text."""

	def _wrap_width(prefix: str, text: str) -> list[str]:
		return _wrapped_lines(prefix, text, width)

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
			lines.extend(_wrap_width("  - ", note.message))
	else:
		lines.append("Consistency notes: none.")
	return lines


def _text_engine_reasoning(
	engine: EngineReport, explanation_published: bool, width: int
) -> list[str]:
	"""Render one determined engine's published execution basis for standard text."""

	def _wrap_width(prefix: str, text: str) -> list[str]:
		return _wrapped_lines(prefix, text, width)

	if engine.verdict is None:  # Defensive; EngineReport validates this.
		raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
	lines = _wrap_width(
		f"  {engine.display_name}{_engine_status_tag(engine)}: ",
		engine.verdict.label,
	)
	if explanation_published and engine.explanation is not None:
		lines.extend(_wrap_width("    Why: ", engine.explanation))
	if engine.partial_basis:
		lines.extend(
			_wrap_width(
				"    Basis: ",
				"partial basis; a sufficient supplied subset decided this result",
			)
		)
	if engine.decisive_premises:
		lines.extend(_wrap_width("    Decisive premises: ", ", ".join(engine.decisive_premises)))
	if engine.considered_premises:
		lines.extend(
			_wrap_width("    Considered premises: ", ", ".join(engine.considered_premises))
		)
	if engine.partial_basis and (engine.missing or engine.constrained or engine.inapplicable):
		lines.extend(
			_wrap_width(
				"    Not needed for this result: ",
				_unresolved_text(engine) + " (these premises did not decide the result)",
			)
		)
	# Sources and limitations are part of the verbose engine detail. Keeping
	# standard to the published reasoning avoids repeating the same citations
	# for every engine while preserving them where they are authoritative.
	return lines


def _text_standard_lines(report: EvaluationReport, width: int) -> list[str]:
	"""Render per-engine explanations without reconstructing an absent one.

	Engines are grouped by whether they published an execution explanation.
	This keeps a 28-engine report readable and makes it impossible to mistake a
	missing explanation for a derived one.
	"""

	def _wrap_width(prefix: str, text: str) -> list[str]:
		return _wrapped_lines(prefix, text, width)

	determined = [engine for engine in report.engines if engine.status is DecisionStatus.DETERMINED]
	explained = [engine for engine in determined if engine.explanation is not None]
	unexplained = [engine for engine in determined if engine.explanation is None]
	lines = ["", "Engine reasoning:"]
	if explained:
		lines.append("")
		lines.extend(_wrap_width("  ", "Engines that published an execution explanation:"))
		for engine in explained:
			lines.extend(_text_engine_reasoning(engine, explanation_published=True, width=width))
	if unexplained:
		lines.append("")
		lines.extend(_wrap_width("  ", "Engines that published no execution explanation:"))
		lines.extend(
			_wrap_width(
				"    ",
				"No reason is reconstructed for these engines; each verdict above is "
				"authoritative on its own.",
			)
		)
		for engine in unexplained:
			lines.extend(_text_engine_reasoning(engine, explanation_published=False, width=width))
	if not determined:
		lines.append("  none (no engine returned a result)")
	return lines


def _text_outcome_lines(report: EvaluationReport, detail: str) -> list[str]:
	"""Render judgment statuses first, with execution counts at standard detail.

	The philosophical judgment is the primary human-facing result. A determined
	engine that publishes a conflict or insufficient information is not counted
	as a determinate judgment merely because it returned a verdict.
	"""
	status_text = _judgment_status_text(report)
	if status_text:
		lines = [f"Outcome: {status_text}."]
	else:
		lines = [f"Outcome: {_counted(report.summary.total, 'engine', 'engines')}."]
	if detail != "summary":
		lines.append(
			f"Engine results: {report.summary.determined} returned a verdict; "
			f"{report.summary.undetermined} returned no verdict."
		)
	return lines


def _text_full_lines(report: EvaluationReport, width: int) -> list[str]:
	"""Render the verbose sections for plain text."""

	def _wrap_width(prefix: str, text: str) -> list[str]:
		return _wrapped_lines(prefix, text, width)

	lines = ["", "Supplied premises:"]
	if report.case.premises:
		lines.extend(f"  {_text_premise_line(premise)}" for premise in report.case.premises)
		lines.append(
			"  Each premise is shown with its assessment state: exact, constrained "
			"to a set, or declared inapplicable."
		)
	else:
		lines.append("  none")
	lines.extend(["", "Engine detail:"])
	for engine in report.engines:
		lines.extend(_text_engine_detail(engine, width))
	lines.append("")
	lines.extend(_text_consistency_scope(report.consistency, width))
	if report.analysis is not None:
		lines.extend(["", f"Analysis: {report.analysis.title} ({report.analysis.status})"])
		lines.extend(_wrap_width("  ", report.analysis.summary))
		for analysis_detail in report.analysis.details:
			lines.extend(_wrap_width("  - ", analysis_detail))
	lines.extend(
		[
			"",
			"Diagnostics:",
			f"  Report schema: {report.schema_version}",
			f"  Engine version: {report.engine_version}",
			f"  Engine revision: {report.engine_revision}",
			"  Revision scope: built-in engine sources only; not an authentication signature.",
			"  Projection scale: GOOD/BAD/NEUTRAL (lossy comparison only).",
			"  Execution failure aborts the evaluation; it is not an undetermined result.",
		]
	)
	return lines


def render_text(
	report: EvaluationReport,
	detail: str = "standard",
	presentation: Optional[Presentation] = None,
) -> str:
	"""Render the report as readable plain text at the requested detail level.

	Summary is compact: the case, the judgment-status counts, one line per
	determined engine, grouped no-verdict engines, and the lossy projection.
	Standard adds reasoning and unresolved premise keys. Verbose adds supplied
	premises, engine metadata, consistency scope, sources, limitations, and
	diagnostics. No level reconstructs an explanation that an engine did not
	publish, and no level changes the authoritative result.
	"""
	_require_report(report)
	context = Presentation() if presentation is None else presentation
	normalized_detail = _normalize_detail(detail)
	lines: list[str] = context.heading_lines(f"Evaluation report: {report.case.label}")
	lines.append("")
	action_text = (
		_concise_action(report.case.action)
		if normalized_detail == "summary"
		else report.case.action
	)
	lines.extend(context.wrap(action_text, initial="Action: ", subsequent="        "))
	profile_text = (
		"1 selected engine"
		if len(report.engines) == 1
		else f"{len(report.engines)} selected engines"
	)
	if len(report.engines) == 28:
		profile_text = "28 canonical engines"
	lines.append(f"Profile: {profile_text}")
	lines.append(f"Supplied premises: {len(report.case.premises)}")
	lines.append("")
	lines.extend(context.wrap(_text_outcome_lines(report, normalized_detail)[0], initial=""))
	for extra in _text_outcome_lines(report, normalized_detail)[1:]:
		lines.extend(context.wrap(extra))
	lines.append("")
	lines.extend(_text_verdict_lines(report, normalized_detail, context))
	lines.append("")
	projection = (
		_projection_count_text(report.projection_groups)
		if normalized_detail == "summary"
		else _projection_text(report.projection_groups)
	)
	lines.extend(
		context.wrap(
			projection,
			initial="Comparison projection (lossy): ",
			subsequent="        ",
		)
	)
	caveat = PROJECTION_CAVEAT_SHORT if normalized_detail == "summary" else report.projection_caveat
	lines.extend(context.wrap(caveat, initial="Caveat: ", subsequent="        "))
	if normalized_detail == "summary":
		if report.analysis is not None:
			lines.append(f"Analysis: {report.analysis.title} ({report.analysis.status})")
		lines.append("")
		lines.extend(
			context.wrap(
				f"Engine: {report.engine_version} | Detail: --detail standard | JSON: --format json"
			)
		)
		return "\n".join(lines).rstrip() + "\n"
	else:
		lines.extend(["", context.heading("Divergence notes:")])
		for divergence in report.divergence_notes:
			lines.extend(context.wrap(divergence, initial="  - ", subsequent="    "))
		lines.extend(_text_standard_lines(report, context.width))
		if normalized_detail == "standard":
			if report.consistency.notes:
				lines.extend(["", context.heading("Consistency notes:")])
				for consistency_note in report.consistency.notes:
					lines.extend(
						context.wrap(consistency_note.message, initial="  - ", subsequent="    ")
					)
			if report.analysis is not None:
				lines.append(f"Analysis: {report.analysis.title} ({report.analysis.status})")
		else:
			lines.extend(_text_full_lines(report, context.width))
	lines.append("")
	if normalized_detail == "verbose":
		lines.append(
			f"Engine: {report.engine_version} (revision {report.engine_revision}; "
			"built-in sources only; not an authentication signature)"
		)
	else:
		lines.append(f"Engine: {report.engine_version}")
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
	return f"declared inapplicable: {premise.reason}"


def _markdown_result_rows(report: EvaluationReport) -> list[tuple[str, ...]]:
	"""Return one row per engine that returned a result."""
	rows: list[tuple[str, ...]] = []
	for engine in report.engines:
		if engine.status is not DecisionStatus.DETERMINED:
			continue
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		rows.append(
			(
				engine.display_name,
				_judgment_label(engine.judgment_status),
				engine.verdict.label,
				engine.verdict.quality,
			)
		)
	return rows


def _markdown_undetermined_lines(engine: EngineReport) -> list[str]:
	"""Render one undetermined engine's full unresolved information."""
	lines = [
		f"- **{engine.display_name}** - no verdict ({_judgment_label(engine.judgment_status)})"
	]
	if engine.missing:
		lines.append(f"  - Not supplied: {', '.join(engine.missing)}")
	if engine.constrained:
		lines.append(f"  - Constrained: {', '.join(engine.constrained)}")
	if engine.inapplicable:
		lines.append(f"  - Declared inapplicable: {', '.join(engine.inapplicable)}")
	return lines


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
		f"- **Evaluand:** {engine.evaluand}",
		f"- **Question:** {engine.question or 'not declared'}",
		f"- **Interpretation:** {engine.interpretation_id or 'not declared'}",
		f"- **Maturity:** {engine.maturity}",
		f"- **Declared premises:** {', '.join(engine.premises) or 'none'}",
	]
	if engine.status is DecisionStatus.DETERMINED:
		if engine.verdict is None:  # Defensive; EngineReport validates this.
			raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
		lines.extend(
			[
				"- **Status:** determined",
				f"- **Judgment status:** {_judgment_label(engine.judgment_status)}",
				f"- **Authoritative verdict:** {engine.verdict.label} "
				f"(`{engine.verdict.member}`, `{engine.verdict.verdict_type}`)",
				f"- **Meaning:** {engine.verdict.quality}",
				f"- **Core projection:** `{engine.verdict.core_projection}` (lossy)",
			]
		)
		if engine.partial_basis:
			lines.append(
				"- **Basis:** partial basis; a sufficient supplied subset decided this result"
			)
	else:
		lines.append("- **Status:** undetermined (no verdict)")
		if engine.judgment_status is JudgmentStatus.INAPPLICABLE:
			lines.append(
				"- **Judgment status:** inapplicable "
				"(the required premises were declared inapplicable)"
			)
		else:
			lines.append(
				"- **Judgment status:** undetermined "
				"(required premises were not supplied or were constrained)"
			)
		lines.append(f"- **Unresolved:** {_unresolved_text(engine)}")
	lines.append(f"- **Branch:** {engine.branch_id or 'not published by this engine'}")
	lines.append(
		"- **Decisive premises:** " + _published_text(engine.decisive_premises or (), ", ")
	)
	lines.append("- **Considered premises:** " + _published_text(engine.considered_premises, ", "))
	lines.append(
		"- **Explanation:** "
		+ (engine.explanation or "not published by this engine; none is inferred")
	)
	if engine.sources:
		lines.append("- **Sources:**")
		lines.extend(f"  - {source}" for source in engine.sources)
	else:
		lines.append("- **Sources:** not published by this engine")
	if engine.public_sources:
		lines.append("- **Public sources:**")
		lines.extend(f"  - {source}" for source in engine.public_sources)
	else:
		lines.append("- **Public sources:** not published by this engine")
	if engine.limitations:
		lines.append("- **Limitations:**")
		lines.extend(f"  - {limitation}" for limitation in engine.limitations)
	else:
		lines.append("- **Limitations:** not published by this engine")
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
		lines.append(f"- Findings: {len(report.notes)} listed under Consistency notes above.")
	else:
		lines.append("- Findings: none.")
	lines.append("")
	return lines


def _markdown_engine_reasoning(engine: EngineReport, explanation_published: bool) -> list[str]:
	"""Render one engine's published basis as Markdown bullets."""
	if engine.verdict is None:  # Defensive; EngineReport validates this.
		raise ValueError(f"determined engine {engine.engine_id!r} has no verdict")
	tag = _engine_status_tag(engine)
	lines = [f"- **{engine.display_name}**{tag}: {engine.verdict.label}"]
	if explanation_published and engine.explanation is not None:
		lines.append(f"  - Why: {engine.explanation}")
	if engine.partial_basis:
		lines.append("  - Basis: partial basis; a sufficient supplied subset decided this result")
	if engine.decisive_premises:
		lines.append(f"  - Decisive premises: {', '.join(engine.decisive_premises)}")
	if engine.considered_premises:
		lines.append(f"  - Considered premises: {', '.join(engine.considered_premises)}")
	if engine.partial_basis and (engine.missing or engine.constrained or engine.inapplicable):
		lines.append(
			f"  - Not needed for this result: {_unresolved_text(engine)} "
			"(these premises did not decide the result)"
		)
	if engine.sources:
		lines.append("  - Sources:")
		for source in engine.sources:
			lines.append(f"    - {source}")
	if engine.limitations:
		lines.append("  - Limitations:")
		for limitation in engine.limitations:
			lines.append(f"    - {limitation}")
	return lines


def _markdown_standard_lines(report: EvaluationReport) -> list[str]:
	"""Render per-engine reasoning, grouped by explanation availability."""
	determined = [engine for engine in report.engines if engine.status is DecisionStatus.DETERMINED]
	explained = [engine for engine in determined if engine.explanation is not None]
	unexplained = [engine for engine in determined if engine.explanation is None]
	lines = ["### Engine reasoning", ""]
	if explained:
		lines.extend(["#### Published execution explanations", ""])
		for engine in explained:
			lines.extend(_markdown_engine_reasoning(engine, explanation_published=True))
		lines.append("")
	if unexplained:
		lines.extend(["#### No published execution explanation", ""])
		lines.append(
			"Each verdict below is authoritative. No reason is reconstructed for an "
			"engine that published none."
		)
		lines.append("")
		for engine in unexplained:
			lines.extend(_markdown_engine_reasoning(engine, explanation_published=False))
		lines.append("")
	if not determined:
		lines.extend(["No engine returned a result.", ""])
	return lines


def _markdown_full_lines(report: EvaluationReport) -> list[str]:
	"""Render the verbose sections as Markdown."""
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
		lines.append(_markdown_table(("Premise", "Assessment", "Value", "Source"), rows).rstrip())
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
	lines.extend(
		[
			"### Diagnostics",
			"",
			f"- Report schema: `{report.schema_version}`",
			f"- Engine version: `{report.engine_version}`",
			f"- Engine revision: `{report.engine_revision}`",
			"- Revision scope: built-in engine sources only; not an authentication signature.",
			"- Projection scale: GOOD/BAD/NEUTRAL (lossy comparison only).",
			"",
		]
	)
	return lines


def render_markdown(report: EvaluationReport, detail: str = "standard") -> str:
	"""Render the report as Markdown at the requested detail level.

	Summary is compact; standard adds reasoning and the full unresolved premise
	keys; verbose adds supplied premises, engine metadata, consistency scope, and
	diagnostics. JSON is rendered separately by :func:`report_document`; this
	function never changes the machine document.
	"""
	_require_report(report)
	normalized_detail = _normalize_detail(detail)
	profile_text = (
		"1 selected engine"
		if len(report.engines) == 1
		else f"{len(report.engines)} selected engines"
	)
	if len(report.engines) == 28:
		profile_text = "28 canonical engines"
	status_text = _judgment_status_text(report)
	lines: list[str] = [
		f"## Evaluation report: {report.case.label}",
		"",
		f"- **Action:** {report.case.action}",
		f"- **Profile:** {profile_text}",
		f"- **Supplied premises:** {len(report.case.premises)}",
		f"- **Outcome:** {status_text or 'no engines selected'}",
	]
	if normalized_detail != "summary":
		lines.append(
			f"- **Engine results:** {report.summary.determined} returned a verdict; "
			f"{report.summary.undetermined} returned no verdict"
		)
	lines.extend(["", "### Verdicts", ""])
	result_rows = _markdown_result_rows(report)
	if result_rows:
		if normalized_detail == "summary":
			summary_rows = [
				(
					engine.display_name,
					_judgment_label(engine.judgment_status),
					engine.verdict.label + (" [partial basis]" if engine.partial_basis else ""),
				)
				for engine in report.engines
				if engine.status is DecisionStatus.DETERMINED and engine.verdict is not None
			]
			lines.append(
				_markdown_table(
					("Engine", "Judgment status", "Authoritative verdict"), summary_rows
				).rstrip()
			)
			if any(
				engine.partial_basis
				for engine in report.engines
				if engine.status is DecisionStatus.DETERMINED
			):
				lines.extend(["", f"> {PARTIAL_BASIS_NOTE}"])
		else:
			lines.append(
				_markdown_table(
					("Engine", "Status", "Authoritative verdict", "Meaning"),
					result_rows,
				).rstrip()
			)
	else:
		lines.append("No engine returned a result.")
	undetermined = [
		engine for engine in report.engines if engine.status is DecisionStatus.UNDETERMINED
	]
	if undetermined:
		lines.extend(["", "### No verdict (not a neutral verdict)", ""])
		if normalized_detail == "summary":
			for label, names in _undetermined_groups(report):
				lines.append(
					f"- **{label} ({_counted(len(names), 'engine', 'engines')}):** "
					+ ", ".join(names)
				)
		else:
			lines.append(
				"These engines have no verdict. Missing means not supplied; constrained "
				"means supplied only as a set; inapplicable means declared not to apply."
			)
			lines.append("")
			for engine in undetermined:
				lines.extend(_markdown_undetermined_lines(engine))
	lines.extend(
		[
			"",
			f"**Comparison projection:** {_projection_text(report.projection_groups)}",
			"",
			f"> {PROJECTION_CAVEAT_SHORT if normalized_detail == 'summary' else report.projection_caveat}",
			"",
		]
	)
	if normalized_detail == "summary":
		if report.analysis is not None:
			lines.extend(
				[
					f"**Analysis:** {report.analysis.title} ({report.analysis.status})",
					"",
				]
			)
	else:
		lines.extend(["### Divergence notes", ""])
		lines.extend(f"- {note}" for note in report.divergence_notes)
		if report.consistency.notes:
			lines.extend(["", "### Consistency notes", ""])
			lines.extend(f"- {note.message}" for note in report.consistency.notes)
		lines.append("")
		lines.extend(_markdown_standard_lines(report))
		if normalized_detail == "verbose":
			lines.extend(_markdown_full_lines(report))
	if normalized_detail == "verbose":
		lines.append(
			f"_Engine {report.engine_version}, revision `{report.engine_revision}`; "
			"built-in sources only, not an authentication signature._"
		)
	else:
		lines.append(f"_Engine {report.engine_version}._")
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


class EngineVerdictDocument(TypedDict, total=False):
	"""The JSON shape of one determined engine's verdict."""

	label: str
	member: str
	verdict_type: str
	quality: str
	judgment_status: str


class EngineReportDocument(TypedDict, total=False):
	"""The JSON shape of one engine entry.

	Every field except ``verdict`` and ``core_projection`` is always present.
	``branch_id`` and ``explanation`` are ``None`` when the engine published
	nothing; that is distinct from an empty premise list.
	"""

	engine_id: str
	display_name: str
	contract_version: str
	implementation_id: str
	canonical: bool
	status: str
	judgment_status: str
	partial_basis: bool
	evaluand: str
	question: str
	interpretation_id: str
	maturity: str
	premises: list[str]
	verdict: EngineVerdictDocument
	core_projection: str
	missing: list[str]
	constrained: list[str]
	inapplicable: list[str]
	decisive_premises: list[str]
	considered_premises: list[str]
	branch_id: Optional[str]
	explanation: Optional[str]
	sources: list[str]
	public_sources: list[str]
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
	"""Return the JSON entry for one selected engine.

	The stable fields are always present and in a fixed order. A missing
	explanation is ``None``, not an empty string, and an inapplicable premise is
	listed separately from a premise that was never supplied.
	"""
	document: EngineReportDocument = {
		"engine_id": engine.engine_id,
		"display_name": engine.display_name,
		"contract_version": engine.contract_version,
		"implementation_id": engine.implementation_id,
		"canonical": engine.canonical,
		"status": engine.status.value,
		"judgment_status": engine.judgment_status.value,
		"partial_basis": engine.partial_basis,
		"evaluand": engine.evaluand,
		"question": engine.question,
		"interpretation_id": engine.interpretation_id,
		"maturity": engine.maturity,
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
			"judgment_status": engine.verdict.judgment_status.value,
		}
		document["core_projection"] = engine.verdict.core_projection
	document["missing"] = list(engine.missing)
	document["constrained"] = list(engine.constrained)
	document["inapplicable"] = list(engine.inapplicable)
	document["branch_id"] = engine.branch_id
	document["decisive_premises"] = list(engine.decisive_premises or ())
	document["considered_premises"] = list(engine.considered_premises)
	document["explanation"] = engine.explanation
	document["sources"] = list(engine.sources)
	document["public_sources"] = list(engine.public_sources)
	document["limitations"] = list(engine.limitations)
	return document


def report_document(report: EvaluationReport) -> dict[str, Any]:
	"""Return the deterministic, versioned JSON document for the report.

	This is the complete machine document at every ``--detail`` level. An
	undetermined engine has no ``verdict`` or ``core_projection``; every engine
	has explicit ``missing``, ``constrained``, and ``inapplicable`` lists, and
	``explanation`` and ``branch_id`` are ``None`` when nothing was published.
	The document contains structured evaluation data only; no progress or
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
			# Execution-level counts. Retained under their existing names for
			# compatibility; the explicit aliases below state their meaning.
			"determined": report.summary.determined,
			"undetermined": report.summary.undetermined,
			"engines_with_verdict": report.summary.determined,
			"engines_without_verdict": report.summary.undetermined,
			# Philosophical judgment counts. A determined engine may publish a
			# conflict or insufficient-information judgment.
			"determinate_judgments": sum(
				count for status, count in report.summary.judgment_counts if status == "determinate"
			),
			"non_determinate_judgments": sum(
				count for status, count in report.summary.judgment_counts if status != "determinate"
			),
			"judgment_counts": {status: count for status, count in report.summary.judgment_counts},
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
	"PARTIAL_BASIS_NOTE",
	"PROJECTION_CAVEAT",
	"PROJECTION_CAVEAT_SHORT",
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
