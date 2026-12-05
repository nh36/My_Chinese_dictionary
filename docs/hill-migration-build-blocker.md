# Canonical build refresh and Hill 2023 migration

Starting at commit `4bfa6a7ac4e6dc242a3800799a197ab15d349b59`,
`python3 scripts/build_book.py --refresh-integrated --no-compile` changes many
unrelated integrated records, roots and numbering and creates additional
untracked series. Those changes require investigation before accepting a full
refresh. The extra generated files must be removed after an experimental
refresh, because the ordinary builder also reads untracked integrated files.

The December 2026 preservation repair restores the omitted source blocks,
including the 01-34 block containing 鴉. The ordinary build reads the explicit
`data/entries/integrated_series_manifest.json` list and ignores unlisted JSON
files. Its current authoritative inputs therefore include the checked-in
integrated snapshots as well as `main.tex` and the other inputs named by
`scripts/build_book.py`. Run `python3 scripts/build_book.py` to generate the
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

XeLaTeX reports a missing glyph for 𣒚 in the semantic-component list
(`foll`); this affects the printed character and needs a separately reviewed
font or glyph remedy. Its appearance is not established by a successful
build alone.

This does not resolve reproducibility of the snapshots from upstream data:
the refresh divergence described above remains open. Do not run
`--refresh-integrated` over the authoritative snapshots without an isolated
comparison and review. The previous warning that unlisted integrated files
are consumed by the ordinary canonical build no longer applies.
