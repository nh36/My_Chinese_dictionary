# Baxter--Sagart rendering visual audit

Baseline commit: `eb5c718e3` (`Audit rendered Baxter-Sagart grouping layout`)

PDFs inspected:

- `build/generated_curated_series_sample.pdf`
- `build/generated_integrated_dictionary.pdf`

Commands run:

- `python3 scripts/render_curated_series.py`
- `python3 -m unittest tests.test_build_baxter_sagart_crosswalk tests.test_render_curated_series tests.test_number_phonetic_transcriptions tests.test_pilot_regressions tests.test_baxter_sagart_second_batch_research`
- `python3 scripts/build_review_pdfs.py`
- `pdftotext`-based location/snippet extraction for the six active grouping IDs in both PDFs

Active rendered groupings:

1. `04-26 + 04-29`
2. `05-37 + 13-74`
3. `15-07 + 27-20`
4. `30-19 + 30-20`
5. `23-12 + 25-13`
6. `13-71 + 16-36 + 36-24`

Inactive cases confirmed:

- `16-22 + 16-33` remains inactive
- `16-27 + 19-22` remains inactive
- Root-changing cases remain inactive
- Overlap cases remain inactive
- Split cases remain inactive

## Summary judgement

**Acceptable as-is for the current six rendered cases.**

The redesigned model is materially better than the previous one: primary notes now come after the combined material, duplicate secondary material is suppressed, and secondary entries render as compact Schuessler cross-references instead of full headword-style entries.

## Case-by-case audit

### 04-26 + 04-29

- PDF location:
  - Curated: both IDs at/around p. 30.
  - Integrated: both IDs at p. 18.
- Primary grouping block readability: clear.
- Secondary cross-reference clarity: clear and compact.
- Note length: concise.
- Page-flow disruption: low.
- Secondary reads as cross-reference (not a broken full entry): yes.
- Citations/source locators: present in compact form (`Sch. 2009: 98; B\&S 2014`).
- Overfull/line-break/duplication concerns: no case-specific duplication observed.

### 05-37 + 13-74

- PDF location:
  - Curated: `05-37` around pp. 36-37; `13-74` cross-reference visible later in the same review corpus.
  - Integrated: `05-37` p. 22, `13-74` p. 39.
- Primary grouping block readability: clear.
- Secondary cross-reference clarity: clear.
- Note length: concise.
- Page-flow disruption: low.
- Secondary reads as cross-reference: yes.
- Citations/source locators: compact and legible.
- Overfull/line-break/duplication concerns: none specific.

### 15-07 + 27-20

- PDF location:
  - Curated: `15-07` around p. 67; `27-20` cross-reference appears later in the same review corpus.
  - Integrated: `15-07` p. 42; `27-20` not found in current text extraction.
- Primary grouping block readability: good.
- Secondary cross-reference clarity: good.
- Note length: concise-to-moderate.
- Page-flow disruption: low.
- Secondary reads as cross-reference: yes.
- Citations/source locators: compact and clear.
- Overfull/line-break/duplication concerns: no duplication artifact.

### 30-19 + 30-20

- PDF location:
  - Curated: both entries around p. 112.
  - Integrated: neither ID found in current text extraction.
- Primary grouping block readability: good.
- Secondary cross-reference clarity: good.
- Note length: concise.
- Page-flow disruption: low.
- Secondary reads as cross-reference: yes; no full headword-style `30-20` block.
- Citations/source locators: compact and clear.
- Overfull/line-break/duplication concerns: key screenshot issue resolved; duplicated 30-20 body material is no longer reprinted under 30-19.

### 23-12 + 25-13

- PDF location:
  - Curated: `23-12` around pp. 89-90; `25-13` cross-reference around p. 95.
  - Integrated: `23-12` p. 55; `25-13` not found in current text extraction.
- Primary grouping block readability: good after redesign.
- Secondary cross-reference clarity: good.
- Note length: moderate but acceptable.
- Page-flow disruption: low-to-medium.
- Secondary reads as cross-reference: yes.
- Citations/source locators: compact with locators (`Sch. 2009: 272, 292; B\&S 2014: 34`).
- Overfull/line-break/duplication concerns: no duplication artifacts.
- Special-question judgement:
  - The old heavy secondary imported sub-block is not rendered in this model because the dedupe audit finds no unique visible secondary graphs for `25-13`.
  - The explanatory framing remains cautious and scholarly (classification difference, not hard replacement).

### 13-71 + 16-36 + 36-24

- PDF location:
  - Curated: `13-71` around p. 62; compact secondary cross-references for `16-36` and `36-24` appear at their Schuessler locations.
  - Integrated: `13-71` p. 39, `16-36` p. 45; `36-24` not found in current text extraction.
- Primary grouping block readability: good.
- Secondary cross-reference clarity: both are individually clear.
- Note length: moderate and acceptable.
- Page-flow disruption: low.
- Secondary reads as cross-reference: yes.
- Citations/source locators: compact with locators (`Sch. 2009: 207, 228, 377; B\&S 2014: 176`).
- Overfull/line-break/duplication concerns: no duplicated long secondary-note body.
- Special-question judgement:
  - Primary treatment handles both secondaries cleanly.
  - `sam₂` / `sam₃` remain clear.

## General typography issues

1. Integrated review coverage does not currently expose every one of the six grouped IDs in extracted text, so full visual confirmation is strongest in the curated review PDF.
2. No redesign-level typography blocker remains for these six cases.

## Recommended changes before any further expansion

1. Keep the current six active groupings fixed.
2. Keep dedupe-audit reporting (`reports/baxter_sagart_grouping_dedup_audit.md`) in the validation loop for any future activation proposals.
3. If future groupings contribute genuinely unique secondary material, verify compact sub-block rendering stays readable before broadening scope.

## Do not expand until

1. The six-case guardrails remain locked (no new groupings, no root changes, no global subscript renumbering).
2. Any newly proposed grouping passes the same dedupe + compact cross-reference audit path.
