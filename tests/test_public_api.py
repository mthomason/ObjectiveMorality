# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The package root is the public API; internal modules may move."""

import morals


def test_every_exported_name_exists() -> None:
	missing = [name for name in morals.__all__ if not hasattr(morals, name)]
	assert not missing, f"Missing exports: {missing}"
	assert len(morals.__all__) == len(set(morals.__all__))


def test_consumers_can_import_the_documented_surface_from_the_root() -> None:
	from morals import (
		ASSESSMENT_FORMAT,
		ASSESSMENT_SCHEMA_VERSION,
		AUDIT_SELECTED_SCHEMA_VERSION,
		BATCH_SELECTION_SCHEMA_VERSION,
		BUILTIN_ENGINE_CONTRACTS,
		BUILTIN_PREMISE_DEFINITIONS,
		COMPARISON_SELECTION_SCHEMA_VERSION,
		SUFFICIENCY_DOCUMENT_KIND,
		SUFFICIENCY_SCHEMA_VERSION,
		SWEEP_SELECTION_SCHEMA_VERSION,
		SYMBOLIC_MANIFEST_VERSION,
		AssessedCase,
		Assessment,
		AuditEngineIdentity,
		AuditProfile,
		AuditRecord,
		AuthorizationEvidence,
		BudgetLedger,
		ClaimStrength,
		EngineContract,
		EngineSufficiency,
		IntegerRange,
		MoralContext,
		MoralContextManager,
		MoralEngine,
		MoralEngineRunner,
		MoralValue,
		PhilosophicalMoralValue,
		PremiseDefinition,
		ProfileContract,
		Reason,
		SufficiencyAnalysis,
		ValueSet,
		analysis_revision,
		analyze_sufficiency,
		assessment_document_from_case,
		build_assessment_schema,
		build_audit_record,
		build_batch_document,
		build_case_template,
		build_comparison_document,
		build_sufficiency_document,
		build_sweep_document,
		compare_premises,
		compose_engine_contracts,
		context_from_json,
		context_to_json,
		load_assessment_document,
		sweep_leaf_kind,
		sweepable_leaf_paths,
		validate_assessment_document,
	)

	assert MoralContext is not None
	assert MoralEngine is not None
	assert MoralEngineRunner is not None
	assert MoralContextManager is not None
	assert MoralValue is not None
	assert PhilosophicalMoralValue is not None
	assert AuthorizationEvidence is not None
	assert AuditEngineIdentity is not None
	assert AuditProfile is not None
	assert AuditRecord is not None
	assert AUDIT_SELECTED_SCHEMA_VERSION == "2"
	assert COMPARISON_SELECTION_SCHEMA_VERSION == "2"
	assert SWEEP_SELECTION_SCHEMA_VERSION == "2"
	assert BATCH_SELECTION_SCHEMA_VERSION == "2"
	assert build_audit_record is not None
	assert build_batch_document is not None
	assert build_case_template is not None
	assert build_comparison_document is not None
	assert build_sweep_document is not None
	assert compare_premises is not None
	assert context_from_json is not None
	assert context_to_json is not None
	assert sweep_leaf_kind is not None
	assert sweepable_leaf_paths is not None
	assert PremiseDefinition is not None
	assert EngineContract is not None
	assert ProfileContract is not None
	assert AssessedCase is not None
	assert Assessment is not None
	assert IntegerRange is not None
	assert ValueSet is not None
	assert build_assessment_schema is not None
	assert validate_assessment_document is not None
	assert load_assessment_document is not None
	assert assessment_document_from_case is not None
	assert compose_engine_contracts is not None
	assert ASSESSMENT_FORMAT == "objective-morality-assessment"
	assert ASSESSMENT_SCHEMA_VERSION == "1"
	assert len(BUILTIN_ENGINE_CONTRACTS) == 8
	assert len(BUILTIN_PREMISE_DEFINITIONS) == 18
	# The lazy 0.7 analysis surface resolves through the same root import.
	assert analyze_sufficiency is not None
	assert build_sufficiency_document is not None
	assert SufficiencyAnalysis is not None
	assert EngineSufficiency is not None
	assert BudgetLedger is not None
	assert ClaimStrength is not None
	assert Reason is not None
	assert SUFFICIENCY_DOCUMENT_KIND == "sufficiency"
	assert SUFFICIENCY_SCHEMA_VERSION == "1"
	assert isinstance(analysis_revision(), str)
	assert isinstance(SYMBOLIC_MANIFEST_VERSION, str)


def test_contract_and_assessment_surface_is_complete() -> None:
	import morals

	assert len(morals.BUILTIN_PREMISE_DEFINITIONS) == 18
	assert len(morals.BUILTIN_ENGINE_CONTRACTS) == 8
	assert len(morals.PREMISE_DEFINITIONS) == 18
	assert morals.ASSESSMENT_FORMAT == "objective-morality-assessment"
	assert morals.ASSESSMENT_SCHEMA_VERSION == "1"
