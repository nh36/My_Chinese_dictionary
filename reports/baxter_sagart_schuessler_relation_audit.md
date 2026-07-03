# Baxter–Sagart Schuessler relation audit

Repair commit: `Repair Baxter-Sagart polish regressions` (see git log)  
Previous passes: `ea6ea426f` (Harden), `ceafa4fd0` (Polish — repaired here)

## Audit status vocabulary

| Status | Meaning |
|---|---|
| `source-verified` | Both Schuessler and B&S page evidence confirmed; source-specific note in place |
| `source-verified-but-bs-page-missing` | Schuessler source confirmed; B&S page not separately located |
| `needs-source-audit` | Source pages listed but not directly verified from print |
| `render-only-neutral-note` | No source verification; neutral generic note only |

`audited-from-template-evidence` is **not** a valid status. Enforced by `test_source_relation_audit_statuses_are_valid`.

## Public note policy

- `source-specific`: note makes specific, source-grounded historical claims. Evidence must be traceable.
- `neutral`: note mentions only stable facts (K/GSR numbers, source locators, cross-reference IDs).
  Must not assert unverified mechanisms (rhyme-section splits, oracle-bone graph distinctions, etc.).
- `source-specific-unverified`: **banned**. Either verify and upgrade, or downgrade to `neutral`.

## Per-pair source-relation audit (one row per primary-secondary relation)

| Primary | Secondary | Sch. ID form | K/GSR no. | Sch. pages | B&S pages | Relation type | Audit status | Note type |
|---|---|---|---|---|---|---|---|---|
| `04-26` | `04-29` | 4-26 / 4-29 | K.961 / K.961-1 | 97–98 | not located | late-added-phonetic | source-verified-but-bs-page-missing | source-specific |
| `05-37` | `13-74` | 5-37 / 13-74 | K.1062 | 113, 184 | not located | additional-item-same-gsr | needs-source-audit | neutral |
| `15-07` | `27-20` | 15-7 / 27-20 | K.1009 | 191, 289 | not located | additional-item-same-gsr | needs-source-audit | neutral |
| `30-19` | `30-20` | 30-19 / 30-20 | K.503 | 309 | not located | same-gsr-ob-graph-distinction | needs-source-audit | neutral |
| `23-12` | `25-13` | 23-12 / 25-13 | K.167 | 247, 267 | 34 | gsr-includes-but-graphs-and-rimes-differ | needs-source-audit | source-specific |
| `13-71` | `16-36` | 13-71 / 16-36 | K.1154 | 203 | 176 | see-reference-to-primary | needs-source-audit | source-specific |
| `13-71` | `36-24` | 13-71 / 36-24 | K.1154 | 352 | 176 | see-reference-to-primary | needs-source-audit | source-specific |

## Current public notes

### 04-26 + 04-29 (`source-verified-but-bs-page-missing`, `source-specific`)

"Schuessler separates 04-29 (K.961-1) on the grounds that 齒 treats 止 as a later-added phonetic
(Sch. 2009: 98). In the Baxter–Sagart grouping followed here, the material is treated together
under 04-26 (B\&S 2014). Schuessler 04-29 is retained as a cross-reference."

Action: locate B&S 2014 page to upgrade to `source-verified`.

### 05-37 + 13-74 (`needs-source-audit`, `neutral`)

"Schuessler lists 05-37 and 13-74 separately within K.1062 (Sch. 2009: 113, 184). In the
Baxter–Sagart grouping followed here, the K.1062 material is treated together under 05-37
(B\&S 2014). Schuessler 13-74 is retained as a cross-reference."

Action: confirm from print whether Schuessler cross-references additional K.1062 items between
pp. 113 and 184. If confirmed, upgrade relation type and status; note may then become source-specific.

### 15-07 + 27-20 (`needs-source-audit`, `neutral`)

"Schuessler lists 15-07 and 27-20 separately within K.1009 (Sch. 2009: 191, 289). In the
Baxter–Sagart grouping followed here, the K.1009 material is treated together under 15-07
(B\&S 2014). Schuessler 27-20 is retained as a cross-reference."

Action: confirm whether this is a rhyme-section split, graphic-variant case (蟲/虫), or
additional-item same-GSR case. The current neutral note avoids committing to any mechanism.

### 30-19 + 30-20 (`needs-source-audit`, `neutral`)

"Schuessler lists 30-19 and 30-20 separately within K.503 (Sch. 2009: 309). In the Baxter–Sagart
grouping followed here, the K.503 material is treated together under 30-19 (B\&S 2014). Schuessler
30-20 is retained as a cross-reference."

Action (highest priority): verify from p. 309 whether Schuessler explicitly notes that the oracle-bone
graph for the negative imperative differs from the 30-20 graph. If confirmed, add this as source-specific
wording and upgrade the relation type to `same-gsr-ob-graph-distinction` (already recorded in data).

### 23-12 + 25-13 (`needs-source-audit`, `source-specific`)

"Schuessler distinguishes 25-13 as a separate series and notes that GSR 167 encompasses 23-12 even
though the graphs and rimes are distinct (Sch. 2009: 272, 292). In the Baxter–Sagart grouping
followed here, the material is treated together under 23-12 (B\&S 2014: 34). Schuessler 25-13 is
retained as a cross-reference."

Action: confirm wording from Schuessler pp. 247, 267, 272, 292 and B&S p. 34 from print.

### 13-71 + 16-36 + 36-24 (`needs-source-audit`, `source-specific`)

"Schuessler keeps 16-36 and 36-24 as separate series but cross-references both to the K.1154
material (Sch. 2009: 207, 228, 377). In the Baxter–Sagart grouping followed here, the material
is treated together under 13-71 (B\&S 2014: 176). Schuessler 16-36 and 36-24 are retained as
cross-references."

Per-secondary distinctions (from `per_secondary_relations` in overrides):
- 16-36: `see-reference-to-primary` (Sch. p. 203). Confirm exact wording from print.
- 36-24: `see-reference-to-primary` (Sch. p. 352). May involve same-graph synonym usage; confirm
  from print whether relation type should be `same-graph-synonym-cross-reference`.

Action: confirm whether 16-36 and 36-24 have genuinely different relation types at their entries.

## Source-audit priority order

1. 30-19 + 30-20 — oracle-bone graph distinction is the most specific claim; restore if confirmed.
2. 05-37 + 13-74 — confirm the cross-referencing mechanism at pp. 113 and 184.
3. 15-07 + 27-20 — confirm whether rhyme-section split, graphic variant, or additional-item.
4. 13-71: 36-24 — confirm if relation type differs from 16-36.
5. 23-12 + 25-13 — cross-check Schuessler pp. 247, 267, B&S p. 34.
6. 04-26 + 04-29 — locate B&S 2014 page number only.

## Status summary

| Primary | Secondary | Audit status | B&S page located | Note type | Print-verified |
|---|---|---|---|---|---|
| `04-26` | `04-29` | `source-verified-but-bs-page-missing` | ✗ | source-specific | partial |
| `05-37` | `13-74` | `needs-source-audit` | ✗ | neutral | ✗ |
| `15-07` | `27-20` | `needs-source-audit` | ✗ | neutral | ✗ |
| `30-19` | `30-20` | `needs-source-audit` | ✗ | neutral | ✗ |
| `23-12` | `25-13` | `needs-source-audit` | ✓ (p. 34) | source-specific | ✗ |
| `13-71` | `16-36` | `needs-source-audit` | ✓ (p. 176) | source-specific | ✗ |
| `13-71` | `36-24` | `needs-source-audit` | ✓ (p. 176) | source-specific | ✗ |

## Confirmed invariants

- Active rendered groupings: exactly six.
- No new groupings activated.
- No roots changed. No global subscript numbering changed.
- No `main.tex` edits. No hand-edits to generated TeX.
- All secondary cross-reference entries use `\paragraph{\textbf{ID.}}` (compact heading).
- Public notes do not contain "all headed", "both headed", or the six forbidden head-graph phrases.
- `audited-from-template-evidence` is banned and enforced by test.
- `source-specific-unverified` is banned and enforced by test.
