# Baxter--Sagart second-batch research memo

Baseline commit: `6b2fc9784` (`Prepare second Baxter-Sagart grouping shortlist`).

The original research pass did **not** activate new rendering overrides. At that point, active rendered groupings were:

1. `04-26 + 04-29`
2. `05-37 + 13-74`
3. `15-07 + 27-20`
4. `30-19 + 30-20`

## Rendering activation update (2026-07-03)

Using the recommendations in this memo, the rendering layer now activates:

- `draft-bs-gsr-0167` (`23-12 + 25-13`)
- `draft-bs-gsr-1154` (`13-71 + 16-36 + 36-24`)

So the active rendered grouping count is now **6** in total, while:

- `draft-bs-gsr-1149` remains `still-research-first`
- `draft-bs-gsr-0013` remains `downgrade-to-root-or-metadata-review`

## Decision summary (research-first cases only)

| case_id | primary | secondary | heads | current roots | secondary root metadata complete | final recommendation | Schuessler locator | Baxter--Sagart locator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `draft-bs-gsr-0167` | `23-12` | `25-13` | `奐` / `奐` | `qon` / `qon` | yes | `ready-for-rendering-review` | Schuessler 2009 PDF pp. 272, 292 (`23-12 = K. 167`; `25-13 = K. 167`) | Reconstructions in GSR order p. 34 (`0167b`); Wikiversity B&S list (`25-13/0167a..f`, `23-12/0167g..i`) |
| `draft-bs-gsr-1149` | `16-22` | `16-33` | `少` / `小` | `sew` / `sew` | yes | `still-research-first` | Schuessler 2009 PDF pp. 225, 227 (`16-22 = K. 1149e`; `16-33 = K. 1149`) | Reconstructions in GSR order pp. 175-176 (`1149a`, `1149e`, `1149g-o`, `1149z`); Wikiversity B&S list (`16-22/1149e`, `16-33/1149...`) |
| `draft-bs-gsr-1154` | `13-71` | `16-36`, `36-24` | `髟` / `髟` / `髟` | `sam` / `sam` / `sam` | yes | `ready-for-rendering-review` | Schuessler 2009 PDF pp. 207, 228, 377 (`13-71 = K. 1154`; `16-36 = K. 1154`; `36-24 = K. 1154`) | Reconstructions in GSR order p. 176 (`1154a`); Wikiversity B&S list (`13-71/1154a`, `36-24/1154a`) |
| `draft-bs-gsr-0013` | `16-27` | `19-22` | `擾` / `𧴪` | `miw` / *(missing)* | no (`19-22` root missing) | `downgrade-to-root-or-metadata-review` | Schuessler 2009 PDF pp. 197, 226, 248 (`16-27 = K. 1152`; `19-22 = K. 13`) | Reconstructions in GSR order p. 6 (`13`, `0013b`) and p. 176 (`1152b`); Wikiversity B&S list (`16-27/1152a,b`, `19-22/0013a,b`) |

## Case dossier: `draft-bs-gsr-0167` (`23-12 + 25-13`)

- case ID: `draft-bs-gsr-0167`
- primary GSC ID: `23-12`
- secondary GSC ID(s): `25-13`
- head graph(s): `奐` / `奐`
- current roots: `23-12=qon`, `25-13=qon`
- current root/subscript status: no root change; `subscript_numbering_impact_estimate=0`; secondary root metadata complete.
- B&S group number and locator: `0167`; Reconstructions in GSR order p. 34 (`0167b` 渙).
- Schuessler locator: p. 272 (`23-12 = K. 167`) and p. 292 (`25-13 = K. 167`).
- Baxter--Sagart locator:
  - Reconstructions in GSR order p. 34 (`0167b` row).
  - B&S Wikiversity list: `25-13/0167a..f` and `23-12/0167g..i`.
  - Baxter & Sagart 2014 English/Chinese books were searched for `0167` and case head graphs; no direct prose argument for this merger was located.
- Karlgren/GSR locator: K.167 in both Schuessler entries.
- Nathan/Wikiversity/Wikibooks evidence:
  - Nathan-provided Wikiversity crosswalk pages were used.
  - Wikiversity B&S page keeps both series inside one `0167` cluster.
- other online/palaeographic references checked:
  - Wiktionary (`奐`): background etymology discussion; no explicit Schuessler/B&S grouping claim.
  - ZDIC (`渙`, `換`, `煥`, `寏`): each page cross-links `奐` in graph-family/variant material (`supports merger` at graphic-family level).
  - zi.tools API (`奐`): decomposition and variant graph metadata (`background only`).
  - Xiaoxuetang query endpoint: HTTP 401 from this environment (`inaccessible`).
- source-by-source classification:
  - Schuessler pp. 272/292: `supports separation` (explicitly says graphs/rimes are distinct).
  - Reconstructions p. 34 (`0167` row): `supports merger` (single B&S/GSR base cluster).
  - Wikiversity B&S list: `supports merger` (same `0167` grouping across both IDs).
  - Wikiversity CGSR/GSR + Wikibooks GSR lists: `background only` (index-like membership lists).
  - ZDIC/Wiktionary/zi.tools: `background only` to `supports merger` (graphic-family context, no direct merger policy).
- graphic/palaeographic argument: the two Schuessler series sit in one 奐-family cluster in B&S list data; Schuessler still records graphic/rime separation, so the merge remains provisional and apparatus-only.
- phonological argument: both entries currently resolve to root `qon`; no root reassignment or renumbering is required for provisional rendering.
- why Schuessler separates the series: explicit in consulted text: “graphs and rimes are distinct.”
- why Baxter--Sagart group them: recoverable at table/list level (`0167` cluster), not by a dedicated prose argument in the checked B&S book passages.
- draft public note:
  - `Schuessler distinguishes 25-13 as a separate series and states that GSR 167 includes 23-12 even though the graphs and rimes are distinct \parencite[272, 292]{schuessler-2009}. In the Baxter--Sagart grouping followed here, the 25-13 series is provisionally treated under 23-12, with both series represented in the 0167 cluster \parencite[34]{baxter-sagart-2014}. Retained as a Schuessler cross-reference.`
- risk level: low-to-medium
- final recommendation: `ready-for-rendering-review`
- open questions:
  - Keep wording explicit that Schuessler’s own rationale is separation by graph/rime.
  - Keep this as a cross-reference merge only; do not alter roots.

## Case dossier: `draft-bs-gsr-1149` (`16-22 + 16-33`)

- case ID: `draft-bs-gsr-1149`
- primary GSC ID: `16-22`
- secondary GSC ID(s): `16-33`
- head graph(s): `少` / `小`
- current roots: `16-22=sew`, `16-33=sew`
- current root/subscript status: no root change; `subscript_numbering_impact_estimate=0`; secondary root metadata complete.
- B&S group number and locator: `1149`; Reconstructions in GSR order pp. 175-176 (`1149a`, `1149e`, `1149g-o`, `1149z`).
- Schuessler locator:
  - p. 225 (`16-22 = K. 1149e`) with note that the element is semantic, not phonetic.
  - p. 227 (`16-33 = K. 1149`) with note that some words could reflect OC `*-au`, and cross-reference to `16-22/1149e`.
- Baxter--Sagart locator:
  - Reconstructions in GSR order pp. 175-176 for the 1149 rows.
  - Wikiversity B&S list: `16-22/1149e` and extensive `16-33/1149...` membership.
  - Baxter & Sagart 2014 English/Chinese books were searched for `1149`; hits were chapter example numbers, not a dedicated argument about the `16-22`/`16-33` Schuessler split.
- Karlgren/GSR locator: K.1149 and K.1149e in Schuessler entries.
- Nathan/Wikiversity/Wikibooks evidence:
  - Nathan-provided Wikiversity crosswalk pages confirm both IDs are represented in B&S 1149 listings.
- other online/palaeographic references checked:
  - Wiktionary (`少`, `小`): notes `少` as phonetic borrowing from `小`; `小` treated as pictographic base (`supports relation`, not a direct merger rule).
  - ZDIC (`少`, `小`): `少` analyzed as from `小` plus stroke (`supports relation`; does not resolve series policy).
  - zi.tools API (`少`, `小`): origin/decomposition metadata with `少` linked to `小` (`background/supportive`).
  - Xiaoxuetang query endpoint: HTTP 401 (`inaccessible`).
- source-by-source classification:
  - Schuessler pp. 225/227: `supports separation` (explicit semantic-vs-phonetic caution at `16-22`).
  - Reconstructions pp. 175-176 + Wikiversity B&S list: `supports merger` at B&S cluster level.
  - Wiktionary/ZDIC/zi.tools: `supports relation` (graphic/derivational), but not a decisive historical series argument.
  - Wikiversity CGSR/GSR + Wikibooks GSR lists: `background only`.
- graphic/palaeographic argument: `少` and `小` are historically related forms, but Schuessler’s note for `16-22` explicitly warns that the relevant element is semantic rather than phonetic.
- phonological argument: both series share `1149` MC clusters in B&S table data and currently converge on root `sew` in curation.
- why Schuessler separates the series: recoverable in part (`16-22` note treats the element as semantic, not phonetic).
- why Baxter--Sagart group them: recoverable at table/list clustering level (`1149`), without a located prose discussion specific to this Schuessler split.
- draft public note:
  - `Schuessler distinguishes 16-33 and notes for 16-22 that the relevant element is semantic rather than phonetic \parencite[225, 227]{schuessler-2009}. In the Baxter--Sagart grouping followed here, the 16-33 series is provisionally treated under 16-22 within the 1149 cluster \parencite[175-176]{baxter-sagart-2014}. Retained as a Schuessler cross-reference.`
- risk level: medium
- final recommendation: `still-research-first`
- open questions:
  - Before rendering review, confirm whether the semantic-vs-phonetic warning for `16-22` should force note-only treatment instead of merger-style cross-reference.

## Case dossier: `draft-bs-gsr-1154` (`13-71 + 16-36 + 36-24`)

- case ID: `draft-bs-gsr-1154`
- primary GSC ID: `13-71`
- secondary GSC ID(s): `16-36`, `36-24`
- head graph(s): `髟` / `髟` / `髟`
- current roots: `13-71=sam`, `16-36=sam`, `36-24=sam`
- current root/subscript status: no root change; `subscript_numbering_impact_estimate=0`; secondary root metadata complete.
- B&S group number and locator: `1154`; Reconstructions in GSR order p. 176 (`1154a` 髟).
- Schuessler locator:
  - p. 207 (`13-71 = K. 1154, 1106`).
  - p. 228 (`16-36 = K. 1154`, “see 13-71”).
  - p. 377 (`36-24 = K. 1154`) with note that the graph also writes a synonym linked to `13-71/1154`.
- Baxter--Sagart locator:
  - Reconstructions in GSR order p. 176 (`1154a`).
  - Wikiversity B&S list shows `13-71/1154a` and `36-24/1154a`.
  - Baxter & Sagart 2014 English/Chinese books were searched for `1154`; hits were chapter example numbers, not a dedicated prose discussion of this Schuessler split.
- Karlgren/GSR locator: K.1154 in all three Schuessler entries.
- Nathan/Wikiversity/Wikibooks evidence:
  - Nathan-provided Wikiversity links confirm shared `1154a` membership in B&S list context.
- other online/palaeographic references checked:
  - Wiktionary (`髟`): “person with long hair” etymology (`background/supportive`).
  - ZDIC (`髟`): historical dictionary material (`background/supportive`).
  - zi.tools API (`髟`): decomposition/variant metadata (`background only`).
  - Xiaoxuetang query endpoint: HTTP 401 (`inaccessible`).
- source-by-source classification:
  - Schuessler pp. 207/228/377: `supports merger` (explicit cross-reference and synonym linkage through K.1154).
  - Reconstructions p. 176 + Wikiversity B&S list: `supports merger` (single 1154 cluster).
  - Wiktionary/ZDIC/zi.tools: `background/supportive`.
  - Wikiversity CGSR/GSR + Wikibooks GSR lists: `background only`.
- graphic/palaeographic argument: all members are within the same `髟` graph family and are explicitly cross-linked in Schuessler.
- phonological argument: identical root `sam` across all three entries; no root migration pressure.
- why Schuessler separates the series: Schuessler’s reason for separating these entries is not explicit in the consulted material.
- why Baxter--Sagart group them: clear in table/list clustering (`1154a`), without located prose discussion specific to this split.
- draft public note:
  - `Schuessler keeps 16-36 and 36-24 as separate series but cross-references them to the 13-71 K.1154 material \parencite[207, 228, 377]{schuessler-2009}. In the Baxter--Sagart grouping followed here, the 16-36 and 36-24 series are provisionally treated under 13-71 within the 1154 cluster \parencite[176]{baxter-sagart-2014}. Retained as Schuessler cross-references.`
- risk level: low
- final recommendation: `ready-for-rendering-review`
- open questions:
  - Keep wording concise so this reads as a grouping note rather than a full argument block.

## Case dossier: `draft-bs-gsr-0013` (`16-27 + 19-22`)

- case ID: `draft-bs-gsr-0013`
- primary GSC ID: `16-27`
- secondary GSC ID(s): `19-22`
- head graph(s): `擾` / `𧴪`
- current roots: `16-27=miw`, `19-22` root missing in curation metadata
- current root/subscript status: no root change was applied; `subscript_numbering_impact_estimate=0` only under current metadata assumptions; secondary root metadata is incomplete.
- B&S group number and locator:
  - `16-27` side: `1152` (Reconstructions p. 176, row `1152b` 獶).
  - `19-22` side: `0013` (Reconstructions p. 6, rows `13` 鎖 and `0013b` 瑣).
- Schuessler locator:
  - p. 226 (`16-27 = K. 1152`).
  - p. 197 note linked to `16-27/1152` that the relevant symbol is probably not phonetic.
  - p. 248 (`19-22 = K. 13`) with no explicit explanatory note in the consulted line.
- Baxter--Sagart locator:
  - Reconstructions p. 6 (`0013` rows) and p. 176 (`1152b`).
  - Wikiversity B&S list explicitly separates `16-27/1152a,b` from `19-22/0013a,b`.
  - Baxter & Sagart 2014 books were searched for direct prose discussion; none located for this merge candidate.
- Karlgren/GSR locator: K.13 for `19-22`; K.1152 for `16-27`.
- Nathan/Wikiversity/Wikibooks evidence:
  - Nathan-provided Wikiversity links show the mixed-cluster problem directly: one side under `1152`, the other under `0013`.
- other online/palaeographic references checked:
  - Wiktionary/zh-Wiktionary (`擾`, `𧴪`) and ZDIC (`擾`) provide decomposition/dictionary context; they do not resolve whether these Schuessler series should merge.
  - ZDIC (`𧴪`) timed out repeatedly from this environment (`inaccessible/unclear`).
  - zi.tools API (`擾`, `𧴪`) provides graph metadata (`background only`).
  - Xiaoxuetang query endpoint: HTTP 401 (`inaccessible`).
- source-by-source classification:
  - Schuessler: `supports separation` or `unclear` (no explicit merge rationale recovered for `19-22`; explicit caution around `16-27` phonetic analysis).
  - Reconstructions table: `unclear/mixed` (evidence split between `0013` and `1152`).
  - Wikiversity B&S list: `supports separation` for this candidate as currently framed (different B&S groups for the two sides).
  - Wikiversity CGSR/GSR + Wikibooks GSR lists: `background only`.
  - Wiktionary/ZDIC/zi.tools: `background only`.
- graphic/palaeographic argument: head graphs differ (`擾` vs `𧴪`), and available online references do not yet provide a clean derivational bridge for the two Schuessler series.
- phonological argument: current candidate combines two different B&S group clusters (`1152` and `0013`), so the merger signal is unstable.
- why Schuessler separates the series: Schuessler’s reason for separating these entries is not explicit in the consulted material.
- why Baxter--Sagart group them: not recoverable as a single grouping for this candidate; table evidence is split.
- draft public note:
  - `Schuessler distinguishes 19-22 as a separate series \parencite[248]{schuessler-2009}. The currently available Baxter--Sagart table evidence places the relevant material across distinct clusters (0013 and 1152) \parencite[6, 176]{baxter-sagart-2014}, so this case remains under review and is not yet proposed for rendering.`
- risk level: high
- final recommendation: `downgrade-to-root-or-metadata-review`
- open questions:
  - Resolve missing `19-22` root metadata from source evidence before any rendering decision.
  - Determine whether this is primarily a root-metadata gap or a genuine crosswalk artifact.

## Second-batch rendering outcome

Activated in the rendering layer:

1. `draft-bs-gsr-0167` (`23-12 + 25-13`) — moved from `ready-for-rendering-review` to active rendering.
2. `draft-bs-gsr-1154` (`13-71 + 16-36 + 36-24`) — moved from `ready-for-rendering-review` to active rendering.

Still inactive:

- `draft-bs-gsr-1149` — `still-research-first`
- `draft-bs-gsr-0013` — `downgrade-to-root-or-metadata-review`
