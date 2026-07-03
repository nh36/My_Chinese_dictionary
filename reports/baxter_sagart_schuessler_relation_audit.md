# Baxter–Sagart Schuessler relation audit

This report documents the source-relation audit for the six active Baxter–Sagart rendered groupings.

Hardening pass baseline: `97b62a938fa8fd323bda145304e4f88706e09579`
Current pass: `Harden Baxter-Sagart source-relation audit`

## Audit status vocabulary

| Status | Meaning |
|---|---|
| `source-verified` | Both Schuessler and B&S page evidence confirmed and source-specific note in place |
| `source-verified-but-bs-page-missing` | Schuessler source confirmed; B&S page not separately located |
| `needs-source-audit` | Source pages listed but not directly verified from print in this session |
| `render-only-neutral-note` | No source verification attempted; neutral generic note only |

`audited-from-template-evidence` is **not** a valid status and must not appear in any active merge.

## Changes made in this hardening pass

- All six active merges now have source-specific `primary_concluding_note` and `secondary_compact_note`
  fields in `data/baxter_sagart/rendering_overrides.json`. No merge uses the generic fallback prose.
- Audit statuses changed:
  - `04-26`: `audited-from-template-evidence` → `source-verified-but-bs-page-missing`
  - `05-37`: `needs-source-check` → `needs-source-audit`
  - `15-07`: `needs-source-check` → `needs-source-audit`
  - `30-19`: `needs-source-check` → `needs-source-audit`
  - `23-12`: `audited-from-template-evidence` → `needs-source-audit`
  - `13-71`: `audited-from-template-evidence` → `needs-source-audit`
- `per_secondary_relations` added to `13-71` merge to distinguish the 16-36 and 36-24 relations.
- `source_id_forms` added to all merges (notably `15-07` → `15-7` in Schuessler's notation).
- `public_note_status` field added to all merges.
- Relation type corrected: `same-graph-distinct-ob-usage` → `same-gsr-ob-graph-distinction` for 30-19.
- Regression tests added:
  - `test_grouping_notes_contain_source_specific_wording`
  - `test_source_relation_audit_statuses_are_valid`
  - `test_source_verified_requires_located_bs_pages`
  - Expanded `test_grouping_notes_do_not_infer_shared_head_graphs` with specific head-graph phrases.

## Per-pair source-relation audit (one row per primary-secondary relation)

| Primary | Secondary | Sch. ID form | K/GSR no. | Sch. pages | B&S pages | Relation type | Audit status | Note type |
|---|---|---|---|---|---|---|---|---|
| `04-26` | `04-29` | 4-26 / 4-29 | K.961 / K.961-1 | 97–98 | not located | late-added-phonetic | source-verified-but-bs-page-missing | source-specific |
| `05-37` | `13-74` | 5-37 / 13-74 | K.1062 | 113, 184 | not located | additional-item-same-gsr | needs-source-audit | source-specific-unverified |
| `15-07` | `27-20` | 15-7 / 27-20 | K.1009 | 191, 289 | not located | additional-item-same-gsr | needs-source-audit | source-specific-unverified |
| `30-19` | `30-20` | 30-19 / 30-20 | K.503 | 309 | not located | same-gsr-ob-graph-distinction | needs-source-audit | source-specific-unverified |
| `23-12` | `25-13` | 23-12 / 25-13 | K.167 | 247, 267 | 34 | gsr-includes-but-graphs-and-rimes-differ | needs-source-audit | source-specific |
| `13-71` | `16-36` | 13-71 / 16-36 | K.1154 | 203 | 176 | see-reference-to-primary | needs-source-audit | source-specific |
| `13-71` | `36-24` | 13-71 / 36-24 | K.1154 | 352 | 176 | see-reference-to-primary | needs-source-audit | source-specific |

## Case-by-case audit detail

### 04-26 + 04-29 (`source-verified-but-bs-page-missing`)

- **Schuessler ID forms**: 4-26 (K.961), 4-29 (K.961-1)
- **Sch. pages**: 97–98
- **Relation**: Schuessler separates 04-29 (K.961-1) on the grounds that 齒 treats 止 as a later-added
  phonetic element. This is a `late-added-phonetic` split.
- **Public primary note**: source-specific; mentions 齒/止 and K.961-1.
- **Public secondary note**: source-specific; same wording.
- **B&S page**: not separately located. The B&S source locator is `B\&S 2014` without a page number.
- **Action needed**: locate the specific B&S 2014 page to upgrade to `source-verified`.

### 05-37 + 13-74 (`needs-source-audit`)

- **Schuessler ID forms**: 5-37 (K.1062), 13-74 (K.1062)
- **Sch. pages**: 113, 184
- **Relation**: Both entries carry K.1062 but appear in separate rhyme sections; each cross-references
  the other for additional K.1062 items. Relation type: `additional-item-same-gsr`.
- **Public primary note**: source-specific; mentions K.1062 and the cross-reference across rhyme sections.
  Previously was fully generic; this is the main improvement in this pass.
- **Public secondary note**: source-specific; same structure.
- **B&S page**: not separately located.
- **Action needed**: confirm exact wording in Schuessler pp. 113 and 184 from print copy;
  locate B&S 2014 page for this cluster.

### 15-07 + 27-20 (`needs-source-audit`)

- **Schuessler ID forms**: 15-7 (K.1009), 27-20 (K.1009)
  *Note: Schuessler may write this entry as `15-7`, not `15-07`.*
- **Sch. pages**: 191, 289
- **Relation**: Both entries carry K.1009 but appear in separate rhyme sections.
  Relation type: `additional-item-same-gsr`.
- **Public primary note**: source-specific; mentions K.1009 and the rhyme-section split.
  Previously was fully generic; this is the main improvement in this pass.
- **Public secondary note**: source-specific.
- **B&S page**: not separately located.
- **Action needed**: confirm the exact nature of the split (rhyme section vs. graphic variant
  vs. something else) from print; check whether the 蟲/虫 graphic variant note is sourced.

### 30-19 + 30-20 (`needs-source-audit`)

- **Schuessler ID forms**: 30-19 (K.503), 30-20 (K.503)
- **Sch. pages**: 309
- **Relation**: Schuessler separates 30-19 and 30-20 within K.503, noting that the oracle-bone
  graph for the negative imperative differs from the 30-20 graph.
  Relation type: `same-gsr-ob-graph-distinction`.
- **Public primary note**: source-specific; mentions oracle-bone graph distinction and K.503.
  Previously was completely generic; this is the main improvement in this pass.
- **Public secondary note**: source-specific; same oracle-bone wording.
- **B&S page**: not separately located.
- **Action needed**: confirm exact Schuessler wording from p. 309 and locate B&S 2014 page.

### 23-12 + 25-13 (`needs-source-audit`)

- **Schuessler ID forms**: 23-12 (K.167), 25-13 (K.167)
- **Sch. pages**: 247, 267 (with notes at 272, 292)
- **B&S pages**: 34 (located)
- **Relation**: Schuessler places 25-13 separately but notes that GSR 167 encompasses 23-12
  even though the graphic elements and rimes are different and 167 奐 may be only partially
  phonetic. Relation type: `gsr-includes-but-graphs-and-rimes-differ`.
- **Public primary note**: source-specific; mentions distinct graphs/rimes and GSR 167.
- **B&S page**: 34 is recorded but not yet personally confirmed from the print copy.
- **Action needed**: confirm wording from Schuessler pp. 247, 267, 272, 292 and B&S 2014 p. 34.

### 13-71 + 16-36 + 36-24 (`needs-source-audit`)

This merge has **two distinct secondary relations** documented in `per_secondary_relations`.

**16-36 sub-relation** (`see-reference-to-primary`):
- **Sch. pages**: 203
- Schuessler 16-36 cross-references the K.1154 material at 13-71.
- Exact wording requires direct print verification.

**36-24 sub-relation** (`see-reference-to-primary`):
- **Sch. pages**: 352
- Schuessler 36-24 cross-references the K.1154 material at 13-71.
- The relation may involve the same graph writing a synonym or a parallel phonetic usage.
- Exact wording and whether the relation type should differ from 16-36 require direct print verification.

- **B&S pages**: 176 (located). Not yet personally confirmed from print.
- **Public primary note**: source-specific; mentions K.1154 and both secondaries.
- **Public secondary notes**: per-secondary template, both cross-reference to 13-71 / K.1154.
- **Action needed**: confirm whether 16-36 and 36-24 have genuinely different relation types;
  upgrade `36-24` sub-relation if a synonym distinction is confirmed from p. 352.

## Status summary

| Primary | Secondary | Audit status | B&S page located | Print-verified |
|---|---|---|---|---|
| `04-26` | `04-29` | `source-verified-but-bs-page-missing` | ✗ | partial |
| `05-37` | `13-74` | `needs-source-audit` | ✗ | ✗ |
| `15-07` | `27-20` | `needs-source-audit` | ✗ | ✗ |
| `30-19` | `30-20` | `needs-source-audit` | ✗ | ✗ |
| `23-12` | `25-13` | `needs-source-audit` | ✓ (p. 34) | ✗ |
| `13-71` | `16-36` | `needs-source-audit` | ✓ (p. 176) | ✗ |
| `13-71` | `36-24` | `needs-source-audit` | ✓ (p. 176) | ✗ |

Constraint: no merge may reach `source-verified` while `bs_source_pages` is `"not separately located"`.
`audited-from-template-evidence` is banned; enforced by `test_source_relation_audit_statuses_are_valid`.

## Confirmed invariants

- Active rendered groupings: exactly six.
- No new groupings activated.
- No roots changed. No global subscript numbering changed.
- No `main.tex` edits. No hand-edits to generated TeX.
- All secondary cross-reference entries use `\paragraph{\textbf{ID.}}` (compact heading).
- Public notes do not contain "all headed", "both headed", or the six forbidden head-graph phrases
  (headed 止, 冒, 蟲, 勿, 奐, 髟). Enforced by `test_grouping_notes_do_not_infer_shared_head_graphs`.
