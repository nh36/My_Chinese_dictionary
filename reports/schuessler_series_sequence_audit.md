# Schuessler series sequence audit

> **Terminology note:**
> *Source gap* = a number missing from the extracted Schuessler source sequence.
> *Corrected source ID* = parsed + parser-repaired + source-verified extraction failures.
> *Verified true source gap* = confirmed absent from Schuessler after source inspection.
> Project render coverage is a separate question from source sequence integrity.

## Summary

- Raw parsed Schuessler source headers: 1243
- Parser-repaired headers (OCR fixes, split-line, cf-K, no-K): 64
- Source-verification overrides applied: 32
- Total corrected source IDs: 1305
- Verified true source gaps: 0
- Lettered source additions: 23
- Rhyme sections with corrected headers: 38
- Sections corrected-contiguous: 38
- Sections with verified true source gaps: 0
- Sections with unresolved source gaps: 0
- Rendered IDs (generated TeX \\gsctarget): 1145
- Rendered IDs outside corrected source set: 0
- Source IDs not yet rendered: 160

## Section summary table

| Section | Raw parsed | Corrected IDs | Parser repairs | Corrected missing | True gaps | Unresolved | Corrected status |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 01 | 72 | 73 | 5 | 0 | 0 | 0 | corrected-contiguous |
| 02 | 40 | 40 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 03 | 69 | 69 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 04 | 66 | 66 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 05 | 39 | 39 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 06 | 23 | 24 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 07 | 34 | 34 | 5 | 0 | 0 | 0 | corrected-contiguous |
| 08 | 24 | 24 | 3 | 0 | 0 | 0 | corrected-contiguous |
| 09 | 33 | 33 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 10 | 41 | 41 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 11 | 24 | 24 | 4 | 0 | 0 | 0 | corrected-contiguous |
| 12 | 27 | 27 | 3 | 0 | 0 | 0 | corrected-contiguous |
| 13 | 78 | 78 | 4 | 0 | 0 | 0 | corrected-contiguous |
| 14 | 24 | 25 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 15 | 15 | 15 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 16 | 45 | 45 | 4 | 0 | 0 | 0 | corrected-contiguous |
| 17 | 15 | 16 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 18 | 19 | 19 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 19 | 22 | 23 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 20 | 19 | 19 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 21 | 38 | 38 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 22 | 19 | 19 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 23 | 32 | 32 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 24 | 58 | 58 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 25 | 44 | 44 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 26 | 39 | 39 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 27 | 20 | 20 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 28 | 20 | 20 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 29 | 44 | 44 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 30 | 22 | 22 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 31 | 23 | 24 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 32 | 40 | 40 | 4 | 0 | 0 | 0 | corrected-contiguous |
| 33 | 35 | 36 | 2 | 0 | 0 | 0 | corrected-contiguous |
| 34 | 32 | 32 | 0 | 0 | 0 | 0 | corrected-contiguous |
| 35 | 21 | 21 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 36 | 28 | 28 | 4 | 0 | 0 | 0 | corrected-contiguous |
| 37 | 22 | 22 | 1 | 0 | 0 | 0 | corrected-contiguous |
| 38 | 31 | 32 | 1 | 0 | 0 | 0 | corrected-contiguous |

## Source verification decisions

| GSC ID | Verified status | Confidence | Needs image check | PDF page | Extraction failure type | Verification note |
| --- | --- | --- | --- | ---: | --- | --- |
| `01-05` | pdftotext-layout | high | False | 72 | bare-eq-k-missing-gsc-id | Page 72: parsed 01-04 (=K.52) on line 13, then bare '=K.56' on line 16 with no G |
| `01-55` | pdftotext-layout | high | False | 82 | no-k-number-header | Page 82: '1-55' line visible with Man d. MC LHan OCM column headers but no = K.  |
| `03-51` | pdftotext-layout | high | False | 111 | no-k-number-header | Page 111: '3-51' line with Man d. MC LHan OCM column headers but no = K. number. |
| `04-46` | pdftotext-layout | high | False | 127 | no-k-number-header | Page 127 (not 126): '4-46' line with Man d. MC LHan OCM column headers but no =  |
| `06-07` | pdftotext-layout | high | False | 140 | no-k-number-header | Page 140: '6-7' line with 'Man d .' (note OCR space) MC LHan OCM but no = K. num |
| `07-17` | pdftotext-layout | high | False | 150 | no-k-number-header | Page 150: '7-17' line with Man d. MC LHan OCM but no = K. number. |
| `07-30` | pdftotext-layout | high | False | 152 | no-k-number-header | Page 152: '7-30' line with Mand. MC LHan OCM but no = K. number. |
| `07-32` | pdftotext-layout | high | False | 153 | no-k-number-header | Page 153: '7-32' line with Man d. MC LHan OCM but no = K. number. |
| `08-20` | pdftotext-layout | high | False | 158 | no-k-number-header | Page 158: '8-20' line with Mand. MC LHan OCM but no = K. number. |
| `08-23` | pdftotext-layout | high | False | 158 | no-k-number-header | Page 158: '8-23' line with Man d. MC LHan OCM but no = K. number. |
| `13-49` | pdftotext-layout | high | False | 205 | no-k-number-header | Page 205: '13-49' line with Man d. MC LHan OCM but no = K. number. |
| `14-01` | pdf-image | high | False | 210 | header-line-dropped-by-pdftotext | PDF image inspection of p210 confirms '14-1 = K. 1039  In the OB, the element ab |
| `16-25` | pdftotext-layout | high | False | 225 | no-k-number-header | Page 225: '16-25' line with Man d. MC LHan OCM but no = K. number. |
| `17-04` | pdf-image | high | False | 231 | k-number-dropped-by-pdftotext | PDF image inspection of p231 confirms '17-4 = K. 1126  The default rime in this  |
| `17-10` | pdftotext-layout | high | False | 233 | no-k-number-header | Page 233: '17-10' line with Man d. MC LHan OCM but no = K. number. |
| `18-14` | pdftotext-layout | high | False | 241 | no-k-number-header | Page 241: '18-14' line with Mand. MC LHan OCM but no = K. number. |
| `19-20` | pdf-image | high | False | 248 | header-line-dropped-by-pdftotext | PDF image inspection of p248 confirms '19-20 = K. 1238jk' is present in the prin |
| `21-32` | pdftotext-layout | high | False | 262 | no-k-number-header | Page 262: '21-32' line with Man d. MC LHan OCM but no = K. number. |
| `22-15` | pdftotext-layout | high | False | 268 | no-k-number-header | Page 268: '22-15' line with Mand. MC LHan OCM but no = K. number. |
| `23-30` | pdftotext-layout | high | False | 275 | no-k-number-header | Page 275: '23-30' line with Man d. MC LHan OCM but no = K. number. |
| `24-06` | pdftotext-layout | high | False | 277 | no-k-number-header | Page 277: '24-6' line with Man d. MC LHan OCM but no = K. number. |
| `30-15` | pdftotext-layout | high | False | 332 | no-k-number-header | Page 332: '30-15' line with Man d. MC LHan OCM but no = K. number. |
| `31-13` | pdf-image | high | False | 338 | one-liner-no-header-format | PDF image inspection of p338 confirms '31-13 凸  tū, tú  dwəṭ, dieṭ — protrude, c |
| `32-35` | pdf-image | high | False | 348 | none | PDF image (p348) confirms K. 383. The Wikiversity CGSR page incorrectly uses tok |
| `33-10` | pdf-image | high | False | 352 | none | PDF image (p352) confirms K. 449. The Wikiversity CGSR page incorrectly uses tok |
| `33-21` | pdftotext-layout | high | False | 354 | no-k-number-header | Page 354: '33-21' line with Mand. MC but truncated LHan/OCM columns. No = K. num |
| `33-31` | pdftotext-layout | high | False | 356 | no-k-number-header | Page 356: '33-31' line with Man d. MC LHan OCM but no = K. number. |
| `35-08` | pdftotext-layout | high | False | 368 | no-k-number-header | Page 368: '35-8' line with Man d. MC LHan OCM but no = K. number. |
| `36-08` | pdftotext-layout | high | False | 373 | no-k-number-header | Page 373: '36-8' line with Man d. MC LHan OCM but no = K. number. |
| `36-15` | pdftotext-layout | high | False | 375 | no-k-number-header | Page 375: '36-15' line with Man d. MC LHan OCM but no = K. number. |
| `36-20` | pdftotext-layout | high | False | 376 | no-k-number-header | Page 376: '36-20' line with Man d. MC LHan OCM but no = K. number. |
| `38-01` | pdf-image | high | False | 385 | no-k-number-header | PDF image inspection of p385 confirms entry 38-1 (character 棄 'God of the West') |

## Parser repairs now integrated

| GSC ID | Repair type | Raw | Corrected | PDF page |
| --- | --- | --- | --- | ---: |
| `04-60` | ocr-l-for-1 | `l237y` | `1237y` | 129 |
| `11-01` | ocr-l-for-1 | `l203` | `1203` | 181 |
| `11-02` | ocr-l-for-1 | `l225` | `1225` | 181 |
| `11-03` | ocr-l-for-1 | `l226` | `1226` | 181 |
| `11-04` | ocr-l-for-1 | `l213` | `1213` | 181 |
| `12-17` | ocr-l-for-1 | `l195` | `1195` | 192 |
| `13-28` | ocr-l-for-1 | `l046` | `1046` | 200 |
| `13-29` | ocr-l-for-1 | `l047` | `1047` | 200 |
| `16-04` | ocr-l-for-1-double | `ll62` | `1162` | 220 |
| `16-05` | ocr-l-for-1-double | `ll63` | `1163` | 220 |
| `18-01` | ocr-l-alone | `l` | `1` | 235 |
| `24-04` | ocr-l-for-1 | `l42` | `142` | 277 |
| `25-04` | ocr-l-for-1 | `l60` | `160` | 290 |
| `29-40` | parenthesized-k-number | `(1237m)` | `1237m` | 328 |
| `32-11` | ocr-l-to-1-mid-token | `125lf` | `1251f` | 344 |
| `32-25` | ocr-l-to-1-trailing | `12511` | `1251l` | 346 |
| `32-27` | ocr-l-to-1-mid-token | `125lij` | `1251ij` | 346 |
| `32-34` | ocr-l-to-1-trailing | `12411` | `1241l` | 348 |
| `01-11` | split-line | 1-11 |         = K. 32            Mand. MC | 73 |
| `01-23` | split-line | 1-23 |         = K. 97,43 | 75 |
| `01-60` | split-line | 1-60 |        =K.87 | 84 |
| `03-53` | split-line | 3-53 |        = K. 704       Mand. | 112 |
| `05-22` | split-line | 5-22 |         = K. 944, 932 Mand. | 135 |
| `06-08` | split-line | 6-8 |        = K. 890 | 140 |
| `07-01` | split-line | 7-1 |        = K. 876          Man d. | 145 |
| `08-06` | split-line | 8-6 |       =K. 860 | 155 |
| `12-04` | split-line | 12-4 |        = K.1184 | 188 |
| `12-06` | split-line | 12-6 |         = K. 1175      Mand. | 189 |

## Lettered source additions

Schuessler contains 23 lettered entries of the form dd-ddA, dd-ddB, etc.
These are distinct from the main numeric sequence and are not counted
in the contiguity audit.

| Lettered ID | Base ID | K tokens | PDF page | Relation to numeric sequence |
| --- | --- | --- | ---: | --- |
| `01-45A` | `01-45` | — | 80 | supplement to `01-45` |
| `02-07A` | `02-07` | 783 | 92 | supplement to `02-07` |
| `02-10A` | `02-10` | 1259a | 93 | supplement to `02-10` |
| `04-04A` | `04-04` | — | 118 | supplement to `04-04` |
| `04-19A` | `04-19` | — | 121 | supplement to `04-19` |
| `04-45A` | `04-45` | 1240b | 127 | supplement to `04-45` |
| `05-20A` | `05-20` | 1260b | 135 | supplement to `05-20` |
| `05-32A` | `05-32` | — | 137 | supplement to `05-32` |
| `07-07A` | `07-07` | 1240f; 1240g | 147 | supplement to `07-07` |
| `07-20A` | `07-20` | — | 151 | supplement to `07-20` |
| `12-10A` | `12-10` | 1186 | 191 | supplement to `12-10` |
| `13-07A` | `13-07` | 1070m; 1070n | 196 | supplement to `13-07` |
| `13-20A` | `13-20` | 1087 | 198 | supplement to `13-20` |
| `16-28A` | `16-28` | 1244g | 226 | supplement to `16-28` |
| `19-18A` | `19-18` | 1236b | 248 | supplement to `19-18` |
| `21-05A` | `21-05` | — | 257 | supplement to `21-05` |
| `21-05B` | `21-05` | — | 257 | supplement to `21-05` |
| `24-07A` | `24-07` | — | 278 | supplement to `24-07` |
| `24-44A` | `24-44` | — | 285 | supplement to `24-44` |
| `25-11A` | `25-11` | — | 292 | supplement to `25-11` |
| `25-11B` | `25-11` | — | 292 | supplement to `25-11` |
| `25-15A` | `25-15` | — | 293 | supplement to `25-15` |
| `26-18A` | `26-18` | — | 304 | supplement to `26-18` |

## Rendered IDs outside corrected source set

None. All IDs in the rendered TeX are present in the corrected Schuessler source set.

## Remaining unresolved source gaps

None.

## Project coverage snapshot

- **Complete** (corrected source + rendered): 1145
- **Source-only** (corrected source, not yet rendered): 160
- **Verified true source gaps**: 0
- **Unresolved source gaps**: 0

For the complete per-ID coverage table see `data/derived/schuessler_series_sequence_audit.csv`.

---
Generated by `scripts/audit_schuessler_series_sequence.py`.
Primary source: `key references/Schuessler, Axel 2009/Schuessler 2009.pdf`.
Overrides: `data/source_verification/schuessler_series_sequence_overrides.json`.
