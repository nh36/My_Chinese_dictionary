# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-13T10:30:02.080666+00:00`
- Source commit at audit time: `65469f78f`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `28470`
- Canonical book TeX SHA-256: `477321995e0546d2530de2905ba820fb88f5540e1530141b79140471eaeb04e0`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 877 | 0 | 423 |
| subentry-headword root | 392 | 0 | 313 |
| ordinary member transliteration | 5594 | 0 | 271 |
| MC display | 8431 | 0 | 0 |
| source quotation / note | 29 | 0 | 7 |
| diagnostic/source field | 12833 | 0 | 4 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `270`
- Public-root surfaces containing reconstruction marker `*`: `14`

### Canonical-book surface checks (`build/book.tex`)

| Entry | Present | Headword surface line | First member surface line |
| --- | --- | --- | --- |
| `21-10` | yes | `{\large{ṅat₂}},` | `{\large{ṅat\textsuperscript{·cult}}},` |
| `28-01` | yes | `{\large{ʔuy}},\footnote{~For 鬼 (K.~569 / GSR~0569a), Schuessler flags this series to Intro.~5.2.3 (pp.~46--47) and Rime~28 discussion (p.~316) for Div.~3/3 treatment of OCB medial *r. Baxter--Sagart reconstruct 鬼 as *k-ʔujʔ and discuss the *k.ʔ- analysis in this context (p.~151; note~79 on p.~391). The public root remains ʔuy here, while the prefixed *k- is retained as comparative source evidence rather than rendered as the public series onset. \parencite[151, 391 n.~79]{baxter-sagart-2014}; \parencite[46--47, 316]{schuessler-2009}}` | `{\large{\textsuperscript{hom·}ʔuy}},` |
| `29-12` | yes | `{\large{ʔit}},` | `` |
| `29-13` | yes | `{\large{ʔit₂}},` | `{\large{\textsuperscript{or·}ʔit}},` |

### Public roots/transliterations still containing raw `ŋ`

| Entry | Line | Surface |
| --- | ---: | --- |
| — | — | None in current canonical book. |

### Ordinary member transliteration lines still carrying numeric subscripts

| Entry | Line | Surface |
| --- | ---: | --- |
| `01-01` | 849 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₂}},` |
| `01-01` | 858 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₃}},` |
| `01-01` | 956 | `\item {\Large{辜}}	%gu1 = {\large{k\textoverset{a}{a}₂}},` |
| `01-06` | 1017 | `{\large{ka₂{\textsuperscript{·fac}}}},` |
| `01-09` | 1061 | `{\large{\textsuperscript{amb·}r\textoverset{b}{a}₂}},` |
| `01-17` | 1203 | `{\large{{\textsuperscript{or·}}q\textoverset{a}{a}₂}},` |
| `01-18` | 1235 | `{\large{\textsuperscript{herb·}ra₂}},` |
| `01-18` | 1238 | `{\large{\textsuperscript{met·}ra₂}},` |
| `01-18` | 1241 | `{\large{\textsuperscript{man·}ra₂}},` |
| `01-18` | 1247 | `{\large{\textsuperscript{terr·}ra₃}},` |
| `01-18` | 1250 | `{\large{\textsuperscript{arb·}ra₃}},` |
| `01-18` | 1253 | `{\large{\textsuperscript{ign·}ra₃}},` |
| `01-18` | 1256 | `{\large{\textsuperscript{met·}ra₃}},` |
| `01-18` | 1259 | `{\large{\textsuperscript{bamb·}ra₃}},` |
| `01-18` | 1262 | `{\large{\textsuperscript{ser·}ra₃}},` |
| `01-18` | 1265 | `{\large{ra₃\textsuperscript{·fac}}},` |
| `01-18` | 1268 | `{\large{\textsuperscript{lax·}ra₃}},` |
| `01-18` | 1271 | `{\large{\textsuperscript{carn·}ra₃}},` |
| `01-18` | 1274 | `{\large{\textsuperscript{hom·}ra₃}},` |
| `01-29` | 1635 | `{\large{{\textsuperscript{cor·}}ṅa₂}},` |
| — | — | … 250 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8508 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11777 | `{\large{  *su}},` |
| `10-37` | 11780 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11784 | `{\large{  *su}},` |
| `10-37` | 11788 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11792 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11795 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11798 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11801 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11804 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11807 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11810 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11813 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11816 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3343 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3346 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3350 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3353 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4448 | `{\large{ʔaṅ}},` |
| `03-20` | 4452 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4455 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4459 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4462 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4465 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4468 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4472 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4475 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7547 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7551 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7554 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7558 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7561 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7564 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7567 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7570 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 10215 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 10218 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 10221 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 10224 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
