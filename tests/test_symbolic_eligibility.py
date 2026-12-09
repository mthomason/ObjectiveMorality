#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The symbolic manifest, source audit, and real-engine proofs must agree."""

from __future__ import annotations

import ast
import hashlib
import subprocess
import sys
import textwrap
import tomllib
from dataclasses import fields, replace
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
	manifest_for,
	resolve_manifest,
)
from morals.computation import (
	BudgetUsage,
	ClaimStrength,
	IntegerRegion,
	InvalidProofInput,
	ProofStatus,
	SymbolicConstraint,
)
from morals.philosophy.contracts import (
	CONTRACTUALIST_CONTRACT,
	RAWLSIAN_CONTRACT,
	BooleanType,
	EngineContract,
	IntegerType,
)
from morals.philosophy.premise_views import ContractualistPremises, RawlsianPremises
from morals.philosophy.registry import EngineRegistration, default_engine_registrations
from morals.philosophy.traditions.contractualist import ContractualistEngine
from morals.philosophy.traditions.rawlsian import RawlsianEngine
from morals.philosophy.values import RawlsianMoralValue

TRUST = "cooperative_outcome.societal_trust_change"
BREACH = "trust_impact.breach"
PINNED_ENGINE_REVISION = "3ac8c3b7a2662b11f338caecf6fc223b3333f814bc75326e50c38149876fd1ba"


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
	"""Re-derive the admitted fragment with a positive AST allowlist."""
	tree = ast.parse(source)
	engine = None
	for node in tree.body:
		if isinstance(node, ast.ClassDef) and node.name == engine_class:
			engine = node
			break
	if engine is None:
		return [f"class {engine_class!r} not found"]
	method = None
	for node in engine.body:
		if isinstance(node, ast.FunctionDef) and node.name == "evaluate_case":
			method = node
			break
	if method is None:
		return ["evaluate_case not found"]
	errors: List[str] = []
	if method.decorator_list:
		errors.append("evaluate_case must not be decorated")
	argument_names = [argument.arg for argument in method.args.args]
	if argument_names != ["self", "action", premise_parameter]:
		errors.append(f"unexpected evaluate_case arguments: {argument_names}")
	if any(default is not None for default in method.args.defaults):
		errors.append("evaluate_case must not have defaults")
	if method.args.vararg is not None or method.args.kwarg is not None:
		errors.append("evaluate_case must not use *args or **kwargs")
	if method.args.kwonlyargs:
		errors.append("evaluate_case must not use keyword-only arguments")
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
		frozenset({"cooperative_outcome.societal_trust_change"}),
		frozenset(),
		allow_or=False,
	)


def test_manifest_pins_and_matches_the_current_engine_revision() -> None:
	assert engine_revision() == PINNED_ENGINE_REVISION
	assert [manifest.engine_id for manifest in SYMBOLIC_MANIFESTS] == [
		"contractualist",
		"rawlsian",
	]
	assert len(SYMBOLIC_MANIFESTS) == 2
	for manifest in SYMBOLIC_MANIFESTS:
		assert manifest.engine_revision == engine_revision()
		assert manifest.manifest_version == SYMBOLIC_MANIFEST_VERSION
		assert manifest.helper_dependencies == ()
		assert "Positive allowlist" in manifest.audit_method
		assert manifest.evidence
		assert "identity" in manifest.forbidden_operations
		assert "type_check" in manifest.forbidden_operations
		if manifest.engine_id == "rawlsian":
			assert "compare_lt:int_constant" in manifest.allowed_operations
			assert "philosophy/traditions/rawlsian.py" in manifest.audited_modules
			assert manifest.audited_functions == ("RawlsianEngine.evaluate_case",)
		else:
			assert "short_circuit_or" in manifest.allowed_operations
			assert "philosophy/traditions/contractualist.py" in manifest.audited_modules
			assert manifest.audited_functions == ("ContractualistEngine.evaluate_case",)
		assert len(manifest.manifest_digest) == 64
		assert manifest.manifest_digest == manifest._compute_digest()
		assert manifest.manifest_digest != "0" * 64
		resolution = resolve_manifest(manifest.engine_id)
		assert resolution.status is ManifestStatus.ELIGIBLE
		assert resolution.manifest is manifest
		assert resolution.eligible


def test_manifest_leaf_partitions_match_the_real_contracts() -> None:
	for manifest in SYMBOLIC_MANIFESTS:
		contract = {
			"rawlsian": RAWLSIAN_CONTRACT,
			"contractualist": CONTRACTUALIST_CONTRACT,
		}[manifest.engine_id]
		bindings = {binding.definition.key: binding.definition for binding in contract.bindings}
		assert set(manifest.symbolic_leaves) | set(manifest.finite_leaves) == set(bindings)
		assert set(manifest.symbolic_leaves).isdisjoint(manifest.finite_leaves)
		for leaf in manifest.symbolic_leaves:
			assert isinstance(bindings[leaf].value_type, IntegerType)
		for leaf in manifest.finite_leaves:
			assert isinstance(bindings[leaf].value_type, BooleanType)
			assert manifest.finite_domains[leaf] == (False, True)
		premise_type = contract.premise_type
		assert premise_type is not None
		params = premise_type.__dataclass_params__  # type: ignore[attr-defined]
		assert params.frozen
		assert "__slots__" in vars(premise_type)
		assert "__post_init__" not in vars(premise_type)
		assert [field.name for field in fields(premise_type)] == [
			binding.field_name for binding in contract.bindings
		]
	assert RawlsianEngine.contract is RAWLSIAN_CONTRACT
	assert ContractualistEngine.contract is CONTRACTUALIST_CONTRACT
	assert type(RawlsianEngine()).evaluate_case is RawlsianEngine.evaluate_case
	assert type(ContractualistEngine()).evaluate_case is ContractualistEngine.evaluate_case


def test_manifest_resolution_refuses_unsupported_engines() -> None:
	for engine_id in ("utilitarian", "kantian", "rossian", "nietzschean", "aristotelian"):
		resolution = resolve_manifest(engine_id)
		assert resolution.status is ManifestStatus.UNSUPPORTED_ENGINE
		assert resolution.manifest is None
		assert resolution.reason
		assert resolution.remedy
		eligibility = resolve_symbolic_eligibility(engine_id)
		assert eligibility.status is ManifestStatus.UNSUPPORTED_ENGINE
		assert eligibility.eligibility is None
		proof = prove_engine_threshold(engine_id, "probe", "GOOD")
		assert proof.status is ProofStatus.UNSUPPORTED
		assert proof.proved is False
		assert proof.claim_strength is None
		assert proof.unsupported is not None
		assert proof.remedy is not None


def test_revision_mismatch_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
	resolution = resolve_manifest("rawlsian", current_engine_revision="0" * 64)
	assert resolution.status is ManifestStatus.REVISION_MISMATCH
	assert resolution.audited_engine_revision == PINNED_ENGINE_REVISION
	assert resolution.reason is not None and "revision" in resolution.reason

	monkeypatch.setattr(symbolic_manifest_module, "engine_revision", lambda: "0" * 64)
	eligibility = resolve_symbolic_eligibility("rawlsian")
	assert eligibility.status is ManifestStatus.REVISION_MISMATCH
	assert eligibility.eligibility is None
	proof = prove_engine_threshold("rawlsian", "probe", "UNJUST")
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None
	assert proof.unsupported is not None and "revision" in proof.unsupported


def test_manifest_mismatch_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
	rawlsian = manifest_for("rawlsian")
	contractualist = manifest_for("contractualist")
	assert rawlsian is not None and contractualist is not None
	tampered = replace(
		rawlsian,
		finite_leaves=("trust_impact.breach",),
		finite_domains={"trust_impact.breach": (False, True)},
	)
	tampered_resolution = resolve_manifest("rawlsian")
	assert tampered_resolution.status is ManifestStatus.ELIGIBLE  # the real entry is untouched
	monkeypatch.setattr(
		symbolic_manifest_module,
		"_MANIFESTS_BY_ID",
		MappingProxyType(
			{
				"contractualist": contractualist,
				"rawlsian": tampered,
			}
		),
	)
	resolution = resolve_symbolic_eligibility("rawlsian")
	assert resolution.status is ManifestStatus.MANIFEST_MISMATCH
	assert resolution.eligibility is None
	assert resolution.reason is not None
	proof = prove_engine_threshold("rawlsian", "probe", "UNJUST")
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None

	version_tampered = replace(rawlsian, manifest_version="not-supported")
	monkeypatch.setattr(
		symbolic_manifest_module,
		"_MANIFESTS_BY_ID",
		MappingProxyType(
			{
				"contractualist": contractualist,
				"rawlsian": version_tampered,
			}
		),
	)
	version_resolution = resolve_manifest("rawlsian")
	assert version_resolution.status is ManifestStatus.MANIFEST_MISMATCH


def test_tampered_manifest_digest_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
	rawlsian = manifest_for("rawlsian")
	contractualist = manifest_for("contractualist")
	assert rawlsian is not None and contractualist is not None
	tampered = replace(rawlsian)
	object.__setattr__(tampered, "manifest_digest", "0" * 64)
	monkeypatch.setattr(
		symbolic_manifest_module,
		"_MANIFESTS_BY_ID",
		MappingProxyType(
			{
				"contractualist": contractualist,
				"rawlsian": tampered,
			}
		),
	)
	resolution = resolve_manifest("rawlsian")
	assert resolution.status is ManifestStatus.MANIFEST_MISMATCH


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


def test_real_engine_source_passes_the_positive_audit() -> None:
	rawlsian_source = (PACKAGE_DIR / "philosophy/traditions/rawlsian.py").read_text(
		encoding="utf-8"
	)
	contractualist_source = (PACKAGE_DIR / "philosophy/traditions/contractualist.py").read_text(
		encoding="utf-8"
	)
	rawlsian_errors = _audit_engine_source(
		rawlsian_source,
		"RawlsianEngine",
		"premises",
		RAWLSIAN_CONTRACT,
		frozenset({TRUST}),
		frozenset(),
		allow_or=False,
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
	assert rawlsian_errors == []
	assert contractualist_errors == []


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
	assert manifest_for("rawlsian") is not None
	assert manifest_for("rawlsian").helper_dependencies == ()  # type: ignore[union-attr]


def test_rogue_engine_cannot_claim_the_audited_fragment() -> None:
	class RogueRawlsian(RawlsianEngine):
		def evaluate_case(self, action: str, premises: RawlsianPremises) -> RawlsianMoralValue:
			return RawlsianMoralValue.JUST

	canonical = None
	for registration in default_engine_registrations():
		if registration.contract.engine_id == "rawlsian":
			canonical = registration
			break
	assert canonical is not None
	assert build_symbolic_runner(canonical, "probe").engine_id == "rawlsian"

	rogue = EngineRegistration(RAWLSIAN_CONTRACT, "rogue.rawlsian:RogueRawlsian", RogueRawlsian)
	with pytest.raises(InvalidSymbolicInput):
		build_symbolic_runner(rogue, "probe")

	custom_factory = EngineRegistration(
		RAWLSIAN_CONTRACT,
		"custom.rawlsian:factory",
		lambda: RawlsianEngine(),
		canonical=False,
	)
	with pytest.raises(InvalidSymbolicInput):
		build_symbolic_runner(custom_factory, "probe")

	alternative_id = EngineRegistration(
		RAWLSIAN_CONTRACT,
		"custom.rawlsian:RawlsianEngine",
		RawlsianEngine,
		canonical=False,
	)
	with pytest.raises(InvalidSymbolicInput):
		build_symbolic_runner(alternative_id, "probe")


def test_rawlsian_symbolic_claims() -> None:
	unjust = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(-1)}),
	)
	assert unjust.status is ProofStatus.PROVEN
	assert unjust.proved
	assert unjust.observed_verdicts == ("UNJUST",)
	assert unjust.possible_verdicts == ("UNJUST",)
	assert unjust.target_witness is not None
	assert unjust.target_witness.assignment[TRUST] == -1
	assert unjust.budget_usage.forks == 1
	assert unjust.budget_usage.evaluations == 3
	assert unjust.pruned_paths == 1
	assert unjust.eligibility is not None
	assert unjust.eligibility.engine_revision == engine_revision()
	assert unjust.eligibility.analysis_revision == analysis_revision()
	assert unjust.claim_strength is ClaimStrength.MATHEMATICAL

	just = prove_engine_threshold(
		"rawlsian",
		"probe",
		"JUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_least(0)}),
	)
	assert just.status is ProofStatus.PROVEN
	assert just.target_witness is not None
	assert just.target_witness.assignment[TRUST] == 0

	zero = prove_engine_threshold(
		"rawlsian",
		"probe",
		"JUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.between(0, 0)}),
	)
	assert zero.status is ProofStatus.PROVEN

	not_unjust = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(0)}),
	)
	assert not_unjust.status is ProofStatus.COUNTEREXAMPLE
	assert not_unjust.counterexample is not None
	assert not_unjust.counterexample.verdict == "JUST"
	assert not_unjust.counterexample.assignment[TRUST] == 0
	assert not_unjust.observed_verdicts == ("JUST", "UNJUST")
	assert not_unjust.claim_strength is ClaimStrength.MATHEMATICAL

	large = 10**400
	huge_negative = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(-(large))}),
	)
	assert huge_negative.status is ProofStatus.PROVEN
	assert huge_negative.target_witness is not None
	assert huge_negative.target_witness.assignment[TRUST] == -(large)
	huge_positive = prove_engine_threshold(
		"rawlsian",
		"probe",
		"JUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_least(large)}),
	)
	assert huge_positive.status is ProofStatus.PROVEN
	assert huge_positive.target_witness is not None
	assert huge_positive.target_witness.assignment[TRUST] == large


def test_rawlsian_record_rejects_inconsistent_scope() -> None:
	proof = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(-1)}),
	)
	assert proof.effective_domain is not None
	assert proof.constraint is not None
	with pytest.raises(InvalidProofInput):
		replace(
			proof,
			effective_domain=replace(
				proof.effective_domain,
				regions={TRUST: IntegerRegion.unbounded()},
			),
		)
	with pytest.raises(InvalidProofInput):
		replace(proof, constraint=None)
	with pytest.raises(InvalidProofInput):
		replace(
			proof,
			constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(-2)}),
		)
	with pytest.raises(InvalidProofInput):
		replace(
			proof,
			assessment=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(-2)}),
		)
	with pytest.raises(InvalidProofInput):
		replace(proof, finite_contexts=2)


def test_contractualist_record_rejects_inconsistent_finite_scope() -> None:
	full = prove_engine_threshold("contractualist", "probe", "IMPERMISSIBLE")
	assert full.effective_domain is not None
	with pytest.raises(InvalidProofInput):
		replace(full, finite_contexts=1)
	with pytest.raises(InvalidProofInput):
		replace(
			full,
			constraint=SymbolicConstraint(finite_values={BREACH: (2,)}),
		)
	with pytest.raises(InvalidProofInput):
		replace(
			full,
			effective_domain=replace(
				full.effective_domain,
				finite_values={BREACH: (False, True, 2)},
			),
		)
	with pytest.raises(InvalidProofInput):
		replace(
			full,
			effective_domain=replace(
				full.effective_domain,
				finite_values={BREACH: (True,)},
			),
		)
	with pytest.raises(InvalidProofInput):
		replace(
			full,
			assessment=SymbolicConstraint(finite_values={BREACH: (False,)}),
		)
	reordered = replace(
		full,
		effective_domain=replace(
			full.effective_domain,
			finite_values={BREACH: (True, False)},
		),
	)
	assert reordered.finite_contexts == 2


def test_contractualist_symbolic_claims() -> None:
	breach = prove_engine_threshold(
		"contractualist",
		"probe",
		"IMPERMISSIBLE",
		constraint=SymbolicConstraint(finite_values={BREACH: (True,)}),
	)
	assert breach.status is ProofStatus.PROVEN
	assert breach.finite_contexts == 1
	assert breach.forks == 0
	assert breach.target_witness is not None
	assert breach.target_witness.assignment[BREACH] is True

	not_breach_nonnegative = prove_engine_threshold(
		"contractualist",
		"probe",
		"PERMISSIBLE",
		constraint=SymbolicConstraint(
			finite_values={BREACH: (False,)},
			regions={TRUST: IntegerRegion.at_least(0)},
		),
	)
	assert not_breach_nonnegative.status is ProofStatus.PROVEN
	assert not_breach_nonnegative.finite_contexts == 1
	assert not_breach_nonnegative.target_witness is not None
	assert not_breach_nonnegative.target_witness.assignment[TRUST] == 0

	not_breach = prove_engine_threshold(
		"contractualist",
		"probe",
		"PERMISSIBLE",
		constraint=SymbolicConstraint(finite_values={BREACH: (False,)}),
	)
	assert not_breach.status is ProofStatus.COUNTEREXAMPLE
	assert not_breach.counterexample is not None
	assert not_breach.counterexample.verdict == "IMPERMISSIBLE"
	assert not_breach.counterexample.assignment[BREACH] is False
	not_breach_trust = not_breach.counterexample.assignment[TRUST]
	assert isinstance(not_breach_trust, int)
	assert not_breach_trust <= -1
	assert not_breach.observed_verdicts == ("IMPERMISSIBLE", "PERMISSIBLE")
	assert not_breach.finite_contexts == 1

	all_contexts = prove_engine_threshold(
		"contractualist",
		"probe",
		"IMPERMISSIBLE",
	)
	assert all_contexts.status is ProofStatus.COUNTEREXAMPLE
	assert all_contexts.finite_contexts == 2
	assert all_contexts.contexts_started == 2 and all_contexts.contexts_completed == 2
	assert all_contexts.counterexample is not None
	assert all_contexts.counterexample.verdict == "PERMISSIBLE"


def test_counterexample_replays_through_the_direct_real_engine() -> None:
	rawlsian = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(0)}),
	)
	assert rawlsian.counterexample is not None
	rawlsian_value = rawlsian.counterexample.assignment[TRUST]
	assert isinstance(rawlsian_value, int)
	assert not isinstance(rawlsian_value, bool)
	rawlsian_int: int = rawlsian_value
	assert (
		RawlsianEngine().evaluate_case("probe", RawlsianPremises(rawlsian_int)).name
		== rawlsian.counterexample.verdict
	)

	contractualist = prove_engine_threshold(
		"contractualist",
		"probe",
		"PERMISSIBLE",
		constraint=SymbolicConstraint(finite_values={BREACH: (False,)}),
	)
	assert contractualist.counterexample is not None
	breach_value = contractualist.counterexample.assignment[BREACH]
	trust_value = contractualist.counterexample.assignment[TRUST]
	assert isinstance(breach_value, bool)
	assert isinstance(trust_value, int)
	assert not isinstance(trust_value, bool)
	trust_int: int = trust_value
	assert (
		ContractualistEngine()
		.evaluate_case("probe", ContractualistPremises(breach_value, trust_int))
		.name
		== contractualist.counterexample.verdict
	)


def test_differential_grid_agreement() -> None:
	"""A bounded grid is corroboration, not the basis of the symbolic proof."""
	rawlsian_engine = RawlsianEngine()
	rawlsian_proof = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(0)}),
	)
	assert rawlsian_proof.complete
	assert rawlsian_proof.possible_verdicts == ("JUST", "UNJUST")
	for value in range(-8, 9):
		direct = rawlsian_engine.evaluate_case("probe", RawlsianPremises(value)).name
		if value <= -1:
			assert direct == "UNJUST"
		elif value == 0:
			assert direct == "JUST"
	assert rawlsian_proof.counterexample is not None
	grid_witness = rawlsian_proof.counterexample.assignment[TRUST]
	assert isinstance(grid_witness, int)
	grid_witness_int: int = grid_witness
	assert (
		rawlsian_engine.evaluate_case("probe", RawlsianPremises(grid_witness_int)).name
		== rawlsian_proof.counterexample.verdict
	)

	contractualist_engine = ContractualistEngine()
	contractualist_proof = prove_engine_threshold(
		"contractualist",
		"probe",
		"PERMISSIBLE",
		constraint=SymbolicConstraint(finite_values={BREACH: (False,)}),
	)
	assert contractualist_proof.complete
	for breach_value in (False, True):
		for trust_value in range(-8, 9):
			direct = contractualist_engine.evaluate_case(
				"probe", ContractualistPremises(breach_value, trust_value)
			).name
			if breach_value or trust_value < 0:
				assert direct == "IMPERMISSIBLE"
			else:
				assert direct == "PERMISSIBLE"
	assert contractualist_proof.counterexample is not None
	grid_breach = contractualist_proof.counterexample.assignment[BREACH]
	grid_trust = contractualist_proof.counterexample.assignment[TRUST]
	assert isinstance(grid_breach, bool)
	assert isinstance(grid_trust, int)
	grid_trust_int: int = grid_trust
	assert (
		contractualist_engine.evaluate_case(
			"probe", ContractualistPremises(grid_breach, grid_trust_int)
		).name
		== contractualist_proof.counterexample.verdict
	)


def test_invalid_target_is_refused() -> None:
	with pytest.raises(InvalidSymbolicInput):
		prove_engine_threshold("rawlsian", "probe", "NOT_A_VERDICT")


def test_engine_and_analysis_revisions_are_separate_identities() -> None:
	assert engine_revision() == PINNED_ENGINE_REVISION
	assert analysis_revision() != engine_revision()
	proof = prove_engine_threshold(
		"rawlsian",
		"probe",
		"UNJUST",
		constraint=SymbolicConstraint(regions={TRUST: IntegerRegion.at_most(-1)}),
	)
	assert proof.eligibility is not None
	assert proof.eligibility.engine_revision == PINNED_ENGINE_REVISION
	assert proof.eligibility.analysis_revision == analysis_revision()
	assert proof.eligibility.manifest_version == SYMBOLIC_MANIFEST_VERSION
	assert proof.eligibility.fragment_id == "rawlsian.integer_comparison_sign"
	assert proof.eligibility.finite_domains == {}


def test_analysis_revision_is_not_the_manifest_revision() -> None:
	rawlsian = manifest_for("rawlsian")
	assert rawlsian is not None
	assert rawlsian.manifest_digest != analysis_revision()
	assert rawlsian.manifest_digest != engine_revision()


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


def test_unsupported_result_factory_has_no_claim() -> None:
	proof = prove_engine_threshold("utilitarian", "probe", "GOOD")
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.claim_strength is None
	assert proof.proved is False
	assert proof.possible_verdicts is None
	assert proof.budget_usage == BudgetUsage()
