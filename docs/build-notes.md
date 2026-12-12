# Build notes

## Current build command

```sh
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

## Current result

In this environment, the build now succeeds:

```sh
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

The successful local run still emitted a few warnings, including:

- a `biblatex` option-conflict warning;
- a `bookmark` driver warning for XeTeX;
- an `xeCJK` warning about `\CJKsfdefault`;
- a `BabelStone Han` bold-shape substitution warning;
- a `multicol` footnote-placement warning;
- one underfull `\hbox`.

## Fonts referenced by `main.tex`

- `BabelStone Han`
- `FreeSerif`
- `FreeSans`
- `FreeMono`
- `Tibetan Machine Uni`
- `Charis SIL`
- `Padauk`

On macOS, Fontconfig can find an installed font even when XeTeX fails to
resolve its family name. If that happens, test the installed BabelStone Han
file in a temporary TeX copy using a file-based declaration. For example,
when the file is in your user Library:

```latex
\setCJKmainfont[Path=/Users/yourname/Library/Fonts/]{BabelStoneHan.ttf}
```

Check the resulting PDF with `pdffonts` for an embedded `BabelStoneHan`
face. The book source uses the family name for portability.

The canonical build uses [Hanazono Mincho B](https://ftp.iij.ad.jp/pub/osdn.jp/hanazono-font/68253/hanazono-20170904.zip)
for supplementary ideographs absent from BabelStone Han, including 𩎦.
Install `HanaMinB.ttf` from that archive alongside BabelStone Han. For a
file-based build, give `\setCJKfallbackfamilyfont{\CJKrmdefault}` a `Path`
option and the filename `HanaMinB.ttf` in the temporary TeX copy.

## Glyph image path note

The checked-in PNG glyph assets are currently stored in `hard-character-images/`.

`main.tex` originally searched only `images/` and `../images/`. The `\graphicspath` declaration has been widened to include `hard-character-images/` first so that the current asset layout is usable without moving the scholarly source files or renaming the PNGs.

## Current repository-state notes

- `main.tex` preserves the hand-authored source. Canonical editorial decisions
  for the generated book are maintained under `data/entries/canonical_curation/`.
- Canonical generated book artifact:
  - build with `python3 scripts/build_book.py`
  - open with `python3 scripts/open_book_pdf.py`
  - output paths: `build/book.tex` and `build/book.pdf`
- `build/generated_curated_series_sample.pdf` and `build/generated_integrated_dictionary.pdf` are review/debug PDFs only; open them explicitly with `python3 scripts/open_review_pdf.py --kind curated` or `--kind integrated`.
- `My_Chinese_dictionary.pdf` is a legacy prebuilt artifact/reference.
- The spreadsheet inputs are now present under `key references/`, and the import/comparison scripts have been run against them.
