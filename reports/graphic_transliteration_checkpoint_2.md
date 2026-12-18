# Pass 1 — graphic-transliteration implementation checkpoint

This tranche is for review. It does not complete Pass 1, authorize Pass 2, or change the canonical edition.

[Full 407-page PDF](https://github.com/nh36/My_Chinese_dictionary/releases/download/pass-1-graphic-review-checkpoint-2/book.pdf) · [Before-and-after PDF](https://github.com/nh36/My_Chinese_dictionary/releases/download/pass-1-graphic-review-checkpoint-2/before-after.pdf) · [Review prerelease and build metadata](https://github.com/nh36/My_Chinese_dictionary/releases/tag/pass-1-graphic-review-checkpoint-2)

| Population | This tranche | Cumulative / remaining |
|---|---:|---|
| Predictable-prefix punctuation only | 627 | 667 with the 40 initial `port` corrections |
| Predictable-prefix label **and** punctuation | 3 | 芭 and 荷 `bamb:` → `herb·`; 篝 `herb:` → `bamb·` |
| Other scoped position or enclosure repairs | 7 | 忠, 暈, 裹, 鵞, 朞, 稾 and 崙 |
| Han-bearing superscripts | 81 of 96 replaced | 15 remain; the decision manifest names each separately |
| Missing graphic transliterations | 85 supplied | 80 first graph-token keys and five later introductions; 336 first keys and 347 distinct printed occurrences still screen without roots |
| Retained comparison | 1 | 闊 in 20-01 is treated as a cross-series comparison, not a confirmed missing lexical analysis in that series |

The five requested non-`port` defaults account for 563 candidates: 349 `herb`, 140 `bamb`, 46 `tect`, 14 `cla`, and 14 `infirm`. `pluv` (42) and `cav` (35) bring the resolved-or-held population to 640: 627 ordinary punctuation corrections, three scoped label-and-punctuation repairs and ten holds. Han-label replacements are counted separately even where the punctuation also changed.

The authoritative Latin inventory gains `gress` 彳 from *gressus* ‘step, gait’, distinct from `grad` 癶 and `amb` 辵. Existing registry entries replace `carm` with `carn`, `gram` with `gran`, `lun` with `luna`, and `mur` with `rod` in the scoped occurrences. 匿 has `latebr` with enclosure notation, not an abbreviation ending in Greek χ. `discr` and `prior` are retained. The [decision manifest](../data/editorial/graphic_pass1_batch2.json) records the exact inherited and replacement tokens, additions and explicit Han holds; the inherited inventory and root strings remain replayable.

## Convergences and unresolved analyses

Blanket colon-to-dot normalization would change 1,481 inherited root surfaces and collapse 50 groups. The implemented inherited-root changes produce 26 convergence groups. The [convergence register](../data/editorial/graphic_pass1_convergences.json) distinguishes four intentional variant mergers, twenty cases of matching notation without identifying lexemes or series, and two inherited label problems (`herb` in 埋 and `infirm` in 尵). Its gate detects additions to or drift from the classified inherited-root groups; it is not a historical proof or a gate on all possible new-root similarities.

Twenty-five counterfactual groups have the same members as an applied group. The applied 閘/𨶩 group is additional: it involves a newly supplied gate layer, not just punctuation. The other 25 counterfactual groups are reviewed below against the received graphs and numbered attachments. No further display changes are implied by this screen.

| Counterfactual members | Why not to collapse them blindly |
|---|---|
| 34-20 巡 / 34-21 遁 / 34-22 遯 | All three use ordinary wrapping 辵, but have 巛, 盾 and 豚 respectively. A shared spelling would not justify merging the three phonetic analyses. |
| 35-02 𩿼 / 𪀌 | Both have 鳥 and 甲, but the bird is above versus left. A strong variant candidate; check whether the two witnesses intend independent forms before treating position as redundant. |
| 03-26 㞷 / 往 | Received 㞷 does not have the 彳 of 往. Audit the inherited `cess` label before deciding punctuation. |
| 36-16 恬 / 懖 | 恬 has side 忄 and 舌; 懖 has bottom 心 under 銛. The inherited placement contrast cannot be erased without checking the nested phonetic. |
| 03-03 僵 / 03-10 亮 / 倞 / 03-34 倡 | The overt 亻 of 僵, 倞 and 倡 is absent in 亮. Investigate the inherited analysis of 亮 first. |
| 01-01 岵 / 01-06 𡻮 | Both have left 山; 古 and 扈 differ. Eligible for shared notation, not a graphic-variant merger. |
| 37-02 岌 / 37-15 岦 | Both have top 山; the phonetic graphs are 及 and 立. Eligible for shared notation subject to retaining both series. |
| 32-16 嵮 / 巔 | Left versus top 山; 真 versus 顛. Check the inherited treatment of the nested 顛 before eliminating position. |
| 32-15 吞 / 32-22 呻 | Bottom 口 with 天 versus left 口 with 申. Determine whether placement is significant independently of the shared abstract value. |
| 01-01 蜛 / 01-19 螶 / 蟝 | Contrast left 虫 with the lower paired 䖵 of 螶, and 居, 巨 and 渠. Do not lose reduplication or conflate the phonetic graphs. |
| 32-15 蚕 / 32-20 蚓 | Bottom 虫 with 天 versus side 虫 with 引. Hold until the placement rule has been adjudicated for 虫. |
| 16-01 暠 / 16-06 晈 | 日 above 高 versus beside 交. This tests the same semantic placement distinction as 暈/暉, not graphic equivalence. |
| 34-13 暈 / 暉 | Author-approved `sol:` versus `sol·`; the implemented proof retains the contrast. |
| 04-02 晐 / 04-04 𣇳 | 日 left of 亥 versus above 其. Review vertical versus side notation under the same principle. |
| 33-11 晪 / 33-13 晨 | 日 left of 典 versus above 辰. Review vertical versus side notation under the same principle. |
| 19-02 裸 / 裹 | Author-approved juxtaposition versus enclosure; the implemented proof retains the superscript-x contrast. |
| 13-30 袖 / 褎 | Side 衣 versus enclosing 衣; the received phonetics are not identical. Retain the distinction pending the full clothing-layer analysis. |
| 13-64 褒 / 褓 / 13-72 袍 | The 褒 enclosure contrasts with side 衣 in 褓 and 袍; 保 and 包 are not the same received graph. |
| 16-02 饕 / 16-08 饕 | The same received shape has lower 食 in both; normalize only with occurrence-specific witnesses and without dropping either attachment. |
| 04-40 恥 / 06-18 態 | Adjacent 心 in 恥 versus lower 心 in 態. Distinct phonetic contexts and positions; not a variant merger. |
| 25-17 鴛 / 鵷 | 鳥 below 夗 versus beside 宛. Keep the written distinction pending a bird-layer decision. |
| 25-31 變 / 25-33 𢿢 | Lower 攵 under 䜌 versus side 攴 with 𤔔; check the older structures rather than equating them through `fer`. |
| 12-19 匆 / 悤 / 聰 | 心 is explicit in 悤, inherited within the phonetic in 聰, and not a separate stroke group in received 匆. Audit layers, not just separators. |
| 12-08 𢡹 / 𢤤 / 12-12 憃 | All have lower 心, but 𢤤 contains 憧 with an additional 心 layer. A shared notation requires a decision on that nested layer. |
| 10-11 㥥 / 愚 | Same 禺 phonetic with left 忄 versus lower 心. The contrast is directly analogous to the approved principle of retaining significant positional differences. |

The held default tokens include the copied `herb:` notation in the 羈/買/賣/羅/罹 comparison block, where replacing the layer alone would not justify importing the 羅 phonetic value into every comparison. The other holds are 最 (received upper component needs interpretation), 𢊰 (visible 广 rather than 宀), 髖/臗 (the 宀 layer is within 寬), and 𥟕 (the 艸 layer is within 芡). Of the additional 門 cases, 闋, 闃, 閫, 閘 and 闒 have scoped corrections; the 33-35 family retains 門 as phonetic, and 閹 needs an established 奄 value even though the graphical role of 門 is clear.

The remaining gate screen is not a list of omissions. 門 itself and 問, 悶, 捫, 聞 and 閩 in 33-35 are the whole gate graph and its phonetic derivatives. 閒/間, 開/𨵑 and 閉/閇 are inherited head/variant or subordinate-head treatments; adding `port` to the principal root would change the analysis inherited by descendants. 閑 likewise has a whole-graph root. 閵 sits under 藺 in display order, but the received 藺 actually contains 閵. 誾 is filed with 言, but the visible 門 does not establish a semantic gate. 𢠶 is filed under 患 while the received decomposition has 門 and 芯; neither source supports a routine `port·kon` change. For 閏 the calendrical reading and the inherited note leave the role of 門 open. For 闖 the gate is explicit in the early gloss and composition, but the source uses whole 闖 as the phonetic of 㶒, not a separately established 馬 value. The doorway gloss of 閃 supports the graphical layer, not a phonetic assignment to 人 or a copy of the value for 覢. 闊 retains its distinct comparison disposition.

The 㱿 cluster uses its existing `khrok` value with separately represented graphic layers; shared values for witnesses such as 叡/睿 do not merge sources or readings. The remaining missing-root figures are a work queue, not a count of confirmed errors or of individually resolved scholarly questions. In particular, do not propagate by Unicode across series or infer roots from a single Middle Chinese reading. The early 殳, 車 and 夏 clusters, provisional families such as 朱 and 主, and the remaining Han-bearing layers require further evidence review.

| Early case | Disposition |
|---|---|
| 01-01 䀇 | Both hand-edited witnesses omit a root here. The original annotation explicitly doubts the *Shuōwén* 古-phonetic account; the received 古/缶/皿 structure alone does not select a transliteration. Hold. |
| 01-02 鼔 | Both witnesses omit a displayed value, but share the established 鼓 family; supply the inherited division-marked base for the verbal graph without merging it with the drum noun. |
| 01-03 股, 羖 | Both witnesses omit the abstract value. The received flesh and sheep determiners are clear, and 殳 acts as phonetic, but the matching received reading does not choose the root or erase the reconstructed onset difference. Hold both. |
| 01-10 車, 庫 | Both witnesses omit the roots. 硨 has `lap·ka` in the integrated text; that supports investigating a 車 value, not copying `ka` across both inherited 車 readings or into 庫 without addressing the distinct onsets and the 庫 reconstruction. |
| 01-15 夏, 廈, 厦, 嗄 | Both witnesses omit a value for 夏 and its house variants. Received 厂/广 and 口 layers are evidence to retain. The rising and departing 夏 reconstructions and the two hoarseness cuts cannot be reduced to one abstract form without a separate analysis. |
| 19-07 龢 | The inherited `tibia·qoy` is printed *before* the graph. The rootless structured occurrence is a layout/ownership problem; do not insert a duplicate as if the value were absent from the printed page. |

The full regression suite passed 980 tests. Structural comparison against Checkpoint 1 found 728 changed inherited display surfaces and 85 added root nodes, with no changes to lexical records, graphic attachments or the relative order of inherited nodes. Compatibility replay still matches the frozen TeX byte for byte. Mechanical checks do not resolve competing graphic analyses.

The printed-inventory gate also verifies that all plain Latin labels in effective roots appear as entries in the compiled proof's semantic inventory. It supplements the registry check; neither gate treats an inherited Han label as an approved Latin mapping.

The full proof has all 1,300 active series destinations and no XeLaTeX missing-character diagnostics. Representative paired excerpts and full-book pages 25, 231, 360 and 405 were inspected for positional contrasts, nesting, oversets, restored roots and rare graphs. The review PDF is a separate artifact; the editable inventory and editorial dossiers are not included.
