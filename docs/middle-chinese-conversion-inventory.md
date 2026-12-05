# Middle Chinese transcription tools: inventory and validation

This inventory concerns transcription of attested Middle Chinese forms, not Old Chinese reconstruction or lexical source selection. Source forms remain unchanged. A match with the historical Mand2MC spreadsheet does not by itself establish the correct transcription.

## Existing implementations

* `Excavated-text-selection/tools/hill_mc.py`, a local, unversioned file, is an existing Baxter-to-Hill converter. The adjacent `test_hill_article.py` checks 59 examples from Hill (2023), tables 2–3 and §3, and 12 decisions recorded there as Hill's on 2 November 2026. Its provenance must be confirmed before treating that record as a definitive editorial ruling. It has no inverse conversion. It raises an exception for some unsupported input. Its rounded chongniu ordering differs from the dictionary's provisional code and needs adjudication.
* `scripts/mc_baxter_hill.py` is the dictionary's conservative forward implementation. It now reproduces the same 59 published examples, accepts older lowercase tone letters, records each rule and refuses unsupported syntax. Its `y`-initial handling follows the above recorded decision, which differs from one table example in the article. Its rounded chongniu handling is provisional, not validated by those 59 examples. It has no inverse conversion. The original source spelling is returned separately.
* `scripts/mc_orthography.py` performs narrowly guarded orthographic cleanup; it is not a transcription converter. `scripts/mc_resolution.py` selects evidence among reading sources, rather than converting transcription systems.
* `Schuessler work/scripts/import_mc_readings.py` parses and normalizes forms for approximate matching. Those operations can lose distinctions, and cannot safely be reversed into a transcription conversion.
* The accessible `tresoldi/chinesefst` revision `57d0019757d694d23dc3cdce6b2f4b68bb546ad7` has a 12-byte `chinese.foma` containing only a demo command. It does not provide a usable converter in that revision.

The local implementations have overlapping scope. The dictionary implementation is retained provisionally because it has a structured result and explicit unresolved state; it incorporates the discovered y-initial convention and published-example tests. It is not yet a consolidated authoritative library. Do not copy it to other projects or replace their converters until rounded chongniu, the remaining discrepancies, provenance and an inverse strategy have been resolved. A future shared library could be installed as a versioned package and imported by both projects; its release and backward compatibility should be independently tested.

## What the sources establish

[Hill 2023](https://brill.com/view/journals/clao/52/1/article-p40_2.pdf), §3, describes the published correspondence: Baxter `o` is rendered `ə`; Baxter `h` and `x` are distinguished as `ḫ` and `h`; the glottal initial is written `・`; initial series, medials, codas and tones have explicit correspondences. Hill gives `pje` → `pie` and `pjie` → `pyie`, preserving chongniu. A systematic inverse must report ambiguity wherever these conventions do not determine a unique Baxter spelling; matching-normalization is not an inverse.

With the checked-in Mand2MC CSV, 9,251 rows contain both transcription fields. The local earlier converter gives 8,299 exact matches, and the current implementation 8,304; 8,297 match under both. The latter leaves 947 differences, including 429 attributable solely to the published glottal sign `・` versus the spreadsheet's `q`, and three rejected by the current grammar. These categories are mechanical and do not determine whether an individual spreadsheet form is correct. Many other differences involve historical notation and initial or medial conventions and require source-specific analysis. The earlier total of 8,177 predated adopting the locally recorded y-initial convention; the spreadsheet has ten rows without both fields, not thirteen. The 13 earlier cases refer instead to disagreements in a separate empirical held-out comparison.

The empirical map is a source-evidence lookup, not a rule system: identical Baxter forms in different rows can have conflicting NWH values. Its held-out split can also contain identical syllables in both partitions, so it is not an independent test of phonological generalization. Case-level investigation must preserve all original values and consult category/fanqie evidence before proposing a correction.

## Mechanical classification of the 947 nonidentical rows

For each of the 9,251 rows with both normalized fields, compare `convert(normalized_mc_bs).nwh` with `normalized_mc_nwh`. Count exact matches first; among nonmatches, identify cases differing only in `・` versus `q`, then substitute `q` for `・` in the proposed form and group the remaining minimal character edits. This is a classification of *written differences*, not a diagnosis of the underlying phonological category:

| Difference in the converted form → spreadsheet form | Rows |
| --- | ---: |
| `・` → `q` only | 429 |
| `ḫ` → `h` only | 260 |
| Delete `i` | 92 |
| `h` → `x` only | 87 |
| Delete `y`, insert `i` | 47 |
| `j` → `ź` only | 22 |
| Delete `y` | 5 |
| Unsupported input syntax | 3 |
| `ḫ` → `h` plus `j` → `i` | 1 |
| `h` → `ḫ` | 1 |
| **Total** | **947** |

For example, the `ḫ` → `h` class contains 禍 Baxter `hwaX`, converted `ḫwaX`, spreadsheet `hwaX`; the `h` → `x` class contains 瞲 `xwet`, converted `hwet`, spreadsheet `xwet`. These show the published initial-symbol correspondence against legacy display, not a basis for changing printed book forms. The 92 deletion cases include 也 `yaeX` → `yiaeX` against spreadsheet `yaeX`; the 47 rounded-medial cases include 隋 `xjwieH` → `hyiweH` against spreadsheet `hiwieH` (after the `x`/`h` orthography is accounted for in the normalized input). These classes require category-level verification and must not be used as automatic correction rules. The two multi-feature cases and the three rejected strings need individual investigation. The classification is based on the checked-in normalized columns; it does not replace examination of the original fields.
