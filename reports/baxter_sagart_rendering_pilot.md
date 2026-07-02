# Baxter-Sagart rendering pilot report

- Generated TeX file: `build/generated_curated_series_sample.tex`
- Override source file: `data/baxter_sagart/rendering_overrides.json`
- Active rendering merges: 4
- Skipped overrides: 0
- Citation keys used: `schuessler-2009`, `baxter-sagart-2014`

| Primary GSC ID | Secondary GSC ID | Status | Rendering note used | Roots changed | Numbering changed | Series printed under | Cross-reference appears at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `04-26` | `04-29` | `provisional-safe-pilot` | Schuessler distinguishes 04-29 as a separate series; his separation is reported to hinge on 齒, where 止 is treated as a later-added phonetic \parencite[98]{schuessler-2009}. In the Baxter--Sagart grouping followed here \parencite{baxter-sagart-2014}, the 04-29 series is provisionally treated under 04-26. | `no` | `no` | `Primary entry 04-26` | `Entry 04-29` |
| `05-37` | `13-74` | `provisional-safe-pilot` | Schuessler distinguishes 13-74 as a separate series \parencite{schuessler-2009}. In the Baxter--Sagart grouping followed here \parencite{baxter-sagart-2014}, the 13-74 series is provisionally treated under 05-37. | `no` | `no` | `Primary entry 05-37` | `Entry 13-74` |
| `15-07` | `27-20` | `provisional-safe-pilot` | Schuessler distinguishes 27-20 as a separate series \parencite{schuessler-2009}. In the Baxter--Sagart grouping followed here \parencite{baxter-sagart-2014}, the 27-20 series is provisionally treated under 15-07; the consolidation may partly reflect script or variant normalization between 蟲 and 虫. | `no` | `no` | `Primary entry 15-07` | `Entry 27-20` |
| `30-19` | `30-20` | `provisional-safe-pilot` | Schuessler distinguishes 30-20 as a separate series \parencite{schuessler-2009}. In the Baxter--Sagart grouping followed here \parencite{baxter-sagart-2014}, the 30-20 series is provisionally treated under 30-19. | `no` | `no` | `Primary entry 30-19` | `Entry 30-20` |

## Root and numbering checks

| Entry | Display root in source data | Heading character |
| --- | --- | --- |
| `04-26` | `ty` | `止` |
| `04-29` | `ty₈` | `止` |
| `05-37` | `muk` | `冒` |
| `13-74` | `muk₂` | `冒` |
| `15-07` | `luṅ` | `蟲` |
| `27-20` | `luṅ₄` | `蟲` |
| `30-19` | `mut₄` | `勿` |
| `30-20` | `mut₆` | `勿` |

## Citation check

| Citation key | Present in asia.bib | Used for |
| --- | --- | --- |
| `schuessler-2009` | yes | Schuessler series split, including page 98 for the 齒/止 case |
| `baxter-sagart-2014` | yes | Baxter–Sagart grouping rationale for all four pairs |

## PDF visual inspection (2026-07-02)

PDF built at 139 pages. Grouping apparatus extracted via `pdftotext`.

| Grouping | Approximate PDF text (pdftotext) |
| --- | --- |
| 04-26 primary grouping block | "Baxter–Sagart grouping, Schuessler 04-29. Schuessler distinguishes 04-29 as a separate series; … Retained as a Schuessler cross-reference." (author-year citations rendered) |
| 04-29 cross-reference | "ty₈, Schuessler distinguishes 04-29 as … Retained as a Schuessler cross-reference." |
| 05-37 primary grouping block | "Baxter–Sagart grouping, Schuessler 13-74. Schuessler distinguishes 13-74 as a separate series (Schuessler 2009)…" |
| 13-74 cross-reference | "muk₂, Schuessler distinguishes 13-74 … Retained as a Schuessler cross-reference." |
| 15-07 primary grouping block | "Baxter–Sagart grouping, Schuessler 27-20. Schuessler distinguishes 27-20 … script or variant normalization between 蟲 and 虫." |
| 27-20 cross-reference | "luṅ₄, Schuessler distinguishes 27-20 … Retained as a Schuessler cross-reference." |
| 30-19 primary grouping block | "Baxter–Sagart grouping, Schuessler 30-20. Schuessler distinguishes 30-20 … Retained as a Schuessler cross-reference." |
| 30-20 cross-reference | "mut₆, Schuessler distinguishes 30-20 … Retained as a Schuessler cross-reference." |

**Typographic assessment:** The `\noindent{\small\textbf{...}}` heading is visually less dominant than the previous full `\textbf{...}` heading. Notes are concise. Author-year citations render cleanly without disrupting reading flow. Cross-reference entries are short (heading + root line + note). No "The present entry", no "pilot", no "this material" in any public-facing text.

**Open typographic questions:** None blocking. The grouping block sits inside `\begin{itemize}[noitemsep]` under the primary entry; in narrow column layout this is acceptable.

