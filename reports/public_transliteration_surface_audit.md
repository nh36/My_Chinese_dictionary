# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-15T12:25:47.667166+00:00`
- Source commit at audit time: `bf5d31ee2`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `40182`
- Canonical book TeX SHA-256: `cb01cfe0af68582961d91cadc6db57aa16b7a39d2095a4db923a36fe8c8872ac`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 1205 | 0 | 638 |
| subentry-headword root | 387 | 0 | 312 |
| ordinary member transliteration | 8144 | 0 | 366 |
| MC display | 12383 | 0 | 0 |
| source quotation / note | 28 | 0 | 7 |
| diagnostic/source field | 12828 | 0 | 6 |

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
| `06-21` | 9331 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 12792 | `{\large{  *su}},` |
| `10-37` | 12795 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 12799 | `{\large{  *su}},` |
| `10-37` | 12803 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 12807 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 12810 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 12813 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 12816 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 12819 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 12822 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 12825 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 12828 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 12831 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 4159 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 4162 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 4166 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 4169 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 5264 | `{\large{ʔaṅ}},` |
| `03-20` | 5268 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 5271 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 5275 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 5278 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 5281 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 5284 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 5288 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 5291 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 8363 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 8367 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 8370 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 8374 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 8377 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 8380 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 8383 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 8386 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 11038 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 11041 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 11044 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 11047 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 161 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
