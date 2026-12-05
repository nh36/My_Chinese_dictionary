# Phonological reconciliation: editorial implementation status

The authorial decisions supplied on 5 December 2026 govern the approved
curation overlays. These overlays deliberately affect only explicitly approved
generated series; the older integrated snapshots remain the baseline for other
entries. This is an interim bridge, not a fully reconciled upstream build.
The ordinary book build reads those approved decisions directly from the
curation records, while experimental integrated refresh remains unsafe.

The published book now incorporates the specified series values for 03-30,
07-09, 07-22, 07-23, 07-31, 09-15, 14-14, 18-12 and 26-25. The 14-14
change distinguishes the phonetic 𧶠 from the received graph 賣 and changes
the affected subordinate renderings to lok. Provisional final-y values
should not be interpreted as a claim that Pang's *-l and Baxter–Sagart's
*-j have identical historical values.

The existing book retains the specified baseline values for 03-18, 05-20,
13-14, 17-08 and the primary and subordinate values of 28-15. Scoped decisions
now explicitly preserve the five series-root values if those records are
reintegrated; this does not reconcile their other curation fields.
The additional 奭 reading śiek has since been incorporated alongside hik;
its decision is scoped to the reading, with the original source forms retained.
The 06-13 entry now displays provisional lyṅ for the broad series and lym
for 朕 and 栚, preserving the existing graphic hierarchy. Its published note
records the competing onset and final analyses. The five literal root-field
discrepancies are distinguished in the decision table below. The underlying
twenty-record comparison is in `docs/curation-reconciliation-experiment.md`.

Pang Wuyun, *Hanyu guyin shouce* 漢語古音手冊 (Shanghai: Zhongxi Shuju,
2023), is described by the [UIBE library catalogue](https://opac.uibe.edu.cn/opac/book/7542b2fae7a2a403eb6e9b26815ca851).
The [publisher's description](https://www.megbook.com.hk/mall/detail.jsp?proID=3984944)
reports 18,887 entries; the project's 2022 spreadsheet has 18,657 records.
This does not establish their textual relationship. The handbook's preface and
methodological discussion have not yet been inspected, and the historical
motivation of its final *-l must not be presented as verified from the book.
The accessible synopsis of Pang's [Old Chinese final *-l and *-r](https://www.sinoss.net/c/2010-03-07/565310.shtml)
describes arguments from phonetic series and comparative evidence, including
Chinese dialects and transcriptions. It is a synopsis of the 2007 article,
not the full article or a substitute for checking the handbook.

The renderer now applies scoped decisions before numbering and includes restored
hand-authored blocks when reserving their immutable labels. The resulting
1,301-definition inventory has no duplicate label involving a generated
definition. Thirteen duplicate labels occur entirely within hand-authored
material; these require scholarly examination before their established labels
are changed. Two independent renders from the accepted integrated snapshots
produced identical TeX and manifests. This does not demonstrate that a clean
integrated refresh reproduces the book. The snapshots remain necessary, and
no complete source-to-book reproducibility claim is made here.

## Disposition of the twenty literal root differences

The accepted choices below follow the author's 5 December instructions. They
are not claims that all competing reconstructions have been independently
verified. Numbering is applied separately from the root value. Source evidence
and contradictory proposals remain in the upstream and integrated records.

| Series | Effective treatment | Disposition |
| --- | --- | --- |
| 03-18 向 | qaṅ | Retain uvular analysis; competing laṅ is not adopted automatically. |
| 03-30 宕 | laṅ | Adopt lateral analysis. |
| 05-20 奭 | qak | Retain uvular analysis and both printed readings. |
| 06-13 灷／朕 | lyṅ; lym for 朕 and 栚 | Adopt provisional distinct phonetic values without a new graphic division. |
| 06-21 冫 | pyṅ | Asterisk and whitespace are source formatting, not a root distinction. |
| 07-09 巂 | ɡuy | Adopt provisionally; the onset and alternative open-e analysis remain open. |
| 07-22 蠡 | rey | Adopt provisionally; retain alternative rhyme evidence. |
| 07-23 荔 | rey | Adopt provisionally; retain alternative rhyme evidence. |
| 07-31 弭 | mey | Adopt provisionally, with published note on competing analyses. |
| 09-15 盈 | leṅ | Adopt provisionally; distinguish competing complex-onset analysis. |
| 09-32 命 | meṅ | Asterisk and whitespace are source formatting, not a root distinction. |
| 10-37 叜 | su | Asterisk and whitespace are source formatting, not a root distinction. |
| 13-01 皐 | ku | The subscript is a numbering difference, not an underlying root difference. |
| 13-14 憂 | qu | Retain provisionally; glottal and lateral alternatives remain evidence. |
| 14-14 𧶠 | lok | Adopt for this phonetic; distinguish received 賣 and the lexical item ‘sell’. |
| 17-08 樂 | rek | Retain provisionally; the potential *-ewk distinction remains under investigation. |
| 18-12 那 | nay | Adopt. |
| 21-11 辥 | ṅet | The subscript is a numbering difference, not an underlying root difference. |
| 26-25 尼 | niy | Adopt under the provisional lateral-final policy. |
| 28-15 畾／累 | ruy and roy | Preserve both values; individual subordinate placements need further study. |

The five formatting cases are classified here; this does not assert that every
legacy source field has been physically rewritten. The approved decisions are
applied to accepted snapshots at rendering time. Migrating all accepted
scholarly state into a single upstream source remains outstanding.

## The subordinate values in 28-15

The accepted record places 縲 and 螺 beneath 累 and displays \(roy\) for
both; the recorded Baxter–Sagart form for 螺, *k.rˤoj, supports retaining this
value as a distinct analysis. 虆 is instead attached to 纍, with \(ruy\)
and a separate ordinal in the structured candidate record. Pang's source
forms recorded for 縲 and 虆 differ in their vowel notation. These observations
support preserving the two existing values and the documented hierarchy; they
do not independently establish whether 虆 should be reassigned. Its graphic
identity, reading and placement require further primary-source examination
before changing the book.
