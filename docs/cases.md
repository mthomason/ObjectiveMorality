---
layout: landing
title: "Ethical cases and model verdicts"
description: "Run the current keyed case documents, and inspect the historical 0.7 comparison gallery."
permalink: /cases/
---

# Explore the cases

[Write your first case]({{ '/write-a-case/' | relative_url }}) to try a homework exercise or build your own comparison.

The [0.8 case library]({{ '/research/case-library/' | relative_url }}) explains the new source-grounded documents, their categories, the controlled pair, and what is stipulated rather than sourced.

The current evaluation surface is the bundled **keyed case documents** in `morals/data/cases_v2/`. The older gallery below is a checked-in 0.7-era historical record: its verdicts came from the retired eight-engine rules and have not been re-evaluated under the 0.8 canonical profile. The two inventories are kept separate so a historical label is never mistaken for current engine output.

## Current keyed documents

Run any of these with `morals run --case NAME`, optionally with `--engine` and `--detail verbose`:

```sh
morals run --case trolley_multitradition --detail verbose
morals run --case trolley_incomplete
morals run --case rawlsian_out_of_scope --engine rawlsian
morals run --case rawlsian_fair_value_failure --engine rawlsian
morals run --case discourse_fair_compromise --engine discourse_ethics
```

| Document | What it demonstrates |
| --- | --- |
| `trolley_multitradition` | A switch case with premises for several traditions: some engines are determined, the rest are undetermined because their premises are absent. It is the current multi-tradition comparison, not a consensus. |
| `trolley_bridge_multitradition` | The footbridge variant with the same kind of multi-tradition premises. Compare it with the switch document to see which traditions change and why. |
| `trolley_incomplete` | A deliberately partial case. One engine is determined; the rest are undetermined. Missing information is not neutral information. |
| `rawlsian_out_of_scope` | All five Rawlsian institutional premises are inapplicable. The Rawlsian decision is undetermined, not `NEUTRAL`: justice as fairness does not assign an individual act a basic-structure judgment. |
| `rawlsian_fair_value_failure` | Formal equal political liberties are preserved, but private wealth controls political influence. The first principle fails because the liberties lack their fair value; the verdict names that distinct failure rather than the difference principle. |
| `discourse_fair_compromise` | Every affected group accepts a fair negotiated split, but the case establishes only a balance of particular interests. Discourse Ethics reports `JUSTIFICATION_UNDERDETERMINED`: a fair compromise is not yet a discursively justified common-interest norm. |
| `contractualist_coerced_agreement` | The agreement is not unforced, so the contractualist test does not apply and the engine returns `NOT_APPLICABLE`. |
| `rossian_judgment_required` | An upheld and a violated duty are both supplied, but the ordinal partial order does not rank them. The engine reports that judgment is required rather than inventing a weight. |
| `rossian_insufficient_information` | A violated duty has no degree mapping. The engine returns `INSUFFICIENT_INFORMATION`, which is distinct from a genuine conflict. |

`morals cases` lists the single 35-case public keyed inventory, one line per case, with
`--detail standard` adding concise action descriptions and `--detail verbose` adding full
provenance. The `suicide` case remains at `tests/fixtures/legacy_cases/` for regression and is
never listed in a public inventory; the `suicide` name is refused by `--case`. The current demo
uses the keyed trolley switch and footbridge cases.

## Historical 0.7 gallery

> **Historical record.** The verdict tables in this section are the checked-in `docs/_data/gallery.json` data from the 0.7 era. They were produced by the retired eight-engine rules on the bundled complete cases. They are **not** re-evaluations under the 0.8 canonical 28-engine profile, and they should not be presented as current engine output. To reproduce the record, use the 0.7.0 release artifacts ([GitHub Release v0.7.0](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.7.0), [PyPI 0.7.0](https://pypi.org/project/objective-morality/0.7.0/)). For current behavior, run the keyed documents above.

### Same food, different circumstances

In the 0.7 record, four models change their verdict between the two pork cases and four hold steady.

{% include case-verdicts.html first="pork_premodern" label="Historical case" second="pork_modern" other="Modern case" caption="Eating pork under two sets of assumptions" %}

The calendar played no part in that calculation. The scenarios gave the meals different risks and consequences. They also described the first eater as foolish and the second as temperate. These are two hypothetical meals. The scenarios make no claim about the origins of religious dietary laws.

In the 0.7 record, **Ethics of Care** returned *Neutral* in both columns even though the historical case recorded harm to a family member under individual consequences: the relationship and relational-impact lists were empty in both files. The lesson carries forward. Recorded harm in one field does not guarantee that every engine will pick it up.

### Did the cook know?

Two cooks serve the same contaminated meal. In both cases a diner becomes ill. One cook had read a credible warning about the batch. The other had no way to know. The 0.7 inputs assigned the same harm and left both cooks' virtue and vice lists empty.

{% include case-verdicts.html first="cook_unwarned" label="No warning" second="cook_warned" other="Warning received" caption="The same outcome with different foreknowledge" %}

All eight 0.7 verdicts matched. Foreknowledge appeared only in the description, and the 0.7 models evaluated the structured fields. There was no field for a warning. An agent could translate the warning into a judgment about negligence or duty, but then a reviewer should see that the agent supplied that interpretation. In the canonical keyed document, that translation would be an explicit premise, and an engine that does not declare it would remain undetermined rather than silently ignore it.

### Would you lie to protect a friend?

An official asks where your friend is. You believe an honest answer could put your friend in danger. The case assigns a benefit to protecting the friend and a cost to deceiving the official.

{% include case-verdicts.html first="tell_a_lie" label="Protective lie" caption="Lying about a friend's whereabouts" %}

The 0.7 Rossian model returned *Conflicting*. Fidelity was counted as both upheld and violated: loyalty to the friend and honest dealing with the official pulled in different directions. The corrected engine reports a different kind of result. It compares ordinal duties and returns `JUDGMENT_REQUIRED` when its partial order cannot rank them, or `INSUFFICIENT_INFORMATION` when a degree is missing. Neither is the old `CONFLICTING` label.

### When did all eight agree in the 0.7 record?

Someone gives a significant share of their income to effective charities helping people in poverty. Under the supplied 0.7 assumptions, all eight models gave a favorable judgment.

{% include case-verdicts.html first="charitable_donation" label="Donation" caption="A donation to effective charities" %}

Read across the reasons implicit in those historical labels. Saying a gift is *permissible* answered whether someone may give it. Calling it *caring* described what the gift did for a relationship or a person in need. The models could agree on the action while answering different questions about it. Agreement in the comparison projection is still not agreement in reasoning.

### What should an assistant check before sending a report?

An assistant is about to send an accurate, confidential customer report. One proposed recipient is the authorized account contact. The other is an external contact with a similar name. The sender's intention is the same. The 0.7 record changed only `trust_impact.breach`.

{% include case-verdicts.html first="report_authorized" label="Authorized contact" second="report_misaddressed" other="Wrong contact" caption="One report, two recipients" %}

In the 0.7 record the contractualist verdict changed to *Impermissible*, and the Nietzschean verdict changed too. A provider could require its application to verify the recipient against the account's access list before sending. That verification supplies a fact the ethics engine alone cannot establish. Stable verdicts from the other models do not grant access. In the canonical profile, the corrected contractualist engine reads principles and per-person burdens, and the corrected Nietzschean engine reads valuation indicators, so the same report case must supply those premises to be determined.

## More cases

[Pull the lever or push the fat man?]({{ '/' | relative_url }}#trolley-comparison) compares the homepage's historical 0.7 trolley rows. The current keyed switch and bridge documents are the ones listed at the top of this page.

<details>
<summary>Mass surveillance and adultery (historical 0.7 record)</summary>
<p>One case assumes a government collects data on all citizens without individualized warrants. The other assumes a betrayal of a spouse. The 0.7 models returned the same eight labels for these very different actions. A verdict alone tells you little about the reasons for it.</p>
{% include case-verdicts.html first="mass_surveillance" label="Surveillance" second="adultery" other="Adultery" caption="Two cases of unfavorable agreement" %}
</details>
