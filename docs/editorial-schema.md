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
| `notes` | Minted identity; series, occurrence, reading or comparison target and public/internal/classification disposition |
| `comparisons` | Minted identity; series, optional comparative parent, graph and inherited reading surfaces outside lexical counts |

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
against the frozen digests before minting IDs. `layout` references graphs,
braced transliterations, readings, glosses and printed footnotes by ID.
It also distinguishes recognised title italics, GSC cross-references and
explicitly paired fanqie from legacy presentation fragments. Its compatibility
replay must reproduce the entire original TeX byte for byte. This preserves
content the adapter has not yet classified, but is not evidence that every
bit of legacy prose has a semantic representation.
The layout validator requires exactly one display link for every printed
graph, transliteration, lexical reading, gloss, graphic comparison and
piece of public apparatus. A linked series-footnote body counts through
its wrapper, not as a second commentary block. A comment-anchored graph
can own readings without acquiring a printed head.

The [migration summary](../data/editorial/consolidation_migration.json)
counts reading occurrences and existing gloss texts, not verified historical
senses. Several senses can still survive in one gloss text. The adapter
accounts for the previously unassigned italic displays using explicitly
reviewed baseline locators, separates one prose italic, and preserves two
confirmed non-italic reading displays. The four graph expressions beginning
after inherited numeric locators are registered separately rather than
merged into the earlier occurrences of the same graphs.

The audit retains all 37 original parser warnings by exact frozen line.
Of those, 15 readings and the six transliterations associated with numeric
locators in 18-03 are now structured, and one italic form is documented as
prose. Two other lines are reviewed comparison headings. The last 13 are
nested comparative equations at 13-26: their graphs, 15 inherited reading
surfaces and parent links are structured separately from lexical readings.
The original reconstruction text and display remain, and the comparative
surfaces do not count as exact source attestations.

Existing approved gloss references ordinarily attach when the series,
graph, reading and gloss identify one printed occurrence. A surviving inherited
source-block ID further restricts the match, as with the independently
printed readings of 雨 in 01-26. A source may be attached
without certifying that it is an exact attestation; a grouped or ambiguous
source remains in the queue. Eleven prior decisions with explicit
independently verified exact readings and single transmitted cuts are also
attached. These are not new rhyme-book verifications.
The audit tracks all 355 prior independent determinations. The other 344
lack a single explicit transmitted cut locator in the saved determination;
they remain traceable for review and are not promoted to exact attestations.

## Semantic review edition

```sh
python3 scripts/render_editorial_book.py \
  --inventory "$scratch/editorial-inventory.json" \
  --output "$scratch/editorial-review.tex" \
  --pdf-output "$scratch/editorial-review.pdf"
```

`--pdf-output` is optional. It runs `latexmk -xelatex` in a fresh temporary
directory with the checked-in bibliography and glyph images, without the
canonical build artifacts. Add `--compatibility` to generate the frozen
typography instead. The semantic edition uses upright graphs at 25 pt
(principal), 17 pt (subordinate phonetic) or 12 pt (ordinary member),
with the GSC number above the principal graph in upright 8 pt type.
Transliterations use upright roman 14 pt type with upright 8 pt semantic
superscripts and the existing 4.7 pt division overset. The 12 pt italic
Middle Chinese reading is followed by its qualified upright 8 pt source
subscript, then its upright 10 pt single-quoted gloss. Commentary follows
the lexical display in 12 pt prose with modest spacing and no obligatory
heading. Footnotes use upright 8 pt alphabetic superscripts scoped to each
numbered series, including repeat blocks, and 10 pt prose bodies.
Three notes are attached to
their structured comparative examples in 13-26 without forcing those
examples into the lexical inventory. The other
printed footnotes comprise 13 character notes and 10 series notes about the
phonetic value. The latter retain their printed footnote wrappers, with the
body stored only in the linked series note. All 1,298 commentary passages
have stable IDs and exact block provenance. Title, fanqie and cross-reference
rendering inside those passages now reads the note text rather than a second
layout copy; the summary's presentation counts cover top-level nodes only.

To package a release candidate from a private store, use
`python3 scripts/render_editorial_book.py --inventory "$store" --release-dir "$scratch/candidate"`.
The destination must be new. The build writes `book.tex`, `book.pdf` and
`build-metadata.json` only after checking the ordered lexical, comparative and footnote
surfaces against the inventory, a clean compile, and a Poppler check that
every active series, including cross-references, has exactly one PDF
destination. The metadata records input and artifact digests without
copying the inventory or internal records. PDF timestamps and TeX/font
versions can change the PDF digest without changing the scholarly edition.
Comparative equations use the same upright graph and italic reading styles as
lexical rows. They remain separate from lexical counts, and the equation's
reconstruction and its footnote attachment are preserved.

For the future public build input, generate a comment-free preview inside
a private directory:

```sh
python3 scripts/export_editorial_publication.py \
  --inventory "$store" --preview "$scratch/publication-preview.tex"
```

Review the visible prose, footnotes, and source references as well as the
lexical surfaces. Removing TeX comments and omitting private record fields
does not identify unpublished material accidentally placed in visible prose.
Apply reviewed wording to the structured note, including inherited footnotes,
rather than patching preview TeX. Semantic rendering and its footnote audit
use the reviewed wording; compatibility replay retains the original note.
After reviewing the exact preview, export with the same `--inventory`,
`--publication-dir` pointing to a new directory, and `--approved-sha256`
set to the reviewed preview hash. The resulting build input contains only
rendered TeX and an allowlisted manifest, not editable scholarly records.
Build a verified package using only that projection:

```sh
python3 scripts/render_editorial_book.py \
  --publication "$projection" --release-dir "$scratch/public-proof"
```

This mode checks the input TeX digest and exact PDF series destinations
without loading the editorial inventory. A clean TeX run reporting missing
glyphs is a build failure. On an authorized checkout, pass `--publication`
to `scripts/audit_editorial_inventory.py` alongside the private inventory
to compare the complete public TeX and manifest against a fresh projection.
Unlike the ordered lexical surface check, this also rejects a rehashed
change to visible commentary or layout. It does not adjudicate whether
every intended change from the frozen edition is justified. Do not publish
an unreviewed preview or change the default build yet.

Graphic-transliteration work is tracked in the [second editorial campaign](second-editorial-campaign.md).
Its scoped presentation decisions live alongside inherited roots; the semantic
renderer applies them without changing compatibility replay.

Linkage is not claim classification. The review renderer normalizes
recognized bare romanised titles in structured commentary, lexical glosses,
and footnotes, preserving quotations, LaTeX arguments and URLs. Ambiguous
names that also denote authors remain unchanged. Unclassified comments and
unusual legacy typography remain in the replay data; the remaining fanqie
review and the separate suffixless screen are described below. The normal canonical build does not yet
consume this inventory.

The first structured review proof converged in 405 pages and preserved all
1,300 named series destinations from the frozen PDF. Representative
inspection covered the gloss and source hierarchy in 古 (p. 17), the
image-backed head at 01-18 (p. 24), alphabetic notes at the column boundary
in 01-38 and 01-56 (pp. 33 and 39), the nested comparisons and three
footnotes in 13-26 (p. 159), inherited locators in 18-03 (p. 200), and 𡕢
(p. 385). The two `multicol` footnote warnings in the final log concern
pp. 17 and 39; both markers and bodies appear on the appropriate pages in
this proof. A second 405-page proof with bare-title normalization and the
first reviewed wording changes also preserved all named destinations and
reported no missing glyphs. It predates the six new fanqie renderings below.
The clean package through the 盍 review also has 405 pages and all 1,300
active destinations. Pages 148 and 375 show the paired cuts and the
unpaired textual comparisons. The proposed 他紅切 restoration split across
a line on p. 148, prompting nonbreaking typesetting for reviewed cuts that
do not have a safe interpretation to print beside them.
A later proof confirms that 他紅切 stays on one line. The packaged proof
through commit `f00fb5c3c` also has 405 pages, all 1,300 destinations and no
missing-character diagnostics, and passes the ordered surface gate.
A comment-free preview of the `7c34dbf36` inventory also clean-built to
405 pages with 1,300 destinations and no missing-character diagnostics.
Pages 322, 362, and 401 show the intact annotated cuts and the two
bare county-name cuts. This is a private preview, not the current release.

The all-chapter private approval proof has 407 pages, all 1,300 active
series destinations, and no missing-character diagnostics. Representative
pages were inspected for image-backed graphs, multi-reading entries, nested
comparisons, source subscripts, and footnote placement. The exact preview
remains private pending authorial approval; the canonical build is unchanged.

Reviewed commentary clauses retain the original instruction and its exact
span in the archived passage, alongside its approved public explanation.
The renderer substitutes only those reviewed spans; neighbouring claims
remain untouched, and compatibility replay still reads the original passage.
Clause IDs are anchored to the frozen note, not to the replacement wording.
Substantive additions such as the two witness definitions of 凅 are tracked
separately as `reviewed_scholarly_clarification`. Their rationale stays in
the editorial record; only the approved wording is rendered, and the
aggregate equivalence audit counts them separately from wording revisions.
The first 55 wording decisions concern the opening chapter through 01-39.
Additional decisions elsewhere address the graphic evidence for 施, 拖 and
the 㪍 subgroup, distinguish the received spellings 卪/卽 and 卼/𠨜, and
explain the readings of 搚 and 熠.
The systematic opening pass now covers the flagged wording through
01-55, distinguishing graphic comparisons and received readings without
instructing the reader how to edit the book. A wording screen currently
finds 638 unreviewed imperative cues in 548 series.
It skips TeX comments and already replaced clauses. A cue is a review
lead, not an instruction to rewrite: an imperative can express a real
scholarly distinction, and uncued prose still needs contextual review.

The audit also inventories 506 candidate cut strings explicitly ending in
切 or 反 in the original series apparatus. One was already paired with an
authorial transcription. Five in 古 (01-01) and one in 爻 (16-07) now
reference previously verified exact cut evidence for the authorial
interpretation. The renderer prints the reading first and preserves the
transmitted spelling in parentheses. This corroborates the sound value,
not the membership or edition of every graph mentioned by the commentary.
Another 398, including the completed explicit-cut reviews below,
are paired after checking each mention against
the graph, work, written cut and authorial form in the existing approved
editorial records. Some records cite a work and transcription by URL
without giving a witness-level locator; these still support the editorial
interpretation without changing the source record's `unspecified` status.
These pairings are reviewed interpretations of inherited evidence, not
new witness verifications.
Ten older source rows name their work only in a citation heading; those
now have a work ID, but remain unverified. If a locator names distinct
cuts and no explicit cut was recorded for the gloss, the importer retains
the whole locator without choosing its first cut. A reviewed binding may
select a cut that actually occurs in such a locator, with an explicit
reason tied to that attachment; it does not change witness verification.
All 506 screened strings now have a disposition. The remaining 101 are
reviewed unpaired, with reasons retained in the structured notes. For example,
the readings in the Dunhuang witnesses cited in 01-01 are not substituted
from the later *Guǎngyùn* record, and the 25-43 *Guǎngyùn* cut on 筭 is not
paired using the *Jíyùn* attachment on 算. This review does not cover cuts
written without 切 or 反, or interposed editorial annotations.
The separate screen lists 1,167 suffixless two-graph mentions: 75 have an
explicit “cut” or “fanqie” label nearby, and 1,092 match a recorded cut spelling
elsewhere in the same series. It also finds two cuts with interposed
annotations. Both annotated forms (30-16 and 38-24) and the two bare
*Lóngkān shǒujiàn* citations in 34-23 now retain their original written
surfaces unpaired, with recorded reasons. All 75 labelled candidates
have a disposition. Three are not fanqie: the lexical expression 火齊,
the tone label 去聲, and the direct homophone notation 音移. Across the full
noncontiguous screen, including 45 manually anchored citations outside the
original candidate set, 1,026 are paired and 185 retain the written cut
without an unsupported reading.
Paired bare cuts keep both written spellers and do not print the suffix
supplied by the evidence record. All screened candidates now have a
disposition, including matches without an immediate “at” or “under” cue.
A bounded check of twelve commentary passages found no additional unreviewed
bare citations among the sampled contextual patterns. It was not an
exhaustive search for two-character strings. The detailed screen stays
local; the public audit reports only aggregate counts.

The counts above describe the inherited review. The [Pass 2 handoff](second-editorial-campaign.md#pass-2-handoff)
records the updated totals. New sound-only pairings add `pass2` to the
previously unpaired clause, preserving its exact anchor and reason.
`phonology` names the work, spellers, onset, rime, and independent
role evidence alongside the whole-cut evidence. A separate `attestation`
records the inherited source claim without upgrading verification. The
review renderer prints the paired sound with the unchanged transmitted
surface; the compatibility renderer still replays the original prose.

The closeout reviews complete passages and classifies their scope in the
private working store. All 1,298 series commentaries across the 38 chapters
have been reviewed. The inactive 03-51 position and the active cross-references
04-29 and 13-74 have no commentary to classify.
The separate 31-record classification queue is closed: ten published
series footnote bodies remain public, and 21 handwritten source records
are retained internally. Internal prose intentionally present in the
frozen edition can be referenced by an `archived_note` layout node:
compatibility replay retains its original text, but semantic rendering
omits it. No notes await classification. Classification does not itself
resolve scholarly questions recorded in the store.

The reviewed relationships and contrasts
depend on more than one graph or reading. The 古 passage separates
graphic analysis, witness comparison and phonological interpretation
without formulaic headings. The 鼓 passage distinguishes the drum words
from compounds in which the drum graph is semantic rather than phonetic.
Archival notes and frozen compatibility replay remain unchanged.
The 麻-rhyme cuts 側加切 and 鉏加切 and the 魚-rhyme cut 側魚切 are now
paired from matching 䶥 records, not from other graphs under those cuts.
The exact alternate cut 才都切 and the inconsistent 𧇣/𧇿 index spellings
remain among three recorded exceptions in 01-57. Ten of 15 explicit cuts
in 01-08 and four of six in 10-31 are paired; the uncertain 丘之切 for 抾
is not counted as a separate reading, and 愞 is not identified with 懦
on the strength of the cited variant statement.
All 22 explicit cuts in 16-07 were checked; 12 are paired and ten are
retained with recorded exceptions. The *Guǎngyùn* 于罪切 for 倄 is paired
without extending its verification to the other cuts in the comparison.
The *Kāngxī zìdiǎn* record for 𡥈 at 古孝切 does not serve in place of the
*Guǎngyùn* record named in the commentary.
All 18 explicit cuts in 16-06 were checked; 15 are paired and three are
retained with recorded exceptions. The distinct 烏叫切 for 窔 is not
silently paired from the *Jíyùn* 一叫切 for 㝔.

All 74 explicit cuts in 12-08 were checked in context; 65 are paired. The
nine retained without a pairing have anchored `reviewed_unpaired_fanqie`
clauses with reasons. The audit counts these separately from open reviews;
the renderer keeps each cited cut together without supplying a reading or
changing the transmitted characters.

- 丑用切 in the 踵/蹱 witness comparison and 職容切, 丑凶切, and
  丑用切 in the Song *Guǎngyùn* discussion of 蹱: the inherited records
  do not establish the required witness and spelling together.
- 他紅切 in the proposed restoration of 潼: the supported 曈 reading
  is paired at its own attestations, not used as evidence for the restoration.
- 覩𪁪切 for 湩 and 都動切 in the Siku *Jíyùn*: no inherited record
  supplies that exact cut in the cited context; the distinct 都𪁪切 and
  覩動切 are paired at their own mentions.
- 朱用切 for 偅/踵 and 徒東切 for the cloth-producing sense of 橦:
  the available same-cut records concern other graphs.

All 22 explicit cuts in 35-21 were checked; 16 are paired and six are
retained with recorded exceptions. The distinct cuts 丘倨切, 近倨切 and
丘據切 remain visible in the 㧁 witness comparison rather than being
silently treated as one attestation.

All 21 explicit cuts in 18-15 were checked; 18 are paired and three are
retained with recorded exceptions. The distinct cuts 千可切 and 作可切
remain paired with the open and rounded readings of 硰 respectively.
All 19 explicit cuts in 18-09 are paired, including the three for image-backed
𨠑, without conflating the readings of the snake spellings with those of 他 or 地.
All 13 explicit cuts in 34-23 were checked; nine are paired and four are
retained with recorded exceptions. The transmitted 蘇瓦切 cross-reference
in the 葰 discussion is not silently replaced by the head cut 沙瓦切.
The 12 explicit cuts in 18-01 and the 12 in 37-12 were also checked:
nine and eight are paired respectively. The 𠳌 cuts remain unpaired rather
than borrowed from other graphs, and the 習 reading is not assigned to
the 盧合切 group.
The 12 explicit cuts in 16-27 and the 11 in 19-01 were checked, with eight
paired in each. The 夒/獿 discussion preserves 奴交切 and 尼交切 separately;
the 戈 discussion keeps the nasal-final comparisons distinct from the
level-tone weapon reading.
Ten of the 11 cuts in 16-09 are paired; 居效切 remains a distinct unpaired
mention for the phonetic-left spelling. All ten in 30-13 are paired,
including the separate checked cuts 薄孛切 and 蒲沒切.
All eight cuts in 18-04 are paired; the lotus-stalk and eggplant readings
of 茄 remain distinct. Seven of the eight in 24-32 are paired; Duan Yucai’s
vehicle-word 力展切 for 連 is retained separately from the counted *Guǎngyùn*
reading for the county name 蓮.
Five of the seven cuts in 29-30 are paired; the references to 即/卽
are not inferred from other graphs at the same cuts. All seven cuts in
31-10 and all seven in 35-04 are paired without merging 卼/𠨜 or 拹/搚.
Two of the 11 cuts in 29-05 are paired. The contextual review identifies
居悸切 for both the river 㳵 and the jade 㻑 within the inherited *Jíyùn*
citation, without using that grouped locator to assign a cut to every
graph it accompanied.
Five of seven cuts are paired in 16-08, and four each in 19-22 and 38-27
out of seven and six respectively. The 𧴪 cut is tied to its image-backed
occurrence; the 𡩻 rising reading does not replace the independently cited
departing reading of 𥧲.
Five cuts are paired in 23-28 and 25-16, and all six in 24-55. The
departing 辨 cross-reference 步免切 is not a new reading; the 弁/卞
meanings and the two uses of 丸 are distinguished at their cited cuts.
Three cuts are paired in 30-16, five in 36-21, and all six screened cuts in
38-24. The 旆 and 沛 mentions at 蒲蓋切 cite different works and lexical
uses with the same authorial reading; the leafy 肺肺 notes remain distinct.
All five cuts in 10-10 and 25-03 are paired, as are three of five in 32-28.
The 樞 pivot remains distinct from the elm word, and the two 古患切
mentions identify 貫 and 串 in their respective works.
Of the four cuts in each of 17-15, 24-48, 24-57, 25-35, 26-10 and 28-09,
three are paired in each except 24-48 and 25-35, where all four are paired.
The two received 渠追切 groups in 26-10 retain distinct authorial readings
instead of receiving a single interpretation.

Supply `--shengfu data/derived/shengfu.csv --mand2mc data/derived/mand2mc.csv`
to the audit to screen those explicit cuts against the existing source
tables. Of 346 distinct two-character spellings, 257 occur in Shengfu
and 220 yield at least one authorial transcription from an exact-character
Mand2MC join. Of those, 160 yield multiple recorded forms. Even a single
candidate needs contextual confirmation: the join does not establish that
the two source rows represent the same reading or historical witness.
The source rows and the original transmitted cut strings remain separate.

## Persisted editorial working copy

To initialize a working copy directly from the verified frozen inputs,
use `--store "$scratch/editorial-store"` instead of `--output` in the
migration command above. If you already have the JSON export, use:

```sh
python3 scripts/editorial_store.py \
  --inventory "$scratch/editorial-inventory.json" \
  --store "$scratch/editorial-store"
```

The store keeps one keyed record per JSONL line in each entity collection,
plus ordered layout and exception collections and an inventory header.
Rendering, auditing and source comparison accept either this directory or
the migration export as `--inventory`. The store can be read without the
frozen TeX, effective records or migration adapter running. Edit the existing
ID rather than regenerating records from the baseline after an editorial
change. Store generation refuses to overwrite an existing working copy.
The complete migration retains internal notes and evidence; keep working
copies in a private directory, not in public Git. Persistence does not yet
replace the normal canonical build.

## Coverage and source screening

```sh
python3 scripts/audit_editorial_inventory.py \
  --inventory "$scratch/editorial-inventory.json" \
  --frozen-tex /path/to/baseline/build/book.tex \
  --semantic-tex "$scratch/editorial-review.tex" \
  --output "$scratch/editorial-coverage.json"
python3 scripts/compare_lexicographical_inventory.py \
  --inventory "$scratch/editorial-inventory.json" \
  --source-jsonl "$scratch/source-inventory.jsonl" \
  --output "$scratch/source-comparison.json"
```

The coverage report counts occurrence records, distinct token sequences and
reading pairs separately, and groups evidence records by verification and
source work. A commentary record is not a count of reviewed scholarly
claims. Chapter distinct counts are not additive across chapters.
The optional `--frozen-tex` comparison fails if the compatibility replay
differs by even one byte. Its recorded equivalence concerns the replay,
not the semantic edition's typesetting and reviewed apparatus changes.
The optional `--semantic-tex` comparison independently reads the emitted
macros back in order and compares their arguments to the structured graph
expressions, transliterations, readings, glosses, source labels and
footnotes. It rejects a changed reading or a moved gloss even if counts
are unchanged. It does not certify the surrounding prose, raw legacy
comparisons, or pagination.
Use `--summary-only` when circulating aggregate chapter and source counts;
the complete local audit includes evidence locators and candidate rows.
The [editorial coverage report](../reports/editorial_consolidation_coverage.json)
is an aggregate snapshot of the review migration, not a claim of
canonical publication or exhaustive source verification.
The gloss-evidence review queue retains both locators when a generated
proposal and its canonical gloss carry the same identified approval.
After attaching the two previously ambiguous 雨 references to their inherited
block, preserving inner quotation marks and matching unchanged multi-clause
gloss excerpts recovered 11 more references. Three further references were
attached after recovering the plural possessive in 餬, capturing the gloss after
the transliteration equation in 瓠, and reviewing the shortened rubbing sense
of 莎 without reinstating its variant-writing qualification. For 61 approvals
with duplicate displays, a reversible gloss substitution in the frozen
renderer showed that each approval fed both printed lines. Both displays and
all legacy locators are retained. The attached records share a provenance
key and do not count as independent witnesses or newly verified evidence.
Another 35 records were linked to individually checked lines where the
published reading uses a null-initial mark or the graph is represented by
its PNG (sometimes alongside its Unicode form). The original approval and
the actual printed spelling remain distinct. The final six records were
linked by checking the named graph behind the inherited 𨑦 image, keeping
the ownership evidence for 樞 distinct from its gloss source, and moving
the existing reading records for 煦 and 塺 to their correct owners. The 塺
owner is explicit in the model but unprinted in the frozen edition; the
audit counts it separately. The legacy gloss-evidence queue is now empty;
this is not a claim that the attached sources have been verified.

The separate missing-gloss queue accounts for 2,289 reading displays without
lexical gloss text. A frozen-TeX tail check found no additional single-quoted
definition on those italic display lines or starting the next content line.
The inventory flags 33 exact graphic-token-sequence and transcription
matches with a printed gloss (one in the same series and 32 elsewhere).
Another 598 have a gloss only on a different reading of the same occurrence;
the remaining 1,658 have neither comparison. A repeated display is not a
license to copy a gloss: several of the exact matches in 18-03 are inherited
comparisons to other series. The detailed queue retains candidates as local
IDs; the aggregate report publishes counts only.

The comparison interface takes one independent witness row per line with
`id`, `graph`, authorial `transcription`, `work`, and `locator`, optionally
`edition`, `witness`, and `fanqie`. A match by graph and transcription is
not witness verification. When the input identifies a witness or edition,
cuts verified only in other witnesses or editions do not confirm it.
Compound graphic expressions and readings or graphs absent from the model
remain candidates for adjudication, not automatic additions. The regression
fixture illustrates these dispositions; it is not a source census.

## Proposed first source campaign

Before publication closeout, pilot an independent *Guǎngyùn* inventory on
the complete 孤, 胡 and 顧 small rhymes in one identified edition, such as
the 澤存堂 edition. Pin the consulted transcription or images, record one
row per headed graph and reading, and preserve the original cut and locator.
Keep citations of variants distinct from separately headed graph evidence.
Compare this inventory to the canonical store before making any additions.
Review the candidate graphs, readings, conflicting cuts and repeated
occurrences; record unresolved adjudications rather than forcing matches.
Only extend the process to the rest of the edition once the sample accounts
for every source row and reproduces the review decisions without manual
page-by-page comparison of the dictionary. A second edition is comparative
evidence, not a silent replacement for the first.

The pilot pins two distinct resources:

- The [1704 澤存堂 scan, National Central Library copy 01073](https://commons.wikimedia.org/wiki/File:NCL-01073_%E5%BB%A3%E9%9F%BB.pdf)
  (357 PDF pages; SHA-256 `c9cac5ed54b9be8af71213d266e2652aee1064d4c80db67513dcef6e42be029c`).
- The [CJKVI XML consultation transcription](https://kanji-database.sourceforge.net/dict/sbgy/index.html),
  based on Zhou Zumo's collated text (SHA-256 of `sbgy.xml`:
  `4bbe2b0faa9c36c2dfcfde00b595f09b88109178ca4318fe36588498046be23c`).
  Its 胡, 孤 and 顧 groups begin at `w137a0303`, `w137b0101` and
  `w415b0502`, with 30, 28 and 15 headed entries respectively. These
  are consultation counts. On the NCL scan, 胡 begins on PDF p. 55
  left and ends before 孤 on p. 56 right; 孤 begins and ends on p. 56
  right, and 顧 is on p. 246 right. The printed totals at these
  heads are thirty, twenty-eight, and fifteen. In the 胡 cut, the
  flat-topped first speller is represented as 戸 in the consultation
  transcription and as 戶 in existing dictionary citations; that
  Unicode spelling difference alone is not evidence of competing cuts.

The initial join finds 58 graph/reading matches, two additional-reading
candidates and thirteen additional-graph candidates. Four of the matches
have a conflicting cut spelling in the existing evidence; the join itself
does not identify their cause. All four are this 戸/戶 difference
(猢, 醐, 糊, 箶). The two additional-reading candidates, 狐 and 弧,
have `hu` in the inherited dictionary against the pilot group value
`ḫu`. The 瓜 commentary now pairs its bare 戶吳 citation with the inherited
`hu` authorial form. The transcription difference is recorded rather than
silently corrected from the pilot group value.
Of the graph candidates, 𪏻, 𠷞 and 𧇡 already appear in the inherited
prose or gloss apparatus, not as structured lexical heads. The received
vulgar spelling following 顧 is separately headed, even though its
gloss calls it vulgar; do not confuse this with a variant mentioned
inside another head's gloss. The comparison tool gives separately cited
variants their own dispositions even when their displayed graph and reading
coincide with an exact attestation. The other graph candidates are not all
the same kind: 𠂞 is headed but labelled ancient writing after 乎; 䉉
is headed twice with different glosses; and the 胍 note mentions a
second form without making it a head. The 古胡 group also has independent
heads 𡗷, 𣲖, 𨬟, 箍 and 䐻. Resolve their appropriate series and
reading-specific senses rather than treating shared small-rhyme membership
as a common phonetic. The initial join alone does not promote any reading
or attestation.

### 顧 small-rhyme collation

The fifteen heads on PDF p. 246 right run from 顧 through 凅, immediately
before the 誤 small rhyme. The three consecutive columns below are in
reading order, right to left. The printed cut is 古暮切 and the head
gives 十五. The XML identifiers locate consultation rows, not the
澤存堂 witness. The collation checks membership; it does not mark every
definition or alternate pronunciation as verified.

| Consultation IDs | Heads in the scan, in order | Dictionary disposition |
| --- | --- | --- |
| `w415b0502`–`0504` | 顧, vulgar form of 顧, 雇 | 顧 and 雇 match existing `kuH` readings in 01-06. The separately headed vulgar form (頋 in the XML) has no lexical record; retain it as a pilot addition candidate pending an exact glyph representation. |
| `w415b0601`–`0606` | 稒, 故, 酤, 沽, 痼, 固 | All six match existing `kuH` readings in 01-01. 稒 names the county 稒陽; the sale sense of 酤 is shared by 沽 here. 故, 痼 and 固 are present without a printed gloss at this reading, not absent heads. |
| `w415b0701`–`0706` | 錮, 㽽, 鯝, 䍛, 棝, 凅 | All six match existing `kuH` readings in 01-01. 錮, 㽽 and 棝 are unglossed at this reading. 鯝 and 䍛 retain their existing reading-specific glosses; the fish-trap sense is legible even though the beginning of the 䍛 gloss is not secure. 凅 needs a definition check rather than a new reading. |

The 雇 note gives an alternate pronunciation for the bird sense; this
does not replace the independently headed hiring word under 古暮.
The 澤存堂 image reads 久病 for 痼 where the consultation gives 太病,
and 又音姑 for 酤 where the consultation has 又旨姑. Treat those as
differences between the image and the consultation, not normalized cuts.
For 凅 the image and the consultation both have 閉, whereas the inherited
definition cites 開 and the English accordingly says “open.” Direct
inspection of [NDL WA35-3, canvas R0000018 right](https://dl.ndl.go.jp/api/iiif/2545275/R0000018/full/1800,/0/default.jpg)
confirms 開 in the cited Song copy (image SHA-256
`eeaa754054f941e12a8c6d5805f5f67e0ae87de6cf1bc9da621fb648b0b4f2df`).
The lexical gloss is retained and both readings of the gloss text are
distinguished in the public commentary. This is a witness difference
in the definition, not an additional lexical pronunciation.
The private editorial store now supplies reading-specific glosses for all
six previously unglossed `kuH` displays. The fourteen existing readings
have individual 澤存堂 witness attachments; 古暮切 is printed at the
small-rhyme head, not repeated at each entry. 凅 also has a separate
attachment to the Song copy, with its distinct definition. The fish-trap
head has verified membership, but the initial uncertain wording of its
definition was not transcribed as exact. The separately headed vulgar form
is deferred: the consultation encoding is not yet secure enough to adopt
as the witness graph. This accounts for all fifteen positions without
adding a graphic occurrence or a reading.

### 孤 small-rhyme collation

The 澤存堂 scan (PDF p. 56 right) gives 古胡切 and 二十八 at 孤.
The five columns below account for the 28 heads before 徒. In the table,
rare characters use the consultation encoding; this does not assert an
exact glyph match at the level of individual strokes.

| Consultation IDs | Heads in witness order | Dictionary disposition |
| --- | --- | --- |
| `w137b0101`–`0104` | 孤, 苽, 菰, 胍 | The first three have `ku` readings. 胍 is an additional head; the belly description and the graph cited inside it are not two independent heads. |
| `w137b0201`–`0208` | 𡗷, 姑, 辜, 呱, 𣲖, 酤, 觚, 蛄 | Six `ku` matches. 𡗷 (large appearance) and 𣲖 (water in 雁門) are additional heads, not extra senses of neighbouring characters. |
| `w137b0301`–`0307` | 箛, 鴣, 橭, 𠷞, 沽, 柧, 𨬟 | Five `ku` matches. The 𠷞 head is not satisfied by mention in dictionary prose. The 𨬟 arrow head is distinct from the citation of 僕姑 within its gloss. |
| `w137b0401`–`0406` | 䉉, 𧇡, 盬, 嫴, 罛, 軱 | Four `ku` matches. Keep the angular-vessel sense of 䉉 separate from the independently headed 䉉 under 胡. The 𧇡 head is an addition candidate even though 姑 is cited as its spelling in a received text. |
| `w137b0501`–`0503` | 箍, 䐻, 㼋 | 㼋 matches an existing `ku` reading. 箍 and 䐻 are additional heads for binding with strips and a dried-meat expression respectively. |

This leaves 19 graph/reading matches and nine graph candidates. The XML's
`w137b0503a` is marked `added_word`, not `word_head`: no separate head
intervenes between 㼋 and 徒 in the scan. Separate alternate readings
within a note from the membership of its host head, especially the
additional cuts in the 酤 note. None of the nine graph candidates alone
establishes the phonetic series or transliteration needed for an addition.

### 胡 small-rhyme collation

The scan gives the 戸-shaped first speller, 吳切, and 三十 after the
long 胡 gloss. The headed sequence runs down the left leaf of PDF p. 55;
the group ends before 孤 on p. 56. This table identifies the heads by
their consultation encodings where the native character shape is not
secure; it does not normalize the witness to those encodings.

| Consultation IDs | Heads in witness order | Dictionary disposition |
| --- | --- | --- |
| `w137a0303`, `0501`–`0503` | 胡, 𩑶, 𠴱, 壺 | All four have matching `ḫu` readings; 𠴱 is separately headed despite referring back to the preceding definition. |
| `w137a0601` | 狐 | The fox head is independently present. Retain the authorial `hu`; the group match is not a warrant to add a second reading. |
| `w137a0701`–`0704` | 瓳, 餬, 瑚, 湖 | Four `ḫu` matches. The graph following the alternate-writing cue inside the 餬 definition is not a fifth head; its exact encoding is left open. |
| `w137a0801`–`0810` | 鶘, 猢, 醐, 𪏻, 䊀, 𪍒, 糊, 弧, 乎, 𠂞 | Seven `ḫu` matches. 弧 is independently headed for the bow sense but retains authorial `hu`. 𪏻 and the ancient spelling 𠂞 are additional heads. Do not equate the separate glue-related heads solely because the notes connect them; the exact strokes of their printed forms remain uncertain. |
| `w137a0901`–`0905` | 𪕱, 瓠, 葫, 㾰, 魱 | Five `ḫu` matches. The alternate written form within the 𪕱 note and the alternate pronunciation in the 瓠 note do not add headed entries to this rhyme. |
| `w137a1001`–`1006` | 箶, 䉉, 𥶜, 𧛞, 㯛, 虖 | Five `ḫu` matches. 䉉 is an additional head in the edge or ridge sense, distinct from its occurrence under 孤. Some wording in the 𥶜 and 𧛞 notes is not secure; membership does not establish a gloss for either. |

The private pilot now records a disposition for all 73 headed positions.
Of the 58 existing graph/reading matches, 55 have an exact 澤存堂
attachment; the printed strokes of 𪍒, 𥶜 and 𧛞 need further graphic
collation before exact verification. 狐 and 弧 have witness attachments
with the retained authorial `hu`, without adding a second lexical reading.
The group cut supplies the context for these heads, not a separately
printed fanqie. The two verified definitions for 凅 remain distinct.

The 13 proposed graph additions are deferred, not counted as new
lexical records. The vulgar 顧 spelling and the ancient spelling after
乎 require secure glyph identification. The separate glue heading 𪏻
requires comparison of its printed strokes against the related spellings.
胍 and the two independently headed 䉉 positions need graph and phonetic
analysis; their meanings do not supply a common phonetic history.
𡗷, 𣲖, 𨬟, 箍 and 䐻 require a secure phonetic placement, not just a
small-rhyme reading. The shrine and spirit head 𠷞 and the 𧇡息 head
are already discussed in 01-01, but that discussion does not establish
their lexical layout and graphic parents. The individual source positions,
contexts and reasons are retained in the private pilot records.

Sixteen reading-specific glosses were supplied for existing readings
(four under 胡, six under 孤 and six under 顧). The structured pilot adds
57 澤存堂 attachments and the separate NDL 凅 attachment. This is a
source-position result, not complete gloss or graph coverage of the work.
Edition-wide review still requires editorial acceptance of the workflow.
