# Integrated PDF section 01 visual check

- **PDF checked:** `build/generated_integrated_dictionary.pdf`
- **Integrated TeX source:** `build/generated_integrated_dictionary.tex`
- **Build commands run:**
  - `python3 scripts/render_integrated_dictionary.py`
  - `python3 scripts/build_review_pdfs.py --tex build/generated_integrated_dictionary.tex`
- **Order-verification command run:**
  - `python3 scripts/verify_integrated_pdf_order.py`
- **Page-image rendering command run:**
  - `pdftoppm -r 200 -f 5 -l 9 -png build/generated_integrated_dictionary.pdf /Users/nathanhill/.copilot/session-state/0b496376-dcf2-48d3-b6c6-56dc4c581eef/files/section01_integrated`

## Section 01 result

- `build/generated_integrated_dictionary.tex` contains:
  - `01-01`, `01-02`, `01-03`, `01-04`, `01-05`, `01-06`, `01-07`, `01-09` in that order.
- Integrated PDF extraction (`pdftotext -bbox-layout`) recovers:
  - `01-01`, `01-02`, `01-03`, `01-04`, `01-05`, `01-06`, `01-07`, `01-09` on integrated PDF page 5.
- Page-image check (rendered PNG pages + OCR-assisted readback) confirms section 01 IDs including `01-02` through `01-07` appear before `01-09`.

## Diagnosis of the apparent 01-01 → 01-09 jump

The jump is **not** an integrated rendering omission. The integrated TeX and integrated PDF both contain `01-02` through `01-07` in sequence.

The prior apparent jump was caused by using curated-sample artifacts (`generated_curated_series_sample.*`) as a proxy for “rendered” and/or opening the curated review PDF instead of the integrated dictionary PDF.

## Notes

- Rendered page images used for this check were kept in the session workspace, not committed to the repository.
- Two IDs (`04-58`, `21-38`) remain missing from integrated PDF text extraction in the current verifier output; this is tracked as extraction-level evidence, not a source-sequence issue.
