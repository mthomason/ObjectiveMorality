---
layout: landing
title: Bibliography
description: "The sources inspected for the Objective Morality research workstream, with precise identifiers, repository revisions, and a note on which items have been verified against authoritative editions."
permalink: /research/bibliography/
untranslated: true
---

# Bibliography

This is the working bibliography for the research workstream. It records the sources in the
local research library (`~/Projects/OMResearch/`), which is kept separate from this
repository and is **not** shipped with the package.

Two statuses matter throughout:

- **Inspected** — the item was actually opened and read for this work. Where a quotation,
  definition, or citation from it is used, it was checked against the authoritative source
  (not an extracted copy).
- **Identified for later** — the item is in the library but has not yet been read for this
  workstream.

Bibliographic details such as edition, translator, and page numbers are **verified against
the authoritative PDF or print source** before they are relied on. Extracted `.txt` files
and a Markdown copy of Rawls with citations removed are research aids, not authoritative
texts, and are never cited on their own.

## Primary philosophical literature

| Work | Author | Library representation | Status |
| --- | --- | --- | --- |
| *Nicomachean Ethics* | Aristotle | `books/Aristotle-Nicomachean-Ethics.txt` (text only; edition to verify) | Identified for later |
| *An Introduction to the Principles of Morals and Legislation* | Jeremy Bentham | `books/…Principles of Morals and Legislation.pdf` + `.txt` | Identified for later |
| *An Enquiry Concerning the Principles of Morals* | David Hume | `books/Hume-Enquiry-Principles-of-Morals.txt` | Identified for later |
| *A Treatise of Human Nature* | David Hume | `books/Hume-Treatise-of-Human-Nature.txt` | Identified for later |
| *Groundwork of the Metaphysics of Morals* | Immanuel Kant | `books/Kant-Groundwork.txt` (edition/translator to verify) | Identified for later |
| *Critique of Practical Reason* | Immanuel Kant | `books/Kant-Critique-of-Practical-Reason.txt` | Identified for later |
| *Utilitarianism* | John Stuart Mill | `books/Mill-Utilitarianism.txt` | Identified for later |
| *Principia Ethica* | G. E. Moore | `books/Moore-Principia-Ethica.txt` | Identified for later |
| *Beyond Good and Evil* | Friedrich Nietzsche | `books/Nietzsche-Beyond-Good-and-Evil.txt` | Identified for later |
| *On the Genealogy of Morals* | Friedrich Nietzsche | `books/Nietzsche-Genealogy-of-Morals.txt` | Identified for later |
| *The Social Contract* | Jean-Jacques Rousseau | `books/Rousseau-Social-Contract.txt` | Identified for later |
| *The Methods of Ethics* | Henry Sidgwick | `books/Sidgwick-Methods-of-Ethics.txt` | Identified for later |
| "Justice as Fairness" (1958) | John Rawls | `books/John Rawls - Justice As Fairness/` (PDF + citations-stripped Markdown) | Identified for later |
| "Contractualism and Intuitionism" | T. M. Scanlon | `books/T.M. Scanlon - Contractualism/` (PDF + extracted text) | Identified for later |
| *The Right and the Good* | W. D. Ross | `books/William David Ross - The Right and The Good/` (PDF + Markdown + text; Clarendon Press edition noted in the Markdown) | Identified for later |
| *Moral Uncertainty* (2020) | William MacAskill, Krister Bykvist, Toby Ord | `books/MacAskill-Bykvist-Ord-2020-Moral-Uncertainty.pdf` + `.txt` | Identified for later |

## Research papers

| Paper | Identifier | Library representation | Status |
| --- | --- | --- | --- |
| "Aligning AI With Shared Human Values" (Hendrycks et al., ICLR 2021) | arXiv:2008.02275v6 | PDF + text + HTML + LaTeX source | Identified for later |
| "Designing Normative Theories for Ethical and Legal Reasoning: LogiKEy…" | arXiv:1903.10187v6 | PDF + text + HTML + LaTeX source | Identified for later |
| "Is ETHICS about ethics? Evaluating the ETHICS benchmark" | arXiv:2410.13009v2 | PDF + text + HTML + LaTeX source | Identified for later |
| "Implementations in Machine Ethics: A Survey" | arXiv:2001.07573v2 | PDF + text | Identified for later |
| "Landscape of Machine Implemented Ethics" | arXiv:2009.00335v1 | PDF + text | Identified for later |
| "The HERA Approach to Morally Competent Robots" (Lindner, Bentzen, Nebel) | IROS 2017 (filename) | PDF + text | Identified for later |
| "The Challenge of Value Alignment" (Gabriel & Ghazavi, 2021) | filename | PDF + text | Identified for later |
| "Artificial Intelligence, Values and Alignment" (Gabriel, 2020) | filename | PDF + text | Identified for later |
| "Toward a Theory of Justice for Artificial Intelligence" (Gabriel, 2021) | filename | PDF + text | Identified for later |
| "Trends and challenges in machine ethics" (AI and Ethics, 2025) | Springer `s43681-025-00971-7` | PDF + text | Identified for later |

## Reference entries (Stanford Encyclopedia of Philosophy)

Snapshots in `references/` covering: Aristotle's Ethics, Consequentialism, Contractualism,
Deontological Ethics, Virtue Ethics, Feminist Ethics, Kant's Moral Philosophy, Deontic
Logic, Moral Anti-Realism, Moral Epistemology, Moral Particularism and Generalism, Moral
Realism, Nietzsche's Moral and Political Philosophy, John Rawls, Henry Sidgwick, the History
of Utilitarianism, and William David Ross. Each is an HTML snapshot; the live SEP URLs and
access dates are to be recorded as they are used.

## External repositories (computational prior art)

Each is pinned to the exact commit inspected. The `repositories/repository-revisions.tsv`
file in the library records the same SHAs.

| Project | Remote | Inspected SHA | License (at inspected revision) |
| --- | --- | --- | --- |
| HERA (Python) | github.com/existenzquantor/ethics | `4ab7ea9ac688d6880d6f45726aaa430f8792a8b4` | MIT-style + bundled CUDD attribution |
| hera2 (Prolog) | github.com/existenzquantor/hera2 | `93e486ad3812e5065c825c16ba2ae58156990c56` | none found |
| causality | github.com/existenzquantor/causality | `6f81fd6d674097f372771e22b9b57ba30c56fcf3` | none found |
| LogiKEy | github.com/cbenzmueller/LogiKEy | `34f2369cc779d0b35b363a40459286ddd2749013` | none found (top level) |
| automatedkantianethics | github.com/lsingh123/automatedkantianethics | `ea6936cd1599476e0985d14dcd0ec7f82d2a61a5` | none found |
| ETHICS | github.com/hendrycks/ethics | `fa022dbc62dc6736c2f3780ced6412cae97efb90` | MIT (Hendrycks 2020) |
| deliberatio | github.com/milanjuza/deliberatio | `a172dbee6e3ddb31ca3915f00f1e99b81eb1f736` | none found |
| switchyard | github.com/3243dwon/switchyard | `cf73a1368314c8c697b99eb35d0fa3476326aed8` | MIT (3243dwon 2026) |

License notes are provisional and must be re-verified at the exact revision before any reuse
is contemplated; "none found" means no license file was located, not that reuse is
permitted.
