# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A first keyed-case workflow over selected engines.

A case document supplies only the premises it assessed. The report keeps
each selected engine's own verdict, or its undetermined status when a
required premise is absent. Undetermined is not a neutral verdict.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	load_bundled_document_case,
	render_text,
)


def main() -> None:
	"""Read two bundled documents and show determined and undetermined engines."""
	trolley = load_bundled_document_case("trolley_incomplete")
	runner = MoralEngineRunner(select=["kantian", "ethics_of_care", "rawlsian"])
	trolley_report = build_evaluation_report(runner.run_case(trolley.action, trolley.case))
	print(render_text(trolley_report, "summary"))

	scope = load_bundled_document_case("rawlsian_out_of_scope")
	scope_runner = MoralEngineRunner(select=["rawlsian"])
	scope_report = build_evaluation_report(scope_runner.run_case(scope.action, scope.case))
	scope_engine = scope_report.engines[0]
	print("Scope case:", scope_report.case.label)
	print("Rawlsian status:", scope_engine.status.value)
	print("Inapplicable premises:", ", ".join(scope_engine.inapplicable))
	print("Undetermined is not a neutral verdict.")
	print("Readiness is not logical sufficiency.")


if __name__ == "__main__":
	main()
