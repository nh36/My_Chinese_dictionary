# Xiao 2026 private evidence layer

Xiao Yike's workbook and accompanying manuscript for *廣韻形聲考*, version dated 2026-12-02, are unpublished private sources. Keep the originals, derivatives and analytical findings in the private evidence workspace. Every dictionary rendering path uses public inputs.

The private workspace holds the supplied Word and PDF parts, a checksum
manifest, and a searchable Word XML index. Its private query utility supports
series numbers, head and member graphs, fanqie, text and footnotes. Consult
the original part for graphic evidence and the indexed workbook links for
candidate reading alignments. Keep scholarly decisions, source discrepancies
and attribution questions in the private dossiers.

## Reproduction

Use Python 3 and `openpyxl`, and place an unmodified workbook in a private input directory. With shell variables referring to paths outside this repository:

```sh
python3 scripts/import_xiao_guangyun.py "$XIAO_INPUT" "$XIAO_OUTPUT"
python3 scripts/build_xiao_crosswalk.py "$XIAO_OUTPUT/xiao_workbook_preserved.json" "$XIAO_OUTPUT"
python3 -m unittest discover -s tests -p 'test*xiao*.py'
```

Both commands reject output inside the repository. The importer hashes the workbook, preserves formulas and cached values, cell addresses, styles, comments, hyperlinks, row/column dimensions and merge ranges; it does not save the input workbook. The private source manifest records the checksum, author, date and supplied-unpublished provenance. Files are created with owner-only permissions; keep the containing directory private as well. Formula results are the workbook's cached results, not recalculations. Preserved JSON contains all cells and is itself confidential.

The audit links the first worksheet's 本表序 to the second worksheet's 諧聲小韻序, reports missing and repeated identifiers, head-only rows, all field differences and separates blank-versus-present from different nonblank values. A value is inherited only across a real merged range, and each cell records its original coordinate and merge anchor. Both the raw source and resolved values remain available.

## Records and limits

`records.json` retains the separate raw field objects for source category, head, secondary component, 諧聲域, initial and rhyme analysis, reference OC, traditional MC categories, Baxter, fanqie and corrected fanqie. Reference OC is a row-level reference, not a reconstruction attributed to each word. Literal domain values are not mapped to abstract roots. Graph strings with only CJK characters, spaces and `#` are tokenized with Unicode offsets and literal marker positions. All other constructions are quarantined intact. Their meaning is not presumed. `manuscript_questions.json` indexes the resulting interpretative questions and affected rows.

`character_readings.json` contains each parsed graph occurrence, its workbook identifiers, source evidence, statuses and source-specific graph coverage. Unparsed occurrences remain represented in `records.json` and the audit, rather than silently dropped. Mand2MC comparison uses parsed Baxter categories; Baxter–Sagart comparison currently uses literal Baxter forms; a nonmatch means review is needed, not that the sources contradict each other. Shengfu has graph evidence but its category-level reading comparison remains unresolved. Hand-authored evidence is conservatively extracted from visible line beginnings, headings and simple italic readings; footnotes are removed with balanced braces. Complex LaTeX, image-only graphs, and reading associations need manual examination. Packet candidates, curation candidates and integrated head associations have distinct fields and do not imply canonical membership. The generated dictionary model and hand-authored readings are never modified.

The primary conversion uses the Hill 2023 rules described in [the transcription specification](hill-2023-transcription.md); parsed category comparison remains provisional. The separate empirical MC utility indexes parallel Mand2MC Baxter/NWH fields. It strips surrounding whitespace only and returns an NWH value only for a unique exact Baxter mapping; every supporting row is retained. Conflicting and unseen mappings remain ambiguous or unmapped. This is an empirical aid, not a fully validated implementation of Hill 2023's conversion rules. Do not treat it as a systematic or authoritative reconstruction. No hand-authored MC form is overwritten. Comprehensive validation of the rule converter remains necessary.

`series_crosswalk.json` groups literal head and literal domain provisionally, and links observed parsed graphs to conservatively identified generated-book members. It supplies both directional overlaps, observed differences, secondary components, possible merger/split flags and unlinked groups. These are candidate relationships: incomplete graph parsing and unequal source coverage can create apparent differences. A head/domain pair is not an established series identifier. The existing Baxter–Sagart migration dossiers are cross-referenced by stable GSC ID in `migration_dossier_crosswalk.json`; no existing dossier is replaced. `pilot_dossiers.json` collects source records and existing packet/integrated data for the four requested series, plus related graphs, examples of polyphony and classification/corrected-fanqie cases. These are evidence bundles, not completed editorial analyses. `coverage_report.json` counts parsed occurrences, not independent lexical entries, and records the qualifications.

Evidence begins as `unreviewed evidence`; `awaiting manuscript` marks interpretation that needs the explanatory manuscript. Reviewers should record `reviewed evidence` and a separate `editorial decision` with rationale and supporting identifiers in a private editorial system; the current tooling does not automate that workflow or select a winning analysis. Results should not be promoted to the canonical dictionary without a separate explicit editorial decision.

## Guangyun glosses

A potential machine-readable text is [tshet-uinh-data](https://github.com/nk2028/tshet-uinh-data), which lists a Guangyun CSV and CC0 licensing. Its documentation says the text includes corrections from 廣韻形聲考 among other sources, so it cannot automatically be treated as independent evidence of Xiao's analyses. Before use, pin a revision, verify the provenance and rights of each component, check edition and 小韻 identifiers against the workbook, and manually validate reading-level joins. Preserve original gloss text and edition identifiers separately from semantic-component labels; ambiguous or polyphonic matches require review. The private pilot described below imports candidate gloss links for review.

## Next work

Resolve the manuscript questions and quarantined notation; verify explicit transcription rules and reading alignments; review hierarchical and secondary-component relations in the pilot dossiers; distinguish coverage gaps from genuine proposed membership changes; and validate the reading-specific Guangyun gloss joins against independent witnesses. The current pipeline supplies evidence for these tasks but does not itself settle them.

## Campaign extensions and cautions

`scripts/mc_baxter_hill.py` implements a conservative rule-based transcription based on Hill (2023), pp. 46–48, alongside the earlier empirical Mand2MC index. It returns the original spelling, a trace of rules and an unresolved status for forms outside its grammar. It has not yet been validated as a complete treatment of every category. Hill's glottal symbol `・` differs from the older project convention `q`; this is a notation difference, not a change to an authored form. In particular, Mand2MC agreement is a diagnostic, not independent proof of a conversion rule. [Hill 2023](https://brill.com/view/journals/clao/52/1/article-p40_2.pdf) is the published reference.

The crosswalk indexes integrated records through the canonical builder’s actual rendering policy. Its TeX extraction is conservative: presence is evidence of an entry, but absence is only a possible gap until checked against the rendered book. The inventory is regression-checked against the checked-in generated book. Shared membership identifies an overlap, never an assignment of another graph. In `series_crosswalk.json`, dictionary overlap therefore refers to parsed generated-book content rather than hand-authored material alone. The raw series packets and hand-authored evidence remain separate.

The previous campaign audit scripts are preserved in the private tools directory; they contain case-specific analytical material and are not distributed in this repository. The audit can be reproduced with a pinned copy of [tshet-uinh-data](https://github.com/nk2028/tshet-uinh-data) and its Guangyun CSV:

```sh
PYTHONPATH="$PWD/scripts" python3 "$PRIVATE_TOOLS/audit_xiao_campaign.py" "$XIAO_OUTPUT" "$GUANGYUN_CSV"
PYTHONPATH="$PWD/scripts" python3 "$PRIVATE_TOOLS/build_xiao_campaign_review.py" "$XIAO_OUTPUT"
xelatex -interaction=nonstopmode -halt-on-error -output-directory="$XIAO_OUTPUT" "$XIAO_OUTPUT/editorial_review.tex"
```

The gloss join matches exact graph and 小韻 identifier, then checks category and fanqie. This yields candidate links, not validation of a source reading. The Guangyun transcription documents corrections from 廣韻形聲考, making it unsuitable as independent corroboration of Xiao. The edition, the linked fanqie and any gloss cross-reference must be checked against an independent primary witness before inclusion in the book. Results and generated PDF stay private. The generated editorial notes are proposals for scholarly review, not approved text or verified new entries.

`coverage_gaps.json` lists all securely parsed absent graphs and present-graph reading pairs requiring review, including groups without a dictionary overlap. It does not claim that a reading is missing when rendering or transcription could explain the nonmatch. See [the transcription inventory](middle-chinese-conversion-inventory.md) for existing implementations and validation limits.
