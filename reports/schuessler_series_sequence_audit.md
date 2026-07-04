# Schuessler series sequence audit

> **Terminology note:** "Source gap" means a number missing from the extracted Schuessler source
> sequence. It does NOT mean the series is missing from the project's rendered dictionary.
> These are separate questions.

## Summary

- Total parsed Schuessler source headers: 1246
- K-token extraction failures (matched regex, no usable K number): 14
- Split-line / near-miss headers detected: 23
- Total explained source IDs (parsed + extraction failures + near-misses): 1272
- Rhyme sections with parsed headers: 38
- Sections contiguous (all IDs 1..max present): 11
- Sections with source gaps (unexplained): 21
- Sections with extraction-failure gaps only: 6
- Source IDs needing visual verification: 29
- Rendered IDs (generated TeX \\gsctarget): 1145
- Rendered IDs outside source set: 0
- Source IDs not yet rendered: 101

## Section summary table

Sections where `status = contiguous` have all series numbers 1..max present in the extracted source headers. Gaps labelled `extraction-failure-gap` are explained by OCR or layout failures detected in the near-miss pass. Gaps labelled `has-gap` require visual verification.

| Section | Parsed | Min | Max | Missing | Extr-fail | Needs-visual | Status |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 01 | 68 | 1 | 73 | 5 | 3 | 2 | has-gap |
| 02 | 40 | 1 | 40 | 0 | 0 | 0 | contiguous |
| 03 | 67 | 1 | 69 | 2 | 1 | 1 | has-gap |
| 04 | 64 | 1 | 66 | 2 | 1 | 1 | has-gap |
| 05 | 38 | 1 | 39 | 1 | 1 | 0 | extraction-failure-gap |
| 06 | 22 | 1 | 24 | 2 | 1 | 1 | has-gap |
| 07 | 29 | 2 | 33 | 4 | 1 | 3 | starts-after-01 |
| 08 | 21 | 1 | 24 | 3 | 1 | 2 | has-gap |
| 09 | 33 | 1 | 33 | 0 | 0 | 0 | contiguous |
| 10 | 40 | 1 | 40 | 0 | 0 | 0 | contiguous |
| 11 | 20 | 5 | 24 | 4 | 4 | 0 | starts-after-01 |
| 12 | 24 | 1 | 27 | 3 | 3 | 0 | extraction-failure-gap |
| 13 | 74 | 1 | 78 | 4 | 3 | 1 | has-gap |
| 14 | 24 | 2 | 25 | 1 | 0 | 1 | starts-after-01 |
| 15 | 15 | 1 | 15 | 0 | 0 | 0 | contiguous |
| 16 | 42 | 1 | 45 | 3 | 2 | 1 | has-gap |
| 17 | 14 | 1 | 16 | 2 | 0 | 2 | has-gap |
| 18 | 17 | 2 | 19 | 2 | 1 | 1 | starts-after-01 |
| 19 | 22 | 1 | 23 | 1 | 0 | 1 | has-gap |
| 20 | 19 | 1 | 19 | 0 | 0 | 0 | contiguous |
| 21 | 37 | 1 | 38 | 1 | 0 | 1 | has-gap |
| 22 | 18 | 1 | 19 | 1 | 0 | 1 | has-gap |
| 23 | 31 | 1 | 32 | 1 | 0 | 1 | has-gap |
| 24 | 56 | 1 | 58 | 2 | 1 | 1 | has-gap |
| 25 | 43 | 1 | 44 | 1 | 1 | 0 | extraction-failure-gap |
| 26 | 39 | 1 | 39 | 0 | 0 | 0 | contiguous |
| 27 | 20 | 1 | 20 | 0 | 0 | 0 | contiguous |
| 28 | 20 | 1 | 20 | 0 | 0 | 0 | contiguous |
| 29 | 43 | 1 | 44 | 1 | 1 | 0 | extraction-failure-gap |
| 30 | 21 | 1 | 22 | 1 | 0 | 1 | has-gap |
| 31 | 23 | 1 | 24 | 1 | 0 | 1 | has-gap |
| 32 | 40 | 1 | 40 | 0 | 0 | 0 | contiguous |
| 33 | 34 | 1 | 36 | 2 | 0 | 2 | has-gap |
| 34 | 32 | 1 | 32 | 0 | 0 | 0 | contiguous |
| 35 | 20 | 1 | 21 | 1 | 0 | 1 | has-gap |
| 36 | 24 | 1 | 27 | 3 | 0 | 3 | has-gap |
| 37 | 21 | 1 | 21 | 0 | 0 | 0 | contiguous |
| 38 | 31 | 2 | 32 | 1 | 1 | 0 | starts-after-01 |

## K-token extraction failures

These headers matched the GSC ID regex but produced no usable K tokens, typically because
OCR rendered `1` as `l` (ell) in the K number (e.g., `K.l203` instead of `K.1203`). They are treated as **verified-extraction-failure** gaps.

| GSC ID | Page | Line | Raw line | Failure reason |
| --- | ---: | ---: | --- | --- |
| `04-60` | 129 | 29 | `4-60 = K.l237y Man d.              MC              LHan             OCM` | ocr-l-for-1 |
| `11-01` | 181 | 14 | `11-1 =K.l203          Man d.       MC             LHan           OCM` | ocr-l-for-1 |
| `11-02` | 181 | 18 | `11-2 = K.l225 Man d.               MC             LHan           OCM` | ocr-l-for-1 |
| `11-03` | 181 | 24 | `11-3 = K.l226 Man d.               MC             LHan           OCM` | ocr-l-for-1 |
| `11-04` | 181 | 45 | `11-4   = K.l213       Man d.       MC             LHan           OCM` | ocr-l-for-1 |
| `12-17` | 192 | 52 | `12-17    = K.l195      Man d.         MC             LHan            OCM` | ocr-l-for-1 |
| `13-28` | 200 | 38 | `13-28 =K.l046          Man d.          MC             LHan            OCM` | ocr-l-for-1 |
| `13-29` | 200 | 41 | `13-29 =K.l047        Man d.      MC         LHan        OCM` | ocr-l-for-1 |
| `16-04` | 220 | 7 | `16-4 = K.ll62          Man d.          MC            LHan                 OCM` | ocr-l-for-1-double |
| `16-05` | 220 | 18 | `16-5 = K.ll63          Man d.           MC              LHan              OCM` | ocr-l-for-1-double |
| `18-01` | 235 | 26 | `18-1 =K.l               Man d.        MC            LHan -a < -ai OCM` | ocr-l-alone |
| `24-04` | 277 | 35 | `24-4 = K.l42           Man d.       MC              LHan         OCM` | ocr-l-for-1 |
| `25-04` | 290 | 46 | `25-4 =K.l60          Man d.      MC            LHan             OCM` | ocr-l-for-1 |
| `29-40` | 328 | 35 | `29-40 = K. (1237m)                   MC            LHan           OCM` | parenthesized-k-number |

## Unparsed possible Schuessler headers / near misses

These lines were not captured by the primary header regex but exhibit header-like structure. They are treated as **verified-extraction-failure** gaps where a GSC ID is identifiable.

| GSC ID | Page | Line | Raw line | Reason suspected | Notes |
| --- | ---: | ---: | --- | --- | --- |
| `(unknown)` | 72 | 16 | `       =K.56               Man d.   MC          LHan       OCM` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: ['01-04', '01-06'] |
| `(unknown)` | 73 | 23 | `        = K. 32            Mand. MC` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 75 | 19 | `        = K. 97,43` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: ['01-22'] |
| `(unknown)` | 84 | 23 | `       =K.87` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: ['01-59'] |
| `(unknown)` | 112 | 6 | `       = K. 704       Mand.` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 135 | 53 | `        = K. 944, 932 Mand.` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 140 | 21 | `       = K. 890` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 145 | 5 | `       = K. 876          Man d.` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 155 | 37 | `      =K. 860` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 188 | 47 | `       = K.1184` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `(unknown)` | 189 | 22 | `        = K. 1175      Mand.` | bare-eq-k-missing-gsc-id | Line has = K. without a GSC ID prefix; nearest IDs: [] |
| `01-11` | 73 | 21 | `1-11` | split-line-header | GSC ID alone on line 21; = K. on line 23:         = K. 32            Mand. MC |
| `01-23` | 75 | 17 | `1-23` | split-line-header | GSC ID alone on line 17; = K. on line 19:         = K. 97,43 |
| `01-60` | 84 | 21 | `1-60` | split-line-header | GSC ID alone on line 21; = K. on line 23:        =K.87 |
| `03-53` | 112 | 4 | `3-53` | split-line-header | GSC ID alone on line 4; = K. on line 6:        = K. 704       Mand. |
| `05-22` | 135 | 51 | `5-22` | split-line-header | GSC ID alone on line 51; = K. on line 53:         = K. 944, 932 Mand. |
| `06-08` | 140 | 16 | `6-8` | split-line-header | GSC ID alone on line 16; = K. on line 21:        = K. 890 |
| `07-01` | 145 | 3 | `7-1` | split-line-header | GSC ID alone on line 3; = K. on line 5:        = K. 876          Man d. |
| `08-06` | 155 | 34 | `8-6` | split-line-header | GSC ID alone on line 34; = K. on line 37:       =K. 860 |
| `12-04` | 188 | 45 | `12-4` | split-line-header | GSC ID alone on line 45; = K. on line 47:        = K.1184 |
| `12-06` | 189 | 20 | `12-6` | split-line-header | GSC ID alone on line 20; = K. on line 22:         = K. 1175      Mand. |
| `13-63` | 207 | 15 | `13-63 (cf. K. 647)      Mand.          MC            LHan           OC` | cf-k-variant-header | Uses '(cf. K. nnn)' format instead of '= K. nnn' |
| `38-01` | 385 | 4 | `38-l` | no-k-number-header | GSC ID alone with no = K. line found; may be an entry with no Karlgren number. |

## Source gaps needing visual verification

These IDs are missing from the extracted source sequence and could not be explained by any
known extraction failure pattern. Each must be inspected on the Schuessler PDF pages near
its neighbors before being classified as a true source gap or an extraction failure.

| GSC ID | Previous parsed ID (approx) | Next parsed ID (approx) | Pages to inspect | Status |
| --- | --- | --- | --- | --- |
| `01-05` | `01-04` | `01-06` | inspect p. around neighbors | needed |
| `01-55` | `01-54` | `01-56` | inspect p. around neighbors | needed |
| `03-51` | `03-50` | `03-52` | inspect p. around neighbors | needed |
| `04-46` | `04-45` | `04-47` | inspect p. around neighbors | needed |
| `06-07` | `06-06` | `06-08` | inspect p. around neighbors | needed |
| `07-17` | `07-16` | `07-18` | inspect p. around neighbors | needed |
| `07-30` | `07-29` | `07-31` | inspect p. around neighbors | needed |
| `07-32` | `07-31` | `07-33` | inspect p. around neighbors | needed |
| `08-20` | `08-19` | `08-21` | inspect p. around neighbors | needed |
| `08-23` | `08-22` | `08-24` | inspect p. around neighbors | needed |
| `13-49` | `13-48` | `13-50` | inspect p. around neighbors | needed |
| `14-01` | `(section start)` | `14-02` | inspect p. around neighbors | needed |
| `16-25` | `16-24` | `16-26` | inspect p. around neighbors | needed |
| `17-04` | `17-03` | `17-05` | inspect p. around neighbors | needed |
| `17-10` | `17-09` | `17-11` | inspect p. around neighbors | needed |
| `18-14` | `18-13` | `18-15` | inspect p. around neighbors | needed |
| `19-20` | `19-19` | `19-21` | inspect p. around neighbors | needed |
| `21-32` | `21-31` | `21-33` | inspect p. around neighbors | needed |
| `22-15` | `22-14` | `22-16` | inspect p. around neighbors | needed |
| `23-30` | `23-29` | `23-31` | inspect p. around neighbors | needed |
| `24-06` | `24-05` | `24-07` | inspect p. around neighbors | needed |
| `30-15` | `30-14` | `30-16` | inspect p. around neighbors | needed |
| `31-13` | `31-12` | `31-14` | inspect p. around neighbors | needed |
| `33-21` | `33-20` | `33-22` | inspect p. around neighbors | needed |
| `33-31` | `33-30` | `33-32` | inspect p. around neighbors | needed |
| `35-08` | `35-07` | `35-09` | inspect p. around neighbors | needed |
| `36-08` | `36-07` | `36-09` | inspect p. around neighbors | needed |
| `36-15` | `36-14` | `36-16` | inspect p. around neighbors | needed |
| `36-20` | `36-19` | `36-21` | inspect p. around neighbors | needed |

## Rendered IDs outside source set

None. All IDs in the rendered TeX are present in the parsed Schuessler source headers.

## Project coverage snapshot

- **Complete** (source-extracted + rendered in generated TeX): 1145
- **Source-only** (extracted but not yet rendered): 101
- **Extraction failures** (not in parsed set): 55
- **Source gaps needing visual verification**: 29

For the complete per-ID coverage table see `data/derived/schuessler_series_sequence_audit.csv`.

---
Generated by `scripts/audit_schuessler_series_sequence.py`.
Primary source: `key references/Schuessler, Axel 2009/Schuessler 2009.pdf`.
