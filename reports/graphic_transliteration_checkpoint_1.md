# Pass 1, Checkpoint 1: Graphic transliteration

## Baseline and authority

The audited edition is the public GitHub prerelease [`all-chapter-review-2026-12-17`](https://github.com/nh36/My_Chinese_dictionary/releases/tag/all-chapter-review-2026-12-17), at `ef15ae0d629c2ad1b06101cdf8ad0747951a6375`. Its 407-page PDF hashes to `88595b256f11012da5729852d6bf578f7bfab53d2b6752a775f0a1c92f2eccea` and its exact generated TeX to `0102a39c599d7f530b89cf632a1038cda8dc00eb10f6c4f07e34df5400988a31`. The [release metadata](https://github.com/nh36/My_Chinese_dictionary/releases/download/all-chapter-review-2026-12-17/build-metadata.json) pins the resources, surfaces and build engine. Neither release asset has been replaced.

The legacy canonical outputs are frozen at `c7aba1f84ff6ff45a68c953067c49f9c352491f5`: TeX `67896bde98ea6c44121fe94d4e68d46bbfc693ce433a1ef12088f7c29a513fc0`, PDF `50c4c9547a45bb1f7ed0a85e7573c4e408a69285f1075bd3679a17ad8e359270`, and [build manifest](../build/book.manifest.json) `53d6def58338b557ee9e12b311176b7a869a7f7bed7e452c09230beca2d1f3e0`. The hand-edited [`main.tex`](../main.tex) (Git blob `34c43523a2b0d328f0d50128b01b164f3ef5ce27`) remains the primary record of inherited authorial notation; the legacy output integrates it with selected earlier and generated material. The structured store preserves a byte-exact replay of that integrated TeX as well as a different, ordered semantic projection. The frozen store archive and the separately restored Pass 1 working archive are documented privately.

| Baseline measure | Count |
|---|---:|
| Series positions | 1,305: 1,298 tables, 2 active cross-references, 5 inactive |
| Graphic occurrences | 9,903: 9,902 printed, 1 intentionally nonprinting |
| Distinct recorded graphic token sequences | 9,692; includes image identities |
| Reading records | 14,183 |
| Lexical gloss records | 11,910 |
| Structured notes | 4,610; 21 footnotes printed in the review edition |
| Printed structured transliteration surfaces | 9,866 |
| Image references by distinct asset | 16 |

`tests/test_migrate_editorial_inventory.py`, `tests/test_editorial_model.py` and `tests/test_export_editorial_publication.py` protect parsing, layout and publication boundaries. Compatibility replay preserves original bytes; ordered surface comparison checks that graph, root, reading, gloss, footnote and comparison surfaces survive projection. Glyph diagnostics and named PDF destinations test presentation and coverage, not whether an individual graphic explanation is correct.

## Notation and screening

Hill (2015, pp. 51–53, [DOI](https://doi.org/10.1163/2405478X-00801003)) separates the abstract phonetic value from abbreviated Latin semantic determiners and originally distinguishes horizontal arrangement, vertical arrangement and containment. Hill (2023, [DOI](https://doi.org/10.1163/19606028-bja10028)) describes the separate Middle Chinese transcription system. The local copies, `main.tex`, the earlier pilot, the [conceptual specification](../conceptual.md) and the canonical semantic registry were used here. The dictionary retains `port` from the hand inventory rather than the article's older `por`.

The [approved revised specification](../docs/second-editorial-campaign.md#approved-notation-for-pass-1) makes `·` unmarked, reserving `:` and enclosure `x` for meaningful exceptions. Prefix and suffix are not interchangeable. The audit found **7,538** graphic superscripts in **575** distinct spellings, **26** roots with multiple superscripts, **1,356** with division oversets and **1,302** with numbered values. `discr` occurs in four roots and `prior` in two. Repetition and combinations such as `qay:qay` are inherited structural notation, not candidate semantic separators. The complete [audit JSON](graphic_transliteration_checkpoint_1.json) retains spellings, scoped occurrences and counts; these are observations of the edition, not endorsements.

The other approved defaults were screened but not applied. Prefix counts in dot / ordinary colon / raised colon order are `cla` **1 / 2 / 12**, `herb` **46 / 23 / 326**, `bamb` **20 / 12 / 128**, `tect` **8 / 2 / 44**, and `infirm` **77 / 0 / 14**. There is also one inherited suffixal `·infirm`. Review these against graph function and collision evidence before applying any batch; neither prefix frequency nor spatial arrangement proves an analysis.

## Controlled correction: 門 (GT-001)

The 44 occurrences comprise **37 `port˸`, 3 `port:`, and 4 `port·`**. The three ordinary colons are already present in hand-authorial forms for 闍, 閭 and 䦱. The mixed surfaces also occur in the structured review input; this is not a XeLaTeX substitution. In the retained analyses the gate is an ordinary enclosing determiner. The [approved scope](../data/editorial/graphic_port_decisions.json) normalizes 40 occurrences to `port·` and leaves four unchanged. 闕 keeps its division overset, 闔 keeps its numbered value, 關/関 keep their second `ser` layer, and 𠑆/𨇧 keep their outer `hom`/`ped` layers. The revised exact projection differs from the published review TeX by these 40 token substitutions and nothing else; frozen replay is unchanged.

Local CJKVI IDS screening found 26 other series/graph pairs with direct 門 evidence or a standalone 門. These are **not extra approved edits**. Each was checked against its retained role and phonetic parent:

| Occurrences | Disposition at this checkpoint |
|---|---|
| 門, 聞, 問, 悶, 捫, 閩 (33-35) | Preserve the 門 phonetic series. In particular 聞 and 問 retain `myn` with suffixal `aur` and `or`, not semantic `port`. |
| 闊 (20-01) | Separate occurrence without a root; the explicit `port` form is under 22-01. Do not copy the latter analysis into a different series. |
| 閒, 閑, 開, 閉, 閏, 閃, 闖 | Retain head status; treat a named component in IDS as evidence, not an instruction to add a superscript. 閃 also screens as lacking a root. |
| 間, 𨵑, 閇 | Retain inherited attachments to 閒, 開 and 閉, respectively; changing their internal analysis is outside the punctuation correction. |
| 闃, 誾, 𢠶, 開, 閵, 閫, 閘, 闒, 閹 | Compare the established parent and root before adding or reassigning a layer. 闃 has 狊 as parent but no determiner label; 闋 has 癸 as parent and `tect·` in the inherited root; 閹 lacks an explicit root. These are substantive candidates, not mechanical normalizations. |

**Collision audit:** The actual scoped substitutions produce **zero new collisions**, comparing against all 9,866 root surfaces while retaining phonetic values, oversets, numbers and remaining punctuation. Existing shared surfaces such as 閨/闚 and 關/関 are not introduced by the change; the former remain separately headed and the latter already share the same graphic analysis. Broader simplification is a different question: 忠/忡 still differ by suffix versus prefix; removing the sole distinction in 暈/暉 (`sol˸`/`sol·`) and 裹/裸 (`vest˸`/`vest·`) would lose potentially significant vertical or enclosing information. 鵝/鵞 currently differ only in suffix punctuation around `av`; their convergence is a candidate for an intentional variant merger, not an approved change to either lexical record.

## Han superscripts and Latin inventory (GT-003)

The complete inventory is the audit's [`han_superscripts`](graphic_transliteration_checkpoint_1.json) field: **84 spellings, 96 occurrences**. Of these, **73 spellings (82 occurrences)** have an exact graphic entry in the existing inventory, including `trit` 麥, `brach` 尋, `lect` 爿, `sell` 几, `fenestr` 囧, `cucur` 瓜 and `leg` 柬. Exact lookup is a candidate mapping, not proof of semantic function in the occurrence. The registry has 328 entries and 326 distinct abbreviations; the audit also flags five unregistered simple alphabetic surfaces (`carm`, `gram`, `latebrχ`, `lun`, `mur`) for separate comparison against special syntax and earlier decisions.

| Unmatched surface(s) | Initial recommendation, not applied |
|---|---|
| `彳·` in 𢕕 (38-29) | Propose **`gress`**, Latin *gressus* ‘step, gait’, if 彳 is confirmed as the movement determiner. 彳 is independently visible beside 參; `grad` is already assigned to 癶, and `amb` to 辵. `gress` is unused in the registry. |
| `户·` in 戺, 扃 | Reuse **`ost`**, Latin *ostium* ‘door’, if the author confirms 户 as the relevant graphic variant of registered 戶. |
| `襾˸` in 覆 | Check reuse of **`velam`**, Latin *velamen* ‘covering’, registered for 覀; IDS shows 覀 in 覆, whereas the inherited root names 襾. Do not collapse graphic identities without review. |
| `˸云` in 藝, 侌; `𨸏·` in 隕 | Check conditional reuse of **`nimb`**, Latin *nimbus* ‘cloud’, or **`tum`**, Latin *tumulus* ‘mound’, respectively, only after confirming the role and variant relationship. A role established in one occurrence does not transfer to the other. |
| `·冘`, `·爭`, `˸甲`, `˸𢀜`, `𦣞·`, `𭯍˸` | No new labels proposed. Test historical/phonetic layers and received graphic analysis first; the inventory contains both ambiguous and potentially non-semantic material. |

Do not update the authoritative inventory or printed list with unapproved forms. At Checkpoint 2, review the proposed stem and reuse candidates together with the recorded duplicates/conflicts and verify their printed representation.

## First introductions and remaining decisions

Of **9,689** first printed graph-token keys linked to readings, **416** lack a structured root at their first occurrence: 332 members, 76 principal heads, eight subordinate heads. These are **candidates**, not 416 confirmed omissions. Later occurrences, shared values, analogical comparisons and legacy layout can affect their interpretation. 瞯 in 23-05 is a confirmed displayed gap (Middle Chinese reading and gloss but no `ocul` root). The displayed 瞷 has `ocul·ken` under 間. Confirm a shared graphic value without transferring its reading or gloss. In 01-03 both 股 and 羖 lack an explicit root despite the inherited shared 殳 analysis; the comparison does not fix a single abstract value. At 01-01 䀇 lacks a root and its received analysis was already treated with caution.

The model has occurrence parentage and ordered root records, but a root's raw TeX does not encode the distinction between historical phonetic identity, approved abstract value and determiner function. The pilot stores an anchored presentation decision beside the original: it is not a general composition parser. For later implementation, define only the minimal fields needed by the approved analyses and extend the same regression approach.

**Authorial decisions for Checkpoint 2:** confirm the 瞯/瞷 graphic treatment; decide the suggested variant merger of 鵝/鵞 and the specific retained contrasts for 暈/暉 and 裹/裸; review `gress`, the variant-reuse proposals and the ambiguous non-semantic cases; decide how to treat unlabelled gate candidates and the 闋 `tect` analysis. The [issue ledger](../data/editorial/second_campaign_issues.json) records these and the deferred fǎnqiè, gloss, lexical-identity, apparatus, typography and palaeography work.

**Regression checks established:** manifest-scoped and stale-anchor checks, preservation of phonetic detail and other semantic layers, collision detection, full superscript and first-root screening, unchanged compatibility replay, and the complete ordered semantic audit. The one-page before/after PDF sample has been visually checked for ordinary dots, chained layers, oversets, numbers and a rare image glyph. The review baseline and canonical published edition remain unchanged. The dictionary-wide accuracy and completeness gates remain open.
