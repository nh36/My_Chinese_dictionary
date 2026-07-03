# Baxter–Sagart Schuessler relation audit

This report documents the source-relation audit for the six active Baxter–Sagart rendered groupings.

Baseline commit: `3dcf1f57486185293e6e1a67ab8fdf110b3144f6` (`Redesign Baxter-Sagart grouping rendering`)

Pass: finalize cross-reference typography and remove renderer-inferred head-graph claims.

## Changes made in this audit pass

- The generic "all headed X" / "both headed X" phrase has been **removed** from all public notes.
  It was a renderer inference from resolved curation data, not a statement grounded in Schuessler's source.
- The generic "headed X" phrase has been **removed** from secondary compact cross-reference notes.
- Secondary cross-reference entries now use `\paragraph{\textbf{ID.}}` heading (compact) rather
  than `\paragraph{\textoversetlarge{ID}{\textbf{ID.}}}` (headword-style).
- Curated `primary_concluding_note` and `secondary_compact_note` fields have been added to
  `data/baxter_sagart/rendering_overrides.json` for the three cases with confirmed source wording
  (04-26, 23-12, 13-71). The remaining three cases use the generic fallback with compact locators.
- Source-relation metadata fields (`schuessler_relation_type`, `schuessler_source_pages`,
  `bs_source_pages`, `schuessler_relation_summary`, `audit_status`) have been added to all six
  merge entries in `rendering_overrides.json`.
- `ENTRY_MARKER_RE` in `scripts/evaluate_pilot_render.py` has been updated to recognise both
  primary headings (`\textoversetlarge`) and compact secondary headings (`\textbf`), so the
  readiness evaluator correctly identifies secondary cross-reference entries and skips their
  content checks.

## Field naming policy

- **Rendered in dictionary**: `primary_concluding_note`, `secondary_compact_note`
  (inline-citation form; returned as-is without appending a further locator)
- **Evidence/locator source**: `primary_render_note`, `secondary_cross_reference_note`
  (contain `\parencite` templates; used only to extract compact source locators for the generic fallback)
- **Audit/report metadata**: `schuessler_relation_type`, `schuessler_source_pages`,
  `bs_source_pages`, `schuessler_relation_summary`, `audit_status`

## Case-by-case source-relation audit

| Primary | Secondary | Sch. pages | B&S pages | Relation type | Audit status |
| --- | --- | --- | --- | --- | --- |
| `04-26` | `04-29` | 97–98 | n/a | late-added-phonetic | audited-from-template-evidence |
| `05-37` | `13-74` | 113, 184 | n/a | additional-items-same-gsr | needs-source-check |
| `15-07` | `27-20` | 191, 289 | n/a | same-karlgren-number-split-by-rime | needs-source-check |
| `30-19` | `30-20` | 309 | n/a | same-graph-distinct-ob-usage | needs-source-check |
| `23-12` | `25-13` | 247, 267 | 34 | gsr-includes-but-graphs-and-rimes-differ | audited-from-template-evidence |
| `13-71` | `16-36`, `36-24` | 182, 203, 352 | 176 | see-reference | audited-from-template-evidence |

### 04-26 + 04-29

- **Relation type**: `late-added-phonetic`
- **Schuessler source (p. 97–98)**: Schuessler separates 04-29 (K.961-1) from 04-26 (K.961)
  on the grounds that 齒 (chǐ) treats 止 as a later-added phonetic element. The primary
  series K.961 cross-references K.961-1. Baxter–Sagart do not make this distinction.
- **Public primary note**: source-grounded via `primary_concluding_note` in JSON.
- **Public secondary note**: source-grounded via `secondary_compact_note` in JSON.
- **Head-graph claim removed**: previous "all headed 止" was a renderer inference.
- **Curated note status**: audited from existing template evidence; direct page-check recommended.

### 05-37 + 13-74

- **Relation type**: `additional-items-same-gsr`
- **Schuessler source (p. 113, 184)**: Both entries carry K.1062 but appear in separate rhyme
  sections; each entry cross-references the other for additional items.
- **Public primary note**: generic fallback (no source-specific wording confirmed yet).
- **Public secondary note**: generic fallback.
- **Head-graph claim removed**: previous "all headed 冒" was a renderer inference.
- **Curated note status**: `needs-source-check` — page references to be confirmed against print copy.

### 15-07 + 27-20

- **Relation type**: `same-karlgren-number-split-by-rime`
- **Schuessler source (p. 191, 289)**: Both 15-07 and 27-20 carry K.1009; Schuessler separates
  them across rhyme sections. The consolidation may partly reflect script or variant normalization
  between 蟲 and 虫.
- **Public primary note**: generic fallback.
- **Public secondary note**: generic fallback.
- **Head-graph claim removed**: previous "all headed 蟲" was a renderer inference.
- **Curated note status**: `needs-source-check` — page references and exact relation to be confirmed.

### 30-19 + 30-20

- **Relation type**: `same-graph-distinct-ob-usage`
- **Schuessler source (p. 309)**: Schuessler separates 30-19 and 30-20 (both K.503) noting
  that in Oracle Bone inscriptions the graph for the negative imperative word of 30-19 is
  distinct from the 30-20 graph. Baxter–Sagart treat both under the same cluster.
- **Public primary note**: generic fallback (no explicit source claim about OB-graph distinction).
- **Public secondary note**: generic fallback.
- **Head-graph claim removed**: previous "all headed 勿" was a renderer inference and was
  particularly misleading given that Schuessler explicitly distinguishes the OB graph usage.
- **Curated note status**: `needs-source-check` — the OB-graph note should be incorporated
  into `primary_concluding_note` once the exact Schuessler wording is confirmed.

### 23-12 + 25-13

- **Relation type**: `gsr-includes-but-graphs-and-rimes-differ`
- **Schuessler source (p. 247, 267 / notes at 272, 292)**: Schuessler places 25-13 separately
  but notes that GSR 167 encompasses 23-12 even though the graphic elements and rimes are
  different and that 167 奐 may be only partially phonetic.
- **B&S source (p. 34)**: Both series placed in the 0167 cluster.
- **Public primary note**: source-grounded via `primary_concluding_note` in JSON.
- **Public secondary note**: source-grounded via `secondary_compact_note` in JSON.
- **Head-graph claim removed**: previous "all headed 奐" was a renderer inference and was
  particularly problematic given Schuessler's explicit statement that the graphs are distinct.
- **Curated note status**: audited from existing template evidence; direct page-check recommended.

### 13-71 + 16-36 + 36-24

- **Relation type**: `see-reference`
- **Schuessler source (p. 182, 203, 352 / notes at 207, 228, 377)**: Schuessler keeps 16-36
  and 36-24 as separate series but cross-references both to the 13-71 K.1154 material.
- **B&S source (p. 176)**: All three treated under the 1154 cluster.
- **Public primary note**: source-grounded via `primary_concluding_note` in JSON.
- **Public secondary note** (per secondary): source-grounded via `secondary_compact_note` in JSON.
- **Head-graph claim removed**: previous "all headed 髟" was a renderer inference.
- **Curated note status**: audited from existing template evidence; direct page-check recommended.

## Regression test coverage added

The following new regression tests are now enforced:

- `test_grouping_notes_do_not_infer_shared_head_graphs`: asserts neither "all headed" nor "both headed"
  appears anywhere in the generated TeX.
- Updated `test_secondary_entries_render_as_cross_references_not_full_duplicates`: asserts
  `\paragraph{\textbf{ID.}}` is used (not `\textoversetlarge`) and that secondary notes do not
  say "headed X" for any head graph value.
- Updated `test_30_19_primary_does_not_duplicate_30_20_series_block`: asserts compact heading
  for 30-20 and no `\textoversetlarge`.

## Remaining action items

The three cases marked `needs-source-check` should be confirmed against the print copy of
Schuessler 2009 before their notes are elevated to `audited` status:
- 05-37 + 13-74 (p. 113, 184): confirm same-GSR split-by-rhyme mechanism
- 15-07 + 27-20 (p. 191, 289): confirm K.1009 split and script-normalization note
- 30-19 + 30-20 (p. 309): confirm OB-graph distinction and add specific wording to
  `primary_concluding_note` once wording is verified

No new groupings were activated. No roots changed. No global subscript numbering changed.
