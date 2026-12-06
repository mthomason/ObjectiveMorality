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

Run it from the project folder:

```sh
python3 guardrail.py
```

Expect:

{% include generated/guardrail-output.md %}

The send function is the enforcement point: it calls the guardrail first and sends only when `decision.allowed` is true. A blocked or review outcome never reaches the send call.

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

Replay it:

```sh
python3 -m scripts.replay_audit report_audit.json
```

The command re-runs the engine on the recorded premises, re-applies the policy to the recorded evidence, and exits 0 only when the verdicts and the decision match. If someone edits a premise, changes a verdict, or changes the authorization evidence, replay fails. That is the point of the record.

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

Do not put wall-clock time inside the engine. The caller supplies the timestamp, the request ID, and the authorization evidence. The engine version and source revision are computed automatically. If you change the policy, bump `POLICY_VERSION`; if you change the engine, the revision changes. A replay that reports a revision mismatch is telling you the record came from a different engine build, which is exactly what a reviewer needs to know.

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}#audit-trail-recipe) — the record fields and the replay API.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the JSON input shape.
- [Cases]({{ '/cases/' | relative_url }}) — the confidential-report comparison and others.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — formal schema, MCP tool, and other integration work.
