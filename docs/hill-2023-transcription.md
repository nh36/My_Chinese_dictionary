# Hill 2023 transcription: implementation status

The normative source is Nathan W. Hill, “An Indological transcription of
Middle Chinese,” *Cahiers de Linguistique Asie Orientale* 52 (2023), 40–50,
https://doi.org/10.1163/19606028-bja10028. The machine-readable working
specification is `data/hill_2023_transcription_spec.json`. The fixture
`tests/fixtures/hill_2023_tables_2_3.json` records every word occurrence in
Tables 2 and 3, p. 49, by line, including 陽 `yang` / `yaṅ`. Its spellings
preserve the lowercase tone letters printed in those tables; tests capitalize
them in accordance with §3.5, p. 48. The archived November 2026 converter and
its decisions remain in `tests/fixtures/hill_mc_20261102/`; they are historical
and do not override the article.

**Working-dictionary convention (authorial clarification):** Baxter initial
`y` represents both the palatal glide and division III. Hill writes those
separately as `y-i`: `yengX` → `yieṅX`, `yuwng` → `yiuwṅ`. A written `i`
already present in the rime is not doubled. The published `yang` / `yaṅ`
example remains a literal quotation from Table 3; it is not the working
rule. `convert(..., published=True)` is for checking literal examples.

The converter separates initial, division, rounding, chóngniǔ rank, nucleus,
coda and tone. Rounding `w` precedes the vowel (`ḫiwɨyX`); the `w` in the
nucleus `uw` is not a prenuclear marker. Rank-IV `ywi` extends the article's
`yi` convention to rounded readings. The review does not promote a spelling
to rank IV merely because an imported source has `jwi`: it checks the exact
source category independently. An example is 怴, retained as `hiwit` rather
than inferring rank IV from the imported `xjwit`.

The parser rejects unsupported spellings and checked syllables with `X` or
`H`. The raw Mand2MC forms `swrit`, `thegX`, `p`, and `hwj+jX` are preserved,
not normalized in place. Conversion or successful validation does not attest
a reading for a graph.

### Working dictionary

The [Pass 2 closeout](second-editorial-campaign.md#pass-2-closeout-hill-2023)
uses the working convention only in the review edition. `closeout_editorial_mc.py`
applies occurrence-scoped decisions to the private checkpoint, compares
exact inherited/Mand2MC pairs and the pinned *Guǎngyùn* category catalogue,
and verifies the frozen replay and all inherited reading, gloss, and source
attachments. The same display validator audits lexical readings, comparisons,
footnotes, prose and paired cuts, including repeat occurrences. Raw source
spellings retained verbatim are marked as quotations. The review renderer
and cut audit use the same normalized displays; unresolved notation does not
train the cut network.

### Reverse conversion

`reverse()` searches normalized Baxter spellings through the same forward
rules and returns every candidate it finds. It checks each candidate by
forward conversion. It returns `ambiguous` when distinct normalized spellings
produce the same Hill spelling (for example `dzieng` and `dzjeng` both
produce `dzieṅ`), and `unresolved` when no candidate is found. Literal
Baxter spellings `æ`/`ae`, `ɛ`/`ea` and `ɨ`/`+` are normalized rather than
claimed to be recoverable. This is a conservative inverse of the implemented
parser, not an exhaustive independent proof of Middle Chinese categories.
The frozen Table 2–3 source fixtures remain unchanged; reverse conversion
uses the working convention, not the literal Table 3 spelling.
