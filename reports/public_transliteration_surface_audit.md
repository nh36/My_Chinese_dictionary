# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-05T10:36:09.618642+00:00`
- Source commit at audit time: `4bfa6a7ac`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `27794`
- Canonical book TeX SHA-256: `73e6b3b43d61cdb38b4881fe6b7f245e857e1f0ece3e801bca45081b6d5251c5`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 873 | 0 | 415 |
| subentry-headword root | 393 | 0 | 313 |
| ordinary member transliteration | 5438 | 0 | 245 |
| MC display | 8149 | 0 | 0 |
| source quotation / note | 17 | 0 | 2 |
| diagnostic/source field | 12737 | 0 | 2 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `244`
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
| `01-29` | 1424 | `{\large{{\textsuperscript{cor·}}ṅa₂}},` |
| `01-29` | 1427 | `{\large{{\textsuperscript{man·}}ṅa₂}},` |
| `01-29` | 1430 | `{\large{{\textsuperscript{sol·}}ṅa₂}},` |
| `01-29` | 1433 | `{\large{{\textsuperscript{arb·}}ṅa₂}},` |
| `01-29` | 1436 | `{\large{{\textsuperscript{somn·}}ṅa₂}},` |
| `01-29` | 1439 | `{\large{{\textsuperscript{meridi·}}ṅa₂}},` |
| `01-29` | 1442 | `{\large{{\textsuperscript{cla:}}ṅa₂}},` |
| `01-29` | 1445 | `{\large{ṅa₂{\textsuperscript{·fer}}}},` |
| `01-29` | 1448 | `{\large{{\textsuperscript{eo·}}ṅa₂}},` |
| `01-29` | 1453 | `{\large{{\textsuperscript{dic·}}ṅa₂}},` |
| `01-29` | 1458 | `{\large{{\textsuperscript{met·}}ṅa₂}},` |
| `01-35` | 1577 | `{\large{{\textsuperscript{or·}}ṅa₂}},` |
| `01-56` | 2182 | `{\large{na₂:\textsuperscript{fili}}}` |
| `01-56` | 2185 | `{\large{na₂:\textsuperscript{lint}}},` |
| `01-56` | 2188 | `{\large{na₂:\textsuperscript{arc}}},` |
| `01-56` | 2191 | `{\large{na₂:\textsuperscript{cor}}},` |
| — | — | … 224 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8229 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11498 | `{\large{  *su}},` |
| `10-37` | 11501 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11505 | `{\large{  *su}},` |
| `10-37` | 11509 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11513 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11516 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11519 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11522 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11525 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11528 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11531 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11534 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11537 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3064 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3067 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3071 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3074 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4169 | `{\large{ʔaṅ}},` |
| `03-20` | 4173 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4176 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4180 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4183 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4186 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4189 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4193 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4196 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7268 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7272 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7275 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7279 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7282 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7285 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7288 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7291 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 9936 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 9939 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 9942 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 9945 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
