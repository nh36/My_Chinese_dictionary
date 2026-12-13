# Canonical build refresh and Hill 2023 migration

Starting at commit `4bfa6a7ac4e6dc242a3800799a197ab15d349b59`,
`python3 scripts/build_book.py --refresh-integrated --no-compile` changes many
unrelated integrated records, roots and numbering and creates additional
untracked series. Those changes require investigation before accepting a full
refresh. Experiments should be performed in a separate worktree.

The December 2026 preservation repair restores the omitted source blocks,
including the 01-34 block containing 鴉. The ordinary build reads the explicit
`data/entries/integrated_series_manifest.json` list and ignores unlisted JSON
files. The ordinary build reconstructs active entries from `main.tex`, the
historical pilot and `data/entries/canonical_curation/`. The explicit
`post_snapshot_records` list marks later additions to the document plan for
tools that read the older integrated snapshots. Run `python3 scripts/build_book.py` to generate the
canonical TeX and PDF, followed by `python3 scripts/audit_source_preservation.py`.
The renderer also writes `build/book.manifest.json`; it preserves rendered
LaTeX and source-block references but does not yet provide a fully parsed
reading-by-reading linguistic inventory.

A fresh extraction of `main.tex` yields the same 126 identifiers and raw
blocks as `data/current_tex_entries.json`. The preservation report checks
that each sanitized block is present in the generated TeX. This is a text
preservation check, not an adjudication of series identity or a complete
reading-level comparison. Both source versions of the 01-26 雨 entry are
retained for editorial review. The unselected blocks for 01-18, 01-22 and
01-34 are retained under their existing identifiers without assigning new
Schuessler numbers.

The semantic-component renderer uses the existing `U+2349A.png` image for
𣒚 (`foll`), while preserving the original Unicode graph in the semantic data.

This does not resolve reproducibility of the snapshots from upstream data:
the refresh divergence described above remains open. Do not run
`--refresh-integrated` over the authoritative snapshots without an isolated
comparison and review. The previous warning that unlisted integrated files
are consumed by the ordinary canonical build no longer applies.

## Isolated refresh at 67ccd0236

In a clean detached worktree at `67ccd0236`, running
`python3 scripts/build_book.py --refresh-integrated --no-compile` modified 931
tracked files and produced 324 untracked files. The generated `book.tex` diff
contained 1,016 added and 1,010 removed lines. Of 925 existing integrated
records, 712 had a changed `curated_entry`; within those records,
`proposed_additions` changed in 701 and `resolved_series_root` in 602.
All 925 acquired or changed source-block fields and timestamps also changed,
so raw file-change counts are not counts of scholarly alterations. The TeX
comparison confirms substantive changes: for example, the root and numbering
of 01-51 𧆨 and the transcription of members of 01-46 兔 change. The
refresh therefore cannot be accepted as a faithful regeneration merely by
ignoring timestamps. The source of the divergent curated root and addition
decisions still needs to be established and reconciled with the checked-in
snapshots.

## Historical pipeline and field-level observations

The batch-ingestion pipeline (`scripts/ingest_series_batches.py`,
`pipeline_commands`) runs root resolution, semantic evidence generation and
document-wide numbering before rendering. The integrated refresh in
`scripts/build_book.py` instead invokes only the two integration scripts. The
integrated 01-51 snapshot was last changed in `d4af144bb` on 30 June 2026;
its upstream curation was subsequently changed in `8dd7d1082` on 4 July.
These observations identify both a missing sequence and differing historical
states, but do not establish that rerunning the newer pipeline would preserve
the book or settle which editorial decisions should be retained.

For 821 checked-in integrated entries that have both an embedded curation
record and a corresponding upstream curation file, comparison of the nested
root fields found 20 differences in underlying `root`, 528 in
`division_class`, 529 in `mark_required`, 212 in `display_root`, and 167 in
`ordinal`. These categories overlap; presence versus absence is counted as a
difference, and none of these numbers by itself establishes an error. For
01-51 both underlying roots are `ra`, with ordinals 1 and 2. For 01-46 both
are `la`, but the snapshot has an explicit type-a display and ordinal 2,
whereas upstream has no division mark and ordinal 3. This comparison does not
yet account for all graph, reading, semantic or note changes. The upstream
refresh remains unsafe until those differences are reconciled.

The compiled canonical PDF was inspected at page 19: the restored 01-34 牙
block includes 鴉 ・ae and the glottal symbol is visibly rendered. The build
command was `python3 scripts/build_book.py`; that earlier XeLaTeX run
reported the 𣒚 missing glyph. The renderer now uses the existing image at
`hard-character-images/U+2349A.png` for this semantic-component graph.
The subsequent `python3 scripts/build_book.py` completed successfully without
that missing-glyph warning. The image was inspected on PDF page 12; the
structured semantic data retains the original Unicode character.

The renderer manifest now links all 126 current hand-authored blocks to
rendered entries by exact sanitized source text. Missing or multiply matching
blocks are reported explicitly. This is provenance accounting, not yet a
complete structural interpretation of each graph, reading or hierarchy, and
the existing occurrence-based block identifiers are not durable under
reordering.
