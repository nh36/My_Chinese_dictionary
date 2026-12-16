# Versioned editorial inventory

Version 1 separates the representations below. The frozen book and
historical curation are evidence for migration; the validator does not
replay those decisions or treat an unreviewed inherited form as exact.
The [source registry](../data/editorial/lexicographical_sources.json)
maintains identifiers and display vocabulary independently of the records
that cite it.

| Collection | Identity and primary relationships |
| --- | --- |
| `series` | Stable GSC identifier; table, cross-reference, inactive or proposed |
| `occurrences` | Minted identity; series, literal graphic expression, distinct graph tokens, optional phonetic parent |
| `readings` | Minted identity; one occurrence, transcription, reading/gloss/verification statuses |
| `senses` | Minted identity; one reading, English text without enclosing typographical quotes |
| `attestations` | Minted identity; one reading, exact/variant/comparative graph relationship, work, optional edition, witness and consultation resource |
| `notes` | Minted identity; series, occurrence or reading target and public/internal/classification disposition |

Maps are keyed by identity; order belongs to explicit layout or ordering
fields, not to the identities. Mint identifiers once at import from a
frozen source locator. Retain the birth locator in provenance; reordering
records, editing a gloss or moving a compound must not mint a different
identity. Identical spellings do not imply identity. References between
tables are validated without looking for a LaTeX substring.

Each reading has an explicit `gloss_status`, even if it has no lexical
senses. Attestations can retain the transmitted fanqie, Chinese definition,
locator, source URL and editorial provenance without inventing a witness.
An unresolved source reference can retain the original cited wording.
A collection, modern collation, transcription or spreadsheet is a
consultation resource, not a witness. Unknown witness or edition fields
remain unset; a shelfmark is not interchangeable with a recension.

The abbreviation is a property of the work, not the proof. Display of an
earliest verified source requires a verified exact attestation and
explicit chronological evidence. Unknown or overlapping date ranges do
not establish an order. The supported claim is *earliest currently
verified*, not absence from older sources. The registry makes no
unverified dates for manuscript fragments and assigns no fragment to
the Wáng recension by default.

## Lossless corpus import

Rebuild `effective-records.json` from the [frozen draft](editorial-consolidation-baseline.md).
Then run from the consolidation checkout:

```sh
python3 scripts/migrate_editorial_inventory.py \
  --baseline-root /path/to/baseline \
  --effective-records "$scratch/effective-records.json" \
  --output "$scratch/editorial-inventory.json" \
  --summary "$scratch/migration-summary.json"
```

The adapter checks the TeX, rendered manifest, ledger and effective records
against the frozen digests before minting IDs. `layout` separates reading
and gloss references from legacy presentation fragments. Its compatibility
replay must reproduce the entire original TeX byte for byte. This preserves
content the adapter has not yet classified, but is not evidence that every
bit of legacy prose has a semantic representation.

The [migration summary](../data/editorial/consolidation_migration.json)
counts reading occurrences and existing gloss texts, not verified historical
senses. Several senses can still survive in one gloss text. The adapter
accounts for the previously unassigned italic displays using explicitly
reviewed baseline locators, separates one prose italic, and preserves two
confirmed non-italic reading displays. The four graph expressions beginning
after inherited numeric locators are registered separately rather than
merged into the earlier occurrences of the same graphs.

Existing approved gloss references attach only when the series, graph,
reading and gloss identify one printed occurrence. A source may be attached
without certifying that it is an exact attestation; a grouped or ambiguous
source remains in the queue. A note with a unique character anchor can be
indexed there without silently relocating its printed text. Root strings,
graphic expressions and unresolved passages retain literal forms pending
semantic migration. The normal canonical build does not yet consume this
inventory.
