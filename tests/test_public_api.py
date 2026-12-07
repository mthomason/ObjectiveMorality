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
		AuditRecord,
		AuthorizationEvidence,
		MoralContext,
		MoralContextManager,
		MoralEngine,
		MoralEngineRunner,
		MoralValue,
		PhilosophicalMoralValue,
		build_audit_record,
		build_batch_document,
		build_case_template,
		build_comparison_document,
		build_sweep_document,
		compare_premises,
		context_from_json,
		context_to_json,
		sweep_leaf_kind,
		sweepable_leaf_paths,
	)

	assert MoralContext is not None
	assert MoralEngine is not None
	assert MoralEngineRunner is not None
	assert MoralContextManager is not None
	assert MoralValue is not None
	assert PhilosophicalMoralValue is not None
	assert AuthorizationEvidence is not None
	assert AuditRecord is not None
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
