# Mand2MC held-out transcription discrepancies

The existing crosswalk trains a lookup on four of every five rows of
`data/derived/mand2mc.csv`, in source order, and tests the fifth. Thirteen
held-out rows have a unique training mapping that differs from that row's NWH
form. A unique training value is not proof of a correct conversion. The table
retains both source values; “rule” is the output of the current provisional
Baxter-to-Hill converter. It is not a correction to Mand2MC or to the book.

| Source row | Graph | Baxter | Recorded NWH | Training mapping | Rule | Assessment and next action |
|---:|:---:|---|---|---|---|---|
| 402 | 𦑥 | tsyoH | cəH | ciəH | ciəH | Medial omitted in the recorded form relative to the rule. The Ministry of Education treats 𦑥 as a variant of 翥; the transmitted 廣韻 has 翥 under 章恕切. Verify the precise variant and category before amending either source. |
| 1177 | 悍 | hanH | ḫanH | hanH | ḫanH | Initial symbol difference; recorded form follows the provisional rule. Check the original source and initial category, not majority vote. |
| 1762 | 㜏 | hjun | hiun | ḫiun | ḫiun | Initial symbol difference; recorded form differs from rule. Check initial category and source transcription. |
| 1782 | 船 | dzywen | źiwen | jiwen | jiwen | The difference is an initial, not merely a medial: the Guangyun's 食川切 places 船 in the 船 initial category. Check whether the NWH source intended a different initial convention or contains a transcription error before correction. |
| 1977 | 繯 | hwenX | hwenX | ḫwenX | ḫwenX | Initial symbol difference; recorded form differs from rule. Check each cited Guangyun location and reading. |
| 3322 | 芸 | hjunH | ḫiunH | hiunH | ḫiunH | Initial symbol difference; recorded form follows the rule, while the sole training form does not. Verify initial category and the two lexical records. |
| 4382 | 玁 | xjemX | xiemX | hiemX | hiemX | Initial symbol difference; recorded form differs from rule. Verify category and historical display conventions. |
| 4972 | 熊 | hjuwng | hiuwṅ | ḫiuwṅ | ḫiuwṅ | Initial symbol difference; recorded form differs from rule. Verify category and historical display conventions. |
| 6257 | 畫 | hweak | ḫweak | hweak | ḫweak | Initial symbol difference; recorded form follows the rule. Check both cited Guangyun locations rather than assuming they represent one reading. |
| 6867 | 殈 | xwek | xwek | hwek | hwek | Initial symbol difference; recorded form differs from rule. Verify category and historical display conventions. |
| 7297 | 旭 | xjowk | xiəwk | hiəwk | hiəwk | Initial symbol difference; recorded form differs from rule. Verify category and historical display conventions. |
| 7582 | 鵠 | howk | ḫəwk | həwk | ḫəwk | Initial symbol difference; recorded form follows the rule. Check lexical reading and original transcription. |
| 9177 | 覈 | heak | ḫeak | heak | ḫeak | Initial symbol difference; recorded form follows the rule. Check both cited Guangyun locations and the lexical reading. |

Eleven cases concern the `h`/`ḫ`/`x` initial notation, one concerns a
palatal medial, and one concerns 船's initial. This is a classification of
observed differences, not a finding that all eleven share one cause. The
current rule uses Baxter `h` → `ḫ` and `x` → `h`; the recorded NWH forms
agree with that rule in five of these eleven cases. Resolving their individual
causes requires checking each original record, fanqie category, and historical
notation; changing the data solely to match this table would be unjustified.

Independent checks: [Ministry of Education, 𦑥 as a variant of 翥](https://dict.variants.moe.edu.tw/dictView.jsp?ID=67427&powerMode=2&q=1),
[Chinese Text Project, Guangyun 翥 and 章恕切](https://ctext.org/dictionary.pl?char=%E7%BF%A5&if=gb),
and [Guangyun lower-level-tone text, 船 and 食川切](https://kanji-database.sourceforge.net/dict/sbgy/v2.html).
