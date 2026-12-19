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

The published example establishes `yang` > `yaṅ`. The implementation also
omits an inferred `i` for other initial-y syllables; that extrapolation still
needs a category-by-category review. The tentative treatment of rounded
chongniu `jwi` > `ywi` keeps `w` before the following vowel. The article
illustrates unrounded `ji` > `yi` but does not explicitly settle this
ordering; the implementation marks it provisional.

The parsed syllable structure distinguishes initial, written division medial,
rounding, chongniu, nucleus, coda and tone. It is an initial structural parser,
not a validated exhaustive phonological grammar: its nucleus may retain
complex vowel strings, and acceptance does not establish a valid historical
category or its association with a particular graph. Unsupported spellings and
checked syllables with X/H are rejected. The Mand2MC forms `swrit`, `thegX`,
`p`, and `hwj+jX` are quarantined. No conclusion about the correct intended
reading follows merely from rejection. Historical vowel spellings æ/ae,
ɛ/ea and +/ɨ share a normalized category; original strings are retained.

The crosswalk uses the converter's parsed categories for its Mand2MC comparison
and records empirical Mand2MC mappings separately. It still compares printed
Hill forms literally for hand-authored and generated readings, and therefore does
not yet reliably distinguish all equivalent legacy spellings. Further work is
needed on the full initial-y and rounded-chongniu inventories, category grammar,
reverse conversion, source-specific reading validation, and migration of the
canonical book. A nonmatch is not proof of a missing reading.

The 9,251 comparable Mand2MC rows yield 9,247 accepted and four unresolved
inputs with the current parser; 8,170 accepted outputs exactly match its legacy
NWH field and 1,077 differ. These figures measure consistency with a historical
data source, not transcription accuracy. They also include the intentionally
changed initial-y and rounded-chongniu policies and must not be used to adjust
the published rules to the spreadsheet.

### Working dictionary

The [Pass 2 closeout](second-editorial-campaign.md#pass-2-closeout-hill-2023)
uses the published scheme in the review edition, not in the frozen replay
or the canonical build. `scripts/standardize_editorial_mc.py` generates
occurrence-level `mc_display` fields without changing the inherited reading,
gloss IDs, or source verification. It uses exact paired historical spelling
evidence and exact cut or speller-category evidence, not a graph-only join.
Manual decisions are anchored to the inherited reading or the exact note
clause. The review renderer and `scripts/apply_fanqie_pass.py --audit-existing`
use the same decision; unresolved readings do not train the cut network.

The rounded rank-IV `ywi` sequence remains an editorial extension of the
paper’s `yi` convention, recorded where used. Editorial interpretations
of annotated or cross-edition cuts are separate from notation decisions;
their transmitted surfaces and source evidence remain inspectable.

### Reverse conversion

`reverse()` searches normalized Baxter spellings through the same forward
rules and returns every candidate it finds. It checks each candidate by
forward conversion. It returns `ambiguous` when distinct normalized spellings
produce the same Hill spelling (for example `dzieng` and `dzjeng` both
produce `dzieṅ`), and `unresolved` when no candidate is found. Literal
Baxter spellings `æ`/`ae`, `ɛ`/`ea` and `ɨ`/`+` are normalized rather than
claimed to be recoverable. This is a conservative inverse of the implemented
parser, not an exhaustive independent proof of Middle Chinese categories.
All 56 printed word occurrences in Tables 2–3 round-trip to their normalized
Baxter spellings. In a check of 3,016 distinct accepted Mand2MC Baxter forms,
all 3,016 appeared among the inverse candidates; 2,124 returned one candidate
and 892 returned multiple candidates. These are counts of spellings, not a
measure of the correctness of readings assigned to characters.
