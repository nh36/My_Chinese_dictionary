# Scholarly campaign checkpoint

The working series queue is `data/editorial/series_scholarly_review.csv`. Its
initial population is the 1,305 identifiers in
`data/derived/source_to_pipeline_coverage.csv`, compared with the 925 active
records in `data/entries/integrated_series_manifest.json`. These are inventory
counts, not counts of series that have received scholarly review. In
particular, the 380 identifiers outside the active plan include entries whose
disposition still needs investigation; they are not automatically missing or
eligible for inclusion. Cross-reference-only records are marked separately.

The historical-source flags reproduce the existing coverage inventory and must
be checked against the relevant original artifacts during review. The queue is
not yet an exhaustive inventory of subordinate nodes, individual historical
proposals, material outside Schuessler, or Xiao's evidence. Each of those
populations still needs to be reconciled. The 126 extracted hand-authored
blocks have a separate preservation audit; their technical preservation does
not establish that their scholarly relationships have been reviewed.

`not_assessed` means that no completion claim has yet been recorded in this
queue, not that no prior work has taken place. `in_progress` marks partial
investigations, including previously incorporated work on 古, 重 and 教. Mark a
unit complete only after assessing the applicable evidence, implementing or
recording reasoned dispositions, and checking the canonical rendering. Use
separate decisions for retrospective preservation, series organization,
readings, commentary and the private source; do not treat a rendering or a
machine-generated report as completed philological review.

The present batch corrects the Guangyun provenance of 教 古肴切 to 肴韻
(效攝) and associates the glosses ‘imitate’ and ‘teach; instruct’ with the
level and departing readings respectively. The transmitted departing-tone
explanation also connects teaching and imitation; these are not claimed to be
mutually exclusive senses. Both the underlying reading decisions and their
published evidence are in `data/entries/canonical_curation/16-07.json`.

Subsequent work added a sourced discussion of early 教 forms and the
phonetic interpretation of 爻, and placed 淆 under 肴 with its independently
attested 胡茅切 reading. The 古 entry now includes 㱠 with the 苦胡切
reading and records 丁邦新's proposed explanation of the 古、固、涸
phonetic contact. These additions do not constitute a complete review of
either series. The individual evidence and editorial decisions are stored
with the relevant canonical curation records.

Next, continue reviewing 16-07 and 01-01 as series, including historical
source blocks, the graphic history of their members, and independent reading
evidence. The graphic assignment of 㼋 requires further evidence before
any addition.
Continue with other series in the queue, reconciling historical proposals and
the active book. Record private Xiao evidence and substantive unpublished
findings only in the designated private workspace; the public queue may record
work status but must not disclose private findings. The corpus-wide
retrospective audit, source reconciliation, and commentary programme remain
open.
