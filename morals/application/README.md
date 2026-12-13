# Application layer

The engine judges. The provider decides.

`guardrail.py` is the provider-facing policy layer: it records the premises, the
engine's verdicts, the engine version and revision, the provider's policy version, and
the release decision in one audit record. `replay_audit` re-evaluates a historical
record under the current rules, marks it historical when the implementation or rules
changed, and reports every comparison. `evaluation_report.py` is the one authoritative
report for a selected-profile result; its text, Markdown, and JSON forms are derived
from that report.

`authoring.py` owns the interactive session, adaptive question planning, and keyed case
assembly without a terminal. `agent_authoring.py` is the JSON-compatible,
one-question-at-a-time protocol other programs use; each turn rehydrates the session from
the returned document, carries skipped keys separately, and records only explicit
answers. A skip defers only an unanswered question; changing a confirmed answer requires
an explicit revision or removal. `guidance.py` supplies the plain-language labels and
descriptions both paths share.

This layer depends on `philosophy/` for the judgment and on `adapters/revision.py` for
provenance. It does not render output and does not import the CLI.

`MoralEngineRunner` stays in `philosophy/runner.py` because running the selected
engines is part of the comparison itself, not the provider's policy.
