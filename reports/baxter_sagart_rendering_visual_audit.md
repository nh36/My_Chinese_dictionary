# Baxter--Sagart rendering visual audit

Baseline commit: `f96e5d655` (`Render second Baxter-Sagart grouping batch`)

PDFs inspected:

- `build/generated_curated_series_sample.pdf`
- `build/generated_integrated_dictionary.pdf`

Commands run:

- `git pull`
- `git status --short`
- `git log -8 --oneline`
- `python3 -m unittest tests.test_build_baxter_sagart_crosswalk tests.test_render_curated_series tests.test_number_phonetic_transcriptions tests.test_pilot_regressions tests.test_baxter_sagart_second_batch_research`
- `python3 scripts/build_review_pdfs.py`
- `pdftotext`-based page/snippet extraction for the six audited cases in both PDFs

Active rendered groupings:

1. `04-26 + 04-29`
2. `05-37 + 13-74`
3. `15-07 + 27-20`
4. `30-19 + 30-20`
5. `23-12 + 25-13`
6. `13-71 + 16-36 + 36-24`

Inactive cases confirmed:

- `16-22 + 16-33` remains inactive (`still-research-first`)
- `16-27 + 19-22` remains inactive (`downgrade-to-root-or-metadata-review`)
- Root-changing, overlap, and split cases remain inactive

## Summary judgement

**Needs minor typography polish before more cases.**

The six-case apparatus is readable and scholastically cautious in the curated review PDF, with clear primary-vs-secondary behavior and working citations. The main weaknesses are density/length in the two newly added narratives (especially `23-12 + 25-13`) and repeated long secondary note prose in the multi-secondary `髟` case.

## Case-by-case audit

### 04-26 + 04-29

- PDF location:
  - Curated: primary block around pp. 30-31; secondary cross-reference at p. 31.
  - Integrated: both IDs present at p. 18 (no six-case grouping overlay rendered there).
- Primary grouping block readability: clear; heading and explanatory sentence are legible in two-column flow.
- Secondary cross-reference clarity: clear and correctly concise.
- Note length: acceptable.
- Page-flow disruption: low.
- Secondary looks like cross-reference (not broken entry): yes.
- Citations appear/resolution quality: citations render in-text and resolve.
- Overfull/line-break/duplication concerns: no case-specific duplication artifacts observed.

### 05-37 + 13-74

- PDF location:
  - Curated: primary block across pp. 36-37; secondary cross-reference at p. 63.
  - Integrated: `05-37` at p. 22, `13-74` at p. 39 (no six-case grouping overlay rendered there).
- Primary grouping block readability: clear.
- Secondary cross-reference clarity: clear.
- Note length: short and acceptable.
- Page-flow disruption: low.
- Secondary looks like cross-reference: yes.
- Citations appear/resolution quality: good.
- Overfull/line-break/duplication concerns: none notable in this case.

### 15-07 + 27-20

- PDF location:
  - Curated: primary block at p. 67; secondary cross-reference at p. 104.
  - Integrated: `15-07` at p. 42; `27-20` not found in current integrated PDF text extraction.
- Primary grouping block readability: good.
- Secondary cross-reference clarity: good.
- Note length: moderate; still manageable.
- Page-flow disruption: low-to-medium (normal wrapping only).
- Secondary looks like cross-reference: yes.
- Citations appear/resolution quality: good.
- Overfull/line-break/duplication concerns: no broken punctuation or duplicate-note bug.

### 30-19 + 30-20

- PDF location:
  - Curated: primary and secondary both around p. 112.
  - Integrated: neither ID found in current integrated PDF text extraction.
- Primary grouping block readability: good.
- Secondary cross-reference clarity: good.
- Note length: concise.
- Page-flow disruption: low.
- Secondary looks like cross-reference: yes.
- Citations appear/resolution quality: good.
- Overfull/line-break/duplication concerns: no obvious artifacts.

### 23-12 + 25-13

- PDF location:
  - Curated: primary block around p. 89; secondary cross-reference around p. 95.
  - Integrated: `23-12` at p. 55; `25-13` not found in current integrated PDF text extraction.
- Primary grouping block readability: readable but dense; this is the bulkiest new case.
- Secondary cross-reference clarity: clear and still preserves essential rationale/citations.
- Note length: near upper comfort limit for two-column setting.
- Page-flow disruption: medium; long narrative + imported sub-block increases local visual weight.
- Secondary looks like cross-reference: yes.
- Citations appear/resolution quality: good (`Schuessler 2009` with locators; `Baxter-Sagart 2014` p. 34).
- Overfull/line-break/duplication concerns: no obvious duplicate rendering bug; wraps are heavy but still intelligible.
- Special-question judgement:
  - `25-13` sub-block remains readable under `23-12`.
  - The “graphs and rimes are distinct” sentence reads coherently in context.
  - The presentation reads as a cautious cross-reference, not a forced hard merger.

### 13-71 + 16-36 + 36-24

- PDF location:
  - Curated: primary block around p. 62; secondary cross-references at pp. 72 (`16-36`) and 131 (`36-24`).
  - Integrated: `13-71` at p. 39, `16-36` at p. 45; `36-24` not found in current integrated PDF text extraction.
- Primary grouping block readability: good; multi-secondary heading and two sub-block bullets are clear.
- Secondary cross-reference clarity: both are individually clear.
- Note length: moderate in primary; somewhat long in each secondary.
- Page-flow disruption: low-to-medium.
- Secondary looks like cross-reference: yes.
- Citations appear/resolution quality: good (`Schuessler 2009` locators + `Baxter-Sagart 2014` p. 176).
- Overfull/line-break/duplication concerns: no mechanical duplicate-note bug; prose is intentionally repeated at both secondary entries.
- Special-question judgement:
  - Primary treatment handles both secondaries cleanly.
  - `sam₂` / `sam₃` remain clear in both TeX and PDF output.
  - Secondary note duplication is understandable but stylistically repetitive; a shorter secondary template would improve compactness.

## General typography issues

1. Long prose notes in two-column layout can feel dense, especially for `23-12 + 25-13`.
2. Multi-secondary cases currently reuse near-full narrative at each secondary entry; this is clear but visually repetitive.
3. The integrated review PDF currently does not show the six rendered Baxter-Sagart grouping overlays used in the curated review PDF, limiting cross-PDF consistency checks for this apparatus style.

## Recommended changes before any further expansion

1. Keep the current six active cases unchanged for now.
2. Consider a compact secondary-note template for long or multi-secondary cases (retain citations, shorten repeated prose).
3. Decide whether integrated rendering should display the same six-case apparatus before adding more grouped cases.

## Do not expand until

1. The team confirms whether the current note density is acceptable for reader-facing two-column pages.
2. A decision is made on integrated-PDF behavior (mirror curated grouping apparatus vs keep integrated plain).
3. The six-case guardrails remain locked: no new groupings, no root changes, no global subscript renumbering.
