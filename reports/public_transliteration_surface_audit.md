# Public transliteration surface audit

## Before

1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).
2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.
3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.

## After commit `060d8c43`

- Generated at (UTC): `2026-12-05T22:22:36.579176+00:00`
- Source commit at audit time: `d97186104`
- Canonical book TeX: `build/book.tex`
- Canonical book TeX line count: `27955`
- Canonical book TeX SHA-256: `ea7fa1b05cb1744545f7fb7054c7ed3ad64a489523353f1f130b2aac4d45e3ce`

| Context category | Count | Raw `ŋ` count | Subscript count |
| --- | ---: | ---: | ---: |
| headword root | 876 | 0 | 423 |
| subentry-headword root | 392 | 0 | 313 |
| ordinary member transliteration | 5467 | 0 | 269 |
| MC display | 8195 | 0 | 0 |
| source quotation / note | 29 | 0 | 7 |
| diagnostic/source field | 12828 | 0 | 2 |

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
| `01-01` | 830 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₂}},` |
| `01-01` | 839 | `{\large{{\textsuperscript{arb·}}k\textoverset{a}{a}₃}},` |
| `01-06` | 926 | `{\large{ka₂{\textsuperscript{·fac}}}},` |
| `01-09` | 970 | `{\large{\textsuperscript{amb·}r\textoverset{b}{a}₂}},` |
| `01-17` | 1112 | `{\large{{\textsuperscript{or·}}q\textoverset{a}{a}₂}},` |
| `01-18` | 1144 | `{\large{\textsuperscript{herb·}ra₂}},` |
| `01-18` | 1147 | `{\large{\textsuperscript{met·}ra₂}},` |
| `01-18` | 1150 | `{\large{\textsuperscript{man·}ra₂}},` |
| `01-18` | 1156 | `{\large{\textsuperscript{terr·}ra₃}},` |
| `01-18` | 1159 | `{\large{\textsuperscript{arb·}ra₃}},` |
| `01-18` | 1162 | `{\large{\textsuperscript{ign·}ra₃}},` |
| `01-18` | 1165 | `{\large{\textsuperscript{met·}ra₃}},` |
| `01-18` | 1168 | `{\large{\textsuperscript{bamb·}ra₃}},` |
| `01-18` | 1171 | `{\large{\textsuperscript{ser·}ra₃}},` |
| `01-18` | 1174 | `{\large{ra₃\textsuperscript{·fac}}},` |
| `01-18` | 1177 | `{\large{\textsuperscript{lax·}ra₃}},` |
| `01-18` | 1180 | `{\large{\textsuperscript{carn·}ra₃}},` |
| `01-18` | 1183 | `{\large{\textsuperscript{hom·}ra₃}},` |
| `01-29` | 1544 | `{\large{{\textsuperscript{cor·}}ṅa₂}},` |
| `01-29` | 1547 | `{\large{{\textsuperscript{man·}}ṅa₂}},` |
| — | — | … 248 more rows omitted |

### Public root lines containing source reconstruction marker `*`

| Entry | Line | Surface |
| --- | ---: | --- |
| `06-21` | 8390 | `{\large{  *pyṅ\textsuperscript{·aq}}},` |
| `10-37` | 11659 | `{\large{  *su}},` |
| `10-37` | 11662 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11666 | `{\large{  *su}},` |
| `10-37` | 11670 | `{\large{\textsuperscript{man·}  *su}},` |
| `10-37` | 11674 | `{\large{\textsuperscript{lax·}  *su}},` |
| `10-37` | 11677 | `{\large{\textsuperscript{aq·}  *su}},` |
| `10-37` | 11680 | `{\large{\textsuperscript{can·}  *su}},` |
| `10-37` | 11683 | `{\large{\textsuperscript{infirm·}  *su}},` |
| `10-37` | 11686 | `{\large{\textsuperscript{vin·}  *su}},` |
| `10-37` | 11689 | `{\large{\textsuperscript{fem·}  *su}},` |
| `10-37` | 11692 | `{\large{\textsuperscript{dic·}  *su}},` |
| `10-37` | 11695 | `{\large{\textsuperscript{hom·}  *su}},` |
| `10-37` | 11698 | `{\large{\textsuperscript{ocul·}  *su}},` |

### Suspicious glottal-root public surfaces requiring editorial review

| Entry | Line | Surface |
| --- | ---: | --- |
| `02-13` | 3225 | `{\large{ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3228 | `{\large{\textsuperscript{or·}ʔ\textoverset{a}{a}k}},` |
| `02-13` | 3232 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸terr}}},` |
| `02-13` | 3235 | `{\large{ʔ\textoverset{a}{a}k\textsuperscript{˸cor}}},` |
| `03-20` | 4330 | `{\large{ʔaṅ}},` |
| `03-20` | 4334 | `{\large{\textsuperscript{hom·}ʔaṅ}},` |
| `03-20` | 4337 | `{\large{\textsuperscript{cor·}ʔaṅ}},` |
| `03-20` | 4341 | `{\large{\textsuperscript{mal·}ʔaṅ}},` |
| `03-20` | 4344 | `{\large{\textsuperscript{cori·}ʔaṅ}},` |
| `03-20` | 4347 | `{\large{\textsuperscript{aq·}ʔaṅ}},` |
| `03-20` | 4350 | `{\large{ʔaṅ\textsuperscript{˸av}}},` |
| `03-20` | 4354 | `{\large{ʔaṅ\textsuperscript{˸vas}}},` |
| `03-20` | 4357 | `{\large{\textsuperscript{herb˸}ʔaṅ}},` |
| `05-10` | 7429 | `{\large{\textsuperscript{or·}ʔyk}},` |
| `05-10` | 7433 | `{\large{ʔyk\textsuperscript{·av}}},` |
| `05-10` | 7436 | `{\large{\textsuperscript{vin·}ʔyk}},` |
| `05-10` | 7440 | `{\large{\textsuperscript{hom·}ʔyk}},` |
| `05-10` | 7443 | `{\large{\textsuperscript{cor·}ʔyk}},` |
| `05-10` | 7446 | `{\large{\textsuperscript{arb·}ʔyk}},` |
| `05-10` | 7449 | `{\large{\textsuperscript{ser·}ʔyk}},` |
| `05-10` | 7452 | `{\large{\textsuperscript{carn·}ʔyk}},` |
| `09-10` | 10097 | `{\large{\textsuperscript{man·}ʔeṅ}},` |
| `09-10` | 10100 | `{\large{\textsuperscript{infirm·}ʔeṅ}},` |
| `09-10` | 10103 | `{\large{\textsuperscript{ser·}ʔeṅ}},` |
| `09-10` | 10106 | `{\large{\textsuperscript{or·}ʔeṅ}},` |
| — | — | … 94 more rows omitted |

## Remaining issues

1. Continue philological review for glottal-root headword families; `28-01` remains explicitly tracked as an editorially annotated case.
2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; do not normalize them into public-root policy checks.
3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.

---
Generated by `scripts/build_public_transliteration_surface_audit.py`.
