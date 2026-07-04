# Baxter--Sagart anchor policy audit

Current anchor policy for public B&S notes:

1. If the Schuessler source head is verified, render it as `head~\gsclink{ID}`.
2. If it is not verified, render only `\gsclink{ID}`.
3. Do not use generated candidate heads as if they were source heads.
4. Use per-secondary note text when one merge contains different relation types.

## Examples

| GSC ID | Public anchor |
| --- | --- |
| 04-26 | `齒~\gsclink{04-26}` |
| 04-29 | `止~\gsclink{04-29}` |
| 15-07 | `蟲~\gsclink{15-07}` |
| 27-20 | `虫~\gsclink{27-20}` |
| 13-71 | `髟~\gsclink{13-71}` |
| 16-36 | `髟~\gsclink{16-36}` |
| 36-24 | `髟~\gsclink{36-24}` |

## Why the policy changed

The previous wording could imply a source relation from shared K/GSR tokens alone. The renderer now uses the explicit Schuessler verification map, so the source head can differ from the display head without contaminating the public claim.
