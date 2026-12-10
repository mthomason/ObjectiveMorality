---
layout: landing
title: Engine maturity and interpretation scope
description: "What each canonical engine evaluates, which interpretation it implements, how mature its evidence is, and what remains unmodeled."
permalink: /maturity/
untranslated: true
---

# Engine maturity and interpretation scope

All 28 traditions are registered in the canonical profile. Registration is not a
claim that every interpretation has received the same scholarly verification.
This page records the evaluand, declared interpretation, evidential maturity, and
public sources for each engine. The same metadata appears in the
`evaluation-report` JSON and in verbose reports.

Maturity labels:

- **defensible** — the rule is source-grounded, its limitations are stated, and
  an independent reviewer found no central defect that undermines the declared
  reading.
- **defensible-with-limitations** — the implementation is usable, but a
  significant interpretive, evidential, or modeling limitation remains.
- **preview** — the implementation is an honest first attempt whose central
  rule, literature base, or internal distinctions still need correction before
  it should be presented as a settled account of the tradition.

These labels are internal, AI-assisted review judgments under human
maintenance. They are not external academic peer review.

<!-- BEGIN GENERATED: maturity -->
{% include generated/maturity-inventory.md %}
<!-- END GENERATED: maturity -->

## Reading the table

A public source is a locatable work, edition, or article. It is not a claim that
the engine reproduces the source's own vocabulary or that the source endorses
this computational rule. The philosophical rule is our interpretation; the
sources support the interpretation's premises and distinctions. Case-specific
factual evidence is recorded on the case, not in this table.

An engine marked **preview** may still return useful verdicts. Its output should
be read with the limitations in its research page and the report's explanation
and sources. An inapplicable or insufficient-information result is not a neutral
verdict, and a determinate verdict is not proof that the interpretation is true.
