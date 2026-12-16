# Comparison with the earliest hand-authored source

The earliest `main.tex` in this repository is commit `94c2b4c62`. Its 126 extracted dictionary blocks were compared in source order with the current `main.tex`, using `scripts/extract_tex_entries.py`. The series identifiers and head positions correspond. After treating the explicitly migrated glottal symbols `\\sil{ꞏ}` and `・` as equivalent, the comparison found no missing extracted italicized Middle Chinese forms, image references, or changes to the sequence and depth of `itemize` environments. These are checks on the two hand-authored sources, not a proof that every historical graphic or phonological analysis survives in the generated book.

Two Chinese characters counted in the old blocks are absent from the corresponding current blocks. In the 古 block 辛 was a semantic label; its replacement `acr` is the established Latin semantic-component notation, and 辛 remains in the semantic-component list. Likewise 臤 in the 豆 block became the semantic label `firm`, with 臤 retained in that list. These changes do not demonstrate loss of the two characters as dictionary members.

The canonical source-preservation audit separately tracks the disposition of the 126 current blocks, including the blocks with repeated GSC identifiers. Neither the source-block audit nor this comparison establishes that each reading is still associated with the same graph, that every semantic or phonological judgment is unchanged, or that earlier generated material is complete. Those questions require comparison of individual entries and historical generated editions; this result must not be used as evidence that the retrospective editorial audit is complete.

## Graph and reading comparison across editions

Run the comparison against the historical editions and proposal snapshots at the campaign handover. The output retains source blob and line locators, raw lines, reading lists, and the parsed hierarchy for investigations of individual cases.

```sh
python3 scripts/audit_retrospective_editions.py --history fe412a7d \
  --out /tmp/retrospective-editions.json --queue-out /tmp/retrospective-queue.json
```

The comparison through the revision of 瞳, 曈 and 潼 covered 401 distinct tracked TeX blobs across the three historical generated edition paths. It recovered 912 graph occurrences from the earliest hand-authored source. All 912 matched the canonical series, graph expression and reading set. Of those, 864 also matched on the parsed display fields and 48 had display differences to review. The parser recognized 6,626 occurrences across 921 canonical series. It reports unassigned readings and other unparsed lines separately.

The generated editions yielded 16,636 distinct parsed surface variants, including 69 identified by the imported-additions markers. Of those 69, 55 matched the canonical series, graph expression and readings, three matched the series and graph but had different readings, three had the same expression elsewhere, and eight had no parsed match. The structured proposal snapshots together yielded 6,477 unique series, graph and reading-set combinations. In the archived curation directory, 5,616 matched the present reading set, five partially matched, and one differed. For the other 855, the comparison found no parsed canonical readings under the same series and graph. The integrated snapshot contains a subset of those keys.

The match categories locate evidence for review. A missed parse, changed graph expression or changed grouping can account for a missing match. A match can still conceal a scholarly problem with the inherited analysis. Individual editorial dispositions belong in the curation and campaign ledger.

### Refreshed benchmark at `ed1985c74`

The historical inventory was held fixed at `fe412a7d`: 401 TeX blobs,
16,636 surface variants and 6,477 unique structured proposal keys. The
canonical `build/book.tex` at `ed1985c74` (SHA-256
`1c706e7cb8c3f3f07e3fdb9d1394a18d10b41c11c3a7a7c3d608f318d7d5f9cd`)
contains 6,768 parsed occurrences in 922 series. Of the 912 original
occurrences, 842 match display as parsed, 54 have the same graph and
reading set but differ in display, and 16 match series and graph but
differ in readings. The 16 are in 18-09, 18-15, 19-01, 19-22, 01-01
(ten cases), 01-43 and 01-57. Differences include newly attested
readings, so these 70 cases are not a count of lost original material.

The archived curation counts are 5,565 exact reading sets, 41 partial
matches, seven different sets and 864 without a parsed canonical reading
at the same series and graph. The increase from 855 to 864 is entirely
the nine rejected placements documented below (three in 16-08, two in
16-27 and four in 16-09); they are resolved editorial cases, not pending
omissions. No previously unmatched curation key was recovered in this
benchmark. The other 855 flags still require classification, including
cases already explained by a different representation or placement.

The compact queue keeps original occurrences by line and deduplicates
non-exact archive proposals by series, graph and reading set while
retaining both archive locators where applicable. At this comparison
point it has 70 original occurrences and 912 archive keys; for 38 of the
41 partial matches the canonical reading set includes every archived
reading. A code-point image,
multi-graph expression, other-series occurrence or expanded reading set
is a lead, not an automatic match or editorial disposition. Historical
surface variants, including hierarchy or notation differences that an
exact proposal reading match cannot detect, remain in the full audit.

### 01-01 古 and the 居 branch

The historical Shengfu proposals 4473 鶋, 4474 崌, 4475 椐 and
4476 涺 all record a level-tone reading under 居. The Song 《廣韻》
attests the four graphs under 九魚切. 鶋, 崌 and 涺 enter the book
beneath the inherited 居 branch. The 九魚切 reading is added to the
existing 椐 display alongside its 去魚切 and 居御切 readings. 鶋
takes the suffix `·av`, following the position of 鳥 in that graph.

### 01-57 且 and the 虘 branch

Two historical addendum groups promote 𪓐 to a phonetic heading and place
𠭯 below it (TeX blobs `2d4b3ebf`, lines 9371–9377, and `6a524805`,
lines 10477–10483). The hand-authored entry and canonical book instead
place both beneath 虘, using the images `U+2A4D0.png` and
`U+20B6F.png`. The received 《說文》 identifies 虘 as the phonetic of
each. Keep 𪓐 under 虘 with `tṣhiəX` (《廣韻》創舉切) and `acu·`.
Keep 𠭯 under 虘 with `tṣae` (大徐本《說文》側加切) and `·dextr`.
The historical readings and semantic components survive. The archived
nesting of 𠭯 under 𪓐 has no support in these sources. The side-by-side
placements in 01-57 are deliberate.

### 01-43 予 and 18-09 也

The historical imported proposal 𡐨 (0083m) duplicates the hand-authored
`U+21428.png` under 予. The original reading and image are preserved.
The two attested 《廣韻》 readings of 野 are assigned to that spelling.
The commentary identifies 𡐨 and 埜 as received variants of 野.

The historical imported proposal 𨠑 (0004k') duplicates the hand-authored
`U+28811.png` within the 㐌 branch of 18-09. The existing `yie` is
retained and glossed. 《集韻》 attests the additional level readings
`śie` and `da` in different senses. The proposal requires no second
placement of the graph.

### 19-22 𧴪, 16-08 號 and 16-27

The imported Unicode 𧴪 in 19-22 duplicates the hand-authored
`U+27D2A.png`. Keep the image and the inherited 瑣 and 鎖 in that series.
The archived placements of 𧴪, 瑣 and 鎖 in 16-08 and of 𧴪 and 瑣
in 16-27 derive from a spurious K. 13. Schuessler 2009, pp. 196 and
201, has K. 1041p–t and K. 1152, respectively. The numbers 13-3/1041a
and 13-14/1071 that follow are cross-references. The rule using those
headers now stops before those references, and the five false
placements have been removed from the canonical curation.

### 16-09 孝 and 18-15 沙

The four archived 孝 placements 沙, 鯊, 娑 and 莎 follow an imported
K. 16. The printed heading (Schuessler 2009, p. 196) gives K. 1168
and then a reference to 16-7/1167. The source correction applies to
that heading. All four graphs retain their placements under 18-15 沙.

### After the bounded 交 and 駁 reviews

The fixed `fe412a7d` corpus compared against 6,812 canonical occurrences
in 922 parsed series. Of the 912 original occurrences, 841 match the
display, 55 differ in display but retain their reading set, and 16 have
changed reading sets. The split-root parser repair accounts for the one
additional display difference: it recovers the original 魚 and 御
readings of 居 on both sides and exposes an existing difference in
glosses. It reduces unassigned canonical reading lines from 96 to 90.
No new scholarly change to 居 is implied by that diagnostic.

Of the 6,477 unique archived curation keys, 5,558 match, 47 match
partially, eight have different reading sets, and 864 still have no
parsed reading match. The six cases added to the 919-key non-exact
queue since the 爻 closeout have been adjudicated:

| Series | Graph | Disposition |
| --- | --- | --- |
| 16-06 | 㝔 | Replace the archived level form with the attested rising and departing forms; retain only the departing form for exact 窔. |
| 16-06 | 恔 | Retain departing-tone `ḫaewH` and add rising `kewX`. |
| 16-06 | 烄 | Retain 古巧切 and restore the distinct 古到切 form. |
| 16-06 | 絞 | Retain both archived readings and add the other attested rising and departing forms. |
| 16-06 | 骹 | Retain `khaew` and add readings with separately attested glosses. |
| 17-15 | 駮 | Retain labial `paewk` and add the later attested velar `kaewk`, without projecting it back onto the older reading. |

### After the bounded 重 and 古 reviews

The archive counts are unchanged. The 重 closeout does not change any
original display comparison. With the 古 closeout, the canonical book
has 6,839 parsed occurrences. Of 912 original occurrences, 837 match
the display, 57 differ only in display, and 18 have changed reading
sets. The shifts are confined to five 古 occurrences: 岵, 怙 and 祜
retain `huX` with new glosses; 居 adds the `ki` particle reading; and
苦 adds departing `khuH` without removing the inherited rising forms.

### After the bounded 孝 and 号 reviews

The book has 6,849 parsed occurrences in 922 series; the original
comparison is unchanged. Of the 6,477 frozen archive keys, 5,557 are
exact, 48 partial, eight different and 864 still have no parsed match.
The only new class change is 號 (16-08): its archived `ḫaw` remains
and the attested departing `ḫawH` makes the canonical set a superset.

### After the bounded 擾/夒 review

There are 6,857 parsed occurrences in 922 series. Neither original
nor archived comparison classes change. In 16-27, 擾 and monkey 獶
retain their archive reading sets; the two false placements remain
deliberately absent. The dog-name 獶 is a separate occurrence under
13-14, not an additional reading in the 16-27 comparison.

The inline-gloss parser repair changes the original comparison to
837 exact displays, 55 display-only differences and 20 changed
reading sets. It recovers the already-printed departing reading
of 沙 and the rising reading of 娑 after their first glosses. The
archive counts, occurrence count and canonical TeX are unchanged.

### After the bounded 憂 review

The book has 6,864 parsed occurrences in 922 series; the original
comparison is unchanged. Of the 6,477 frozen archive keys, 5,556
are exact, 49 partial, eight different and 864 without a parsed
match. 懮 now has the archived `qiuwX` alongside the independently
attested `qiuw`, the only archive class change in this pass.

### After the bounded 沙 and 𧴪 reviews

The book has 6,865 parsed occurrences in 922 series. Neither original
nor archived comparison classes change. The additional 硰 readings
do not affect an archived key, and 𣜤 is an attested spelling not in
the archive. The ten historical presentations of 19-22 include
literal 𧴪 where the book has its inherited PNG; that presentation
difference is not a missing reading. 鎖, the sole 19-22 archive key,
still matches.

### After the split-item and semantic-prefix parser repair

The canonical TeX and the aggregate original and archive classes are
unchanged. The comparison now preserves the parent graph after a
standalone `\item` and recognizes split or prefixed root lines. In
18-09, the three already-printed readings of 訑 are now parsed
under 也, and the descendants of 佗 are again assigned to its
branch. The `tha` printed after 地 remains a separate editorial
problem: the original comments out the graph 他, and the parser
cannot establish that reading's attribution from the visible text.

### After the bounded 予 review

The book has 6,877 parsed occurrences in 922 series. Of the 912
original occurrences, 828 have exact displays, 60 differ only in
display, and 24 have changed reading sets. The four newly changed
reading sets are 予, 豫, 抒 and 芧; 野 was already in that class. The
archive classes are unchanged. The one frozen 01-43 proposal key, 𨑦,
has no recorded archive reading and duplicates the inherited walking
graph image; its absence as a literal graph is deliberate, not a
missing canonical reading.

### After the first 也/它 pass

The book has 6,884 parsed occurrences in 922 series. Of the 912
original occurrences, 820 match exactly, 62 are display-only
differences, and 30 have changed reading sets. The 18-09 changes are
two new glossed displays, attested additions to the readings of 佗,
拕, 沱, 蛇 and 鉈, and the reattribution of `tha` from the occurrence
headed 地 to 他. The archive comparison classes are unchanged:
舵 still matches and the literal 𨠑 remains an image-representation
difference, not an omitted reading.

### After the direct 它 inventory pass

The book has 6,899 parsed occurrences in 922 series. Neither original
nor archive comparison classes change. The 15 added exact spellings
were not missing frozen proposals; they come from the bounded received
dictionary collation. The five 詑 readings belong to that graph, not
silently to the inherited 訑, and the added 柁 does not duplicate 舵's
archival placement.

### After the direct 也 and 施 inventory pass

The book has 6,921 parsed occurrences in 922 series. Of the 912
original occurrences, 800 match exactly, 72 differ only in display,
and 40 have changed reading sets. These changes are confined to the
newly glossed and differentiated 18-09 readings. The archived
comparison classes are unchanged, including the match for 舵.

### After the bounded 也/它 review

The book has 6,923 parsed occurrences in 922 series. The original
and archived proposal classes are unchanged. The gloss on 舵 makes
its archived presentation display-only while preserving the exact
`daX` key. The new attestations 𧦭 and 𣵻 are not in the frozen
proposal corpus.

### After the bounded 戈 review

The book has 6,925 parsed occurrences in 922 series. Of the 912 original
occurrences, 799 match exactly, 73 differ only in display, and 40 have
changed reading sets. The dagger-axe gloss on 戈 accounts for the shift
from exact to display-only. The six historical presentations include an
older single-reading 划 and the literal 𢦚 already represented by
`U+2299A.png`; the latter is not an omitted reading. The frozen proposal
corpus has no 19-01 key, and its aggregate classes are unchanged.

### After the direct 虘 pass

The book has 6,934 parsed occurrences in 922 series. Of the 912 original
occurrences, 796 match exactly, 75 differ only in display, and 41 have
changed reading sets. The image glosses are display-only; the additional
楂 reading changes its reading set. Archive proposal classes remain
unchanged. The literal 𪓐 and 𠭯 occurrences are to be checked against
their inherited images rather than treated as omitted readings.

### After the bounded 且/虘 review

The book has 6,969 parsed occurrences in 922 series. Of the 912 original
occurrences, 767 match exactly, 97 differ only in display, and 48 have
changed reading sets. The 40 historical 01-57 presentations consist of
one exact match, 25 display-only differences, ten changed reading
sets, and four literal-image differences (𪓐 and 𠭯 in two presentations
each). There is no frozen proposal key for 01-57; aggregate proposal
classes are unchanged.

### After reinstating the open-rhyme 去 entry

The book has 6,976 parsed occurrences in 923 series. All 25 historical
35-01 presentations now have a graph in another canonical series,
including the six newly placed under 01-08. Among 81 historical
35-21 presentations, those six are likewise now detected in a
different series rather than missing altogether. This is placement,
not evidence that each archived reading set was complete. The original
and frozen proposal aggregate comparison classes are unchanged.

### After the direct 去 pass

The book has 6,987 parsed occurrences in 923 series against the same
frozen corpus. The 11 new graphs and corrected 丘伽切 readings do not
change the aggregate classes of the 912 original occurrences or the
6,477 proposal keys. The 864 flags without parsed readings in the
same series are not a tally of omissions.

For 35-01, all 25 historical presentations are accounted for by
placement: six graphs now in 01-08 (去, 呿, 祛, 胠, 袪, 麮)
and 19 presentations of 15 graphs in 35-21. The latter count includes
three presentations each of 盇 and 葢. The archive has no separate
35-01 proposal key. This accounts for the archived heading without
claiming that Schuessler's printed 35-1 and 35-21 tables are identical.

For 35-21 the same six other-series cases leave 75 same-series
presentations. Of those, eight match, 35 differ in display only
(刧, 劫, 怯, 榼, 法, 灋, 饁), and 32 differ in the parsed
readings (嗑, 溘, 盇, 盍, 磕, 葢, 蓋, 闔). The 15 distinct
proposal keys for these graphs occur in both archived stores:

| Graphs | Reading disposition |
| --- | --- |
| 刧, 劫, 怯, 榼, 法, 灋, 饁 | Retain the seven exact sets. Render 刧 as the recorded alternate spelling without treating the repeated display under 劫 as a second reading. |
| 盇, 盍, 闔 | Archived `hap` and canonical `ḫap` represent the same 胡臘切 reading; the latter distinguishes 匣 from 曉. |
| 嗑 | Archived `xaep` is the laughter reading now given as `haep`; retain the separately attested 胡臘切 and 古盍切 forms and senses. |
| 葢, 蓋 | Keep `kayH` and checked `ḫap` (archived `hap`) in both. The 古盍切 surname attestation belongs under 蓋. |
| 溘 | Keep both archived checked forms. The additional departing `khayH` is the boat-grounding reading. |
| 磕 | `khaeyH` and `khayH` are transcriptions of 苦蓋切, not separate readings. Retain `khap`, `khat` and `ḫap` as separately evidenced. |

### After the bounded checked 去/劫 review

The book has 7,017 parsed occurrences in 923 series. The 30
added graphs include four 於蓋切 compounds now under 蓋 and the
common spelling 𨶩 under 闔. These are additions from the
rhyme-book collation, not recovered frozen proposals. The
original and archived proposal aggregate classes remain unchanged.

### After the inherited 可 readings pass

The book still has 7,017 occurrences in 923 series. Of the 912
original occurrences, 758 match exactly, 97 differ only in display,
and 57 have revised reading sets. The nine new differences are
呵, 訶, 荷, 騎, 掎, 攲, 觭, 倚 and 陭. The two 曉 corrections
replace inherited 匣 spellings on the evidence of 虎何切;
the other seven add readings without removing the inherited ones.
The original source and the 6,477 frozen proposal keys are unchanged.

The direct 可 pass takes the book to 7,037 occurrences in 923
series and 51 distinct graphs in 18-01. The 20 additions are not
recovered archive proposals and do not alter the original comparison
classes. The two inherited 加-family displays of 哿 are not omissions
from the 可 series.

The bounded 可 closeout has 7,079 parsed occurrences in 923
series. The 912 original occurrences now consist of 742 exact
matches, 111 display-only differences and 59 changed reading
sets. The 16 newly non-exact original cases are all in 18-01:
14 add glosses without changing readings and two expand reading
sets. 哥 and 奇 also recur as headings for their derived branches.
The 6,477 frozen proposal categories
are unchanged. Repeated headings are occurrences, not new graphs.

### 04-29 齒 cross-reference disposition

All 25 frozen 04-29 graph–reading keys match exactly at the
canonical 04-26 止 destination. Of the 88 historical surfaces,
85 have the same literal graph and reading set there. The two
archived 特 surfaces with `dok` use the Baxter transcription of
canonical `dək`; Mand2MC gives both side by side. The remaining
surface is a 止 heading with no parsed reading; the destination
prints `ciX`. Keep the 25 flags in the literal same-series benchmark
but classify them as cross-reference placements, not omissions.
This does not decide the separate historical question of whether
止 was added as a phonetic to 齒.

### 10-10 區 and 10-11 禺 original display dispositions

The 23 original flags in these two series reflect replacement of
`xxx` with an approved component label, in the same position. The
parsed reading sets and parent paths are unchanged. In 10-10 they
are 驅 `equ`, 敺 `fer`, 軀 `corp`, 摳 `man`, 嘔 `or`,
毆 `hast`, 漚 `aq`, 甌 `teg`, 謳 `dic`, 傴 `hom`, 嫗 `fem`
and 饇 `ed`. In 10-11 they are 寓 `tect`, 嵎 `mon`, 愚 `cor`,
隅 `tum`, 腢 `carn`, 髃 `oss`, 齵 `dent`, 喁 `or`, 偶 `hom`,
耦 `aratr` and 顒 `fac`. Their flag remains in the literal
benchmark, but none is a lost original reading.

### After the bounded 加 review

The book has 7,101 parsed occurrences in 923 series. Of the 912
original occurrences, 735 match exactly, 117 differ only in display
and 60 have revised reading sets. Six of the seven original 加
graphs receive glosses only; 枷 adds the independently attested
求迦切 reading alongside its inherited forms. There are seven
historical presentations of 18-04 and no frozen proposal for it.

The inherited 區 and 禺 pass leaves 7,101 parsed occurrences
unchanged. The parser now recognizes both the original `{\sil{ꞏ}}`
and canonical `・` at the start of an italicized reading. Counting
these equivalent typesettings as the same reading gives 727 exact
original matches, 123 display differences and 62 reading-set
differences. The two newly visible reading-set differences are
the transfer of `・uw` from 饇 to 樞: the original comment and
Mand2MC identify 樞 even though the old display placed the form
before its visible graph.

### Remaining original display flags outside 區 and 禺

The other 19 original flags in series not yet closed preserve both
the graph–reading key and the parent path. The changed component
notations are listed here so these cases are not reopened as
reading omissions. The table records the changes, not a new
assessment of the semantic or graphic analysis.

| Series | Graph | Original → canonical |
|---|---|---|
| 18-13 | 鹺 | `den·` → `sal·` |
| 18-16 | 簸 | `vannχ` → `bamb:` |
| 19-07 | 和 | `·os` → `·or` |
| 19-16 | 墮, 鬌 | `:ter` → `:terr`; `cri:` → `crin:` |
| 19-21 | 剉 | `·cul` → `·cult` |
| 01-22 | 刳 | `:cul` → `:cult` |
| 01-29 | 吾, 圄, 衙 | `:os` → `:or`; `claχ·` → `cla:`; `eoχ` → `eo·` |
| 01-30 | 禦 | `:spir` → `:spirit` |
| 01-34 | 衺 | `vestχ` → `vest:` |
| 01-38 | 闍 | `portχ` → `port:` |
| 01-42 | 畬, 塗 | `:ag` → `:ager`; `:ter` → `:terr` |
| 01-56 | 如 | `·os` → `·or` |
| 01-67 | 簠 | `xxx·` → `bamb:` |
| 10-01 | 拘 | `manu·` → `man·` |
| 10-16 | 豎 | `臤:` → `firm:` |

### 13-74 冒 cross-reference disposition

The four archived keys are present at 05-37: 冒 `mawH, mək`,
and 媢, 帽 and 瑁 `mawH`. Eight of nine historical surfaces
match those graph–reading sets. The ninth is an 冒 heading with
no parsed reading. This confirms placement, not an omission or
a separate decision on Schuessler's two printed K. 1062 tables.

### 區 and 禺 closeout

The closed entries bring the book to 7,138 parsed occurrences.
The original comparison is 727 exact, 122 display-only and 63
different reading sets. 敺 now includes the `quwX` ‘strike’
reading attested as a spelling of 毆 at 烏后切. The 27 archived
區 presentations and 24 禺 presentations have been checked;
neither series contributes a frozen proposal key.

### 25-35 耎 restoration and 10-31 需 placements

The book now has 7,150 parsed occurrences across 924 series.
The original comparison is unchanged. The frozen keys are now
5,563 exact, 50 partial, eight different, and 856 without parsed
readings at the same series. At 25-35 seven keys match exactly
(㨎, 渜, 煗, 瑌, 耎, 蝡 and 輭), and 偄 preserves `nwanH`
while adding `ñiwenX`. At 10-31, 瓀 and 蠕 match the archived
reading sets; 擩 retains the archived `ñiwet` with four additional
readings. These three flags remain in the literal benchmark
as cross-series placements, not omissions.

The bounded 耎 closeout adds another 19 direct graphs, for
7,169 parsed occurrences overall and 28 distinct graphs in 25-35.
Those additions do not change the frozen proposal counts or the
original comparison.

### 36-02 敢/嚴 restoration and closeout

The book has 7,198 parsed occurrences across 925 series. The
original comparison is unchanged. The frozen keys are now
5,569 exact, 51 partial, nine different, and 848 without parsed
readings at the same series. At 36-02 six meet their archived
reading sets (敢, 矙, 嚴, 儼, 巖, 玁); 闞 retains `khamH`
but has the independently attested departing `xaemH`, not
the three archived rising forms; 𠪚 uses NWH `ṅim` for
Baxter `ngim` and incorporates the additional `thamX` and
`khamX` witnesses. 夏, 廈 and 厦 match at 01-15 rather than
36-02. Of the 26 historical surfaces, 17 have the same
readings with display differences, five have same-series
reading differences, and four have other-series placements.

### 10-31 需 closeout

The book has 7,211 parsed occurrences across 925 series. The
original comparison is unchanged. The frozen keys are now
5,567 exact, 53 partial, nine different, and 848 without parsed
readings at the same series. Eight of the ten 10-31 curation
keys match exactly. 濡 and 臑 are partial only because they
retain their archived readings while adding independent
attestations. Of the 11 historical surfaces, nine differ
only in display, and two have
expanded reading sets. The three 25-35 keys already placed
here still have their archived readings; 蠕 now has additional
open and nasal-final readings attested in the Jiyun.

### 30-18 through 30-20: separate the two 勿 entries

The book has 7,247 parsed occurrences across 928 series.
The original comparison is unchanged. The frozen keys are now
5,581 exact, 53 partial, ten different, and 833 without parsed
readings at the same series. At 30-18 all four frozen keys
match, and all eight archived surfaces differ only in display.
At 30-19 the sole matching key is the prohibitive 勿; the other
nine duplicate keys are placements, not nine missing graphs.
Its 47 archived surfaces yield three display-only cases and 44
other-series placements. At 30-20 nine keys match; the tenth
archives `mwət` for 歾, retained at 30-18 for ‘die’. The
separate later `miunX` at 30-20 is a spelling of 刎.
The 21 archived surfaces at 30-20 yield 16 display-only
cases and five same-series reading differences.

### 25-13 奐 placements in the present 23-12 block

All eight frozen keys match at 23-12: 奐, 渙 and 煥 `hwanH`;
寏 `ḫwan`; 換 `ḫwanH`; 敻 `hwenH` and `hyiweṅH`;
讂 `hwenH`; and 瓊 `gyiweṅ`. Of 17 archived surfaces,
16 match graph and reading sets at that placement. The
remaining 奐 surface is a heading without a parsed reading.
These are not missing words. This check does not resolve
Schuessler's distinction between the graphic and rhyme groups
in the two K. 167 tables.

### 29-30 節 and the five 05-26 placements

The book has 7,263 parsed occurrences across 929 series.
The original comparison remains 727 exact, 122 display-only
and 63 different reading sets. The frozen curation keys are
5,584 exact, 54 partial, ten different, and 829 without parsed
readings in the archived series. At 29-30, three keys match
exactly and 楖 keeps its archived `tṣit` alongside independently
attested `tsit` and `tsik`. 即, 堲, 蝍, 䳭 and 卽 all match
at 05-26, the last with both `tsik` and `tsit`. Of the 17
archived surfaces, 11 are cross-series placements, three
differ only in display, and three have reading-set differences.

### 38-27 侵 and the 0661a encoding error

The book has 7,287 parsed occurrences across 930 series.
The original comparison is unchanged. The frozen curation keys
are 5,591 exact, 55 partial, ten different, and 821 without
parsed same-series readings. Seven of the nine 38-27 keys
match exactly. 浸 retains `tsimH` and gains independent
level `tshim`. The remaining key is the unrelated code point
𠎶, not an omitted reading of 𠬶. Of ten archived surfaces,
five differ only in display, three have reading-set differences,
and two show the excluded code-point error.

### 26-16 屖 and 26-33 犀: reciprocal placements

The book has 7,301 parsed occurrences across 932 series.
The original comparison is unchanged. The frozen curation keys
are 5,597 exact, 57 partial, ten different, and 813 without
parsed same-series readings. At 26-16, five of eight keys
are exact, 遟 and 遲 retain their archived readings with
additions, and 犀 matches at 26-33. At 26-33, 犀 is exact
and 墀, 穉 and 遲 retain their archived readings at 26-16.
Of 24 archived surfaces across the two headings, 12 differ
only in display, four differ in reading sets, and eight are
cross-series placements.

### Placement-only review: 26-32 屖 and 27-20 虫

The four 26-32 keys are already present at 26-16. 屖, 稺
and 𦃘 match exactly; 遟 also has its separately attested
departing reading. All eight archive surfaces are cross-series
placements. In 27-20 the five keys 虫 `ḍiuwṅ`, 融 `yuwṅ`,
蟲 `ḍiuwṅ`, 赨 `dəwṅ`, and 𢥞 `dəwṅ` match 15-07;
all eight archive surfaces are cross-series placements. The
printed 27-20 is instead 虫 ‘snake’, explicitly compared
with 27-19 虺. Its rising reading is not one of these five
archived keys and still needs canonical treatment.

### Original reading-set differences: additions versus replacements

Of the 63 original reading-set flags, 58 still have every
original reading on one canonical occurrence of the same
graph expression in the same series. Compare occurrences at
the original parent path first when it still exists; do not
pool readings from different occurrences of a graph.
These 58 are expanded reading sets, not lost readings:

| Series | Expanded sets |
|---|---:|
| 01-01 古 | 12 |
| 01-43 予 | 5 |
| 01-57 且 | 9 |
| 10-10 區 | 2 |
| 18-01 可 | 9 |
| 18-04 加 | 1 |
| 18-09 它 | 16 |
| 18-15 沙 | 3 |
| 19-01 戈 | 1 |

The other five are accounted for individually. In 18-01,
呵 and 訶 replace inherited `ḫa` with `ha`: 虎何切 is
曉, and Mand2MC agrees. 呵 additionally has the independent
departing 呼箇切. In 18-09 the original parse associates
`tha` with 地; 託何切 and Mand2MC assign it to 他.
Likewise the original parse associates `・uw` with 饇
in 10-10, but Mand2MC and the original comment identify
樞. In 19-22, `swaeX` and `swaX` for 瑣 both represent
the same 蘇果切 witness; only `swaX` is displayed. None
of these five is an unaccounted-for reading loss.

### 26-10 癸: checked horse reading and separate water witnesses

The book has 7,322 parsed occurrences across 933 series.
The original comparison is unchanged. The frozen curation keys
are 5,603 exact, 58 partial, ten different, and 806 without
parsed same-series readings. Six of seven 癸 keys match
exactly; 騤 keeps `giwiy` and adds `kwet` at 古穴切,
distinct from `khwet` at 苦穴切 for 闋. Of nine archived
surfaces, eight differ only in display and one has an expanded
reading set. The restored heading accounts for seven formerly
unadjudicated no-reading flags, leaving 725 across unclosed
series after the documented placement-only dispositions.

### 26-26 妻: exact roost spellings and the 26-27 climb variant

The book has 7,337 parsed occurrences across 934 series.
The original comparison is unchanged. The frozen curation keys
are 5,607 exact, 60 partial, ten different, and 800 without
parsed same-series readings. Four of seven 妻 keys match
exactly, 淒 and 緀 retain their archived readings with additions,
and 𨹷 has its level `tsey` at 26-27. Its archived `tseyH`
is not established on exact 𨹷: the departing group attests
隮 and 躋. Of 14 surfaces, eight differ only in display,
four have expanded reading sets, and two are cross-series
placements. There are 718 unadjudicated no-reading flags
after the documented placement-only dispositions.

### 36-21 㦰/韱: exact proposal keys and differentiated rain witnesses

The book has 7,361 parsed occurrences across 935 series.
The original comparison is unchanged. The frozen curation keys
are 5,614 exact, 60 partial, ten different, and 793 without
parsed same-series readings. All seven 36-21 keys match
exactly, and all 12 archived surfaces differ only in display.
The restored 𩃔 and 𩆷 preserve distinct graphic and reading
evidence. The wetting words 漸 and 湛 remain at 36-22 and
38-11. The placement-adjusted queue has 711 unadjudicated
same-series no-reading flags.

### 27-19/27-20 虺 and 虫: distinguish the snake and insect readings

The book has 7,364 parsed occurrences across 937 series. The
original comparison is unchanged. The frozen curation keys are
5,615 exact, 60 partial, 11 different, and 791 without parsed
same-series readings. The one frozen 27-19 key is exact, with
two display-only variants. All five archived 27-20 keys match
at 15-07; seven of the eight surfaces are flagged as cross-series
and one as a same-series reading change. In particular, 虫 at
27-20 now has the printed snake reading `hiwɨyX`, while the insect
reading `ḍiuwṅ` remains at 15-07. The placement-adjusted queue
has 710 unadjudicated same-series no-reading flags.

### 24-48 般: retain the three head readings

The book has 7,383 parsed occurrences across 938 series.
The original comparison is unchanged. The frozen curation keys
are 5,620 exact, 61 partial, 11 different, and 785 without
parsed same-series readings. Five 24-48 keys match exactly.
般 retains archived `ban` and `pan` and adds `paen`, the
army-returning word. Five historical surfaces differ only in
display and one has this expanded reading set. The placement-adjusted
queue has 704 unadjudicated same-series no-reading flags.

### 24-55 卞/弁: distinguish the cap and the clapping, sweeping and flying words

The book has 7,405 parsed occurrences across 939 series.
The original comparison is unchanged. The frozen curation keys
are 5,622 exact, 65 partial, 11 different, and 779 without
parsed same-series readings. Two 24-55 keys match exactly.
拚, 抃, 笲 and 犿 preserve the archived readings with
additions. Four historical surfaces differ only in display;
eight have expanded reading sets. The placement-adjusted queue
has 698 unadjudicated same-series no-reading flags.

### 24-57 㒼: distinguish the tree and resin readings of 樠

The book has 7,423 parsed occurrences across 940 series.
The original comparison is unchanged. The frozen curation keys
are 5,628 exact, 65 partial, 11 different, and 773 without
parsed same-series readings. All six 24-57 keys match exactly.
Seven historical surfaces differ only in display. Three are flagged
as reading differences because the ordered surface key changes:
two for 樠 and one for 懣. Each retains the same unordered
reading set on one canonical occurrence. The placement-adjusted
queue has 692 unadjudicated same-series no-reading flags.

### 28-09 畏: preserve exact mountain and water-bend witnesses

The book has 7,446 parsed occurrences across 941 series.
The original comparison is unchanged. The frozen curation keys
are 5,632 exact, 67 partial, 11 different, and 767 without
parsed same-series readings. Four 28-09 keys match exactly.
㟪 retains its two rising readings and gains two independently
attested Jiyun level readings. 隈 retains its archived level
reading and gains the Guangyun's departing 烏繢切. Nine
historical surfaces differ only in display; four have expanded
readings. The placement-adjusted queue has 686 unadjudicated
same-series no-reading flags.

### 30-13 孛: retain separate portent, growth and disorder readings

The book has 7,474 parsed occurrences across 942 series.
The original comparison is unchanged. The frozen curation keys
are 5,635 exact, 70 partial, 11 different, and 761 without
parsed same-series readings. 勃, 浡 and 綍 match exactly. 孛,
悖 and 誖 retain their archived readings and each gains a
distinct attestation. Six historical surfaces differ only in
display and six have expanded reading sets, not just reordered
readings. The placement-adjusted queue has 680 unadjudicated
same-series no-reading flags.

### 14-14 𧶠: the active-series flag is a head spelling, not a missing reading

The archive copied exact 賣 `yuwk` from Mand2MC's K. 1023a
row. The current head 𧶠 carries the same reading and the same
source identifier. The [Ministry of Education variant dictionary](https://dict.variants.moe.edu.tw/dictView.jsp?ID=104325&la=1)
distinguishes the *Shuowen* 𧷏 ‘peddle’ at 余六切 (read like 育)
from 賣 ‘sell’. The Guangyun attests the latter at 莫懈切,
corresponding to Mand2MC `meaH`, preserved at 18-03. Four
historical surfaces are flagged because the literal archived
賣 matches only that different word. The frozen benchmark is
unchanged; of the 680 placement-adjusted flags, this was the
only one in an active series. The remaining 679 are in inactive
series. The wider 14-14 series review is not closed by this decision.

### 30-16 巿: retain the three 肺 readings but distinguish their senses

The book has 7,497 parsed occurrences across 943 series.
The original comparison is unchanged. The frozen curation keys
are 5,638 exact, 73 partial, 11 different, and 755 without
parsed same-series readings. 巿, 旆 and 肺 match exactly;
芾, 㤄 and 沛 retain their readings with additions. Of twelve
historical surfaces, four are display-only differences and six
have new readings. The other two are the same three readings of
肺 reordered so that the lung reading comes first. After the
four placement-only groups and the adjudicated 14-14 head-graph
flag, 673 same-series no-reading flags remain unadjudicated.

### 31-10 兀: retain exact variants without moving their comparanda

The book has 7,512 parsed occurrences across 944 series.
The original comparison is unchanged. The frozen curation keys
are 5,643 exact, 74 partial, 11 different, and 749 without
parsed same-series readings. Five 31-10 keys match exactly;
扤 retains the 五忽切 reading and gains 魚厥切. Five historical
surfaces differ only in display; the sixth expands 扤.
The four placement-only groups and the adjudicated 14-14
head-graph flag leave 667 unadjudicated same-series no-reading flags.

### 32-28 人/仁/年/千: distinguish the three rhyme-book groups

The book has 7,530 parsed occurrences across 945 series.
The original comparison is unchanged. The frozen curation keys
are 5,648 exact, 75 partial, 11 different, and 743 without
parsed same-series readings. Five 32-28 keys match exactly;
芊 retains 蒼先切 and gains the separately glossed 倉甸切.
Nine historical surfaces differ only in display; the two 芊
surfaces have expanded readings. After the placement-only groups
and the adjudicated 14-14 head-graph flag, 661 same-series
no-reading flags remain unadjudicated.

### 35-04 劦: separate the two readings of 脅 and the linked 搚 spellings

The book has 7,546 parsed occurrences across 946 series.
The original comparison is unchanged. The frozen curation keys
are 5,653 exact, 76 partial, 11 different, and 737 without
parsed same-series readings. Five 35-04 keys match exactly;
脅 retains the checked reading and gains the separately glossed
departing 許欠切. Eight historical surfaces differ only in
display; the two 脅 surfaces gain a reading. The audited
placement and head-graph dispositions leave 655 unadjudicated
same-series no-reading flags.

### 36-10 猒/厭: distinguish level contentment, departing satiety and checked pressure

The book has 7,560 parsed occurrences across 947 series.
The original comparison is unchanged. The frozen curation keys
are 5,656 exact, 79 partial, 11 different, and 731 without
parsed same-series readings. 猒, 檿 and 壓 match exactly.
厭 gains the departing satiety reading, 饜 gains level
satiety, and 擪 gains the checked reading. Of ten historical
surfaces, five differ only in display and five gain a reading.
The placement and head-graph dispositions leave 649 unadjudicated
same-series no-reading flags.

### 37-12 習: distinguish the 𦐇 family and preserve exact checked readings

The book has 7,583 parsed occurrences across 948 series.
The original comparison is unchanged. The frozen curation keys
are 5,658 exact, 83 partial, 11 different, and 725 without
parsed same-series readings. 習 and 槢 match exactly; 謵, 熠, 褶
and 慴 retain their archived readings with additions. Of twelve
historical surfaces, four differ only in display and eight gain
readings. The placement and head-graph dispositions leave 643
unadjudicated same-series no-reading flags.

### 38-24 念: keep the dental-final and labial-final witnesses separate

The book has 7,601 parsed occurrences across 949 series.
The original comparison is unchanged. The frozen curation keys
are 5,662 exact, 85 partial, 11 different, and 719 without
parsed same-series readings. 念, 稔, 腍 and 敜 match exactly.
淰 and 諗 retain their archived readings and gain attested
readings. Four historical surfaces differ only in display;
the other two gain readings. The placement and head-graph
dispositions leave 637 unadjudicated same-series no-reading flags.

### 38-29 參: retain five head readings and keep 𥤇 under 篸

The book has 7,636 parsed occurrences across 950 series.
The original comparison is unchanged. The frozen curation keys
are 5,666 exact, 87 partial, 11 different, and 713 without
parsed same-series readings. 驂, 慘, 糝 and 摻 match exactly;
參 and 槮 retain their inherited readings with additions. Of
twelve historical surfaces, eight differ only in display and
four gain readings. The placement and head-graph dispositions
leave 631 unadjudicated same-series no-reading flags.

### 23-28 辡: distinguish interior components and the bridle-strap word

The book has 7,648 parsed occurrences across 951 series.
The original comparison is unchanged. The frozen curation keys
are 5,669 exact, 89 partial, 11 different, and 708 without
parsed same-series readings. 辧, 辯 and 辦 match exactly.
辡 and 辨 retain their inherited readings and gain witnesses.
Of nine historical surfaces, six differ only in display and
three gain readings. The placement and head-graph dispositions
leave 626 unadjudicated same-series no-reading flags.

### 24-32 連: distinguish lotus fruit, the county name, and the two 僆 readings

The book has 7,666 parsed occurrences across 952 series.
The original comparison is unchanged. The frozen curation keys
are 5,672 exact, 89 partial, 13 different, and 703 without
parsed same-series readings. 連, 漣 and 璉 match exactly
and their three historical surfaces differ only in display.
The two differing reading sets reflect explicit source-based
corrections: 蓮 `lien` becomes `len` and `lienX` with distinct
glosses; 僆 `ljenH` becomes `lenH` and `lienX`. The placement
and head-graph dispositions leave 621 unadjudicated same-series
no-reading flags.

### 25-03 貫/串: distinguish the two piercing readings, custom, and drawing a bow

The book has 7,682 parsed occurrences across 953 series.
The original comparison is unchanged. The frozen curation keys
are 5,676 exact, 90 partial, 13 different, and 698 without
parsed same-series readings. 摜, 慣, 串 and 患 match exactly;
貫 retains all three archived readings and gains the Jiyun's
烏關切 bow word. Eight historical surfaces differ only in
display and two gain the bow reading. The placement and
head-graph dispositions leave 616 unadjudicated same-series
no-reading flags.

### 25-16 丸: distinguish pellets, coating, and the clerical 丮 spelling

The book has 7,694 parsed occurrences across 954 series.
The original comparison is unchanged. The frozen curation keys
are 5,679 exact, 92 partial, 13 different, and 693 without
parsed same-series readings. 紈, 芄 and 𤴯 match exactly;
丸 and 骫 retain their archived readings and each gains a
distinct Jiyun reading. Six historical surfaces differ only
in display and four gain a reading. The placement and head-graph
dispositions leave 611 unadjudicated same-series no-reading flags.

### 25-29 㕣/兗: distinguish the two headwords and keep exact variant spellings

The book has 7,706 parsed occurrences across 955 series.
The original comparison is unchanged. The frozen curation keys
are 5,684 exact, 92 partial, 13 different, and 688 without
parsed same-series readings. All five 㕣, 沿, 鉛, 兗 and 船 keys
match exactly. The 14 historical surfaces differ only in display.
The placement and head-graph dispositions leave 606 unadjudicated
same-series no-reading flags.

### 25-43 算: separate counting rods, the count word, and the received compounds

The book has 7,721 parsed occurrences across 956 series.
The original comparison is unchanged. The frozen curation keys
are 5,688 exact, 93 partial, 13 different, and 683 without
parsed same-series readings. 匴, 篹, 纂 and 篡 match exactly.
算 retains both archived readings and gains the Jiyun’s 緒纂
and 須兗 readings. Twelve historical surfaces differ only in
display and three expand. The placement and head-graph dispositions
leave 601 unadjudicated same-series no-reading flags.

### 26-08 几: retain both 机 readings and distinguish exact variants

The book has 7,731 parsed occurrences across 957 series.
The original comparison is unchanged. The frozen curation keys
are 5,692 exact, 94 partial, 13 different, and 678 without
parsed same-series readings. 几, 肌, 𩨒 and 飢 match exactly.
机 retains 居履切 and gains the separately attested 居夷切
tree word. Ten historical surfaces differ only in display and
two expand. The placement and head-graph dispositions leave 596
unadjudicated same-series no-reading flags.

### 26-12 医/殹: separate the weapon case and the medical word

The book has 7,749 parsed occurrences across 958 series.
The original comparison is unchanged. The frozen curation keys
are 5,696 exact, 95 partial, 13 different, and 673 without
parsed same-series readings. 医, 殹, 翳 and 鷖 match exactly.
繄 retains its level reading and gains 於計切. Six historical
surfaces differ only in display and two expand. The placement
and head-graph dispositions leave 591 unadjudicated same-series
no-reading flags.

### 26-23 豊/禮: distinguish the ritual vessel from 豐 and the exact 體 spellings

The book has 7,759 parsed occurrences across 959 series.
The original comparison is unchanged. The frozen curation keys
are 5,701 exact, 95 partial, 13 different, and 668 without
parsed same-series readings. All five frozen 豊-family keys
for 豊, 禮, 醴, 鱧 and 體 match exactly. The six historical
surfaces differ only in display. The placement and head-graph
dispositions leave 586 unadjudicated same-series no-reading flags.

### 27-05 衣/依/哀: distinguish the garment, screen and grief readings

The book has 7,771 parsed occurrences across 960 series.
The original comparison is unchanged. The frozen curation keys
are 5,705 exact, 96 partial, 13 different, and 663 without
parsed same-series readings. 衣, 依, 哀 and 偯 match exactly;
扆 retains its rising reading and gains a level one. Five
historical surfaces differ only in display and two expand.
The placement and head-graph dispositions leave 581 unadjudicated
same-series no-reading flags.

### 27-18 𢼸/微/徽: retain the two reading groups and the voiceless branch

The book has 7,786 parsed occurrences across 961 series.
The original comparison is unchanged. The frozen curation keys
are 5,709 exact, 97 partial, 13 different, and 658 without
parsed same-series readings. 𢼸, 微, 媺 and 徽 match exactly;
薇 retains 無非 and gains 武悲. Six historical surfaces differ
only in display and two expand. The placement and head-graph
dispositions leave 576 unadjudicated same-series no-reading flags.

### 29-10 彗/篲: separate the broom, sun-drying and snow words

The book has 7,807 parsed occurrences across 962 series.
The original comparison is unchanged. The frozen curation keys
are 5,713 exact, 98 partial, 13 different, and 653 without
parsed same-series readings. 篲, 嘒, 慧 and 譿 match exactly;
彗 retains its inherited readings and gains 于歲. Five
historical surfaces differ only in display and one expands.
The placement and head-graph dispositions leave 571 unadjudicated
same-series no-reading flags.

### 29-28 二: restore the numeral spellings and the 貳 branch

The book has 7,815 parsed occurrences across 963 series.
The original comparison is unchanged. The frozen curation keys
are 5,718 exact, 98 partial, 13 different, and 648 without
parsed same-series readings. 二, 弍, 貳, 樲 and 膩 match
exactly. All 14 historical surfaces differ only in display.
The placement and head-graph dispositions leave 566 unadjudicated
same-series no-reading flags.

### 31-01 骨: distinguish the three bird and 滑 readings

The book has 7,839 parsed occurrences across 964 series.
The original comparison is unchanged. The frozen curation keys
are 5,721 exact, 100 partial, 13 different, and 643 without
parsed same-series readings. 骨, 鶻 and 猾 match exactly.
搰 adds the Guangyun's 戶骨 and 滑 adds 古忽 and 戶骨.
Six historical surfaces differ only in display and four expand.
The placement and head-graph dispositions leave 561 unadjudicated
same-series no-reading flags.

### 31-05 胃: keep departing and checked wind readings distinct

The book has 7,859 parsed occurrences across 965 series.
The original comparison is unchanged. The frozen curation keys
are 5,726 exact, 100 partial, 13 different, and 638 without
parsed same-series readings. All five 胃 keys match exactly;
six historical surfaces differ only in display. The placement
and head-graph dispositions leave 556 unadjudicated flags.

### 34-09 困: distinguish the threshold and bundling readings

The book has 7,872 parsed occurrences across 966 series.
The original comparison is unchanged. The frozen curation keys
are 5,729 exact, 102 partial, 13 different, and 633 without
parsed same-series readings. 困, 悃 and 稇 match exactly;
梱 and 捆 have additional readings. Six historical surfaces
differ only in display and four expand. The placement and
head-graph dispositions leave 551 unadjudicated flags.

### 34-19 春: keep the received 春 compounds distinct from 屯

The book has 7,888 parsed occurrences across 967 series.
The original comparison is unchanged. The frozen curation keys
are 5,732 exact, 104 partial, 13 different, and 628 without
parsed same-series readings. Three 春 keys match exactly;
春 and 鬊 expand. Six historical surfaces differ only in
display and four expand. The placement and head-graph
dispositions leave 546 unadjudicated flags.

### 35-02 甲: separate signing, fencing, and checking

The book has 7,919 parsed occurrences across 968 series.
The original comparison is unchanged. The frozen curation keys
are 5,736 exact, 105 partial, 13 different, and 623 without
parsed same-series readings. 甲, 匣, 柙 and 狎 match
exactly; 押 expands with 古狎 and 轄甲. Sixteen historical
surfaces differ only in display and four expand. The placement
and head-graph dispositions leave 541 unadjudicated flags.

### 35-13 聶: distinguish the surname and whispering readings

The book has 7,941 parsed occurrences across 969 series.
The original comparison is unchanged. The frozen curation keys
are 5,737 exact, 109 partial, 13 different, and 618 without
parsed same-series readings. 躡 matches exactly; 聶, 讘,
懾 and 攝 have additional readings. Two historical surfaces
differ only in display and eight expand. The placement and
head-graph dispositions leave 536 unadjudicated flags.

### 35-15 妾: separate ritual spellings from the ordinary words

The book has 7,956 parsed occurrences across 970 series.
The original comparison is unchanged. The frozen curation keys
are 5,739 exact, 112 partial, 13 different, and 613 without
parsed same-series readings. 妾 and 踥 match exactly; 接,
椄 and 翣 expand. Two historical surfaces differ only in
display and three expand. The placement and head-graph
dispositions leave 531 unadjudicated flags.

### 36-23 毚: preserve the two rhymes and the exact sluice form

The book has 7,975 parsed occurrences across 971 series.
The original comparison is unchanged. The frozen curation keys
are 5,742 exact, 114 partial, 13 different, and 608 without
parsed same-series readings. 毚, 讒 and 鑱 match exactly;
欃 and 儳 expand. Three historical surfaces differ only in
display and twelve expand. The placement and head-graph
dispositions leave 526 unadjudicated flags.

### 36-27 犯: keep the exact cart, cup and insect spellings

The book has 7,985 parsed occurrences across 972 series.
The original comparison is unchanged. The frozen curation keys
are 5,746 exact, 115 partial, 13 different, and 603 without
parsed same-series readings. 犯, 𨊠, 範 and 范 match
exactly; 氾 expands. Five historical surfaces differ only
in display and one expands. The placement and head-graph
dispositions leave 521 unadjudicated flags.

### 37-05 邑: distinguish the small rhymes and later odor spellings

The book has 7,999 parsed occurrences across 973 series.
The original comparison is unchanged. The frozen curation keys
are 5,748 exact, 118 partial, 13 different, and 598 without
parsed same-series readings. 邑 and 悒 match exactly;
挹, 浥 and 唈 expand. Four historical surfaces differ
only in display and six expand. The placement and head-graph
dispositions leave 516 unadjudicated flags.

### 38-19 稟: keep the granary, rations and cold words distinct

The book has 8,012 parsed occurrences across 974 series.
The original comparison is unchanged. The frozen curation keys
are 5,752 exact, 119 partial, 13 different, and 593 without
parsed same-series readings. 稟, 禀, 廩 and 懍 match
exactly; 凜 expands. Eight historical surfaces differ only
in display and two expand. The placement and head-graph
dispositions leave 511 unadjudicated flags.

### 23-26 臱: separate the 臱 and 邊 branches and their witnesses

The book has 8,033 parsed occurrences across 975 series.
The original comparison is unchanged. The frozen curation keys
are 5,755 exact, 120 partial, 13 different, and 589 without
parsed same-series readings. 臱, 櫋 and 邊 match exactly;
籩 expands. Three historical surfaces differ only in display
and two expand. The placement and head-graph dispositions
leave 507 unadjudicated flags.

### 23-31 面: preserve the opposing senses and exact flour spelling

The book has 8,048 parsed occurrences across 976 series.
The original comparison is unchanged. The frozen curation keys
are 5,758 exact, 121 partial, 13 different, and 585 without
parsed same-series readings. 面, 湎 and 緬 match exactly;
偭 expands. Six historical surfaces differ only in display
and two expand. The placement and head-graph dispositions
leave 503 unadjudicated flags.

### 24-16 言: separate 言 and 斤 spellings in the two small rhymes

The book has 8,059 parsed occurrences across 977 series.
The original comparison is unchanged. The frozen curation keys
are 5,760 exact, 123 partial, 13 different, and 581 without
parsed same-series readings. 言 and 唁 match exactly;
誾 and 狺 expand. Two historical surfaces differ only in
display and six expand. The placement and head-graph
dispositions leave 499 unadjudicated flags.

### 24-19 彥: keep the exact face spellings and the separate smile reading

The book has 8,072 parsed occurrences across 978 series.
The original comparison is unchanged. The frozen curation keys
are 5,763 exact, 124 partial, 13 different, and 577 without
parsed same-series readings. 彥, 諺 and 顏 match exactly;
喭 expands. Three historical surfaces differ only in display
and one expands. The placement and head-graph dispositions
leave 495 unadjudicated flags.

### 24-43 孱: separate the place-name reading and the exact 孨 spelling

The book has 8,080 parsed occurrences across 979 series.
The original comparison is unchanged. The frozen curation keys
are 5,764 exact, 127 partial, 13 different, and 573 without
parsed same-series readings. 轏 matches exactly; 孱, 潺 and
僝 expand. Two historical surfaces differ only in display and
six expand. The placement and head-graph dispositions leave
491 unadjudicated flags.

### 24-45 山: keep the two fish readings and distinguish 仚 from 仙

The book has 8,089 parsed occurrences across 980 series.
The original comparison is unchanged. The frozen curation keys
are 5,767 exact, 128 partial, 13 different, and 569 without
parsed same-series readings. 山, 訕 and 仙 match exactly;
汕 expands. Nine historical surfaces differ only in display
and three expand. The placement and head-graph dispositions
leave 487 unadjudicated flags.

### 25-39 雋: separate the variant spellings with 夋 and 巂

The book has 8,100 parsed occurrences across 981 series.
The original comparison is unchanged. The frozen curation keys
are 5,770 exact, 129 partial, 13 different, and 565 without
parsed same-series readings. 雋, 鐫 and 儁 match exactly;
臇 expands. Nine historical surfaces differ only in display
and three expand. The placement and head-graph dispositions
leave 483 unadjudicated flags.

### 26-04 启/啟: distinguish the received shapes and the joint readings

The book has 8,111 parsed occurrences across 982 series.
The original comparison is unchanged. The frozen curation keys
are 5,772 exact, 131 partial, 13 different, and 561 without
parsed same-series readings. 启 and 啟 match exactly;
綮 and 晵 expand. Three historical surfaces differ only in
display and four expand. The placement and head-graph
dispositions leave 479 unadjudicated flags.

### 26-20 尸: split the moan and excrement readings of 屎

The book has 8,116 parsed occurrences across 983 series.
The original comparison is unchanged. The frozen curation keys
are 5,774 exact, 133 partial, 13 different, and 557 without
parsed same-series readings. 尸 and 鳲 match exactly; 屍
expands, and the excrement reading of 屎 remains at 26-19.
Four historical surfaces differ only in display and four have
a changed reading set. The placement and head-graph dispositions
leave 475 unadjudicated flags.

### 26-31 西: separate the early spellings and the departing 洒 reading

The book has 8,127 parsed occurrences across 984 series.
The original comparison is unchanged. The frozen curation keys
are 5,776 exact, 135 partial, 13 different, and 553 without
parsed same-series readings. 西 and 哂 match exactly;
栖 and 洒 expand. Two historical surfaces differ only in
display and two expand. The placement and head-graph
dispositions leave 471 unadjudicated flags.

### 27-14 眉: keep the exact eyebrow and bamboo spellings

The book has 8,141 parsed occurrences across 985 series.
The original comparison is unchanged. The frozen curation keys
are 5,780 exact, 135 partial, 13 different, and 549 without
parsed same-series readings. 眉, 媚, 楣 and 湄 match exactly.
All four historical surfaces differ only in display. The placement
and head-graph dispositions leave 467 unadjudicated flags.

### 27-17 尾: distinguish co-rhyming food and fire words

The book has 8,151 parsed occurrences across 986 series.
The original comparison is unchanged. The frozen curation keys
are 5,783 exact, 136 partial, 13 different, and 545 without
parsed same-series readings. 尾, 浘 and 𤈦 match exactly;
娓 retains its inherited rising reading and adds three readings.
Six historical surfaces differ only in display and two expand.
The placement and head-graph dispositions leave 463 unadjudicated flags.

### 28-06 褱: keep the collapsing and destroying readings separate

The book has 8,164 parsed occurrences across 987 series.
The original comparison is unchanged. The frozen curation keys
are 5,787 exact, 136 partial, 13 different, and 541 without
parsed same-series readings. 褱, 懷, 壞 and 瓌 match exactly.
Nine historical surfaces differ only in display and three expand.
The placement and head-graph dispositions leave 459 unadjudicated flags.

### 28-12 𠂤: distinguish pursuit, carving and the cap name

The book has 8,181 parsed occurrences across 988 series.
The original comparison is unchanged. The frozen curation keys
are 5,790 exact, 137 partial, 13 different, and 537 without
parsed same-series readings. 𠂤, 縋 and 膇 match exactly;
追 retains its pursuit reading and adds the carving reading.
Five historical surfaces differ only in display and three expand.
The placement and head-graph dispositions leave 455 unadjudicated flags.

### 29-34 四: keep the received numeral and breath readings distinct

The book has 8,189 parsed occurrences across 989 series.
The original comparison is unchanged. The frozen curation keys
are 5,794 exact, 137 partial, 13 different, and 533 without
parsed same-series readings. 四, 駟, 柶 and 泗 match exactly.
All nine historical surfaces differ only in display. The placement
and head-graph dispositions leave 451 unadjudicated flags.

### 30-06 愛: distinguish affection, walking and the breath word

The book has 8,199 parsed occurrences across 990 series.
The original comparison is unchanged. The frozen curation keys
are 5,797 exact, 138 partial, 13 different, and 529 without
parsed same-series readings. 愛, 薆 and 僾 match exactly;
曖 retains its historical reading and adds the Jiyun cut.
Six historical surfaces differ only in display and two expand.
The placement and head-graph dispositions leave 447 unadjudicated flags.

### 30-10 質: distinguish substance, hostage and the stopping word

The book has 8,208 parsed occurrences across 991 series.
The original comparison is unchanged. The frozen curation keys
are 5,800 exact, 139 partial, 13 different, and 525 without
parsed same-series readings. 質, 鑕 and 躓 match exactly.
懫 retains the two frozen anger readings and adds both stopping
readings. Four historical surfaces differ only in display and
four expand. The placement and head-graph dispositions leave
443 unadjudicated flags.

### 31-23 率: retain four readings and distinguish exact 帥 variants

The book has 8,219 parsed occurrences across 992 series.
The original comparison is unchanged. The frozen curation keys
are 5,804 exact, 139 partial, 13 different, and 521 without
parsed same-series readings. 率, 䢦, 蟀 and 膟 match exactly.
Seven historical surfaces differ only in display and two expand.
The placement and head-graph dispositions leave 439 unadjudicated flags.

### 32-18 陳: keep the two exact arranging and array readings

The book has 8,226 parsed occurrences across 993 series.
The original comparison is unchanged. The frozen curation keys
are 5,808 exact, 139 partial, 13 different, and 517 without
parsed same-series readings. 陳, 敶, 陣 and 螴 match exactly.
All eight local historical surfaces differ only in display.
The addition also renumbers the 32-22 申 root, changing
display but not readings. The placement and head-graph
dispositions leave 435 unadjudicated flags.

### 32-19 田: distinguish the field, hunt, domain and vehicle

The book has 8,230 parsed occurrences across 994 series.
The original comparison is unchanged. The frozen curation keys
are 5,812 exact, 139 partial, 13 different, and 513 without
parsed same-series readings. 田, 佃, 畋 and 甸 match exactly.
All eight historical surfaces differ only in display. The placement
and head-graph dispositions leave 431 unadjudicated flags.

### 32-20 引: distinguish exact heads from cited alternate cuts

The book has 8,240 parsed occurrences across 995 series.
The original comparison is unchanged. The frozen curation keys
are 5,813 exact, 142 partial, 13 different, and 509 without
parsed same-series readings. 紖 matches exactly; 引, 靷 and 蚓
are partial because the canonical book adds a second reading
without dropping the old one. Six historical surfaces flag
these additions and two differ only in display. The prior
dispositions leave 427 unadjudicated no-reading flags.

### 32-24 舜: keep the creeping plant and hibiscus readings distinct

The book has 8,249 parsed occurrences across 996 series.
The original comparison is unchanged. The frozen curation keys
are 5,817 exact, 142 partial, 13 different, and 505 without
parsed same-series readings. 舜, 蕣, 瞬 and 瞚 match exactly;
all eight historical surfaces differ only in display. The prior
dispositions leave 423 unadjudicated no-reading flags.

### 32-29 晉: keep the exact 仙 cuts apart from inherited 真

The book has 8,257 parsed occurrences across 997 series.
The original comparison is unchanged. The frozen curation keys
are 5,820 exact, 143 partial, 13 different, and 501 without
parsed same-series readings. 晉, 搢 and 縉 match exactly;
戩 is partial because the exact 即淺 reading joins the
inherited reading. Two historical surfaces flag this addition
and six differ only in display. The prior dispositions leave
419 unadjudicated no-reading flags.

### 32-35 卂: distinguish flight, angling, speed and sprinkling

The book has 8,266 parsed occurrences across 998 series.
The original comparison is unchanged. The frozen curation keys
are 5,822 exact, 145 partial, 13 different, and 497 without
parsed same-series readings. 訊 and 䒖 match exactly; 卂 and 迅
are partial because each adds an exact Guangyun reading.
Two local historical surfaces flag the additions and two differ
only in display. The prior dispositions leave 415 unadjudicated
no-reading flags.

### 32-36 信: distinguish the sincerity word and the spelling of 伸

The book has 8,269 parsed occurrences across 999 series.
The original comparison is unchanged. The frozen curation keys
are 5,822 exact, 146 partial, 13 different, and 496 without
parsed same-series readings. 信 is partial because the level
reading joins the retained departing reading; the one local
historical surface flags that addition. The prior dispositions
leave 414 unadjudicated no-reading flags.

### 32-37 甡: distinguish doubled 生 from the same-rhyme graphs

The book has 8,270 parsed occurrences across 1,000 series.
The original comparison is unchanged. The frozen curation keys
are 5,823 exact, 146 partial, 13 different, and 495 without
parsed same-series readings. 甡 matches exactly; the one
historical surface differs only in display. The prior
dispositions leave 413 unadjudicated no-reading flags.

### 33-12 𡱂 and 殿: distinguish exact body readings and the two 殿 cuts

The book has 8,281 parsed occurrences across 1,001 series.
The original comparison is unchanged. The frozen curation keys
are 5,826 exact, 147 partial, 13 different, and 491 without
parsed same-series readings. 臋, 臀 and 殿 match exactly; 𡱂
is partial because the departing body reading joins the retained
level one. One local historical surface flags the addition and
six differ only in display. The prior dispositions leave
409 unadjudicated no-reading flags.

### 33-19 寅: distinguish exact heads, cited cuts and graphic branches

The book has 8,294 parsed occurrences across 1,002 series.
The original comparison is unchanged. The frozen curation keys
are 5,829 exact, 148 partial, 13 different, and 487 without
parsed same-series readings. 寅, 夤 and 演 match exactly; 螾
is partial because the edition adds the level head and the
departing citation to the inherited rising reading. Two local
historical surfaces flag the addition and seven differ only
in display. The prior dispositions leave 405 unadjudicated
no-reading flags.

### 33-22 存: distinguish the enclosure, tree and repetition readings

The book has 8,302 parsed occurrences across 1,003 series.
The original comparison is unchanged. The frozen curation keys
are 5,832 exact, 149 partial, 13 different, and 483 without
parsed same-series readings. 存, 荐 and 洊 match exactly; 栫
is partial because the exact tree reading joins the enclosure
reading. One local historical surface flags the addition and
three differ only in display. The prior dispositions leave
401 unadjudicated no-reading flags.

### 33-28 奔: distinguish the two exact cuts and the rice and drum spellings

The book has 8,310 parsed occurrences across 1,004 series.
The original comparison is unchanged. The frozen curation keys
are 5,835 exact, 150 partial, 13 different, and 479 without
parsed same-series readings. 犇, 餴 and 鼖 match exactly; 奔
is partial because the departing cut joins the level cut. Two
local historical surfaces flag the addition and six differ only
in display. The prior dispositions leave 397 unadjudicated
no-reading flags.

### 34-06 巛: keep the earth and river words and furrow spellings distinct

The book has 8,314 parsed occurrences across 1,005 series.
The original comparison is unchanged. The frozen curation keys
are 5,837 exact, 152 partial, 13 different, and 475 without
parsed same-series readings. 𤰕 and 訓 match exactly; 巛
and 甽 retain their inherited readings and add the independently
attested readings. Three local surfaces flag additions and
four differ only in display. The prior dispositions leave 393
unadjudicated no-reading flags.

### 34-28 孫: separate descent from deference and nest the 遜 spelling

The book has 8,322 parsed occurrences across 1,006 series.
The original comparison is unchanged. The frozen curation keys
are 5,840 exact, 153 partial, 13 different, and 471 without
parsed same-series readings. 蓀, 遜 and 愻 match exactly;
孫 is partial because the departing reading joins the level
reading. Two local surfaces flag the addition and six differ
only in display. The prior dispositions leave 389 unadjudicated
no-reading flags.

### 35-16 疌: retain both 寁 rhymes and classify the exact branches

The book has 8,342 parsed occurrences across 1,007 series.
The original comparison is unchanged. The frozen curation keys
are 5,843 exact, 154 partial, 13 different, and 467 without
parsed same-series readings. 疌, 捷 and 睫 match exactly;
寁 is partial because the rising 子感 cut joins the entering
疾葉 cut. One local surface flags the addition and four
differ only in display. The prior dispositions leave 385
unadjudicated no-reading flags.

### 35-20 乏: separate the exact water reading and cited overturn spelling

The book has 8,358 parsed occurrences across 1,008 series.
The original comparison is unchanged. The frozen curation keys
are 5,846 exact, 155 partial, 13 different, and 463 without
parsed same-series readings. 乏, 窆 and 貶 match exactly;
泛 retains the departing reading and adds the entering cut
and the cited rising reading. Two local surfaces flag additions
and two differ only in display. The prior dispositions leave
381 unadjudicated no-reading flags.

### 36-09 弇: distinguish exact covering cuts and the dark-word vowel

The book has 8,367 parsed occurrences across 1,009 series.
The original comparison is unchanged. The frozen curation keys
are 5,847 exact, 158 partial, 13 different, and 459 without
parsed same-series readings. 渰 matches exactly; 弇, 揜
and 黭 retain their inherited readings and add the exact
rhyme-book values. Eight local historical surfaces flag the
reading changes. The prior dispositions leave 377
unadjudicated no-reading flags.

### 38-02 圅: distinguish the two received branches and exact 涵 cuts

The book has 8,383 parsed occurrences across 1,010 series.
The original comparison is unchanged. The frozen curation keys
are 5,850 exact, 159 partial, 13 different, and 455 without
parsed same-series readings. 圅, 函 and 菡 match exactly;
涵 retains its level reading and adds the rising cut. Four
local surfaces flag reading changes and two differ only in
display. The prior dispositions leave 373 unadjudicated
no-reading flags.

### 38-26 穼: distinguish the annotated flue forms and both 深 derivatives

The book has 8,397 parsed occurrences across 1,011 series.
The original comparison is unchanged. The frozen curation keys
are 5,852 exact, 161 partial, 13 different, and 451 without
parsed same-series readings. 深 and 琛 match exactly; 穼
and 探 retain their inherited readings and add the exact
retroflex and later departing readings, respectively. Two
local surfaces flag additions and two differ only in display.
The prior dispositions leave 369 unadjudicated no-reading flags.

### 23-25 便: distinguish the exact rising tree reading from the comparative form

The book has 8,406 parsed occurrences across 1,012 series.
The original comparison is unchanged. The frozen curation keys
are 5,854 exact, 162 partial, 13 different, and 448 without
parsed same-series readings. 便 and 鞭 match exactly; 楩
retains its inherited readings and adds rising 符善. Two
local surfaces flag the addition and four differ only in
display. The prior dispositions leave 366 unadjudicated
no-reading flags.

### 23-32 丏: distinguish two rising readings from an annotated departing cut

The book has 8,415 parsed occurrences across 1,013 series.
The original comparison is unchanged. The frozen curation keys
are 5,856 exact, 163 partial, 13 different, and 445 without
parsed same-series readings. 眄 and 沔 match exactly; 丏
adds the independent 彌兗 reading without taking the 古太
annotation as a reading of the same word. Four local surfaces
flag reading differences and two change only in display. The
prior dispositions leave 363 unadjudicated no-reading flags.

### 24-03 侃: restore the series head without transferring readings between spellings

The book has 8,420 parsed occurrences across 1,014 series.
The original comparison is unchanged. The frozen curation keys
are 5,859 exact, 163 partial, 13 different, and 442 without
parsed same-series readings. All three local frozen sets
match: 侃, 諐, and 𩱡. Two local surfaces flag reading
differences and four differ only in display. The prior
dispositions leave 360 unadjudicated no-reading flags.

### 24-10 暵/漢: distinguish drying, reverence, and the river word

The book has 8,426 parsed occurrences across 1,015 series.
The original comparison is unchanged. The frozen curation keys
are 5,861 exact, 164 partial, 13 different, and 439 without
parsed same-series readings. 暵 and 漢 match exactly; 熯
adds 人善. Two local surfaces flag a reading difference
and one changes only in display. The prior dispositions leave
357 unadjudicated no-reading flags.

### 24-15 厂/鴈/雁: separate the cliff cuts from the goose spellings

The book has 8,432 parsed occurrences across 1,016 series.
The original comparison is unchanged. The frozen curation keys
are 5,863 exact, 165 partial, 13 different, and 436 without
parsed same-series readings. 鴈 and 雁 match exactly; 厂
adds rising 呼旱. Three local surfaces flag a reading
difference and eight differ only in display. The prior
dispositions leave 354 unadjudicated no-reading flags.

### 24-25 善: retain the exact doublets and voiceless derivative group

The book has 8,447 parsed occurrences across 1,017 series.
The original comparison is unchanged. The frozen curation keys
are 5,866 exact, 165 partial, 13 different, and 433 without
parsed same-series readings. 善, 膳 and 繕 match exactly.
Seven local surfaces differ only in display. The prior
dispositions leave 351 unadjudicated no-reading flags.

### 24-26 展: separate the turning and mill words and keep all three 蹍 cuts

The book has 8,457 parsed occurrences across 1,018 series.
The original comparison is unchanged. The frozen curation keys
are 5,867 exact, 167 partial, 13 different, and 430 without
parsed same-series readings. 展 matches exactly; 輾 adds its
mill reading and 蹍 adds separate rising and level cuts.
Three local surfaces flag reading differences. The prior
dispositions leave 348 unadjudicated no-reading flags.

### 24-28 廛: distinguish the market graphs and preserve both 纏 cuts

The book has 8,466 parsed occurrences across 1,019 series.
The original comparison is unchanged. The frozen curation keys
are 5,869 exact, 168 partial, 13 different, and 427 without
parsed same-series readings. 廛 and 躔 match; 纏 adds the
departing cut. Three local surfaces differ in readings and
seven in display only. Prior dispositions leave 345
unadjudicated no-reading flags.

### 24-29 衍: preserve the narrow-rhyme cuts and separate the gruel witnesses

The book has 8,473 parsed occurrences across 1,020 series.
The original comparison is unchanged. The frozen curation keys
are 5,871 exact, 169 partial, 13 different, and 424 without
parsed same-series readings. 衍 and 愆 match exactly; 餰 adds
its Jiyun cut. Seven local surfaces differ in readings and
three in display only. Prior dispositions leave 342
unadjudicated no-reading flags.

### 24-38 扇: separate door leaf and fanning and keep the departing derivatives

The book has 8,479 parsed occurrences across 1,021 series.
The original comparison is unchanged. The frozen curation keys
are 5,872 exact, 171 partial, 13 different, and 421 without
parsed same-series readings. 傓 matches; 扇 and 煽 add
readings. Six local surfaces differ in readings and three
in display only. Prior dispositions leave 339 unadjudicated
no-reading flags.

### 24-40 𣦼: distinguish the piercing, eating, grain and mourning-food words

The book has 8,491 parsed occurrences across 1,022 series.
The original comparison is unchanged. The frozen curation keys
are 5,875 exact, 171 partial, 13 different, and 418 without
parsed same-series readings. 𣦼, 粲 and 餐 match exactly.
Six local surfaces differ only in display. Prior dispositions
leave 336 unadjudicated no-reading flags.

### 24-42 𠨧: separate the migration and immortal spellings and keep both 躚 cuts

The book has 8,502 parsed occurrences across 1,023 series.
The original comparison is unchanged. The frozen curation keys
are 5,878 exact, 171 partial, 13 different, and 415 without
parsed same-series readings. 𠨧, 僊 and 遷 match exactly.
Six local surfaces differ only in display. Prior dispositions
leave 333 unadjudicated no-reading flags.

### 24-44 散: separate bamboo, tears, sleet and dwelling

The book has 8,515 parsed occurrences across 1,024 series.
The original comparison is unchanged. The frozen curation keys
are 5,881 exact, 171 partial, 13 different, and 412 without
parsed same-series readings. 散, 潸 and 霰 match exactly.
Four local surfaces differ in readings and six in display
only. Prior dispositions leave 330 unadjudicated no-reading flags.

### 24-50 棥/樊: distinguish the fence, harness and climbing words

The book has 8,524 parsed occurrences across 1,025 series.
The original comparison is unchanged. The frozen curation keys
are 5,883 exact, 172 partial, 13 different, and 409 without
parsed same-series readings. 棥 and 攀 match exactly; 樊 adds
its textual harness reading. Three local surfaces differ in
readings and four in display only. Prior dispositions leave
327 unadjudicated no-reading flags.

### 24-52 緐/繁: distinguish the silk ornament and three readings of 繁

The book has 8,530 parsed occurrences across 1,026 series.
The original comparison is unchanged. The frozen curation keys
are 5,884 exact, 174 partial, 13 different, and 406 without
parsed same-series readings. 蘩 matches exactly; 緐 and 繁
add readings. Four local surfaces differ in readings and
three in display only. Prior dispositions leave 324 unadjudicated
no-reading flags.

### 25-23 段: separate the voiced division word, hammer word and heel patch

The book has 8,539 parsed occurrences across 1,027 series.
The original comparison is unchanged. The frozen curation keys
are 5,887 exact, 174 partial, 13 different, and 403 without
parsed same-series readings. 段, 鍛 and 腶 match exactly.
Three local surfaces differ in readings and six in display
only. Prior dispositions leave 321 unadjudicated no-reading flags.

### 26-07 示: separate the deity and presentation readings and retain both departing 眎 cuts

The book has 8,544 parsed occurrences across 1,028 series.
The original comparison is unchanged. The frozen curation keys
are 5,888 exact, 176 partial, 13 different, and 400 without
parsed same-series readings. 視 matches exactly; 示 and 祁
add readings. Five local surfaces differ in readings. Prior
dispositions leave 318 unadjudicated no-reading flags.

### 27-03 冀: distinguish the place name, the textual verb, and the rice derivative

The book has 8,549 parsed occurrences across 1,029 series.
The original comparison is unchanged. The frozen curation keys
are 5,891 exact, 176 partial, 13 different, and 397 without
parsed same-series readings. 冀, 兾 and 驥 match exactly.
Six local surfaces differ in display only. Prior dispositions
leave 315 unadjudicated no-reading flags.

### 29-06 穴: distinguish the cave and swift-flight graphs and the later bird name

The book has 8,556 parsed occurrences across 1,030 series.
The original comparison is unchanged. The frozen curation keys
are 5,893 exact, 177 partial, 13 different, and 394 without
parsed same-series readings. 穴 and 泬 match exactly; 鴥
adds the 胡決 bird-name reading. One local surface differs
in readings and two in display only. Prior dispositions
leave 312 unadjudicated no-reading flags.

### 29-07 血: distinguish the relief graphs and preserve the separate rubbing reading

The book has 8,563 parsed occurrences across 1,031 series.
The original comparison is unchanged. The frozen curation keys
are 5,895 exact, 178 partial, 13 different, and 391 without
parsed same-series readings. 血 and 恤 match exactly; 卹
adds the rubbing reading. Two local surfaces differ in
readings and four in display only. Prior dispositions leave
309 unadjudicated no-reading flags.

### 29-16 疐: distinguish the fruit stem, obstruction and sneezing

The book has 8,569 parsed occurrences across 1,032 series.
The original comparison is unchanged. The frozen curation keys
are 5,897 exact, 179 partial, 13 different, and 388 without
parsed same-series readings. 疐 and 嚏 match exactly; 懥
adds readings. Four local surfaces differ in readings and
two in display only. Prior dispositions leave 306 unadjudicated
no-reading flags.

### 29-23 栗: reconcile the eighteen written members at 力質

The book has 8,587 parsed occurrences across 1,033 series.
The original comparison is unchanged. The frozen curation keys
are 5,900 exact, 179 partial, 13 different, and 385 without
parsed same-series readings. 栗, 慄 and 瑮 match exactly.
Six local surfaces differ in display only. Prior dispositions
leave 303 unadjudicated no-reading flags.

### 29-25 戾: preserve the two cuts and distinguish the rounded tear reading

The book has 8,596 parsed occurrences across 1,034 series.
The original comparison is unchanged. The frozen curation keys
are 5,903 exact, 179 partial, 13 different, and 382 without
parsed same-series readings. 戾, 悷 and 淚 match exactly.
Six local surfaces differ in display only. Prior dispositions
leave 300 unadjudicated no-reading flags.

### 29-29 疾: collate both 嫉 cuts and distinguish the plant from the creature

The book has 8,607 parsed occurrences across 1,035 series.
The original comparison is unchanged. The frozen curation keys
are 5,905 exact, 180 partial, 13 different, and 379 without
parsed same-series readings. 疾 and 蒺 match exactly;
嫉 adds the departing reading. Two local surfaces differ
in readings and four in display only. Prior dispositions
leave 297 unadjudicated no-reading flags.

### 29-31 七: keep the cut-specific 切 branch and the two readings of 叱

The book has 8,615 parsed occurrences across 1,036 series.
The original comparison is unchanged. The frozen curation keys
are 5,906 exact, 182 partial, 13 different, and 376 without
parsed same-series readings. 七 matches exactly; 叱 and 切
each add a reading. Four local surfaces differ in readings
and three in display only. Prior dispositions leave 294
unadjudicated no-reading flags.

### 29-32 桼: distinguish the lacquer, river name and knee branches

The book has 8,628 parsed occurrences across 1,037 series.
The original comparison is unchanged. The frozen curation keys
are 5,909 exact, 182 partial, 13 different, and 373 without
parsed same-series readings. 桼, 漆 and 膝 match exactly.
Six local surfaces differ in display only. Prior dispositions
leave 291 unadjudicated no-reading flags.

### 29-39 畀: preserve exact 𢌿 and distinguish the 畀 and 鼻 descendants

The book has 8,639 parsed occurrences across 1,038 series.
The original comparison is unchanged. The frozen curation keys
are 5,912 exact, 182 partial, 13 different, and 370 without
parsed same-series readings. 畀, 鼻 and 淠 match exactly.
One local surface differs in readings and three in display
only. Prior dispositions leave 288 unadjudicated no-reading flags.

### 30-09 豙: retain both boar cuts and distinguish the spice spellings

The book has 8,650 parsed occurrences across 1,039 series.
The original comparison is unchanged. The frozen curation keys
are 5,914 exact, 183 partial, 13 different, and 367 without
parsed same-series readings. 毅 and 藙 match exactly;
豙 adds the 魚記 reading. Two local surfaces differ in
readings and three in display only. Prior dispositions
leave 285 unadjudicated no-reading flags.

### 31-14 對: separate the carriage cuts and competing resentment graphs

The book has 8,661 parsed occurrences across 1,040 series.
The original comparison is unchanged. The frozen curation keys
are 5,916 exact, 184 partial, 13 different, and 364 without
parsed same-series readings. 對 and 轛 match exactly;
懟 adds the later 徒對 witness. One local surface differs
in readings and two in display only. Prior dispositions
leave 282 unadjudicated no-reading flags.

### 31-18 聿: distinguish brush, rule and whole-graph derivatives

The book has 8,672 parsed occurrences across 1,041 series.
The original comparison is unchanged. The frozen curation keys
are 5,919 exact, 184 partial, 13 different, and 361 without
parsed same-series readings. 聿, 律 and 筆 match exactly;
six local surfaces differ in display only. Prior dispositions
leave 279 unadjudicated no-reading flags.

### 32-39 頻: distinguish the riverbank spellings and exact 嚬

The book has 8,683 parsed occurrences across 1,042 series.
The original comparison is unchanged. The frozen curation keys
are 5,921 exact, 184 partial, 14 different, and 358 without
parsed same-series readings. 頻 and 蘋 match exactly; the
comparative `bin` for 嚬 differs from the attested `byin`.
Two local surfaces differ in readings and four in display only.
Prior dispositions leave 276 unadjudicated no-reading flags.

### 34-02 衮/袞: preserve the robe and seedling spellings

The book has 8,689 parsed occurrences across 1,043 series.
The original comparison is unchanged. The frozen curation keys
are 5,924 exact, 184 partial, 14 different, and 355 without
parsed same-series readings. 衮, 袞 and 蔉 match exactly.
Five local surfaces differ in display only. Prior dispositions
leave 273 unadjudicated no-reading flags.

### 34-10 圂: distinguish housing, livestock and turbid water

The book has 8,693 parsed occurrences across 1,044 series.
The original comparison is unchanged. The frozen curation keys
are 5,925 exact, 186 partial, 14 different, and 352 without
parsed same-series readings. 慁 matches; 圂 and 溷 expand.
Two local surfaces differ in readings and one in display only.
Prior dispositions leave 270 unadjudicated no-reading flags.

### 34-22 豚: separate piglet, gait and withdrawal readings

The book has 8,697 parsed occurrences across 1,045 series.
The original comparison is unchanged. The frozen curation keys
are 5,927 exact, 187 partial, 14 different, and 349 without
parsed same-series readings. 𢄉 and 遯 match; 豚 expands.
Four local surfaces differ in readings and two in display only.
Prior dispositions leave 267 unadjudicated no-reading flags.

### 34-27 寸: distinguish the hand and knife spellings

The book has 8,701 parsed occurrences across 1,046 series.
The original comparison is unchanged. The frozen curation keys
are 5,929 exact, 188 partial, 14 different, and 346 without
parsed same-series readings. 寸 and 忖 match; 刌 expands.
Two local surfaces differ in readings and five in display only.
Prior dispositions leave 264 unadjudicated no-reading flags.

### 34-31 隼: distinguish the birds and both exact cuts of 準

The book has 8,707 parsed occurrences across 1,047 series.
The original comparison is unchanged. The frozen curation keys
are 5,930 exact, 190 partial, 14 different, and 343 without
parsed same-series readings. 𣯍 matches; 隼 and 準 expand.
Three local surfaces differ in readings and two in display only.
Prior dispositions leave 261 unadjudicated no-reading flags.

### 34-32 䜭: distinguish the water graphs and the three jade spellings

The book has 8,713 parsed occurrences across 1,048 series.
The original comparison is unchanged. The frozen curation keys
are 5,931 exact, 191 partial, 15 different, and 340 without
parsed same-series readings. 濬 matches; 䜭 expands; 璿 changes
from comparative `zwin` to exact 似宣 `ziwen`. Five local
surfaces differ in readings and two in display only. Prior
dispositions leave 258 unadjudicated no-reading flags.

### 35-09 耴: separate exact ear heads, the gait word and the collar collation

The book has 8,736 parsed occurrences across 1,049 series.
The original comparison is unchanged. The frozen curation keys
are 5,933 exact, 192 partial, 15 different, and 337 without
parsed same-series readings. 輒 and 踂 match; 耴 expands.
Two local surfaces differ in readings and one in display only.
Prior dispositions leave 255 unadjudicated no-reading flags.

### 35-17 臿: separate the spade, needle, and blood-oath cuts

The book has 8,759 parsed occurrences across 1,050 series.
The original comparison is unchanged. The frozen curation keys
are 5,935 exact, 193 partial, 15 different, and 334 without
parsed same-series readings. 插 and 歃 match; 臿 expands.
Two local surfaces differ in readings and four in display only.
Prior dispositions leave 252 unadjudicated no-reading flags.

### 36-04 欠: retain the exact yawn, plant and pit cuts

The book has 8,768 parsed occurrences across 1,051 series.
The original comparison is unchanged. The frozen curation keys
are 5,936 exact, 195 partial, 15 different, and 331 without
parsed same-series readings. 坎 matches; 欠 and 芡 retain
their exact readings but not the unsupported extra transcriptions.
Five local surfaces differ in readings and two in display only.
Prior dispositions leave 249 unadjudicated no-reading flags.

### 37-03 十: separate the juice and county readings of 汁

The book has 8,774 parsed occurrences across 1,052 series.
The original comparison is unchanged. The frozen curation keys
are 5,938 exact, 196 partial, 15 different, and 328 without
parsed same-series readings. 十 and 什 match; 汁 expands.
One local surface differs in readings and two in display only.
Prior dispositions leave 246 unadjudicated no-reading flags.

### 37-06 答: separate the answer and bean heads and their derivatives

The book has 8,790 parsed occurrences across 1,053 series.
The original comparison is unchanged. The frozen curation keys
are 5,940 exact, 197 partial, 15 different, and 325 without
parsed same-series readings. 答 and 荅 match; 嗒 expands.
Two local surfaces differ in readings and two in display only.
Prior dispositions leave 243 unadjudicated no-reading flags.

### 37-10 眔: separate the exact drinking cut and the full 遝 branch

The book has 8,800 parsed occurrences across 1,054 series.
The original comparison is unchanged. The frozen curation keys
are 5,942 exact, 198 partial, 15 different, and 322 without
parsed same-series readings. 眔 and 遝 match; 嚃 expands.
Two local surfaces differ in readings and three in display only.
Prior dispositions leave 240 unadjudicated no-reading flags.

### 38-13 審: separate the exact liquid cut from the later vessel use

The book has 8,809 parsed occurrences across 1,055 series.
The original comparison is unchanged. The frozen curation keys
are 5,943 exact, 199 partial, 16 different, and 319 without
parsed same-series readings. 審 matches; 瀋 expands; 嬸
changes from comparative `syimX` to dictionary `śimX`.
Four local surfaces differ in readings and two in display only.
Prior dispositions leave 237 unadjudicated no-reading flags.

### 23-29 綿: restore both exact silk-floss heads and 矊

The book has 8,812 parsed occurrences across 1,056 series.
The original comparison is unchanged. The frozen curation keys
are 5,945 exact, 199 partial, 16 different, and 317 without
parsed same-series readings. 綿 and 緜 both match. All four
local differences are display-only.
Prior dispositions leave 235 unadjudicated no-reading flags.

### 24-14 焉: distinguish the three exact cuts and their glosses

The book has 8,821 parsed occurrences across 1,057 series.
The original comparison is unchanged. The frozen curation keys
are 5,946 exact, 200 partial, 16 different, and 315 without
parsed same-series readings. 嘕 matches; 焉 partially matches,
with comparative `hien` kept outside its exact inventory.
Three local surfaces differ in readings and three in display only.
Prior dispositions leave 233 unadjudicated no-reading flags.

### 24-18 憲: distinguish the river and running graphs and rising cuts

The book has 8,825 parsed occurrences across 1,058 series.
The original comparison is unchanged. The frozen curation keys
are 5,947 exact, 201 partial, 16 different, and 313 without
parsed same-series readings. 瀗 matches; 憲 expands.
Two local surfaces differ in readings and one in display only.
Prior dispositions leave 231 unadjudicated no-reading flags.

### 24-20 丹: distinguish the cinnabar, banner, and sandalwood spellings

The book has 8,831 parsed occurrences across 1,059 series.
The original comparison is unchanged. The frozen curation keys
are 5,949 exact, 201 partial, 16 different, and 311 without
parsed same-series readings. 丹 and 旃 both match. All six
local differences are display-only.
Prior dispositions leave 229 unadjudicated no-reading flags.

### 24-31 羨: separate coveting, advance, the county and the tomb passage

The book has 8,840 parsed occurrences across 1,060 series.
The original comparison is unchanged. The frozen curation keys
are 5,949 exact, 202 partial, 17 different, and 309 without
parsed same-series readings. 羡 partially matches and 羨 differs
in readings. All seven local surfaces differ in readings.
Prior dispositions leave 227 unadjudicated no-reading flags.

### 24-36 肰/然: distinguish the burning spelling from the particle

The book has 8,851 parsed occurrences across 1,061 series.
The original comparison is unchanged. The frozen curation keys
are 5,951 exact, 202 partial, 17 different, and 307 without
parsed same-series readings. 然 and 燃 both match. Both local
differences are display-only.
Prior dispositions leave 225 unadjudicated no-reading flags.

### 24-37 㞋/赧: separate the soft-hide, blushing, and flute readings

The book has 8,857 parsed occurrences across 1,062 series.
The original comparison is unchanged. The frozen curation keys
are 5,952 exact, 203 partial, 17 different, and 305 without
parsed same-series readings. 㞋 expands and 赧 matches.
One local surface differs in readings and two in display only.
Prior dispositions leave 223 unadjudicated no-reading flags.

### 24-51 煩: keep the exact foot, plant, and hand glosses apart

The book has 8,861 parsed occurrences across 1,063 series.
The original comparison is unchanged. The frozen curation keys
are 5,954 exact, 203 partial, 17 different, and 303 without
parsed same-series readings. 煩 and 𨆌 both match. All six local
differences are display-only.
Prior dispositions leave 221 unadjudicated no-reading flags.

### 24-53 班: distinguish the jade-token and mottling spellings

The book has 8,865 parsed occurrences across 1,064 series.
The original comparison is unchanged. The frozen curation keys
are 5,956 exact, 203 partial, 17 different, and 301 without
parsed same-series readings. 班 and 斑 both match. All five
local differences are display-only.
Prior dispositions leave 219 unadjudicated no-reading flags.

### 25-06 款: distinguish the hollow, metalworking, and fish readings

The book has 8,871 parsed occurrences across 1,065 series.
The original comparison is unchanged. The frozen curation keys
are 5,958 exact, 203 partial, 17 different, and 299 without
parsed same-series readings. 款 and 窾 both match. All five
local differences are display-only.
Prior dispositions leave 217 unadjudicated no-reading flags.

### 25-07 萈/寬: distinguish the animal, hip, and body readings

The book has 8,878 parsed occurrences across 1,066 series.
The original comparison is unchanged. The frozen curation keys
are 5,960 exact, 203 partial, 17 different, and 297 without
parsed same-series readings. 萈 and 寬 both match. All four
local differences are display-only.
Prior dispositions leave 215 unadjudicated no-reading flags.

### 25-09 丱/關: distinguish the hair, weaving, gate, and bow readings

The book has 8,882 parsed occurrences across 1,067 series.
The original comparison is unchanged. The frozen curation keys
are 5,962 exact, 203 partial, 17 different, and 295 without
parsed same-series readings. 丱 and 關 both match. Three local
surfaces differ in readings and two in display only.
Prior dispositions leave 213 unadjudicated no-reading flags.

### 25-33 𤔔/亂: preserve the two senses of the ordering word

The book has 8,887 parsed occurrences across 1,068 series.
The original comparison is unchanged. The frozen curation keys
are 5,964 exact, 203 partial, 17 different, and 293 without
parsed same-series readings. 𤔔 and 亂 both match. All six
local differences are display-only.
Prior dispositions leave 211 unadjudicated no-reading flags.

### 25-40 泉/線: keep the spring, currency, and thread witnesses distinct

The book has 8,893 parsed occurrences across 1,069 series.
The original comparison is unchanged. The frozen curation keys
are 5,965 exact, 204 partial, 17 different, and 291 without
parsed same-series readings. 泉 expands and 線 matches. Three
local surfaces differ in readings and three in display only.
Prior dispositions leave 209 unadjudicated no-reading flags.

### 25-44 祘/蒜: separate the garlic and reckoning spellings

The book has 8,896 parsed occurrences across 1,070 series.
The original comparison is unchanged. The frozen curation keys
are 5,967 exact, 204 partial, 17 different, and 289 without
parsed same-series readings. 祘 and 蒜 both match. All four
local differences are display-only.
Prior dispositions leave 207 unadjudicated no-reading flags.

### 26-13 伊: distinguish the river, prefecture and derivative glosses

The book has 8,902 parsed occurrences across 1,071 series.
The original comparison is unchanged. The frozen curation keys
are 5,969 exact, 204 partial, 17 different, and 287 without
parsed same-series readings. 伊 and 咿 both match. All three
local differences are display-only.
Prior dispositions leave 205 unadjudicated no-reading flags.

### 26-34 厶/私: identify the 某 spelling and nest the cogon graph

The book has 8,906 parsed occurrences across 1,072 series.
The original comparison is unchanged. The frozen curation keys
are 5,970 exact, 205 partial, 17 different, and 285 without
parsed same-series readings. 厶 expands and 私 matches.
Two local surfaces differ in readings and two in display only.
Prior dispositions leave 203 unadjudicated no-reading flags.

### 26-37 匕/朼: recover the spoon series separately from 比

The book has 8,908 parsed occurrences across 1,073 series.
The original comparison is unchanged. The frozen curation keys
are 5,972 exact, 205 partial, 17 different, and 283 without
parsed same-series readings. 匕 and 朼 both match. All four
local differences are display-only.
Prior dispositions leave 201 unadjudicated no-reading flags.

### 27-13 枚: do not normalize the stone head to 玫

The book has 8,909 parsed occurrences across 1,074 series.
The original comparison is unchanged. The frozen curation keys
are 5,973 exact, 205 partial, 17 different, and 282 without
parsed same-series readings. 枚 matches, with one display-only
difference. Three historical surfaces for 玫 remain unmatched
here: the physical 莫杯 stone head is 玟 and later 玫
does not establish an 枚 derivative. The stone reading still
awaits review under 33-36; it is not counted as restored.
Prior dispositions leave 199 unadjudicated same-series flags.

The canonical parser still reports 13 unparsed item lines,
6 unassigned root lines and 14 unassigned or unparsed
reading lines. A line-by-line check separates the 13 inline
柬/闌 comparison items printed after 周 (13-26), six roots
and four readings in the embedded references at 18-03,
and one reading quoted in editorial prose (01-62).
The remaining nine reading lines belong to printed entries:
怖, 彫, 可, 柯, 我, 俄, 娥, 峨 and 睋. Their notation
defeats the conservative parser, but the readings are present
in the book. None of the affected series contributes a
frozen no-reading key at this checkpoint, so this diagnosis
does not change the remaining queue.

### 28-02 歸/㱕: distinguish the hills from the plants

The book has 8,913 parsed occurrences across 1,075 series.
The original comparison is unchanged. The frozen curation keys
are 5,975 exact, 205 partial, 17 different, and 280 without
parsed same-series readings. 歸 and 巋 both match. All six
local differences are display-only.
Prior dispositions leave 197 unadjudicated no-reading flags.

### 28-10 威: retain the distinct mountain cut

The book has 8,920 parsed occurrences across 1,076 series.
The original comparison is unchanged. The frozen curation keys
are 5,977 exact, 205 partial, 17 different, and 278 without
parsed same-series readings. 威 and 崴 both match. All four
local differences are display-only.
Prior dispositions leave 195 unadjudicated no-reading flags.

### 28-13 隤/穨: retain the distinct glosses and the two polyphonic graphs

The book has 8,927 parsed occurrences across 1,077 series.
The original comparison is unchanged. The frozen curation keys
are 5,979 exact, 205 partial, 17 different, and 276 without
parsed same-series readings. 隤 and 穨 both match. All five
local differences are display-only.
Prior dispositions leave 193 unadjudicated no-reading flags.

### 28-17 耒/誄: keep both tool readings and both county cuts

The book has 8,932 parsed occurrences across 1,078 series.
The original comparison is unchanged. The frozen curation keys
are 5,981 exact, 205 partial, 17 different, and 274 without
parsed same-series readings. 耒 and 誄 both match. All six
local differences are display-only.
Prior dispositions leave 191 unadjudicated no-reading flags.

### 28-20 罪/辠: separate spelling substitution from the two 㠑 cuts

The book has 8,935 parsed occurrences across 1,079 series.
The original comparison is unchanged. The frozen curation keys
are 5,983 exact, 205 partial, 17 different, and 272 without
parsed same-series readings. Both offense spellings match.
The four local differences are display-only.
Prior dispositions leave 189 unadjudicated no-reading flags.

### 29-44 弜/弼: separate the strong bow from the assistance word

The book has 8,941 parsed occurrences across 1,080 series.
The original comparison is unchanged. The frozen curation keys
are 5,984 exact, 205 partial, 18 different, and 270 without
parsed same-series readings. 弼 matches; the archived 弜
`pit` differs from exact `gie` and `giaṅX`. Three local
surfaces differ in reading and two differ only in display.
Prior dispositions leave 187 unadjudicated no-reading flags.

### 30-17 胐/朏: distinguish the body and lunar graphs

The book has 8,943 parsed occurrences across 1,081 series.
The original comparison is unchanged. The frozen curation keys
are 5,984 exact, 205 partial, 20 different, and 268 without
parsed same-series readings. Exact 胐 is `khwət`, not the
archived labial readings. Exact 朏 has `phiɨyX` and `phəyX`;
its archived key preserves only a Baxter-style representation
of the former. All three local surfaces differ in reading.
Prior dispositions leave 185 unadjudicated no-reading flags.

### 31-04 㕟/蒯: preserve the two readings of bamboo 䈛

The book has 8,946 parsed occurrences across 1,082 series.
The original comparison is unchanged. The frozen curation keys
are 5,986 exact, 205 partial, 20 different, and 266 without
parsed same-series readings. Both frozen proposals match.
The three local differences are display-only.
Prior dispositions leave 183 unadjudicated no-reading flags.

### 31-08 𩰪/鬱: keep the aromatic word and nest the full 鬱 compounds

The book has 8,951 parsed occurrences across 1,083 series.
The original comparison is unchanged. The frozen curation keys
are 5,988 exact, 205 partial, 20 different, and 264 without
parsed same-series readings. Both frozen proposals match.
The three local differences are display-only.
Prior dispositions leave 181 unadjudicated no-reading flags.

### 31-19 類/纇: retain the distinct 頪 and silk readings

The book has 8,956 parsed occurrences across 1,084 series.
The original comparison is unchanged. The frozen curation keys
are 5,990 exact, 205 partial, 20 different, and 262 without
parsed same-series readings. Both frozen proposals match.
The three local differences are display-only.
Prior dispositions leave 179 unadjudicated no-reading flags.

### 32-04 犬/畎: distinguish the dog, channels, and water word

The book has 8,961 parsed occurrences across 1,085 series.
The original comparison is unchanged. The frozen curation keys
are 5,992 exact, 205 partial, 20 different, and 260 without
parsed same-series readings. Both frozen proposals match.
The four local differences are display-only.
Prior dispositions leave 177 unadjudicated no-reading flags.

### 32-12 淵/婣: keep the pool spellings and the separate affinity reading

The book has 8,971 parsed occurrences across 1,086 series.
The original comparison is unchanged. The frozen curation keys
are 5,994 exact, 205 partial, 20 different, and 258 without
parsed same-series readings. Both frozen proposals match.
The four local differences are display-only.
The second exact cut of 鼘, 於巾, does not collapse into
its 烏玄 reading or add the 因 graph 𪔗 to this series.
The graphic inventory also gives 奫 at 於倫 and 裫 at 烏縣;
neither takes the pool reading.
Prior dispositions leave 175 unadjudicated no-reading flags.

### 32-15 天/吞: distinguish the surname and the swallowing word

The book has 8,977 parsed occurrences across 1,087 series.
The original comparison is unchanged. The frozen curation keys
are 5,996 exact, 205 partial, 20 different, and 256 without
parsed same-series readings. Both frozen proposals match.
The four local differences are display-only.
Prior dispositions leave 173 unadjudicated no-reading flags.

### 32-23 身: separate the body family from homophonous 申

The book has 8,981 parsed occurrences across 1,088 series.
The original comparison is unchanged. The frozen curation keys
are 5,998 exact, 205 partial, 20 different, and 254 without
parsed same-series readings. Both frozen proposals match.
The two local differences are display-only.
Prior dispositions leave 171 unadjudicated no-reading flags.

### 33-09 殷: distinguish the two exact cuts from transmitted thunder

The book has 8,985 parsed occurrences across 1,089 series.
The original comparison is unchanged. The frozen curation keys
are 6,000 exact, 205 partial, 20 different, and 252 without
parsed same-series readings. Both frozen proposals match.
The surface audit flags the changed order of 殷's three
readings, not a missing reading; the 慇 difference is display-only.
Prior dispositions leave 169 unadjudicated no-reading flags.

### 32-11 印 and 32-27 藺/閵: correct duplicate 覦 archive assignments

The book has 8,992 parsed occurrences across 1,091 series.
The original comparison and all four frozen curation counts are
unchanged. Both historical `覦` keys remain literal no-reading
flags at the wrong series identifiers. Both `yiu` and `yiuH`
already print under 10-23 俞; neither is an omission from 印 or 藺.
The corrected printed inventories close both dispositions and leave
167 unadjudicated flags across 152 series.

### K. 1257: separate the printed headings and place 騭 under 陟

The book still has 8,992 parsed occurrences, now across 1,095
series. The original comparison is unchanged. The frozen curation
keys are 5,996 exact, 206 partial, 20 different, and 255 without
parsed same-series readings. Four inactive-heading flags retire.
Seven new literal flags at 29-33 record moves, not omissions:
溢/鎰 to 29-20, 欥 to 29-22, 觱 to 29-43, 戌/怴 to 31-22,
and 騭 to 05-14. The old 夷質 reading of 欥 remains; adding
the exact 餘律 reading expands the frozen set to a partial match.
There are 163 unadjudicated flags across 148 series.

### K. 1241: restore 兮/盻 and retire the aggregate placement

The book has 8,997 parsed occurrences across 1,100 series.
The original comparison is unchanged. The frozen curation keys
are 5,989 exact, 207 partial, 20 different, and 261 without
parsed same-series readings. Four inactive-heading flags retire.
The ten new literal flags at 26-05 are all adjudicated: 計 to
26-03, 醯 to 26-11, 替/暜 to 29-14, 盭 to 29-24, 細 to
32-34, 隸 to 30-11, 沴 to 33-15, and the duplicates 繼 and
荔 already at 07-02 and 07-23. The 盭 key expands because
its exact checked cut was absent from the historical proposal.
There are 159 unadjudicated flags across 144 series.

### 33-36: distinguish the two readings of 玟

The frozen 玟 key becomes partial rather than exact: the canonical
entry retains `min` and adds exact 莫杯 `mwəy`. The book still has
8,997 parsed occurrences across 1,100 series. Frozen curation has
5,988 exact, 208 partial, 20 different, and 261 no-reading keys.
The unadjudicated no-reading queue is unchanged.

### Chapter 33: 隱/㥯, 典, 胤 and 焚/彬

The book has 9,033 parsed occurrences across 1,104 series.
The original comparison is unchanged. Frozen curation has 5,996
exact, 208 partial, 20 different, and 253 no-reading keys. Eight
formerly unmatched keys now match; 151 flags across 140 series
remain unadjudicated.

### Place 蝨, 劓, 髟 and 飲 by printed heading and reading

The book has 9,041 parsed occurrences across 1,108 series.
The original comparison is unchanged. Frozen curation has 5,997
exact, 210 partial, 20 different, and 250 no-reading keys.
蝨, 劓 and 飲 now match at their printed identifiers. The two
髟 keys at 13-71 and 36-24 are partial by design: the cuts
are allocated by reading. The 16-36 flag is a source cross-reference,
not an omission. 147 flags across 136 series remain unadjudicated.

### Chapters 31–32 and 忝: eight bounded reviews

The book has 9,073 parsed occurrences across 1,116 series.
The original comparison is unchanged. Frozen curation has 6,003
exact, 212 partial, 20 different, and 242 no-reading keys.
Eight formerly unmatched keys now have same-series readings;
139 flags across 128 series remain unadjudicated.

### Chapters 25 and 31: fifteen bounded reviews

The book has 9,115 parsed occurrences across 1,131 series.
The original comparison is unchanged. Frozen curation has 6,015
exact, 215 partial, 20 different, and 227 no-reading keys.
Fifteen formerly unmatched keys now have same-series readings;
124 flags across 113 series remain unadjudicated.

### Chapter 26: seven bounded reviews

The book has 9,141 parsed occurrences across 1,138 series.
The original comparison is unchanged. Frozen curation has 6,020
exact, 217 partial, 20 different, and 220 no-reading keys.
Seven formerly unmatched keys now have same-series readings;
117 flags across 106 series remain unadjudicated.

### Chapters 27 and 28: twelve bounded reviews

The book has 9,182 parsed occurrences across 1,150 series.
The original comparison is unchanged. Frozen curation has 6,029
exact, 219 partial, 21 different, and 208 no-reading keys.
Twelve formerly unmatched keys now have same-series readings;
105 flags across 94 series remain unadjudicated.

### Chapters 26–30: five graphic outlier reviews

The book has 9,198 parsed occurrences across 1,155 series.
The original comparison is unchanged. Frozen curation has 6,031
exact, 221 partial, 21 different, and 204 no-reading keys.
The four formerly unmatched frozen keys now have same-series
readings. The restored printed 29-40 table has no frozen key;
101 flags across 90 series remain unadjudicated.

### Chapter 29: ten bounded reviews

The book has 9,218 parsed occurrences across 1,165 series.
The original comparison is unchanged. Frozen curation has 6,037
exact, 224 partial, 22 different, and 194 no-reading keys.
Ten formerly unmatched keys now have same-series readings;
91 flags across 80 series remain unadjudicated.

### Chapters 30 and 31: six bounded reviews

The book has 9,229 parsed occurrences across 1,171 series.
The original comparison is unchanged. Frozen curation has 6,043
exact, 224 partial, 22 different, and 188 no-reading keys.
Six formerly unmatched keys now have same-series readings;
85 flags across 74 series remain unadjudicated.

### Chapter 32: six bounded reviews

The book has 9,247 parsed occurrences across 1,177 series.
The original comparison is unchanged. Frozen curation has 6,048
exact, 224 partial, 22 different, and 183 no-reading keys.
Five formerly unmatched keys now have same-series readings.
The restored 尹 at 32-25 has no key in the frozen comparison;
the 覦 misassignments at 32-11 and 32-27 were adjudicated separately.
80 flags across 69 series remain unadjudicated.

### Chapter 33: eight bounded reviews, including two corrected graph keys

The book has 9,260 parsed occurrences across 1,185 series.
The original comparison is unchanged. Frozen curation has 6,054
exact, 224 partial, 22 different, and 177 no-reading keys.
Six formerly unmatched keys now have same-series readings.
The 𢀷 key at 33-04 and the 憖 key at 33-14 remain literal
misses, adjudicated as the wrong printed graphs: 巹 and 甄
respectively. 72 flags across 61 series remain unadjudicated.

### Chapter 33: six further bounded reviews

The book has 9,281 parsed occurrences across 1,191 series.
The original comparison is unchanged. Frozen curation has 6,056
exact, 226 partial, 24 different, and 171 no-reading keys.
The two partial keys reflect the additional witnessed forms for
薦 and 齔. 畚 and 本 use Mand2MC `pwonX` rather than the
frozen `pwənX`, not a different fanqie. 糞 and 奮 match exactly.
66 flags across 55 series remain unadjudicated.

### Chapter 34: seven bounded reviews

The book has 9,299 parsed occurrences across 1,198 series.
The original comparison is unchanged. Frozen curation has 6,061
exact, 228 partial, 25 different, and 163 no-reading keys.
The exact rising cut replaces the frozen level reading of 鯀.
The partial keys for 鰥 and 瘝 reflect the additional
Guangyun and Jiyun witnesses, respectively.
58 flags across 48 series remain unadjudicated.

### Chapter 35: seven bounded reviews

The book has 9,348 parsed occurrences across 1,205 series.
The original comparison is unchanged. Frozen curation has 6,066
exact, 231 partial, 25 different, and 155 no-reading keys.
The additional witnessed readings of 涉, 苶 and 扱 account for
the three new partial keys. 50 flags across 41 series remain
unadjudicated.

### Chapter 36: five bounded reviews

The book has 9,365 parsed occurrences across 1,210 series.
The original comparison is unchanged. Frozen curation has 6,071
exact, 232 partial, 25 different, and 149 no-reading keys.
The frozen key 豓 matches as a variant of the restored printed
head 豔; 銛 is partial because the frozen key covers only one
of its three Guangyun cuts. The historical 夏/廈/厦 placements
are already adjudicated. 44 flags across 36 series remain
unadjudicated.

### Chapter 37: seven bounded reviews including 立 and 位

The book has 9,410 parsed occurrences across 1,216 series.
The original comparison is unchanged. Frozen curation has 6,076
exact, 236 partial, 25 different, and 140 no-reading keys.
The frozen 沓 and 誻 forms match the normalized Mand2MC values.
燁 and 爗 retain the attested cuts without treating all frozen
transcriptions as distinct heads. The exact river reading of 濕
differs from the frozen flap and dry comparisons. 涖 adds the
independently headed drying-up cut. 35 flags across 30 series
remain unadjudicated.

### Chapter 37: four further bounded reviews

The book has 9,434 parsed occurrences across 1,220 series.
The original comparison is unchanged. Frozen curation has 6,082
exact, 236 partial, 25 different, and 134 no-reading keys.
The six formerly unmatched keys now match. The exact 帀 and
迊 heads are distinct from later 匝, and exact 集 and 雜 keep
their separate graph branches. 29 flags across 26 series remain
unadjudicated; none is in chapter 37.

### Chapter 38: six further bounded reviews

The book has 9,458 parsed occurrences across 1,226 series.
The original comparison is unchanged. Frozen curation has 6,087
exact, 237 partial, 26 different, and 127 no-reading keys.
Seven formerly unmatched keys now have a reading in the same
series: five match, 碞 expands to two cuts, and the frozen level
儑 is replaced by three attested cuts. 22 flags across 20 series
remain unadjudicated.

### Chapter 38: final seven frozen-flag series

The book has 9,486 parsed occurrences across 1,233 series.
The original comparison is unchanged. Frozen curation has 6,096
exact, 237 partial, 26 different, and 118 no-reading keys.
Nine previously unmatched keys now match. The book keeps both
臨 cuts and both tones of 三. 13 flags across 13 series remain
unadjudicated; none is in chapter 38.

### Chapters 23–24: six residual frozen-flag reviews

The book has 9,506 parsed occurrences across 1,239 series.
The original comparison is unchanged. Frozen curation has 6,100
exact, 239 partial, 26 different, and 112 no-reading keys.
Six previously unmatched keys now have a match, four exact and
two expanded. Distinguish the printed readings of 片, the exact
㫃 cuts, and the independent 蕆 and 搌 heads. Seven flags
across seven series remain unadjudicated.

### Chapters 24–28: final seven frozen no-reading dispositions

The book has 9,529 parsed occurrences across 1,246 series.
The original comparison is unchanged. Frozen curation has 6,105
exact, 240 partial, 26 different, and 106 no-reading keys.
Five of the last seven keys now match exactly and 卉 expands
to two cuts. The literal 萑 key at 25-08 remains unmatched:
the bird is canonically 雈, not the exact plant head 萑.
Of the 106 literal no-reading keys, 63 are covered by closed
reviews and 43 are resolved placements outside them. None remains
unadjudicated. These counts do not measure closure of the wider
series ledger.

### Chapter 1: four hand-authored series

The book has 9,530 parsed occurrences across 1,246 series.
The original comparison now has 720 identical displays, 128
display-only differences and 64 reading-set differences. Six
inherited occurrences gain glosses only. The new reading-set
flag is 蠱: exact `kuX` is preserved, and separately sourced
集韻 `kuH` and `yaeX` expand the entry. The 63 earlier
flags retain their dispositions. Frozen curation is unchanged,
including zero unadjudicated no-reading keys.

### Chapter 1: 戶 and 互

The book has 9,544 parsed occurrences across 1,246 series.
The original comparison now has 712 identical displays, 135
display-only differences and 65 reading-set differences.
Seven inherited occurrences gain glosses only. 雇 retains
`kuH` for hiring and adds exact `ḫuX` for a seasonal bird.
Frozen curation is unchanged.

### 01-09 豦

The book has 9,557 parsed occurrences across 1,246 series.
The original comparison is unchanged at 712 identical displays,
135 display-only differences and 65 reading-set differences.
Frozen curation now has 6,102 exact, 243 partial, 26 different
and 106 no-reading keys. The three new partial matches are 豦
(replace voiced departing `giəH` with exact `kiəH` and add
the 集韻 rising `giəX`), 鐻 (keep `kiəH` and add `giə` and
`giəX` with distinct witnesses), and 蘧 (keep `giə` alongside
exact `giu`). No no-reading disposition changes.

### Chapter 1: 車 and 家

The book has 9,559 parsed occurrences across 1,246 series.
The original comparison now has 707 identical displays,
140 display-only differences and 65 reading-set differences.
Five inherited occurrences gain glosses with unchanged
readings. 硨 and 幏 are separately attested additions.
Frozen curation is unchanged.

### 01-12 叚

The book has 9,578 parsed occurrences across 1,246 series.
The original comparison now has 696 identical displays,
149 display-only differences and 67 reading-set differences.
The two new reading-set flags are deliberate expansions:
假 adds exact departing `kaeH`, and 葭 adds separately sourced
集韻 `ḫae` for a lotus leaf. The other nine inherited
occurrences gain glosses with unchanged readings. Frozen
curation is unchanged.

### Chapter 1: 斝 and 下

The book still has 9,578 parsed occurrences across 1,246
series. The original comparison now has 693 identical
displays, 152 display-only differences and 67 reading-set
differences. Three inherited graph occurrences gain glosses
without a reading change. Frozen curation is unchanged.

### 01-15 夏

The book has 9,579 parsed occurrences across 1,246 series.
The original comparison now has 690 identical displays,
155 display-only differences and 67 reading-set differences.
Three inherited graph occurrences gain glosses with unchanged
readings. Exact 嗄 is added at 於犗 and 所嫁. The frozen
counts and prior dispositions of 夏, 廈 and 厦 are unchanged.

### Chapter 1: 襾 and 乎

The book has 9,585 parsed occurrences across 1,246 series.
The original comparison now has 682 identical displays,
160 display-only differences and 70 reading-set differences.
Five inherited graph occurrences gain glosses with unchanged
readings. The three deliberate reading-set expansions are 襾
(exact `qaeH` and 集韻 `haeH`), 賈 (exact surname `kaeX`),
and 虖 (exact `hu` and `hiu`, distinct from `ḫu`).
Frozen curation is unchanged.

### 01-18 虍

The book still has 9,585 parsed occurrences across 1,246
series. The original comparison now has 655 identical
displays, 187 display-only differences and 70 reading-set
differences. The 27 newly differing inherited occurrences
gain glosses with unchanged reading sets across all four
source blocks. Frozen curation is unchanged.

### 01-19 巨

The book has 9,595 parsed occurrences across 1,246 series.
The original comparison now has 640 identical displays, 199
display-only differences and 73 reading-set differences.
The three changes are exact unrounded `kiəX` for 柜,
independently sourced 集韻 `giu` and `giuX` for 蚷, and
the addition of the 說文 cut `giəX` to the inherited
rounded `giuX` for the 𩰤 image. Frozen curation is unchanged.

### Chapter 1: 䀠 and 瓜

The book has 9,606 parsed occurrences across 1,246 series.
The original comparison now has 631 identical displays,
208 display-only differences and 73 reading-set differences.
Nine inherited 瓜 occurrences gain glosses with unchanged
readings. Frozen curation has 6,099 exact, 245 partial,
27 different and 106 no-reading keys. 䀠 gains `kiu`,
瞿 gains `kiuH`, and 懼 changes from inherited `giu`
to exact `giuH` in 01-20. No no-reading disposition changes.

### Chapter 1: 寡 and 夸

The book has 9,614 parsed occurrences across 1,246 series.
The original comparison now has 618 identical displays,
217 display-only differences and 77 reading-set differences.
The four new reading-set flags in 01-22 are 跨 (added
`khwae` and `khwaeX`), 荂 (added `phiu`), 刳 (level `khu`
replaces departing `khuH`) and 洿 (added `ḫuX`). The frozen
counts and no-reading dispositions are unchanged.

### Chapter 1: 于 and 羽

The book has 9,623 parsed occurrences across 1,246 series.
The original comparison now has 596 identical displays,
232 display-only differences and 84 reading-set differences.
The seven new flags reflect the 汙 water-name and staining
cuts, the level growth reading of 芋, the rising curvature
reading of 迂, the place-name reading of 雩, the departing
exclamation 吁, and the second cuts of 羽 and 栩. The
frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 禹 and 雨

The book has 9,626 parsed occurrences across 1,246 series.
The original comparison now has 589 identical displays,
236 display-only differences and 87 reading-set differences.
The three new flags concern the added 王矩 readings of
楀 and 萭 and the 驅雨 reading of 踽. The two inherited
雨 blocks retain their reading sets, with separate noun
and verb glosses in both. Frozen counts and no-reading
dispositions are unchanged.

### Chapter 1: 華 and 烏/於

The book has 9,636 parsed occurrences across 1,246 series.
The original comparison now has 580 identical displays,
244 display-only differences and 88 reading-set differences.
The new reading-set flag is 菸: the inherited wilting
`・iə` is retained beside exact 依倨 `・iəH` for a
malodorous herb. The departing 於 remains a comparison
with exact 飫 rather than a new Guangyun head. Frozen
counts and no-reading dispositions are unchanged.

### Chapter 1: 五/吾 and 午/許

The book has 9,636 parsed occurrences across 1,246 series.
The original comparison now has 561 identical displays,
261 display-only differences and 90 reading-set differences.
The new cuts are 五加 `ṅae` for 吾 in 允吾 and 魚巨
`ṅiəX` for the walking word 衙. The 仵 and 許 pairs
retain their inherited forms with separately cited glosses.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 魚/穌, 圉 and 馭

The book has 9,636 parsed occurrences across 1,246 series.
The original comparison now has 554 identical displays,
268 display-only differences and 90 reading-set differences.
The seven changes are glosses, not altered reading sets:
five in 魚/穌, rising 圉 and departing 馭. The
unverified departing 圉 is retained without a gloss.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 牙 and 吳

The book has 9,636 parsed occurrences across 1,246 series.
The original comparison now has 536 identical displays,
283 display-only differences and 93 reading-set differences.
The three changes to reading sets are 耶 (`yiae` to exact
`yae`), the added departing `ṅuH` reading of 娛 and the
added level `ṅu` reading of 麌. Both inherited 01-34 blocks
remain, with 舉 identified as a separate K. 75 witness.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 土 and 圖

The book has 9,637 parsed occurrences across 1,246 series.
The original comparison now has 531 identical displays,
287 display-only differences and 94 reading-set differences.
The extra parsed occurrence is 社: the original commented
head made its `jiaeX` attach to 杜. The newly flagged 杜
reading-set difference reflects the corrected attribution,
not an omission. Frozen counts and no-reading dispositions
are unchanged.

### Chapter 1: 者 and 宁

The book has 9,637 parsed occurrences across 1,246 series.
The original comparison now has 494 identical displays,
318 display-only differences and 100 reading-set differences.
The six new reading-set differences are 褚, 屠, 箸, 堵,
著 and 諸. The two images remain in the original positions;
the exact gloss for 𣃈 refers to 鐯, not 著. The two 宁
forms retain their inherited readings. Frozen counts and
no-reading dispositions are unchanged.

### Chapter 1: 樗 and 杵

Both generated headings retain their previous reading sets:
`ṭhiə` for the ailanthus and `chiəX` for the pestle.
The separate 樗 citations clarify spelling and meaning
without treating the birch or an alternative cut as part
of the same displayed reading. Original and frozen
comparison counts and no-reading dispositions are unchanged.

### Chapter 1: 余

The book has 9,637 parsed occurrences across 1,246 series.
The original comparison now has 478 identical displays,
327 display-only differences and 107 reading-set differences.
The seven new flags concern 余, 畬, 䣄, 荼, 梌, 涂 and 塗.
The frozen 徐 key differs because `zjo` was normalized to
Mand2MC NWH `ziə` for exact 似魚, not because a reading
was dropped. The frozen counts are 6,098 exact, 245 partial,
28 different and 106 literal no-reading keys; none of the
no-reading keys is unadjudicated.

### Chapter 1: Two rabbit witnesses

The book has 9,637 parsed occurrences across 1,246 series.
The original comparison now has 476 identical displays,
328 display-only differences and 108 reading-set differences.
Original 01-44 菟 gains the exact dodder reading alongside
the place name. The frozen 01-46 菟 key now partially matches
because the same additional cut is present in that separate
printed series. The frozen counts are 6,097 exact, 246 partial,
28 different and 106 literal no-reading keys, all adjudicated.

### Chapter 1: 舁, 與 and 舉

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 465 identical displays,
334 display-only differences and 113 reading-set differences.
The five new flags concern 舁, 歟, 輿, 鸒 and 藇. The extra
occurrence is the printed K. 75 舉, independently attested
at 居許 rather than the level cut of 擧. Frozen counts and
no-reading dispositions are unchanged.

### Chapter 1: 邪 and 舍

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 462 identical displays,
337 display-only differences and 113 reading-set differences.
The three changes are display-only: the inherited reading
sets are unchanged, including the written duplicate 舍.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 鼠 and 黍

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 459 identical displays,
339 display-only differences and 114 reading-set differences.
The new reading-set difference is the 集韻 departing cut of 癙.
The animal and the millet retain their inherited readings.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 𧆨/盧, 魯 and 鹵

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 456 identical displays,
342 display-only differences and 114 reading-set differences.
魯, 櫓 and 鹵 retain their inherited reading sets; stable
source anchors distinguish the 18 K. 69 presentations.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 呂 and 旅

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 446 identical displays,
352 display-only differences and 114 reading-set differences.
All ten changes are display-only, including the spine gloss for
the inherited 膂 under 旅. Frozen counts and no-reading
dispositions are unchanged.

### Chapter 1: 女 and the inherited 耶 display

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 427 identical displays,
368 display-only differences and 117 reading-set differences.
The three new reading-set flags are 如, 絮 and 帑. The scoped
耶 change removes a display placeholder in already-reviewed
01-34; it does not change the reading or the series count.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 觕, 麤, 初 and 素

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 423 identical displays,
371 display-only differences and 118 reading-set differences.
Only 觕 changes its reading set, with the exact rising horn
and checked 觸 witnesses. Frozen counts and no-reading
dispositions are unchanged.

### Chapter 1: 疋/楚, 所, 普 and 步

The book has 9,638 parsed occurrences across 1,246 series.
The original comparison now has 410 identical displays,
376 display-only differences and 126 reading-set differences.
The eight new flags are 疋, 疎, 楚, 疏, 胥, 湑, 稰 and 糈.
The frozen 梳 key differs because `srjo` is now NWH
`ṣiə` for 所葅, supported by Mand2MC row 9237 and the
existing Shengfu anchor at row 12377. Frozen counts are
6,096 exact, 246 partial, 29 different and 106 literal
no-reading keys, all adjudicated.

### Chapter 1: 夫 and 巴

The book has 9,639 parsed occurrences across 1,246 series.
The original comparison now has 399 identical displays,
386 display-only differences and 127 reading-set differences.
The new flag is 耙: the inherited departing line belongs
to 杷 and no longer parses under the level rake graph.
The distinct 傍卦 cut is added under 杷. Frozen counts and
no-reading dispositions are unchanged.

### Chapter 1: 父, 布 and 甫

The book has 9,651 parsed occurrences across 1,246 series.
The original comparison now has 371 identical displays,
411 display-only differences and 130 reading-set differences.
The 12 new occurrences form the separate K. 771 comparison;
their presence does not change the original graph keys. The
three changed inherited reading sets are 簠, 餔 and 鋪.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 無, 无 and 武

The book has 9,651 parsed occurrences across 1,246 series.
The original comparison now has 354 identical displays,
425 display-only differences and 133 reading-set differences.
The new reading-set flags are 憮, 膴 and 无. Glossing 武
and its printed witnesses does not change their reading sets.
Frozen counts and no-reading dispositions are unchanged.

### Chapter 1: 巫 and 馬

The book has 9,651 parsed occurrences across 1,246 series.
The original comparison now has 349 identical displays,
430 display-only differences and 133 reading-set differences.
All five changes are display-only, including the separate glosses
for the two inherited 罵 readings. Frozen counts and no-reading
dispositions are unchanged.

### Chapter 2: 各

The book still has 9,651 parsed occurrences across 1,246 series.
All 37 displayed graphs have reading-specific glosses. The
exact cuts of 格 at 古落, 袼 at 盧各 and 狢 at 下各 make
those three frozen keys partial rather than exact; none drops
an archived reading. Frozen counts are 6,093 exact, 249 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 2: 𧮫, 𢧢, 丮, 𡭴 and 郭

The book still has 9,651 parsed occurrences across 1,246 series.
Exact 卻 at 居勺 and 虩 at 山責 make two more frozen keys
partial, without dropping the old readings. The frozen counts
are 6,091 exact, 251 partial, 29 different and 106 literal
no-reading keys, all adjudicated. The original comparison
is unchanged.

### Chapter 2: 䀠, 瞿 and the checked 矍 comparison

The book has 9,656 parsed occurrences across 1,246 series.
The five new occurrences are 矍, 攫, 玃, 躩 and 貜.
The original comparison now has 342 identical displays,
434 display-only differences and 136 reading-set differences.
The three new reading-set flags are 䀠, 瞿 and 懼. Frozen counts
and no-reading dispositions are unchanged.

### Chapter 2: 蒦, 壑, 赫, 覤 and 霍

The book still has 9,656 parsed occurrences across 1,246 series.
Exact readings make four further frozen keys partial: 韄, 彠,
濩 and 擭. The original comparison is unchanged. The frozen
counts are 6,087 exact, 255 partial, 29 different and 106 literal
no-reading keys, all adjudicated.

### Chapter 2: 亞, 屰, 噩, 度 and 石

The book still has 9,656 parsed occurrences across 1,246 series.
All four exact cuts of 啞 and both cuts of 拓 are now displayed.
Those two frozen keys become partial; no archived reading is
dropped. The frozen counts are 6,085 exact, 257 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 2: 庶, 炙, 尺, 辵 and 乇

The book still has 9,656 parsed occurrences across 1,246 series.
Exact readings make 咤, 侘 and 㓃 partial matches without
dropping the archived readings. The frozen counts are 6,082
exact, 260 partial, 29 different and 106 literal no-reading keys,
all adjudicated. The original comparison is unchanged.

### Chapter 2: 㡿, 赤, 睪, 射 and 亦

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 斥, 睪 and 射 partial matches without
dropping the archived readings. The frozen counts are 6,079
exact, 263 partial, 29 different and 106 literal no-reading keys,
all adjudicated. The original comparison is unchanged.

### Chapter 2: 夕, 席 and 若

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions flag 若, 婼 and 暱 in the inherited reading-set
comparison. Five further inherited glosses change display only.
The original totals are 334 identical, 439 display-only and
139 reading-set differences. The frozen counts are unchanged.

### Chapter 2: 乍 and 昔

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make ten frozen keys partial: 作, 咋, 笮, 迮,
厝, 斮, 矠, 簎, 醋 and 錯. No archived reading is dropped.
The frozen counts are 6,069 exact, 273 partial, 29 different
and 106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 2: 索, 朔, 舄, 亳 and 百

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 索, 愬, 舄 and 瀉 partial matches without
dropping the archived readings. The frozen counts are 6,065
exact, 277 partial, 29 different and 106 literal no-reading keys,
all adjudicated. The original comparison is unchanged.

### Chapter 2 closeout: 白, 霸 and 莫

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 魄, 嗼 and 膜 partial matches without
dropping the archived readings. The frozen counts are 6,062
exact, 280 partial, 29 different and 106 literal no-reading keys,
all adjudicated. The original comparison is unchanged.

### Chapter 3: 亢, 岡, 畺, 强/強 and 姜

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 忼, 抗, 沆, 阬, 頏 and 彊 partial
matches without dropping any archived reading. The frozen
counts are 6,056 exact, 286 partial, 29 different and 106
literal no-reading keys, all adjudicated. The original comparison
is unchanged.

### Chapter 3: 丈, 鬯, 昜, 羊 and 商

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 碭, 禓, 煬, 傷, 盪, 簜, 颺, 蕩, 湯,
佯, 洋 and 詳 partial matches without removing archived
readings. The frozen counts are 6,015 exact, 327 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 3: 象, 襄, 良, 兩 and 量

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 攘, 俍 and 蜋 partial matches without
removing archived readings. The frozen counts are 6,012 exact,
330 partial, 29 different and 106 literal no-reading keys, all
adjudicated. The original comparison is unchanged.

### Chapter 3: 梁, 葬, 倉, 爿 and 廧

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions under 蒼, 槍, 愴, 戕, 嬙 and 蔣 make six frozen
keys partial without dropping the archived forms. The frozen counts
are 6,006 exact, 336 partial, 29 different and 106 literal no-reading
keys, all adjudicated. The original comparison is unchanged.

### Chapter 3: 床, 匠, 桑/顙, 喪, 相 and 𡙁

Restoring the split K. 704 table adds two occurrences and one
series, bringing the book to 9,658 occurrences across 1,247
series. The printed 床 position has no frozen proposal and
refers to the same 士莊 reading as 牀 at 03-49. The frozen counts
and original comparison are unchanged.

### Chapter 3: 方, 匚, 彭, 烹 and 丙

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 方, 汸, 彷, 騯, 邡, 徬, 榜, 妨, 蒡,
坊, 房, 防 and 邴 partial without removing archived readings.
The frozen counts are 5,993 exact, 349 partial, 29 different
and 106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 3: 秉, 兵, 莽 and 亡

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 莽, 荒, 望 and 汒 partial without removing
archived readings. The frozen counts are 5,989 exact, 353 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 3: 𦣠/朢, 网, 明 and 皿

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 朢 and 盟 partial without removing archived
readings. The frozen counts are 5,987 exact, 355 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 改, 亥 and 戒

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 侅, 欬, 劾 and 駴 partial without removing
archived readings. The frozen counts are 5,983 exact, 359 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 其, 己, 龜, 簋 and 𣪘

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 諅 and 𣪘 partial with no archived reading
removed. The frozen counts are 5,981 exact, 361 partial, 29 different
and 106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 4: 頯, 逵, 怪 and 九

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 頯, 頄, 馗 and 艽 partial without removing
archived readings. The frozen counts are 5,977 exact, 365 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 久, 丘, 求 and 臼

The book still has 9,658 parsed occurrences across 1,247 series.
Exact additions make 㝌, 捄 and 觩 partial without removing
archived readings. The frozen counts are 5,974 exact, 368 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 又, 尤, 郵, 灰, 喜 and 醫

The book still has 9,658 parsed occurrences across 1,247 series.
Exact departing 嬉 makes one frozen key partial without removing
its level reading. The frozen counts are 5,973 exact, 369 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 疑, 牛 and 臺

Restoring 嬯 from the printed table brings the book to 9,659
parsed occurrences across 1,247 series. Exact added cuts make
儗, 嶷 and 凝 partial without removing their archived readings.
The frozen counts are 5,970 exact, 372 partial, 29 different and
106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 4: 止, 之, 市 and 齒

The printed headings are 止 at 04-26 and 齒 at 04-29; the
independent teeth table remains represented by a cross-reference in
the canonical dictionary. The 25 archived placements at 04-26
are unchanged. Exact added cuts make 畤 and 洔 partial without
removing archived readings. The book still has 9,659 parsed
occurrences across 1,247 series; the frozen counts are 5,968 exact,
374 partial, 29 different and 106 literal no-reading keys, all
adjudicated. The original comparison is unchanged.

### Chapter 4: 㠯/以

The book still has 9,659 parsed occurrences across 1,247 series.
Exact additions make 眙, 俟, 𨽿, 佁 and 治 partial without removing
archived readings. The frozen counts are 5,963 exact, 379 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 已, 巳, 辭 and 頤

The book still has 9,659 parsed occurrences across 1,247 series.
Exact additions make 已, 异, 姬 and 茝 partial without removing
archived readings. The frozen counts are 5,959 exact, 383 partial,
29 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 里, 𠭰 and 李

Restoring printed 荲, 𠩺 and 漦 brings the book to 9,662
parsed occurrences across 1,247 series. Exact additions make
氂, 犛 and 斄 partial. 薶 becomes a literal reading-set
difference: the exact 莫皆 reference to 埋 verifies `meay`,
the Hill equivalent of the archived Baxter spelling `meaj`.
The frozen counts are 5,955 exact, 386 partial, 30 different and
106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 4: 乃, 迺 and 耳

The book still has 9,662 parsed occurrences across 1,247 series.
Exact additions make 鼐, 扔, 芿, 佴 and 咡 partial without
removing archived readings. The frozen counts are 5,950 exact,
391 partial, 30 different and 106 literal no-reading keys, all
adjudicated. The original comparison is unchanged.

### Chapter 4: 而, 災, 再 and 采/彩

The book still has 9,662 parsed occurrences across 1,247 series.
Exact additions make 𨼏 and 陾 partial without removing their
archived readings. The frozen counts are 5,948 exact, 393 partial,
30 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 才

The book still has 9,662 parsed occurrences across 1,247 series.
Exact additions make 在, 鼒 and 裁 partial without removing
archived readings. The frozen counts are 5,945 exact, 396 partial,
30 different and 106 literal no-reading keys, all adjudicated.
The original comparison is unchanged.

### Chapter 4: 纔

Restoring the independent 04-46 table brings the book to 9,663
parsed occurrences across 1,248 series. Both restriction cuts
are distinct from the blue-silk head at 36-23. Frozen and
original comparison counts are unchanged from the 才 review.

### Chapter 4: 子, 梓/宰, 玆/茲 and 甾

Restoring 椔 brings the book to 9,664 parsed occurrences across
1,248 series. Exact additions make 玆, 孳 and 輜 partial.
Replacing Baxter `tsri` with Hill `tṣi` in 緇 produces a literal
transcription difference, not a different historical reading.
The frozen counts are 5,941 exact, 399 partial, 31 different and
106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 4: 士, 史, 司 and 思

Restoring 駛 brings the book to 9,665 parsed occurrences across
1,248 series. Exact additions make 事, 諰 and 偲 partial.
The frozen counts are 5,938 exact, 402 partial, 31 different and
106 literal no-reading keys, all adjudicated. The original
comparison is unchanged.

### Chapter 4: 絲, 佩, 啚, 圮 and 奰

Restoring 圮 brings the book to 9,666 parsed occurrences across
1,249 series. Adding the exact 同都 cut makes 啚 partial without
removing the archived 方美 reading. The frozen counts are
5,937 exact, 403 partial, 31 different and 106 literal no-reading
keys, all adjudicated. The original comparison is unchanged.

### Chapter 4: 轡

Restoring the independent 04-60 table brings the book to 9,667
parsed occurrences across 1,250 series. The exact received
reading is 兵媚. Frozen and original comparison counts are
unchanged from the 絲–奰 review.

### Chapter 4: 不

Restoring 邳, 陪, 菩 and 胚 brings the book to 9,671 parsed
occurrences across 1,250 series. The added reading evidence
makes 不, 培, 掊, 紑, 抔, 秠, 咅, 剖, 棓, 瓿 and 部 partial
without removing the archived comparisons. The frozen counts
are 5,926 exact, 414 partial, 31 different and 106 literal
no-reading keys, all adjudicated. The original comparison
is unchanged.

### Chapter 4: 負, 婦, 某 and 畝

The distinct glosses under 房久 do not add readings. The
indefinite and plum comparisons remain separate, as do the
independent field measure and its graphic comparison.
Parsed, frozen and original counts are unchanged from 不.

### Chapter 4: 毋, 母 and 每

The inherited 毋 block retains its head and `miu`. Its gloss moves
one original match to display-only, for **333 identical, 440
display-only and 139 reading-set differences**. The 母 and 每
branches bring the parsed total to **9,688 occurrences across
1,250 series**. Frozen curated proposal classifications are unchanged.

### Chapter 5: 克, 革, 覈, 亟 and 棘

The checked 胡結 addition leaves the archived 覈 reading in place.
`05-03.json[0]` moves from exact to partial, giving **5,925
exact, 415 partial, 31 different and 106 literal no-reading**
curated comparisons. The original and parsed totals are unchanged.

### Chapter 5: 或, 洫, 衋 and 抑

The restored exact cuts move `05-06.json[5,7]` and
`05-07.json[1,2]` from exact to partial. The frozen curated
totals are **5,921 exact, 419 partial, 31 different and
106 literal no-reading**. Equivalent display transcriptions
of 侐 and 殈 were replaced without dropping distinct cuts.
The original and parsed totals are unchanged.

### Chapter 5: 意, 得 and 直

Restoring the departing 埴 beside the inherited checked
cut moves `05-12.json[2]` from exact to partial, giving
**5,920 exact, 420 partial, 31 different and 106 literal
no-reading** curated comparisons. The original and parsed
totals are unchanged.

### Chapter 5: 戠, 陟 and 敕

The departing marking cut of 識 changes `05-13.json[6]`
from exact to partial, giving **5,919 exact, 421 partial,
31 different and 106 literal no-reading** curated comparisons.
The original and parsed totals are unchanged.

### Chapter 5: 弋

The equivalent inherited spelling `dojH` is rendered
as Hill `dəyH` for 袋. The literal comparator moves
`05-16.json[16]` from exact to different, not to a missing
reading. The totals are **5,918 exact, 421 partial, 32
different and 106 literal no-reading** curated comparisons.
The original and parsed totals are unchanged.

### Chapter 5: 異, 翊, 食 and 奭

The second water cut of 瀷 and the 羊吏 reading of 食
in 酈食其 add exact witnesses without removing either
archived set. `05-17.json[4]` and `05-19.json[0]` move
from exact to partial. The totals are **5,916 exact, 423
partial, 32 different and 106 literal no-reading** curated
comparisons. The original and parsed totals are unchanged.

### Chapter 5: 力 and 賊

Restoring printed 朸 adds one parsed occurrence, with
`lik` for the Pingyuan county and `lək` for the grain of
wood and a county name. The total is **9,689 occurrences
across 1,250 series**. No original-hand or frozen curated
comparison changes.

### Chapter 5: 麥 and 來

Restoring inactive 05-22 adds eleven parsed occurrences,
bringing the book to **9,700 occurrences across 1,251
series**. The checked wheat and level arrival heads
remain distinct. The spelling references for 勑 and 猍
follow 徠 and 𧳟 respectively. No original-hand or
frozen curated comparison changes.

### Chapter 5: 則, 畟, 即, 夨, 塞 and 息

Additional exact cuts for 蝍, 堲 and 夨 make
`05-26.json[1]`, `05-26.json[2]` and `05-27.json[0]`
partial without removing the archived readings. The
curated totals are **5,913 exact, 426 partial, 32 different
and 106 literal no-reading**. The original and parsed totals
are unchanged.

### Chapter 5: 嗇, 色 and 北

Restoring 邶 with the immediate reference to 鄁 adds
one parsed occurrence, bringing the book to **9,701
occurrences across 1,251 series**. Both departing cuts
of 背 are retained. The original-hand and frozen curated
totals are unchanged.

### Chapter 5: 畐

Restoring 愊 and 蝠 brings the book to **9,703 parsed
occurrences across 1,251 series**. Additional exact cuts
for 畐, 輻 and 副 make `05-33.json[0]`, `[3]` and `[11]`
partial. The frozen curated totals are **5,910 exact,
429 partial, 32 different and 106 literal no-reading**.
The original-hand comparison is unchanged.

### Chapter 5: 備, 𠬝 and 伏

The 子結 host for 𠬝 is documented separately from
the explicit 房六 reference. Retain the inherited checked
display and distinguish both 服 and both 伏 meanings
without treating the carriage-box comparison as another
exact received head. The original, parsed and frozen
curated totals are unchanged.

### Chapter 5: 冒, 黑 and 牧

The added 媢 and 瑁 cuts make `05-37.json[1]` and
`05-37.json[2]` partial without removing the archived
readings. Chapter 5 closes with **5,908 exact, 431
partial, 32 different and 106 literal no-reading** frozen
curated comparisons. The original and parsed totals
are unchanged. The combined 冒 placement and 13-74
cross-reference remain intact.

### Chapter 6: 亙, 肎, 兢 and 弓

The exact level 緪 rope reading turns `06-01.json[3]`
from exact to partial, preserving the departing stretching
reading. The frozen curated totals are **5,907 exact,
432 partial, 32 different and 106 literal no-reading**.
The original and parsed totals are unchanged.

### Chapter 6: 厷 and 興

Exact 胡肱 鞃 adds the carriage handhold to
`06-05.json[8]` without discarding either comparison.
The frozen curated totals are **5,906 exact, 433 partial,
32 different and 106 literal no-reading**. The original
and parsed totals are unchanged.

### Chapter 6: 擤

Restoring inactive 06-07 brings the book to **9,704 parsed
occurrences across 1,252 series**. The departing form is
the printed comparison, not an exact 廣韻 head. The
original-hand and frozen curated counts are unchanged.

### Chapter 6: 䧹

Restoring inactive 06-08 adds four parsed occurrences,
bringing the book to **9,708 across 1,253 series**.
The later head 䧹 does not replace exact 廣韻 鷹,
and both 應 cuts are retained. The original-hand and
frozen curated counts are unchanged.

### Chapter 6: 豋, 氶, 徵 and 爯

Added cuts for 鐙, 澄, 氶, 丞 and 烝 make
`06-09.json[2]`, `[6]`, and `06-10.json[0]`, `[3]`, `[4]`
partial. The Hill `ciṅX` for 撜 replaces equivalent
`tsyingX` and makes `06-09.json[8]` literally different,
not missing. The frozen curated totals are **5,900 exact,
438 partial, 33 different and 106 literal no-reading**.
The original and parsed totals are unchanged.

### Chapter 6: 灷, 孕, 乘 and 升

Added cuts for 媵, 賸 and 螣 make `06-13.json[4]`,
`[5]` and `[10]` partial. The Hill `jiṅH` for 剩
replaces equivalent `zyingH`, making `06-15.json[1]`
literally different rather than missing. The frozen
curated totals are **5,896 exact, 441 partial, 34
different and 106 literal no-reading**. The original and
parsed totals are unchanged.

### Chapter 6: 夌 and 能

Restoring 㥄 brings the book to **9,709 parsed occurrences
across 1,253 series**. The two added 能 cuts make
`06-18.json[0]` partial; the frozen curated totals are
**5,895 exact, 442 partial, 34 different and 106 literal
no-reading**. The original comparison is unchanged.

### Chapter 6: 曾, 朋, 冫 and 凭

Added cuts for 增, 橧, 倗, 堋 and 馮 make
`06-19.json[1]`, `[3]`, `06-20.json[1]`, `[4]` and
`06-21.json[2]` partial. Three received 棚 cuts replace
the archived `bong` comparison in `06-20.json[9]`,
making it literally different. Restoring 僧 brings the
book to **9,710 parsed occurrences across 1,253 series**.
The frozen curated totals are **5,889 exact, 447 partial,
35 different and 106 literal no-reading**. The original
comparison is unchanged.

### Chapter 6: 夢 and 蠅

Added exact forms make `06-23.json[0]`, `[2]` and
`06-24.json[2]` partial. Restored 鱦 brings the book to
**9,711 parsed occurrences across 1,253 series**. The
frozen curated totals are **5,886 exact, 450 partial,
35 different and 106 literal no-reading**. The original
comparison is unchanged.

### Chapter 7: 系 and 奚

Restoring inactive 07-01 brings the book to **9,724 parsed
occurrences across 1,254 series**. The frozen curation
comparison has no proposal keys for this slot, and neither
its totals nor the original comparison change.

### Chapter 7: 繼 and 支

Added exact forms make `07-03.json[6]` (跂) and
`[9]` (伎) partial without dropping the inherited forms.
The restored graphs bring the book to **9,728 parsed
occurrences across 1,254 series**. The frozen curation
comparison is **5,884 exact, 452 partial, 35 different
and 106 literal no-reading**. The original comparison
is unchanged.

### Chapter 7: 企, 只 and 氏

Added readings make `07-05.json[0]` and
`07-06.json[0]`, `[5]` partial. Under 紙 the Hill
`cieX` replaces equivalent `tsyeX`; `07-06.json[8]`
is literally different, not missing. The frozen curation
comparison is **5,880 exact, 455 partial, 36 different
and 106 literal no-reading**. The original comparison
and parsed totals are unchanged.

### Chapter 7: 解

The four received cuts make `07-07.json[0]` partial
without dropping the inherited 解 readings. The frozen
curation totals are **5,879 exact, 456 partial,
36 different and 106 literal no-reading**. The original
comparison and parsed totals are unchanged.

### Chapter 7: 圭 and 巂

Added exact forms make `07-08.json[6]`, `[7]`, `[11]`,
`[22]`, `[23]` and `[25]` partial. The frozen curation
comparison is **5,873 exact, 462 partial, 36 different
and 106 literal no-reading**. The original comparison
and parsed totals are unchanged.

### Chapter 7: 規 and 兒

Added exact forms make `07-10.json[1]` and
`07-11.json[0]`, `[8]` partial. The frozen curation
comparison is **5,870 exact, 465 partial, 36 different
and 106 literal no-reading**. The original comparison
and parsed totals are unchanged.

### Chapter 7: 帝

Added exact forms make `07-12.json[1]` (揥) and
`[14]` (適) partial. Restored 滴 brings the book to
**9,729 parsed occurrences across 1,254 series**.
Frozen curation totals are **5,868 exact, 467 partial,
36 different and 106 literal no-reading**. The original
comparison is unchanged.

### Chapter 7: 知 and 是

Added exact forms make `07-14.json[4]`, `[6]`, `[7]`,
`[8]`, `[9]`, `[12]` and `[15]` partial. Restored 騠
brings the book to **9,730 parsed occurrences across
1,254 series**. Frozen curation totals are **5,861 exact,
474 partial, 36 different and 106 literal no-reading**.
The original comparison is unchanged.

### Chapter 7: 卮 and 豸

The added 宅買 cut makes `07-16.json[0]` partial
without dropping the 池爾 reading. The received 巵
spelling is a witness for the existing 卮 reading,
not a second reading. Frozen curation totals are
**5,860 exact, 475 partial, 36 different and 106 literal
no-reading**. The original comparison and parsed totals
are unchanged.

### Chapter 7: 廌

Restoring inactive 07-17 brings the book to **9,731 parsed
occurrences across 1,255 series**. Both exact 廌 cuts are
now rendered. There are no frozen curated keys for the
slot; the original and frozen totals are unchanged.

### Chapter 7: 咶 and 豕

The printed licking comparison remains distinct from
the received breathing heads, and the exact 豕 cut
adds a gloss without changing the inherited reading.
The original, frozen and parsed totals are unchanged.

### Chapter 7: 爾

Exact readings under 嬭, 濔, 薾 and 瀰 move
`07-20.json[2]`, `[3]`, `[5]` and `[10]` from exact to
partial by widening the reading sets without dropping
the archived forms. The frozen counts are 5,856 exact,
479 partial, 36 different and 106 adjudicated literal
no-reading keys. The original and parsed totals are unchanged.

The printed 𤣔 (K. 0359k) retains its inherited reading.
In the received 息淺 group, the spelling cited under 獮 is
𤣗, not 𤣔. The rhyme-book attests the autumn hunt and
‘kill’ under 獮; it does not settle the relationship between
the two rare spellings.

### Chapter 7: 麗, 蠡, 荔 and 詈

The restoration of printed 曬 brings the book to 9,732
parsed occurrences across 1,255 series. Exact cuts under
麗, 欐, 釃, 灑, 躧, 蠡 and 劙 make `07-21.json[0]`,
`[3]`, `[6]`, `[7]`, `[8]` and `07-22.json[0]`, `[1]`
partial without displacing their archived readings. The
frozen counts are 5,849 exact, 486 partial, 36 different
and 106 adjudicated literal no-reading keys. The original
comparison is unchanged.

### Chapter 7: 此

Added exact forms under 跐, 玼, 胔, 觜 and 㧘 make
`07-25.json[3]`, `[7]`, `[16]`, `[18]` and `[19]`
partial without displacing the archived forms. The frozen
counts are 5,844 exact, 491 partial, 36 different and 106
adjudicated literal no-reading keys. The parsed and original
totals are unchanged.

### Chapter 7: 斯, 虒 and 徙

Restoring printed 㥴 brings the count to 9,733 parsed
occurrences across 1,255 series. The added 敕里 cut of
褫 and the departing cut of 屣 make `07-27.json[1]`
and `07-28.json[3]` partial without dropping the archived
forms. The frozen counts are 5,842 exact, 493 partial,
36 different and 106 adjudicated literal no-reading keys.
The original comparison is unchanged.

### Chapter 7: 卑

Added exact forms under 髀, 綼, 椑, 蜱, 蠯 and 鞞 make
`07-29.json[4]`, `[5]`, `[13]`, `[17]`, `[18]` and `[19]`
partial without displacing their archived forms. The frozen
counts are 5,836 exact, 499 partial, 36 different and 106
adjudicated literal no-reading keys. The parsed and original
totals are unchanged.

### Chapter 7: 屄

Restoring the independent printed table brings the book to
9,734 parsed occurrences across 1,256 series. The comparison
reading is not an exact 廣韻 head. The original and frozen
comparisons are unchanged.

### Chapter 7: 弭

The received bow, water, and fawn glosses attach to the
existing readings. The parsed, original, and frozen counts
are unchanged.

### Chapter 7: 芈

Restoring the independent printed table brings the book to
9,735 parsed occurrences across 1,257 series. The exact
glosses are attached to the received spelling 羋, without
promoting the bear comparison. The original and frozen
comparisons are unchanged.

### Chapter 7: 買 and 賣

Restoring the departing selling member brings the book to
9,736 parsed occurrences across 1,257 series. The original
and frozen comparisons are unchanged.

### Chapter 7: 乜

Restoring the surname table closes chapter 7 at 9,737
parsed occurrences across 1,258 series. The later
sideways-glance sense is not a second received gloss.
The original and frozen comparisons are unchanged.

### Chapter 8: 毄, 鬲 and 覡

The checked 轚 cut makes `08-01.json[2]` partial without
displacing the archived departing form. Frozen totals are
5,835 exact, 500 partial, 36 different and 106 adjudicated
literal no-reading keys. The parsed and original counts
are unchanged.

### Chapter 8: 戹 and 益

The two exact 阸 and 縊 cuts are separately glossed,
without transferring the checked distress comparison
to exact 隘. The parsed, original, and frozen counts
are unchanged.

### Chapter 8: 狊

Restoring 狊, 鶪, 鵙 and 闃 brings the book to 9,741
parsed occurrences across 1,259 series. The printed
shrike variant does not become a second exact head.
The original and frozen comparisons are unchanged.

### Chapter 8: 砉, 役 and 畫

The shared exact 營隻 cut makes `08-08.json[1]` and
`[2]` partial without displacing their archived forms.
The frozen comparison has 5,833 exact, 502 partial,
36 different and 106 adjudicated literal no-reading
keys. The parsed and original counts are unchanged.

### Chapter 8: 狄, 隻, 易 and 秝

The book still has 9,741 parsed occurrences across 1,259 series.
Exact readings receive their own glosses without promoting the
inherited 易-series comparisons or changing any frozen key.
The original counts remain 333 identical, 440 display-only and
139 reading-set differences.

### Chapter 8: 朿, 冊 and 筴

Exact additions make four frozen keys partial: `08-14.json[8]`
(嘖), `08-14.json[17]` (債), `08-15.json[1]` (栅), and
`08-16.json[0]` (筴). The frozen counts are 5,829 exact,
506 partial, 36 different and 106 adjudicated literal no-reading
keys. The parsed and original counts are unchanged.

### Chapter 8: 脊 and 析

The printed trampling comparison is not an exact 脊 head, and
the exact complexion gloss remains under 皙 rather than 晳.
The book still has 9,741 parsed occurrences across 1,259 series;
the original and frozen comparisons are unchanged.

### Chapter 8: 辟

Exact additions under 辟, 躄, 僻 and 薜 make `08-19.json[0]`,
`[3]`, `[4]` and `[16]` partial matches without displacing
their archived forms. The frozen counts are 5,825 exact,
510 partial, 36 different and 106 adjudicated literal no-reading
keys. The parsed and original counts are unchanged.

### Chapter 8: 覓

Restoring exact 覓 separately from 覛 brings the book to 9,742
parsed occurrences across 1,260 series. Neither the original
comparison nor the frozen proposal counts change.

### Chapter 8: 鼏 and 簚

The exact cauldron lid 鼏 is distinct from the printed 簚
comparison. The book remains at 9,742 parsed occurrences across
1,260 series; the original and frozen comparisons are unchanged.

### Chapter 8: 糸

Restoring the exact head 糸, not 絲, brings the book to
9,743 parsed occurrences across 1,261 series. Neither the
original comparison nor the frozen proposal counts change.

### Chapter 8: 脈

The received blood-vessel spelling group, the rain word and
both 覛 cuts are distinguished in the rendering. Chapter 8
closes at 9,743 parsed occurrences across 1,261 series; the
original and frozen comparisons are unchanged.

### Chapter 9: 巠 and 殸

Exact additions make six frozen keys partial without dropping the
archived forms: `09-01.json[1]`, `[7]`, `[15]`, `[16]`, `[17]`
and `09-02.json[0]`. The frozen counts are 5,819 exact, 516
partial, 36 different and 106 adjudicated literal no-reading
keys. The parsed and original counts are unchanged.

### Chapter 9: 敬, 耕 and 幸

Exact additions make `09-03.json[3]`, `[6]` and
`09-04.json[4]` partial without dropping the archived forms.
The frozen counts are 5,816 exact, 519 partial, 36 different
and 106 adjudicated literal no-reading keys. The parsed and
original counts are unchanged.

### Chapter 9: 耿, 頃, 冋 and 熒

Exact additions make `09-07.json[4]`, `09-08.json[0]` and
`[4]`, and `09-09.json[9]` and `[13]` partial without dropping
the archived forms. The frozen counts are 5,811 exact, 524
partial, 36 different and 106 adjudicated literal no-reading
keys. The parsed and original counts are unchanged.

### Chapter 9: 嬰 and 丁

Restoring 打 and 酊 brings the book to 9,745 parsed occurrences
across 1,261 series. Exact additions make `09-11.json[2]`, `[3]`
and `[12]` partial: 5,808 exact, 527 partial, 36 different and
106 adjudicated literal no-reading keys. The original comparison
is unchanged.

### Chapter 9: 鼎 and 奠

Exact additions make `09-12.json[3]` and `09-13.json[0]`
partial. The frozen counts are 5,806 exact, 529 partial, 36
different and 106 adjudicated literal no-reading keys. The
book remains at 9,745 parsed occurrences across 1,261 series;
the original comparison is unchanged.

### Chapter 9: 成, 盈, 嬴 and 𡈼

Exact additions make nine `09-17.json` keys partial: `[5]`,
`[8]`, `[9]`, `[10]`, `[11]`, `[14]`, `[17]`, `[20]` and `[22]`.
The frozen counts are 5,797 exact, 538 partial, 36 different
and 106 adjudicated literal no-reading keys. The parsed and
original counts are unchanged.

### Chapter 9: 霝, 令 and 寧

Added exact readings make `09-19.json` keys `[0]`, `[3]`, `[7]`
and `[13]` and `09-20.json` keys `[3]` and `[5]` partial.
The frozen counts are 5,791 exact, 544 partial, 36 different
and 106 adjudicated literal no-reading keys. The parsed and
original counts are unchanged.

### Chapter 9: 晶, 井, 爭 and 觲

Added exact readings make `09-22.json` keys `[1]` and `[3]`
and `09-23.json` key `[1]` partial. The frozen counts are
5,788 exact, 547 partial, 36 different and 106 adjudicated
literal no-reading keys. The parsed and original counts are unchanged.

### Chapter 9: 晴, 平 and 甹

Added exact readings make `09-25.json` keys `[6]`, `[9]`, `[12]`,
`[14]`, `[15]`, `[21]`, `[22]` and `[24]`; `09-26.json` keys `[0]`
and `[3]`; and `09-27.json` key `[2]` partial. The frozen counts
are 5,777 exact, 558 partial, 36 different and 106 adjudicated
literal no-reading keys. The parsed and original counts are unchanged.

### Chapter 9: 竝, 并, 冥, 名, 命 and 鳴

Added exact readings make `09-29.json` keys `[1]` and `[14]`
and `09-30.json` key `[2]` partial. The frozen counts at the
chapter close are 5,774 exact, 561 partial, 36 different and 106
adjudicated literal no-reading keys. The parsed and original
counts are unchanged.

### Chapter 10: 句, 冓 and 口

Reviewed overlays on the hand-authored entries distinguish
exact cuts from inherited comparisons without editing `main.tex`.
The original comparison is now 299 matching displays, 464
display-only differences and 149 reading-set differences.
The book remains at 9,745 parsed occurrences across 1,261
series; the frozen counts are unchanged.

### Chapter 10: 寇, 后, 侯 and 厚

The hand-authored comparison is now 284 matching displays,
476 display-only differences and 152 reading-set differences.
The parsed counts and frozen comparison are unchanged.

### Chapter 10: 後, 具 and 兜

The hand-authored comparison is now 279 matching displays,
481 display-only differences and 152 reading-set differences.
The parsed counts and frozen comparison are unchanged.

### Chapter 10: 斗, 𧱓, 斲, 豆 and 鬥

The hand-authored comparison is now 273 matching displays,
486 display-only differences and 153 reading-set differences.
The parsed counts and frozen comparison are unchanged.

### Chapter 10: 朱, 主, 馵, 殳 and 壴

The hand-authored comparison is now 246 matching displays,
498 display-only differences and 168 reading-set differences.
The parsed counts and frozen comparison are unchanged.

### Chapter 10: 俞, 臾, 窳 and 戍

The hand-authored comparison is now 220 matching displays,
499 display-only differences and 193 reading-set differences.
The parsed counts and frozen comparison are unchanged. The
literal inherited 蝓 query remains visible; it is not an
independent rhyme-book witness.

### Chapter 10: 漏, 陋 and 婁

The hand-authored comparison is now 202 matching displays,
512 display-only differences and 198 reading-set differences.
The parsed counts and frozen comparison are unchanged.

### Chapter 10: 須, 乳, 走 and 奏

The book still has 9,745 parsed occurrences across 1,261 series.
Exact 盨 adds a reading without dropping its printed comparison.
The hand-authored comparison is now 201 matching displays,
512 display-only differences and 199 reading-set differences.
The frozen comparison has 5,773 exact, 562 partial, 36 different
and 106 adjudicated literal no-reading keys.

### Chapter 10: 取, 芻 and 叜

The parsed counts and hand-authored comparison are unchanged.
Additional exact readings move fifteen archived keys from exact
to partial: 5,758 exact, 577 partial and 36 different, with
106 adjudicated literal no-reading keys.

### Chapter 10: 裒, 付 and 鳧

The parsed counts and hand-authored comparison are unchanged.
Three frozen keys move from exact to partial, giving 5,755 exact,
580 partial and 36 different, with 106 adjudicated literal
no-reading keys.

### Chapter 10: 𠔼

Restoring the independent printed position brings the book to
9,746 parsed occurrences across 1,262 parsed series. The
hand-authored and frozen proposal comparisons are unchanged.

### Chapter 11: 哭 through 沐

Restoring four independent printed tables brings the book to
9,772 parsed occurrences across 1,266 parsed series. The
hand-authored comparison is unchanged. The frozen proposal
comparison is 5,736 exact, 599 partial, 36 different and 106
adjudicated literal no-reading keys. All 19 changed keys move
from exact to partial and retain their full archived reading sets:
渥, 頊, 蠋, 襡, 噣, 濁, 鐲, 瘃, 谷, 耨, 嗾, 駷, 欶, 遫, 嗽, 漱,
菐, 樸 and 轐. No key moves into the different or no-reading classes.

### Chapter 12: 工 through 蒙

Restoring 邕, 冬 and 氄 brings the book to 9,788 parsed
occurrences across 1,269 parsed series. The hand-authored comparison
is unchanged. The frozen comparison is 5,699 exact, 636 partial,
36 different and 106 adjudicated literal no-reading keys. All 37
changed keys retain their complete archived reading sets. Additions
include the chimney cut of received 囪, shown under inherited 囱,
and distinctions under the 封 and 逢 branches.

### Chapter 13: 皐 through 戊

Restoring 𠬢, 匋, 夒 and 犙 brings the book to 9,802 parsed
occurrences across 1,273 parsed series. The frozen comparison is
5,649 exact, 686 partial, 36 different and 106 adjudicated literal
no-reading keys. Fifty formerly exact keys acquire additional
readings; all retain their archived readings. 髟 stays partial
at 13-71 by design: the retroflex cut remains under 彡 at 36-24.
At 13-76 the changed keys are 楙, 蝥 and 鶩. The four 13-74
keys remain at the joint 冒 treatment under 05-37.

All 18 changed original-hand classifications are in the 周
overlay at 13-26. Twelve acquire display changes without changing
their reading sets. Six acquire readings alongside their inherited
ones: 婤 (`ṭhiuw`), 惆 (`khiuw`), 綢 (`thaw`), 裯 (`ḍiu`,
`taw`), 錭 (`daw`) and 調 (`dewH`, `ṭiuw`). The rising 周
and the inherited nested comparison list remain in place. The
original comparison is now 183 matching, 524 display-only
differences and 205 reading-set differences.

### Chapters 14–15: 告 through 賵

Restoring 告 brings the book to 9,813 parsed occurrences across
1,274 parsed series. The hand-authored comparison is unchanged.
Fourteen chapter 14 keys and six chapter 15 keys become partial
and retain all archived forms. The frozen counts are 5,629 exact,
706 partial, 36 different and 106 adjudicated literal no-reading
keys. Keep the exact checked 浩 place-name reading apart from the
general water gloss and record the exact glossless 覆 cut without
borrowing a definition from the other heads.

### Chapter 16: 高 through 淼

Restoring 敫/皦, 釗 and 了 brings the book to 9,804 parsed
occurrences across 1,277 parsed series; the hand-authored comparison
is unchanged. The frozen counts are 5,534 exact, 777 partial, 36
different and 130 literal no-reading keys. All 71 keys that became
partial retain their complete archived readings.

The 24 additional literal flags are historical misassignments,
not omissions. Twenty-two are in the conflated K. 1244 proposals
at 16-02, 16-28 and 16-29. The forms of the 羔 group remain at
16-02; 腦 and 𠜶 are at 16-28, and 呶 and 怓 at 16-29. 豹 also
has its own printed place at 17-16. The other two keys are
少 and 箾 under 小 (16-33); both retain their full archived sets
at 16-22. The literal count retains these flags as audit history.

### Chapter 17: 隺 through 豹

Restoring 卓 and 尿 brings the book to 9,817 parsed occurrences
across 1,279 parsed series. The hand-authored comparison is unchanged.
Nineteen frozen keys become partial; all retain their full archived
readings. The frozen counts are 5,515 exact, 796 partial, 36
different and 130 adjudicated literal no-reading keys. The received
checked river and drowning heads of 溺 stay under 弱; its urine
usage is cited under exact 尿.

### Chapter 18: 个 through 毀

The book has 9,822 parsed occurrences across 1,280 parsed series.
All nine hand overlays preserve the inherited blocks with their
approved gloss edits. The original-hand counts are 120 matching,
569 display-only, and 223 reading-set differences. All 18 newly
different reading sets retain every original form in the same
position; the differences are additions:

| Series | Graphs and added readings |
| --- | --- |
| 18-07 | 戲 `hie`, `hu` |
| 18-08 | 痑 `than`; 奓 `ṭaeH`; 恀 `jieX`, `chieX`; 拸 `yie`; 哆 `ṭhae`, `chieX`, `taX`, `chiH`, `taH`, `ṭaeH`; 趍 `tshiu`; 陊 `daX` |
| 18-11 | 离 `lie` |
| 18-13 | 差 `tṣhea`, `tṣheay`, `tṣheaH`; 瑳 `tsha`; 磋 `tshaH`; 瘥 `tṣheaH` |
| 18-16 | 陂 `pieH`; 披 `phieX` |
| 18-18 | 麻 block `mwəy` (on 塺); 摩 `maH`; 磨 `maH` |

Four frozen keys become partial; all retain their full archived
readings. The frozen counts are 5,511 exact, 800 partial, 36
different, and 130 adjudicated literal no-reading keys.

### Chapter 19: 果 through 衰

The book has 9,838 parsed occurrences across 1,281 parsed series.
All hand-authored blocks still render with their approved decisions.
The original-hand comparison is 62 matching, 614 display-only,
and 236 reading-set differences. All 13 newly different reading
sets retain their inherited forms. The new forms are 咼 `khwea`,
蝸 and 媧 `kwea`, 䦱 `khwea`, 盉 `ḫwaH`, 科 `khwaH`,
垝 `kiweH`, 瓦 `ṅwaeH`, 墮 `thwaX`, 箠 `ṭiwe`, 蠃 `lwa`,
脞 `tshwa`, and 夎 `tswaH` and `tswəyH`. The 夎 readings are
attached at the original branch head, not in a second entry.

Fourteen frozen keys become partial; all retain their full archived
readings. The frozen counts are 5,497 exact, 814 partial, 36
different, and 130 adjudicated literal no-reading keys.

### Chapter 20: 㓞 through 烕

The book has 9,850 parsed occurrences across 1,281 parsed series.
The original-hand comparison is unchanged. Ten frozen keys become
partial, all retaining their full archived readings. The frozen
counts are 5,487 exact, 824 partial, 36 different, and 130
adjudicated literal no-reading keys. The checked printed comparison
under 夬 and the cited 契 spelling of the ancestor's name do not
constitute additional exact heads.

### Chapter 21: 匃 through 𥄎

The book has 9,858 parsed occurrences across 1,283 parsed series.
Chapter 21 has no original-hand occurrences; the original-hand
comparison remains 62 matching displays, 614 display-only differences,
and 236 reading-set differences. All 180 frozen chapter keys retain
their archived readings. Twenty-five move from exact to partial
because the canonical set grew: 楬, 偈, 碣, 竭, 猲, 暍, 餲, 轄,
櫱, 忕, 硩, 狾, 貰, 泄, 靾, 勩, 洌, 奈, 閷, 胈, 茇, 拔,
帗, 祓 and 茷. The frozen counts are 5,462 exact, 849 partial,
36 different, and 130 adjudicated literal no-reading keys.

The restored 21-32 table contains both exact 北末 bowl spellings.
The checked 鉢 in the later canonical 本 packet is a displacement,
not a lost reading or a frozen proposal at 33-27; the comparison
survives there. At 21-38 the numeric placeholder becomes the printed
𥄎. Three secure cuts are transcribed; the separate 昔 head and the
competing 七役 and 火役 cuts are recorded without silently choosing
between them. Lettered tables do not count as numbered positions.

### Chapter 22: 氒 through 刷

The book has 9,864 parsed occurrences across 1,284 parsed series.
Chapter 22 has no original-hand occurrences, and the original-hand
counts are unchanged. All 99 frozen chapter keys retain their
archived readings. Eighteen become partial because their canonical
sets expand: 栝, 佸, 厥, 蹶, 撅, 橜, 濊, 刖, 綴, 啜, 輟,
蝃, 挩, 脫, 梲, 說, 竁 and 膬. The overall frozen counts are
5,444 exact, 867 partial, 36 different, and 130 adjudicated literal
no-reading keys.

The restored 22-15 table is the exact 力輟 head 劣 and its equivalent
𢚃, not a second primary placement of 鋝 or 埒. Keep 古忽 under the
inherited 汩 form with the received 汨 spelling documented; reserve the
separate 汨 entry for the 莫狄 river reading. Keep the two exact 軏
cuts in the existing 31-10 entry, with a comparison under 月.

### Chapter 23: 肩 through 宀

The book has 9,868 parsed occurrences across 1,285 parsed series.
Chapter 23 has no original-hand occurrences, and the original-hand
counts are unchanged. All 139 frozen chapter keys retain their prior
canonical readings. Thirty-two sets expand: 趼, 研, 繾, 閒, 僩,
揀, 讕, 欄, 員, 嬛, 渙, 讂, 旋, 嫙, 肙, 蜎, 㾓, 狷, 鞙, 㘣,
晛, 湔, 煎, 鬋, 鮮, 扁, 楄, 編, 惼, 偏, 猵 and 諞. The overall
frozen counts are 5,412 exact, 899 partial, 36 different, and 130
adjudicated literal no-reading keys.

The independently restored 武延 宀 is not a displacement or a
duplicate of the nearby 綿 and 面 tables. The corrected 古典 趼 gloss
follows 𥀹; it does not remove a reading. The 形甸 witness supports
the inherited voiced departing display for 晛 without making it an
exact Guangyun head there.

### Final numbered-series audit: chapters 33–38

The final book contains 9,897 parsed graph occurrences across 1,298
series. The canonical plan has 1,300 numbered targets: 04-29 and
13-74 are cross-reference paragraphs with no independent graph
occurrences for this parser. The eight restored headings do not
displace any earlier parsed readings. Against the chapters 29–32
book, 105 distinct frozen keys expanded, with no prior canonical or
frozen readings lost. The final TeX SHA-256 is
`67896bde98ea6c44121fe94d4e68d46bbfc693ce433a1ef12088f7c29a513fc0`.

The 6,477 frozen keys now comprise 5,103 exact reading sets, 1,208
partial matches, 36 different sets and 130 adjudicated literal
no-reading keys. Tracing the original 855 literal flags individually,
572 now have exact matches, 186 partial matches, 18 different sets
and 79 still have no parsed same-series reading. The other 51 literal
flags were not absent at the original benchmark. A literal flag
does not imply an omission: the dispositions above distinguish
intentional placements, graph or notation differences, parser
limitations and rejected proposals. No literal flag was added in
the final pass.

The original-hand comparison ends at 62 matching displays, 614
display differences with the same reading set, and 236 reading-set
differences. Of the original 48 display flags, 37 are still
display-only and 11 now differ in readings. Ten of those 11
retain the original reading set; the exception is the documented
replacement of departing `khuH` with exact level `khu` for 刳.
These counts compare renderings, not revisions to the authoritative
hand-authored source.

### Chapters 29–32

The book has 9,880 parsed occurrences across 1,290 series. Sixty-one
frozen keys expand, with no prior canonical or frozen readings lost.
The original-hand comparison is unchanged. The frozen totals are
5,207 exact, 1,104 partial, 36 different and 130 adjudicated literal
no-reading keys.

The new headings are 30-15 乀 at 敷勿 and 31-13 凸 at 陀骨 and 徒結.
They do not displace 丿 or 突. The exact 相銳 繐 follows 𦄑 for fine
yarn, and the exact 蹕 follows 䟆 for halting traffic. Retain the
distinct exact 時釧 叀 and 虎結 擷 attestations.

### Chapters 27 and 28

The book still has 9,878 parsed occurrences across 1,288 series.
Fifteen frozen keys expand, with no prior canonical or frozen
readings lost. The original-hand comparison is unchanged. The frozen
totals are 5,268 exact, 1,043 partial, 36 different and 130 adjudicated
literal no-reading keys.

The exact 讆 in the 韋 branch follows 㦣 for sleep-talking. Rising 累
follows 絫 for piling up or a small weight. Neither gloss is inferred
from the adjacent but differently defined reading.

### Chapter 26: 旨 through 米

The book still has 9,878 parsed occurrences across 1,288 series.
Twenty-four frozen keys expand, with no prior canonical or frozen
readings lost. The original-hand comparison is unchanged. The frozen
totals are 5,283 exact, 1,028 partial, 36 different and 130 adjudicated
literal no-reading keys.

The four archived keys for the literal inactive 26-32 retain their
readings at 26-16. The exact 先稽 head 屖 means tarry and does not
belong with the rhinoceros head 犀 at 26-33. The new exact reading at
26-28 fills the existing 𠂔 heading rather than duplicating the graph
as a derivative. Distinguish the exact bowing spelling 䭬 and the
inherited 䭫 comparison.

### Chapter 25: 官 through 全

The book has 9,878 parsed occurrences across 1,288 series.
Forty-six frozen keys expand, with no prior canonical or frozen
readings lost. The original-hand comparison is unchanged. The frozen
totals are 5,307 exact, 1,004 partial, 36 different and 130 adjudicated
literal no-reading keys.

Restore the independent 冠 table at 25-04. The inactive 25-13 is an
investigated cross-reference: the five graphs printed at 25-13 and
the three printed at 23-12 remain in the established joint K. 167
block at 23-12. Moving them would trade placement discrepancies
between the two identifiers; the frozen placement dispositions
remain unchanged. The checked 觼 comparison remains at 20-09.

### Chapter 24: 干 through 免

The book has 9,876 parsed occurrences across 1,287 parsed series.
Chapter 24 has no original-hand occurrences, and the original-hand
counts are unchanged. All 341 frozen chapter keys retain their prior
canonical readings; 59 sets expand. The overall frozen counts are
5,353 exact, 958 partial, 36 different, and 130 adjudicated literal
no-reading keys.

The independently restored 看 contains two exact cuts; 囝 contains
the later Min child word only, with the separate moon spelling noted
as comparison. Neither is an additional reading in an adjoining
numbered table. Keep the inherited 癉 and 曼 comparisons without
silently converting them to exact heads, and retain the independent
phonological and lexical evidence for the anomalous 人兮 臡.

### Chapter 3: 羌, 竟, 慶, 競 and 京

The book still has 9,656 parsed occurrences across 1,246 series.
Additions under 滰, 倞 and 涼 make three frozen keys partial
without dropping the archived forms. The frozen counts are
6,053 exact, 289 partial, 29 different and 106 literal no-reading
keys, all adjudicated. The original comparison is unchanged.

### Chapter 3: 更, 庚, 羹, 行 and 杏

The book still has 9,656 parsed occurrences across 1,246 series.
Exact rising 𡻚 makes one frozen key partial while preserving
its archived level reading. The frozen counts are 6,052 exact,
290 partial, 29 different and 106 literal no-reading keys, all
adjudicated. The original comparison is unchanged.

### Chapter 3: 皀, 享, 向, 香 and 央

The book still has 9,656 parsed occurrences across 1,246 series.
Added forms make 皀, 嚮, 享, 向, 佒, 泱 and 盎 partial
matches without dropping archived forms. The frozen counts are
6,045 exact, 297 partial, 29 different and 106 literal no-reading
keys, all adjudicated. The original comparison is unchanged.

### Chapter 3: 影, 光, 黃, 皇 and 冏

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 光, 洸, 恍, 潢, 橫, 獷, 擴 and 蝗
partial matches without removing archived readings. The frozen
counts are 6,037 exact, 305 partial, 29 different and 106
literal no-reading keys, all adjudicated. The original comparison
is unchanged.

### Chapter 3: 王, 永, 兄, 卬 and 宕

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 㞷, 狂, 汪, 况 and 仰 partial matches
without removing archived readings. The frozen counts are
6,032 exact, 310 partial, 29 different and 106 literal no-reading
keys, all adjudicated. The original comparison is unchanged.

### Chapter 3: 章, 尚, 上, 昌 and 長

The book still has 9,656 parsed occurrences across 1,246 series.
Exact additions make 尚, 攩, 儻, 倡 and 倀 partial matches
without removing archived readings. The frozen counts are
6,027 exact, 315 partial, 29 different and 106 literal no-reading
keys, all adjudicated. The original comparison is unchanged.
