# Canonical build refresh and Hill 2023 migration

Starting at commit `4bfa6a7ac4e6dc242a3800799a197ab15d349b59`,
`python3 scripts/build_book.py --refresh-integrated --no-compile` changes many
unrelated integrated records, roots and numbering and creates additional
untracked series. Those changes require investigation before accepting a full
refresh. The extra generated files must be removed after an experimental
refresh, because the ordinary builder also reads untracked integrated files.

With the original tracked integrated set restored, the ordinary build changes
only the selected glottal readings listed in `data/hill_2023_migration_ledger.json`.
The source contains duplicate series identifiers, including 01-34: the
integrated snapshot selects only the later hand-authored entry, so the 鴉
reading in the earlier entry is not rendered. This source-only correction
must not be counted as an incorporated book change. The selected readings
preserve their original lexical values.
