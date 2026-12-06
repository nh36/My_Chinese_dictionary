# Canonical editorial inputs

The active document plan is `data/entries/integrated_series_manifest.json`.
Its `records` list fixes the active series and its `curated_records` list
specifies the 821 series requiring accepted curation. The canonical build uses
`main.tex`, the declared earlier pilot source, the files in
`data/entries/canonical_curation/`, and
`data/semantic_components/canonical_semantics.json`. It extracts the current
hand-authored source blocks on each build; an absent required curated file is
an error. It does not retrieve evidence online or read the old integrated
series snapshots during the ordinary build.

The curation migration started from the curated portions of the accepted
integrated records and retained the narrowly scoped editorial decisions and
published notes from the previous curation. The previous upstream curation
is retained at `data/entries/curation/` as historical research evidence; it
is not the canonical editable state. The accepted curation includes source
records and provisional inferences as well as approved decisions: inclusion
in the migrated baseline does not imply personal approval of every analysis.
Semantic source information is retained in the canonical semantic file;
usage counts and generation metadata were not migrated.

This is a preservation-oriented migration, not a fully normalized scholarly
model. In particular, some accepted candidates still contain LaTeX rendering
fragments and derived root-display fields. Those fields are retained to
preserve the accepted book and their provenance must be considered when editing;
converting every such fragment into an independent structured decision remains
work to do. Source-row anchors protect scoped decisions against candidate
reordering, but depend on the stability of the underlying source records and
fail explicitly when they are ambiguous or missing.

From the repository root, render without compiling with:

```sh
python scripts/build_book.py --no-compile
```

Omit `--no-compile` to compile the PDF when the documented XeLaTeX dependencies
are available. `--records-output PATH` emits effective records for comparison;
the TeX manifest is written beside the selected output TeX. Legacy integrated
snapshots can still be supplied explicitly for historical comparisons. Evidence
acquisition and provisional inference are not part of this build.
