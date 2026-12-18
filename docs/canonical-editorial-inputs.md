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
For scoped transliteration changes, the printed candidate is derived from the
approved value with a checked replacement; the decision does not separately
approve an entire rendered entry.

From the repository root, render without compiling with:

```sh
python scripts/build_book.py --no-compile
```

Omit `--no-compile` to compile the PDF when the documented XeLaTeX dependencies
are available. `--records-output PATH` emits effective records for comparison;
the TeX manifest is written beside the selected output TeX. Legacy integrated
snapshots can still be supplied explicitly for historical comparisons. Evidence
acquisition and provisional inference are not part of this build.

## Clean-build verification

Before any canonical publication, identify the approved editorial revision and
compare a fresh build against that revision's reviewed semantic inventory and
publication proof. At `a6777ce`, the default builder already picked up eight
Pass 1 rows and the revised `tabur` entry from the shared registry even though
the archived canonical output still matched its frozen baseline. A matching
archive therefore does not validate the current default build. The working
edition intentionally carries the Pass 1 registry forward; neither the shared
input nor a working proof is approval to replace the canonical release.

At commit `f1538937a6b48ac30dd49746202a2cf886b9920d`, two independent
copies produced from `git archive` were tested after removing both `build/`
and `data/entries/integrated_series/` from each copy. In each copy the command
was:

```sh
python3 scripts/build_book.py --no-compile --records-output build/effective.json
```

Both produced the same SHA-256 for each artifact: canonical TeX
`ea7fa1b05cb1744545f7fb7054c7ed3ad64a489523353f1f130b2aac4d45e3ce`,
content manifest
`54ba813bddd2bbd61be6b3b430c7068f6caefeb24be303fc8bc3a5a4a59d9ca7`,
and effective scholarly records
`2fe97e18ea01fbb30675eb7fa6057aada2765f9b43f54c2f302ae4a33be861ca`.
The TeX also matched the accepted checked-in canonical TeX. These checks
include the complete effective records, including membership, readings,
notes and numbering, not just a comparison of the rendered headings.

The regression `test_scoped_authoritative_change_reaches_fresh_book` changes
an editorial decision in a temporary curation directory, runs the canonical
builder and checks that the change appears in its output. It does not modify
an integrated snapshot. See `docs/hand-authored-numbering-review.md` for the
remaining limitations of interpreting repeated hand-authored labels.
