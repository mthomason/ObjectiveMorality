---
layout: landing
title: "Contractualism"
description: "An audit of the Contractualist engine: what it encodes, how it relates to Scanlon (and how it differs from contractarianism), where it simplifies, and its open questions."
permalink: /research/traditions/contractualist/
untranslated: true
---

# Contractualist

The Contractualist engine is named for Scanlon but implements neither Scanlonian
contractualism nor the contractarianism the name often denotes. It is a two-premise trust
classifier: `IMPERMISSIBLE` if `trust_impact.breach` is true or
`cooperative_outcome.societal_trust_change` is negative, `PERMISSIBLE` otherwise
(`morals/philosophy/traditions/contractualist.py:18`).

| Item | What the engine has |
| --- | --- |
| Claimed | "Scanlon-style contractualist engine" (module docstring, line 5) |
| Reads / returns | one boolean + one integer → `PERMISSIBLE` / `IMPERMISSIBLE` |
| Missing | principles, persons, reasons, standing, agreement, advantage |

## 1. Literature-supported claims

Scanlon's canonical formulation: "An act is wrong if its performance under the circumstances
would be disallowed by any set of principles for the general regulation of behaviour that no one
could reasonably reject as a basis for informed, unforced, general agreement" (Scanlon 1998,
p. 153, quoted in SEP, "Contractualism," §1). The book is absent, so quotation and page are
SEP's. **Established:** the test is principle-directed and about justification.

The SEP says "the fact that a principle impacts negatively on me is not sufficient. To know
whether I can reasonably reject the principle, I must also ask how it impacts on others"
(§3.1). **Established:** a one-sided negative signal is not the test.

Scanlon also disowns the bargaining reading: the name is "unfortunate insofar as it suggests
that the basis of morality lies in some actual or hypothetical agreement between the affected
parties, rather than ... in normative facts about the reasons that individuals have to accept or
reject principles" ("Contractualism and Intuitionism," p. 1). **Established:** a rule keyed
to trust and cooperation is closer to what he disowns.

## 2. Recognized scholarly interpretations

The SEP separates **contractualism** (Scanlon: principles no one could reasonably reject,
grounded in equal moral status) from **contractarianism** (Hobbes, Gauthier: mutual advantage).
"Under contractarianism, I seek to maximise my own interests in a bargain with others. Under
contractualism, I seek to pursue my interests in a way that I can justify to others who have
their own interests to pursue" (SEP, §2). **Established:** different grounds and currencies.

Rawls's veil of ignorance is a third device. The SEP's Rawls entry calls it the feature that
"prevents arbitrary facts about citizens from influencing the agreement among their
representatives" (§4.6). Scanlon's paper treats the veil as Rawls's and questions whether it
adequately represents interactive justification (footnote 14). **Established:** the veil is not
Scanlonian.

Rousseau is not a Hobbesian contrast: the SEP places contractualism's roots in Rousseau, not
Hobbes (§2), and the general will "considers only the common interest" (Book II, ch. iii, Cole
trans.). **Established:** Rousseau sits on the contractualist side of the SEP's genealogy.

Scholars dispute aggregation and standing (SEP §§8, 13). **Preliminary:** the engine resolves
both silently with one aggregate integer.

## 3. Our computational interpretation

The rule is three lines (`contractualist.py:18-20`); the `action` argument is unused. It reads
`TrustImpact.breach` (default `False`, `premises.py:318`) and
`CooperativeOutcome.societal_trust_change` (default `0`, `premises.py:296`). The verdict type
has two members (`values.py:279-280`), and `to_core()` maps `PERMISSIBLE` to `GOOD`
(`values.py:284-285`) — the [experiments](/research/experiments/) Finding 7 collapse.

`moral_quality()` speaks of reasonable rejection and adds a third branch, "No clear agreement
among reasonable persons" (`values.py:292-299`). **Established:** that branch is unreachable;
the vocabulary promises three outcomes and the engine returns two.

The runner groups it with Kant as "both deontological" and flags divergence when core values
differ and `abs(societal_trust_change) < 5` (`runner.py:67-74`). **Established:** the check
makes trust magnitude the axis of a Kantian/Scanlonian split. **Preliminary:** neither
tradition supplies that axis.

**Established:** [Experiments](/research/experiments/) Finding 5 (lines 124-138) shows the
shared premise: Rawlsian is `UNJUST` iff `societal_trust_change < 0`; Contractualist adds
`breach`.

## 4. Engineering assumptions

**Established:** the code assumes (1) one boolean and one integer proxy "reasonable rejection";
(2) any negative integer, even `-1`, suffices — no magnitude, no alternative principle; (3)
breach overrides a positive integer (`contractualist.py:18`; experiments lines 131-134); (4) an
empty context is `PERMISSIBLE` (Finding 1, lines 44-56); (5) the action text
is irrelevant. None is derived from Scanlon.

## 5. Unsupported or insufficiently justified assumptions

**Established:** the docstring is internally split. Line 5 says "Scanlon-style"; lines 15-16
say "reasonable persons behind a veil of ignorance would reject the rule permitting it." That
sentence fuses a Scanlonian phrase, a Rawlsian device, and a principle-level test. The code
implements none of them, and the separate Rawlsian engine does not implement the veil either
(Finding 5). **Preliminary:** this is a conflation of two distinct traditions, and neither is
actually implemented.

**Preliminary:** the currency is wrong. `societal_trust_change` is an aggregate; Scanlonian
contractualism is individualist and resists aggregation (SEP §§3.1, 8). The engine cannot say
whose trust changed, whether that person has standing, or what reasons anyone had.

**Preliminary:** the project's own reference asks "How does the action affect cooperation and
social trust?" (`docs/reference.md:256-262`) — a cooperation question, not a justification one,
and not Hobbesian: no self-interest, bargaining, or equilibrium is modelled.

**Established:** the name does no stable work — Scanlon in the module, trust in the reference,
a sign test in the code.

## 6. Known limitations and counterexamples

**Established:** a wrong that breaches no trust is `PERMISSIBLE`; a one-unit drop in aggregate
trust is `IMPERMISSIBLE`; a breach with strongly positive trust elsewhere is still
`IMPERMISSIBLE`; a bystander's trust change can drive the verdict when the wronged person would
not object; two acts with the same trust facts cannot be distinguished; and empty-context
permissibility reads "no adverse premise" as "no objection," the opposite of the test.

**Preliminary:** these are not edge cases. Any question about justification rather than trust
is outside the input type's expressive range.

## 7. Open questions

- What would representing principles, burdens, standing, and alternatives require — and is
  that still an engine?
- Should the engine be renamed for what it computes, and the Scanlonian vocabulary removed from
  `moral_quality()`?
- Which interpretation should it commit to — Scanlonian rejection, Hobbesian advantage, or a
  social-trust heuristic? Each needs different premises.
- Can a per-person objection record replace the aggregate without breaking the public API or
  the verdict fixture?

## Sources inspected and the library gap

| Source | Status |
| --- | --- |
| Scanlon, "Contractualism and Intuitionism" (`books/T.M. Scanlon - Contractualism/…txt`) | Inspected; primary |
| SEP "Contractualism" (rev. 2018) | Inspected; secondary |
| SEP "John Rawls" | Inspected; secondary |
| Rousseau, *The Social Contract* (`books/Rousseau-Social-Contract.txt`) | Inspected; primary |
| Scanlon, *What We Owe to Each Other* (1998) | **Absent**; SEP only |
| Hobbes, *Leviathan*; Gauthier, *Morals by Agreement* | **Absent**; SEP only |

**Established:** the only Scanlon primary text read is a later paper, not the 1998 book.
**Preliminary:** reading the book could refine, but probably not reverse, the finding that the
engine implements neither contractualism nor contractarianism.
