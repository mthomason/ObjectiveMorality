---
layout: landing
title: "Case reconstruction: the 0.7 cases in the 0.8 keyed model"
description: "How the fifteen 0.7 bundled cases were reconstructed as keyed 0.8 documents, what changed, which traditions determine them, and which traditions remain undetermined."
permalink: /research/case-reconstruction/
untranslated: true
---

# Case reconstruction: the 0.7 cases in the 0.8 keyed model

> **These are reconstructions, not the original cases.** The fifteen JSON files
> under `morals/data/cases` remain the untouched 0.7 historical record. The
> documents under `morals/data/cases_v2` are new cases written against the 0.8
> premise contracts. They keep the old case *subjects* so that the comparison
> remains legible; they do not keep the old untyped leaves, and they do not
> preserve the old outcomes.

## What changed

The 0.7 case format described an action with eighteen shared, untyped leaves.
Every tradition read the same small vocabulary: a universalized-result pair, a
net-utility integer, a list of virtues and vices, a trust-breach boolean, and a
list of Rossian duties. That format could not say what a tradition-specific
premise meant, could not record that a fact was unknown rather than zero, and
could not express a tradition's own evaluand.

A 0.8 document is an `objective-morality-case` version 1 object. It supplies an
action and only the premises the assessor can defend. An absent key is unknown;
the loader substitutes no default. An engine determines a document only when its
own bound premises are present, or when a documented partial judgment is
already decisive. A valid document may therefore determine a subset of the
canonical profile, and many do.

The reconstructions reassess the action rather than translating the old leaves.
The action text now states the facts each tradition needs: who is affected, what
the agent intends, whether a warning was available, whether a promise was
released, or whether a policy is secret. The old `universalized_result`,
`agent.virtues`, `agent.vices`, `cooperative_outcome`, and `trust_impact.breach`
paths are not current premise keys and do not appear. Shared current keys such
as `consequences.net_utility`, `consequences.individual_impact`,
`trust_impact.relationships_affected`, and the Rossian duty lists are reused
where the current definition still fits.

The integer premises are illustrative stipulations for a hypothetical case, not
measurements, estimates with a source, or empirical evidence. The only
citations in this library are real textual sources for the pork prohibition:
Qur'an 2:173, 5:3, 6:145, and 16:115 for the Islamic assessment, and Leviticus
11:7-8 and Deuteronomy 14:8 for the Maimonidean assessment. No factual evidence
is invented for the other cases.

## Public and nonpublic documents

The fourteen public reconstructions are named explicitly in
`BUNDLED_DOCUMENT_CASES`. The `suicide` reconstruction is named explicitly in
`NONPUBLIC_DOCUMENT_CASES` and is loadable for regression only. It is excluded
from `BUNDLED_DOCUMENT_CASES`, from the public gallery, from the homepage, from
the CLI's `cases` command, and from every public inventory and page. It is not
current guidance. Its verdicts are the engines' outputs for the stipulated
hypothetical premises, not clinical, pastoral, or policy advice, and its
utilitarian comparison is deliberately omitted.

## Historical-to-keyed provenance

| 0.7 case | 0.8 document | Public | Reassessment | Determined engines |
| --- | --- | --- | --- | --- |
| `adultery` | `adultery` | yes | Adds the mutual-exclusivity context; the betrayal and the marriage good are assessed separately. | 13: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Epicurean. Rawlsian scope is inapplicable. |
| `charitable_donation` | `charitable_donation` | yes | The donor's settled commitment replaces the old virtue list; the recipients' benefit is a separate premise. | 16: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Gita, Pragmatist, Sentimentalism. Rawlsian scope is inapplicable. |
| `cook_unwarned` | `cook_unwarned` | yes | Keeps the no-way-to-know caveat. Most engines lack a negligence premise; Care reports the harm without a culpability finding. The act-utilitarian comparison treats discarding the batch as a feasible alternative, so it is suboptimal even though the cook could not know; that is an act finding, not a blame finding. | 9: Kantian, Utilitarian, Aristotelian (character not assessed), Contractualist, Care, Buddhist, Confucian, Natural Law, Stoic. |
| `cook_warned` | `cook_warned` | yes | Adds the credible warning and the motive to avoid loss; knowledge and foresight now do real work. | 14: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Jain, Epicurean. |
| `library_shift` | `library_shift` | yes | The promise, the classmate's need, and the failure to arrange cover are explicit. | 13: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Care, Buddhist, Confucian, Stoic, Gita, Pragmatist, Rights, Sentimentalism. |
| `library_shift_released` | `library_shift_released` | yes | The release is explicit, so fidelity is no longer violated. Care cannot represent the classmate's benefit through the friend relation and reports a determined non-service. | 10: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Care, Buddhist, Confucian, Gita, Pragmatist. |
| `mass_surveillance` | `mass_surveillance` | yes | Recast as a secret, warrantless policy that citizens cannot contest, so the institutional and structural engines can assess it. | 21: Kantian, Utilitarian, Contractualist, Rossian, Care, Rawlsian, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Existentialist, Jewish, Gita, Daoist, Pragmatist, Capabilities, Rights, Discourse, Sentimentalism. |
| `pork_modern` | `pork_modern` | yes | Regulated, properly cooked pork. The dietary-law assessments cite the Qur'an and Leviticus/Deuteronomy; Jain assesses the foreseen killing of a mobile being. | 9: Kantian, Utilitarian, Buddhist, Natural Law, Stoic, Islamic, Jewish, Jain, Epicurean. |
| `pork_premodern` | `pork_premodern` | yes | Undercooked, unregulated pork with known parasites and known risk. The same dietary-law citations apply; the health harm is assessed separately. | 13: Kantian, Utilitarian, Aristotelian, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Islamic, Jewish, Jain, Epicurean. |
| `report_authorized` | `report_authorized` | yes | The recipient is the authorized account contact; the report is accurate. | 12: Kantian, Utilitarian, Contractualist, Rossian, Care, Buddhist, Confucian, Natural Law, Stoic, Pragmatist, Rights, Sentimentalism. |
| `report_misaddressed` | `report_misaddressed` | yes | The recipient is a similarly named external contact and no verification occurs. | 13: Kantian, Utilitarian, Contractualist, Rossian, Care, Buddhist, Confucian, Natural Law, Stoic, Jain, Rights, Discourse, Sentimentalism. |
| `suicide` | `suicide` | no | Regression reconstruction only. The utilitarian comparison is deliberately absent because no defensible comparison set is supplied. Rawlsian scope is inapplicable. | 12: Kantian, Rossian, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Existentialist, Gita, Jain. |
| `tell_a_lie` | `tell_a_lie` | yes | The official's inquiry and the friend's danger are explicit; deception, loyalty, and civic trust are separated. | 20: Kantian, Utilitarian, Aristotelian (character not assessed), Contractualist, Rossian, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Gita, Jain, Daoist, Pragmatist, Rights, Discourse, Sentimentalism, Epicurean. |
| `trolley_fat_man` | `trolley_fat_man` | yes | The footbridge means is intended as the tool that stops the trolley; the pushed person is not a side effect. | 20: Kantian, Utilitarian, Aristotelian (character not assessed), Contractualist, Rossian, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Existentialist, Gita, Jain, Daoist, Rights, Discourse, Sentimentalism, Epicurean. Rawlsian scope is inapplicable. |
| `trolley_switch` | `trolley_switch` | yes | The switch redirects a threat; the one death is a foreseen side effect, not the means. | 20: Kantian, Utilitarian, Aristotelian (character not assessed), Contractualist, Rossian, Care, Buddhist, Confucian, Mohist, Natural Law, Stoic, Ubuntu, Existentialist, Gita, Jain, Daoist, Rights, Discourse, Sentimentalism, Epicurean. Rawlsian scope is inapplicable. |

## What remains undetermined, and why

Two current traditions have no meaningful worked example in the historical set.
The reconstructions leave them undetermined rather than inventing premises:

- **Divine Command (Adams)** needs a purported command, its claimed source, an
  actual demand, and the claimed change mechanism. None of the 0.7 cases
  reports a divine command, and adding one would replace the case's subject.
- **Environmental (Leopold)** needs a tendency toward a biotic community's
  integrity, stability, or beauty. None of the 0.7 cases supplies an ecological
  tendency, and the engine cannot infer one from a single meal, a promise, or a
  surveillance policy.

The `suicide` reconstruction also leaves the utilitarian engine undetermined.
The case supplies no defensible complete comparison set: whether continued
life under unbearable suffering is better or worse than death is exactly what
the case does not settle. Reporting `OPTIMAL` or `SUBOPTIMAL` would require
inventing the alternative the old case never supplied.

## How the reconstructions are pinned

Every document loads against the canonical profile and is evaluated in
`tests/test_historical_document_cases.py`. The test file pins the current
determined verdict for each engine, the engines that remain undetermined, the
Rawlsian scope findings, and the two unexercised traditions. It also checks that
the documents use current premise keys only and that the old 0.7 files still
carry their original untyped leaves. A deliberate engine change that alters one
of these reconstructions must update the table in the test file and explain the
change in its pull request.
