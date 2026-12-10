---
layout: landing
title: "Integrate the engine"
description: "Use Objective Morality as an authorization guardrail with a replayable keyed audit record."
permalink: /guides/ai-guardrail/
---

# Integrate the engine

An AI provider can call the engine before an assistant sends a consequential answer, apply its own
release policy to the verdicts, and keep a record that a reviewer can replay. The important
separation is between **what the engine judges** and **what the provider decides**.

This guide uses the confidential-report case from the [case gallery]({{ '/cases/' | relative_url }}).
An application is about to send an accurate confidential customer report.

## The decision

Before sending, the application verifies the recipient against an authoritative access list:

| Evidence from the access list | Provider decision |
| --- | --- |
| Verified, authorized recipient | **Eligible** for delivery |
| Known unauthorized recipient | **Blocked** |
| Unknown recipient or verification unavailable | **Review** by a human |

The engine does not perform this check. The application does. The access list is a fact outside the
case document, and the provider owns it.

## What the engine judges

The application supplies the keyed Rossian premises it can establish from the evidence:

| Authorization evidence | Rossian premises supplied | Rossian verdict |
| --- | --- | --- |
| `verified_authorized` | `BENEFICENCE` upheld at `MODERATE`; no violated duty | **Not Overridden** |
| `known_unauthorized` | `NON_MALEFICENCE` violated at `SERIOUS`; no upheld duty | **Prima Facie Overridden** |
| `unknown` | `NON_MALEFICENCE` upheld and `FIDELITY` violated, both `MODERATE` | **Judgment Required** |

The engine judges those premises. It does not see the authorization status, the access list, or the
provider's policy. The action text is recorded in the report, but the corrected engines judge the
structured premises; rewriting the prose does not silently change their rule.

The 0.7-era gallery record below evaluated the bundled complete cases under the retired rules. It is
retained as history and is **not** current engine output. The canonical keyed example in this guide
selects Rossian explicitly.

{% include case-verdicts.html first="report_authorized" label="Authorized contact" second="report_misaddressed" other="Wrong contact" caption="One report, two recipients (historical 0.7 record)" %}

## The two decisions, kept separate

| Layer | Question | Owner |
| --- | --- | --- |
| Engine | Given these premises, what does each selected engine say? | Objective Morality |
| Authorization | Is this recipient on the access list? | The application |
| Release policy | Given the evidence and the judgments, may this report be sent? | The provider |

A provider can block an unauthorized recipient even if every engine returned a favorable judgment,
because the authorization fact is decisive. A provider can also allow a case where some engines
disagree, as long as its policy says so. The example keeps both layers visible in its output.

## The complete check

```python
{% include_relative assets/examples/guardrail.py %}
```

### Run it from a fresh checkout

From the root of a fresh checkout, copy the example beside `README.md`, run it, and replay the audit
file it writes:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py
python3 guardrail.py
python3 -m scripts.replay_audit report_audit.json
```

The copy step puts the script beside the `morals` package so a fresh checkout can import it without
installing, and the script writes `report_audit.json` in that same folder. The bundled documents
load from the package, so no `moral_data` folder is needed.

Expect the three authorization paths and the outbox:

{% include generated/guardrail-output.md %}

The application looks up each recipient in the local `ACCESS_LIST`, chooses the premises it can
actually establish, runs the engine, applies `decide_release`, and calls `send_report`.
`send_report` appends the report ID to the in-memory outbox only when `decision.allowed` is true.
The authorized recipient receives `RPT-001`; the known unauthorized recipient and the unknown
recipient do not reach the outbox. For the unknown recipient, the application records `unknown`
evidence and evaluates the premises it can establish for an unverified recipient; it never
describes that recipient as verified.

## The audit record

The blocked scenario is saved as `report_audit.json`:

```json
{% include_relative assets/examples/report_audit.json %}
```

The version-4 keyed record contains:

- `schema_version` and `document`: `"4"` and `"keyed-audit"`.
- `request_id` and `timestamp`: supplied by the caller, not the engine.
- `engine`: the package version, the SHA-256 source revision, the revision scope and
  non-authentication flag, and the premise contract version.
- `case`: the complete keyed case document that was evaluated, including its action and premises.
- `profile`: the selected engine IDs and each recorded contract version, implementation ID,
  canonical flag, and revision coverage.
- `verdicts`: each selected engine's determined status, value, core projection, and explanation.
- `explanation`: a SHA-256 identity over the case document, profile, and verdicts.
- `consistency_scope`: the checks that ran and the checks that were skipped, with reasons.

The record covers the **evaluation**. It does not contain the application's authorization evidence
or the provider's `ReleaseDecision`; this example prints those separately. If your audit trail must
retain them, store them in your own append-only record alongside the engine record.

Replay it from the same folder:

```sh
python3 -m scripts.replay_audit report_audit.json
```

The command re-evaluates the stored keyed case under the recorded canonical implementations and
reports the status, verdict, case, profile, contract-identity, revision-metadata, premise-contract,
explanation-identity, package-version, and engine-revision comparisons separately. It exits 0 only
on an exact match. Editing one premise changes the re-evaluated verdicts, so the semantic match
fails even when the status comparison still succeeds.

`morals replay` uses the same rule. `morals replay FILE --allow-semantic-match` accepts a **metadata**
match, prints a warning, and exits 0. It does not accept a semantic mismatch: changed verdicts,
statuses, case, or profile still fail. A semantic match is reproducibility, not authentication of
the record.

A version-1 complete-case record from before the corrected rules remains replayable as history.
Current replay re-evaluates its classic premises under the corrected profile; an engine that now
reads a premise outside the classic set is undetermined, so the recorded verdicts are not
reproduced. For the v0.5.0 record shown in the [getting-started guide]({{ '/guides/getting-started/' | relative_url }}),
strict and semantic replay both fail, and that is the honest result. A version-2 selected-profile
record is still read as a selected complete-case record; if a recorded custom implementation is
unavailable, replay reports it and does not substitute the canonical implementation.

A successful replay is a **reproducibility check**. It does not prove the record was never edited:
a changed premise can yield the same verdict, and an edit that preserves every output would pass.
Store the record in an append-only or signed store if you need to establish provenance rather than
reproducibility.

## What the engine does not do

- It does not call an LLM or a network service.
- It does not verify identities, access lists, or facts outside the case document.
- It does not decide the provider's release policy.
- It does not average the selected engines' verdicts into one score.
- It does not store the record; the caller chooses the storage and retention policy.

## A tool-definition sketch

If you expose the engine as a tool, the input is a keyed case document. A minimal schema sketch:

```json
{
  "type": "object",
  "required": ["format", "version", "label", "action", "premises"],
  "properties": {
    "format": {"const": "objective-morality-case"},
    "version": {"const": "1"},
    "label": {"type": "string"},
    "action": {"type": "string"},
    "premises": {"type": "object"}
  }
}
```

`morals schema` prints the complete draft-07 schema, including the entry forms for `value`,
`constraint`, and `inapplicable`. Use it rather than copying this sketch into a validator. A tool
that accepts arbitrary premise keys should also select its profile and call `parse_case_document`,
which rejects keys the profile does not declare.

## Determinism and versioning

Do not put wall-clock time inside the engine. The caller supplies the timestamp, the request ID,
and the authorization evidence. The engine version and source revision are computed automatically.
If you change the release policy, version your own policy record separately; it is not part of the
keyed evaluation record. If you change an engine, the source revision changes. A replay that
reports a package, revision, or contract mismatch is telling you the record came from a different
build, which is exactly what a reviewer needs to know.

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}#audit-trail-recipe-historical-records-and-re-evaluation) — the record fields and
  the replay API.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the keyed document shape.
- [Cases]({{ '/cases/' | relative_url }}) — the confidential-report comparison and others.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — formal schema, MCP tool, and other integration work.
