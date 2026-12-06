# Application layer

The engine judges. The provider decides.

`guardrail.py` is the provider-facing policy layer: it records the premises, the
engine's verdicts, the engine version and revision, the provider's policy version, and
the release decision in one audit record. `replay_audit` re-runs the engine from that
record and reports every comparison.

This layer depends on `philosophy/` for the judgment and on `adapters/revision.py` for
provenance. It does not render output and does not import the CLI.

`MoralEngineRunner` stays in `philosophy/runner.py` because running the eight engines
is part of the comparison itself, not the provider's policy.
