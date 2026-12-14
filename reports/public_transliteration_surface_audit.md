# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-14T19:00:40.274877+00:00`
- Source commit at audit time: `0e29e9ddb`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `29158`
- Canonical book TeX SHA-256: `5cd5185ad5b9efa10ac467bd774d4a778e287ff0c32c27d7827ab9f5aea82806`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 877 | 0 | 423 |
| subentry-headword root | 390 | 0 | 312 |
| ordinary member transliteration | 5775 | 0 | 279 |
| MC display | 8737 | 0 | 0 |
| source quotation / note | 28 | 0 | 7 |
| diagnostic/source field | 12819 | 0 | 5 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `278`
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
| `01-06` | 1081 | `{\large{ka₂{\textsuperscript{·fac}}}},` |
| `01-09` | 1125 | `{\large{\textsuperscript{amb·}r\textoverset{b}{a}₂}},` |
| `01-17` | 1267 | `{\large{{\textsuperscript{or·}}q\textoverset{a}{a}₂}},` |
| `01-18` | 1299 | `{\large{\textsuperscript{herb·}ra₂}},` |
| `01-18` | 1302 | `{\large{\textsuperscript{met·}ra₂}},` |
| `01-18` | 1305 | `{\large{\textsuperscript{man·}ra₂}},` |
| `01-18` | 1311 | `{\large{\textsuperscript{terr·}ra₃}},` |
| `01-18` | 1314 | `{\large{\textsuperscript{arb·}ra₃}},` |
| `01-18` | 1317 | `{\large{\textsuperscript{ign·}ra₃}},` |
| `01-18` | 1320 | `{\large{\textsuperscript{met·}ra₃}},` |
| `01-18` | 1323 | `{\large{\textsuperscript{bamb·}ra₃}},` |
| `01-18` | 1326 | `{\large{\textsuperscript{ser·}ra₃}},` |
| `01-18` | 1329 | `{\large{ra₃\textsuperscript{·fac}}},` |
| `01-18` | 1332 | `{\large{\textsuperscript{lax·}ra₃}},` |
| `01-18` | 1335 | `{\large{\textsuperscript{carn·}ra₃}},` |
| — | — | … 258 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8620 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11889 | `{\large{  *su}},` |
| `10-37` | 11892 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11896 | `{\large{  *su}},` |
| `10-37` | 11900 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11904 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11907 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11910 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11913 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11916 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11919 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11922 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11925 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11928 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3455 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3458 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3462 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3465 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4560 | `{\large{ʔaṅ}},` |
| `03-20` | 4564 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4567 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4571 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4574 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4577 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4580 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4584 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4587 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7659 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7663 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7666 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7670 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7673 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7676 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7679 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7682 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 10327 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 10330 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 10333 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 10336 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
