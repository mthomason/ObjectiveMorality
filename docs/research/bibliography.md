---
layout: landing
title: Bibliography
description: "The sources inspected for the Objective Morality research workstream, with precise identifiers, inspection status, verified repository revisions, and the library's known gaps."
permalink: /research/bibliography/
untranslated: true
---

# Bibliography

This is the working bibliography for the research workstream. It records the sources in the
local research library (`~/Projects/OMResearch/`), which is kept separate from this repository
and is **not** shipped with the package.

**Inspected** means the item was opened and read for this work, and any quotation used from it
was checked against an authoritative source where one exists. **Identified for later** means it
is in the library but was not read for this workstream. Edition, translator, and page details are
verified against the authoritative PDF or print source before they are relied on; extracted
`.txt` files and the citations-stripped Rawls Markdown are research aids, not authority.

## Library gaps

The collection is substantial but not complete, and the audits say so where it matters:

- **No PDF or critical edition** of Kant's *Groundwork* or *Critique of Practical Reason*, or of
  Aristotle's *Nicomachean Ethics*. Those audits rely on Project Gutenberg texts; Kant lacks
  Academy pagination and the Aristotle text lacks Bekker numbers.
- **No care-ethics primary text** by Gilligan, Noddings, Held, or Tronto. The Ethics of Care
  audit is SEP-only and is labelled non-comprehensive.
- **No *A Theory of Justice*** (1971), *Political Liberalism*, or *Justice as Fairness: A
  Restatement*. The Rawlsian audit uses the 1958 paper and the SEP.
- **No Scanlon book** (*What We Owe to Each Other*, 1998), **no Hobbes**, and **no Gauthier**.
  The Contractualist audit cannot make the true contractarian contrast from primary texts.
- **No Moore** read (*Principia Ethica* is present but unread); **no Hume** read.
- **No automated-Kantian-Ethics arXiv preprint** (2207.10152); the thesis PDF *is* present and
  was inspected (see below).
- **No ETHICS dataset** locally; the benchmark repository and papers were read, the data was not.

## Primary philosophical literature

| Work | Author | Library representation | Status |
| --- | --- | --- | --- |
| *Nicomachean Ethics* | Aristotle | Gutenberg plain text (Books I, II, VI, VII read; no PDF; translator/edition uncertain) | Inspected |
| *An Introduction to the Principles of Morals and Legislation* | Jeremy Bentham | PDF + `.txt` (World Public Library OCR; no scholarly edition) | Inspected |
| *An Enquiry Concerning the Principles of Morals* | David Hume | `.txt` | Identified for later |
| *A Treatise of Human Nature* | David Hume | `.txt` | Identified for later |
| *Groundwork of the Metaphysics of Morals* | Immanuel Kant | Gutenberg `.txt` (Abbott, #5682; no PDF) | Inspected |
| *Critique of Practical Reason* | Immanuel Kant | Gutenberg `.txt` (Abbott, #5683; no PDF) | Inspected |
| *Utilitarianism* | John Stuart Mill | Gutenberg `.txt` (1879 seventh edition) | Inspected |
| *Principia Ethica* | G. E. Moore | `.txt` | Identified for later |
| *Beyond Good and Evil* | Friedrich Nietzsche | Gutenberg `.txt` (Zimmern) | Inspected |
| *On the Genealogy of Morals* | Friedrich Nietzsche | Gutenberg `.txt` (Kennedy/Samuel) | Inspected |
| *The Social Contract* | Jean-Jacques Rousseau | `.txt` (Cole) | Inspected |
| *The Methods of Ethics* | Henry Sidgwick | Gutenberg `.txt` (1907 seventh edition) | Inspected |
| "Justice as Fairness" (1958) | John Rawls | PDF page images + citations-stripped Markdown (locator only) | Inspected |
| "Contractualism and Intuitionism" | T. M. Scanlon | PDF + extracted text | Inspected |
| *The Right and the Good* | W. D. Ross | PDF (partial scan, pp. 16–47) + Markdown + OCR text (aids only) | Inspected |
| *Moral Uncertainty* (2020) | MacAskill, Bykvist, Ord | PDF + `.txt` | Inspected |

## Research papers and theses

| Paper | Identifier | Library representation | Status |
| --- | --- | --- | --- |
| "Aligning AI With Shared Human Values" | arXiv:2008.02275v6 | PDF + text + HTML + LaTeX | Inspected |
| "Designing Normative Theories… (LogiKEy)" | arXiv:1903.10187v6 | PDF + text + HTML + LaTeX | Inspected |
| "Is ETHICS about ethics?" | arXiv:2410.13009v2 | PDF + text + HTML + LaTeX | Inspected |
| "Implementations in Machine Ethics: A Survey" | arXiv:2001.07573v2 | PDF + text | Inspected |
| "Landscape of Machine Implemented Ethics" | arXiv:2009.00335v1 | PDF + text | Inspected |
| "The HERA Approach to Morally Competent Robots" | IROS 2017 | PDF + text | Inspected |
| "Trends and challenges in machine ethics" | Springer `s43681-025-00971-7` | PDF + text | Inspected (author/year details to re-verify) |
| "The Challenge of Value Alignment" | Gabriel & Ghazavi, 2021 | PDF + text | Identified for later |
| "Artificial Intelligence, Values and Alignment" | Gabriel, 2020 | PDF + text | Identified for later |
| "Toward a Theory of Justice for Artificial Intelligence" | Gabriel, 2021 | PDF + text | Identified for later |
| *Automated Kantian Ethics* (thesis) | Lavanya Singh, Harvard, 2022 | `automatedkantianethics/paper/output/…pdf` | Inspected |

## Reference entries (Stanford Encyclopedia of Philosophy)

Snapshots in `references/` covering: Aristotle's Ethics, Consequentialism, Contractualism,
Deontological Ethics, Virtue Ethics, Feminist Ethics, Kant's Moral Philosophy, Deontic Logic,
Moral Anti-Realism, Moral Epistemology, Moral Particularism and Generalism, Moral Realism,
Nietzsche's Moral and Political Philosophy, John Rawls, Henry Sidgwick, the History of
Utilitarianism, and William David Ross. The relevant entries were read for the audits and the
methodology page; they are secondary sources and are cited as such.

## External repositories (computational prior art)

Each is pinned to the exact commit inspected, and each was read for its prior-art page.
`repositories/repository-revisions.tsv` in the library records the same SHAs.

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

License notes were re-checked at the exact revision. "None found" means no license file was
located, not that reuse is permitted. LogiKEy is ~1.1 GB and was inspected selectively from its
README structure table, not exhaustively.

## Reproduction artifacts

The engine probes that support [Engine experiments](/research/experiments/) are preserved in the
library at `analysis/engine-probes/` (script and transcript). They ran against engine revision
`46bc6bff8bb6427532c223bdb99e1ba927d00a34fc0250a2f48e75ef973e3292`.
