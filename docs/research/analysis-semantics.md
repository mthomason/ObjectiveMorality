---
layout: landing
title: Analysis semantics
description: "How to read a sufficiency report without confusing a verdict with a gloss, a declared premise with a proven one, or a finite scan with a symbolic proof."
permalink: /research/analysis-semantics/
untranslated: true
---

# Analysis semantics

A sufficiency report contains several kinds of evidence. They are deliberately kept
separate, because collapsing them would make the report sound stronger than it is. This page
defines the vocabulary the API, the CLI, and the versioned document use. It is about the
implemented rules and the recorded evidence, not about philosophical truth.

## Verdict versus implemented-rule gloss

A **verdict** is the value returned by an engine's `evaluate_case` for one complete
assignment, such as `IMPERMISSIBLE` or `UNJUST`. A finite scan records the verdicts it
actually witnessed; a symbolic proof records the verdict on every path it proved.

A **gloss** is the existing fixed `moral_quality()` text for that verdict, together with its
`GOOD`/`BAD`/`NEUTRAL` core mapping. It describes the implemented rule in the tradition's
vocabulary. It is not independent evidence that the tradition's broader philosophical claim is
true, and it is not a second verdict.

A verdict can be undetermined, conditional, or absent. None of those is a neutral verdict.
`NEUTRAL` is a real verdict member when an engine defines one; an unknown result is not.

## Declared premise versus proven relevance

A **declared premise** is a leaf the engine contract says the rule may read. The contract
inventory is not a proof that every declared leaf is necessary, and it is not a proof that a
declared leaf can change the verdict.

A **relevant leaf** has an admissible witness pair: two completions that agree on every other
leaf, differ at this leaf, and produce two distinct successful verdicts. Relevance is reported
as `RELEVANT`, `IRRELEVANT_PROVEN`, or `UNKNOWN`. `IRRELEVANT_PROVEN` is exact only for the
declared finite domain that was exhaustively examined. Leaf-level relevance is axis-parallel:
when evaluation failures disconnect the successful completions, every leaf can be proven
irrelevant while the classifier still has more than one successful verdict.

## Established constraint versus compatible completion

An **established constraint reason** is a sub-constraint of the supplied assessment, obtained
by removing whole supplied leaf constraints while preserving sufficiency. Its literals use the
assessment's own value-sets. It does not invent an exact value that the caller did not supply.

A **compatible completion** is a point cube inside a multi-valued supplied constraint. Its
chosen values are hypothetical completions, not values the assessment establishes. Every such
reason carries the `COMPATIBLE_COMPLETION` establishment and is assessment-scope; it is never
merged into the established family.

A **necessary leaf** is reported only when the reason family is complete. An incomplete family
does not claim necessity or minimum cardinality.

## Finite scan versus symbolic proof

A **finite scan** enumerates every completion of the declared finite domain. An exhaustive scan
is exact for that domain only. Its claim strength is `EXHAUSTIVE_DECLARED_DOMAIN`; an exhausted
scan is `EMPIRICAL`, reports the verdicts it witnessed as a lower bound, and reports no upper
bound. A finite analysis status of `SUPPORTED` means the finite domain was constructed; it is not
evidence that a moral verdict is supported.

A **symbolic proof** runs the real engine under the audited symbolic fragment and proves a
target over the effective domain shown in the proof. Its claim strength is `MATHEMATICAL` when
complete. The fragment, engine revision, analysis revision, manifest version, finite leaves,
and symbolic leaves are recorded. A symbolic claim does not upgrade an unsupported finite
analysis into a finite determination: the finite section stays unsupported, and the symbolic
proof remains a separate sufficient-reason path.

The two scopes are not silently substituted. A finite declaration, an assessment restriction,
and a symbolic claim keep their own domains. A proof over a narrower claim constraint cannot
certify a broader assessment. An exact assessment outside the declared finite domain, or an empty
assessment/declaration intersection, also cannot be certified by a separate symbolic proof: the
requested finite scope is incompatible, not merely unbounded. A finite analysis unsupported only
because the applicable domain is unbounded may be certified by a qualifying complete proof.

## Conditional versus unconditional

**Unconditional determination** means every admissible completion in the examined scope
succeeds and yields one verdict, with no evaluation failures.

**Conditional-on-success determination** means one verdict is determined among successful
completions, but an admissible failure remains possible. It is never presented as
unconditional. An acquisition search status of `determined` describes completion of the
acquisition search, not a moral-verdict determination. In expected-cost acquisition, the same distinction appears as expectation over
successful outcomes (normalized by success mass) versus an unconditional expectation. The
failure probability is reported separately.

**Probability one under a supplied model** is also distinct from unconditional determination
over admissible completions. A prior that assigns zero mass to a failing completion can make
the model probability one while an admissible failure remains; the two fields are both
reported and are never substituted for one another.

## Counterexample versus incomplete or unsupported search

A **counterexample** is a replay-verified assignment that reaches a different verdict from the
requested target. It is a verified refutation for that target over the effective domain.

**INCOMPLETE** means the search or proof stopped at a resource boundary. **UNSUPPORTED** means
the engine or operation is outside the audited fragment or has no audited fragment. **FAILURE**
means the rule raised an evaluation failure rather than returning a verdict. **INCONSISTENT**
means the effective domain has no completion. None of these is a verdict or a proof of the
target. A complete counterexample can lead a bounded target search to try another declared
verdict member; an unsupported or incomplete attempt stops that search rather than being
promoted.

## Selected-profile determination versus consensus

A **selected-profile report** examines a common admissible finite domain and reports a vector
of per-engine verdicts for a jointly successful completion. `DETERMINED` requires one constant
vector; `DETERMINED_CONDITIONAL` allows failures but requires one vector among joint successes;
`NOT_DETERMINED` requires two jointly successful completions with different vectors;
`NO_JOINT_SUCCESS` requires proof that no joint success exists; `INCONSISTENT` means the common
domain is empty; `UNKNOWN` is inconclusive.

The report is not a consensus, average, ranking, weighted score, or aggregate moral verdict.
The provider owns any policy that combines the twenty-eight verdicts. The engine also does not claim a
global profile explanation, all-reachable-vector enumeration, shared-premise acquisition, or a
mixed symbolic/finite joint proof.

## Strict determination gate

The analysis result exposes one authoritative per-engine strict-determination result. It is
`satisfied` only when every selected engine is unconditionally determined by a finite exhaustive
scan or by a qualifying complete symbolic proof. The text and Markdown reports state the result,
and the sufficiency document records it under `strict_determination`; the CLI exit code uses the
same API result rather than re-deriving the qualification rules. It is not selected-profile
determination, a consensus, or an aggregate verdict.

## Failures and budgets

An evaluation **failure** is recorded in a separate failure map, never inside a verdict vector
or as a fake verdict. A scan's witnessed verdicts, an acquisition outcome's verdict counts, and
a symbolic proof's failure kinds remain distinct.

A **budget** counts operations in named pools (`completions`, `evaluations`, `validations`,
`states`, `scans`, `candidates`, `reasons`, `forks`, `profile_evaluations`). It is not a time or
memory guarantee. One analysis call shares one cumulative ledger. If any charge terminates the
ledger, the originating pool and soft/hard kind are recorded, the evidence already obtained is
kept, and later expensive sections are not attempted. A **soft** termination can still produce
an honest partial report; a **hard** termination produces a preserved partial report.

## What the report does not do

- No explanation text is generated by a model.
- No finite bound is invented for an infinite leaf.
- No research preset is selected implicitly.
- No unsupported, incomplete, unknown, or failed result is promoted to a verdict.
- No prior or cost model is inferred. Expected cost requires an explicit model.
- No aggregate moral answer is produced.
- No solver or third-party runtime dependency is used.

The runnable walkthrough is [Analyze a case]({{ '/guides/analyze/' | relative_url }}). The
research page on [premise sufficiency]({{ '/research/premise-sufficiency/' | relative_url }})
records the underlying experiments and limitations.
