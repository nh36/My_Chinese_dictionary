# Baxter–Sagart rendering visual audit

Repair commit: `Repair Baxter-Sagart polish regressions` (see git log)  
Prior baseline: `ceafa4fd00d4991d25c3c9e74f00b71b680487c9`

PDFs inspected:

- `build/generated_curated_series_sample.pdf`
- `build/generated_integrated_dictionary.pdf`

Commands run:

- `python3 scripts/render_curated_series.py`
- `python3 -m unittest tests.test_build_baxter_sagart_crosswalk tests.test_render_curated_series tests.test_number_phonetic_transcriptions tests.test_pilot_regressions tests.test_baxter_sagart_second_batch_research`
- `python3 scripts/build_review_pdfs.py`
- `pdftotext`-based snippet extraction for all six active grouping locations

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
- Root-changing, overlap, and split cases remain inactive

## Current Baxter–Sagart note macro

All six primary grouping notes now use the dedicated `\baxtersagartnote{...}` macro:

```latex
\newcommand{\baxtersagartnote}[1]{%
  \par\smallskip
  \begingroup
  \footnotesize\raggedright
  \emergencystretch=2em
  \noindent\textit{Baxter--Sagart grouping.} #1\par
  \endgroup
  \smallskip
}
```

This replaces the previous raw `\noindent{\small\textit{Baxter--Sagart grouping.} ...}` form.
Improvements from the macro:

- `\raggedright` removes the over-tight full-justification in narrow columns.
- `\footnotesize` is the same size as before but now consistently applied.
- `\emergencystretch=2em` prevents overfull boxes when the note cannot break cleanly.
- Vertical padding (`\par\smallskip` before, `\smallskip` after) separates the note from entry content.

The macro is confirmed present exactly six times in the generated TeX (once per active primary grouping,
not counting the definition itself).

## Summary judgement

**Acceptable as-is for the current six rendered cases.**

The note typography is now ragged-right and no longer over-justified in narrow columns. The 13-71 area
(the original screenshot problem case) shows the note wrapping naturally without intruding into 13-72.

## Case-by-case audit

### 04-26 + 04-29

- Curated PDF location: ~p. 30.
- Primary note: ragged-right, readable; mentions later-added phonetic (source-specific).
- Secondary 04-29: compact cross-reference `\paragraph{\textbf{04-29.}}`.
- No `\textoversetlarge`, no root line in secondary.

### 05-37 + 13-74

- Curated PDF location: ~pp. 36–37 (primary); secondary appears later.
- Primary note: neutral wording, mentions K.1062.
- Secondary 13-74: compact cross-reference.

### 15-07 + 27-20

- Curated PDF location: ~p. 67 (primary); secondary later.
- Primary note: neutral wording, mentions K.1009.
- Secondary 27-20: compact cross-reference.

### 30-19 + 30-20

- Curated PDF location: ~p. 112.
- Primary note: neutral wording, mentions K.503. The oracle-bone claim was removed (not yet print-verified).
- Secondary 30-20: compact cross-reference; no large 勿, no mut₆, no body list.

### 23-12 + 25-13

- Curated PDF location: ~p. 89.
- Primary note: source-specific, mentions distinct graphs/rimes and GSR 167.
- Secondary 25-13: compact cross-reference.

### 13-71 + 16-36 + 36-24 (the screenshot problem area)

- Curated PDF location: primary ~p. 62; secondaries at their Schuessler locations.
- **Visual inspection result**: The `\baxtersagartnote` macro produces a ragged-right note that
  wraps naturally. The note does not collide with 13-72; 13-72 appears well after the note ends.
  The vertical `\smallskip` before 13-72 provides adequate separation.
- Primary note: source-specific, mentions K.1154 cross-references.
- Secondary 16-36 and 36-24: compact cross-references at their respective locations.
- `sam₂` / `sam₃` display remains clear.

## Typography confirmation

- No public note says "all headed X" or "both headed X": ✓
- No secondary cross-reference uses `\textoversetlarge`: ✓
- No secondary cross-reference shows large head graph: ✓
- No secondary cross-reference shows root line: ✓
- No secondary cross-reference shows itemized body: ✓
- `\baxtersagartnote{` present exactly 6 times: ✓
- Raw `\noindent{\small\textit{Baxter--Sagart grouping.}` absent: ✓
- Footnote marker spacing (`\footnote{~`): ✓

## Recommended changes before any further expansion

1. Keep the current six active groupings fixed.
2. Any future grouping must pass the same dedupe + compact cross-reference + note typography path.
3. No expansion until the source-audit flagged cases (05-37, 15-07, 30-19 in particular) are
   print-verified and upgraded from `needs-source-audit`.

## Do not expand until

1. The six-case guardrails remain locked (no new groupings, no root changes, no global subscript renumbering).
2. Source-audit cases reach `source-verified` or `source-verified-but-bs-page-missing`.
