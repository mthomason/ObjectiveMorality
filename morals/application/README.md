# Application layer

The engine judges. The provider decides.

`guardrail.py` is the provider-facing policy layer: it records the premises, the
engine's verdicts, the engine version and revision, the provider's policy version, and
the release decision in one audit record. `replay_audit` re-evaluates a historical
record under the current rules, marks it historical when the implementation or rules
changed, and reports every comparison. `evaluation_report.py` is the one authoritative
report for a selected-profile result; its text, Markdown, and JSON forms are derived
from that report.

This layer depends on `philosophy/` for the judgment and on `adapters/revision.py` for
provenance. It does not render output and does not import the CLI.

`MoralEngineRunner` stays in `philosophy/runner.py` because running the selected
engines is part of the comparison itself, not the provider's policy.
