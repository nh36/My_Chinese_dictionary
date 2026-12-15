# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-15T13:49:42.567040+00:00`
- Source commit at audit time: `979c05d30`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `40383`
- Canonical book TeX SHA-256: `07bc0e8dbc60fe22dcd0a942fe42e441352f5579a160522ec85268b7d01a9774`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 1204 | 0 | 638 |
| subentry-headword root | 387 | 0 | 312 |
| ordinary member transliteration | 8144 | 0 | 366 |
| MC display | 12464 | 0 | 0 |
| source quotation / note | 28 | 0 | 7 |
| diagnostic/source field | 12854 | 0 | 6 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `361`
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
| `01-01` | 850 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₂}},` |
| `01-01` | 860 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₃}},` |
| `01-01` | 1007 | `\item {\Large{辜}}	%gu1 = {\large{k\textoverset{a}{a}₂}},` |
| `01-01` | 1010 | `{\large{\textsuperscript{fem·}k\textoverset{a}{a}₂}},` |
| `01-01` | 1016 | `\item {\Large{苦}}	%ku3 = {\large{k\textoverset{a}{a}₃}},` |
| `01-06` | 1099 | `{\large{ka₂{\textsuperscript{·fac}}}},` |
| `01-09` | 1300 | `{\large{\textsuperscript{amb·}r\textoverset{b}{a}₂}},` |
| `01-09` | 1312 | `{\large{r\textoverset{b}{a}₂\textsuperscript{·cult}}},` |
| `01-17` | 1548 | `{\large{{\textsuperscript{or·}}q\textoverset{a}{a}₂}},` |
| `01-18` | 1602 | `{\large{\textsuperscript{herb·}ra₂}},` |
| `01-18` | 1605 | `{\large{\textsuperscript{met·}ra₂}},` |
| `01-18` | 1608 | `{\large{\textsuperscript{man·}ra₂}},` |
| `01-18` | 1614 | `{\large{\textsuperscript{terr·}ra₃}},` |
| `01-18` | 1617 | `{\large{\textsuperscript{arb·}ra₃}},` |
| `01-18` | 1620 | `{\large{\textsuperscript{ign·}ra₃}},` |
| `01-18` | 1623 | `{\large{\textsuperscript{met·}ra₃}},` |
| `01-18` | 1626 | `{\large{\textsuperscript{bamb·}ra₃}},` |
| `01-18` | 1629 | `{\large{\textsuperscript{ser·}ra₃}},` |
| `01-18` | 1632 | `{\large{ra₃\textsuperscript{·fac}}},` |
| `01-18` | 1635 | `{\large{\textsuperscript{lax·}ra₃}},` |
| — | — | … 341 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 9532 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 12993 | `{\large{  *su}},` |
| `10-37` | 12996 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 13000 | `{\large{  *su}},` |
| `10-37` | 13004 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 13008 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 13011 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 13014 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 13017 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 13020 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 13023 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 13026 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 13029 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 13032 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 4360 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 4363 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 4367 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 4370 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 5465 | `{\large{ʔaṅ}},` |
| `03-20` | 5469 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 5472 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 5476 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 5479 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 5482 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 5485 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 5489 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 5492 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 8564 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 8568 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 8571 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 8575 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 8578 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 8581 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 8584 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 8587 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 11239 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 11242 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 11245 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 11248 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 161 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
