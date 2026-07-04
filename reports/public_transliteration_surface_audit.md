# Public transliteration surface audit

## Scope

Pre-fix audit of public-facing transliteration surfaces, separated from MC forms and source quotations.

## Method

Audited current generated TeX surfaces (`build/book.tex`, `build/generated_curated_series_sample.tex`) by category:

1. headword root lines
2. subentry-headword transliteration lines
3. ordinary member-character transliteration lines
4. MC display lines (`\textit{...}`)
5. source-quotation strings in data (`source_line_raw`, BS/GSR `oc_bs`, etc.)

## Snapshot counts (current state)

### `build/book.tex`

| Category | Count | `ŋ` count | subscript count |
| --- | ---: | ---: | ---: |
| headword | 832 | 3 | 160 |
| subentry headword | 414 | 1 | 183 |
| ordinary member | 5003 | 4 | 2337 |
| MC display | 8138 | 0 | 1 |

### `build/generated_curated_series_sample.tex`

| Category | Count | `ŋ` count | subscript count |
| --- | ---: | ---: | ---: |
| headword | 1127 | 4 | 312 |
| subentry headword | 446 | 1 | 238 |
| ordinary member | 5085 | 7 | 2722 |
| MC display | 8371 | 0 | 0 |

## Targeted findings

1. **21-10 engma leak in public headword surface**
   - current generated surfaces show `{\large{ŋat}},` at `21-10`.
2. **Ordinary member lines carry numeric subscripts**
   - e.g. `刈 {\large{ṅat₂/₃}},` and `艾 {\large{\textsuperscript{herb˸}ṅat₂/₃}},`.
3. **29-12/29-13 order mismatch in curated sample**
   - curated sample shows `29-12: ʔit₂` before `29-13: ʔit`.
4. **28-01 uses `ʔuy` deliberately**
   - this is an editorial-analysis question, not an IPA-leak class by itself.

## Category policy distinction (for fixes)

1. **Public roots / transliteration surfaces** (headwords, subentry headwords, ordinary members): apply project public notation policy.
2. **MC display forms** (`\textit{...}`): preserve source-derived MC forms.
3. **Source quotations and diagnostic source strings** (`source_line_raw`, `oc_bs`, extracted source snippets): do not normalize or rewrite.

## Immediate minimum-safe fix scope

1. Normalize public-surface engma leakage (`ŋ → ṅ`) where it reaches rendered public roots/transliterations.
2. Suppress numeric subscripts on ordinary member-character transliteration lines only.
3. Keep numeric subscripts available on headword/subentry-headword surfaces.
