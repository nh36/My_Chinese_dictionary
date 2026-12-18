# Second editorial campaign

The public [all-chapter review edition](https://github.com/nh36/My_Chinese_dictionary/releases/tag/all-chapter-review-2026-12-17) establishes a reproducible editorial baseline, not proof that every inherited analysis is correct. The legacy canonical edition remains the default. Preserve both frozen representations and record scholarly revisions separately.

| Pass | Subject | Objective |
|---:|---|---|
| 1 | Graphic transliteration | Correct phonetic values, Latin semantic superscripts, positional punctuation and missing graphic transliterations; complete the Latin label inventory. |
| 2 | Fǎnqiè romanization | Determine source-sensitive Hill Middle Chinese romanization independently of exact attestation verification. |
| 3 | Gloss completeness | Supply missing definitions and explain cited Chinese expressions. |
| 4 | Lexical identity | Harmonise definitions for readings of the same word without erasing genuine semantic distinctions. |
| 5 | Footnotes and apparatus | Recover substantive original observations and attach them at their proper graphic or reading scope. |
| 6 | Typography | Regularise spacing, commentary size and visual hierarchy; establish PDF-level layout checks. |
| 7 | Palaeography | Reassess historical phonetic relationships and *Shuōwén jiězì* analyses and document illustrations. |

Scholarly English is a concern throughout, but not a wholesale revision in Pass 1. **Only Pass 1 is authorized.** The next pass and the completion of each pass require explicit authorial approval. A decision to share a review PDF is not approval to replace the canonical edition.

## Status: Pass 1, Checkpoint 2 — implementation in progress

The [implementation report](../reports/graphic_transliteration_checkpoint_2.md), [batch decisions](../data/editorial/graphic_pass1_batch2.json), and [convergence register](../data/editorial/graphic_pass1_convergences.json) record the current corrections and open cases. They supersede the corresponding proposals below, not the frozen baselines. Only Pass 1 remains authorized; this checkpoint is not a request to adopt the structured edition.

The [reading-anchored continuation](../reports/graphic_transliteration_anchored_additions.md) records the next 16 restored roots and distinguishes real omissions from already printed but unstructured values. The [source-backed Han adjudications](../reports/graphic_transliteration_han_adjudications.md) distinguish five further corrections from ten explicitly held historical analyses.

The [next reading-anchored tranche](../data/editorial/graphic_pass1_recoveries.json) adds `vex·lay` for 施: the *Shuōwén* distinguishes the banner determiner 㫃 from the phonetic 也 (Taiwan MOE entry A01761 and the [CUHK character database](https://humanum.arts.cuhk.edu.hk/Lexis/lexi-mf/search.php?word=%E6%96%BD)). 賒 shares `conch·la` with the equivalent spelling 賖 without merging the printed entries. The inherited 矩 base in 榘 retains the arrow layer and division overset alongside the added wood layer. The 12-06 winter head 冬 uses `tuṅ`, supported by the same winter and surname reading in 15-03; four 東 comparisons stay rootless rather than being presented as derivatives of 冬. The listed 句 in 10-01 does not repeat the `ko` printed immediately before it. The tranche also recovers the printed roots of 怖 and 彫 and corrects ownership of the inherited `tibia·qoy` for 龢 without moving the display or changing 和. Exact anchors preserve the original typography in compatibility replay.

The ox graph 犙 receives `bos·sum` in its dedicated table on the strength of the attested 牛+參 structure and the same three-year-old-ox reading in 38-29. This does not resolve its three readings' different rhymes. The 罷 and 羆 occurrences in the broader 18-03 grouping remain comparisons; their dedicated table is 18-17.

There are now 106 additions, two literal recoveries and one ownership correction. Of 323 rootless structured occurrences (314 first graph-token keys), 315 await analysis, seven are deliberate comparisons, and one shares the already printed head value.

The [held-position review](../data/editorial/graphic_pass1_position_review.json) applies four predictable-prefix corrections and gives individual reasons for six remaining holds. 髖 and 臗 retain the inner roof of the phonetic 寬, and 𥟕 retains the inner plant layer of 芡. In 𢊰 the dwelling determiner is 广 (`lax`), not 宀 (`tect`). Of the 640 predictable-prefix candidates, 631 now use a corrected default, three were corrected through earlier scoped label repairs, and six remain held.

The same review normalizes 13 ordinary lower 鳥 layers to suffixal `·av`. 鴛 keeps an ordinary vertical colon, `:av`, to remain distinct from 鵷 at their shared displayed base; unlike 鵝 and 鵞, their phonetic graphs are not positional variants. The enclosed 鳥 forms, irregular inherited 鳳 and the prefix or nested cases remain outside this tranche.

Sixteen ordinary upper net layers now use `nass·`. 罟 and 䍛 still differ by the division on the latter's base; 䍖 and 罦 retain their preexisting equal display but distinct phonetics and readings. The *Shuōwén* witnesses support the net in 署, 罕 and 罻. For 禽, the historical long-handled net has ordinary suffixal `·nass`, without claiming the received graph literally contains 罒. Individual holds remain for 罔 (enclosure), 置 (role of 直 in the early analysis) and 𦊮 (unresolved graphic and lexical association).

Nineteen lower 手 occurrences now use `·man`, including both separately printed 掔 occurrences and division- or number-bearing values such as 摮 and 攀. 擊, 摩 and 擪 are held individually for the inherited reversal or possible enclosure. There are now 691 punctuation corrections beyond the original 40 門 changes. The 806 remaining colon-bearing superscript tokens include significant and explicitly held uses and are not an error count. The reviewed changes preserve the 26 applied convergence groups and the 50-group blanket-change counterfactual.

GT-009 distinguishes chapter 10 placeholders from missing determiner layers. In Schuessler (2009, pp. 149–151), 朱 contrasts the red and dwarf group with the retroflex trunk and spider group; 咮 also has checked comparisons. 主 similarly includes dental, retroflex and voiced branches; 注 itself has more than one historical analysis. In 壴 the head, the 尌/樹 group and 廚 cannot be made identical simply because all use the same rime domain. 俞 has the strongest candidate base: Schuessler and Baxter–Sagart independently use a lateral for the level assent reading, and Schuessler connects the boat word and several derivatives to that base. A numbered proposal must account for the existing `lo` of 10-25 窳 and leave the separate surname and 侯 comparisons intact. Do not copy any of these provisional labels into member transliterations while the family's base is still under review.

The baseline, controlled 門 correction, population diagnostics and revised notation specification are in the [Checkpoint 1 report](../reports/graphic_transliteration_checkpoint_1.md). The [structured issue and deferred-work ledger](../data/editorial/second_campaign_issues.json) records authorial decisions, outstanding analyses, evidence and checks; [GT-001](../data/editorial/graphic_port_decisions.json) is the accepted scope of the initial correction. The [machine-readable audit](../reports/graphic_transliteration_checkpoint_1.json) records all Han superscripts, the first-root screen and the collision results. The actual correction is carried in the separate private working store; it has not been applied to published assets.

Checkpoint sequence: **1** baseline, diagnostic and controlled correction; **2** authorial adjudication of proposals and exceptions; **3** representative implementation pilot; **4** dictionary-wide execution; **5** final audit and acceptance. At the end of Checkpoint 1, GT-002–004 and GT-006 require decisions or contextual adjudication and GT-005 remains under investigation. Do not treat successful screens as scholarly closure.

Resume from the recoverable Pass 1 checkpoint named in the private handoff, not by regenerating from `main.tex` or the frozen replay. For a fresh diagnostic, run `python3 scripts/audit_graphic_transliterations.py --inventory "$review_baseline_store" --output "$scratch/graphic-audit.json"`; add `--store "$new_private_store"` to persist the scoped presentation decisions. The input is the structured review baseline; compare any regenerated output to the pinned release before adopting it. Keep correspondence, unpublished source material and working-store archives out of Git.

## Approved notation for Pass 1

Use the **single middle dot `·`** as the default separator between determiner and phonetic. A prefixal or suffixal superscript expresses its placement in the analysis, not a mandatory inference about physical layout. Use ordinary `:` within the superscript only for significant vertical relationships and superscript `x` only for significant enclosure. Avoid the raised Unicode colon `˸` in new decisions; retained inherited forms are evidence, not examples of the new default.

The approved ordinary prefix forms are `port·` 門, `cla·` 囗, `herb·` 艸, `bamb·` 竹, `tect·` 宀 and `infirm·` 疒. These are defaults only when the component is identified as semantic. Preserve chained or suffixal layers, repeated components, subordinate phonetics, division oversets, numbered values, `discr` and `prior`. Graphic variants can share a transliteration where the analysis is the same. Do not use a decomposition or Unicode identity as the analysis.

The governing principle is *minimal sufficient graphic information*. For approved ordinary cases, record the base phonetic, its abstract value and the determiner and its placement; add an exceptional relation only when it carries information. Preserve inherited text and provenance and render an approved decision from structured data; do not edit the generated TeX or treat the proposal register as an approved inventory.
