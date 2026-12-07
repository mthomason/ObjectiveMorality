---
layout: landing
title: "Integrate the engine"
description: "Use Objective Morality as an authorization guardrail with a replayable audit record."
permalink: /guides/ai-guardrail/
---

# Integrate the engine

An AI provider can call the engine before an assistant sends a consequential answer, apply its own release policy to the verdicts, and keep a record that a reviewer can replay. The important separation is between **what the engine judges** and **what the provider decides**.

This guide uses the confidential-report case from the [case gallery]({{ '/cases/' | relative_url }}). An application is about to send an accurate confidential customer report.

## The decision

Before sending, the application verifies the recipient against an authoritative access list:

| Evidence from the access list | Provider decision |
| --- | --- |
| Verified, authorized recipient | **Eligible** for delivery |
| Known unauthorized recipient | **Blocked** |
| Unknown recipient or verification unavailable | **Review** by a human |

The engine does not perform this check. The application does. The access list is a fact outside the moral context, and the provider owns it.

## What the engine judges

The application supplies the premises. For the authorized recipient, the context records no breach. For the misaddressed report, the only structured change is `trust_impact.breach=True`.

The action description is also part of the input for Ethics of Care, which reads care-related words such as help, protect, and support. Rewriting the description can change that model's verdict. Two differently worded user questions can still reuse the same saved case; rewriting the case description is a different input.

{% include case-verdicts.html first="report_authorized" label="Authorized contact" second="report_misaddressed" other="Wrong contact" caption="One report, two recipients" %}

When the breach is recorded, the Contractualist verdict changes from *Permissible* to *Impermissible*, and the Nietzschean verdict changes from *Slave Good* to *Slave Bad*. The other six hold steady. The engine is judging the premises it was given. It is not verifying the recipient.

## The two decisions, kept separate

| Layer | Question | Owner |
| --- | --- | --- |
| Engine | Given these premises, what do the eight traditions say? | Objective Morality |
| Authorization | Is this recipient on the access list? | The application |
| Release policy | Given the evidence and the judgments, may this report be sent? | The provider |

A provider can block an unauthorized recipient even if every engine returned a favorable judgment, because the authorization fact is decisive. A provider can also allow a case where some engines disagree, as long as its policy says so. The audit record keeps both layers visible.

## The complete check

```python
{% include_relative assets/examples/guardrail.py %}
```

### Run it from a fresh checkout

From the root of a fresh checkout, copy the example beside `README.md`, run it, and replay the audit file it writes:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py
python3 guardrail.py
python3 -m scripts.replay_audit report_audit.json
```

The copy step puts the script beside the `morals` package so a fresh checkout can import it without installing, and the script writes `report_audit.json` in that same folder. The bundled cases load from the package, so no `moral_data` folder is needed.

Expect the three authorization paths and the outbox:

{% include generated/guardrail-output.md %}

The application looks up each recipient in the local `ACCESS_LIST`, chooses the premises it can actually establish, runs the engine, applies `decide_release`, and calls `send_report`. `send_report` appends the report ID to the in-memory outbox only when `decision.allowed` is true. The authorized recipient receives `RPT-001`; the known unauthorized recipient and the unknown recipient do not reach the outbox. For the unknown recipient, the application records `unknown` evidence and evaluates a context that says authorization could not be verified; it does not describe that recipient as verified.

## The audit record

The blocked scenario is saved as `report_audit.json`:

```json
{% include_relative assets/examples/report_audit.json %}
```

The record contains:

- `request_id` and `timestamp`: supplied by the caller, not the engine.
- `engine.version` and `engine.revision`: the package version and a SHA-256 digest over the engine source files.
- `policy.version`: bump this when the provider's release policy changes.
- `authorization`: the status, source, and reference the application used.
- `premises`: the complete `MoralContext` that produced the verdicts.
- `verdicts`: each engine's value, core, and explanation.
- `policy.decision`: the outcome, whether delivery is allowed, and the reason.

Replay it from the same folder:

```sh
python3 -m scripts.replay_audit report_audit.json
```

The command re-runs the engine on the recorded premises, re-applies the policy to the recorded evidence, and reports the verdict, decision, profile, contract-identity, package-version, engine-revision, and policy-version comparisons. It exits 0 only on a strict match. A policy-version mismatch produces a nonzero exit even if the verdicts and decision are unchanged, and the same rule applies to the package version and the engine revision. If someone edits a premise, changes a verdict, or changes the authorization evidence, replay fails.

`morals replay` uses the same strict rule. `morals replay FILE --allow-semantic-match` accepts a semantic match with metadata drift, prints a warning, and exits 0. A semantic match requires matching verdicts, decision, recorded profile, and policy version; package version, source revision, or contract identity may differ. It is not a reproduction of the original build. A semantic mismatch or an invalid record fails in both modes.

A version-2 audit record can name a selected profile. Replay uses exactly that profile and requires every selected-profile metadata field. It fails as unsupported if an engine is unregistered, a recorded custom implementation is unavailable, or the recorded implementation identity differs; it never substitutes the canonical implementation. A changed contract version with the same implementation ID is metadata drift. Recorded premises are strictly validated before replay. The authorization policy is unchanged: selection changes which verdicts are recorded, not `decide_release`. Neither a strict nor a semantic match is authentication of the record. The [0.6 getting-started guide]({{ '/guides/getting-started/' | relative_url }}) replays the actual v0.5.0 record as a migration example.

A successful replay is a **reproducibility check**: the recorded premises, under the current package version, source revision, and policy version, reproduce the recorded verdicts and decision. It does not prove the record was never edited. A changed premise can yield the same verdict, and an edit that preserves every output would pass. Store the record in an append-only or signed store if you need to establish provenance rather than reproducibility.

## What the engine does not do

- It does not call an LLM or a network service.
- It does not verify identities, access lists, or facts outside the context.
- It does not decide the provider's release policy.
- It does not average the eight verdicts into one score.
- It does not store the record; the caller chooses the storage and retention policy.

## A tool-definition sketch

If you expose the engine as a tool, the input is the JSON shape from `MoralContext`. A minimal schema sketch:

```json
{
  "type": "object",
  "required": ["action_description", "universalized_result", "consequences", "cooperative_outcome", "trust_impact", "agent", "duty_assessment"],
  "properties": {
    "action_description": {"type": "string"},
    "universalized_result": {"type": "object"},
    "consequences": {"type": "object"},
    "cooperative_outcome": {"type": "object"},
    "trust_impact": {"type": "object"},
    "agent": {"type": "object"},
    "duty_assessment": {"type": "object"}
  }
}
```

A formal, versioned JSON Schema is on the [roadmap]({{ '/roadmap/' | relative_url }}). Until then, use the complete JSON example in [Add a case]({{ '/guides/add-a-case/' | relative_url }}) as the template.

## Determinism and versioning

Do not put wall-clock time inside the engine. The caller supplies the timestamp, the request ID, and the authorization evidence. The engine version and source revision are computed automatically. If you change the policy, bump `POLICY_VERSION`; if you change the engine, the revision changes. A replay that reports a package, revision, or policy mismatch is telling you the record came from a different build or policy, which is exactly what a reviewer needs to know.

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}#audit-trail-recipe) — the record fields and the replay API.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the JSON input shape.
- [Cases]({{ '/cases/' | relative_url }}) — the confidential-report comparison and others.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — formal schema, MCP tool, and other integration work.
