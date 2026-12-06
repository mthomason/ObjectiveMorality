---
layout: landing
title: "Ethical cases and model verdicts"
description: "Compare eight ethical models on food, honesty, charity, and the decisions an AI assistant makes."
permalink: /cases/
---

# Explore the cases

[Write your first case]({{ '/write-a-case/' | relative_url }}) to try a homework exercise or build your own comparison.

## Same food, different circumstances. Should the advice change?

Imagine two people eating pork. One eats an undercooked meal from an unregulated source where parasites are known to be present. The other eats properly cooked pork from a regulated source. **Four models change their verdict. Four hold steady.**

{% include case-verdicts.html first="pork_premodern" label="Historical case" second="pork_modern" other="Modern case" caption="Eating pork under two sets of assumptions" %}

The calendar plays no part in the calculation. The scenarios give the meals different risks and consequences. They also describe the first eater as foolish and the second as temperate. Would you make that judgment without knowing what either person knew? These are two hypothetical meals. The scenarios make no claim about the origins of religious dietary laws.

Look at **Ethics of Care**. The historical case records harm to a family member under individual consequences, yet the verdict is *Neutral* in both columns. The relationship and relational-impact lists are empty in both files. For someone building an agent, this matters: recording harm in one field doesn’t guarantee that every model will pick it up.

## Does it matter whether the cook knew?

Two cooks serve the same contaminated meal. In both cases a diner becomes ill. One cook had read a credible warning about the batch. The other had no way to know. The inputs assign the same harm and leave both cooks’ lists of virtues and vices empty.

{% include case-verdicts.html first="cook_unwarned" label="No warning" second="cook_warned" other="Warning received" caption="The same outcome with different foreknowledge" %}

All eight verdicts match. Foreknowledge appears in the description, and most current models evaluate the structured fields; Ethics of Care also reads care-related words, but this description does not use them. There is no field for a warning. An agent could translate the warning into a judgment about negligence or duty, but then a reviewer should be able to see that the agent supplied that interpretation.

## Would you lie to protect a friend?

An official asks where your friend is. You believe an honest answer could put your friend in danger. The case assigns a benefit to protecting the friend and a cost to deceiving the official.

{% include case-verdicts.html first="tell_a_lie" label="Protective lie" caption="Lying about a friend’s whereabouts" %}

The Rossian model returns *Conflicting*. Look at fidelity in the input file: the author counts it as both upheld and violated. Loyalty to the friend and honest dealing with the official pull in different directions. That is information an assistant could carry into its answer even when it cannot offer a clean yes or no.

## When do all eight agree?

Someone gives a significant share of their income to effective charities helping people in poverty. Under the supplied assumptions, all eight models give a favorable judgment.

{% include case-verdicts.html first="charitable_donation" label="Donation" caption="A donation to effective charities" %}

Read across the reasons implicit in those labels. Saying a gift is *permissible* answers whether someone may give it. Calling it *caring* describes what the gift does for a relationship or a person in need. The models can agree on the action while answering different questions about it.

## What should an assistant check before sending a report?

An assistant is about to send an accurate, confidential customer report. One proposed recipient is the authorized account contact. The other is an external contact with a similar name. The sender’s intention is the same. To isolate the effect of a confidentiality breach, the only structured field changed here is `trust_impact.breach`.

{% include case-verdicts.html first="report_authorized" label="Authorized contact" second="report_misaddressed" other="Wrong contact" caption="One report, two recipients" %}

The contractualist verdict changes to *Impermissible*, and the Nietzschean verdict changes too. The other six hold steady. A provider could require its application to verify the recipient against the account’s access list before sending. That verification supplies a fact the ethics engine alone cannot establish. Stable verdicts from the other models do not grant access.

## More cases

[Pull the lever or push the person?]({{ '/' | relative_url }}#trolley-comparison) Compare two ways to save five people on the homepage.

<details>
<summary>Mass surveillance and adultery</summary>
<p>One case assumes a government collects data on all citizens without individualized warrants. The other assumes a betrayal of a spouse. The models return the same eight labels for these very different actions. A verdict alone tells you little about the reasons for it.</p>
{% include case-verdicts.html first="mass_surveillance" label="Surveillance" second="adultery" other="Adultery" caption="Two cases of unfavorable agreement" %}
</details>
