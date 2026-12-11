# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-11T21:21:32.077691+00:00`
- Source commit at audit time: `8e0a047bc`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `28021`
- Canonical book TeX SHA-256: `54cc08040448523b76b86fdb3a820a6baeec616fb66c2f5a28cd709a1d76171f`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 876 | 0 | 423 |
| subentry-headword root | 392 | 0 | 313 |
| ordinary member transliteration | 5481 | 0 | 270 |
| MC display | 8224 | 0 | 0 |
| source quotation / note | 29 | 0 | 7 |
| diagnostic/source field | 12829 | 0 | 3 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `269`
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
| `01-01` | 835 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₂}},` |
| `01-01` | 844 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₃}},` |
| `01-01` | 897 | `\item {\Large{辜}}	%gu1 = {\large{k\textoverset{a}{a}₂}},` |
| `01-06` | 958 | `{\large{ka₂{\textsuperscript{·fac}}}},` |
| `01-09` | 1002 | `{\large{\textsuperscript{amb·}r\textoverset{b}{a}₂}},` |
| `01-17` | 1144 | `{\large{{\textsuperscript{or·}}q\textoverset{a}{a}₂}},` |
| `01-18` | 1176 | `{\large{\textsuperscript{herb·}ra₂}},` |
| `01-18` | 1179 | `{\large{\textsuperscript{met·}ra₂}},` |
| `01-18` | 1182 | `{\large{\textsuperscript{man·}ra₂}},` |
| `01-18` | 1188 | `{\large{\textsuperscript{terr·}ra₃}},` |
| `01-18` | 1191 | `{\large{\textsuperscript{arb·}ra₃}},` |
| `01-18` | 1194 | `{\large{\textsuperscript{ign·}ra₃}},` |
| `01-18` | 1197 | `{\large{\textsuperscript{met·}ra₃}},` |
| `01-18` | 1200 | `{\large{\textsuperscript{bamb·}ra₃}},` |
| `01-18` | 1203 | `{\large{\textsuperscript{ser·}ra₃}},` |
| `01-18` | 1206 | `{\large{ra₃\textsuperscript{·fac}}},` |
| `01-18` | 1209 | `{\large{\textsuperscript{lax·}ra₃}},` |
| `01-18` | 1212 | `{\large{\textsuperscript{carn·}ra₃}},` |
| `01-18` | 1215 | `{\large{\textsuperscript{hom·}ra₃}},` |
| `01-29` | 1576 | `{\large{{\textsuperscript{cor·}}ṅa₂}},` |
| — | — | … 249 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8422 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11691 | `{\large{  *su}},` |
| `10-37` | 11694 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11698 | `{\large{  *su}},` |
| `10-37` | 11702 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11706 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11709 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11712 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11715 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11718 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11721 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11724 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11727 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11730 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3257 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3260 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3264 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3267 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4362 | `{\large{ʔaṅ}},` |
| `03-20` | 4366 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4369 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4373 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4376 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4379 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4382 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4386 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4389 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7461 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7465 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7468 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7472 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7475 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7478 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7481 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7484 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 10129 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 10132 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 10135 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 10138 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
