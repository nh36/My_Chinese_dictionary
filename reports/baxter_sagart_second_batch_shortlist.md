# Baxter--Sagart second-batch shortlist

Baseline: `ea4c265` (`Audit Baxter-Sagart polish commit`).

This pass keeps the current rendered set frozen:

1. `04-26 + 04-29`
2. `05-37 + 13-74`
3. `15-07 + 27-20`
4. `30-19 + 30-20`

No new rendered grouping had been activated in that shortlist-only pass.

## Rendering activation update (2026-07-03)

After the second-batch rendering pass, active rendered groupings are now **6**:

1. `04-26 + 04-29`
2. `05-37 + 13-74`
3. `15-07 + 27-20`
4. `30-19 + 30-20`
5. `23-12 + 25-13` *(newly activated)*
6. `13-71 + 16-36 + 36-24` *(newly activated)*

Newly activated in this batch: **2**.

Still inactive:

- `16-22 + 16-33` (`still-research-first`)
- `16-27 + 19-22` (`downgrade-to-root-or-metadata-review`)

No root-changing, overlap, or split cases were activated.

## Timestamp/report churn check

`scripts/build_baxter_sagart_crosswalk.py` now reuses prior `retrieved_at` values per URL from the existing crosswalk draft, so reruns do not rewrite every dossier reference timestamp. The remaining routine volatility is mainly the top-level `generated_at` stamp.

## Follow-up research status (2026-07-03)

Detailed memo: `reports/baxter_sagart_second_batch_research.md`.

Revised statuses for the four previously `research-first` cases:

- `draft-bs-gsr-0167` (`23-12 + 25-13`): `ready-for-rendering-review`
- `draft-bs-gsr-1149` (`16-22 + 16-33`): `still-research-first`
- `draft-bs-gsr-1154` (`13-71 + 16-36 + 36-24`): `ready-for-rendering-review`
- `draft-bs-gsr-0013` (`16-27 + 19-22`): `downgrade-to-root-or-metadata-review`

No new rendering overrides were activated.

## Remaining merger dossiers (excluding the four active renderings)

Remaining merger candidates examined: **16**.

| B&S group | Schuessler series | Classification | Why |
| --- | --- | --- | --- |
| `draft-bs-gsr-0945` | `04-38 + 06-14` | `root-changing-review` | Requires `06-14: liṅ -> ny`; estimated numbering impact `1`. |
| `draft-bs-gsr-1260` | `05-03 + 08-11 + 08-22` | `root-changing-review` | Requires `08-11: tek -> kyk`, `08-22: mek -> kyk`; estimated numbering impact `2`. |
| `draft-bs-gsr-1238` | `07-16 + 07-19` | `root-changing-review` | Requires `07-19: lay -> te`; estimated numbering impact `1`. |
| `draft-bs-gsr-1240` | `07-33 + 28-07` | `overlap-review` | Component overlap on `07-33`; merge blocked until overlap policy choice. |
| `draft-bs-note-0001` | `07-33 + 18-03 + 18-10 + 18-17` | `overlap-review` | Component overlap on `07-33`; conflicts with `draft-bs-gsr-1240`. |
| `draft-bs-gsr-1041` | `13-03 + 16-08` | `overlap-review` | `16-08` is in both merge and split tracks (`component_actions` includes split). |
| `draft-bs-gsr-1244` | `13-10 + 16-02 + 16-28 + 16-29` | `root-changing-review` | Requires three root changes (`ku -> qu`); estimated numbering impact `3`. |
| `draft-bs-gsr-1154` | `13-71 + 16-36 + 36-24` | `research-first` | No root change and no overlap, but citation depth is still cluster-level only. |
| `draft-bs-gsr-1149` | `16-22 + 16-33` | `research-first` | No root change and no overlap; still needs page-level Schuessler/B&S support. |
| `draft-bs-gsr-0013` | `16-27 + 19-22` | `research-first` | No root change requested, but `19-22` currently has empty root metadata. |
| `draft-bs-gsr-0256` | `23-11 + 25-15` | `root-changing-review` | Requires `25-15: quan -> kueṅ`; estimated numbering impact `1`. |
| `draft-bs-gsr-0167` | `23-12 + 25-13` | `research-first` | No root change and no overlap; best-shaped organizational merge after citation hardening. |
| `draft-bs-gsr-1241` | `26-03 + 26-05 + 29-14` | `root-changing-review` | Requires `29-14: nit -> kiy`; estimated numbering impact `1`. |
| `draft-bs-gsr-0595` | `26-16 + 26-32` | `overlap-review` | `26-16` participates in both merge and split tracks. |
| `draft-bs-gsr-1237` | `26-18 + 26-30` | `root-changing-review` | Requires `26-30: tsit -> ly`; estimated numbering impact `1`. |
| `draft-bs-gsr-1257` | `29-20 + 29-33 + 31-22` | `root-changing-review` | Requires `31-22: mit -> qik`; estimated numbering impact `1`. |

### Category totals

- `candidate-for-next-rendering`: **0**
- `research-first`: **4**
- `root-changing-review`: **8**
- `overlap-review`: **4**
- `split-review`: **0** (among these 16 merger dossiers)
- `note-only`: **0** (the four prior `note-only-for-now` cases are promoted to `research-first` for evidence hardening)
- `reject-crosswalk-artifact`: **0**
- `human-review`: **0** (used as dossier research state in source JSON, not as final shortlist bucket)

## Gate result for immediate rendering

There are currently **no** additional `candidate-for-next-rendering` cases.

The four `research-first` dossiers are structurally close (no root change, no overlap), but they still miss the citation/support threshold used in the first rendered four (explicit Schuessler rationale + page-level Baxter--Sagart support + concise apparatus wording checked against evidence).

## Compact dossiers: plausible second-batch cases (`research-first`)

### 1) `draft-bs-gsr-0167` (`23-12 + 25-13`)

- Primary / secondary: `23-12` / `25-13`
- B&S group: `0167 (n=2; p. 34)`
- Current roots: `23-12=qon`, `25-13=qon` (no change needed)
- Subscript-numbering impact: `0`
- Overlap/split status: no component overlap; no split action
- Schuessler rationale (current state): separate Schuessler IDs despite shared head family (`奐`)
- Baxter--Sagart evidence: dominant base cluster `0167` in `data/derived/bs_gsr.csv`
- Other evidence: Wikiversity list pages support membership cross-check only; not sufficient as book citation
- Graphic/palaeographic explanation: same head graph family (`奐`) across component members
- Draft public note: “Schuessler distinguishes 25-13 as a separate series. In the Baxter--Sagart grouping followed here, the 25-13 series is provisionally treated under 23-12. Retained as a Schuessler cross-reference.”
- Risk level: low-to-medium
- Recommended action: keep `research-first`; collect page-level Schuessler and B&S citations, then reassess for rendering

### 2) `draft-bs-gsr-1149` (`16-22 + 16-33`)

- Primary / secondary: `16-22` / `16-33`
- B&S group: `1149 (n=13; pp. 175-176)`
- Current roots: `16-22=sew`, `16-33=sew` (no change needed)
- Subscript-numbering impact: `0`
- Overlap/split status: no component overlap; no split action
- Schuessler rationale (current state): separate Schuessler IDs (`少` vs `小`) need explicit citation support
- Baxter--Sagart evidence: dominant base cluster `1149` in `data/derived/bs_gsr.csv`
- Other evidence: online references remain list-style context only
- Graphic/palaeographic explanation: linked `少`/`小` head-graph family requires explicit argument in citations
- Draft public note: “Schuessler distinguishes 16-33 as a separate series. In the Baxter--Sagart grouping followed here, the 16-33 series is provisionally treated under 16-22. Retained as a Schuessler cross-reference.”
- Risk level: medium
- Recommended action: keep `research-first`; require explicit palaeographic and citation support before rendering

### 3) `draft-bs-gsr-1154` (`13-71 + 16-36 + 36-24`)

- Primary / secondary: `13-71` / `16-36`, `36-24`
- B&S group: `1154 (n=3; p. 176)`
- Current roots: `13-71=sam`, `16-36=sam`, `36-24=sam` (no change needed)
- Subscript-numbering impact: `0`
- Overlap/split status: no component overlap; no split action
- Schuessler rationale (current state): separate Schuessler IDs across sections with shared `髟` family
- Baxter--Sagart evidence: dominant base cluster `1154` in `data/derived/bs_gsr.csv`
- Other evidence: online references are membership checks, not full argumentation
- Graphic/palaeographic explanation: same `髟` head family; likely organizational consolidation if citations confirm
- Draft public note: “Schuessler distinguishes 16-36 and 36-24 as separate series. In the Baxter--Sagart grouping followed here, those series are provisionally treated under 13-71. Retained as Schuessler cross-references.”
- Risk level: medium
- Recommended action: keep `research-first`; secure stronger textual support before rendering

### 4) `draft-bs-gsr-0013` (`16-27 + 19-22`)

- Primary / secondary: `16-27` / `19-22`
- B&S group: `0013 (n=2; p. 6)` plus `1152 (n=1; p. 176)` evidence in current clustering
- Current roots: `16-27=miw`, `19-22=` (empty root metadata on secondary member)
- Subscript-numbering impact: `0` (under current no-root-change assumption)
- Overlap/split status: no component overlap; no split action
- Schuessler rationale (current state): separate IDs with different heads (`擾` vs `𧴪`) need explicit explanation
- Baxter--Sagart evidence: weakly mixed cluster evidence (`0013` + `1152`)
- Other evidence: online references do not yet provide sufficient analytic backing
- Graphic/palaeographic explanation: uncertain; head relation needs direct citation support
- Draft public note: “Schuessler distinguishes 19-22 as a separate series. In the Baxter--Sagart grouping followed here, the 19-22 series is provisionally treated under 16-27. Retained as a Schuessler cross-reference.”
- Risk level: high
- Recommended action: keep `research-first` but de-prioritize until secondary root metadata and citations are clarified

## Root-changing cases needing Nathan review (dry-run only)

No root changes are implemented in this pass.

| B&S group | Proposed consolidation | Current roots | Affected characters | Numbering effect | Propagation outside immediate entry | Why this matters |
| --- | --- | --- | --- | --- | --- | --- |
| `draft-bs-gsr-0945` | treat under `04-38` (`ny`) | `04-38=ny`, `06-14=liṅ` | `乃, 鼐, 仍, 扔, 艿, 芿, 孕` | `1` | `ny` already used by 4 other entries (`04-39`, `04-40`, `04-41`, `06-18`) | Root unification likely shifts numbering labels in at least two local series and can ripple within the `ny` pool. |
| `draft-bs-gsr-1260` | treat under `05-03` (`kyk`) | `05-03=kyk`, `08-11=tek`, `08-22=mek` | `覈, 隻, 簚` | `2` | `kyk` already used by 6 other entries (`04-03`, `05-01`, `05-02`, `05-04`, `05-05`, `27-03`) | Two secondary roots would be rewritten into an already-populated root family. |
| `draft-bs-gsr-1238` | treat under `07-16` (`te`) | `07-16=te`, `07-19=lay` | `豸, 豕` | `1` | `te` already used by 4 other entries (`07-06`, `07-13`, `07-14`, `07-15`) | Short local merge, but still a real root rewrite that affects root-family numbering. |
| `draft-bs-gsr-1244` | treat under `13-10` (`qu`) | `13-10=qu`, `16-02=ku`, `16-28=ku`, `16-29=ku` | `薅, 羔, 䅵, 杲, 媼, 腦, 𠜶, 饕, 呶, 怓, 豹` | `3` | `qu` already used by 7 other entries (`13-09`, `13-11`, `13-12`, `13-13`, `13-14`, `13-15`, `16-09`) | Largest estimated numbering disturbance in this batch; requires explicit editorial sign-off. |
| `draft-bs-gsr-0256` | treat under `23-11` (`kueṅ`) | `23-11=kueṅ`, `25-15=quan` | `瞏, 嬛, 睘, 袁, 翾, 園, 獧, 猿, 噮, 榬, 轅, 遠, 還, 環, 繯, 鐶, 寰, 擐, 轘, 懁` | `1` | `kueṅ` already used by 1 other entry (`09-07`) | Broad character set means any accepted rewrite has high surface visibility despite modest numbering delta. |
| `draft-bs-gsr-1241` | treat under `26-03` (`kiy`) | `26-03=kiy`, `26-05=kiy`, `29-14=nit` | `計, 繼, 兮, 盻, 醯, 替, 暜, 細, 隸, 盭, 荔, 沴` | `1` | `kiy` already used by 4 other entries (`26-04`, `26-06`, `26-07`, `26-09`) | Cross-section merge with one explicit root rewrite (`nit -> kiy`) and shared-root ripple risk. |
| `draft-bs-gsr-1237` | treat under `26-18` (`ly`) | `26-18=ly`, `26-30=tsit` | `彝, 自` | `1` | `ly` already used by 10 other entries (including `04-25`, `04-30`, `04-33`, `04-53`, `26-15`, `26-16`, `26-17`, `26-20`, `26-32`, `26-33`) | Small local case but largest external-root pool; renumber propagation risk is comparatively high. |
| `draft-bs-gsr-1257` | treat under `29-20` (`qik`) | `29-20=qik`, `29-33=qik`, `31-22=mit` | `溢, 鎰, 欥, 騭, 悉, 蟋, 觱, 戌, 怴` | `1` | `qik` already used by 3 other entries (`05-09`, `08-04`, `29-43`) | One explicit rewrite (`mit -> qik`) with likely numbering consequences in an existing `qik` family. |

## Overlap/split/human-review blockers

- Overlap-blocked merger cases:
  - `draft-bs-gsr-1240` (`07-33 + 28-07`)
  - `draft-bs-note-0001` (`07-33 + 18-03 + 18-10 + 18-17`)
  - `draft-bs-gsr-1041` (`13-03 + 16-08`)
  - `draft-bs-gsr-0595` (`26-16 + 26-32`)
- Split intersections to keep separate from next merge batch:
  - `13-03/16-08` and `26-16/26-32` each carry both merge and split actions in dossier metadata.
- No case was classified as `reject-crosswalk-artifact` in this pass.

## Recommended second batch (for Nathan review only; no rendering yet)

No dossier currently qualifies as immediate `candidate-for-next-rendering`.

Ranked `research-first` queue (evidence-hardening order):

1. `23-12 + 25-13` (`draft-bs-gsr-0167`)
2. `16-22 + 16-33` (`draft-bs-gsr-1149`)
3. `13-71 + 16-36 + 36-24` (`draft-bs-gsr-1154`)
4. `16-27 + 19-22` (`draft-bs-gsr-0013`)

Do not render yet; Nathan review requested.
