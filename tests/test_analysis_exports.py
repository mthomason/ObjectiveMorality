# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The 0.7 sufficiency-analysis surface is exported lazily from the package root."""

from __future__ import annotations

import importlib
import os
import subprocess
import sys
from pathlib import Path

import morals

ROOT = Path(morals.__file__).resolve().parents[1]

# The documented module for each additive analysis export. Keeping this mapping
# independent of ``morals._LAZY_EXPORTS`` makes the test an external check that
# each name resolves to the type, function, or constant the design documents.
DOCUMENTED_MODULES: dict[str, str] = {
	# Orchestration and versioned document
	"analyze_sufficiency": "morals.adapters.sufficiency",
	"build_sufficiency_document": "morals.adapters.sufficiency_document",
	"SufficiencyAnalysis": "morals.adapters.sufficiency",
	"EngineSufficiency": "morals.adapters.sufficiency",
	"EngineSelection": "morals.adapters.sufficiency",
	"SUFFICIENCY_DOCUMENT_KIND": "morals.adapters.sufficiency_document",
	"SUFFICIENCY_SCHEMA_VERSION": "morals.adapters.sufficiency_document",
	"analysis_revision": "morals.adapters.analysis_revision",
	"SYMBOLIC_MANIFEST_VERSION": "morals.adapters.symbolic_manifest",
	# Analysis records and evidence types
	"EngineFiniteAnalysis": "morals.adapters.sufficiency",
	"EngineAnalysisStatus": "morals.adapters.engine_adapter",
	"FiniteDomainDeclaration": "morals.adapters.declared_domains",
	"FiniteDomainSource": "morals.adapters.declared_domains",
	"ResearchDomainPreset": "morals.adapters.declared_domains",
	"research_preset": "morals.adapters.declared_domains",
	"DeclaredDomain": "morals.computation",
	"Constraint": "morals.computation",
	"Scan": "morals.computation",
	"Relevance": "morals.computation",
	"RelevanceReport": "morals.computation",
	"Reason": "morals.computation",
	"ReasonSet": "morals.computation",
	"FoilReason": "morals.computation",
	"FoilReport": "morals.computation",
	"PermissiveValue": "morals.computation",
	"PermissiveResult": "morals.computation",
	"AcquisitionOutcome": "morals.computation",
	"AcquisitionResult": "morals.computation",
	"ExpectedCostResult": "morals.computation",
	"ThresholdProof": "morals.computation",
	"Eligibility": "morals.computation",
	"SymbolicWitness": "morals.computation",
	"IntegerRegion": "morals.computation",
	"SymbolicConstraint": "morals.computation",
	"ProfileReport": "morals.computation",
	"ProfileVectorWitness": "morals.computation",
	"ProfileComponentResult": "morals.computation",
	"ProfileComponentStatus": "morals.computation",
	"ProfileEvidenceSource": "morals.computation",
	# Enumerated statuses
	"AcquisitionStatus": "morals.computation",
	"AcquisitionSectionStatus": "morals.adapters.sufficiency",
	"ClaimStrength": "morals.computation",
	"Determination": "morals.computation",
	"DomainStrategy": "morals.computation",
	"FoilExclusionStatus": "morals.computation",
	"FoilReachabilityStatus": "morals.computation",
	"IntegerRegionKind": "morals.computation",
	"MinimalityStatus": "morals.computation",
	"PermissiveValueStatus": "morals.computation",
	"ProfileStatus": "morals.computation",
	"ProofStatus": "morals.computation",
	"ReasonEstablishment": "morals.computation",
	"ReasonMode": "morals.computation",
	"ReasonScope": "morals.computation",
	"RelevanceStatus": "morals.computation",
	"ScanStatus": "morals.computation",
	"SuccessSemantics": "morals.computation",
	"SufficiencyKind": "morals.computation",
	"TerminationKind": "morals.adapters.sufficiency",
	# Budgets, priors, and cost models
	"BudgetUsage": "morals.computation",
	"BudgetLedger": "morals.computation",
	"BudgetExhausted": "morals.computation",
	"BudgetPool": "morals.computation",
	"ResourceBudget": "morals.computation",
	"UniformPrior": "morals.computation",
	"FactorizedPrior": "morals.computation",
	"CorrelatedPrior": "morals.computation",
	"UnitCostModel": "morals.computation",
	"PerLeafCostModel": "morals.computation",
	"Prior": "morals.computation",
	"CostModel": "morals.computation",
}

# Analysis internals that the design keeps out of the root surface.
FORBIDDEN_EXPORTS = (
	"Classifier",
	"SymInt",
	"Verdict",
	"build_engine_analysis",
	"profile_determination",
	"prove_threshold",
)

# Modules that ``import morals`` must not load. The four named by the design are
# joined by the rest of the analysis adapter layer so a new eager import cannot
# creep in unnoticed.
ANALYSIS_MODULES = (
	"morals.computation",
	"morals.adapters.analysis_revision",
	"morals.adapters.declared_domains",
	"morals.adapters.engine_adapter",
	"morals.adapters.explanations",
	"morals.adapters.profile",
	"morals.adapters.sufficiency",
	"morals.adapters.sufficiency_document",
	"morals.adapters.symbolic_manifest",
)


def _run_in_fresh_interpreter(code: str) -> subprocess.CompletedProcess[str]:
	"""Run ``code`` in a new interpreter whose import path starts at this tree."""
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
	return subprocess.run(
		[sys.executable, "-c", code],
		env=environment,
		capture_output=True,
		text=True,
		check=False,
	)


def test_every_lazy_export_matches_its_documented_module() -> None:
	for name, module_path in DOCUMENTED_MODULES.items():
		module = importlib.import_module(module_path)
		assert getattr(morals, name) is getattr(module, name), name
	assert set(DOCUMENTED_MODULES) <= set(morals.__all__)


def test_import_morals_does_not_load_the_analysis_graph() -> None:
	code = "\n".join(
		[
			"import sys",
			"import morals",
			"assert 'analyze_sufficiency' in dir(morals)",
			"assert 'morals.adapters.sufficiency' not in sys.modules",
			"assert 'morals.adapters.sufficiency_document' not in sys.modules",
		]
		+ [f"assert {module!r} not in sys.modules, {module!r}" for module in ANALYSIS_MODULES]
	)
	completed = _run_in_fresh_interpreter(code)
	assert completed.returncode == 0, completed.stderr


def test_accessing_one_lazy_name_loads_only_its_dependency() -> None:
	code = "\n".join(
		[
			"import sys",
			"import morals",
			"assert 'morals.adapters.symbolic_manifest' not in sys.modules",
			"assert 'morals.computation' not in sys.modules",
			"version = morals.SYMBOLIC_MANIFEST_VERSION",
			"assert isinstance(version, str) and version",
			"assert 'morals.adapters.symbolic_manifest' in sys.modules",
			"assert morals.__dict__['SYMBOLIC_MANIFEST_VERSION'] == version",
			"assert 'morals.computation' not in sys.modules",
			"assert 'morals.adapters.sufficiency' not in sys.modules",
			"assert 'morals.adapters.engine_adapter' not in sys.modules",
			"assert 'morals.adapters.declared_domains' not in sys.modules",
		]
	)
	completed = _run_in_fresh_interpreter(code)
	assert completed.returncode == 0, completed.stderr


def test_all_has_no_duplicates_and_excludes_analysis_internals() -> None:
	assert len(morals.__all__) == len(set(morals.__all__))
	assert set(DOCUMENTED_MODULES) <= set(morals.__all__)
	for name in FORBIDDEN_EXPORTS:
		assert name not in morals.__all__
		assert name not in dir(morals)
		assert not hasattr(morals, name)


def test_existing_public_names_still_import() -> None:
	from morals import (
		Assessment,
		AuditRecord,
		MoralContext,
		MoralEngineRunner,
		MoralValue,
		build_batch_document,
		build_result_document,
		decide_release,
		validate_case,
	)

	assert Assessment is not None
	assert AuditRecord is not None
	assert MoralContext is not None
	assert MoralEngineRunner is not None
	assert MoralValue is not None
	assert build_batch_document is not None
	assert build_result_document is not None
	assert decide_release is not None
	assert validate_case is not None
