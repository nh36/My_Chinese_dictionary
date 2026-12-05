# Curation reconciliation experiment

At baseline `6a2c3f83a8222a42c641f77385843724ae669e2d`, the canonical manifest
contains 925 integrated records. Of these, 821 have both embedded and upstream
curation; 104 have neither. Among the 821, 712 have some changed curation:
701 include changes to `proposed_additions`, 602 to `resolved_series_root`,
and 58 to `series_root_candidates`. These groups overlap. The previous 712
figure is therefore a count of changed curated records within the 821, not a
separate population or a count of scholarly changes.

`python3 scripts/compare_curation_snapshots.py --output /tmp/curation-differences.jsonl`
produces 17,494 literal differences on that baseline. The JSON Lines output
preserves both values and distinguishes absent fields from null. It uses JSON
pointers; array indices identify positions in these input versions and are not
stable scholarly node identifiers. A changed-length array is retained as a
whole rather than aligning possibly repeated characters incorrectly. The output
is a comparison, not an editorial adjudication, and includes metadata and
computed rendering fields.

In an isolated copy of the upstream curation directory, running
`build_semantic_evidence.py` followed by `number_phonetic_transcriptions.py`
reduced differences with the integrated snapshot as follows:

| Root field | Before | After both stages |
| --- | ---: | ---: |
| root | 20 | 20 |
| division_class | 528 | 3 |
| mark_required | 529 | 3 |
| display_root | 212 | 48 |
| ordinal | 167 | 45 |

These populations overlap and include missing fields; none is a count of
approved scholarly changes. Remaining division differences are 12-10 (snapshot
mixed, rerun b), 16-33 (snapshot b, rerun absent), and 29-13 (snapshot absent,
rerun mixed). After both stages, 693 of 821 curation records still differ in
at least one field. The operation must not be used to replace canonical
curation without resolving those differences and understanding accepted
editorial decisions. The semantic stage can also write the default semantic
inventory even when a separate curation directory is specified; experiments
should therefore use a separate worktree, not just a separate output directory.

The twenty literal top-level root differences are below. Both source records
label these roots `provisional-oc`; this does not establish that the roots are
equivalent or justify preferring the newer file. Whitespace, reconstruction
asterisks and subscript ordinals account for five literal differences; the
other fifteen require evaluation of the underlying analyses. The current book
remains the provisional rendering for every case.

| Series | Head in snapshot root | Snapshot root | Upstream root |
| --- | --- | --- | --- |
| 03-18 | 向 | `qaṅ` | `laṅ` |
| 03-30 | 宕 | `ɡlaṅ` | `laṅ` |
| 05-20 | 奭 | `qak` | `lak` |
| 06-13 | 㑞 | `ɡlum` | `lum` |
| 06-21 | 冫 | `  *pyṅ` | `pyṅ` |
| 07-09 | unspecified | `ɡu` | `ɡuy` |
| 07-22 | 蠡 | `re` | `rey` |
| 07-23 | 荔 | `re` | `rey` |
| 07-31 | 弭 | `me` | `mey` |
| 09-15 | 盈 | `qeṅ` | `leṅ` |
| 09-32 | 命 | `  *meṅ` | `meṅ` |
| 10-37 | 叜 | `  *su` | `su` |
| 13-01 | 皐 | `ku` | `ku₄` |
| 13-14 | 憂 | `qu` | `lu` |
| 14-14 | 賣 | `me` | `lok` |
| 17-08 | unspecified | `rek` | `ṅak` |
| 18-12 | 那 | `na` | `nay` |
| 21-11 | 辥 | `ṅet` | `ṅet₈` |
| 26-25 | unspecified | `ni` | `niy` |
| 28-15 | unspecified | `ruy` | `roy` |

The heads labelled unspecified are missing from the snapshot's root object;
this table does not infer a head from unrelated data. It is an inventory of
conflicts, not a substitute for source-by-source scholarly adjudication.

Numbering now reads the same active manifest and sort order as the canonical
renderer, and does not renumber upstream entries absent from that inventory.
The default numbering command now derives its document plan from the active
manifest, extracted hand sources and active curation, without reading the
integrated records. `--snapshot-plan` retains the earlier approach for
comparison. This removes that circular input dependency but does not establish a
reproducible upstream-to-book build. The checked-in integrated snapshots remain necessary
for the canonical build; do not use `--refresh-integrated` in the main worktree.

Reconstructing each active record's render mode and preferred hand entry from
the current extraction, pilot and upstream curation yielded the same render
modes and the same hand-entry content for all 925 active records. The 120
hand entries differ in the added `source_block_id` metadata. This is evidence
that a source-based document plan may be feasible, not proof that numbering
can already use one: the renderer also emits six additional hand blocks, and
the effects of their root occurrences and of rendering overrides must be
reconciled before changing the numbering inputs.

`build_source_document_plan` now constructs that plan from the active
manifest, extracted hand sources and curation without opening integrated
records. A regression compares all render modes and the complete numbering
summary against the snapshot-backed plan. The two summaries match under the
existing traversal. The switch preserves that traversal, which still omits
additional hand blocks. In particular,
the restored 𧆨 block contains `ra` and `ra₂` occurrences; the restored 虛
and 牙 blocks also contain root occurrences. Their treatment must be checked
against immutable hand numbering and the renderer before changing ordinals.

Two separate `build_book.py --no-compile` runs with separate TeX, introduction
and report outputs produced the same TeX SHA-256
`8581fbd1e598b2b0f8edebd3fb827664f15fd316aaacd15d07b97954fd47b57d`,
equal to the checked-in `build/book.tex`. Their manifests also matched each
other. These runs used the accepted integrated snapshots; they are not clean
upstream-to-book regenerations, nor do they validate a regenerated PDF.
