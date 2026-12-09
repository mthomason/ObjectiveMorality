---
layout: landing
title: Traditions
description: "One audit per ethical tradition: what the engine encodes, how it relates to the literature, and where our computational interpretation is uncertain, simplified, or unsupported."
permalink: /research/traditions/
untranslated: true
---

# Traditions

Each of the eight engines is a computational reading of an ethical tradition. A computational
reading is not the tradition. This section holds one audit per engine, and each audit keeps
seven things apart on purpose, because collapsing them is how a program quietly becomes a
claim about philosophy.

## The seven-way distinction

For every tradition we separate:

1. **Literature-supported claims.** What the primary text plausibly says, in a form a
   careful reader would not dispute.
2. **Recognized scholarly interpretations.** Positions serious scholars actually hold, even
   where they disagree with each other.
3. **Our computational interpretation.** The specific reading this engine implements.
4. **Engineering assumptions.** Choices made because a program needs a number, a flag, or an
   order — not because the philosophy demands that choice.
5. **Unsupported or insufficiently justified assumptions.** Where we assert something the
   literature does not back and we have not argued for.
6. **Known limitations and counterexamples.** Cases where the engine's answer is defensible
   as software but wrong as philosophy.
7. **Open questions.** What would have to be researched or tested to decide.

A formally correct implementation of the wrong reading is still wrong. Software correctness
and philosophical adequacy are different checks, and this section reports both.

## The engines

| Engine | The question it asks | The hard problems for a computational reading |
| --- | --- | --- |
| [Buddhist](/research/traditions/buddhist/) | Does the action arise from a skillful intention and avoid foreseeable harm? | Which school; intention vs consequence; precepts vs the path |
| [Kantian](/research/traditions/kantian/) | Could everyone act this way without contradiction? | Which universalisation test; what counts as a contradiction; the formula of humanity |
| [Utilitarian](/research/traditions/utilitarian/) | Does the action produce net good consequences? | Measuring utility; whose good counts; the demandingness objection |
| [Aristotelian](/research/traditions/aristotelian/) | Does the action express a stable, flourishing character? | Virtue as a mean; `Virtue`/`Vice` enums as a proxy for character |
| [Contractualist](/research/traditions/contractualist/) | Could reasonable people reject a rule permitting this? | Scanlonian contractualism vs. contractarianism; what "reasonable" encodes |
| [Rossian](/research/traditions/rossian/) | How do the prima facie duties balance? | Prima facie vs. all-things-considered; whether numeric aggregation is Rossian at all |
| [Nietzschean](/research/traditions/nietzschean/) | Does it express strength and life-affirmation, or resentment? | Critique vs. constructive normative procedure; whether a verdict type is even Nietzschean |
| [Ethics of Care](/research/traditions/ethics-of-care/) | Does it attend to concrete needs and sustain relationships? | Relational care vs. heuristic relationship weighting; floating-point ordering |
| [Rawlsian](/research/traditions/rawlsian/) | Would it be just from behind a veil of ignorance? | Institutional justice vs. individual conduct; the difference principle |

## Status

Each audit is being written incrementally and marks its findings **preliminary** or
**established**. See the [research index](/research/) for the overall checkpoint.
