# Editorial consolidation baseline

The annotated tag `scholarly-reconciliation-baseline` identifies
`c7aba1f84ff6ff45a68c953067c49f9c352491f5`. This is the completed first
scholarly draft, not a claim that every reading is verified or that the
dictionary is ready for publication.

The tagged tree preserves the canonical PDF and TeX, the rendered manifest,
the document plan, the 1,305-row review ledger, `main.tex`, the pilot source,
curation, semantic labels, decision records and historical source inventories.
The [baseline summary](../data/editorial/consolidation_baseline.json)
fingerprints the main artifacts and reproducible effective records.

## Reproduce the baseline

Run the build in a checkout of the tag, without replacing the archived PDF:

```sh
scratch=$(mktemp -d)
python3 scripts/build_book.py --no-compile \
  --output-tex "$scratch/book.tex" \
  --introduction-output "$scratch/introduction.tex" \
  --records-output "$scratch/effective-records.json" \
  --report-out "$scratch/report.md"
cmp build/book.tex "$scratch/book.tex"
cmp build/book.manifest.json "$scratch/book.manifest.json"
```

From the consolidation checkout, run the inventory against that checkout:

```sh
python3 scripts/inventory_editorial_baseline.py --root /path/to/baseline \
  --effective-records "$scratch/effective-records.json" \
  --summary "$scratch/summary.json" \
  --inventory "$scratch/reading-inventory.json"
```

`--inventory` emits a locator for each parsed occurrence and each independently
scanned reading candidate. The original source and tagged rendered blocks
retain all intervening material, including commentary, footnotes and
editorial marks. The inventory is a verification artifact, not an editorial
input.

## What the counts establish

The plan, ledger, TeX and rendered manifest agree on the 1,300 active
series. These include two cross-reference paragraphs, 04-29 and 13-74.
Five reviewed identifiers are inactive; their dispositions are in the
summary and the original review ledger. The manifest accounts for all
126 inherited hand-authored blocks, including the six separate additional
blocks.

The graph parser finds 9,897 occurrences, representing 9,688 distinct
graph expressions and 9,674 distinct Unicode graph tokens. Image-backed
identities and multi-graph expressions are not expanded into guessed
Unicode characters. The same parser records 14,160 reading occurrences
and 13,943 distinct graph-expression/reading pairs.

The independent scanner finds 14,182 italic display candidates at
14,165 leading display lines plus inline and multiple-reading cases.
The previous audit's 14,166 leading lines counted a line inside a note
as a display; the scanner strips notes before counting. The two
inventories count different units. Sixteen candidate tokens cannot be
unambiguously aligned with a graph line by the legacy parser; the
detailed inventory retains their exact spellings and locators. A
candidate is not proof of an attested reading. For example, the
continuation at line 3591 belongs to editorial prose, while the
numbered legacy forms under 羅 and the multiline layout in 我
require contextual attribution. Non-italic forms are not asserted
to be covered by either italic display count.

## Migration boundaries

Use the effective numbered series and rendered blocks as the migration
input, not provisional integrated snapshots. An adapter must preserve
the distinction between the 1,298 ordinary tables, two active
cross-references, and five inactive identifiers. Identical spellings
in different parents or source blocks are not duplicate occurrences.

Graph expressions, source notes, nonstandard roots and unparsed
fragments must remain recoverable until their structured replacements
are compared case by case. Freeze the raw evidence, but do not let an
opaque copy of that evidence become a second editable canonical
representation. The normal build remains unchanged during baselining.
