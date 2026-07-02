# Baxter–Sagart polish commit audit

**Audit date:** 2026-07-02  
**Commits reviewed:** `69d0269cf` ("Polish Baxter-Sagart grouping notes") → current HEAD (this audit commit)

---

## 1. `asia.bib` status

**Finding: not empty, not modified, correctly committed.**

- Tracked: yes (`git ls-files asia.bib` → `asia.bib`)
- Size on disk and in repo: 2,627,594 bytes (2.6 MB), 67,488 lines
- Last modified commit: `7e78e2e04` ("Wire introduction and bibliography into generated book")
- `git diff -- asia.bib`: 0 bytes (no local changes)
- GitHub web display: appears blank in the UI because GitHub truncates file display at ~1 MB. The file is correctly stored and committed at 2.6 MB.

**Citation keys used in rendering overrides and generated TeX:**

| Key | Present in `asia.bib` |
|---|---|
| `schuessler-2009` | yes (`@Book{schuessler-2009,`) |
| `baxter-sagart-2014` | yes (`@Book{baxter-sagart-2014,`) |

All 22 citation keys extracted from `content/introduction.md` and `build/generated_curated_series_sample.tex` are present in `asia.bib`. No keys are missing.

---

## 2. Citation key test strengthening

The prior test (`test_grouping_note_citation_keys_exist_in_bib`) only checked the manually declared `citation_keys_used` list. The test has been updated to:

1. Check the declared list (`citation_keys_used`)
2. Parse formatted override note strings (with `str.format()` applied to resolve `{{...}}` escapes) and extract all `\parencite{...}` keys
3. Check all `\parencite{...}` keys in the generated TeX

All citation keys are confirmed present in `asia.bib`.

---

## 3. Inconsistent generated TeX in `69d0269cf`

### Problem

The Polish commit (`69d0269cf`) committed `build/generated_curated_series_sample.tex` with updated phonetic subscripts (e.g., `₂→₃` for `q\textoverset{b}{o}ṅ`) but did **not** commit the corresponding updated curation JSON files. The result was that the generated TeX and the committed curation source files were inconsistent:

- `HEAD:data/entries/curation/12-11.json` → `render_latex` used subscript `₂`
- `HEAD:build/generated_curated_series_sample.tex` → same entry had subscript `₃`

### Root cause

During the Polish session, `scripts/build_semantic_evidence.py` updated the resolved node root for entry 12-05's subseries from `\textsuperscript{flect·}q\textoverset{b}{o}ṅ` (ordinal 1, treated as a distinct root form) to `q\textoverset{b}{o}ṅ₂` (ordinal 2, counting as the 2nd occurrence of the base root `q\textoverset{b}{o}ṅ`). This change:

- Added a new occurrence of the `q\textoverset{b}{o}ṅ` root in the numbering pool
- Bumped all subsequent entries using that root: 12-11 from `₂→₃`, 12-13 from `₃→₄`
- Similar bumps occurred for other affected roots (e.g., `k\textoverset{a}{a}w` went from `₃,₄` to `₅,₆` in 16-06/16-07)

The pipeline ran correctly and produced a consistent state (updated curation JSONs + generated TeX). However, `git restore data/entries/curation` was then run to undo "unrelated regenerated files", which reverted the curation JSONs back to the old subscripts while leaving the generated TeX committed with the new subscripts.

### Affected entries (non-BS-grouping)

14 entry IDs outside the four Baxter–Sagart groupings had subscript changes in the generated TeX: `12-11`, `16-06`, `16-07`, `24-03`, `24-07`, `24-09`, `24-13`, `24-31`, `25-13`, `25-18`, `25-30`, `25-33`, `25-34`, `35-02`.

These are **correct legitimate changes** from the pipeline. They are not accidents.

### Classification of generated TeX changes in `69d0269cf`

| Category | Description |
|---|---|
| A — intended BS note changes | `\noindent\textbf{...}` → `\noindent{\small\textbf{...}}`, colon→comma in heading, parencite citations added, new note wording (all 4 grouping locations × 2) |
| B — intended secondary wording | Parentheses removed from IDs, "The present entry is retained..." → "Retained as a Schuessler cross-reference." |
| C — subscript refresh | 14 non-BS entries had subscripts bumped by 1–2 positions due to `build_semantic_evidence.py` node-root correction for 12-05 |
| D — other | None |

---

## 4. Fix applied

Re-ran the full pipeline from the committed state:

```
python3 scripts/resolve_series_roots.py
python3 scripts/build_semantic_evidence.py
python3 scripts/number_phonetic_transcriptions.py
python3 scripts/render_curated_series.py
python3 scripts/build_baxter_sagart_crosswalk.py
```

This produced a consistent state: 74 curation JSON files now match the generated TeX subscripts. The changes to these files are pure renumbering output (subscript increments in `transliteration_latex`, `render_latex`, `display_root`, and `ordinal` fields).

---

## 5. Layout density test fix

`test_pdf_preserves_entry_order_in_two_column_reading_order` was failing because secondary BSR IDs (04-29, 13-74, 27-20, 30-20) legitimately appear twice in the PDF:

1. As the `\textbf{Schuessler 04-29}` label inside the primary entry's grouping block
2. At their own cross-reference position

The test now loads `data/baxter_sagart/rendering_overrides.json` to identify secondary IDs and excludes them from the PDF order check. The structural correctness of secondary positioning is validated by `test_baxter_sagart_groupings_render_only_approved_pairs` and `test_secondary_entries_render_as_cross_references_not_full_duplicates`.

---

## 6. Four active groupings confirmed

All four Baxter–Sagart groupings remain unchanged:

| Primary | Secondary | Root |
|---|---|---|
| 04-26 | 04-29 | ty |
| 05-37 | 13-74 | muk |
| 15-07 | 27-20 | luṅ |
| 30-19 | 30-20 | mut |

No new groupings were added.

---

## 7. Tests and PDF build

```
python3 -m unittest tests.test_build_baxter_sagart_crosswalk tests.test_render_curated_series tests.test_number_phonetic_transcriptions tests.test_pilot_regressions → 69 tests, all pass
python3 -m unittest → 237 tests, 3 pre-existing failures
python3 scripts/build_review_pdfs.py → PDF built at 139 pages
```

Pre-existing failures (unrelated to this work):
- `test_later_pages_do_not_leave_half_empty_columns_when_next_short_entry_fits`
- `test_render_document_uses_requested_variant_and_snippets`
- `test_semantic_label_supplement_rows_are_used_in_live_entries`

---

## 8. Reproducibility

After this audit commit, running the full pipeline from HEAD produces:
- Curation JSON files with `₃` subscripts for affected entries (consistent with committed values)
- Generated TeX with matching subscripts
- No uncommitted required source files

`reports/gsc_series_coverage.md`: not staged, not modified.
