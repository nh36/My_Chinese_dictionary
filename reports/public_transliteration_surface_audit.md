# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-14T16:48:59.724178+00:00`
- Source commit at audit time: `ed1985c74`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `28591`
- Canonical book TeX SHA-256: `33a29964558b28190baffeee19dd0bf1dd62a26767cc905c67e3855a185bf1c5`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 877 | 0 | 423 |
| subentry-headword root | 390 | 0 | 312 |
| ordinary member transliteration | 5621 | 0 | 268 |
| MC display | 8492 | 0 | 0 |
| source quotation / note | 28 | 0 | 7 |
| diagnostic/source field | 12816 | 0 | 4 |

- Remaining raw engma in public roots/transliterations (headword/subentry/member): `0`
- Remaining ordinary-member numeric subscripts: `268`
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
| — | — | … 248 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8509 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11778 | `{\large{  *su}},` |
| `10-37` | 11781 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11785 | `{\large{  *su}},` |
| `10-37` | 11789 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11793 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11796 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11799 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11802 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11805 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11808 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11811 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11814 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11817 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3344 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3347 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3351 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3354 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4449 | `{\large{ʔaṅ}},` |
| `03-20` | 4453 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4456 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4460 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4463 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4466 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4469 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4473 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4476 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7548 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7552 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7555 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7559 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7562 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7565 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7568 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7571 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 10216 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 10219 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 10222 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 10225 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
