# Baxter--Sagart source model audit

The rendered notes now keep three layers separate:

1. **Schuessler source head graph** — the graph verified directly from the printed Schuessler page.
2. **Generated candidate head graph** — the first/selected graph in the generated candidate set.
3. **Render head graph** — the graph the edition uses to display the entry heading.

The source-verification map is stored in `data/baxter_sagart/rendering_overrides.json` under `source_head_verification`, and the note renderer uses `format_source_verified_gsc_label()` so public source claims only show a head graph when verification is present.

## Mismatch cases

| gsc_id | source head | render head | mismatch status | why it matters |
| --- | --- | --- | --- | --- |
| 04-26 | 齒 | 止 | source-head-differs-from-render-head | The public source label now uses 齒, while the display heading stays 止. |
| 27-20 | 虫 | 蟲 | source-head-differs-from-render-head | The public source label now uses 虫, while the display heading stays 蟲. |

All other active verified pairs currently match their render heads.

## Practical effect

- Verified source heads now appear in public notes as `head~\gsclink{ID}`.
- Unverified source heads collapse to `\gsclink{ID}` only.
- Inferred candidate overlap no longer leaks into source-claim wording.
