# Wikiversity / Schuessler cross-check

> **Note:** Wikiversity data is SECONDARY evidence. It does NOT override
> Schuessler-derived source data.
> `wikiversity_*_k_tokens` fields contain Wikiversity K tokens only.
> `wikiversity_*_first_character` is the first CJK character in the parsed
> Wikiversity section — it is NOT asserted to be the head graph unless
> the source explicitly says so.
> Language used: 'associated with K.xxx in the Wikiversity/CGSR list',
> not 'within K.xxx'.

## Summary

- Total cross-check rows: 1328
- Schuessler corrected source IDs cross-checked: 1328
- Lettered Schuessler additions cross-checked: 23

### K-token agreement breakdown

K-token comparison uses three levels: exact-token, base-number, and true-disagreement.
A bare Schuessler token such as '50' agrees at base level with Wikiversity '0050a; 0050b'.

- `exact-token-agrees`: 69
- `base-token-agrees`: 1146
- `wikiversity-superset`: 43
- `wikiversity-subset`: 5
- `agrees`: 22
- `wikiversity-confirms-lettered-addition`: 12
- `schuessler-only`: 29
- `wikiversity-cgsr-digit-swap-typo`: 2

## Active B&S pairs cross-check

Schuessler source head is the source-verified head from the overrides file.
Wikiversity first_character is the first CJK in the parsed section (not necessarily the head).

| GSC ID | Sch. source head | Sch. K | Wiki CGSR first char | Wiki B&S first char | K agreement |
| --- | --- | --- | --- | --- | --- |
| `04-26` | 齒 | 961 | 齒 | 齒 | base-token-agrees |
| `04-29` | 止 | 961 | 齒 | 齒 | base-token-agrees |
| `05-37` | — | 1062 | 冒 | 冒 | base-token-agrees |
| `13-74` | — | 1062 | 冒 | 冒 | base-token-agrees |
| `15-07` | — | 1009 | 蟲 | 蟲 | base-token-agrees |
| `27-20` | 虫 | 1009 | 虫 | 虫 | base-token-agrees |
| `30-19` | — | 503 | 勿 | 勿 | base-token-agrees |
| `30-20` | — | 503 | 勿 | 勿 | base-token-agrees |
| `23-12` | — | 167 | 敻 | 敻 | wikiversity-superset |
| `25-13` | — | 167 | 奐 | 奐 | base-token-agrees |
| `13-71` | — | 1154; 1106 | 彪 | 彪 | base-token-agrees |
| `16-36` | — | 1154 | 髟 | — | agrees |
| `36-24` | — | 1154 | 髟 | 髟 | base-token-agrees |

## Wikiversity-only IDs

These IDs appear in the Wikiversity CGSR list but are absent from the corrected
Schuessler source set. They are NOT automatically added to the Schuessler inventory.

None. All Wikiversity-listed IDs are accounted for in the corrected Schuessler source set.

## Previously unresolved cases — now resolved

The following cases were previously flagged as `wikiversity-only` or `needs-pdf-image-review`.
All three have now been resolved by PDF page-image inspection:

- **12-10A**: PDF p190 shows `12-lOA = K. 1186` (OCR O→0 and l→1 artefact).
  The parser now correctly identifies this as a Schuessler lettered addition `12-10A`
  with K token 1186. Wikiversity confirms at base/subletter level.

- **13-07A**: PDF p196 shows `13-7A = K. 1070mn`. Parser now expands `1070mn`
  to K tokens `1070m; 1070n` (compact consecutive-letter range). Wikiversity confirms.

- **19-20**: PDF p248 image inspection confirms `19-20 = K. 1238jk` IS present in
  the printed source between 19-19 and 19-21. pdftotext dropped the bold header line.
  The K token `1238jk` expands to `1238j; 1238k`. Now `exact-token-agrees` with
  Wikiversity. **This was NOT a true source gap** — it was an extraction failure.

## True K-token disagreements

### Wikiversity CGSR digit-swap typos (Schuessler confirmed correct)

These rows were previously labelled `true-k-token-disagreement`. PDF-image
inspection of the Schuessler pages confirmed the Schuessler K numbers.
Cross-checking against the Wikiversity Karlgren page headings confirmed that
the Karlgren heading agrees with Schuessler — the Wikiversity CGSR page has
a digit-swap typo (e.g. 383↔363, 449↔499). Schuessler is correct.

| GSC ID | Schuessler K (confirmed) | Wikiversity CGSR K (typo) | Karlgren heading | Note |
| --- | --- | --- | --- | --- |
| `32-35` | 383 | 0363a–d | K.0383 | Karlgren K.383 heading contains 卂/迅/訊/䒖 |
| `33-10` | 449 | 0499a–b | K.0449 | Karlgren K.449 heading contains 隱/檃 |

## Superset/subset cases for active B&S pairs

These rows have partial K-base overlap — Schuessler and Wikiversity agree on some but
not all K numbers for the same GSC ID. No automatic correction is applied.

**23-12 note**: Schuessler has K.167; Wikiversity additionally assigns K.1256f because
Schuessler's text notes that GSR 167 treats this group as part of 25-13/167. The
`1256f` is Wikiversity's finer-grained sub-assignment — this is a `wikiversity-superset`
case, not a parser bug. Schuessler source is authoritative.

| GSC ID | Schuessler K | Wikiversity CGSR K | Status |
| --- | --- | --- | --- |
| `23-12` | 167 | 0167g; 0167h; 0167i; 1256f | wikiversity-superset |

## Lettered additions cross-check

| Lettered ID | Schuessler K | Wikiversity CGSR K | Wikiversity confirms? |
| --- | --- | --- | --- |
| `01-45A` | — | — | no |
| `02-07A` | 783 | 0783a | yes |
| `02-10A` | 1259a | 1259a | yes |
| `04-04A` | — | — | no |
| `04-19A` | — | — | no |
| `04-45A` | 1240b | 1240b | yes |
| `05-20A` | 1260b | 1260b | yes |
| `05-32A` | — | — | no |
| `07-07A` | 1240f; 1240g | 1240f; 1240g | yes |
| `07-20A` | — | — | no |
| `12-10A` | 1186 | 1186a | yes |
| `13-07A` | 1070m; 1070n | 1070m; 1070n | yes |
| `13-20A` | 1087 | 1087a; 1087e | yes |
| `16-28A` | 1244g | 1244g | yes |
| `19-18A` | 1236b | 1236b | yes |
| `21-05A` | — | — | no |
| `21-05B` | — | 0284 | yes |
| `24-07A` | — | — | no |
| `24-44A` | — | — | yes |
| `25-11A` | — | — | no |
| `25-11B` | — | — | no |
| `25-15A` | — | — | no |
| `26-18A` | — | — | no |

---
Generated by `scripts/build_wikiversity_gsc_crosscheck.py`.
Wikiversity HTML pages are cached in `data/derived/wikiversity_cache/` (gitignored).
Normalized extracted data is in `data/derived/wikiversity_gsc_crosscheck.{csv,json}`.
