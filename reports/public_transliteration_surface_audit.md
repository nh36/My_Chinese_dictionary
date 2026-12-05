# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-05T11:21:36.835735+00:00`
- Source commit at audit time: `ef21e51b0`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `27947`
- Canonical book TeX SHA-256: `8581fbd1e598b2b0f8edebd3fb827664f15fd316aaacd15d07b97954fd47b57d`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 876 | 0 | 415 |
| subentry-headword root | 393 | 0 | 313 |
| ordinary member transliteration | 5467 | 0 | 258 |
| MC display | 8194 | 0 | 0 |
| source quotation / note | 19 | 0 | 2 |
| diagnostic/source field | 12828 | 0 | 2 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `257`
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
| `01-01` | 822 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₂}},` |
| `01-01` | 831 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₃}},` |
| `01-06` | 918 | `{\large{ka₂{\textsuperscript{·fac}}}},` |
| `01-17` | 1104 | `{\large{{\textsuperscript{or·}}q\textoverset{a}{a}₂}},` |
| `01-18` | 1136 | `{\large{\textsuperscript{herb·}ra₂}},` |
| `01-18` | 1139 | `{\large{\textsuperscript{met·}ra₂}},` |
| `01-18` | 1142 | `{\large{\textsuperscript{man·}ra₂}},` |
| `01-18` | 1148 | `{\large{\textsuperscript{terr·}ra₃}},` |
| `01-18` | 1151 | `{\large{\textsuperscript{arb·}ra₃}},` |
| `01-18` | 1154 | `{\large{\textsuperscript{ign·}ra₃}},` |
| `01-18` | 1157 | `{\large{\textsuperscript{met·}ra₃}},` |
| `01-18` | 1160 | `{\large{\textsuperscript{bamb·}ra₃}},` |
| `01-18` | 1163 | `{\large{\textsuperscript{ser·}ra₃}},` |
| `01-18` | 1166 | `{\large{ra₃\textsuperscript{·fac}}},` |
| `01-18` | 1169 | `{\large{\textsuperscript{lax·}ra₃}},` |
| `01-18` | 1172 | `{\large{\textsuperscript{carn·}ra₃}},` |
| `01-18` | 1175 | `{\large{\textsuperscript{hom·}ra₃}},` |
| `01-29` | 1536 | `{\large{{\textsuperscript{cor·}}ṅa₂}},` |
| `01-29` | 1539 | `{\large{{\textsuperscript{man·}}ṅa₂}},` |
| `01-29` | 1542 | `{\large{{\textsuperscript{sol·}}ṅa₂}},` |
| — | — | … 237 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8382 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11651 | `{\large{  *su}},` |
| `10-37` | 11654 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11658 | `{\large{  *su}},` |
| `10-37` | 11662 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11666 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11669 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11672 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11675 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11678 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11681 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11684 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11687 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11690 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3217 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3220 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3224 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3227 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4322 | `{\large{ʔaṅ}},` |
| `03-20` | 4326 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4329 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4333 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4336 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4339 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4342 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4346 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4349 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7421 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7425 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7428 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7432 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7435 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7438 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7441 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7444 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 10089 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 10092 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 10095 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 10098 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
