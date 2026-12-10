#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The symbolic manifest, source audit, and real-engine proofs must agree.

After the 0.8 philosophical corrections no canonical engine has an audited
symbolic fragment. These tests assert that every engine is refused honestly,
that the obsolete 0.7 trust-based entries cannot return through a revision-only
update, and that the manifest and positive-audit machinery still works for a
future deliberate audit.
"""

from __future__ import annotations

import ast
import hashlib
import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path
from types import MappingProxyType
from typing import FrozenSet, List, Optional, Set

import pytest

import morals
from morals.adapters import analysis_revision as analysis_revision_module
from morals.adapters import symbolic_manifest as symbolic_manifest_module
from morals.adapters.analysis_revision import ANALYSIS_FILES, PACKAGE_DIR, analysis_revision
from morals.adapters.engine_adapter import (
	InvalidSymbolicInput,
	build_symbolic_runner,
	prove_engine_threshold,
	resolve_symbolic_eligibility,
)
from morals.adapters.revision import ENGINE_FILES, engine_revision
from morals.adapters.symbolic_manifest import (
	SYMBOLIC_MANIFEST_VERSION,
	SYMBOLIC_MANIFESTS,
	ManifestStatus,
	SymbolicManifest,
	manifest_for,
	resolve_manifest,
)
from morals.computation import BudgetUsage, ProofStatus
from morals.philosophy.canonical import CANONICAL_ENGINE_IDS
from morals.philosophy.contracts import (
	RAWLSIAN_CONTRACT,
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
)
from morals.philosophy.registry import EngineRegistration, default_engine_registrations
from morals.philosophy.traditions.contractualist import (
	CONTRACTUALIST_CONTRACT,
	ContractualistEngine,
	ContractualistMoralValue,
	ContractualistPremises,
)
from morals.philosophy.traditions.rawlsian import (
	RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
	RawlsianEngine,
	RawlsianJusticeAsFairnessEngine,
)

TRUST = "cooperative_outcome.societal_trust_change"
BREACH = "trust_impact.breach"
CONTRACTUALIST_ID = "contractualist"
RAWLSIAN_ID = "rawlsian"
RAWLSIAN_LEAST_ADVANTAGED = "rawlsian.least_advantaged_position"
RAWLSIAN_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"


def _audit_engine_source(
	source: str,
	engine_class: str,
	premise_parameter: str,
	contract: EngineContract,
	symbolic_leaves: FrozenSet[str],
	finite_leaves: FrozenSet[str],
	*,
	allow_or: bool,
) -> List[str]:
	"""Re-derive an admitted fragment with a positive AST allowlist."""
	tree = ast.parse(source)
	engine = None
	for node in tree.body:
		if isinstance(node, ast.ClassDef) and node.name == engine_class:
			engine = node
			break
	if engine is None:
		return [f"class {engine_class!r} not found"]
	method = None
	method_name = "evaluate_case"
	for node in engine.body:
		if isinstance(node, ast.FunctionDef) and node.name in ("evaluate_case", "assess_case"):
			method = node
			method_name = node.name
			break
	if method is None:
		return ["evaluate_case or assess_case not found"]
	errors: List[str] = []
	if method.decorator_list:
		errors.append(f"{method_name} must not be decorated")
	argument_names = [argument.arg for argument in method.args.args]
	if argument_names != ["self", "action", premise_parameter]:
		errors.append(f"unexpected {method_name} arguments: {argument_names}")
	if any(default is not None for default in method.args.defaults):
		errors.append(f"{method_name} must not have defaults")
	if method.args.vararg is not None or method.args.kwarg is not None:
		errors.append(f"{method_name} must not use *args or **kwargs")
	if method.args.kwonlyargs:
		errors.append(f"{method_name} must not use keyword-only arguments")
	binding_fields: dict[str, str] = {
		binding.field_name: binding.definition.key for binding in contract.bindings
	}
	verdict_type = contract.verdict_type
	verdict_name = verdict_type.__name__
	verdict_members = set(verdict_type.__members__)

	def symbolic_leaf(node: ast.AST) -> Optional[str]:
		if not isinstance(node, ast.Attribute):
			return None
		if not isinstance(node.value, ast.Name) or node.value.id != premise_parameter:
			return None
		leaf = binding_fields.get(node.attr)
		if leaf is None or leaf not in symbolic_leaves:
			return None
		return leaf

	def finite_test(node: ast.AST) -> bool:
		if not isinstance(node, ast.Attribute):
			return False
		if not isinstance(node.value, ast.Name) or node.value.id != premise_parameter:
			return False
		leaf = binding_fields.get(node.attr)
		return leaf is not None and leaf in finite_leaves

	def integer_constant(node: ast.AST) -> bool:
		if isinstance(node, ast.Constant):
			return type(node.value) is int
		if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
			return isinstance(node.operand, ast.Constant) and type(node.operand.value) is int
		return False

	def audit_compare(node: ast.Compare) -> None:
		if len(node.ops) != 1 or len(node.comparators) != 1:
			errors.append("a comparison must have exactly one operator")
			return
		operator = node.ops[0]
		right = node.comparators[0]
		if isinstance(operator, ast.Lt):
			if symbolic_leaf(node.left) is None:
				errors.append("a < comparison must have a symbolic integer on the left")
			if not integer_constant(right):
				errors.append("a < comparison must use an integer constant on the right")
		elif isinstance(operator, ast.Gt):
			if not integer_constant(node.left):
				errors.append("a reversed > comparison must use an integer constant on the left")
			if symbolic_leaf(right) is None:
				errors.append("a reversed > comparison must have a symbolic integer on the right")
		else:
			errors.append(f"comparison operator {type(operator).__name__} is not admitted")

	def audit_boolean(node: ast.AST) -> None:
		if isinstance(node, ast.Compare):
			audit_compare(node)
			return
		if isinstance(node, ast.BoolOp):
			if not allow_or or not isinstance(node.op, ast.Or):
				errors.append("only the audited short-circuit or is admitted")
				return
			for value in node.values:
				audit_boolean(value)
			return
		if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
			audit_boolean(node.operand)
			return
		if finite_test(node):
			return
		errors.append(f"boolean expression {type(node).__name__} is not admitted")

	def block_returns(statements: List[ast.stmt]) -> bool:
		if not statements:
			return False
		last = statements[-1]
		if isinstance(last, ast.Return):
			return True
		if isinstance(last, ast.If):
			return bool(last.orelse) and block_returns(last.body) and block_returns(last.orelse)
		return False

	def audit_block(statements: List[ast.stmt]) -> None:
		for statement in statements:
			if isinstance(statement, ast.Return):
				value = statement.value
				if not isinstance(value, ast.Attribute):
					errors.append("a return value must be a declared verdict member")
				elif not isinstance(value.value, ast.Name) or value.value.id != verdict_name:
					errors.append("a return value must name the contract verdict enum")
				elif value.attr not in verdict_members:
					errors.append(f"{value.attr!r} is not a declared verdict member")
			elif isinstance(statement, ast.If):
				audit_boolean(statement.test)
				audit_block(statement.body)
				audit_block(statement.orelse)
			else:
				errors.append(f"statement {type(statement).__name__} is not admitted")

	audit_block(method.body)
	if not block_returns(method.body):
		errors.append("every control-flow path must return a verdict")
	return errors


def _synthetic_source(body: str) -> str:
	return "class Engine:\n" + textwrap.indent(
		"def evaluate_case(self, action, premises):\n" + textwrap.indent(body, "\t"),
		"\t",
	)


def _rawlsian_audit(body: str) -> List[str]:
	return _audit_engine_source(
		_synthetic_source(body),
		"Engine",
		"premises",
		RAWLSIAN_CONTRACT,
		frozenset({TRUST}),
		frozenset(),
		allow_or=False,
	)


def _synthetic_manifest(
	engine_id: str,
	revision: str,
	*,
	manifest_version: str = SYMBOLIC_MANIFEST_VERSION,
) -> SymbolicManifest:
	"""Build a well-formed data record for resolver tests, never an audit claim."""
	return SymbolicManifest(
		engine_id=engine_id,
		engine_revision=revision,
		fragment_id="test.synthetic_integer_sign",
		fragment_version="1",
		manifest_version=manifest_version,
		symbolic_leaves=(TRUST,),
		finite_leaves=(BREACH,),
		finite_domains={BREACH: (False, True)},
		audited_modules=("philosophy/traditions/test.py",),
		audited_functions=("TestEngine.evaluate_case",),
		helper_dependencies=(),
		allowed_operations=("compare_lt:int_constant",),
		forbidden_operations=("arithmetic", "helper"),
		audit_method="Synthetic resolver fixture; not a production fragment audit.",
		evidence=("test:resolver_fixture",),
	)


def _install_manifests(
	monkeypatch: pytest.MonkeyPatch,
	*manifests: SymbolicManifest,
) -> None:
	monkeypatch.setattr(
		symbolic_manifest_module,
		"_MANIFESTS_BY_ID",
		MappingProxyType({manifest.engine_id: manifest for manifest in manifests}),
	)


def _canonical_registration(engine_id: str) -> EngineRegistration:
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise AssertionError(f"no canonical registration for {engine_id!r}")


def test_the_audited_manifest_set_is_empty() -> None:
	assert SYMBOLIC_MANIFEST_VERSION == "0.7-m6-1"
	assert SYMBOLIC_MANIFESTS == ()
	assert manifest_for(CONTRACTUALIST_ID) is None
	assert manifest_for(RAWLSIAN_ID) is None


def test_every_canonical_engine_is_refused_as_unsupported() -> None:
	assert CANONICAL_ENGINE_IDS
	for engine_id in CANONICAL_ENGINE_IDS:
		assert manifest_for(engine_id) is None
		resolution = resolve_manifest(engine_id)
		assert resolution.status is ManifestStatus.UNSUPPORTED_ENGINE
		assert resolution.eligible is False
		assert resolution.manifest is None
		assert resolution.audited_engine_revision is None
		assert resolution.reason is not None
		assert "no audited symbolic fragment" in resolution.reason
		assert resolution.remedy is not None

		eligibility = resolve_symbolic_eligibility(engine_id)
		assert eligibility.status is ManifestStatus.UNSUPPORTED_ENGINE
		assert eligibility.eligibility is None
		assert eligibility.manifest is None
		assert eligibility.reason == resolution.reason

		proof = prove_engine_threshold(engine_id, "probe", "GOOD")
		assert proof.status is ProofStatus.UNSUPPORTED
		assert proof.proved is False
		assert proof.complete is False
		assert proof.claim_strength is None
		assert proof.possible_verdicts is None
		assert proof.counterexample is None
		assert proof.target_witness is None
		assert proof.eligibility is None
		assert proof.unsupported is not None
		assert "no audited symbolic fragment" in proof.unsupported
		assert proof.remedy is not None
		assert proof.budget_usage == BudgetUsage()


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"engine_id",
	(CONTRACTUALIST_ID, RAWLSIAN_ID),
)
def test_obsolete_manifest_is_not_revived_by_a_revision_update(
	engine_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
	"""A current revision digest does not make the old trust fragment audited."""
	obsolete = _synthetic_manifest(engine_id, engine_revision())
	_install_manifests(monkeypatch, obsolete)

	# The resolver alone cannot know the fragment is obsolete: its pin matches.
	resolution = resolve_manifest(engine_id)
	assert resolution.status is ManifestStatus.ELIGIBLE

	# The adapter checks the literal leaf partition against the real contract.
	eligibility = resolve_symbolic_eligibility(engine_id)
	assert eligibility.status is ManifestStatus.MANIFEST_MISMATCH
	assert eligibility.eligibility is None
	assert eligibility.reason is not None
	assert "partition" in eligibility.reason

	proof = prove_engine_threshold(engine_id, "probe", "GOOD")
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None
	assert proof.eligibility is None
	assert proof.unsupported is not None


def test_revision_mismatch_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
	pinned = _synthetic_manifest(CONTRACTUALIST_ID, "0" * 64)
	_install_manifests(monkeypatch, pinned)
	resolution = resolve_manifest(CONTRACTUALIST_ID, current_engine_revision="1" * 64)
	assert resolution.status is ManifestStatus.REVISION_MISMATCH
	assert resolution.audited_engine_revision == "0" * 64
	assert resolution.reason is not None and "revision" in resolution.reason

	eligibility = resolve_symbolic_eligibility(CONTRACTUALIST_ID)
	assert eligibility.status is ManifestStatus.REVISION_MISMATCH
	assert eligibility.eligibility is None
	proof = prove_engine_threshold(CONTRACTUALIST_ID, "probe", "JUSTIFIABLE")
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None
	assert proof.unsupported is not None and "revision" in proof.unsupported


def test_manifest_version_mismatch_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
	version_tampered = _synthetic_manifest(
		CONTRACTUALIST_ID,
		engine_revision(),
		manifest_version="not-supported",
	)
	_install_manifests(monkeypatch, version_tampered)
	resolution = resolve_manifest(CONTRACTUALIST_ID)
	assert resolution.status is ManifestStatus.MANIFEST_MISMATCH
	assert resolution.reason is not None and "manifest version" in resolution.reason


def test_tampered_manifest_digest_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
	tampered = _synthetic_manifest(CONTRACTUALIST_ID, engine_revision())
	object.__setattr__(tampered, "manifest_digest", "0" * 64)
	_install_manifests(monkeypatch, tampered)
	resolution = resolve_manifest(CONTRACTUALIST_ID)
	assert resolution.status is ManifestStatus.MANIFEST_MISMATCH
	assert resolution.reason is not None and "digest" in resolution.reason


def test_canonical_registrations_are_not_the_old_audited_rules() -> None:
	by_id = {
		registration.contract.engine_id: registration
		for registration in default_engine_registrations()
	}
	contractualist = by_id[CONTRACTUALIST_ID]
	assert contractualist.engine_factory is ContractualistEngine
	assert contractualist.contract is CONTRACTUALIST_CONTRACT
	assert contractualist.contract.version == "3"
	field_names = tuple(binding.field_name for binding in contractualist.contract.bindings)
	assert "principle" in field_names
	assert "objection_burdens" in field_names
	assert "objection_reasonableness" in field_names
	assert "societal_trust_change" not in field_names
	assert "breach" not in field_names

	rawlsian = by_id[RAWLSIAN_ID]
	assert rawlsian.engine_factory is RawlsianJusticeAsFairnessEngine
	assert rawlsian.contract is RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT
	assert rawlsian.contract.version == "4"
	rawlsian_fields = tuple(binding.field_name for binding in rawlsian.contract.bindings)
	assert rawlsian_fields == (
		"equal_basic_liberties",
		"fair_value_of_political_liberties",
		"fair_equality_of_opportunity",
		"least_advantaged_position",
		"best_alternative_least_advantaged_position",
	)
	assert "societal_trust_change" not in rawlsian_fields

	# The published class name now refers to the corrected institutional engine.
	# The 0.7 trust contract remains only as a historical contract definition.
	assert RawlsianEngine is RawlsianJusticeAsFairnessEngine
	assert RawlsianEngine.contract is RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT
	assert RawlsianEngine.contract is not RAWLSIAN_CONTRACT


def test_contractualist_contract_cannot_form_a_manifest_partition() -> None:
	"""Text and list leaves are neither symbolic integers nor finite domains."""
	assignable = True
	for binding in CONTRACTUALIST_CONTRACT.bindings:
		value_type = binding.definition.value_type
		is_symbolic = isinstance(value_type, IntegerType)
		is_finite = isinstance(value_type, BooleanType) or isinstance(value_type, EnumType)
		if not is_symbolic and not is_finite:
			assignable = False
	assert assignable is False


def test_corrected_engines_do_not_pass_the_former_positive_audit() -> None:
	contractualist_source = (PACKAGE_DIR / "philosophy/traditions/contractualist.py").read_text(
		encoding="utf-8"
	)
	contractualist_errors = _audit_engine_source(
		contractualist_source,
		"ContractualistEngine",
		"premises",
		CONTRACTUALIST_CONTRACT,
		frozenset({TRUST}),
		frozenset({BREACH}),
		allow_or=True,
	)
	assert contractualist_errors

	rawlsian_source = (PACKAGE_DIR / "philosophy/traditions/rawlsian.py").read_text(
		encoding="utf-8"
	)
	rawlsian_errors = _audit_engine_source(
		rawlsian_source,
		"RawlsianJusticeAsFairnessEngine",
		"premises",
		RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT,
		frozenset({RAWLSIAN_LEAST_ADVANTAGED, RAWLSIAN_BEST_ALTERNATIVE}),
		frozenset(
			{
				"rawlsian.equal_basic_liberties",
				"rawlsian.fair_equality_of_opportunity",
			}
		),
		allow_or=False,
	)
	assert rawlsian_errors
	assert "a < comparison must use an integer constant on the right" in rawlsian_errors


def test_positive_audit_accepts_only_the_intended_shape() -> None:
	assert (
		_rawlsian_audit(
			"if premises.societal_trust_change < 0:\n"
			"\treturn RawlsianMoralValue.UNJUST\n"
			"return RawlsianMoralValue.JUST\n"
		)
		== []
	)
	assert (
		_rawlsian_audit(
			"if 0 > premises.societal_trust_change:\n"
			"\treturn RawlsianMoralValue.UNJUST\n"
			"return RawlsianMoralValue.JUST\n"
		)
		== []
	)
	assert (
		_rawlsian_audit(
			"if premises.societal_trust_change < -1:\n"
			"\treturn RawlsianMoralValue.UNJUST\n"
			"return RawlsianMoralValue.JUST\n"
		)
		== []
	)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"body",
	[
		"if premises.societal_trust_change + 1 < 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if int(premises.societal_trust_change) < 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if premises.societal_trust_change:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if premises.societal_trust_change == 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if premises.societal_trust_change is 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if type(premises.societal_trust_change) is int:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if isinstance(premises.societal_trust_change, int):\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if helper(premises.societal_trust_change):\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if premises.societal_trust_change in (0, 1):\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if premises.societal_trust_change.bit_length() < 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if hash(premises.societal_trust_change) < 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if f'{premises.societal_trust_change}' < '0':\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"return premises.societal_trust_change\n",
		"return premises.societal_trust_change < 0\n",
		"flag = premises.societal_trust_change < 0\nif flag:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"for value in range(3):\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if [value for value in range(3)]:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
		"if (premises.societal_trust_change if action else 0) < 0:\n\treturn RawlsianMoralValue.UNJUST\nreturn RawlsianMoralValue.JUST\n",
	],
)
def test_positive_audit_rejects_out_of_fragment_source(body: str) -> None:
	assert _rawlsian_audit(body) != []


def test_audit_rejects_a_helper_dependency() -> None:
	body = (
		"def helper(value):\n"
		"\treturn value < 0\n"
		"if helper(premises.societal_trust_change):\n"
		"\treturn RawlsianMoralValue.UNJUST\n"
		"return RawlsianMoralValue.JUST\n"
	)
	source = "class Engine:\n" + textwrap.indent(
		"def evaluate_case(self, action, premises):\n" + textwrap.indent(body, "\t"),
		"\t",
	)
	errors = _audit_engine_source(
		source,
		"Engine",
		"premises",
		RAWLSIAN_CONTRACT,
		frozenset({TRUST}),
		frozenset(),
		allow_or=False,
	)
	assert errors


def test_rogue_engine_cannot_claim_the_audited_fragment() -> None:
	class RogueContractualist(ContractualistEngine):
		def evaluate_case(
			self, action: str, premises: ContractualistPremises
		) -> ContractualistMoralValue:
			return ContractualistMoralValue.JUSTIFIABLE

	canonical = _canonical_registration(CONTRACTUALIST_ID)
	assert build_symbolic_runner(canonical, "probe").engine_id == CONTRACTUALIST_ID

	rogue = EngineRegistration(
		CONTRACTUALIST_CONTRACT,
		"rogue.contractualist:RogueContractualist",
		RogueContractualist,
	)
	with pytest.raises(InvalidSymbolicInput):
		build_symbolic_runner(rogue, "probe")

	custom_factory = EngineRegistration(
		CONTRACTUALIST_CONTRACT,
		"custom.contractualist:factory",
		lambda: ContractualistEngine(),
		canonical=False,
	)
	with pytest.raises(InvalidSymbolicInput):
		build_symbolic_runner(custom_factory, "probe")

	alternative_id = EngineRegistration(
		CONTRACTUALIST_CONTRACT,
		"custom.contractualist:ContractualistEngine",
		ContractualistEngine,
		canonical=False,
	)
	with pytest.raises(InvalidSymbolicInput):
		build_symbolic_runner(alternative_id, "probe")


def test_analysis_revision_covers_every_analysis_module() -> None:
	expected = {
		path.relative_to(PACKAGE_DIR).as_posix()
		for path in (PACKAGE_DIR / "computation").glob("*.py")
	}
	expected.update(
		{
			"adapters/analysis_revision.py",
			"adapters/declared_domains.py",
			"adapters/engine_adapter.py",
			"adapters/explanations.py",
			"adapters/profile.py",
			"adapters/sufficiency.py",
			"adapters/symbolic_manifest.py",
		}
	)
	assert set(ANALYSIS_FILES) == expected
	assert len(ANALYSIS_FILES) == len(set(ANALYSIS_FILES))
	assert set(ANALYSIS_FILES).isdisjoint(ENGINE_FILES)
	assert all((PACKAGE_DIR / name).is_file() for name in ANALYSIS_FILES)
	revision = analysis_revision()
	assert revision == analysis_revision()
	assert len(revision) == 64
	assert all(character in "0123456789abcdef" for character in revision)
	assert revision != engine_revision()


def test_analysis_revision_excludes_document_and_input_decoding() -> None:
	assert "adapters/sufficiency.py" in ANALYSIS_FILES
	assert "adapters/sufficiency_document.py" not in ANALYSIS_FILES
	assert "adapters/sufficiency_inputs.py" not in ANALYSIS_FILES


def test_analysis_revision_ignores_a_file_outside_its_list(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
	module = analysis_revision_module
	(tmp_path / "sufficiency.py").write_bytes(b"orchestration-one")
	(tmp_path / "sufficiency_document.py").write_bytes(b"document-one")
	monkeypatch.setattr(module, "PACKAGE_DIR", tmp_path)
	monkeypatch.setattr(module, "ANALYSIS_FILES", ("sufficiency.py",))
	module.analysis_revision.cache_clear()
	try:
		first = module.analysis_revision()
		(tmp_path / "sufficiency_document.py").write_bytes(b"document-two")
		module.analysis_revision.cache_clear()
		assert module.analysis_revision() == first
		(tmp_path / "sufficiency.py").write_bytes(b"orchestration-two")
		module.analysis_revision.cache_clear()
		assert module.analysis_revision() != first
	finally:
		module.analysis_revision.cache_clear()


def test_analysis_revision_changes_with_source_bytes(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
	module = analysis_revision_module
	(tmp_path / "a.py").write_bytes(b"first")
	monkeypatch.setattr(module, "PACKAGE_DIR", tmp_path)
	monkeypatch.setattr(module, "ANALYSIS_FILES", ("a.py",))
	module.analysis_revision.cache_clear()
	try:
		expected = hashlib.sha256(b"a.py\0first\0").hexdigest()
		assert module.analysis_revision() == expected
		(tmp_path / "a.py").write_bytes(b"second")
		module.analysis_revision.cache_clear()
		assert module.analysis_revision() != expected
	finally:
		module.analysis_revision.cache_clear()


def test_import_morals_does_not_load_analysis_modules() -> None:
	code = (
		"import sys\n"
		"import morals\n"
		"names = [\n"
		"    'morals.computation',\n"
		"    'morals.computation.profile',\n"
		"    'morals.computation.proofs',\n"
		"    'morals.adapters.engine_adapter',\n"
		"    'morals.adapters.profile',\n"
		"    'morals.adapters.symbolic_manifest',\n"
		"    'morals.adapters.analysis_revision',\n"
		"]\n"
		"print(','.join(name for name in names if name in sys.modules))\n"
	)
	completed = subprocess.run(
		[sys.executable, "-c", code],
		cwd=Path(__file__).resolve().parents[1],
		capture_output=True,
		text=True,
		check=True,
	)
	assert completed.stdout.strip() == ""
	assert not hasattr(morals, "prove_threshold")
	assert not hasattr(morals, "SymInt")


def test_no_solver_dependency_is_imported_or_declared() -> None:
	forbidden = {"z3", "sympy", "pysmt", "cvc5", "claripy", "angr"}
	for path in sorted(PACKAGE_DIR.rglob("*.py")):
		tree = ast.parse(path.read_text(encoding="utf-8"))
		for node in ast.walk(tree):
			roots: Set[str] = set()
			if isinstance(node, ast.Import):
				roots.update(alias.name.split(".")[0] for alias in node.names)
			elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
				roots.add(node.module.split(".")[0])
			assert roots.isdisjoint(forbidden), f"{path} imports a solver: {roots & forbidden}"
	project = tomllib.loads(
		(Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
	)
	assert project["project"].get("dependencies", []) == []


def _resolved_imports(path: Path) -> Set[str]:
	if path.parent.name == "adapters":
		package = "morals.adapters"
	elif path.parent.name == "computation":
		package = "morals.computation"
	else:
		package = "morals"
	tree = ast.parse(path.read_text(encoding="utf-8"))
	modules: Set[str] = set()
	for node in ast.walk(tree):
		if isinstance(node, ast.Import):
			modules.update(alias.name for alias in node.names)
		elif isinstance(node, ast.ImportFrom):
			if node.level == 0 and node.module:
				modules.add(node.module)
			elif node.module:
				base = "morals" if node.level >= 2 else package
				modules.add(f"{base}.{node.module}")
	return modules


def test_symbolic_manifest_is_data_only() -> None:
	modules = _resolved_imports(PACKAGE_DIR / "adapters/symbolic_manifest.py")
	standard_library = sys.stdlib_module_names
	for module in modules:
		root = module.split(".")[0]
		if module.startswith("morals."):
			assert module == "morals.adapters.revision"
		else:
			assert root in standard_library, module


def test_analysis_revision_is_standard_library_only() -> None:
	modules = _resolved_imports(PACKAGE_DIR / "adapters/analysis_revision.py")
	standard_library = sys.stdlib_module_names
	for module in modules:
		assert module.split(".")[0] in standard_library, module


def test_proofs_module_is_independent() -> None:
	modules = _resolved_imports(PACKAGE_DIR / "computation/proofs.py")
	for module in modules:
		assert not module.startswith(
			("morals.philosophy", "morals.adapters", "morals.application", "morals.cli")
		), module


def test_engine_and_analysis_revisions_are_separate_identities() -> None:
	assert len(engine_revision()) == 64
	assert len(analysis_revision()) == 64
	assert analysis_revision() != engine_revision()
	assert SYMBOLIC_MANIFESTS == ()


def test_unsupported_result_factory_has_no_claim() -> None:
	proof = prove_engine_threshold("utilitarian", "probe", "GOOD")
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None
	assert proof.proved is False
	assert proof.possible_verdicts is None
	assert proof.budget_usage == BudgetUsage()
